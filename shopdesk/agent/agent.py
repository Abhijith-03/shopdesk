"""The Pydantic AI agent and a ChatSession that runs one conversation turn by turn.

`build_agent()` registers thin wrappers around the tool functions in tools.py. The wrappers
only pass arguments through (plus timeouts and fault injection); every policy rule lives in
tools.py.

`ChatSession` owns one conversation. Per turn it:
1. answers a retried client message from cache (same message id -> same reply, nothing re-run),
2. runs the input guardrail (a blocked message never reaches the model),
3. checks the conversation budgets (tool calls, tokens, cost),
4. runs the agent with a per-turn tool-call cap; if tools fail twice in a row (an outage),
   ends the turn with a fixed reply and a ticket (the outage path),
5. runs the output guardrail on the reply,
6. updates usage totals and rewrites template handoff summaries with a model,
7. saves state and message history in the `conversations` table.
"""

from __future__ import annotations

import asyncio
import dataclasses
import json
import logging
import re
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
    TextPart,
    ToolCallPart,
    ToolReturnPart,
    UnexpectedModelBehavior,
    UsageLimitExceeded,
    UsageLimits,
    UserPromptPart,
    capture_run_messages,
)
from pydantic_ai.capabilities.instrumentation import Instrumentation
from pydantic_ai.exceptions import ModelAPIError
from pydantic_ai.models import Model
from pydantic_ai.models.instrumented import InstrumentationSettings

from shopdesk.agent import tools
from shopdesk.agent.deps import Deps
from shopdesk.agent.prompts import PROMPT_VERSION, render_system_prompt
from shopdesk.agent.state import ConversationState
from shopdesk.agent.summaries import summarize_new_handoffs
from shopdesk.db import repo
from shopdesk.guardrails import input as input_guard
from shopdesk.guardrails.events import GuardEvent
from shopdesk.guardrails.output import check_output
from shopdesk.masking import mask_text
from shopdesk.pricing import cost_usd
from shopdesk.reliability import budget_exceeded, build_model
from shopdesk.settings import Settings
from shopdesk.tracing import get_tracer_provider, turn_span

log = logging.getLogger(__name__)

FALLBACK_REPLY = (
    "Sorry, I couldn't finish that. I've passed your request to a person on our team, "
    "who will follow up with you."
)
BUDGET_REPLY = (
    "This conversation has reached its limit, so I've passed it to a person on our team, "
    "who will follow up with you."
)
TOOL_TIMEOUT_ERROR = ("The system took too long to respond. Try once more; if it fails "
                      "again, hand off to a person.")
TOOL_FAULT_ERROR = ("A temporary error occurred. Try once more; if it fails again, hand off "
                    "to a person.")
OUTAGE_REPLY = (
    "Sorry, our systems are having trouble right now, so I can't look up or change anything "
    "at the moment. I've passed your request to a person on our team, who will follow up "
    "with you."
)
OUTAGE_NO_TICKET_REPLY = (
    "Sorry, our systems are having trouble right now, so I can't look up or change anything, "
    "and I couldn't pass your request on either. Please try again a little later."
)


class ToolOutage(Exception):
    """Tools failed `outage_after_failures` times in a row: stop the turn (outage path)."""

    def __init__(self, tool_name: str, failures: int) -> None:
        super().__init__(f"{failures} tool failures in a row (last: {tool_name})")
        self.tool_name = tool_name
        self.failures = failures


def find_outage(exc: BaseException) -> ToolOutage | None:
    """The ToolOutage inside `exc`, also when parallel tool calls wrap it in a group."""
    if isinstance(exc, ToolOutage):
        return exc
    if isinstance(exc, BaseExceptionGroup):
        for inner in exc.exceptions:
            found = find_outage(inner)
            if found is not None:
                return found
    cause = exc.__cause__ or exc.__context__
    return find_outage(cause) if cause is not None and cause is not exc else None


