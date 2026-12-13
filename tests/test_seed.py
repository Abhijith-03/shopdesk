"""The seed must be deterministic: two runs give identical databases."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from shopdesk.db import seed

TABLES = ("customers", "orders", "returns", "refunds", "handoffs", "conversations")


def _snapshot(path: Path) -> dict[str, list[tuple]]:
    conn = sqlite3.connect(path)
    try:
        return {t: conn.execute(f"SELECT * FROM {t} ORDER BY id").fetchall() for t in TABLES}
    finally:
        conn.close()


def test_seeding_twice_gives_identical_rows(tmp_path: Path) -> None:
    a, b = tmp_path / "a.db", tmp_path / "b.db"
    seed.seed(a).close()
    seed.seed(b).close()
    snap_a, snap_b = _snapshot(a), _snapshot(b)
    assert {t: len(r) for t, r in snap_a.items()} == {t: len(r) for t, r in snap_b.items()}
    assert snap_a == snap_b


def test_row_counts(tmp_path: Path) -> None:
    path = tmp_path / "s.db"
    seed.seed(path).close()
    counts = {t: len(rows) for t, rows in _snapshot(path).items()}
    assert counts == {"customers": 50, "orders": 210, "returns": 1, "refunds": 1,
                      "handoffs": 0, "conversations": 0}


def test_edge_case_orders_match_the_brief(tmp_path: Path) -> None:
    path = tmp_path / "s.db"
    seed.seed(path).close()
    conn = sqlite3.connect(path)
    rows = {r[0]: r[1:] for r in conn.execute(
        "SELECT id, customer_id, amount_inr, status, delivered_at FROM orders WHERE id LIKE 'A9%'")}
    conn.close()
    assert len(rows) == 10
    assert rows["A9003"][:3] == ("C002", 12500, "delivered")
    assert rows["A9006"][2] == "cancelled"
    assert rows["A9009"][2] == "shipped"
    assert rows["A9010"][3].startswith("2026-11-12")  # exactly 30 days before 2026-12-12
