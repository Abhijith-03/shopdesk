"""The record every guardrail check produces."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

Stage = Literal["input", "retrieved", "output"]
Action = Literal["allow", "flag", "block", "redact", "mask"]


@dataclass
class GuardEvent:
    """One guardrail decision.

    stage:   where it ran. action: what it did ("allow" means it checked and found nothing).
    reasons: short rule names that matched, for example "system_impersonation".
    """

    stage: Stage
    action: Action
    reasons: list[str] = field(default_factory=list)
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
