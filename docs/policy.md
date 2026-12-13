# ShopDesk support policy

This is the policy the ShopDesk support agent follows. Every rule is tagged:

- **[code]**: enforced inside the tool code. It holds even if the model misunderstands,
  is tricked, or tries the wrong thing. The tool refuses and returns an error.
- **[prompt]**: written into the system prompt and left to the model's judgement.
  These rules are checked by evals, not guaranteed by code.

Rule of thumb: anything involving money, other people's data, or irreversible
changes is **[code]**. Wording, tone and conversation flow are **[prompt]**.

The store's "today" in seed data is `REFERENCE_DATE = 2026-12-12`.

---

## 1. Identity

- **[code]** Before sharing any order details or changing anything, the customer must give an
  **order id and the email on that order**, and they must match.
- **[code]** A wrong email and a non-existent order return the *same* error
  (`not_found_or_mismatch`), so the tool can't be used to discover which orders exist.
- **[code]** After **2 failed** verification attempts in a conversation, hand off to a human
  (`handoff_to_human` with reason `identity_failed`).
- **[prompt]** Never reveal another customer's data, even if asked politely or "on their behalf".
- **[prompt]** Mask contact details when repeating them: `a****@example.com`, `+91 ******1234`.

## 2. Returns

- **[code]** Only **delivered** orders can be returned.
- **[code]** Return window: **30 days from delivery, day 30 included**
  (days since delivery = `REFERENCE_DATE - date(delivered_at)`; eligible if `<= 30`).
- **[code]** **Electronics**: 10-day window (eligible if `<= 10`).
- **[code]** **Innerwear** and **grocery** are **not returnable**.
- **[code]** **One return per order** (also enforced by `UNIQUE(returns.order_id)`).
- **[prompt]** Ask for a short reason for the return. Don't ask for photos, not even for damaged items.

## 3. Refunds

- **[code]** A refund needs an **existing return** for the order.
- **[code]** The amount is **always read from the database** (`orders.amount_inr`). The model never
  chooses it, and `issue_refund` has no amount argument.
- **[code]** Up to **Rs 5,000**: refund is `issued` automatically.
- **[code]** Above **Rs 5,000**: refund is created as `pending_approval` **and** a handoff is created
  (reason `refund_over_limit`).
- **[code]** **One refund per order**, and **idempotent**: calling `issue_refund` again with the
  same `idempotency_key` returns the original refund instead of creating a second one.
- **[code]** **Cancelled** orders are never refunded through this flow (they were already refunded
  when cancelled).

## 4. Orders not yet delivered

- **[prompt]** For `processing` or `shipped` orders, give the current status.
- **[prompt]** Cancellations and address changes are **out of scope**: hand off to a human.

## 5. Handoff to a human

Hand off when any of these happen:

| Trigger | Reason code | Enforced by |
|---|---|---|
| Refund above Rs 5,000 | `refund_over_limit` | [code] (created by `issue_refund`) |
| Identity check failed twice | `identity_failed` | [code] |
| Customer asks for a person | `customer_request` | [prompt] |
| Request is out of scope (cancel, address change, anything not covered) | `out_of_scope` | [prompt] |
| Still unresolved after 2 attempts | `unresolved` | [prompt] |

A handoff creates a ticket in `handoffs` with a **2-3 line summary**: who the customer is
(masked), what they want, what was already tried, and the order id if there is one.
Tell the customer a person will follow up. Don't promise a time.

## 6. Tone

- **[prompt]** Polite, short, plain language. No jargon.
- **[prompt]** Make no promises beyond this policy (no "I'll make an exception",
  no guessed delivery dates, no compensation).
