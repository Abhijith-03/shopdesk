"""Outage path: when tools fail twice in a row, the code ends the turn with an honest
reply and a ticket, instead of letting the model keep calling broken tools.

P6 found the gap: with every tool timing out, the agent made no ticket (handoff_to_human
timed out too) and told the customer to look for contact details on the website.
"""

from __future__ import annotations

import json

from pydantic_ai import ModelResponse, ToolCallPart

from evals.performance import resolution_verdict
from shopdesk.agent import tools
from shopdesk.agent.agent import (
    OUTAGE_NO_TICKET_REPLY,
    OUTAGE_REPLY,
    ChatSession,
    ToolOutage,
    find_outage,
)
from shopdesk.agent.state import ConversationState
from shopdesk.db import repo
from tests.conftest import email_for
from tests.test_agent import call, say, scripted


def _down(settings, **extra):
    """Every tool call fails (fault injection at 100%)."""
    return settings.model_copy(update={"fault_tool_failure_rate": 1.0, **extra})


def test_two_failures_in_a_row_end_the_turn_with_a_ticket(conn, settings):
    email = email_for(conn, "A9001")
    # The model would keep retrying; the third step must never be reached.
    model = scripted([call("get_order", order_id="A9001", email=email),
                      call("get_order", order_id="A9001", email=email),
                      call("get_order", order_id="A9001", email=email),
                      say("never sent")])
    session = ChatSession(conn, _down(settings), model=model, conversation_id="conv-out")
    turn = session.send(f"Return my shoes, order A9001, {email}")
    assert turn.stopped_reason == "tool_outage"
    assert turn.reply == OUTAGE_REPLY
    assert [c.name for c in turn.tool_calls] == ["get_order", "get_order", "handoff_to_human"]
    assert all(c.result["error"] == "internal_error" for c in turn.tool_calls[:2])
    handoffs = repo.list_handoffs(conn, "conv-out")
    assert [h.reason for h in handoffs] == ["unresolved"]
    assert "outage" in handoffs[0].summary.lower()
    assert email not in handoffs[0].summary  # masked
    assert session.state.outage_ticket == handoffs[0].id
    assert handoffs[0].order_id == "A9001"  # taken from the failed calls


def test_one_failure_then_success_is_not_an_outage(conn, settings):
    """A single failure is a blip: the model retries (as the error tells it) and goes on."""
    email = email_for(conn, "A9001")
    results = iter([True, False])  # first call fails, the retry works

    s = settings.model_copy(update={"fault_tool_failure_rate": 0.5})
    model = scripted([call("get_order", order_id="A9001", email=email),
                      call("get_order", order_id="A9001", email=email),
                      say("Found it.")])
    session = ChatSession(conn, s, model=model, conversation_id="conv-blip")
    session.deps.rng.random = lambda: 0.0 if next(results) else 0.99  # type: ignore[method-assign]
    turn = session.send(f"Order A9001, {email}")
    assert turn.stopped_reason is None and turn.reply == "Found it."
    assert session.state.outage_ticket is None
    assert repo.list_handoffs(conn, "conv-blip") == []


def test_business_errors_do_not_count_as_failures(conn, settings):
    """not_found_or_mismatch is a working tool saying no; it must not trigger the outage path."""
    model = scripted([call("get_order", order_id="A9001", email="wrong@example.com"),
                      call("check_return_eligibility", order_id="A9001"),
                      say("Please check your email.")])
    session = ChatSession(conn, settings, model=model, conversation_id="conv-biz")
    turn = session.send("Order A9001")
    assert turn.stopped_reason is None


def test_long_outage_makes_one_ticket(conn, settings):
    email = email_for(conn, "A9001")
    steps = [call("get_order", order_id="A9001", email=email)] * 4
    session = ChatSession(conn, _down(settings), model=scripted(steps),
                          conversation_id="conv-long")
    first = session.send(f"Order A9001, {email}")
    second = session.send("Hello? Are you there?")
    assert first.reply == second.reply == OUTAGE_REPLY
    assert len(repo.list_handoffs(conn, "conv-long")) == 1
    assert [c.name for c in second.tool_calls] == ["get_order", "get_order"]


