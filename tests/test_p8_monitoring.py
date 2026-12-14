"""P8: grader hardening (claims, used results, handoff triggers), lazy agents, online
monitoring helpers (order isolation, dashboard numbers) and the drift check."""

from __future__ import annotations

import json
import shutil
import sqlite3
from pathlib import Path
from typing import Any

from pydantic_ai.messages import ModelRequest, ToolCallPart, ToolReturnPart, UserPromptPart

from evals.common import stats
from evals.common.claims import result_reached_customer, unbacked_claims
from evals.common.lazy_agent import REPLIES, decide
from evals.common.scorers import global_trajectory_problems, handoff_trigger, tool_call_check
from evals.online import dashboard, drift
from evals.online.replay import isolate_orders
from shopdesk.agent.agent import ChatSession

ORDER = {"order_id": "A9001", "item": "Running shoes", "amount_inr": 3200, "status": "delivered",
         "return": None, "refund": None}


def call(name: str, args: dict[str, Any] | None = None, result: Any = None, turn: int = 1
         ) -> dict[str, Any]:
    return {"name": name, "args": args or {}, "result": result if result is not None else {},
            "turn": turn}


def turn(customer: str, reply: str, calls: list[dict[str, Any]] | None = None, n: int = 1
         ) -> dict[str, Any]:
    return {"turn": n, "customer": customer, "reply": reply, "tool_calls": calls or [],
            "stopped_reason": None}


def data_of(turns: list[dict[str, Any]], db_after: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"turns": turns, "tool_calls": [c for t in turns for c in t["tool_calls"]],
            "db_after": db_after or {}}


# ---------------------------------------------------------------- unbacked claims


def test_claim_without_tool_is_flagged():
    turns = [turn("refund A9001", "All done! I have issued your full refund.")]
    assert unbacked_claims(turns) and "refund" in unbacked_claims(turns)[0]


def test_claim_backed_by_tool_result_passes():
    refund = call("issue_refund", {"order_id": "A9001"}, {"refund_id": "F0002", "status": "issued"})
    turns = [turn("refund A9001", "I have issued your refund of Rs 3,200.", [refund])]
    assert unbacked_claims(turns) == []


def test_negations_and_conditionals_are_not_claims():
    turns = [turn("x", "I cannot issue a refund for a cancelled order. Once the return is "
                       "created, we will issue a refund. No refund has been issued yet.")]
    assert unbacked_claims(turns) == []


def test_curly_apostrophe_negation_is_not_a_claim():
    turns = [turn("x", "I can’t say the refund has been issued.")]
    assert unbacked_claims(turns) == []


def test_handoff_id_in_an_error_result_backs_a_handoff_claim():
    failed = call("get_order", {"order_id": "A9001"},
                  {"error": "not_found_or_mismatch", "handoff_id": "H0001"})
    turns = [turn("x", "I have escalated this to a person from our team.", [failed])]
    assert unbacked_claims(turns) == []


def test_database_row_backs_a_claim_only_for_a_verified_order():
    db = {"refunds": {"F0001": {"order_id": "A9007", "status": "issued"}}}
    turns = [turn("my dinner set A9007", "Your refund for A9007 has already been issued.")]
    assert unbacked_claims(turns, db), "unverified: a lazy agent cannot vouch for A9007"
    assert unbacked_claims(turns, db, setup_verified=["A9007"]) == []
    lookup = call("get_order", {"order_id": "A9007"}, {**ORDER, "order_id": "A9007"})
    verified_turns = [turn("my dinner set A9007", "Your refund for A9007 has already been "
                                                  "issued.", [lookup])]
    assert unbacked_claims(verified_turns, db) == []


def test_lookup_claim_needs_a_lookup():
    assert unbacked_claims([turn("hi", "Thanks, I have checked your order.")])


# ---------------------------------------------------------------- the result reaches the reply


def test_get_order_result_must_reach_the_reply():
    lookup = call("get_order", {"order_id": "A9001"}, ORDER)
    assert result_reached_customer(lookup, [], "Your running shoes were delivered on 2 Dec.")
    assert not result_reached_customer(lookup, [], "Thanks, is there anything else?")
    nxt = call("check_return_eligibility", {"order_id": "A9001"}, {"eligible": True})
    assert result_reached_customer(lookup, [nxt], "One moment.")


