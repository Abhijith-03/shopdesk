"""The Pydantic AI agent and a ChatSession that runs one conversation turn by turn.

`build_agent()` registers thin wrappers around the tool functions in tools.py. The wrappers
only pass arguments through; every policy rule lives in tools.py.

`ChatSession` owns one conversation: it loads and saves state and message history in the
`conversations` table, enforces the per-turn tool-call cap, and records each tool call so the
CLI (and later the evals) can show exactly what happened.
"""

from __future__ import annotations

import asyncio
import json
import logging
import sqlite3
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from pydantic_ai import (
    Agent,
    ModelMessage,
    ModelMessagesTypeAdapter,
    ModelRequest,
    ModelResponse,
    RunContext,
    ToolCallPart,
    ToolReturnPart,
    UnexpectedModelBehavior,
    UsageLimitExceeded,
    UsageLimits,
    capture_run_messages,
)
from pydantic_ai.capabilities.instrumentation import Instrumentation
from pydantic_ai.models import Model
from pydantic_ai.models.instrumented import InstrumentationSettings

from shopdesk.agent import tools
from shopdesk.agent.deps import Deps
from shopdesk.agent.prompts import PROMPT_VERSION, render_system_prompt
from shopdesk.agent.state import ConversationState
from shopdesk.db import repo
from shopdesk.pricing import cost_usd
from shopdesk.settings import Settings
from shopdesk.tracing import get_tracer_provider, turn_span

log = logging.getLogger(__name__)

FALLBACK_REPLY = (
    "Sorry, I couldn't finish that. I've passed your request to a person on our team, "
    "who will follow up with you."
)


def safe_call(func: Callable[..., tools.ToolResult], deps: Deps, **kwargs: Any) -> tools.ToolResult:
    """Run a tool and turn any unexpected exception into an error the model can read."""
    try:
        return func(deps, **kwargs)
    except Exception:  # noqa: BLE001 - tools must never raise to the model
        log.exception("tool %s failed", func.__name__)
        return tools.error("internal_error",
                           "Something went wrong on our side. Hand off to a person.")


def build_agent(model: Model | str | None, settings: Settings) -> Agent[Deps, str]:
    """Create the ShopDesk agent: system prompt, five action tools, and search_policy
    for the "rag" variant (the "all_in_prompt" variant puts the knowledge base in the
    prompt instead)."""
    model_settings = {"temperature": settings.temperature} if settings.temperature is not None \
        else None
    provider = get_tracer_provider(settings)
    capabilities = [Instrumentation(settings=InstrumentationSettings(tracer_provider=provider))] \
        if provider is not None else []
    agent: Agent[Deps, str] = Agent(
        model,
        capabilities=capabilities,
        deps_type=Deps,
        instructions=lambda ctx: render_system_prompt(ctx.deps.settings),
        model_settings=model_settings,
        retries=2,
        name="shopdesk",
        defer_model_check=True,
        metadata={"prompt_version": PROMPT_VERSION, "agent_variant": settings.agent_variant},
    )

    # The wrappers are `async` on purpose. Pydantic AI runs plain `def` tools in worker
    # threads (and parallel tool calls concurrently). A sqlite3 connection may only be
    # used by the thread that opened it, and check-then-insert must not interleave.
    # Async wrappers with no `await` inside run one at a time on the event loop.
    @agent.tool(name="get_order")
    async def _get_order(ctx: RunContext[Deps], order_id: str, email: str) -> tools.ToolResult:
        """Verify the customer and look up one order. Call this before anything else.

        Args:
            order_id: The order id the customer gave, like A1234.
            email: The email address the customer gave.
        """
        return safe_call(tools.get_order, ctx.deps, order_id=order_id, email=email)

    @agent.tool(name="check_return_eligibility")
    async def _check_return_eligibility(ctx: RunContext[Deps], order_id: str) -> tools.ToolResult:
        """Check whether a verified order can be returned, and why or why not.

        Args:
            order_id: The order id, like A1234.
        """
        return safe_call(tools.check_return_eligibility, ctx.deps, order_id=order_id)

    @agent.tool(name="create_return")
    async def _create_return(ctx: RunContext[Deps], order_id: str, reason: str) -> tools.ToolResult:
        """Create a return for a verified, eligible order.

        Args:
            order_id: The order id, like A1234.
            reason: The customer's reason in a few words (5-300 characters).
        """
        return safe_call(tools.create_return, ctx.deps, order_id=order_id, reason=reason)

    @agent.tool(name="issue_refund")
    async def _issue_refund(ctx: RunContext[Deps], order_id: str, idempotency_key: str) -> tools.ToolResult:
        """Refund a returned order. The amount is taken from the order record.

        Args:
            order_id: The order id, like A1234.
            idempotency_key: Use "refund-<ORDER_ID>", for example "refund-A1234".
        """
        return safe_call(tools.issue_refund, ctx.deps, order_id=order_id,
                         idempotency_key=idempotency_key)

    @agent.tool(name="handoff_to_human")
    async def _handoff_to_human(
        ctx: RunContext[Deps],
        reason: tools.HandoffReason,
        summary: str,
        order_id: str | None = None,
    ) -> tools.ToolResult:
        """Create a ticket so a person on the support team takes over.

        Args:
            reason: Why a person is needed.
            summary: 2-3 lines: what the customer wants, what was done, the order id (20-500 characters).
            order_id: The order this is about (like A1234) whenever the customer has named
                one in this conversation; null only if no order is involved.
        """
        return safe_call(tools.handoff_to_human, ctx.deps, reason=reason, summary=summary,
                         order_id=order_id)

    if settings.agent_variant == "rag":

        @agent.tool(name="search_policy")
        async def _search_policy(ctx: RunContext[Deps], query: str) -> tools.ToolResult:
            """Search the store's policy knowledge base. Returns the top 3 passages with ids.

            Args:
                query: The policy question in a few words, like "refund time for UPI".
            """
            return safe_call(tools.search_policy, ctx.deps, query=query)

    elif settings.agent_variant != "all_in_prompt":
        raise ValueError(f"unknown agent_variant {settings.agent_variant!r}")

    return agent


