"""Dependencies handed to every tool call (Pydantic AI's `deps`).

Tools get everything they need from here: the database connection, the conversation state,
the settings and a clock. Nothing is global, so tests and evals can give each run its own
fresh database and state.
"""

from __future__ import annotations

import asyncio
import random
import sqlite3
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, time
from typing import Any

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
    # Per-turn extras (P5): guardrail decisions made inside tools, an optional callback for
    # live events (the API streams tool calls), and notes added to the prompt this turn.
    guard_events: list[Any] = field(default_factory=list)
    on_event: Callable[[str, dict[str, Any]], None] | None = None
    turn_notes: list[str] = field(default_factory=list)
    rng: random.Random = field(default=None)  # type: ignore[assignment]  # fault injection
    # Tool failures in a row this turn (timeouts, internal errors); see the outage path.
    infra_failures: int = 0
    # (event loop, lock): tool calls of one conversation run one at a time (see tool_lock).
    _tool_lock: tuple[Any, Any] | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        if self.clock is None:
            self.clock = fixed_clock(self.settings)
        if self.rng is None:  # seeded per conversation: fault injection is reproducible
            self.rng = random.Random(self.state.conversation_id)

    def emit(self, kind: str, data: dict[str, Any]) -> None:
        """Send a live event to the listener, if any (never raises)."""
        if self.on_event is not None:
            try:
                self.on_event(kind, data)
            except Exception:  # noqa: BLE001
                pass

    def policy_searcher(self):  # noqa: ANN201 - PolicySearcher (imported lazily)
        """The process-wide policy searcher for these settings (built on first use)."""
        from shopdesk.knowledge.search import get_searcher

        s = self.settings
        return get_searcher(s.kb_dir, s.embedding_model, s.models_dir, s.kb_include_superseded,
                            s.kb_extra_dir)

    def now_iso(self) -> str:
        """Current time as an ISO string, from the injected clock (never datetime.now())."""
        return self.clock().isoformat(timespec="seconds")

    def tool_lock(self) -> "asyncio.Lock":
        """The lock that serialises this conversation's tool calls.

        One lock per event loop: the CLI and tests run each turn in a fresh loop
        (`asyncio.run`), and an asyncio.Lock must not be shared across loops.
        """
        loop = asyncio.get_running_loop()
        if self._tool_lock is None or self._tool_lock[0] is not loop:
            self._tool_lock = (loop, asyncio.Lock())
        return self._tool_lock[1]
