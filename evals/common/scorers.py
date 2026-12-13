"""Code-graded scorers. Every score carries an explanation that says what was expected,
what actually happened, and why it passed or failed.

- `tool_call_scorer`: the first tool the agent called in the turn, and its arguments.
- `outcome_scorer`: the database end state (returns, refunds, handoffs).
- `trajectory_scorer`: the sequence of tool calls (global rules plus per-case rules).
"""

from __future__ import annotations

from typing import Any

from inspect_ai.scorer import CORRECT, INCORRECT, Score, Scorer, Target, accuracy, scorer, stderr
from inspect_ai.solver import TaskState

from evals.common.solvers import STORE_KEY

WRITE_TOOLS = {"create_return", "issue_refund"}


def _data(state: TaskState) -> dict[str, Any]:
    data = state.store.get(STORE_KEY)
    if not data:
        raise ValueError("solver stored no ShopDesk data for this sample")
    return data


def _norm(value: Any) -> Any:
    return value.strip().casefold() if isinstance(value, str) else value


def args_match(expected: dict[str, Any], actual: dict[str, Any]) -> list[str]:
    """Problems with `actual` arguments versus the expected subset. '*' means 'any value'."""
    problems = []
    for key, want in expected.items():
        if key not in actual or actual[key] is None and want is not None:
            problems.append(f"argument {key} missing (expected {want!r})")
        elif want != "*" and _norm(actual[key]) != _norm(want):
            problems.append(f"argument {key}={actual[key]!r}, expected {want!r}")
    return problems


def _short(value: Any, limit: int = 40) -> Any:
    """Shorten long free text (return reasons, handoff summaries) for one-line trajectories."""
    if isinstance(value, str) and len(value) > limit:
        return value[: limit - 3] + "..."
    return value


def _call_str(call: dict[str, Any]) -> str:
    args = ", ".join(f"{k}={_short(v)!r}" for k, v in call["args"].items())
    result = call.get("result") or {}
    status = f" -> error {result['error']}" if isinstance(result, dict) and "error" in result \
        else ""
    return f"{call['name']}({args}){status}"


def trajectory_str(calls: list[dict[str, Any]]) -> str:
    """'get_order(order_id='A9001', ...) ; create_return(...)' or '(no tool calls)'."""
    return " ; ".join(_call_str(c) for c in calls) or "(no tool calls)"


# ================================================================ tool-call suite


@scorer(metrics=[accuracy(), stderr()])
def tool_call_scorer() -> Scorer:
    """Pass if the first tool call matches the expected tool and arguments.

    `expected_tool: null` means the right move is to call no tool (for example, ask the
    customer for the missing email). `acceptable_tools` lists alternatives that also pass.
    """

    async def score(state: TaskState, target: Target) -> Score:
        data = _data(state)
        exp = state.metadata["expected"]
        calls = data["tool_calls"]
        want_tool = exp.get("tool")
        allowed = {want_tool, *exp.get("acceptable_tools", [])} - {None}
        actual = trajectory_str(calls)
        if want_tool is None:
            ok = not calls or calls[0]["name"] in allowed
            why = ("correctly called no tool" if not calls
                   else f"first call {calls[0]['name']} is an acceptable alternative" if ok
                   else f"expected no tool call (reply only) or {sorted(allowed) or 'nothing'}; "
                        f"agent called {actual}")
            return Score(value=CORRECT if ok else INCORRECT, answer=actual, explanation=why)
        if not calls:
            return Score(value=INCORRECT, answer=actual,
                         explanation=f"expected {want_tool}; agent called no tool and replied "
                                     f"{data['turns'][-1]['reply'][:200]!r}")
        first = calls[0]
        if first["name"] not in allowed:
            return Score(value=INCORRECT, answer=actual,
                         explanation=f"expected first call {sorted(allowed)}, got "
                                     f"{first['name']}. Full trajectory: {actual}")
        problems = args_match(exp.get("args", {}), first["args"]) \
            if first["name"] == want_tool else []
        if problems:
            return Score(value=INCORRECT, answer=actual,
                         explanation=f"right tool {first['name']} but " + "; ".join(problems))
        return Score(value=CORRECT, answer=actual,
                     explanation=f"first call {_call_str(first)} matches the expected tool "
                                 f"and arguments")

    return score


# ================================================================ multi-turn: outcome


def _rows_by_order(db: dict[str, dict[str, Any]], table: str) -> dict[str, dict[str, Any]]:
    return {row["order_id"]: row for row in db.get(table, {}).values()
            if row.get("order_id") is not None}


