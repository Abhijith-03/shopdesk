"""Mask personal data (emails and Indian phone numbers) in free text.

Used before anything leaves the process for logs or traces (P3), and by the guardrails
(P5). Masked forms follow the policy: a****@example.com and +91 ******1234.
"""

from __future__ import annotations

import re
from typing import Any

EMAIL_RE = re.compile(r"\b([A-Za-z0-9])[A-Za-z0-9._%+-]*@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
# +91 98765 43210, +91-9876543210, 9876543210 (Indian mobiles start with 6-9).
PHONE_RE = re.compile(r"(?<![\w+])(?:\+91[\s-]?)?[6-9](?:[\s-]?\d){9}(?!\d)")


def mask_text(text: str) -> str:
    """'rahul.sharma@example.com, +91 9876543210' -> 'r****@example.com, +91 ******3210'."""
    text = EMAIL_RE.sub(lambda m: f"{m.group(1)}****@{m.group(2)}", text)
    return PHONE_RE.sub(lambda m: "+91 ******" + re.sub(r"\D", "", m.group(0))[-4:], text)


def mask_value(value: Any) -> Any:
    """Mask strings, and strings inside lists/tuples (OpenTelemetry attribute values)."""
    if isinstance(value, str):
        return mask_text(value)
    if isinstance(value, (list, tuple)):
        return type(value)(mask_value(v) for v in value)
    return value
