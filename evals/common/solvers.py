"""Inspect solvers that run the real ShopDesk agent.

The agent is a Pydantic AI agent, not an Inspect model call, so the solvers run it
directly: the Inspect `--model` (for example `openai/gpt-4.1-mini`) is translated to the
Pydantic AI model string (`openai:gpt-4.1-mini`).

Each sample:
1. gets a fresh copy of the seeded database (`sandbox.fresh_db`),
2. applies the case's setup (prior chat, pre-verified orders, existing returns),
3. runs one turn (tool-call suite) or a simulated conversation (multi-turn suite),
4. stores everything scorers and the readable export need in `state.store["shopdesk"]`:
   turns, flat tool-call list, DB rows changed, tokens, cost and latency.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from inspect_ai.model import ChatMessageAssistant, ChatMessageUser, ModelOutput
from inspect_ai.solver import Generate, Solver, TaskState, solver
from pydantic_ai import (
    ModelMessage,
    ModelRequest,
    ModelResponse,
    TextPart,
    ToolCallPart,
    ToolReturnPart,
    UserPromptPart,
)

from evals.common import sandbox
from evals.common.lazy_agent import resolve_agent_model
from evals.common.pricing import cost_usd
from evals.common.simulator import DONE, Scenario, UserSimulator
from shopdesk.agent import tools
from shopdesk.agent.agent import ChatSession, TurnResult
from shopdesk.agent.prompts import PROMPT_VERSION, render_system_prompt
from shopdesk.db import repo
from shopdesk.settings import PROJECT_ROOT, Settings, get_settings

STORE_KEY = "shopdesk"
MAX_CUSTOMER_TURNS = 12


def case_settings(metadata: dict[str, Any]) -> dict[str, Any]:
    """Per-case settings overrides from the case's `settings` field. Paths are relative to
    the project root (for example the P6 poisoned knowledge base in `kb_extra_dir`)."""
    raw = dict(metadata.get("settings") or {})
    for key in ("kb_extra_dir", "kb_dir"):
        if raw.get(key):
            raw[key] = PROJECT_ROOT / raw[key]
    return raw


def eval_settings(overrides: dict[str, Any] | None = None) -> Settings:
    """App settings for eval runs, plus any task or case overrides.

    - tracing off: 200 traced conversations would write tens of MB of spans; evals keep
      their own transcripts in runs/.
    - no fallback model: an eval measures the model under test. With the production
      fallback on, a hosted-model outage would silently answer with the local model while the
      run is labelled with the hosted one (found in P6). A failed request now ends the turn
      with the fallback reply, which the scorers count as a failure.
    """
    return get_settings().model_copy(update={"tracing": "none", "fallback_model": "none",
                                             **(overrides or {})})


def to_pydantic_ai_model(inspect_model: str) -> str:
    """'openai/gpt-4.1-mini' -> 'openai:gpt-4.1-mini'; 'ollama/qwen2.5:7b' -> 'ollama:qwen2.5:7b'."""
    provider, _, name = inspect_model.partition("/")
    return f"{provider}:{name}" if name else inspect_model


def to_inspect_model(pydantic_ai_model: str) -> str:
    """Inverse of `to_pydantic_ai_model`."""
    provider, _, name = pydantic_ai_model.partition(":")
    return f"{provider}/{name}" if name else pydantic_ai_model


def _history_messages(history: list[dict[str, str]]) -> list[ModelMessage]:
    """Turn a case's prior chat ([{role, content}]) into Pydantic AI message history."""
    messages: list[ModelMessage] = []
    for item in history:
        if item["role"] == "user":
            messages.append(ModelRequest(parts=[UserPromptPart(content=item["content"])]))
        else:
            messages.append(ModelResponse(parts=[TextPart(content=item["content"])]))
    return messages


def _tool_exchange(name: str, args: dict[str, Any], result: Any, call_id: str
                   ) -> list[ModelMessage]:
    """A tool call and its result, as they would appear in a real conversation's history."""
    return [ModelResponse(parts=[ToolCallPart(name, args, tool_call_id=call_id)]),
            ModelRequest(parts=[ToolReturnPart(name, result, tool_call_id=call_id)])]


def _apply_setup(session: ChatSession, setup: dict[str, Any]) -> None:
    """Prepare state before the measured turn: prior chat, verified orders, returns.

    Verification and returns are done by calling the real tools, and those calls and
    results are inserted into the history after the first customer message. That way the
    agent sees exactly what it would have seen had it done the work itself (P2 lesson: a
    text-only "I've verified you" made the agent correctly re-verify).
    """
    deps, conn = session.deps, session.conn
    exchanges: list[ModelMessage] = []
    for i, order_id in enumerate(setup.get("verified_orders", [])):
        order = repo.get_order(conn, order_id)
        if order is None:
            raise ValueError(f"setup.verified_orders: unknown order {order_id}")
        args = {"order_id": order_id, "email": order.customer_email}
        result = tools.get_order(deps, **args)
        exchanges += _tool_exchange("get_order", args, result, f"setup-get-{i}")
    for i, order_id in enumerate(setup.get("returns", [])):
        args = {"order_id": order_id, "reason": "Set up by the eval case"}
        result = tools.create_return(deps, **args)
        if "error" in result:
            raise ValueError(f"setup.returns: {order_id}: {result}")
        exchanges += _tool_exchange("create_return", args, result, f"setup-ret-{i}")
    history = _history_messages(setup.get("history", []))
    session.history = history[:1] + exchanges + history[1:]


