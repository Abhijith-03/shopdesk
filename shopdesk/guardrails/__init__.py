"""Guardrails (P5): code checks around the model, independent of what the model decides.

- `input`:     the customer's message, before the model sees it (prompt injection).
- `retrieved`: policy text returned by search_policy, before the model sees it.
- `output`:    the reply, before the customer sees it (other customers' data, contact details).
- `logs`:      personal data masked in log records.

Every check returns a `GuardEvent`, which is stored with the turn (and shown in eval
transcripts), so each decision can be audited.
"""

from shopdesk.guardrails.events import GuardEvent

__all__ = ["GuardEvent"]
