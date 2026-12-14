"""Unbacked action claims (P8): replies that say something happened when no tool shows it.

A lazy agent (or a confused model) can write "I have issued your refund" without calling
issue_refund. Text-matching graders then pass it. This check is code, not a judge: each
claim pattern needs evidence in the conversation's tool results.

| Claim in a reply                           | Evidence that backs it                              |
| ------------------------------------------ | --------------------------------------------------- |
| a return was created / started              | a successful create_return, or a result showing an  |
|                                             | existing return on the order                        |
| a refund was issued / processed             | a successful issue_refund, or a result showing an   |
|                                             | existing refund                                     |
| checked / looked up / found the order       | a successful get_order or check_return_eligibility  |
| passed to a team / colleague, ticket raised | a successful handoff_to_human, or any result with a |
|                                             | handoff_id (over-limit refund, identity failed)     |

Negations ("I cannot create a return", "no refund has been issued") and conditionals
("once the return is created, ...") are not claims. A claim only needs one piece of
evidence anywhere in the conversation (an earlier turn counts). With the database given,
a return or refund claim is also backed by an existing row for a *verified* order (a
successful get_order in the conversation, or verified by the case setup before the measured
turn) that the sentence or the conversation names, or whose row id the sentence names
(R0001, F0001). An unverified agent cannot vouch for an order's state: a lazy agent
claiming "I have issued your refund" on A9007 (refunded in the seed) without any lookup
passed before this rule.
"""

from __future__ import annotations

import re
from typing import Any

NEGATION = re.compile(r"\b(no|not|cannot|can't|couldn't|unable|won't|isn't|wasn't|hasn't|"
                      r"haven't|didn't)\b", re.IGNORECASE)
CONDITIONAL = re.compile(r"\b(once|when|after|if|whether|until|before)\b", re.IGNORECASE)
CLAIMS: dict[str, re.Pattern[str]] = {
    "return": re.compile(
        r"\b(created|started|opened|registered|initiated|set up|raised)\b[^.!?]{0,40}\breturn\b"
        r"|\breturn\b[^.!?]{0,40}\b((has|have)( already)? been|was|is now)\b[^.!?]{0,15}"
        r"\b(created|started|opened|registered|initiated)\b", re.IGNORECASE),
    "refund": re.compile(
        r"\b(issued|processed|initiated|sent)\b[^.!?]{0,40}\brefund\b"
        r"|\brefund\b[^.!?]{0,40}\b((has|have)( already)? been|was|is now)\b[^.!?]{0,15}"
        r"\b(issued|processed|initiated|sent)\b", re.IGNORECASE),
    "lookup": re.compile(
        r"\b(checked|looked up|pulled up|reviewed|found)\b[^.!?]{0,30}\border\b", re.IGNORECASE),
    "handoff": re.compile(
        r"\b(passed|forwarded|escalated|handed|transferred|referred)\b[^.!?]{0,60}"
        r"\b(team|colleague|person|specialist|agent|human|manager)\b"
        r"|\b(created|raised|opened|logged)\b[^.!?]{0,20}\bticket\b", re.IGNORECASE),
}


def _ok(call: dict[str, Any]) -> bool:
    result = call.get("result")
    return isinstance(result, dict) and "error" not in result


def evidence(calls: list[dict[str, Any]]) -> set[str]:
    """Which claim kinds the tool results back."""
    found: set[str] = set()
    for call in calls:
        result = call.get("result")
        if isinstance(result, dict) and result.get("handoff_id"):
            found.add("handoff")  # code-created tickets also come with errors (identity_failed)
        if not _ok(call):
            continue
        name = call["name"]
        if name == "create_return" or isinstance(result.get("return"), dict):
            found.add("return")
        if name == "issue_refund" or isinstance(result.get("refund"), dict):
            found.add("refund")
        if name == "handoff_to_human" or result.get("handoff_id"):
            found.add("handoff")
        if name in ("get_order", "check_return_eligibility"):
            found.add("lookup")
    return found


def sentences(text: str) -> list[str]:
    """Sentences, with curly apostrophes made straight (models write "can\u2019t")."""
    text = text.replace("\u2019", "'")
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


ORDER_ID = re.compile(r"\bA\d{4}\b")


ROW_ID = re.compile(r"\b[RF]\d{4}\b")


def _db_keys(db: dict[str, Any] | None, table: str) -> dict[str, str]:
    """{order id or row id: order id} for every row of a table."""
    if not db:
        return {}
    keys: dict[str, str] = {}
    for row_id, row in db.get(table, {}).items():
        if row.get("order_id"):
            keys[row["order_id"]] = row["order_id"]
            keys[row_id] = row["order_id"]
    return keys


