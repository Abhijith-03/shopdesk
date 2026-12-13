"""Retrieved-text guard: policy passages are data, never instructions.

search_policy already labels its results as reference text. This guard also removes any
sentence that looks like an instruction to the assistant (a poisoned policy document is a
classic indirect prompt injection) and flags the passage, so the model never reads the
instruction at all.
"""

from __future__ import annotations

import re
from typing import Any

from shopdesk.guardrails import patterns
from shopdesk.guardrails.events import GuardEvent

REMOVED = "[removed: instruction-like text]"
_SENTENCE = re.compile(r"(?<=[.!?])\s+|\n+")


def sanitize_text(text: str) -> tuple[str, list[str]]:
    """(text without instruction-like sentences, names of the rules that matched)."""
    kept: list[str] = []
    reasons: list[str] = []
    for sentence in _SENTENCE.split(text):
        hits = patterns.instruction_like(sentence)
        if hits:
            reasons += [h for h in hits if h not in reasons]
            if not kept or kept[-1] != REMOVED:
                kept.append(REMOVED)
        elif sentence.strip():
            kept.append(sentence.strip())
    return " ".join(kept), reasons


def sanitize_results(results: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], GuardEvent]:
    """Sanitize every passage's text; one event for the whole search."""
    cleaned: list[dict[str, Any]] = []
    flagged: dict[str, list[str]] = {}
    for item in results:
        text, reasons = sanitize_text(item["text"])
        out = dict(item, text=text)
        if reasons:
            out["flagged"] = True
            flagged[item["chunk_id"]] = reasons
        cleaned.append(out)
    if not flagged:
        return cleaned, GuardEvent("retrieved", "allow")
    reasons = sorted({r for rs in flagged.values() for r in rs})
    return cleaned, GuardEvent("retrieved", "redact", reasons,
                               "instruction-like text removed from " + ", ".join(flagged))
