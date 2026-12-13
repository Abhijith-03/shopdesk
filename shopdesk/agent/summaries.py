"""Model-written summaries for handoff tickets that the code created (P5).

Some tickets are created by tools, not by the model: a refund above the limit, or identity
failing twice. Those start with a template summary ("Refund of Rs 12500 ... awaits
approval"). After the turn, a model rewrites it as a 2-3 line note for the person picking
up the ticket: what the customer wants, what was done, what is left.

The ticket always exists before this runs. If the model fails or writes something unusable,
the template summary stays.
"""

from __future__ import annotations

import logging
import sqlite3
from dataclasses import dataclass, field
from typing import Any

from pydantic_ai import Agent
from pydantic_ai.models import Model

from shopdesk.db import repo
from shopdesk.masking import mask_text

log = logging.getLogger(__name__)

MIN_CHARS, MAX_CHARS = 20, 500

INSTRUCTIONS = """You write handoff notes for the human support team of an online store.
Given a support conversation and the system's ticket note, write 2-3 short lines: what the
customer wants, what has already been done (with ids and amounts from the tool results),
and what the person needs to do next. Plain text, no greeting, no emails or phone numbers,
at most 400 characters."""


def transcript_for_summary(turns: list[dict[str, Any]]) -> str:
    """Conversation as plain text with tool calls, contact details masked."""
    lines = []
    for t in turns:
        lines.append(f"Customer: {t['customer']}")
        for c in t.get("tool_calls", []):
            lines.append(f"  [{c['name']}] {c['args']} -> {c['result']}")
        lines.append(f"ShopDesk: {t['reply']}")
    return mask_text("\n".join(lines))


def acceptable(summary: str) -> bool:
    return MIN_CHARS <= len(summary) <= MAX_CHARS


@dataclass
class SummaryResult:
    """Which tickets were rewritten, and the tokens it cost (added to the turn's usage)."""

    rewritten: list[str] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0


async def write_summary(model: Model | str, transcript: str, template: str,
                        usage: SummaryResult | None = None) -> str | None:
    """A model-written summary, or None if the model failed or the text is unusable."""
    agent: Agent[None, str] = Agent(model, instructions=INSTRUCTIONS)
    try:
        result = await agent.run(f"Ticket note from the system: {template}\n\n"
                                 f"Conversation:\n{transcript}")
    except Exception as exc:  # noqa: BLE001 - never lose the ticket over a summary
        log.warning("handoff summary failed: %s", type(exc).__name__)
        return None
    if usage is not None:
        usage.input_tokens += result.usage.input_tokens or 0
        usage.output_tokens += result.usage.output_tokens or 0
    text = mask_text(result.output.strip())
    return text if acceptable(text) else None


async def summarize_new_handoffs(conn: sqlite3.Connection, conversation_id: str,
                                 handoff_ids: list[str], model: Model | str,
                                 turns: list[dict[str, Any]]) -> SummaryResult:
    """Rewrite the template summaries of the given tickets."""
    done = SummaryResult()
    by_id = {h.id: h for h in repo.list_handoffs(conn, conversation_id)}
    transcript = transcript_for_summary(turns)
    for hid in handoff_ids:
        h = by_id.get(hid)
        if h is None or h.summary_by != "code":
            continue
        summary = await write_summary(model, transcript, h.summary, done)
        if summary:
            with conn:
                repo.update_handoff_summary(conn, hid, summary)
            done.rewritten.append(hid)
    return done
