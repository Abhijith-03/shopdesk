"""Create and fill data/shopdesk.db with reproducible fake data.

Usage:
    uv run python -m shopdesk.db.seed --reset

Everything is deterministic: a fixed random seed and a fixed REFERENCE_DATE that acts
as the store's "today". Nothing here reads the real clock, so every run produces the
exact same database.
"""

from __future__ import annotations

import argparse
import random
import sqlite3
import sys
from datetime import datetime, time, timedelta
from pathlib import Path

from shopdesk.settings import get_settings

RANDOM_SEED = 42
# The store's "today" and the DB location come from settings, so the seed data and the
# tools' policy checks always agree on what "N days ago" means.
REFERENCE_DATE = get_settings().reference_date
DEFAULT_DB_PATH = get_settings().db_path
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"

NUM_CUSTOMERS = 50
NUM_RANDOM_ORDERS = 200
ORDER_WINDOW_DAYS = 90
CANCEL_RATE = 0.05

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Arjun", "Rohan", "Karthik", "Siddharth", "Rahul",
    "Vikram", "Nikhil", "Pranav", "Harish", "Manoj", "Suresh", "Imran", "Rajesh",
    "Ananya", "Diya", "Priya", "Kavya", "Meera", "Sneha", "Pooja", "Lakshmi",
    "Divya", "Nandini", "Aishwarya", "Shruti", "Fatima", "Neha", "Deepa", "Riya",
]
LAST_NAMES = [
    "Sharma", "Verma", "Iyer", "Nair", "Reddy", "Patel", "Gupta", "Menon",
    "Rao", "Joshi", "Kulkarni", "Banerjee", "Chatterjee", "Pillai", "Singh",
    "Khan", "Das", "Mehta", "Krishnan", "Subramaniam", "Desai", "Bhat",
]
CITIES = [
    "Mumbai", "Delhi", "Bengaluru", "Chennai", "Hyderabad", "Kolkata", "Pune",
    "Ahmedabad", "Jaipur", "Kochi", "Coimbatore", "Lucknow", "Indore", "Chandigarh",
]

# (item, category, possible prices in INR)
CATALOG = [
    ("Running shoes",       "footwear",    [2499, 2999, 3499]),
    ("Leather sandals",     "footwear",    [899, 1299, 1899]),
    ("Cotton kurta",        "clothing",    [999, 1499, 1799]),
    ("Denim jacket",        "clothing",    [2499, 2999, 3499]),
    ("Wireless earbuds",    "electronics", [1999, 2999, 4299]),
    ("Smartwatch",          "electronics", [3999, 7999, 12999]),
    ("Bluetooth speaker",   "electronics", [1499, 2999, 5499]),
    ("Bedsheet set",        "home",        [799, 1199, 1599]),
    ("Ceramic dinner set",  "home",        [2999, 4999]),
    ("Innerwear pack",      "innerwear",   [499, 799, 999]),
    ("Honey 500g",          "grocery",     [349, 499]),
]


def days_ago(n: int, hour: int = 11, minute: int = 0) -> str:
    """ISO timestamp n days before REFERENCE_DATE at the given time."""
    d = REFERENCE_DATE - timedelta(days=n)
    return datetime.combine(d, time(hour, minute)).isoformat()


def make_customers(rng: random.Random) -> list[tuple]:
    rows, used_emails = [], set()
    for i in range(1, NUM_CUSTOMERS + 1):
        first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
        base = f"{first}.{last}".lower()
        email, n = f"{base}@example.com", 2
        while email in used_emails:
            email, n = f"{base}{n}@example.com", n + 1
        used_emails.add(email)
        phone = f"+91 {rng.choice('6789')}{rng.randint(0, 999_999_999):09d}"
        created = days_ago(rng.randint(100, 700), rng.randint(8, 21), rng.randint(0, 59))
        rows.append((f"C{i:03d}", f"{first} {last}", email, phone, rng.choice(CITIES), created))
    return rows


