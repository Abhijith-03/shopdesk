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
        )
