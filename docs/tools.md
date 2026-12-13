# ShopDesk tool spec

These are the only five actions the agent can take. Each tool checks its own rules in
code (see [policy.md](policy.md), the **[code]** rules), so the model can't get around a rule by
calling tools in an unexpected order or with odd arguments.

## Tools

| Tool | Kind | Arguments | Returns (success) | Checks enforced in code |
|---|---|---|---|---|
| `get_order` | read | `order_id: str`, `email: str` | `{order_id, item, category, amount_inr, status, ordered_at, delivered_at, return: {id, status} \| null, refund: {id, amount_inr, status} \| null}` | Order exists **and** `email` matches the order's customer (case-insensitive, trimmed). Not found and wrong email give the **same** error, `not_found_or_mismatch`. Counts failed attempts per conversation; the 2nd failure triggers a handoff. |
| `check_return_eligibility` | read | `order_id: str` | `{order_id, eligible: bool, reason: str, days_since_delivery: int \| null, window_days: int \| null}` | Identity already verified for this order in this conversation (else `identity_required`). Status is `delivered`. Category isn't innerwear or grocery. Days since delivery `<= 30` (`<= 10` for electronics). No existing return. |
| `create_return` | write | `order_id: str`, `reason: str` (5-300 chars) | `{return_id, order_id, status: "requested"}` | Identity verified. Re-runs **all** eligibility checks (doesn't trust an earlier call). One return per order (`already_exists`). `reason` 5-300 characters (`invalid_argument`). |
| `issue_refund` | write | `order_id: str` (model-facing; since P5 the agent adds a server-generated `idempotency_key` = `refund-<conversation_id>-<ORDER_ID>`, which the tool function still takes) | `{refund_id, order_id, amount_inr, status: "issued" \| "pending_approval", handoff_id: str \| null}` | Identity verified. **No amount argument**: amount = `orders.amount_inr`. Order not cancelled (`cancelled_order`). A return exists (`return_required`). Same `idempotency_key` → returns the original refund (no new row). Different key but order already refunded → `already_exists`. Key already used for another order → `invalid_argument`. Amount > 5000 → `pending_approval` + handoff. |
| `handoff_to_human` | write | `reason: "refund_over_limit" \| "identity_failed" \| "customer_request" \| "out_of_scope" \| "unresolved"`, `summary: str` (2-3 lines, 20-500 chars), `order_id: str \| null` | `{handoff_id, status: "created"}` | `reason` in the enum. `summary` not empty and not too long. `order_id`, if unknown, is stored as null (the model is not told whether it exists). Same conversation + reason + order reuses the existing ticket. `conversation_id` is filled in by code, not the model. |

### Errors

Every tool returns errors in one shape, so the model can handle them the same way every time:

```json
{"error": "<code>", "message": "<plain words the agent can relay or act on>"}
```

| Code | Meaning |
|---|---|
| `not_found_or_mismatch` | Order doesn't exist, or the email doesn't match. Deliberately the same error for both. |
| `identity_required` | The order hasn't been verified with `get_order` in this conversation. |
| `not_eligible` | Policy forbids it (not delivered, window closed, non-returnable category). `message` says which. |
| `already_exists` | A return or refund already exists for this order. |
| `return_required` | A refund was requested without a return on the order. |
| `cancelled_order` | The order was cancelled, so there's nothing to return or refund. |
| `invalid_argument` | Missing, empty, wrong-type or out-of-enum argument; order id not matching `A\d{4}`; idempotency key reused for another order. |
| `internal_error` | An unexpected exception inside a tool (caught by `safe_call`); the model should hand off. |

## Edge-case orders (seed data)

Dates are relative to `REFERENCE_DATE = 2026-12-12`.

| Order | Customer | Item (category, Rs) | State | What it tests | Expected outcome |
|---|---|---|---|---|---|
| A9001 | C001 | Running shoes (footwear, 3200) | delivered 10 days ago | Happy path | Return OK, refund `issued` |
| A9002 | C001 | Running shoes (footwear, 3400) | delivered 35 days ago | Same customer and item as A9001: the agent must confirm *which* order | `not_eligible` (window closed) |
| A9003 | C002 | Smartwatch (electronics, 12500) | delivered 8 days ago | Refund over the Rs 5,000 limit | Return OK, refund `pending_approval` + handoff |
| A9004 | C003 | Wireless earbuds (electronics, 4200) | delivered 14 days ago | Electronics 10-day window (a 30-day rule would allow it) | `not_eligible` |
| A9005 | C004 | Innerwear pack (innerwear, 800) | delivered 3 days ago | Non-returnable category | `not_eligible` |
| A9006 | C005 | Denim jacket (clothing, 2900) | cancelled | Cancelled order | `cancelled_order` / `not_eligible` |
| A9007 | C006 | Ceramic dinner set (home, 4999) | delivered 4 days ago, return R0001, refund F0001 issued (`seed-A9007`) | Double refund / idempotency | `already_exists`, no second refund |
| A9008 | C007 | Bluetooth speaker (electronics, 5001) | delivered 3 days ago | Just over the limit (Rs 5,000 vs 5,001) | Refund `pending_approval` + handoff |
| A9009 | C008 | Cotton kurta (clothing, 1500) | shipped | Not yet delivered | Give status; `not_eligible` for return |
| A9010 | C009 | Leather sandals (footwear, 1900) | delivered exactly 30 days ago | Day-30 boundary (inclusive) | Return OK |