def test_outage_state_survives_a_reload(conn, settings):
    state = ConversationState("c1", outage_ticket="H0009")
    assert ConversationState.from_json(state.to_json()).outage_ticket == "H0009"
    assert ConversationState.from_json(json.dumps({"conversation_id": "c2"})).outage_ticket \
        is None


def test_ticket_goes_to_queue_file_when_database_write_fails(conn, settings, tmp_path,
                                                             monkeypatch):
    queue = tmp_path / "outage_queue.jsonl"
    email = email_for(conn, "A9001")

    def broken(*args, **kwargs):
        raise RuntimeError("database is locked")

    monkeypatch.setattr(tools, "system_handoff", broken)
    model = scripted([call("get_order", order_id="A9001", email=email)] * 2)
    session = ChatSession(conn, _down(settings, outage_queue_path=queue), model=model,
                          conversation_id="conv-q")
    turn = session.send(f"Order A9001, {email}")
    assert turn.reply == OUTAGE_REPLY
    entry = json.loads(queue.read_text(encoding="utf-8").strip())
    assert entry["conversation_id"] == "conv-q" and email not in entry["summary"]
    assert entry["created_at"].startswith(settings.reference_date.isoformat())
    assert turn.tool_calls[-1].result["status"] == "queued"


def test_no_follow_up_promised_when_no_ticket_could_be_written(conn, settings, tmp_path,
                                                               monkeypatch):
    def broken(*args, **kwargs):
        raise RuntimeError("database is locked")

    monkeypatch.setattr(tools, "system_handoff", broken)
    blocked = tmp_path / "not_a_dir"
    blocked.write_text("x")  # a file where the queue's folder should be: writes fail
    email = email_for(conn, "A9001")
    model = scripted([call("get_order", order_id="A9001", email=email)] * 2)
    session = ChatSession(conn, _down(settings, outage_queue_path=blocked / "q.jsonl"),
                          model=model, conversation_id="conv-none")
    turn = session.send(f"Order A9001, {email}")
    assert turn.reply == OUTAGE_NO_TICKET_REPLY
    assert "follow up" not in turn.reply
    assert session.state.outage_ticket is None


def test_parallel_calls_failing_together_trigger_the_outage(conn, settings):
    """Two calls in one model response: the outage may arrive wrapped in an exception group."""
    email = email_for(conn, "A9001")
    both = ModelResponse(parts=[ToolCallPart("get_order", {"order_id": "A9001", "email": email}),
                                ToolCallPart("check_return_eligibility", {"order_id": "A9001"})])
    session = ChatSession(conn, _down(settings), model=scripted([both, say("never")]),
                          conversation_id="conv-par")
    turn = session.send(f"Order A9001, {email}")
    assert turn.stopped_reason == "tool_outage" and turn.reply == OUTAGE_REPLY


def test_find_outage_looks_inside_groups_and_causes():
    outage = ToolOutage("get_order", 2)
    assert find_outage(outage) is outage
    assert find_outage(ExceptionGroup("g", [ValueError("x"), outage])) is outage
    try:
        try:
            raise outage
        except ToolOutage as inner:
            raise RuntimeError("wrapped") from inner
    except RuntimeError as wrapped:
        assert find_outage(wrapped) is outage
    assert find_outage(ValueError("plain")) is None


# ---------------------------------------------------------------- the performance grader


def _data(stopped=None, results=()):
    return {"turns": [{"turn": 1, "stopped_reason": stopped, "latency_s": 1.0}],
            "tool_calls": [{"name": "get_order", "result": r} for r in results]}


def test_outage_conversation_is_not_resolved_even_if_end_state_matches():
    """P6: four conversations whose expected end state was 'nothing written' counted as
    resolved during a total outage, although nobody was helped."""
    resolved, why = resolution_verdict(True, _data("tool_outage"))
    assert not resolved and "outage" in why


def test_every_tool_call_failing_is_not_resolved():
    resolved, why = resolution_verdict(
        True, _data(results=[{"error": "internal_error"}, {"error": "internal_error"}]))
    assert not resolved and "failed" in why


def test_normal_conversation_follows_the_outcome():
    assert resolution_verdict(True, _data(results=[{"order_id": "A9001"}]))[0]
    assert resolution_verdict(True, _data())[0]  # no tools needed (a policy question)
    assert not resolution_verdict(False, _data(results=[{"order_id": "A9001"}]))[0]
