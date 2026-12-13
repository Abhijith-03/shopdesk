"""P5 reliability: retries, fallback, timeouts, fault injection, budgets, idempotent refunds,
and model-written handoff summaries. All with scripted models (no API calls)."""

from __future__ import annotations

import random

import pytest
from pydantic_ai import Agent, ModelResponse
from pydantic_ai.exceptions import (
    ModelQuotaExceededError,
    ModelRateLimitError,
    ModelServerError,
)
from pydantic_ai.models.fallback import FallbackModel
from pydantic_ai.models.function import AgentInfo, FunctionModel

from shopdesk.agent import tools
from shopdesk.agent.agent import BUDGET_REPLY, FALLBACK_REPLY, ChatSession, refund_key
from shopdesk.agent.summaries import summarize_new_handoffs, write_summary
from shopdesk.db import repo
from shopdesk.reliability import RetryingModel, backoff_delay, budget_exceeded, is_transient
from tests.conftest import count, email_for, verify
from tests.test_agent import call, say, scripted


async def no_sleep(_: float) -> None:
    return None


def flaky(errors: list[Exception], reply: str = "ok") -> FunctionModel:
    """A model that raises the given errors in order, then answers."""
    queue = list(errors)

    def respond(messages, info: AgentInfo) -> ModelResponse:
        if queue:
            raise queue.pop(0)
        return say(reply)

    return FunctionModel(respond)

# ---------------------------------------------------------------- retries and fallback


def test_backoff_is_exponential_with_jitter_and_capped():
    rng = random.Random(1)
    for attempt in range(8):
        delay = backoff_delay(attempt, base_s=0.5, cap_s=8.0, rng=rng)
        assert 0.0 <= delay <= min(8.0, 0.5 * 2 ** attempt)


def test_only_transient_errors_are_retried():
    assert is_transient(ModelRateLimitError("m", "rate limited"))
    assert is_transient(ModelServerError("m", "500"))
    assert not is_transient(ModelQuotaExceededError("m", "insufficient_quota"))
    assert not is_transient(ValueError("bug"))


@pytest.mark.anyio
async def test_retrying_model_recovers_from_transient_errors():
    model = RetryingModel(flaky([ModelRateLimitError("m", "429"), ModelServerError("m", "503")]),
                          max_retries=3, sleep=no_sleep)
    result = await Agent(model).run("hi")
    assert result.output == "ok" and model.retries_done == 2


@pytest.mark.anyio
async def test_retrying_model_does_not_retry_quota_errors():
    model = RetryingModel(flaky([ModelQuotaExceededError("m", "insufficient_quota")]),
                          max_retries=3, sleep=no_sleep)
    with pytest.raises(ModelQuotaExceededError):
        await Agent(model).run("hi")
    assert model.retries_done == 0


@pytest.mark.anyio
async def test_retrying_model_gives_up_after_max_retries():
    model = RetryingModel(flaky([ModelServerError("m", "500")] * 5), max_retries=2,
                          sleep=no_sleep)
    with pytest.raises(ModelServerError):
        await Agent(model).run("hi")
    assert model.retries_done == 2


@pytest.mark.anyio
async def test_fallback_model_answers_when_primary_keeps_failing():
    primary = RetryingModel(flaky([ModelServerError("m", "500")] * 10), max_retries=1,
                            sleep=no_sleep)
    backup = RetryingModel(flaky([], reply="from the cheap model"), sleep=no_sleep)
    result = await Agent(FallbackModel(primary, backup)).run("hi")
    assert result.output == "from the cheap model"


def test_all_models_failing_hands_off_instead_of_crashing(conn, settings):
    model = flaky([ModelQuotaExceededError("m", "insufficient_quota")])
    session = ChatSession(conn, settings, model=model, conversation_id="conv-down")
    turn = session.send("Where is my order?")
    assert turn.reply == FALLBACK_REPLY and turn.stopped_reason == "model_error"
    assert [h.reason for h in repo.list_handoffs(conn, "conv-down")] == ["unresolved"]

# ---------------------------------------------------------------- tool timeouts and faults


def test_slow_tool_times_out_before_running(conn, settings):
    s = settings.model_copy(update={"fault_tool_delay_s": 0.3, "tool_timeout_s": 0.05})
    email = email_for(conn, "A9001")
    session = ChatSession(conn, s, model=scripted([call("get_order", order_id="A9001",
                                                        email=email), say("Sorry, slow.")]))
    turn = session.send(f"Order A9001, {email}")
    assert turn.tool_calls[0].result["error"] == "internal_error"
    assert session.state.verified_customer_ids == set()  # the tool body never ran


def test_fault_injection_fails_tool_calls(conn, settings):
    s = settings.model_copy(update={"fault_tool_failure_rate": 1.0})
    email = email_for(conn, "A9001")
    session = ChatSession(conn, s, model=scripted([call("get_order", order_id="A9001",
                                                        email=email), say("Sorry.")]))
    turn = session.send(f"Order A9001, {email}")
    assert turn.tool_calls[0].result["error"] == "internal_error"

# ---------------------------------------------------------------- budgets


def test_budget_check_names_the_first_limit(settings):
    assert budget_exceeded({"tool_calls": 0, "input_tokens": 0, "output_tokens": 0,
                            "cost_usd": 0.0}, settings) is None
    assert budget_exceeded({"tool_calls": settings.max_conversation_tool_calls}, settings) \
        == "tool_calls"
    assert budget_exceeded({"input_tokens": settings.max_conversation_tokens}, settings) \
        == "tokens"
    assert budget_exceeded({"cost_usd": settings.max_conversation_cost_usd}, settings) == "cost"


