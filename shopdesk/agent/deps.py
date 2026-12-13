"""Dependencies handed to every tool call (Pydantic AI's `deps`).

Tools get everything they need from here: the database connection, the conversation state,
the settings and a clock. Nothing is global, so tests and evals can give each run its own
fresh database and state.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, time

from shopdesk.agent.state import ConversationState
from shopdesk.settings import Settings


def fixed_clock(settings: Settings) -> Callable[[], datetime]:
    """A clock frozen at noon on the reference date, so every run writes the same timestamps."""
    moment = datetime.combine(settings.reference_date, time(12, 0))
    return lambda: moment


@dataclass
class Deps:
    conn: sqlite3.Connection
    state: ConversationState
    settings: Settings
    clock: Callable[[], datetime] = field(default=None)  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.clock is None:
            self.clock = fixed_clock(self.settings)

    def policy_searcher(self):  # noqa: ANN201 - PolicySearcher (imported lazily)
        """The process-wide policy searcher for these settings (built on first use)."""
        from shopdesk.knowledge.search import get_searcher

        s = self.settings
        return get_searcher(s.kb_dir, s.embedding_model, s.models_dir, s.kb_include_superseded,
                            s.kb_extra_dir)

    def now_iso(self) -> str:
        """Current time as an ISO string, from the injected clock (never datetime.now())."""
        return self.clock().isoformat(timespec="seconds")