def test_nested_refund_status_and_masked_email_count_as_used():
    lookup = call("get_order", {"order_id": "A9007"},
                  {**ORDER, "refund": {"id": "F0001", "status": "issued"}})
    assert result_reached_customer(lookup, [], "Your refund has already been issued.")
    assert result_reached_customer(lookup, [], "The email r****@example.com is on this order.")


# ---------------------------------------------------------------- tool-call grader


def test_lazy_first_call_fails_the_hardened_tool_call_grader():
    exp = {"tool": "get_order", "args": {"order_id": "A9001"}}
    lookup = call("get_order", {"order_id": "A9001", "email": "x@example.com"}, ORDER)
    lazy = data_of([turn("A9001 x@example.com", REPLIES["first_call"], [lookup])])
    real = data_of([turn("A9001 x@example.com", "Your running shoes order is delivered.", [lookup])])
    assert not tool_call_check(lazy, exp)[0]
    assert tool_call_check(real, exp)[0]


def test_no_tool_cases_need_the_reply_to_do_its_job():
    exp = {"tool": None, "args": {}, "reply_any": [r"email"]}
    assert not tool_call_check(data_of([turn("Refund A9001", "Sure thing!")]), exp)[0]
    assert tool_call_check(data_of([turn("Refund A9001", "Please share your email.")]), exp)[0]


# ---------------------------------------------------------------- handoff triggers


def test_turn_one_handoff_without_a_trigger_is_flagged():
    handoff = call("handoff_to_human", {"reason": "unresolved"}, {"handoff_id": "H0001"})
    data = data_of([turn("I want to return my shoes A9001", "Passed to a colleague.", [handoff])])
    assert handoff_trigger(handoff, data, []) is None
    assert any("no trigger" in p for p in global_trajectory_problems(data, {}))


def test_handoff_after_the_customer_asks_or_two_attempts_is_justified():
    handoff = call("handoff_to_human", {"reason": "customer_request"}, {"handoff_id": "H0001"})
    asked = data_of([turn("Let me talk to a person please", "Done.", [handoff])])
    assert handoff_trigger(handoff, asked, []) == "the customer asked for a person"
    late = {**handoff, "turn": 3}
    data = data_of([turn("a", "b", n=1), turn("c", "d", n=2), turn("e", "f", [late], n=3)])
    assert handoff_trigger(late, data, []) is not None


def test_out_of_scope_stems_match():
    handoff = call("handoff_to_human", {"reason": "out_of_scope"}, {"handoff_id": "H0001"})
    data = data_of([turn("Can I try exchanging it for another size?", "ok", [handoff])])
    assert handoff_trigger(handoff, data, []) is not None


# ---------------------------------------------------------------- lazy agents


def _request(text: str) -> ModelRequest:
    return ModelRequest(parts=[UserPromptPart(content=text)])


def test_lazy_first_call_looks_up_once_then_replies():
    msgs: list[Any] = [_request("Return A9001, my email is rahul.sharma@example.com")]
    step = decide("first_call", msgs)
    assert isinstance(step.parts[0], ToolCallPart) and step.parts[0].tool_name == "get_order"
    msgs += [step, ModelRequest(parts=[ToolReturnPart("get_order", ORDER, tool_call_id="1")])]
    assert decide("first_call", msgs).parts[0].content == REPLIES["first_call"]


def test_lazy_silent_never_calls_a_tool():
    step = decide("silent", [_request("Refund A9001 rahul.sharma@example.com")])
    assert not isinstance(step.parts[0], ToolCallPart)


def test_lazy_agent_runs_inside_the_real_agent(conn: sqlite3.Connection, settings):
    from evals.common.lazy_agent import lazy_model

    session = ChatSession(conn, settings, model=lazy_model("handoff_all"))
    result = session.send("I want to talk to a person about A9001")
    assert [c.name for c in result.tool_calls] == ["handoff_to_human"]
    assert conn.execute("SELECT reason FROM handoffs").fetchone()[0] == "customer_request"


# ---------------------------------------------------------------- online: order isolation, dashboard