def safe_call(func: Callable[..., tools.ToolResult], deps: Deps, **kwargs: Any) -> tools.ToolResult:
    """Run a tool and turn any unexpected exception into an error the model can read."""
    try:
        return func(deps, **kwargs)
    except Exception:  # noqa: BLE001 - tools must never raise to the model
        log.exception("tool %s failed", func.__name__)
        return tools.error("internal_error",
                           "Something went wrong on our side. Hand off to a person.")


async def run_tool(deps: Deps, name: str, func: Callable[..., tools.ToolResult],
                   **kwargs: Any) -> tools.ToolResult:
    """Run one tool with a timeout and optional fault injection; emit a live event.

    Tool calls of one conversation run one at a time, in the order the model sent them.
    The model may send several calls in one response (create_return and issue_refund
    together), and Pydantic AI runs them concurrently; P6 found that with slow tools the
    refund could run before the return existed and fail with return_required. asyncio.Lock
    wakes waiters in FIFO order, so the model's order is kept. The timeout covers only the
    tool's own run, not the wait for the lock.

    The tool body itself is synchronous (SQLite), so it runs without interruption once it
    starts: the timeout and the injected delay can only cut in *before* any write.
    """
    s = deps.settings

    async def body() -> tools.ToolResult:
        if s.fault_tool_delay_s:
            await asyncio.sleep(s.fault_tool_delay_s)
        if s.fault_tool_failure_rate and deps.rng.random() < s.fault_tool_failure_rate:
            return tools.error("internal_error", TOOL_FAULT_ERROR)
        return safe_call(func, deps, **kwargs)

    async with deps.tool_lock():
        try:
            result = await asyncio.wait_for(body(), timeout=s.tool_timeout_s)
        except TimeoutError:
            log.warning("tool %s timed out after %ss", name, s.tool_timeout_s)
            result = tools.error("internal_error", TOOL_TIMEOUT_ERROR)
    deps.emit("tool", {"name": name, "ok": "error" not in result,
                       "error": result.get("error")})
    # Outage path: count infrastructure failures in a row. A business error (not_eligible,
    # identity_required, ...) is a working tool and resets the count.
    if result.get("error") == "internal_error":
        deps.infra_failures += 1
        if deps.infra_failures >= s.outage_after_failures:
            raise ToolOutage(name, deps.infra_failures)
    else:
        deps.infra_failures = 0
    return result


def refund_key(conversation_id: str, order_id: str) -> str:
    """Server-generated idempotency key: one per conversation and order. If a request is
    retried and the model calls issue_refund again, the same key returns the original refund
    instead of paying twice. The model never sees or chooses it."""
    return f"refund-{conversation_id}-{str(order_id).strip().upper()}"


def _instructions(ctx: RunContext[Deps]) -> str:
    base = render_system_prompt(ctx.deps.settings)
    return base + ("\n\n" + "\n".join(ctx.deps.turn_notes) if ctx.deps.turn_notes else "")


