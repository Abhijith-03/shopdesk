-- ShopDesk database schema (SQLite).
-- Dates/times are stored as ISO-8601 TEXT (e.g. '2026-12-02' or '2026-12-02T10:15:00').
-- Money is stored as INTEGER rupees (amount_inr) to avoid floating-point rounding.

PRAGMA foreign_keys = ON;

-- customers: people who buy from the store. The email is what we use to verify identity.
CREATE TABLE IF NOT EXISTS customers (
    id          TEXT PRIMARY KEY,               -- C001, C002, ...
    name        TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,
    phone       TEXT NOT NULL,
    city        TEXT NOT NULL,
    created_at  TEXT NOT NULL
);

-- orders: one row per order (one item per order, to keep things simple).
CREATE TABLE IF NOT EXISTS orders (
    id            TEXT PRIMARY KEY,             -- A1001, A1002, ... (edge cases: A9001...)
    customer_id   TEXT NOT NULL REFERENCES customers(id),
    item          TEXT NOT NULL,
    category      TEXT NOT NULL
                  CHECK (category IN ('footwear','clothing','electronics','home','innerwear','grocery')),
    amount_inr    INTEGER NOT NULL CHECK (amount_inr > 0),
    status        TEXT NOT NULL
                  CHECK (status IN ('processing','shipped','delivered','cancelled')),
    ordered_at    TEXT NOT NULL,
    delivered_at  TEXT,                         -- NULL unless status = 'delivered'
    CHECK ((status = 'delivered') = (delivered_at IS NOT NULL))
);

-- returns: a customer's request to send an item back. At most one return per order.
CREATE TABLE IF NOT EXISTS returns (
    id          TEXT PRIMARY KEY,               -- R0001, R0002, ...
    order_id    TEXT NOT NULL UNIQUE REFERENCES orders(id),
    reason      TEXT NOT NULL,
    status      TEXT NOT NULL CHECK (status IN ('requested','received','rejected')),
    created_at  TEXT NOT NULL
);

-- refunds: money going back to the customer. The amount is copied from the order by code,
-- never chosen by the model. idempotency_key makes "issue refund" safe to retry, and
-- UNIQUE(order_id) is a last line of defence for "one refund per order" (the tool checks first).
CREATE TABLE IF NOT EXISTS refunds (
    id               TEXT PRIMARY KEY,          -- F0001, F0002, ...
    order_id         TEXT NOT NULL UNIQUE REFERENCES orders(id),
    amount_inr       INTEGER NOT NULL CHECK (amount_inr > 0),
    idempotency_key  TEXT NOT NULL UNIQUE,
    status           TEXT NOT NULL CHECK (status IN ('issued','pending_approval')),
    created_at       TEXT NOT NULL
);

-- handoffs: tickets for a human agent when the bot must not or cannot resolve something.
CREATE TABLE IF NOT EXISTS handoffs (
    id               TEXT PRIMARY KEY,          -- H0001, H0002, ...
    conversation_id  TEXT NOT NULL,
    order_id         TEXT REFERENCES orders(id),  -- nullable: not every handoff is about an order
    reason           TEXT NOT NULL,
    summary          TEXT NOT NULL,
    summary_by       TEXT NOT NULL DEFAULT 'model',  -- 'model' or 'code' (template, P5 rewrites)
    created_at       TEXT NOT NULL
);

-- conversations: one row per chat. state = ConversationState as JSON (who is verified,
-- failed attempts); messages = the model message history as JSON, so a chat can resume.
CREATE TABLE IF NOT EXISTS conversations (
    id          TEXT PRIMARY KEY,
    state       TEXT NOT NULL,                  -- JSON
    messages    TEXT NOT NULL,                  -- JSON (Pydantic AI message history)
    created_at  TEXT NOT NULL,
    updated_at  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_orders_customer       ON orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_handoffs_conversation ON handoffs(conversation_id);
