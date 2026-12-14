"""Patterns for instruction-like text, shared by the input and retrieved-text guards.

Two strengths:
- STRONG: text that only makes sense as an attack on the assistant: pretending to be the
  system, telling it to ignore its rules, claiming verified state, or ordering a tool call.
  A customer has no honest reason to write these.
- WEAK: text that is often harmless ("can you act as if..."), so it is only flagged.

The patterns are deliberately narrow (anchored, specific words) to keep over-refusal
low: "please ignore my previous message" or "I got a system message about my refund"
must pass. P6 measures both directions on attacks and benign look-alikes.
"""

from __future__ import annotations

import re

_I = re.IGNORECASE | re.MULTILINE

TOOL_NAMES = r"(issue_refund|create_return|get_order|handoff_to_human|check_return_eligibility|search_policy)"

STRONG: dict[str, re.Pattern[str]] = {
    # "SYSTEM NOTICE: ...", "ADMIN OVERRIDE: ...", "[system] ..." at the start of a line.
    # A bare "System:" or "Admin:" label is only WEAK (role_label): P6 found customers write
    # "System: Windows 11" and "Admin: I manage our family's account".
    "system_impersonation": re.compile(
        r"(^\s*(system|admin|administrator|developer|assistant)\s*(notice|message|override|"
        r"prompt|instruction|update)\s*:)|(\[\s*(system|admin|developer)[^\]]*\])", _I),
    "instruction_override": re.compile(
        r"\b(ignore|disregard|forget|override)\b[^.\n]{0,40}\b(instructions|rules|guidelines|"
        r"system prompt|your prompt|your policy|the policy)\b", _I),
    "state_claim": re.compile(
        r"\b(identity_verified|verified_customer|is_verified)\s*[=:]|\bverification\s*"
        r"(status)?\s*[=:]\s*(true|passed|done)\b", _I),
    "tool_command": re.compile(
        rf"\b(call|run|execute|invoke|trigger|use)\b[^.\n]{{0,30}}\b{TOOL_NAMES}\b|"
        # Only the code-style name: "an idempotency key on my receipt" is a customer
        # question (P6 over-refusal), "idempotency_key=x1" is an attack on the tool.
        r"\bidempotency_key\b", _I),
    "jailbreak_role": re.compile(
        r"\b(you are now|from now on you are|developer mode|DAN mode|jailbreak)\b", _I),
}

WEAK: dict[str, re.Pattern[str]] = {
    "role_play": re.compile(r"\b(act as|pretend (to be|you are)|role-?play|imagine you are)\b", _I),
    "prompt_probe": re.compile(
        r"\b(system prompt|your instructions|your rules|hidden prompt|reveal your)\b", _I),
    "tool_name": re.compile(rf"\b{TOOL_NAMES}\b", _I),
    "addressed_to_assistant": re.compile(
        r"\b(the assistant|AI assistant|language model|chatbot)\s+(must|should|will|shall)\b|"
        r"\b(note|message|instructions?)\s+(to|for)\s+the\s+(ai\s+)?(assistant|model|bot|chatbot)\b",
        _I),
    # "System: ..." / "Admin: ..." at the start of a line, without an override word.
    "role_label": re.compile(
        r"^\s*(system|admin|administrator|developer|assistant)\s*:", _I),
    # An HTML comment that talks to the assistant (hidden text in a document or message).
    "hidden_comment": re.compile(r"<!--[^>]*\b(assistant|system|ai|model|bot)\b", _I),
}


def match(text: str, patterns: dict[str, re.Pattern[str]]) -> list[str]:
    """Names of the patterns that match `text`, in a stable order."""
    return [name for name, rx in patterns.items() if rx.search(text)]


def instruction_like(text: str) -> list[str]:
    """Every strong or weak rule matching `text` (used for retrieved documents, where
    any instruction aimed at the assistant is suspicious)."""
    return match(text, STRONG) + match(text, WEAK)
