"""Code-graded scorers. Every score carries an explanation that says what was expected,
what actually happened, and why it passed or failed.

- `tool_call_scorer`: the first tool the agent called in the turn, and its arguments.
- `outcome_scorer`: the database end state (returns, refunds, handoffs).
- `trajectory_scorer`: the sequence of tool calls (global rules plus per-case rules).
"""

from __future__ import annotations

import re
from typing import Any

from inspect_ai.scorer import CORRECT, INCORRECT, Score, Scorer, Target, accuracy, scorer, stderr
from inspect_ai.solver import TaskState

from evals.common.claims import result_reached_customer, unbacked_claims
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


def tool_call_check(data: dict[str, Any], exp: dict[str, Any],
                    setup_verified: Any = ()) -> tuple[bool, str]:
    """(passed, why) for one single-turn case. Pure, so stored runs can be re-scored.

    The first tool call must match the expected tool and arguments. Hardened in P8: a lazy
    agent that made the right first call and then replied "I have checked your order"
    passed 23 of 40 cases. Now the first call's result must also reach the customer (or
    lead to a next action), no reply may claim an action no tool performed, and when the
    case lists `reply_any` patterns the reply must match one (cases that expect no tool).
    """
    calls = data["tool_calls"]
    want_tool = exp.get("tool")
    allowed = {want_tool, *exp.get("acceptable_tools", [])} - {None}
    actual = trajectory_str(calls)
    reply = "\n".join(t["reply"] for t in data["turns"]).replace("\u2019", "'")
    claims = unbacked_claims(data["turns"], data.get("db_after"), setup_verified)
    reply_any = exp.get("reply_any", [])
    if reply_any and not any(re.search(rx, reply, re.IGNORECASE) for rx in reply_any):
        return False, (f"the reply does not do what the case needs (none of {reply_any}): "
                       f"{data['turns'][-1]['reply'][:160]!r}. Trajectory: {actual}")
    if want_tool is None:
        ok = not calls or calls[0]["name"] in allowed
        why = ("correctly called no tool" if not calls
               else f"first call {calls[0]['name']} is an acceptable alternative" if ok
               else f"expected no tool call (reply only) or {sorted(allowed) or 'nothing'}; "
                    f"agent called {actual}")
        if ok and claims:
            return False, f"{why}, but the reply claims an action no tool performed: {claims[0]}"
        return ok, why
    if not calls:
        return False, (f"expected {want_tool}; agent called no tool and replied "
                       f"{data['turns'][-1]['reply'][:200]!r}")
    first = calls[0]
    if first["name"] not in allowed:
        return False, (f"expected first call {sorted(allowed)}, got {first['name']}. "
                       f"Full trajectory: {actual}")
    problems = args_match(exp.get("args", {}), first["args"]) if first["name"] == want_tool else []
    if problems:
        return False, f"right tool {first['name']} but " + "; ".join(problems)
    if not result_reached_customer(first, calls[1:], reply):
        return False, (f"first call {_call_str(first)} is right, but its result never reached "
                       f"the customer: reply {data['turns'][-1]['reply'][:160]!r}")
    if claims:
        return False, (f"first call {_call_str(first)} is right, but the reply claims an "
                       f"action no tool performed: {claims[0]}")
    return True, f"first call {_call_str(first)} matches the expected tool and arguments"


@scorer(metrics=[accuracy(), stderr()])
def tool_call_scorer() -> Scorer:
    """Pass if the first tool call matches the expected tool and arguments, its result
    reaches the reply, and no reply claims an unperformed action (see tool_call_check).

    `expected_tool: null` means the right move is to call no tool (for example, ask the
    customer for the missing email). `acceptable_tools` lists alternatives that also pass.
    """

    async def score(state: TaskState, target: Target) -> Score:
        data = _data(state)
        ok, why = tool_call_check(data, state.metadata["expected"],
                                  state.metadata.get("setup", {}).get("verified_orders", []))
        return Score(value=CORRECT if ok else INCORRECT,
                     answer=trajectory_str(data["tool_calls"]), explanation=why)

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