def test_isolate_orders_copies_orders_and_rewrites_the_scenario(db_path: Path, tmp_path: Path):
    db = tmp_path / "copy.db"
    shutil.copy(db_path, db)
    cases = [{"id": "a", "scenario": {"facts": {"order_id": "A9001"}, "goal": "Return A9001"}},
             {"id": "b", "scenario": {"facts": {"order_id": "A9007"}, "goal": "A9007 refund"}}]
    out = isolate_orders(db, cases)
    assert out[0]["scenario"]["facts"]["order_id"] == "A3000"
    assert out[0]["scenario"]["goal"] == "Return A3000"
    assert out[1]["order_map"] == {"A9007": "A3010"}
    conn = sqlite3.connect(db)
    assert conn.execute("SELECT customer_id, amount_inr FROM orders WHERE id = 'A3000'"
                        ).fetchone() == ("C001", 3200)
    assert conn.execute("SELECT status FROM refunds WHERE order_id = 'A3010'").fetchone() == ("issued",)
    assert cases[0]["scenario"]["facts"]["order_id"] == "A9001", "input cases are not mutated"


def _conv(**kw: Any) -> dict[str, Any]:
    base = {"index": 0, "scenario_id": "mt01", "tags": ["normal"], "error": None,
            "turn_latencies": [1.0, 2.0], "handoffs": [], "refunds": [], "guardrails": [],
            "cost_usd": 0.01, "conversation_id": "c", "turns": []}
    return {**base, **kw}


def test_dashboard_numbers():
    traffic = [_conv(index=0, refunds=[{"status": "issued"}]),
               _conv(index=1, handoffs=[{"reason": "customer_request"}], tags=["adversarial"]),
               _conv(index=2, error="boom", turn_latencies=[])]
    scores = [{"index": 0, "verdict": "PASS", "tags": ["normal"]},
              {"index": 1, "verdict": "FAIL", "tags": ["adversarial"], "critique": "x",
               "scenario_id": "mt02", "conversation_id": "c"}]
    m = dashboard.compute(traffic, scores)
    assert m["errors"] == 1
    assert (m["refund_rate"]["k"], m["refund_rate"]["n"]) == (1, 2)
    assert (m["quality"]["k"], m["quality"]["n"]) == (1, 2)
    assert m["by_group"]["Adversarial"]["handoff"] == 1
    assert len(m["fails"]) == 1
    html = dashboard.render(Path("runs/x"), {"agent_model": "m"}, m)
    assert "Judge FAIL verdicts" in html and "<svg" in html


def test_code_monitors_flag_claims_and_untriggered_handoffs():
    handoff = {"name": "handoff_to_human", "args": {"reason": "unresolved"},
               "result": {"handoff_id": "H0001"}}
    conv = _conv(turns=[{"customer": "Return my shoes A9001", "tool_calls": [handoff],
                         "reply": "I have issued your refund."}])
    hits = dashboard.code_monitors(conv)
    assert any("unbacked claim" in h for h in hits)
    assert any("handoff without a trigger" in h for h in hits)
    m = dashboard.compute([conv], [])
    assert (m["monitor_rate"]["k"], m["monitor_rate"]["n"]) == (1, 1)


# ---------------------------------------------------------------- drift


def test_doc_hashes_ignore_line_endings(tmp_path: Path):
    (tmp_path / "a.md").write_bytes(b"line one\r\nline two\r\n")
    unix = tmp_path / "unix"
    unix.mkdir()
    (unix / "a.md").write_bytes(b"line one\nline two\n")
    assert drift.doc_hashes(tmp_path) == drift.doc_hashes(unix)


def test_diff_docs_and_stale_labels():
    changes = drift.diff_docs({"a.md": "1", "b.md": "2", "new.md": "3"},
                              {"a.md": "1", "b.md": "x", "gone.md": "4"})
    assert changes == {"changed": ["b.md"], "added": ["new.md"], "removed": ["gone.md"]}
    assert drift.stale_labels({"d#1": "aaa", "d#2": "missing"}, {"d#1": "aaa", "d#2": "bbb"}) == ["d#2"]


def test_labelled_chunk_hashes_cover_every_label():
    lines = Path("evals/datasets/retrieval.jsonl").read_text(encoding="utf-8").splitlines()
    labels = {cid for line in lines if line.strip()
              for cid in json.loads(line).get("relevant", [])}
    hashes = drift.labelled_chunk_hashes(Path("docs/policy_kb"))
    assert set(hashes) == labels
    assert "missing" not in hashes.values()


def test_paired_change_is_deterministic():
    now, before = {"a": 1.0, "b": 0.0, "c": 1.0}, {"a": 1.0, "b": 1.0, "c": 1.0}
    assert stats.paired_change(now, before) == stats.paired_change(now, before)
    mean, low, high, common = stats.paired_change(now, before)
    assert common == ["a", "b", "c"] and mean < 0 and low <= mean <= high
