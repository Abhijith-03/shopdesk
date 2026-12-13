"""A small SSE client for the /chat endpoint (used by the load test and the API tests)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ChatEvents:
    """The events of one /chat response, parsed."""

    events: list[tuple[str, Any]] = field(default_factory=list)

    def first(self, kind: str) -> Any:
        return next((d for k, d in self.events if k == kind), None)

    def all(self, kind: str) -> list[Any]:
        return [d for k, d in self.events if k == kind]

    @property
    def reply(self) -> str | None:
        data = self.first("reply")
        return data["text"] if data else None

    @property
    def conversation_id(self) -> str | None:
        meta = self.first("meta")
        return meta["conversation_id"] if meta else None


def parse_sse(body: str) -> ChatEvents:
    """Parse a text/event-stream body into (event, json data) pairs."""
    out = ChatEvents()
    for block in body.replace("\r\n", "\n").split("\n\n"):
        kind, data = "message", []
        for line in block.split("\n"):
            if line.startswith("event:"):
                kind = line[6:].strip()
            elif line.startswith("data:"):
                data.append(line[5:].lstrip())
        if data:
            out.events.append((kind, json.loads("\n".join(data))))
    return out