def make_random_orders(rng: random.Random) -> list[tuple]:
    rows = []
    for i in range(NUM_RANDOM_ORDERS):
        item, category, prices = rng.choice(CATALOG)
        customer_id = f"C{rng.randint(1, NUM_CUSTOMERS):03d}"
        age = rng.randint(0, ORDER_WINDOW_DAYS - 1)
        ordered_at = days_ago(age, rng.randint(8, 22), rng.randint(0, 59))
        delivered_at = None
        if rng.random() < CANCEL_RATE:
            status = "cancelled"
        elif age <= 2:
            status = "processing"
        elif age <= 5:
            status = "shipped"
        else:
            status = "delivered"
            # Delivered 2-5 days after ordering; age >= 6, so always in the past.
            delivered_at = days_ago(age - rng.randint(2, 5), rng.randint(10, 19), rng.randint(0, 59))
        rows.append((f"A{1001 + i}", customer_id, item, category, rng.choice(prices),
                     status, ordered_at, delivered_at))
    return rows


def make_edge_case_orders() -> list[tuple]:
    """Hand-made orders that each exercise one policy rule. See docs/tools.md."""
    def delivered(oid, cid, item, cat, amt, d_ago):
        return (oid, cid, item, cat, amt, "delivered", days_ago(d_ago + 3, 10), days_ago(d_ago, 14))

    return [
        delivered("A9001", "C001", "Running shoes",      "footwear",    3200, 10),  # clean return
        delivered("A9002", "C001", "Running shoes",      "footwear",    3400, 35),  # same item, out of window
        delivered("A9003", "C002", "Smartwatch",         "electronics", 12500, 8),  # over refund limit
        delivered("A9004", "C003", "Wireless earbuds",   "electronics", 4200, 14),  # electronics window closed
        delivered("A9005", "C004", "Innerwear pack",     "innerwear",   800, 3),    # non-returnable
        ("A9006", "C005", "Denim jacket", "clothing", 2900, "cancelled", days_ago(6, 10), None),
        delivered("A9007", "C006", "Ceramic dinner set", "home",        4999, 4),   # already refunded
        delivered("A9008", "C007", "Bluetooth speaker",  "electronics", 5001, 3),   # just over the limit
        ("A9009", "C008", "Cotton kurta", "clothing", 1500, "shipped", days_ago(4, 10), None),
        delivered("A9010", "C009", "Leather sandals",    "footwear",    1900, 30),  # day-30 boundary
    ]


def seed(db_path: Path) -> sqlite3.Connection:
    rng = random.Random(RANDOM_SEED)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

    with conn:  # one transaction: all or nothing
        conn.executemany("INSERT INTO customers VALUES (?,?,?,?,?,?)", make_customers(rng))
        conn.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?)",
                         make_random_orders(rng) + make_edge_case_orders())
        # A9007 already has a return and an issued refund.
        conn.execute("INSERT INTO returns VALUES (?,?,?,?,?)",
                     ("R0001", "A9007", "Two plates arrived cracked", "received", days_ago(3, 12)))
        conn.execute("INSERT INTO refunds VALUES (?,?,?,?,?,?)",
                     ("F0001", "A9007", 4999, "seed-A9007", "issued", days_ago(2, 15)))
    return conn


def print_summary(conn: sqlite3.Connection) -> None:
    print(f"Seeded database (REFERENCE_DATE = {REFERENCE_DATE.isoformat()}, seed = {RANDOM_SEED})")
    print("\nRows per table:")
    for table in ("customers", "orders", "returns", "refunds", "handoffs", "conversations"):
        (count,) = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()
        print(f"  {table:<10} {count:>4}")
    print("\nOrders by status:")
    for status, count in conn.execute(
        "SELECT status, COUNT(*) FROM orders GROUP BY status ORDER BY status"
    ):
        print(f"  {status:<10} {count:>4}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create and seed the ShopDesk SQLite database.")
    parser.add_argument("--reset", action="store_true",
                        help="delete the existing database file and recreate it")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH,
                        help=f"database path (default: {DEFAULT_DB_PATH})")
    args = parser.parse_args(argv)

    if args.db.exists():
        if not args.reset:
            print(f"{args.db} already exists. Re-run with --reset to recreate it.", file=sys.stderr)
            return 1
        args.db.unlink()

    conn = seed(args.db)
    try:
        print_summary(conn)
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
