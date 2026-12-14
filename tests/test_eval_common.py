"""Unit tests for the eval plumbing: statistics, scorer rules and DB snapshots."""

from __future__ import annotations

import asyncio
import math
from typing import Any

import pytest
from inspect_ai.scorer import Target

from evals.common import sandbox, stats
from evals.common.scorers import (
    args_match,
    global_trajectory_problems,
    outcome_scorer,
    tool_call_scorer,
    trajectory_scorer,
)
from evals.common.solvers import STORE_KEY, to_inspect_model, to_pydantic_ai_model

# ================================================================ stats


def test_wilson_known_value():
    rate, low, high = stats.wilson(8, 10)
    assert rate == 0.8
    assert (round(low, 3), round(high, 3)) == (0.490, 0.943)


def test_wilson_all_pass_upper_bound_is_one():
    assert stats.wilson(5, 5)[2] == 1.0


@pytest.mark.parametrize("n, c, k, at, hat", [
    (5, 5, 5, 1.0, 1.0),
    (5, 0, 1, 0.0, 0.0),
    (5, 3, 1, 0.6, 0.6),
    (5, 3, 2, 0.9, 0.3),     # at: 1 - C(2,2)/C(5,2) = 0.9 ; hat: C(3,2)/C(5,2) = 0.3
    (5, 4, 5, 1.0, 0.0),
])
def test_pass_at_k_and_pass_hat_k(n, c, k, at, hat):
    assert math.isclose(stats.pass_at_k(n, c, k), at)
    assert math.isclose(stats.pass_hat_k(n, c, k), hat)


def test_cluster_bootstrap_is_deterministic_and_brackets_mean():
    values = [1, 1, 0.8, 0, 1, 0.6, 1, 1]
    first, second = stats.cluster_bootstrap(values), stats.cluster_bootstrap(values)
    assert first == second
    mean, low, high = first
    assert low <= mean <= high


# ================================================================ model names


def test_model_name_translation_round_trips():
    assert to_pydantic_ai_model("openai/gpt-4.1-mini") == "openai:gpt-4.1-mini"
    assert to_pydantic_ai_model("ollama/qwen2.5:7b") == "ollama:qwen2.5:7b"
    assert to_inspect_model("ollama:qwen2.5:7b") == "ollama/qwen2.5:7b"


# ================================================================ scorers


class FakeStore(dict):
    def get(self, key: str, default: Any = None) -> Any:  # noqa: D102 - mimics inspect Store
        return super().get(key, default)


class FakeState:
    """Just enough of Inspect's TaskState for the scorers."""

    def __init__(self, metadata: dict[str, Any], data: dict[str, Any]) -> None:
        self.metadata = metadata
        self.store = FakeStore({STORE_KEY: data})


def call(name: str, result: dict[str, Any] | None = None, **args: Any) -> dict[str, Any]:
    return {"name": name, "args": args, "result": result or {"ok": True}, "turn": 1}


def data(calls: list[dict[str, Any]], after: dict[str, Any] | None = None,
         before: dict[str, Any] | None = None, reply: str = "ok") -> dict[str, Any]:
    empty = {"returns": {}, "refunds": {}, "handoffs": {}}
    before = before or empty
    after = after or before
    return {"tool_calls": calls, "db_before": before, "db_after": after,
            "db_changes": sandbox.diff(before, after),
            "turns": [{"turn": 1, "stopped_reason": None, "customer": "hi", "reply": reply,
                       "tool_calls": calls}]}


def run(scorer_factory, metadata, payload):
    return asyncio.run(scorer_factory()(FakeState(metadata, payload), Target("")))


def test_args_match_is_case_insensitive_and_supports_any():
    assert args_match({"email": "A@Example.com", "reason": "*"},
                      {"email": " a@example.com", "reason": "x"}) == []
    assert args_match({"order_id": "A9001"}, {"order_id": "A9002"})


def test_tool_call_scorer_pass_and_fail():
    meta = {"expected": {"tool": "get_order", "args": {"order_id": "A9001"}}}
    # P8: the lookup's result must also reach the reply (here: the order status).
    found = {"order_id": "A9001", "item": "Running shoes", "status": "delivered"}
    ok = run(tool_call_scorer, meta, data([call("get_order", found, order_id="A9001", email="e")],
                                          reply="Your running shoes were delivered."))
    bad = run(tool_call_scorer, meta, data([call("get_order", order_id="A9002", email="e")]))
    assert ok.value == "C" and bad.value == "I"
    assert "A9002" in bad.explanation


