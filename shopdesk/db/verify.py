"""Sanity checks for the seeded database.

Usage:
    uv run python -m shopdesk.db.verify          # check edge-case orders, FKs, A9007 return/refund
    uv run python -m shopdesk.db.verify --hash   # print a SHA-256 of the full DB contents

Compare two --hash outputs (seed, hash, seed again, hash) to prove the seed is reproducible.
Exits with status 1 if any check fails.
"""

from __future__ import annotations

import argparse
import hashlib
import sqlite3
import sys
from datetime import date
from pathlib import Path

from shopdesk.db.seed import DEFAULT_DB_PATH, REFERENCE_DATE

# Days between delivered_at and REFERENCE_DATE; None = not delivered.
EXPECTED_DAYS_AGO = {
    "A9001": 10, "A9002": 35, "A9003": 8, "A9004": 14, "A9005": 3,
    "A9006": None, "A9007": 4, "A9008": 3, "A9009": None, "A9010": 30,
}


def db_hash(conn: sqlite3.Connection) -> str:
    return hashlib.sha256("\n".join(conn.iterdump()).encode()).hexdigest()


def check(conn: sqlite3.Connection) -> bool:
    all_ok = True
    print(f"{'id':6} {'cust':5} {'item':20} {'category':12} {'amt':>6} {'status':10} "
          f"{'delivered_at':20} {'days_ago':>8} {'expected':>8}  ok")
    for oid, cid, item, cat, amt, st, dl in conn.execute(
            "SELECT id, customer_id, item, category, amount_inr, status, delivered_at "
            "FROM orders WHERE id LIKE 'A9%' ORDER BY id"):
        ago = (REFERENCE_DATE - date.fromisoformat(dl[:10])).days if dl else None
        ok = ago == EXPECTED_DAYS_AGO.get(oid, "missing")
        all_ok &= ok
        print(f"{oid:6} {cid:5} {item:20} {cat:12} {amt:>6} {st:10} {str(dl):20} "
              f"{str(ago):>8} {str(EXPECTED_DAYS_AGO.get(oid)):>8}  {'OK' if ok else 'MISMATCH'}")

    # Cross-check the two boundary cases with SQLite's own date arithmetic.
    print(f"\nSQLite cross-check (julianday vs {REFERENCE_DATE}):")
    for oid, days in conn.execute(
            "SELECT id, CAST(julianday(?) - julianday(date(delivered_at)) AS INTEGER) "
            "FROM orders WHERE id IN ('A9004', 'A9010') ORDER BY id", (REFERENCE_DATE.isoformat(),)):
        ok = days == EXPECTED_DAYS_AGO[oid]
        all_ok &= ok
        print(f"  {oid} {days} days  {'OK' if ok else 'MISMATCH'}")

    returns = conn.execute("SELECT id, status FROM returns WHERE order_id = 'A9007'").fetchall()
    refunds = conn.execute(
        "SELECT id, amount_inr, idempotency_key, status FROM refunds WHERE order_id = 'A9007'").fetchall()
    ok = returns == [("R0001", "received")] and refunds == [("F0001", 4999, "seed-A9007", "issued")]
    all_ok &= ok
    print(f"\nA9007 return {returns}, refund {refunds}  {'OK' if ok else 'MISMATCH'}")

    fk = conn.execute("PRAGMA foreign_key_check").fetchall()
    all_ok &= not fk
    print(f"Foreign key violations: {fk or 'none'}")

    print(f"\nAll checks passed: {all_ok}")
    return all_ok


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify the seeded ShopDesk database.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH, help="database path")
    parser.add_argument("--hash", action="store_true", help="print a SHA-256 of the full contents")
    args = parser.parse_args(argv)

    if not args.db.exists():
        print(f"{args.db} not found. Run: uv run python -m shopdesk.db.seed --reset", file=sys.stderr)
        return 1
    conn = sqlite3.connect(args.db)
    try:
        if args.hash:
            print(db_hash(conn))
            return 0
        return 0 if check(conn) else 1
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
