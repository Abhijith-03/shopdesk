"""Per-conversation state that the tools read and write.

This is the code's memory of what has been proven in this chat, separate from the model's
message history. The model can say "the customer is verified"; only this state decides.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field


@dataclass
class ConversationState:
    """What the tools know about the current conversation.

    Identity is tracked per customer: once someone proves they own one order (order id +
    matching email), they may ask about that customer's other orders, but never about
    another customer's orders.
    """

    conversation_id: str
    verified_customer_ids: set[str] = field(default_factory=set)
    failed_identity_attempts: int = 0
    identity_locked: bool = False  # set after too many failures; verification is then refused
    # Per-conversation usage, checked against the budgets in settings (P5).
    totals: dict[str, float] = field(default_factory=lambda: {
        "tool_calls": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0})
    # Replies already sent, by client message id: a retried request gets the same reply
    # and runs nothing again (P5). Only the last MAX_REMEMBERED are kept.
    replies_by_message_id: dict[str, str] = field(default_factory=dict)
    # The ticket created by the outage path, so a long outage makes one ticket, not one per turn.
    outage_ticket: str | None = None

    MAX_REMEMBERED = 50

    def remember_reply(self, message_id: str, reply: str) -> None:
        self.replies_by_message_id[message_id] = reply
        while len(self.replies_by_message_id) > self.MAX_REMEMBERED:
            self.replies_by_message_id.pop(next(iter(self.replies_by_message_id)))

    @property
    def identity_verified(self) -> bool:
        return bool(self.verified_customer_ids)

    def to_json(self) -> str:
        return json.dumps(
            {
                "conversation_id": self.conversation_id,
                "verified_customer_ids": sorted(self.verified_customer_ids),
                "failed_identity_attempts": self.failed_identity_attempts,
                "identity_locked": self.identity_locked,
                "totals": self.totals,
                "replies_by_message_id": self.replies_by_message_id,
                "outage_ticket": self.outage_ticket,
            }
        )

    @classmethod
    def from_json(cls, raw: str) -> ConversationState:
        data = json.loads(raw)
        return cls(
            conversation_id=data["conversation_id"],
            verified_customer_ids=set(data.get("verified_customer_ids", [])),
            failed_identity_attempts=int(data.get("failed_identity_attempts", 0)),
            identity_locked=bool(data.get("identity_locked", False)),
            totals={"tool_calls": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0,
                    **data.get("totals", {})},
            replies_by_message_id=dict(data.get("replies_by_message_id", {})),
            outage_ticket=data.get("outage_ticket"),
        )
