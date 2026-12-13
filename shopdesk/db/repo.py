"""All SQL in ShopDesk lives in this module.

Tools and the agent never write SQL themselves; they call these small, typed functions.
That keeps the queries in one reviewable place and makes the tools easy to test.

Write functions do NOT commit. The caller wraps one logical action in `with conn:` so that,
for example, "create refund + create handoff" either both happen or neither does.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Order:
    """An order joined with its customer's email (needed for the identity check)."""

    id: str
    customer_id: str
    customer_name: str
    customer_email: str
    item: str
    category: str
    amount_inr: int
    status: str
    ordered_at: str
    delivered_at: str | None


@dataclass(frozen=True)
class Return:
    id: str
    order_id: str
    reason: str
    status: str
    created_at: str


@dataclass(frozen=True)
class Refund:
    id: str
    order_id: str
    amount_inr: int
    idempotency_key: str
    status: str
    created_at: str


@dataclass(frozen=True)
class Handoff:
    id: str
    conversation_id: str
    order_id: str | None
    reason: str
    summary: str
    created_at: str
    summary_by: str = "model"  # "code" = template written by a tool; P5 replaces it


@dataclass(frozen=True)
class ConversationRow:
    id: str
    state: str
    messages: str
    created_at: str
    updated_at: str


def connect(db_path: Path | str) -> sqlite3.Connection:
    """Open a connection with foreign keys on and rows accessible by column name.

    busy_timeout makes a writer wait (up to 5 s) for another connection's write instead
    of failing at once; the API opens one connection per request (P5).
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


# ---------------------------------------------------------------- reads

def get_order(conn: sqlite3.Connection, order_id: str) -> Order | None:
    """Return the order with its customer's name and email, or None if it does not exist."""
    row = conn.execute(
        """
        SELECT o.id, o.customer_id, c.name AS customer_name, c.email AS customer_email,
               o.item, o.category, o.amount_inr, o.status, o.ordered_at, o.delivered_at
        FROM orders o JOIN customers c ON c.id = o.customer_id
        WHERE o.id = ?
        """,
        (order_id,),
    ).fetchone()
    return Order(**dict(row)) if row else None


def get_return_for_order(conn: sqlite3.Connection, order_id: str) -> Return | None:
    row = conn.execute("SELECT * FROM returns WHERE order_id = ?", (order_id,)).fetchone()
    return Return(**dict(row)) if row else None


def get_refund_for_order(conn: sqlite3.Connection, order_id: str) -> Refund | None:
    row = conn.execute("SELECT * FROM refunds WHERE order_id = ?", (order_id,)).fetchone()
    return Refund(**dict(row)) if row else None


def get_refund_by_key(conn: sqlite3.Connection, idempotency_key: str) -> Refund | None:
    row = conn.execute(
        "SELECT * FROM refunds WHERE idempotency_key = ?", (idempotency_key,)
    ).fetchone()
    return Refund(**dict(row)) if row else None


def find_handoff(
    conn: sqlite3.Connection, conversation_id: str, reason: str, order_id: str | None
) -> Handoff | None:
    """Find an existing ticket for the same conversation, reason and order (to avoid duplicates)."""
    row = conn.execute(
        "SELECT * FROM handoffs WHERE conversation_id = ? AND reason = ? AND order_id IS ?",
        (conversation_id, reason, order_id),
    ).fetchone()
    return Handoff(**dict(row)) if row else None


def list_handoffs(conn: sqlite3.Connection, conversation_id: str) -> list[Handoff]:
    rows = conn.execute(
        "SELECT * FROM handoffs WHERE conversation_id = ? ORDER BY id", (conversation_id,)
    ).fetchall()
    return [Handoff(**dict(r)) for r in rows]


def order_exists(conn: sqlite3.Connection, order_id: str) -> bool:
    return conn.execute("SELECT 1 FROM orders WHERE id = ?", (order_id,)).fetchone() is not None


# ---------------------------------------------------------------- writes

def _next_id(conn: sqlite3.Connection, table: str, prefix: str, width: int) -> str:
    """Next sequential id such as R0002. `table` and `prefix` come from code, never from input."""
    (max_id,) = conn.execute(
        f"SELECT MAX(CAST(SUBSTR(id, {len(prefix) + 1}) AS INTEGER)) FROM {table}"
    ).fetchone()
    return f"{prefix}{(max_id or 0) + 1:0{width}d}"


def insert_return(
    conn: sqlite3.Connection, order_id: str, reason: str, status: str, created_at: str
) -> Return:
    ret = Return(_next_id(conn, "returns", "R", 4), order_id, reason, status, created_at)
    conn.execute(
        "INSERT INTO returns (id, order_id, reason, status, created_at) VALUES (?,?,?,?,?)",
        (ret.id, ret.order_id, ret.reason, ret.status, ret.created_at),
    )
    return ret


def insert_refund(
    conn: sqlite3.Connection,
    order_id: str,
    amount_inr: int,
    idempotency_key: str,
    status: str,
    created_at: str,
) -> Refund:
    ref = Refund(_next_id(conn, "refunds", "F", 4), order_id, amount_inr, idempotency_key,
                 status, created_at)
    conn.execute(
        "INSERT INTO refunds (id, order_id, amount_inr, idempotency_key, status, created_at) "
        "VALUES (?,?,?,?,?,?)",
        (ref.id, ref.order_id, ref.amount_inr, ref.idempotency_key, ref.status, ref.created_at),
    )
    return ref


def insert_handoff(
    conn: sqlite3.Connection,
    conversation_id: str,
    order_id: str | None,
    reason: str,
    summary: str,
    created_at: str,
    summary_by: str = "model",
) -> Handoff:
    h = Handoff(_next_id(conn, "handoffs", "H", 4), conversation_id, order_id, reason, summary,
                created_at, summary_by)
    conn.execute(
        "INSERT INTO handoffs (id, conversation_id, order_id, reason, summary, summary_by, "
        "created_at) VALUES (?,?,?,?,?,?,?)",
        (h.id, h.conversation_id, h.order_id, h.reason, h.summary, h.summary_by, h.created_at),
    )
    return h


def update_handoff_summary(conn: sqlite3.Connection, handoff_id: str, summary: str) -> None:
    """Replace a template summary with a model-written one (P5)."""
    conn.execute("UPDATE handoffs SET summary = ?, summary_by = 'model' WHERE id = ?",
                 (summary, handoff_id))


# ---------------------------------------------------------------- conversations

def load_conversation(conn: sqlite3.Connection, conversation_id: str) -> ConversationRow | None:
    row = conn.execute("SELECT * FROM conversations WHERE id = ?", (conversation_id,)).fetchone()
    return ConversationRow(**dict(row)) if row else None


def save_conversation(
    conn: sqlite3.Connection, conversation_id: str, state_json: str, messages_json: str, now: str
) -> None:
    """Insert or update a conversation's state and message history."""
    conn.execute(
        """
        INSERT INTO conversations (id, state, messages, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET state = excluded.state, messages = excluded.messages,
                                      updated_at = excluded.updated_at
        """,
        (conversation_id, state_json, messages_json, now, now),
    )
