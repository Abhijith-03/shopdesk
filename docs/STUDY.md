# ShopDesk study guide

One section per phase. Each lists the files built, what they do, the design decisions most
likely to come up in an interview (with the alternative not chosen), and practice questions.

---

## P1 · Agent core

### Files

| File | What it does |
| --- | --- |
| `shopdesk/settings.py` | All tunables in one `pydantic-settings` class (`SHOPDESK_*` env vars): models, DB path, `reference_date` ("today"), per-turn caps, policy limits. `get_settings()` loads `.env` first (it overrides the OS environment). |
| `shopdesk/db/schema.sql` | Six tables. Money is integer rupees. `UNIQUE(returns.order_id)`, `UNIQUE(refunds.order_id)` and `UNIQUE(refunds.idempotency_key)` back up the tool checks at the database level. |
| `shopdesk/db/seed.py` | Deterministic data: seed 42, dates relative to `reference_date`, 50 customers, 200 random orders, the 10 edge-case orders, A9007's existing return and refund. |
| `shopdesk/db/repo.py` | Every SQL statement. Small typed functions that return frozen dataclasses. Writes do not commit; callers group them in `with conn:` transactions. |
| `shopdesk/agent/state.py` | `ConversationState`: which customers are verified, failed attempts, lock flag. JSON round-trip for the `conversations` table. |
| `shopdesk/agent/deps.py` | `Deps` given to every tool: connection, state, settings, and an injected clock frozen at noon on the reference date. |
| `shopdesk/agent/tools.py` | The five tools as plain functions. Pydantic argument models → identity check → policy check → DB → dict result. Errors are `{"error", "message"}` dicts, never exceptions. |
| `shopdesk/agent/prompts.py` | The system prompt with `PROMPT_VERSION`. It holds the [prompt] rules and a summary of the [code] rules, filled from settings so the prompt and the code agree on numbers. |
| `shopdesk/agent/agent.py` | `build_agent()`: a Pydantic AI `Agent` with async tool wrappers and `safe_call`. `ChatSession`: one conversation, with the tool-call cap through `UsageLimits`, persistence and tool-call records. |
| `shopdesk/cli.py` | Interactive chat that prints tool calls dimmed. |
| `scripts/run_a9001.py` | Scripted A9001 conversation against a real model on a temp copy of the DB; writes the transcript under `runs/`. |
| `scripts/keep_runs.py` | Force-adds the run folders listed in `runs/keep.txt` to git. |
| `tests/` | 69 pytest tests. Each [code] rule has a pass and a fail case. Seed determinism. Agent wiring with a scripted `FunctionModel`. |

### Design decisions

1. **Policy in tool code, not only in the prompt.** Each write tool re-checks identity and
   eligibility itself (for example, `create_return` does not trust an earlier
   `check_return_eligibility`). *Alternative:* rely on the prompt and a sequence the model
   follows. *Why not:* prompts are suggestions. A confused or prompt-injected model would
   break them, and you could not unit-test them.
2. **No `amount` argument on `issue_refund`; idempotency key plus DB `UNIQUE` constraints.**
   *Alternative:* let the model pass the amount and validate it against the order. *Why
   not:* that still needs the check, and it invites "refund me ₹10,000". With no argument,
   the attack has nowhere to go. The `UNIQUE` constraints are the last line of defence
   against races; the tool's own checks give friendly errors first.
3. **Same error for unknown order and wrong email; identity tracked per customer in code.**
   *Alternative:* "order not found" vs "email doesn't match". *Why not:* the difference lets
   an attacker enumerate valid order ids. `verified_customer_ids` (not a bare boolean)
   stops someone who verified order A from acting on customer B's order.

Also worth knowing: the tool wrappers are `async` because Pydantic AI runs sync tools in
worker threads, and a `sqlite3` connection is tied to its thread. A test caught this
(`test_parallel_tool_calls_in_one_response`).

### Interview questions

- **Q: How do you stop the LLM from refunding the wrong amount?**
  A: The tool has no amount parameter. The amount is read from `orders.amount_inr`, the
  limit check is in code, and over-limit refunds are created as `pending_approval` with a
  handoff in the same transaction.
- **Q: What happens if the model retries `issue_refund` after a timeout?**
  A: Same idempotency key → the original refund is returned with `replayed: true`. A
  different key on a refunded order → `already_exists`. Both cases are backed by
  `UNIQUE(order_id)` and `UNIQUE(idempotency_key)`.
- **Q: How do you test an agent without paying for model calls?**
  A: Test the tools as plain functions (most of the logic lives there). Test the wiring
  with Pydantic AI's `FunctionModel`, which scripts the model's responses. Real-model
  behaviour is measured with evals (P2), not unit tests.