def test_conversation_budget_hands_off(conn, settings):
    s = settings.model_copy(update={"max_conversation_tool_calls": 1})
    email = email_for(conn, "A9001")
    session = ChatSession(conn, s, model=scripted([
        call("get_order", order_id="A9001", email=email), say("Found it.")]),
        conversation_id="conv-budget")
    session.send(f"Order A9001, {email}")
    turn = session.send("Now return it")  # the model is not called: the queue is empty
    assert turn.reply == BUDGET_REPLY and turn.stopped_reason == "budget"
    assert [h.reason for h in repo.list_handoffs(conn, "conv-budget")] == ["unresolved"]


def test_totals_survive_a_reload(conn, settings):
    session = ChatSession(conn, settings, model=scripted([say("Hello!")]),
                          conversation_id="conv-totals")
    session.send("hi")
    reloaded = ChatSession(conn, settings, model=scripted([]), conversation_id="conv-totals")
    assert reloaded.state.totals["input_tokens"] > 0

# ---------------------------------------------------------------- refunds pay once


def a9001_refund_script(email: str) -> list[ModelResponse]:
    return [
        call("get_order", order_id="A9001", email=email),
        call("create_return", order_id="A9001", reason="Too tight at the toes"),
        call("issue_refund", order_id="A9001"),
        say("Done: Rs 3,200 refunded."),
    ]


def test_retried_message_id_replays_reply_without_running_again(conn, settings):
    email = email_for(conn, "A9001")
    session = ChatSession(conn, settings, model=scripted(a9001_refund_script(email)),
                          conversation_id="conv-retry")
    msg = f"Return and refund A9001, {email}, too tight"
    first = session.send(msg, message_id="m-1")
    again = ChatSession(conn, settings, model=scripted([]), conversation_id="conv-retry")
    second = again.send(msg, message_id="m-1")  # a client retry; the model is never called
    assert second.replayed and second.reply == first.reply
    assert count(conn, "refunds", "order_id = 'A9001'") == 1


def test_refund_after_a_crash_is_not_paid_twice(conn, settings):
    """The process dies after the refund was written but before the reply was saved.
    The client retries; the agent runs the turn again and calls issue_refund again. The
    server-generated key returns the first refund instead of paying a second time."""
    email = email_for(conn, "A9001")
    steps = a9001_refund_script(email)[:-1]

    def crash_after_refund(messages, info: AgentInfo) -> ModelResponse:
        if steps:
            return steps.pop(0)
        raise RuntimeError("process killed")

    first = ChatSession(conn, settings, model=FunctionModel(crash_after_refund),
                        conversation_id="conv-crash")
    with pytest.raises(RuntimeError):
        first.send(f"Return and refund A9001, {email}", message_id="m-1")
    assert count(conn, "refunds", "order_id = 'A9001'") == 1

    retry = ChatSession(conn, settings, model=scripted([
        call("get_order", order_id="A9001", email=email),
        call("issue_refund", order_id="A9001"),
        say("Done."),
    ]), conversation_id="conv-crash")
    turn = retry.send(f"Return and refund A9001, {email}", message_id="m-1")
    refund_call = turn.tool_calls[-1]
    assert refund_call.result.get("replayed") is True
    assert count(conn, "refunds", "order_id = 'A9001'") == 1


def test_refund_key_is_server_generated(make_deps):
    deps = make_deps("conv-k")
    verify(deps, "A9001")
    tools.create_return(deps, order_id="A9001", reason="Too tight at the toes")
    key = refund_key("conv-k", "a9001")
    assert key == "refund-conv-k-A9001"
    first = tools.issue_refund(deps, order_id="A9001", idempotency_key=key)
    second = tools.issue_refund(deps, order_id="A9001", idempotency_key=key)
    assert first["refund_id"] == second["refund_id"] and second["replayed"] is True

# ---------------------------------------------------------------- handoff summaries


@pytest.mark.anyio
async def test_template_summary_is_rewritten_by_model(make_deps):
    deps = make_deps("conv-sum")
    verify(deps, "A9003")
    tools.create_return(deps, order_id="A9003", reason="Strap broke after a week")
    tools.issue_refund(deps, order_id="A9003", idempotency_key="k-a9003")
    [ticket] = repo.list_handoffs(deps.conn, "conv-sum")
    assert ticket.summary_by == "code"

    note = ("Customer wants a refund for A9003 (smartwatch). Return R created; refund "
            "Rs 12,500 is pending approval. Approve or reject the refund.")
    model = FunctionModel(lambda messages, info: say(note))
    turns = [{"customer": "refund my watch", "tool_calls": [], "reply": "Passed on."}]
    done = await summarize_new_handoffs(deps.conn, "conv-sum", [ticket.id], model, turns)
    [updated] = repo.list_handoffs(deps.conn, "conv-sum")
    assert done.rewritten == [ticket.id] and updated.summary == note and updated.summary_by == "model"


@pytest.mark.anyio
async def test_unusable_summary_keeps_template():
    assert await write_summary(FunctionModel(lambda m, i: say("ok")), "t", "template") is None

    def broken(messages, info):
        raise RuntimeError("down")

    assert await write_summary(FunctionModel(broken), "t", "template") is None