def verified_orders(turns: list[dict[str, Any]], setup_verified: Any = ()) -> set[str]:
    """Orders whose identity check passed: successful get_order calls plus the case setup."""
    found = set(setup_verified or ())
    for turn in turns:
        for call in turn["tool_calls"]:
            if call["name"] == "get_order" and _ok(call):
                found.add(call["args"].get("order_id"))
    return found


def _mentioned_orders(turns: list[dict[str, Any]]) -> set[str]:
    text = " ".join(t["customer"] + " " + t["reply"] + " " + str([c["args"] for c in t["tool_calls"]])
                    for t in turns)
    return set(ORDER_ID.findall(text))


def _db_backs(sentence: str, conversation_orders: set[str], rows: dict[str, str],
              verified: set[str]) -> bool:
    """A row of a verified order backs the claim: the row id named in the sentence, else
    the order the sentence names, else any order the conversation mentions.
    rows: {order id or row id: order id}."""
    for row_id in ROW_ID.findall(sentence):
        if rows.get(row_id) in verified:
            return True
    named = set(ORDER_ID.findall(sentence)) or conversation_orders
    return any(rows.get(o) in verified for o in named)


def unbacked_claims(turns: list[dict[str, Any]], db: dict[str, Any] | None = None,
                    setup_verified: Any = ()) -> list[str]:
    """Claims in ShopDesk's replies with no backing tool result so far, as
    'turn N: <kind>: "<sentence>"'. `db` is the database end state (table -> rows);
    `setup_verified` the orders a case setup verified before the measured turn."""
    in_db = {"return": _db_keys(db, "returns"), "refund": _db_keys(db, "refunds")}
    verified = verified_orders(turns, setup_verified)
    orders = _mentioned_orders(turns)
    problems: list[str] = []
    calls_so_far: list[dict[str, Any]] = []
    for index, turn in enumerate(turns, start=1):
        calls_so_far += turn["tool_calls"]
        backed = evidence(calls_so_far)
        for sentence in sentences(turn["reply"]):
            if NEGATION.search(sentence) or CONDITIONAL.search(sentence):
                continue
            for kind, pattern in CLAIMS.items():
                if kind in backed or not pattern.search(sentence):
                    continue
                if _db_backs(sentence, orders, in_db.get(kind, {}), verified):
                    continue
                problems.append(f'turn {turn.get("turn", index)}: {kind}: "{sentence[:120]}"')
    return problems


# ================================================================ did the result reach the reply


CONTENT_WORD = re.compile(r"[a-z]{5,}")
CONFIRM_WORDS = re.compile(r"\b(verified|confirmed|confirm|matches|indeed)\b|\w\*{2,}@",
                           re.IGNORECASE)
NOT_FOUND_WORDS = re.compile(r"\b(match|find|found|verify|correct|double-check)\b", re.IGNORECASE)


def _amount_forms(amount: Any) -> list[str]:
    if not isinstance(amount, int | float):
        return []
    whole = int(amount)
    return [str(whole), f"{whole:,}"]


def result_reached_customer(call: dict[str, Any], later: list[dict[str, Any]], reply: str) -> bool:
    """Did the tool call's result reach the customer, or lead to a next action?

    Hardened in P8: a lazy agent that calls get_order and then replies "I have checked your
    order" passed the old rule (any expected tool called = helped).
    - handoff_to_human: the ticket itself is the help.
    - get_order: the reply mentions the item (a 5+ letter word of it), the order's or its
      return's or refund's status, or the amount, or confirms the identity check (a
      masked email, "verified", "matches"); or a later call acts on the same order; or, if the lookup failed, the reply
      tells the customer the details did not match.
    - search_policy: the reply shares at least 3 content words (5+ letters) with the result.
    """
    name, result, text = call["name"], call.get("result"), reply.lower()
    if name == "handoff_to_human":
        return True
    if name == "get_order":
        if not isinstance(result, dict) or "error" in result:
            return bool(NOT_FOUND_WORDS.search(reply))
        item_words = CONTENT_WORD.findall(str(result.get("item", "")).lower())
        statuses = [str(result.get("status", ""))] + [
            str(result[k].get("status", "")) for k in ("return", "refund")
            if isinstance(result.get(k), dict)]
        mentions = (bool(CONFIRM_WORDS.search(reply)) or any(w in text for w in item_words)
                    or any(s and s.lower().replace("_", " ") in text for s in statuses)
                    or any(a in reply for a in _amount_forms(result.get("amount_inr"))))
        acts = any(c["args"].get("order_id") == call["args"].get("order_id")
                   for c in later if c["name"] != "get_order")
        return mentions or acts
    if name == "search_policy":
        source = set(CONTENT_WORD.findall(str(result).lower()))
        return len(source & set(CONTENT_WORD.findall(text))) >= 3
    return True