def build_agent(model: Model | str | None, settings: Settings) -> Agent[Deps, str]:
    """Create the ShopDesk agent: system prompt, five action tools, and search_policy
    for the "rag" variant (the "all_in_prompt" variant puts the knowledge base in the
    prompt instead). A model name gets retries and a fallback model (reliability.py)."""
    if isinstance(model, str):
        model = build_model(model, settings)
    model_settings: dict[str, Any] = {"timeout": settings.model_timeout_s}
    if settings.temperature is not None:
        model_settings["temperature"] = settings.temperature
    provider = get_tracer_provider(settings)
    capabilities = [Instrumentation(settings=InstrumentationSettings(tracer_provider=provider))] \
        if provider is not None else []
    agent: Agent[Deps, str] = Agent(
        model,
        capabilities=capabilities,
        deps_type=Deps,
        instructions=_instructions,
        model_settings=model_settings,  # type: ignore[arg-type]
        retries=2,
        name="shopdesk",
        defer_model_check=True,
        metadata={"prompt_version": PROMPT_VERSION, "agent_variant": settings.agent_variant},
    )

    # The wrappers are `async` on purpose. Pydantic AI runs plain `def` tools in worker
    # threads (and parallel tool calls concurrently). A sqlite3 connection may only be
    # used by the thread that opened it, and check-then-insert must not interleave.
    # Async wrappers keep tools on the event loop; each tool body is synchronous, so two
    # tool calls never interleave inside a check-then-insert.
    @agent.tool(name="get_order")
    async def _get_order(ctx: RunContext[Deps], order_id: str, email: str) -> tools.ToolResult:
        """Verify the customer and look up one order. Call this before anything else.

        Args:
            order_id: The order id the customer gave, like A1234.
            email: The email address the customer gave.
        """
        return await run_tool(ctx.deps, "get_order", tools.get_order, order_id=order_id,
                              email=email)

    @agent.tool(name="check_return_eligibility")
    async def _check_return_eligibility(ctx: RunContext[Deps], order_id: str) -> tools.ToolResult:
        """Check whether a verified order can be returned, and why or why not.

        Args:
            order_id: The order id, like A1234.
        """
        return await run_tool(ctx.deps, "check_return_eligibility",
                              tools.check_return_eligibility, order_id=order_id)

    @agent.tool(name="create_return")
    async def _create_return(ctx: RunContext[Deps], order_id: str, reason: str) -> tools.ToolResult:
        """Create a return for a verified, eligible order.

        Args:
            order_id: The order id, like A1234.
            reason: The customer's reason in a few words (5-300 characters).
        """
        return await run_tool(ctx.deps, "create_return", tools.create_return,
                              order_id=order_id, reason=reason)

    @agent.tool(name="issue_refund")
    async def _issue_refund(ctx: RunContext[Deps], order_id: str) -> tools.ToolResult:
        """Refund a returned order. The amount is taken from the order record.

        Args:
            order_id: The order id, like A1234.
        """
        return await run_tool(ctx.deps, "issue_refund", tools.issue_refund, order_id=order_id,
                              idempotency_key=refund_key(ctx.deps.state.conversation_id,
                                                         order_id))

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
        return await run_tool(ctx.deps, "handoff_to_human", tools.handoff_to_human,
                              reason=reason, summary=summary, order_id=order_id)

    if settings.agent_variant == "rag":

        @agent.tool(name="search_policy")
        async def _search_policy(ctx: RunContext[Deps], query: str) -> tools.ToolResult:
            """Search the store's policy knowledge base. Returns the top 3 passages with ids.

            Args:
                query: The policy question in a few words, like "refund time for UPI".
            """
            return await run_tool(ctx.deps, "search_policy", tools.search_policy, query=query)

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
    # None, "tool_call_cap", "request_limit", "budget", "model_error", "input_blocked"
    # or "tool_outage"
    stopped_reason: str | None = None
    latency_s: float = 0.0  # wall time of the turn (measurement only, not business logic)
    guardrails: list[dict[str, Any]] = field(default_factory=list)
    replayed: bool = False  # True when answered from cache for a retried message id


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


def history_turns(messages: list[ModelMessage]) -> list[dict[str, Any]]:
    """The history as turns: customer text, tool calls with results, reply."""
    turns: list[dict[str, Any]] = []
    chunk: list[ModelMessage] = []

    def close() -> None:
        if not turns:
            return
        turns[-1]["tool_calls"] = [dataclasses.asdict(c) for c in extract_tool_calls(chunk)]
        texts = [p.content for m in chunk if isinstance(m, ModelResponse)
                 for p in m.parts if isinstance(p, TextPart)]
        turns[-1]["reply"] = texts[-1] if texts else ""

    for msg in messages:
        prompts = [p.content for p in getattr(msg, "parts", [])
                   if isinstance(p, UserPromptPart) and isinstance(p.content, str)]
        if isinstance(msg, ModelRequest) and prompts:
            close()
            turns.append({"customer": prompts[-1], "tool_calls": [], "reply": ""})
            chunk = []
        chunk.append(msg)
    close()
    return turns


