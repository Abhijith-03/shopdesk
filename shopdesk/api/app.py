"""The ShopDesk HTTP service.

GET  /health  database reachable, prompt version, models.
POST /chat    one customer message; the answer streams back as server-sent events:

    event: meta   {"conversation_id": ..., "message_id": ...}       at once
    event: tool   {"name": "get_order", "ok": true, "error": null}  as each tool finishes
    event: reply  {"text": ...}                                     after the output guard
    event: done   {"stopped_reason", "guardrails", "tokens", "latency_s", "replayed"}
    event: error  {"message": ...}                                  instead of reply/done

Why the reply is not streamed token by token: the output guardrail must see the whole
reply before the customer does (a leaked email in token 40 cannot be un-sent). Tool events
stream live, so the client still sees progress during a long turn.

Concurrency: one SQLite connection per request, and one lock per conversation, so two
requests for the same conversation run one after the other (no lost updates to its state
and history). Different conversations run in parallel on the event loop.
"""


import asyncio
import logging
import time
import uuid
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from typing import Annotated, Any

from fastapi import Depends, FastAPI, HTTPException
from fastapi.sse import EventSourceResponse, ServerSentEvent
from pydantic import BaseModel, Field
from pydantic_ai.models import Model

from shopdesk.agent.agent import ChatSession, TurnResult
from shopdesk.agent.prompts import PROMPT_VERSION
from shopdesk.db import repo
from shopdesk.guardrails.logs import configure_logging
from shopdesk.settings import Settings, get_settings

log = logging.getLogger("shopdesk.api")

ID_PATTERN = r"^[A-Za-z0-9_-]{1,64}$"
ERROR_REPLY = "Sorry, something went wrong on our side. Please try again in a moment."


class ChatRequest(BaseModel):
    """One customer message. Send the same message_id again to retry safely: the stored
    reply comes back and nothing runs twice."""

    message: str = Field(min_length=1, max_length=2000)
    conversation_id: str | None = Field(default=None, pattern=ID_PATTERN)
    message_id: str | None = Field(default=None, pattern=ID_PATTERN)


class ConversationLocks:
    """One asyncio.Lock per conversation id (created on first use)."""

    def __init__(self) -> None:
        self._locks: dict[str, asyncio.Lock] = {}

    def get(self, conversation_id: str) -> asyncio.Lock:
        return self._locks.setdefault(conversation_id, asyncio.Lock())


def done_payload(turn: TurnResult) -> dict[str, Any]:
    return {
        "stopped_reason": turn.stopped_reason,
        "guardrails": [f"{g['stage']}:{g['action']}" for g in turn.guardrails],
        "tool_calls": [c.name for c in turn.tool_calls],
        "tokens": {"input": turn.input_tokens, "output": turn.output_tokens},
        "latency_s": round(turn.latency_s, 3),
        "replayed": turn.replayed,
    }


def create_app(settings: Settings | None = None,
               model_factory: Callable[[], Model | str] | None = None) -> FastAPI:
    """Build the app. Tests pass their own settings and a scripted model factory."""
    cfg = settings or get_settings()
    make_model = model_factory or (lambda: cfg.model)
    locks = ConversationLocks()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        configure_logging()
        if not cfg.db_path.exists():
            raise RuntimeError(f"database not found at {cfg.db_path}; run the seed first")
        conn = repo.connect(cfg.db_path)
        conn.execute("PRAGMA journal_mode = WAL")  # readers do not block the writer
        conn.close()
        log.info("ShopDesk API up: model=%s prompt=%s", cfg.model, PROMPT_VERSION)
        yield

    app = FastAPI(title="ShopDesk", version=PROMPT_VERSION, lifespan=lifespan)

    @app.get("/health")
    def health() -> dict[str, Any]:
        try:
            conn = repo.connect(cfg.db_path)
            conn.execute("SELECT 1 FROM orders LIMIT 1").fetchone()
            conn.close()
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(503, f"database unavailable: {type(exc).__name__}") from exc
        return {"status": "ok", "prompt_version": PROMPT_VERSION, "model": cfg.model,
                "agent_variant": cfg.agent_variant}

    def resolve_conversation(req: ChatRequest) -> str:
        """The conversation id to use (runs before streaming starts, so it can still 404)."""
        if req.conversation_id is None:
            return f"conv-{uuid.uuid4().hex[:12]}"
        conn = repo.connect(cfg.db_path)
        try:
            known = repo.load_conversation(conn, req.conversation_id) is not None
        finally:
            conn.close()
        if not known:
            raise HTTPException(404, "unknown conversation_id; omit it to start a new one")
        return req.conversation_id

    @app.post("/chat", response_class=EventSourceResponse)
    async def chat(req: ChatRequest, conversation_id: Annotated[str, Depends(resolve_conversation)]
                   ) -> AsyncIterator[ServerSentEvent]:
        message_id = req.message_id or f"msg-{uuid.uuid4().hex[:12]}"
        text = req.message
        yield ServerSentEvent(event="meta", data={"conversation_id": conversation_id,
                                                  "message_id": message_id})
        events: asyncio.Queue[tuple[str, dict[str, Any]]] = asyncio.Queue()
        started = time.perf_counter()
        # The turn runs as its own task that owns its connection and the conversation lock.
        # If the client disconnects, the turn still finishes and is saved, so a retry with
        # the same message_id gets the stored reply instead of running the tools again.
        task = asyncio.create_task(run_turn(conversation_id, message_id, text,
                                            lambda kind, data: events.put_nowait((kind, data))))
        task.add_done_callback(lambda _: events.put_nowait(("_end", {})))
        while True:
            kind, data = await events.get()
            if kind == "_end":
                break
            yield ServerSentEvent(event=kind, data=data)
        try:
            turn = task.result()
        except Exception:  # noqa: BLE001 - never leak internals to the customer
            log.exception("turn failed for %s", conversation_id)
            yield ServerSentEvent(event="error", data={"message": ERROR_REPLY})
            return
        log.info("turn %s/%s done in %.2fs (%s)", conversation_id, message_id,
                 time.perf_counter() - started, turn.stopped_reason or "ok")
        yield ServerSentEvent(event="reply", data={"text": turn.reply})
        yield ServerSentEvent(event="done", data=done_payload(turn))

    async def run_turn(conversation_id: str, message_id: str, text: str,
                       on_event: Callable[[str, dict[str, Any]], None]) -> TurnResult:
        async with locks.get(conversation_id):
            conn = repo.connect(cfg.db_path)
            try:
                session = ChatSession(conn, cfg, model=make_model(),
                                      conversation_id=conversation_id, on_event=on_event)
                return await session.send_async(text, message_id)
            finally:
                conn.close()

    return app


def __getattr__(name: str) -> Any:
    """`shopdesk.api.app:app` for uvicorn, built on first access (not at import, so tests
    can import this module without a database)."""
    if name == "app":
        globals()["app"] = create_app()
        return globals()["app"]
    raise AttributeError(name)
