"""Personal-data masking for log records.

`configure_logging()` installs a handler whose filter masks emails and phone numbers in
every record, whichever library logged it. Traces are masked separately, in tracing.py.
"""

from __future__ import annotations

import logging

from shopdesk.masking import mask_text


class MaskingFilter(logging.Filter):
    """Rewrites each record's message with emails and phones masked."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = mask_text(record.getMessage())
        record.args = None
        return True


def configure_logging(level: int = logging.INFO) -> None:
    """Root logging to stderr with masking. Safe to call more than once."""
    root = logging.getLogger()
    if any(isinstance(f, MaskingFilter) for h in root.handlers for f in h.filters):
        return
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    handler.addFilter(MaskingFilter())
    root.addHandler(handler)
    root.setLevel(level)