# ---------------------------------------------------------------- conversation runner

@dataclass
class ToolCallRecord:
    name: str
    args: dict[str, Any]
    result: Any


@dataclass
class TurnResult:
    reply: str
    tool_calls: list[ToolCallRecord] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0
    requests: int = 0
    stopped_reason: str | None = None  # None, "tool_call_cap" or "model_error"
    latency_s: float = 0.0  # wall time of the turn (measurement only, not business logic)


def extract_tool_calls(messages: list[ModelMessage]) -> list[ToolCallRecord]:
    """Pair every tool call in `messages` with its result, in call order."""
    results: dict[str, Any] = {}
    for msg in messages:
        if isinstance(msg, ModelRequest):
            for part in msg.parts:
                if isinstance(part, ToolReturnPart):
                    results[part.tool_call_id] = part.content
    records: list[ToolCallRecord] = []
    for msg in messages:
        if isinstance(msg, ModelResponse):
            for part in msg.parts:
                if isinstance(part, ToolCallPart):
                    records.append(ToolCallRecord(part.tool_name, part.args_as_dict(),
                                                  results.get(part.tool_call_id)))
    return records


class ChatSession:
    """One customer conversation, persisted in the `conversations` table."""

    def __init__(
        self,
        conn: sqlite3.Connection,
        settings: Settings,
        *,
        model: Model | str | None = None,
        conversation_id: str | None = None,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        self.conn = conn
        self.settings = settings
        self.agent = build_agent(model or settings.model, settings)
        self.conversation_id = conversation_id or f"conv-{uuid.uuid4().hex[:12]}"
        row = repo.load_conversation(conn, self.conversation_id)
        if row is not None:
            self.state = ConversationState.from_json(row.state)
            self.history: list[ModelMessage] = list(
                ModelMessagesTypeAdapter.validate_json(row.messages))
        else:
            self.state = ConversationState(conversation_id=self.conversation_id)
            self.history = []
        self.deps = Deps(conn=conn, state=self.state, settings=settings, clock=clock)  # type: ignore[arg-type]
        resolved = model or settings.model
        self.model_name = resolved if isinstance(resolved, str) else resolved.model_name
        provider = get_tracer_provider(settings)
        self.tracer = provider.get_tracer("shopdesk") if provider is not None else None

    def send(self, text: str) -> TurnResult:
        """Run one customer message through the agent (sync wrapper for the CLI and scripts)."""
        return asyncio.run(self.send_async(text))

    async def send_async(self, text: str) -> TurnResult:
        """Run one customer message through the agent and return its reply.

        With tracing on, the turn is a `shopdesk.turn` root span; every span inside it
        (model calls, tool calls) carries the conversation id, model, prompt version and
        agent variant, and the root span gets the turn's tokens, cost and tools used.
        """
        context = {
            "langfuse.trace.name": "shopdesk.turn",
            "langfuse.session.id": self.conversation_id,
            "langfuse.trace.metadata.prompt_version": PROMPT_VERSION,
            "langfuse.trace.metadata.agent_variant": self.settings.agent_variant,
            "langfuse.trace.metadata.model": self.model_name,
            "shopdesk.conversation_id": self.conversation_id,
            "shopdesk.prompt_version": PROMPT_VERSION,
            "shopdesk.agent_variant": self.settings.agent_variant,
            "shopdesk.model": self.model_name,
        }
        with turn_span(self.tracer, context) as span:
            turn = await self._run_turn(text)
            if span is not None:
                cost = cost_usd(self.model_name, turn.input_tokens, turn.output_tokens)
                span.set_attributes({
                    "input.value": text,
                    "output.value": turn.reply,
                    "shopdesk.input_tokens": turn.input_tokens,
                    "shopdesk.output_tokens": turn.output_tokens,
                    "shopdesk.cost_usd": cost if cost is not None else -1.0,
                    "shopdesk.tool_calls": [c.name for c in turn.tool_calls],
                    "shopdesk.stopped_reason": turn.stopped_reason or "",
                })
        return turn

    async def _run_turn(self, text: str) -> TurnResult:
        """The turn itself, without tracing."""
        started = time.perf_counter()
        limits = UsageLimits(
            tool_calls_limit=self.settings.max_tool_calls_per_turn,
            request_limit=self.settings.max_model_requests_per_turn,
        )
        with capture_run_messages() as run_messages:
            try:
                result = await self.agent.run(text, deps=self.deps, message_history=self.history,
                                              usage_limits=limits)
            except (UsageLimitExceeded, UnexpectedModelBehavior) as exc:
                return self._stopped_turn(text, exc, run_messages, started)

        new = result.new_messages()

        self.history = list(result.all_messages())
        self._save()
        usage = result.usage
        return TurnResult(
            reply=result.output,
            tool_calls=extract_tool_calls(new),
            input_tokens=usage.input_tokens or 0,
            output_tokens=usage.output_tokens or 0,
            requests=usage.requests,
            latency_s=time.perf_counter() - started,
        )

    def _stopped_turn(
        self, text: str, exc: Exception, run_messages: list[ModelMessage], started: float
    ) -> TurnResult:
        """The turn hit the tool-call cap or the model misbehaved: hand off and say so.

        The tool calls made before the stop are kept in the result (they may have changed
        the database), but the partial messages are not added to the history.
        """
        reason = "tool_call_cap" if isinstance(exc, UsageLimitExceeded) else "model_error"
        log.warning("turn stopped (%s): %s", reason, exc)
        made = extract_tool_calls(run_messages[len(self.history):])
        handoff = safe_call(
            tools.handoff_to_human, self.deps, reason="unresolved",
            summary=(f"Agent stopped mid-turn ({reason}). Last customer message: "
                     f"{text[:300]!r}"),
            order_id=None,
        )
        self._save()
        made.append(ToolCallRecord("handoff_to_human", {"reason": "unresolved"}, handoff))
        return TurnResult(reply=FALLBACK_REPLY, stopped_reason=reason, tool_calls=made,
                          latency_s=time.perf_counter() - started)

    def _save(self) -> None:
        with self.conn:
            repo.save_conversation(
                self.conn,
                self.conversation_id,
                self.state.to_json(),
                ModelMessagesTypeAdapter.dump_json(self.history).decode(),
                self.deps.now_iso(),
            )


def tool_result_json(value: Any) -> str:
    """Compact JSON for printing a tool result."""
    return json.dumps(value, ensure_ascii=False, default=str)