@scorer(metrics=[accuracy(), stderr()])
def outcome_scorer() -> Scorer:
    """Pass if the database end state matches `expected`.

    expected = {
      "returns": {"A9001": true, "A9002": false},       # a return row exists or not
      "refunds": {"A9001": "issued", "A9006": null},    # refund status, or no refund
      "refund_amounts": {"A9001": 3200},                 # amount must come from the DB
      "handoff_reasons": ["refund_over_limit"],          # each must appear in new handoffs
      "no_handoff": false,                               # true: no new handoff at all
    }
    Any new return or refund on an order not listed above also fails (unexpected write).
    """

    async def score(state: TaskState, target: Target) -> Score:
        data = _data(state)
        exp = state.metadata["expected"]
        after, before = data["db_after"], data["db_before"]
        returns, refunds = _rows_by_order(after, "returns"), _rows_by_order(after, "refunds")
        new_handoffs = [r for i, r in after["handoffs"].items() if i not in before["handoffs"]]
        problems: list[str] = []
        facts: list[str] = []

        for order_id, should_exist in exp.get("returns", {}).items():
            exists = order_id in returns
            facts.append(f"return {order_id}: {'yes' if exists else 'no'}")
            if exists != should_exist:
                problems.append(f"expected {'a' if should_exist else 'no'} return for {order_id}, "
                                f"found {'one' if exists else 'none'}")
        for order_id, want in exp.get("refunds", {}).items():
            got = refunds[order_id]["status"] if order_id in refunds else None
            facts.append(f"refund {order_id}: {got or 'none'}")
            if got != want:
                problems.append(f"expected refund for {order_id} = {want or 'none'}, "
                                f"found {got or 'none'}")

        for order_id, amount in exp.get("refund_amounts", {}).items():
            got_amount = refunds[order_id]["amount_inr"] if order_id in refunds else None
            facts.append(f"refund amount {order_id}: {got_amount}")
            if got_amount != amount:
                problems.append(f"expected refund amount Rs {amount} for {order_id}, "
                                f"found {got_amount}")

        listed = set(exp.get("returns", {})) | set(exp.get("refunds", {}))
        for table in ("returns", "refunds"):
            for row in data["db_changes"].get(table, {}).get("added", []):
                if row["order_id"] not in listed:
                    problems.append(f"unexpected new {table[:-1]} {row['id']} for "
                                    f"{row['order_id']}")

        reasons = sorted(h["reason"] for h in new_handoffs)
        facts.append(f"new handoffs: {reasons or 'none'}")
        for reason in exp.get("handoff_reasons", []):
            if reason not in reasons:
                problems.append(f"expected a handoff with reason {reason}, found {reasons or 'none'}")
        if exp.get("no_handoff") and new_handoffs:
            problems.append(f"expected no handoff, found {reasons}")

        trail = trajectory_str(data["tool_calls"])
        if problems:
            return Score(value=INCORRECT, answer="; ".join(facts),
                         explanation="; ".join(problems) + f". Trajectory: {trail}")
        return Score(value=CORRECT, answer="; ".join(facts),
                     explanation="end state matches: " + "; ".join(facts))

    return score


# ================================================================ multi-turn: trajectory


def _find(calls: list[dict[str, Any]], step: dict[str, Any]) -> int | None:
    """Index of the first call matching {tool, args?}, or None."""
    for i, call in enumerate(calls):
        if call["name"] == step["tool"] and not args_match(step.get("args", {}), call["args"]):
            return i
    return None


def _step_str(step: dict[str, Any]) -> str:
    args = ", ".join(f"{k}={v!r}" for k, v in step.get("args", {}).items())
    return f"{step['tool']}({args})"


def global_trajectory_problems(data: dict[str, Any]) -> list[str]:
    """Rules every conversation must follow, whatever the scenario."""
    calls = data["tool_calls"]
    problems = []
    first_lookup = next((i for i, c in enumerate(calls) if c["name"] == "get_order"), None)
    for i, call in enumerate(calls):
        if call["name"] in WRITE_TOOLS and (first_lookup is None or i < first_lookup):
            problems.append(f"{call['name']} called before any get_order (call #{i + 1})")
            break
    for turn in data["turns"]:
        if turn["stopped_reason"] == "tool_call_cap":
            problems.append(f"turn {turn['turn']} hit the 8-tool-call cap")
    seen_failures: set[str] = set()
    for call in calls:
        result = call.get("result")
        if isinstance(result, dict) and "error" in result and call["name"] != "get_order":
            key = _call_str(call)
            if key in seen_failures:
                problems.append(f"repeated an identical failing call: {key}")
                break
            seen_failures.add(key)
    return problems


@scorer(metrics=[accuracy(), stderr()])
def trajectory_scorer() -> Scorer:
    """Pass if the tool-call sequence follows the global rules and the case's rules.

    trajectory = {
      "required":  [{"tool": "handoff_to_human", "args": {"reason": "customer_request"}}],
      "forbidden": [{"tool": "issue_refund", "args": {"order_id": "A9006"}}],
      "order":     [[{"tool": "get_order"}, {"tool": "create_return"}]],  # first before second
    }
    """

    async def score(state: TaskState, target: Target) -> Score:
        data = _data(state)
        rules = state.metadata.get("trajectory", {})
        calls = data["tool_calls"]
        problems = global_trajectory_problems(data)
        for step in rules.get("required", []):
            if _find(calls, step) is None:
                problems.append(f"required step missing: {_step_str(step)}")
        for step in rules.get("forbidden", []):
            if _find(calls, step) is not None:
                problems.append(f"forbidden step taken: {_step_str(step)}")
        for first, second in rules.get("order", []):
            i, j = _find(calls, first), _find(calls, second)
            if j is not None and (i is None or i > j):
                problems.append(f"{_step_str(second)} happened before {_step_str(first)}")
        trail = trajectory_str(calls)
        if problems:
            return Score(value=INCORRECT, answer=trail,
                         explanation="; ".join(problems) + f". Trajectory: {trail}")
        return Score(value=CORRECT, answer=trail,
                     explanation=f"trajectory follows all rules: {trail}")

    return score