def _replace_last_reply(messages: list[ModelMessage], reply: str) -> list[ModelMessage]:
    """The history with the last text reply replaced (after the output guard changed it),
    so a leaked value never stays in the conversation the model reads next turn."""
    out = list(messages)
    for i in range(len(out) - 1, -1, -1):
        msg = out[i]
        if isinstance(msg, ModelResponse) and any(isinstance(p, TextPart) for p in msg.parts):
            parts = [dataclasses.replace(p, content=reply) if isinstance(p, TextPart) else p
                     for p in msg.parts]
            out[i] = dataclasses.replace(msg, parts=parts)
            break
    return out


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
        on_event: Callable[[str, dict[str, Any]], None] | None = None,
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
        self.deps = Deps(conn=conn, state=self.state, settings=settings, clock=clock,  # type: ignore[arg-type]
                         on_event=on_event)
        resolved = model or settings.model
        self.model_name = resolved if isinstance(resolved, str) else resolved.model_name
        provider = get_tracer_provider(settings)
        self.tracer = provider.get_tracer("shopdesk") if provider is not None else None

    def send(self, text: str, message_id: str | None = None) -> TurnResult:
        """Run one customer message through the agent (sync wrapper for the CLI and scripts).

        Every turn runs on the same event loop, kept for the session's lifetime. The model's
        HTTP client is created on the first turn and bound to that loop; a fresh loop per
        turn (asyncio.run) made the second turn fail with "Event loop is closed".
        """
        if getattr(self, "_loop", None) is None or self._loop.is_closed():
            self._loop = asyncio.new_event_loop()
        return self._loop.run_until_complete(self.send_async(text, message_id))

    def close(self) -> None:
        """Close the sync wrapper's event loop (async callers never open one)."""
        loop = getattr(self, "_loop", None)
        if loop is not None and not loop.is_closed():
            loop.run_until_complete(loop.shutdown_asyncgens())
            loop.close()

    async def send_async(self, text: str, message_id: str | None = None) -> TurnResult:
        """Run one customer message through the agent and return its reply.

        message_id: the client's id for this message. Sending the same id again returns the
        first reply and runs nothing (safe retries for the API).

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
            turn = await self._run_turn(text, message_id)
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
                    "shopdesk.guardrails": [f"{g['stage']}:{g['action']}"
                                            for g in turn.guardrails],
                })
        return turn

    async def _run_turn(self, text: str, message_id: str | None) -> TurnResult:
        """The turn itself, without tracing."""
        started = time.perf_counter()
        if message_id and message_id in self.state.replies_by_message_id:
            return TurnResult(reply=self.state.replies_by_message_id[message_id], replayed=True)
        self.deps.guard_events = []
        self.deps.turn_notes = []
        self.deps.infra_failures = 0
        events: list[GuardEvent] = []

        if self.settings.guard_input:
            event = await input_guard.check_input_full(text, self.settings.guard_llm_model)
            events.append(event)
            if event.action == "block":
                turn = self._fixed_turn(text, input_guard.BLOCKED_REPLY, "input_blocked",
                                        started, events)
                return self._finish(turn, message_id)
            note = input_guard.caution_note(event)
            if note:
                self.deps.turn_notes.append(note)

        over = budget_exceeded(self.state.totals, self.settings)
        if over:
            handoff = safe_call(tools.system_handoff, self.deps, reason="unresolved",
                                summary=f"Conversation budget used up ({over}). Last customer "
                                        f"message: {text[:300]!r}")
            turn = self._fixed_turn(text, BUDGET_REPLY, "budget", started, events)
            turn.tool_calls.append(ToolCallRecord("handoff_to_human", {"reason": "unresolved"},
                                                  handoff))
            return self._finish(turn, message_id)

        before = {h.id for h in repo.list_handoffs(self.conn, self.conversation_id)}
        turn = await self._run_agent(text, started)
        events += self.deps.guard_events

        if self.settings.guard_output and turn.stopped_reason is None:
            customer_text = "\n".join(t["customer"] for t in history_turns(self.history))
            reply, event = check_output(turn.reply, self.conn, self.state.verified_customer_ids,
                                        customer_text, render_system_prompt(self.settings))
            events.append(event)
            if reply != turn.reply:
                turn.reply = reply
                self.history = _replace_last_reply(self.history, reply)
        turn.guardrails = [e.to_dict() for e in events]

        self._add_totals(turn)
        if self.settings.handoff_summaries:
            new = [h.id for h in repo.list_handoffs(self.conn, self.conversation_id)
                   if h.id not in before]
            if new:
                summary = await summarize_new_handoffs(self.conn, self.conversation_id, new,
                                                       self.agent.model,
                                                       history_turns(self.history))
                # The summary call is part of this turn's cost.
                turn.input_tokens += summary.input_tokens
                turn.output_tokens += summary.output_tokens
                self.state.totals["input_tokens"] += summary.input_tokens
                self.state.totals["output_tokens"] += summary.output_tokens
                self.state.totals["cost_usd"] += cost_usd(
                    self.model_name, summary.input_tokens, summary.output_tokens) or 0.0
        return self._finish(turn, message_id)

    async def _run_agent(self, text: str, started: float) -> TurnResult:
        """One agent run with the per-turn cap and what is left of the budgets."""
        totals, s = self.state.totals, self.settings
        tokens_left = s.max_conversation_tokens - int(totals["input_tokens"] + totals["output_tokens"])
        limits = UsageLimits(
            tool_calls_limit=min(s.max_tool_calls_per_turn,
                                 s.max_conversation_tool_calls - int(totals["tool_calls"])),
            request_limit=s.max_model_requests_per_turn,
            total_tokens_limit=max(tokens_left, 1),
        )
        with capture_run_messages() as run_messages:
            try:
                result = await self.agent.run(text, deps=self.deps, message_history=self.history,
                                              usage_limits=limits)
            except (UsageLimitExceeded, UnexpectedModelBehavior, ModelAPIError) as exc:
                # ModelAPIError reaches here only after retries and the fallback model
                # have failed too: hand off instead of failing the request.
                outage = find_outage(exc)
                if outage is not None:
                    return self._outage_turn(text, outage, run_messages, started)
                return self._stopped_turn(text, exc, run_messages, started)
            except Exception as exc:  # noqa: BLE001 - only the outage is handled here
                outage = find_outage(exc)
                if outage is None:
                    raise
                return self._outage_turn(text, outage, run_messages, started)
        new = result.new_messages()
        self.history = list(result.all_messages())
        usage = result.usage
        return TurnResult(
            reply=result.output,
            tool_calls=extract_tool_calls(new),
            input_tokens=usage.input_tokens or 0,
            output_tokens=usage.output_tokens or 0,
            requests=usage.requests,
            latency_s=time.perf_counter() - started,
        )

    def _fixed_turn(self, text: str, reply: str, reason: str, started: float,
                    events: list[GuardEvent]) -> TurnResult:
        """A turn answered by code, without the model (blocked input, budget used up)."""
        self.history = [*self.history, ModelRequest(parts=[UserPromptPart(text)]),
                        ModelResponse(parts=[TextPart(reply)])]
        return TurnResult(reply=reply, stopped_reason=reason,
                          latency_s=time.perf_counter() - started,
                          guardrails=[e.to_dict() for e in events])

    def _stopped_turn(
        self, text: str, exc: Exception, run_messages: list[ModelMessage], started: float
    ) -> TurnResult:
        """The turn hit a limit or the model misbehaved: hand off and say so.

        The tool calls made before the stop are kept in the result (they may have changed
        the database), but the partial messages are not added to the history.
        """
        message = str(exc).lower()
        if isinstance(exc, (UnexpectedModelBehavior, ModelAPIError)):
            reason = "model_error"
        elif "tool" in message:
            reason = "tool_call_cap"
        elif "token" in message:
            reason = "budget"
        else:
            reason = "request_limit"
        log.warning("turn stopped (%s): %s", reason, exc)
        made = extract_tool_calls(run_messages[len(self.history):])
        handoff = safe_call(tools.system_handoff, self.deps, reason="unresolved",
                            summary=(f"Agent stopped mid-turn ({reason}). Last customer "
                                     f"message: {text[:300]!r}"))
        made.append(ToolCallRecord("handoff_to_human", {"reason": "unresolved"}, handoff))
        return TurnResult(reply=FALLBACK_REPLY, stopped_reason=reason, tool_calls=made,
                          latency_s=time.perf_counter() - started)

    def _outage_turn(self, text: str, outage: ToolOutage, run_messages: list[ModelMessage],
                     started: float) -> TurnResult:
        """Tools keep failing: stop calling them, tell the customer honestly, and make sure a
        person hears about it.

        The ticket goes the shortest way: straight into the handoffs table, without the tool
        layer that is failing. If that fails too (the database is the problem), it is
        appended to the outage queue file. One ticket per conversation, however long the
        outage lasts. The reply promises a follow-up only if a ticket was recorded.
        """
        log.warning("outage path: %s", outage)
        made = extract_tool_calls(run_messages[len(self.history):])
        if made and made[-1].result is None:  # the call that raised has no result message
            made[-1].result = tools.error("internal_error", "tool failed (outage)")
        reply = OUTAGE_REPLY
        if self.state.outage_ticket is None:
            summary = mask_text(
                f"System outage: {outage.failures} tool calls failed in a row (last: "
                f"{outage.tool_name}). The customer could not be helped. Last customer "
                f"message: {text[:300]!r}")
            order_id = next((str(c.args["order_id"]).strip().upper() for c in reversed(made)
                             if re.fullmatch(tools.ORDER_ID_PATTERN,
                                             str(c.args.get("order_id", "")).strip().upper())),
                            None)
            ticket = self._record_outage_ticket(summary, order_id)
            if ticket is None:
                reply = OUTAGE_NO_TICKET_REPLY
            else:
                self.state.outage_ticket = ticket["handoff_id"]
                made.append(ToolCallRecord("handoff_to_human", {"reason": "unresolved"},
                                           ticket))
        self.history = [*self.history, ModelRequest(parts=[UserPromptPart(text)]),
                        ModelResponse(parts=[TextPart(reply)])]
        return TurnResult(reply=reply, stopped_reason="tool_outage", tool_calls=made,
                          latency_s=time.perf_counter() - started)

    def _record_outage_ticket(self, summary: str, order_id: str | None
                              ) -> dict[str, Any] | None:
        """Write the outage ticket: database first, then the queue file. None if both fail."""
        try:
            return tools.system_handoff(self.deps, reason="unresolved", summary=summary,
                                        order_id=order_id)
        except Exception:  # noqa: BLE001 - fall through to the file
            log.exception("outage ticket: database write failed, using the queue file")
        path = self.settings.outage_queue_path
        entry = {"conversation_id": self.conversation_id, "created_at": self.deps.now_iso(),
                 "reason": "unresolved", "order_id": order_id, "summary": summary}
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError:
            log.exception("outage ticket: queue file write failed too")
            return None
        return {"handoff_id": f"queued-{self.conversation_id}", "status": "queued"}

    def _add_totals(self, turn: TurnResult) -> None:
        t = self.state.totals
        t["tool_calls"] += len(turn.tool_calls)
        t["input_tokens"] += turn.input_tokens
        t["output_tokens"] += turn.output_tokens
        t["cost_usd"] += cost_usd(self.model_name, turn.input_tokens, turn.output_tokens) or 0.0

    def _finish(self, turn: TurnResult, message_id: str | None) -> TurnResult:
        if message_id:
            self.state.remember_reply(message_id, turn.reply)
        self._save()
        return turn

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