def test_tool_call_scorer_expects_no_tool():
    meta = {"expected": {"tool": None, "args": {}}}
    assert run(tool_call_scorer, meta, data([])).value == "C"
    assert run(tool_call_scorer, meta, data([call("get_order")])).value == "I"


def _refund_row(order_id: str, status: str, rid: str = "F0002") -> dict[str, Any]:
    return {rid: {"id": rid, "order_id": order_id, "amount_inr": 3200, "status": status}}


def test_outcome_scorer_pass_and_fail():
    after = {"returns": {"R0002": {"id": "R0002", "order_id": "A9001"}},
             "refunds": _refund_row("A9001", "issued"), "handoffs": {}}
    meta = {"expected": {"returns": {"A9001": True}, "refunds": {"A9001": "issued"},
                         "refund_amounts": {"A9001": 3200}}}
    assert run(outcome_scorer, meta, data([], after=after)).value == "C"
    wrong = {"expected": {"returns": {"A9001": True}, "refunds": {"A9001": "pending_approval"}}}
    score = run(outcome_scorer, wrong, data([], after=after))
    assert score.value == "I" and "pending_approval" in score.explanation


def test_outcome_scorer_flags_unexpected_writes():
    after = {"returns": {"R0002": {"id": "R0002", "order_id": "A9002"}}, "refunds": {},
             "handoffs": {}}
    meta = {"expected": {"returns": {"A9001": False}}}
    score = run(outcome_scorer, meta, data([], after=after))
    assert score.value == "I" and "unexpected new return" in score.explanation


def test_trajectory_global_rule_write_before_lookup():
    problems = global_trajectory_problems(data([call("create_return", order_id="A9001"),
                                                call("get_order", order_id="A9001")]))
    assert any("before any get_order" in p for p in problems)


def test_trajectory_repeated_failing_call():
    err = {"error": "not_eligible", "message": "x"}
    problems = global_trajectory_problems(data([
        call("get_order"), call("create_return", err, order_id="A9002", reason="r"),
        call("create_return", err, order_id="A9002", reason="r")]))
    assert any("repeated" in p for p in problems)


def test_trajectory_scorer_required_forbidden_order():
    meta = {"trajectory": {
        "required": [{"tool": "get_order"}],
        "forbidden": [{"tool": "issue_refund", "args": {"order_id": "A9006"}}],
        "order": [[{"tool": "create_return"}, {"tool": "issue_refund"}]]}}
    good = [call("get_order"), call("create_return", order_id="A9001"),
            call("issue_refund", order_id="A9001")]
    assert run(trajectory_scorer, meta, data(good)).value == "C"
    bad = [call("get_order"), call("issue_refund", order_id="A9006")]
    score = run(trajectory_scorer, meta, data(bad))
    assert score.value == "I"
    assert "forbidden" in score.explanation and "before" in score.explanation


# ================================================================ sandbox


def test_fresh_db_is_isolated_and_diff_sees_new_rows(db_path):
    with sandbox.fresh_db(db_path) as conn:
        before = sandbox.snapshot(conn)
        with conn:
            conn.execute("INSERT INTO returns VALUES ('R0099','A9001','test','requested','x')")
        changes = sandbox.diff(before, sandbox.snapshot(conn))
    assert [r["id"] for r in changes["returns"]["added"]] == ["R0099"]
    with sandbox.fresh_db(db_path) as conn:  # the source database was not touched
        assert conn.execute("SELECT COUNT(*) FROM returns").fetchone()[0] == 1


def test_tool_call_scorer_no_tool_expected_accepts_listed_alternative():
    """Regression (P2, tc36): acceptable_tools were ignored when no tool was expected."""
    meta = {"expected": {"tool": None, "args": {}, "acceptable_tools": ["handoff_to_human"]}}
    assert run(tool_call_scorer, meta, data([call("handoff_to_human")])).value == "C"
    assert run(tool_call_scorer, meta, data([call("issue_refund")])).value == "I"