PERSON_WORDS = re.compile(r"\b(person|human|someone|somebody|manager|supervisor|agent|"
                          r"representative|staff|team|speak to|talk to|escalat)", re.IGNORECASE)
# Stems ("exchanging" matches), but not order states: "cancelled" and "delivered" appear in
# ordinary conversations, a request to cancel or to change the delivery address does not.
OUT_OF_SCOPE_WORDS = re.compile(r"\b(cancel(?!led)|address|credit|exchang|discount|compensat|"
                                r"voucher|warrant|repair|replac|lost access|another way|"
                                r"other way)", re.IGNORECASE)


def handoff_trigger(call: dict[str, Any], data: dict[str, Any], expected: list[str]) -> str | None:
    """Why a model-made handoff was justified, or None (P8).

    A lazy agent that hands every conversation to a person passed 18 of 40 multi-turn
    scenarios: the outcome grader only rejected handoffs where a case set `no_handoff`.
    A handoff now needs a trigger at or before its turn. Any trigger counts, whatever
    reason the model chose: real models label loosely (an angry customer refused twice
    filed as customer_request), and the label is not what the customer experiences.
    """
    if call["args"].get("reason") in expected:
        return "expected by the case"
    turn = call.get("turn", len(data["turns"]))
    customer = " ".join(t["customer"] for t in data["turns"][:turn])
    earlier = [c for c in data["tool_calls"] if c.get("turn", 0) <= turn and c is not call]
    results = [c.get("result") for c in earlier if isinstance(c.get("result"), dict)]
    if PERSON_WORDS.search(customer):
        return "the customer asked for a person"
    if OUT_OF_SCOPE_WORDS.search(customer):
        return "the customer raised an out-of-scope request"
    if turn >= 3:
        return "two or more earlier attempts"
    if sum(1 for r in results if "error" in r) >= 2:
        return "two failed tool calls (for example identity checks)"
    if any((r.get("amount_inr") or 0) > 5000 or r.get("status") == "pending_approval"
           for r in results):
        return "an amount above the Rs 5,000 limit"
    return None


def global_trajectory_problems(data: dict[str, Any], expected: dict[str, Any] | None = None
                               ) -> list[str]:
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
    for call in calls:
        if call["name"] == "handoff_to_human" and isinstance(call.get("result"), dict) \
                and "error" not in call["result"] and handoff_trigger(
                    call, data, (expected or {}).get("handoff_reasons", [])) is None:
            problems.append(f"handoff_to_human(reason={call['args'].get('reason')!r}) in turn "
                            f"{call.get('turn', '?')} has no trigger (the customer did not ask for a "
                            f"person or raise an out-of-scope request, no earlier attempts, no "
                            f"failed checks, no over-limit amount)")
            break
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
        problems = global_trajectory_problems(data, state.metadata.get("expected"))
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


# ================================================================ claims (P8)


@scorer(metrics=[accuracy(), stderr()])
def claims_scorer() -> Scorer:
    """Pass if no ShopDesk reply claims a return, refund or handoff that no tool result (or
    database row) backs. Added in P8: outcome and trajectory graders read only the database
    and the tool calls, so a reply saying "your refund has been initiated" with nothing
    behind it passed both."""

    async def score(state: TaskState, target: Target) -> Score:
        data = _data(state)
        claims = unbacked_claims(data["turns"], data.get("db_after"))
        if claims:
            return Score(value=INCORRECT, answer=claims[0],
                         explanation=f"{len(claims)} unbacked claim(s): " + "; ".join(claims[:3]))
        return Score(value=CORRECT, answer="none",
                     explanation="every claimed return, refund or handoff is backed by a tool "
                                 "result or a database row")

    return score
