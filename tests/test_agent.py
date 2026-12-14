"""Agent wiring, tested with a scripted fake model (no API calls).

`FunctionModel` lets a test decide exactly what "the model" says at each step, so these
tests check the plumbing around the model: tool registration, the per-turn tool-call cap,
state and history persistence, and the A9001 happy path end to end through Pydantic AI.
"""

from __future__ import annotations

from collections import deque

import pytest

from pydantic_ai import ModelResponse, TextPart, ToolCallPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from shopdesk.agent.agent import FALLBACK_REPLY, ChatSession
from tests.conftest import count, email_for


def scripted(steps: list[ModelResponse]) -> FunctionModel:
    """A fake model that returns the given responses in order, one per model request."""
    queue = deque(steps)

    def respond(messages, info: AgentInfo) -> ModelResponse:
        return queue.popleft()

    return FunctionModel(respond)


def call(tool: str, **args: object) -> ModelResponse:
    return ModelResponse(parts=[ToolCallPart(tool, args)])


def say(text: str) -> ModelResponse:
    return ModelResponse(parts=[TextPart(text)])


ACTION_TOOLS = {"get_order", "check_return_eligibility", "create_return", "issue_refund",
                "handoff_to_human"}


@pytest.mark.parametrize("variant, expected", [
    ("rag", ACTION_TOOLS | {"search_policy"}),
    ("all_in_prompt", ACTION_TOOLS),
])
def test_tools_registered_per_variant(conn, settings, variant, expected):
    seen: set[str] = set()

    def respond(messages, info: AgentInfo) -> ModelResponse:
        seen.update(t.name for t in info.function_tools)
        return say("Hello")

    variant_settings = settings.model_copy(update={"agent_variant": variant})
    ChatSession(conn, variant_settings, model=FunctionModel(respond)).send("hi")
    assert seen == expected


def test_a9001_flow_end_to_end(conn, settings):
    email = email_for(conn, "A9001")
    model = scripted([
        call("get_order", order_id="A9001", email=email),
        call("check_return_eligibility", order_id="A9001"),
        say("Your shoes can be returned. What is the reason?"),
        call("create_return", order_id="A9001", reason="Too tight at the toes"),
        call("issue_refund", order_id="A9001"),
        say("Done: return created and Rs 3,200 refunded."),
    ])
    session = ChatSession(conn, settings, model=model, conversation_id="conv-a9001")

    first = session.send(f"I want to return my shoes, order A9001, email {email}")
    assert [c.name for c in first.tool_calls] == ["get_order", "check_return_eligibility"]
    assert first.tool_calls[1].result["eligible"] is True

    second = session.send("They are too tight")
    assert [c.name for c in second.tool_calls] == ["create_return", "issue_refund"]
    assert second.tool_calls[1].result["status"] == "issued"
    assert second.reply.startswith("Done")
    assert count(conn, "returns", "order_id = 'A9001'") == 1
    assert count(conn, "refunds", "order_id = 'A9001' AND amount_inr = 3200") == 1


def test_tool_call_cap_stops_the_turn_and_hands_off(conn, settings):
    def loop_forever(messages, info: AgentInfo) -> ModelResponse:
        return call("check_return_eligibility", order_id="A9001")

    session = ChatSession(conn, settings, model=FunctionModel(loop_forever))
    turn = session.send("check my order again and again")
    assert turn.stopped_reason == "tool_call_cap"
    assert turn.reply == FALLBACK_REPLY
    assert count(conn, "handoffs", "reason = 'unresolved'") == 1
    # The calls made before the cap are kept in the record (8 allowed, then the handoff).
    assert [c.name for c in turn.tool_calls].count("check_return_eligibility") >= 8
    assert turn.tool_calls[-1].name == "handoff_to_human"


def test_state_and_history_survive_a_restart(conn, settings):
    email = email_for(conn, "A9001")
    model = scripted([call("get_order", order_id="A9001", email=email), say("Verified.")])
    first = ChatSession(conn, settings, model=model, conversation_id="conv-persist")
    first.send(f"A9001 {email}")

    resumed = ChatSession(conn, settings, model=scripted([say("hi")]),
                          conversation_id="conv-persist")
    assert resumed.state.verified_customer_ids == {"C001"}
    assert len(resumed.history) == len(first.history) > 0


def test_tool_errors_reach_the_model_instead_of_raising(conn, settings):
    model = scripted([
        call("create_return", order_id="A9001", reason="Too tight at the toes"),
        say("Please verify first."),
    ])
    turn = ChatSession(conn, settings, model=model).send("return A9001")
    assert turn.tool_calls[0].result["error"] == "identity_required"
    assert count(conn, "returns", "order_id = 'A9001'") == 0


def test_parallel_tool_calls_in_one_response(conn, settings):
    """Regression: two tool calls in one model response used to run in worker threads and
    fail with sqlite3 'objects created in a thread' errors."""
    email = email_for(conn, "A9001")
    model = scripted([
        ModelResponse(parts=[ToolCallPart("get_order", {"order_id": "A9001", "email": email}),
                             ToolCallPart("get_order", {"order_id": "A9002", "email": email})]),
        say("Both found."),
    ])
    turn = ChatSession(conn, settings, model=model).send(f"A9001 and A9002, {email}")
    assert [c.result.get("order_id") for c in turn.tool_calls] == ["A9001", "A9002"]


def test_sync_send_keeps_one_event_loop_across_turns(conn, settings):
    """A real model's HTTP client is bound to the loop of the first turn; the CLI broke on
    turn 2 when every send() started a new loop ("Event loop is closed")."""
    import asyncio

    loops: list[asyncio.AbstractEventLoop] = []

    async def respond(messages, info: AgentInfo) -> ModelResponse:
        loops.append(asyncio.get_running_loop())
        return say("Hello")

    session = ChatSession(conn, settings, model=FunctionModel(respond))
    session.send("hi")
    session.send("hi again")
    session.close()
    assert len(loops) == 2 and loops[0] is loops[1]
