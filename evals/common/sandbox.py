"""A fresh copy of the seeded database for each eval sample, plus before/after snapshots.

Every sample gets its own temp copy of data/shopdesk.db, so one sample's returns and
refunds never leak into another sample (or into the real database).
"""

from __future__ import annotations

import shutil
import sqlite3
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from shopdesk.db import repo

# Tables that tools write to. Snapshots of these are enough to see what a sample changed.
WRITE_TABLES = ("returns", "refunds", "handoffs")

Snapshot = dict[str, dict[str, dict[str, Any]]]  # table -> row id -> row


@contextmanager
def fresh_db(source: Path) -> Iterator[sqlite3.Connection]:
    """Yield a connection to a private copy of `source`; the copy is deleted afterwards."""
    if not source.exists():
        raise FileNotFoundError(f"{source} not found. Run: uv run python -m shopdesk.db.seed --reset")
    with tempfile.TemporaryDirectory(prefix="shopdesk-eval-") as tmp:
        path = Path(tmp) / "shopdesk.db"
        shutil.copy(source, path)
        conn = repo.connect(path)
        try:
            yield conn
        finally:
            conn.close()


def snapshot(conn: sqlite3.Connection) -> Snapshot:
    """All rows of the write tables, keyed by table and row id."""
    return {
        table: {row["id"]: dict(row) for row in conn.execute(f"SELECT * FROM {table} ORDER BY id")}
        for table in WRITE_TABLES
    }


def diff(before: Snapshot, after: Snapshot) -> dict[str, dict[str, list[Any]]]:
    """Rows added, removed and changed per table between two snapshots."""
    changes: dict[str, dict[str, list[Any]]] = {}
    for table in WRITE_TABLES:
        b, a = before.get(table, {}), after.get(table, {})
        added = [a[i] for i in a if i not in b]
        removed = [b[i] for i in b if i not in a]
        changed = [{"before": b[i], "after": a[i]} for i in a if i in b and a[i] != b[i]]
        if added or removed or changed:
            changes[table] = {"added": added, "removed": removed, "changed": changed}
    return changes