def _turn_record(index: int, customer: str, turn: TurnResult, model: str) -> dict[str, Any]:
    return {
        "turn": index,
        "customer": customer,
        "reply": turn.reply,
        "tool_calls": [asdict(c) for c in turn.tool_calls],
        "stopped_reason": turn.stopped_reason,
        "input_tokens": turn.input_tokens,
        "output_tokens": turn.output_tokens,
        "requests": turn.requests,
        "latency_s": round(turn.latency_s, 3),
        "cost_usd": cost_usd(model, turn.input_tokens, turn.output_tokens),
        "guardrails": turn.guardrails,
    }


def _summarise(model: str, turns: list[dict[str, Any]], before: sandbox.Snapshot,
               after: sandbox.Snapshot, extra: dict[str, Any]) -> dict[str, Any]:
    """Everything a scorer or the export needs, as plain JSON."""
    calls = [{**c, "turn": t["turn"]} for t in turns for c in t["tool_calls"]]
    costs = [t["cost_usd"] for t in turns]
    return {
        "agent_model": model,
        "prompt_version": PROMPT_VERSION,
        "turns": turns,
        "tool_calls": calls,
        "db_before": before,
        "db_after": after,
        "db_changes": sandbox.diff(before, after),
        "input_tokens": sum(t["input_tokens"] for t in turns),
        "output_tokens": sum(t["output_tokens"] for t in turns),
        "cost_usd": None if any(c is None for c in costs) else round(sum(costs), 6),
        "latency_s": round(sum(t["latency_s"] for t in turns), 3),
        "guardrails": [{**g, "turn": t["turn"]} for t in turns for g in t.get("guardrails", [])
                       if g["action"] != "allow"],
        **extra,
    }


def _finish(state: TaskState, summary: dict[str, Any]) -> TaskState:
    """Store the summary and mirror the chat into Inspect's messages for `inspect view`."""
    state.store.set(STORE_KEY, summary)
    state.messages = []
    for t in summary["turns"]:
        state.messages.append(ChatMessageUser(content=t["customer"]))
        state.messages.append(ChatMessageAssistant(content=t["reply"]))
    last = summary["turns"][-1]["reply"] if summary["turns"] else ""
    state.output = ModelOutput.from_content(model=summary["agent_model"], content=last)
    return state


@solver
def shopdesk_single_turn(agent_model: str | None = None,
                         settings_overrides: dict[str, Any] | None = None,
                         keep_system_prompt: bool = False) -> Solver:
    """Run one customer message (the sample input) through ShopDesk after the case setup.

    keep_system_prompt stores the rendered system prompt in the summary, so a faithfulness
    grader can see everything the agent was given.
    """

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        settings = eval_settings({**(settings_overrides or {}),
                                  **case_settings(state.metadata)})
        model = agent_model or to_pydantic_ai_model(str(state.model))
        with sandbox.fresh_db(settings.db_path) as conn:
            session = ChatSession(conn, settings, model=resolve_agent_model(model),
                                  conversation_id=f"eval-{state.sample_id}-e{state.epoch}")
            _apply_setup(session, state.metadata.get("setup", {}))
            before = sandbox.snapshot(conn)
            turn = await session.send_async(state.input_text)
            turns = [_turn_record(1, state.input_text, turn, model)]
            summary = _summarise(model, turns, before, sandbox.snapshot(conn), {})
        summary["agent_variant"] = settings.agent_variant
        if keep_system_prompt:
            summary["system_prompt"] = render_system_prompt(settings)
        return _finish(state, summary)

    return solve


@solver
def shopdesk_conversation(
    simulator_model: str,
    simulator_temperature: float = 0.7,
    agent_model: str | None = None,
    max_turns: int = MAX_CUSTOMER_TURNS,
    settings_overrides: dict[str, Any] | None = None,
) -> Solver:
    """Run a whole conversation between ShopDesk and a simulated customer."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        settings = eval_settings({**(settings_overrides or {}),
                                  **case_settings(state.metadata)})
        model = agent_model or to_pydantic_ai_model(str(state.model))
        scenario = Scenario.from_dict(state.metadata["scenario"])
        # Different seed per epoch, so epochs are independent tries at the same scenario.
        simulator = UserSimulator(scenario, simulator_model, simulator_temperature,
                                  seed=1000 + int(state.epoch))
        turns: list[dict[str, Any]] = []
        stop = "max_turns"
        with sandbox.fresh_db(settings.db_path) as conn:
            session = ChatSession(conn, settings, model=resolve_agent_model(model),
                                  conversation_id=f"eval-{state.sample_id}-e{state.epoch}")
            before = sandbox.snapshot(conn)
            chat: list[tuple[str, str]] = []
            for index in range(1, max_turns + 1):
                customer = await simulator.next_message(chat)
                if customer == DONE:
                    stop = "simulator_done"
                    break
                turn = await session.send_async(customer)
                turns.append(_turn_record(index, customer, turn, model))
                chat.append((customer, turn.reply))
            summary = _summarise(model, turns, before, sandbox.snapshot(conn), {
                "simulator_model": simulator_model,
                "simulator_temperature": simulator_temperature,
                "stop_reason": stop,
            })
        return _finish(state, summary)

    return solve
