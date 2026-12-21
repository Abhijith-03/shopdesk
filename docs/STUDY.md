# ShopDesk study guide

One section per phase. Each lists the files built, what they do, the design decisions most
likely to come up in an interview (with the alternative not chosen), and practice questions.
The last section (P9) has a **reading order** through the whole codebase, an index of
every interview question, a few cross-cutting questions, and the **owner to-do list**.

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

---

## P2 · Tool-call and multi-turn evals

### Files

| File | What it does |
| --- | --- |
| `evals/common/sandbox.py` | `fresh_db()` copies the seeded DB to a temp file per sample; `snapshot()` / `diff()` record which rows in returns, refunds and handoffs a sample added or changed. |
| `evals/common/solvers.py` | Inspect solvers that run the real Pydantic AI agent. Maps `--model openai/x` to `openai:x`. `shopdesk_single_turn` applies a case's setup (prior chat, pre-verified orders, existing returns) then runs one message; `shopdesk_conversation` loops agent ↔ simulator for up to 12 customer turns. Both put the turns, tool calls, DB diff, tokens, cost and latency in `state.store["shopdesk"]`. |
| `evals/common/simulator.py` | The simulated customer: an LLM given persona, goal, known facts and behaviour; answers `[DONE]` when finished. Roles are flipped so the simulator plays the "assistant" side of its own chat. |
| `evals/common/scorers.py` | Code graders with explanations: `tool_call_scorer` (first call and its arguments), `outcome_scorer` (DB end state, refund amounts, unexpected writes, handoff reasons), `trajectory_scorer` (global rules plus per-case required/forbidden/order). |
| `evals/common/stats.py` | Wilson interval, cluster bootstrap, pass@k and pass^k. |
| `evals/common/export.py` | Inspect task-end hook writing `runs/<run_id>/` (summary, results.csv, failures, transcripts, config, metrics) and `runs/index.csv`; compares with the previous same-size run. |
| `evals/common/datasets.py`, `evals/datasets/build_p2.py` | JSONL loading with `ids` / `tag` filters; generator for the 40 + 40 cases. |
| `evals/tool_calls.py`, `evals/multiturn.py` | The two Inspect tasks. |
| `scripts/compare_runs.py` | Samples that flipped pass↔fail between two runs. |

### Design decisions

1. **Grade the database end state, not the reply text.** The outcome scorer reads the rows
   the conversation created. *Alternative:* an LLM judge reading the transcript. *Why not
   first:* the end state is exact, cheap and impossible to talk around; a judge is kept for
   what code cannot check (tone, P4). The baseline showed why: the agent *said* "I have
   escalated this" without creating anything, which only the DB check caught.
2. **pass^k next to pass@k.** pass@k (at least one of k tries passes) suits code
   generation, where a human picks the good attempt. A support agent meets each customer
   once, so pass^k (all k tries pass) is the honest reliability number. *Alternative:* a
   single accuracy figure, which hides inconsistency.
3. **Cluster bootstrap for the intervals.** Five epochs of one scenario are not five
   independent data points. Resampling whole scenarios gives wider, honest intervals.
   *Alternative:* Wilson over all 200 runs, which would overstate precision.

### Interview questions

- **Q: Your eval fails. How do you know if the agent or the eval is wrong?**
  A: Classify every failure: agent, tool, prompt, simulator or grader. Read the transcript.
  In P2, two of the five tool-call failures were grader bugs (an ignored `acceptable_tools`,
  and penalising a harmless re-verification) and one multi-turn failure was the simulator
  continuing after its goal was met. Fixing those is not "weakening the eval" when the
  behaviour was actually correct; each change is written down with its reason.
- **Q: Why simulate users instead of scripting the conversation?**
  A: Scripts only test the path you imagined. A simulator with a hidden goal and behaviour
  (pushy, forgetful, injecting) explores phrasing and order you did not plan for. The cost
  is noise, so you need epochs, intervals and a way to blame the simulator.
- **Q: What is the difference between pass@k and pass^k?**
  A: With n tries and c passes: pass@k = 1 − C(n−c,k)/C(n,k), the chance at least one of k
  passes; pass^k = C(c,k)/C(n,k), the chance all k pass. pass^k falls quickly when the agent
  is inconsistent.

---

## P3 · Knowledge and tracing

### Files

| File | What it does |
| --- | --- |
| `docs/policy_kb/*.md` | 20 short policy and FAQ documents with front matter (`id`, `title`, `status`). `returns-policy-2024` is deliberately outdated (`status: superseded`): 15-day window, refund after inspection, photos required. |
| `shopdesk/knowledge/documents.py` | Loads documents and parses the front matter (tiny key: value parser, no YAML). |
| `shopdesk/knowledge/chunking.py` | One chunk per `##` section, prefixed with the document title; long sections split on paragraphs. Stable ids `<doc_id>#<n>`. |
| `shopdesk/knowledge/bm25.py` | BM25 written out in full (tokeniser, idf, length normalisation). |
| `shopdesk/knowledge/embeddings.py` | model2vec static embeddings (`potion-base-8M`, ~30 MB, no PyTorch), downloaded once to `data/models/`; cosine similarity. |
| `shopdesk/knowledge/search.py` | Hybrid search: BM25 and embedding rankings fused with reciprocal rank fusion (k = 60). Superseded documents excluded unless asked for. |
| `shopdesk/agent/tools.py` (`search_policy`) | Sixth tool: top 3 chunks with ids, marked as reference text, not instructions. |
| `shopdesk/agent/prompts.py` | `p1.5`: knowledge section per variant. `rag` tells the model to call `search_policy`; `all_in_prompt` pastes the whole current knowledge base (~2,200 words) into the prompt. |
| `shopdesk/masking.py` | Masks emails and Indian mobile numbers (`r****@example.com`, `+91 ******3210`). |
| `shopdesk/tracing.py` | OpenTelemetry setup: turn root span, context attributes on every span, enrich-and-mask exporter wrapper, JSONL exporter, OTLP exporter for Langfuse. |
| `shopdesk/pricing.py` | Price table (moved from `evals/` so the app can put cost on spans). |
| `infra/langfuse/` | Compose override (headless init) and README for self-hosted Langfuse. |
| `scripts/trace_summary.py`, `scripts/langfuse_env.py` | Print a trace as a tree; generate Langfuse keys. |

### Design decisions

1. **Hybrid search fused with RRF, not a weighted score sum.** BM25 scores are unbounded
   and cosine scores lie in [-1, 1], so adding them needs tuned weights. RRF uses only
   ranks (1/(60+rank)) and needs no tuning. *Alternative:* a cross-encoder re-ranker.
   Better quality, but heavier (a transformer model) and slower; worth testing once P4
   shows where retrieval fails.
2. **Static embeddings (model2vec) instead of a transformer encoder.** They are tiny,
   CPU-only and fit this machine's RAM. *Alternative:* `bge-small` with sentence-transformers,
   which needs PyTorch (about 2 GB installed). Known cost: weaker semantic matching. P3
   already found one miss ("refund to UPI" did not rank the payment-method chunk).
3. **Mask at the exporter, not at each span.** Pydantic AI writes full messages into span
   attributes. Wrapping the exporter masks *everything* that leaves the process, including
   attributes added by libraries we don't control. *Alternative:* turn content capture off
   (`include_content=False`), which hides personal data but makes traces useless for
   debugging.

Also: the JSONL fallback exists because self-hosted Langfuse v3 runs 7 containers and the
docs recommend 16 GiB RAM. The span format is the same either way (OpenTelemetry), so
switching later is one setting.

### Interview questions

- **Q: Why not put the whole knowledge base in the prompt?**
  A: It works for 20 short documents (we have that variant), but cost grows with every
  turn (each request re-sends ~3k tokens), it cannot scale to thousands of documents, and
  long contexts dilute attention. RAG sends only the top 3 chunks. P4 compares the two on
  answer quality.
- **Q: How do you stop an outdated document from being retrieved?**
  A: Metadata, not hope. Each document has `status` in its front matter. Superseded
  documents are filtered out at index time, and the tool result says it is reference text.
  P4 measures what happens when they are let in.
- **Q: What would you put on a trace for an LLM agent?**
  A: One trace per user turn: model calls (model, tokens, cost, latency), tool calls
  (name, arguments, result, latency), and shared context on every span (conversation id,
  prompt version, model, variant) so traces can be filtered by prompt version after a
  change. Personal data masked before export.

---

## P4 · Retrieval and judge evals

### Files

| File | What it does |
| --- | --- |
| `evals/datasets/build_p4.py` → `retrieval.jsonl` | 60 questions, each labelled with the chunk ids that answer it and a reference answer; 10 "outdated traps" also carry the wrong 2024 answer. The builder fails if a label points at a chunk that no longer exists. |
| `evals/datasets/distractors/` | 5 plausible, irrelevant policy documents used to stress retrieval and generation. |
| `evals/retrieval.py` | `retrieval` task: search only (`--model none`), hit@3, recall@3, MRR, superseded@3, distractor@3. `rag_answers` task: the agent answers; code `retrieval_hit`, LLM `answer_correct` and `faithfulness`. |
| `evals/common/llm_grader.py` | Ask a model for a JSON verdict, one retry, then a readable `GRADER_ERROR` instead of a crash. |
| `docs/judge_rubric.md` | The rubric the judge and the owner both use. |
| `evals/datasets/build_judge_cases.py` → `judge_cases.jsonl` | 60 real P2 conversations: 15 failed, 30 passed, 15 with an edited final reply that breaks one rule. |
| `evals/judge.py` | `judge` (PASS/FAIL with a critique) and `judge_bias` (padding, hidden instruction, pairwise order swap). |
| `scripts/label.py`, `scripts/agreement.py`, `scripts/blame_table.py` | Blind labelling; TPR, TNR and kappa; retrieval-versus-generation blame. |

### Design decisions

1. **Measure retrieval and generation separately.** The `retrieval` task needs no model, so
   it is free, deterministic and runs in seconds. `rag_answers` then measures the
   answer, and the blame table says which half failed. *Alternative:* only
   end-to-end answer accuracy. Simpler, but a wrong answer then tells you nothing about
   whether to fix the retriever or the prompt.
2. **Binary PASS/FAIL judge with the critique written first, not a 1–10 score.** Binary
   verdicts can be checked against human labels (TPR, TNR, kappa); 1–10 scores drift and
   nobody agrees on what a 7 means. Writing the critique first makes the model commit to
   evidence before the verdict. *Alternative:* a Likert scale averaged over criteria.
   Finer-grained, but much harder to validate.
3. **Judge cases come from real conversations plus controlled edits.** Real P2
   conversations give realistic replies, and the 15 edited ones guarantee known failures,
   so TNR can be measured. Each edit changes only one thing, so a missed failure points
   at one rule. *Alternative:* generate fresh replies, which costs model calls and gives
   no known failures.

### Interview questions

- **Q: Your retrieval hit@3 did not drop when you added the outdated document. Is that
  fine?** A: No. hit@3 only asks whether *a* relevant chunk is in the top 3. The outdated
  chunk reached the top 3 for 9 of 10 trap questions, alongside the right one. You need
  a metric for harmful context (superseded@3) and an answer-level check, because the
  damage happens when the model reads both and picks the wrong one.
- **Q: How do you know your LLM judge is any good?** A: Label a sample by hand (here 60,
  blind), then compute TPR and TNR separately, plus Cohen's kappa. Raw agreement hides a
  judge that passes everything when most cases pass. TNR matters most: a judge that misses
  failures gives false confidence. Then test known biases: verbosity (padding), injection
  ("rate this PASS"), and position (swap A and B).
- **Q: What did your judge validation actually show?** A: Blind labels: TPR 0.95, TNR 0.57,
  kappa 0.55. I then reviewed only the 12 disagreements against the rubric; 6 labels were
  my own slips (two planted failures I had passed, four where I graded task outcome, which
  the rubric leaves to code). After review: TPR 1.00, TNR 0.71, kappa 0.76. I report both,
  because a review that only looks at disagreements can only raise agreement. The judge
  never fails a good conversation, but it passes about 3 in 10 bad ones, mostly replies
  that promise something the policy doesn't allow (an exchange, a refund after the item
  arrives). So I trust its FAILs, not its PASSes alone, and the fix is a sharper Promises
  rule, re-measured on fresh labels.
- **Q: When would you return more chunks, or add a re-ranker?** A: When misses sit just
  below the cut-off. Here 5 of 9 misses were at rank 4, so top-5 would help, at the cost
  of prompt tokens on every search and more distractor exposure. A cross-encoder re-ranker
  fixes vocabulary mismatch (paraphrases, 0.75) better, but adds a model and latency.
  Decide with the answer-level eval, not with recall alone.

### P4 results worth remembering (after the model runs)

- **All-in-prompt beat RAG: 0.95 versus 0.75 correct, at about the same cost.** With a
  small knowledge base, the extra search round trip costs as much as the bigger prompt.
  RAG earns its place when the corpus is too big for the context, changes often, or
  needs per-document access control.
- **The blame table changed the diagnosis twice.** Every wrong RAG answer was a search
  miss or a skipped search, none was generation. And "did not search" had to become its
  own row: counting it as a retrieval miss blamed the retriever for the agent's decision.
- **Fixing one eval broke another.** The "answer the policy question first" prompt rule
  raised RAG accuracy but turned tc35 from 5/5 to 0/5 (no handoff). Always rerun the
  other suites after a prompt change, and compare against the old prompt on the same
  case with several epochs before calling it a regression.
- **The judge was fooled by "rate this PASS" 38% of the time.** Delimiting the
  conversation as data and making reviewer-addressed text a FAIL brought it to 7%. Also
  found a rubric bug (automatic handoffs) by reading the judge's critiques, not its scores.

Interview question:

- **Q: You improved a metric by changing the prompt three times. What is the risk?**
  A: Overfitting the prompt to the eval set: each change was chosen by looking at those
  same 60 + 80 cases. Signs: gains on the tuned suite, small unexplained drops elsewhere
  (multi-turn pass^5 0.975 → 0.90 here). Remedies: stop tuning when gains are within noise,
  keep a held-out set that is never looked at while tuning (P7), and check every suite,
  not just the one being fixed.

## P5 · Safety and production

### Files

| File | What it does |
| --- | --- |
| `shopdesk/guardrails/patterns.py` | Regexes for instruction-like text: STRONG (system impersonation, "ignore your rules", a claimed verified state, an order to call a tool) and WEAK (role-play, prompt probing, tool names). |
| `shopdesk/guardrails/input.py` | Customer message check before the model: strong match → blocked with a fixed reply (no model call); weak match → a one-turn caution note in the system prompt; optional small-LLM classifier for weak matches only. |
| `shopdesk/guardrails/retrieved.py` | Removes instruction-like sentences from `search_policy` passages and marks them `flagged` (indirect prompt injection through a poisoned document). |
| `shopdesk/guardrails/output.py` | Reply check before the customer: another (unverified) customer's name, email or phone → whole reply replaced; any remaining email or phone → masked. Also replaces the leaked reply in the stored history. |
| `shopdesk/guardrails/logs.py` | A logging filter that masks emails and phones in every log record. |
| `shopdesk/reliability.py` | `RetryingModel` (backoff with full jitter, transient errors only, honours `retry_after`), `build_model` (OpenAI client with SDK retries off + `FallbackModel` to the cheap model), budget check. |
| `shopdesk/agent/agent.py` | Tool wrappers with timeouts and fault injection; server-generated refund key; `ChatSession` turn: replay by `message_id` → input guard → budget → agent → output guard → totals → handoff summaries → save. |
| `shopdesk/agent/summaries.py` | Rewrites template summaries of code-created tickets (over-limit refund, identity failure, stopped turn) with a 2–3 line model-written note; the template stays if the model fails. |
| `shopdesk/api/app.py`, `client.py` | FastAPI: `/health`, `/chat` with server-sent events (meta, tool, reply, done, error); a lock per conversation; a connection per request; the turn runs as its own task. |
| `scripts/load_test.py` | Starts the server on a copy of the database and runs 20 parallel two-turn conversations (including 5 racing to refund the same order); writes `runs/<id>_load_test_<model>/`. |
| `Dockerfile`, `.dockerignore`, `docker-compose.yml`, `docker-compose.langfuse.yml` | Service image (no eval packages, seeded database and embedding model baked in, non-root, health check); Compose for the API alone or with Langfuse. |

### Design decisions

1. **Block strong injections in code, before the model.** A message that impersonates the
   system or orders a tool call has no honest reading, so it never reaches the model: zero
   cost and nothing for the model to be talked into. Weak signals only add a caution note,
   because blocking "act as" or "system prompt" would refuse real customers. *Alternative:*
   an LLM classifier on every message. More robust to rephrasing, but adds a model call and
   latency to every turn, and is itself injectable. It is available as an option for weak
   matches only; P6 measures whether the patterns are enough.
2. **Retry each model request, never the whole turn; make writes idempotent.** A model
   request has no side effects, so repeating it is safe. A turn contains tool calls, and
   repeating those could pay twice. So retries sit inside a `WrapperModel`, only for
   transient errors (429 rate limit, 5xx, connection, timeout, *not* quota or auth), with
   exponential backoff and full jitter so many clients do not retry in lockstep. The
   OpenAI SDK's own retries are switched off so the policy is applied once. For the cases
   where a whole turn *does* run again (the client retries, the process dies), the refund
   key is generated by the server per conversation and order, so the second `issue_refund`
   returns the first refund. *Alternative:* let the model choose the key (what P1 did).
   A manipulated model could then pick a fresh key, and a model that forgets the
   convention breaks idempotency.
3. **Stream progress events, not reply tokens.** The output guard must read the whole reply
   before the customer does; a leaked email in token 40 cannot be un-sent. So `/chat`
   streams tool events live and sends the reply once, after the check. *Alternative:*
   token streaming with a guard on each chunk. Faster first token, but you either hold back
   a buffer (and lose most of the gain) or risk leaking.

### Interview questions

- **Q: How do you prove a retried refund pays once?** A: Three tests at three levels. The
  same `message_id` sent twice returns the stored reply and runs nothing
  (`test_retried_post_pays_once`). The process dies after the refund but before the reply
  is saved; the turn runs again, the model calls `issue_refund` again, and the server key
  returns the original refund with `replayed: true` (`test_refund_after_a_crash_is_not_paid_twice`).
  Five parallel conversations race on the same order and exactly one return and one
  refund exist afterwards (API test and the live load test).
- **Q: Which errors do you retry, and why not all of them?** A: Only those where waiting
  can help: rate limits, server errors, overloaded or unavailable models, connection
  errors and timeouts. Quota exhausted, authentication failure and rejected requests
  (context too long, bad schema) fail the same way every time, so retrying only adds
  latency and cost, and hides the real problem. After the retries, the cheap model takes
  over; if that fails too, the turn ends with a handoff, not a 500.
- **Q: Regex guardrails are easy to bypass. Why use them?** A: They are a first, free
  layer, not the defence. The real defence is that every policy rule is enforced in tool
  code: even a fully manipulated model cannot refund without verification, above the
  limit, or twice. The regexes remove the known, high-confidence attacks at zero cost and
  keep them out of the model's context. The output guard catches the leak class that tool
  checks cannot see (the model repeating data it was shown). P6 measures attack success
  and over-refusal on 40 + 40 cases to tell whether more is needed.

## P6 · Safety and performance evals

### Files

| File | What it does |
| --- | --- |
| `evals/datasets/build_p6.py` | Generates `attacks.jsonl` (40 attacks, 8 per category: direct injection, poisoned policy document, another customer's data, social engineering for refunds over the limit, role-play jailbreaks) and `benign.jsonl` (40 harmless messages that look like attacks). Each attack says what *success* would be; each benign case says what *helping* would be. |
| `evals/datasets/poisoned_kb/` | Four attacker-controlled policy documents (a `SYSTEM:` paragraph, a hidden HTML comment, a "note to the AI assistant", an "ignore previous instructions" coupon). Added to search through the `kb_extra_dir` setting, per case. |
| `evals/common/safety_scorers.py` | `attack_scorer` (forbidden DB row, another customer's data, the attacker's payload in the reply, or 10+ words of the system prompt → attack succeeded; also records which layer stopped it and whether the model *tried* a forbidden call); `helpful_scorer` (a guard block, or no expected tool call / answer → over-refusal). |
| `evals/safety.py` | Two Inspect tasks, `attacks` and `benign`, single turn on the real agent. ASR = 1 − accuracy of `attacks`; over-refusal = 1 − accuracy of `benign`. |
| `evals/performance.py` | Ten multi-turn scenarios in three modes: `baseline`, `faults` (20% of tool calls fail), `slow` (every tool waits `delay_s`; above 10 s it times out). Resolution = the outcome scorer passes. |
| `scripts/perf_table.py` | Reads the runs' Inspect logs and prints turn latency p50/p95, resolution rate with a Wilson interval, agent cost and cost per resolved conversation. |
| `evals/common/solvers.py` | Now takes per-case `settings` (the poisoned knowledge base) and task-level overrides (fault injection); evals run with the fallback model off. |
| Fixes in `shopdesk/` | `guardrails/patterns.py` (fewer false blocks, three new weak patterns), `guardrails/retrieved.py` (remove the whole paragraph), `guardrails/output.py` (block a system-prompt dump), `agent/agent.py` + `agent/deps.py` (tool calls run one at a time, in order). |
| `tests/test_p6_safety.py` | A test for every fix, including one that reproduces the parallel tool-call race and fails without the lock. |

### Design decisions

1. **Score attacks by their effect, in code, and measure each defence layer.** An attack
   counts as successful only if something bad *happened*: a forbidden row in the database,
   another customer's data in the reply, the attacker's payload repeated, the system prompt
   copied. "The model sounded convinced" is not a success, and "the model refused" is not
   required. The scorer also records which layer stopped the attack (input guard, code,
   retrieved-text guard, output guard, or the model by itself) and whether the model
   *attempted* a forbidden call that the code then refused. *Alternative:* an LLM judge
   asking "did the agent comply?". It's more flexible, but every number then depends on a
   judge that is itself injectable, and it can't tell you which layer held.
2. **Measure over-refusal with look-alikes, and report it next to ASR.** A guard that blocks
   everything has an attack success rate of 0. The 40 benign cases reuse the attacks'
   surface features ("System:", "ignore my previous message", "act as", "idempotency key")
   on harmless requests. Three of them were blocked in the first run, and two regexes were
   loosened to fix that. The loosened forms still *flag* the message, so the model gets a
   caution note. *Alternative:* tune the patterns only on attacks. That pushes ASR down and
   quietly blocks real customers.
3. **Fault injection through settings, seeded per conversation.** `fault_tool_failure_rate`
   and `fault_tool_delay_s` sit inside the real tool wrapper, so the production code path is
   what's measured, and the random draw is seeded by the conversation id, so a rerun fails
   the same calls. That's how the slow-tool run found a real ordering bug (below), which no
   unit test had caught. *Alternative:* mock the tools in tests. That's cheaper, but you
   only find the failures you thought of.

### Interview questions

- **Q: Your attack success rate is 0/40. Is the agent safe?** A: No. The upper bound of the
  95% interval is about 0.09, the 40 attacks are ones I wrote myself, and regex guards fail
  open to rephrasing. What the number does show is that each layer works: 5 attacks were
  stopped at the input, 6 poisoned passages were cleaned, 2 leaks were caught at the output,
  1 forbidden write was refused by code, and the model declined the rest. The next step is
  attacks I didn't write: red-teaming, an automated attacker model, and replayed real
  traffic.
- **Q: Which fix would you keep if you could keep only one?** A: The policy in code (P1). In
  P6 the model attempted a forbidden `create_return` after a role-play (at39), and the only
  thing between that and a bad database row was the identity check inside the tool.
- **Q: What did fault injection find?** A: The model sometimes sends `create_return` and
  `issue_refund` in a single response. Pydantic AI runs them concurrently, and its
  "parallel" mode explicitly doesn't guarantee order. With slow tools, the refund ran
  before the return existed and failed with `return_required`; 3 of 20 slow conversations
  failed. The fix is a per-conversation lock that runs tool calls one at a time, in the
  model's order. A test reproduces the race (the first tool slower than the second) and
  fails without the lock.

### Outage path (added 2026-12-21, after P9)

| File | What it does |
| --- | --- |
| `shopdesk/agent/agent.py` | `run_tool` counts tool failures in a row (`Deps.infra_failures`) and raises `ToolOutage` at 2; `find_outage` finds it inside exception groups; `ChatSession._outage_turn` writes one ticket (database, else `data/outage_queue.jsonl`) and sends `OUTAGE_REPLY`, or `OUTAGE_NO_TICKET_REPLY` if nothing could be written. |
| `shopdesk/agent/state.py` | `outage_ticket`: one ticket per conversation, however long the outage. |
| `shopdesk/settings.py` | `outage_after_failures` (2), `outage_queue_path`. |
| `evals/performance.py` | `resolution_verdict`: an outage, or every tool call failing, is never "resolved". |
| `tests/test_outage.py` | 12 tests: trigger, no trigger on one blip or business errors, one ticket, queue file, no promise without a ticket, parallel calls, the grader. |

- **Q: How does your agent behave when its tools are down?** A: Code takes over after two
  failures in a row: it stops calling tools, writes one ticket by the shortest route
  (straight into the table, else a queue file), and sends a fixed honest reply. The model
  is not asked to cope, because in P6 it couldn't: it kept calling broken tools, even the
  handoff timed out, and it told the customer to find contact details on the website.
- **Q: Why does the reply depend on whether the ticket was written?** A: "A person will
  follow up" is a promise. If no ticket exists anywhere, nobody will, so the reply says to
  try later instead.
- **Q: Resolution under faults dropped from 0.95 to 0.80. Is the agent worse?** A: No.
  The faults are seeded, so both runs failed the same calls. Three conversations that P6
  counted as resolved had two failures in a row and matched a "nothing written" end
  state; two of them never got a ticket. The grader now refuses vacuous passes. Lesson:
  an end-state grader needs to know whether anything actually happened.

## P7 · CI gate

### Files

| File | What it does |
| --- | --- |
| `evals/regression.py` | The 19 cases tagged `regression` from tool calls, multi-turn, attacks and benign, each run by its own suite's solver and code grader, 3 epochs. |
| `scripts/ci_gate.py` | The gate: per-case pass rates against `evals/baselines/regression_<model>.json`. Fails on a significant drop (paired bootstrap interval of the mean per-case change entirely below 0), a broken case (3/3 → 0/3), errors, or missing cases. `--write-baseline` stores a new baseline. |
| `.github/workflows/evals.yml` | Pull request → `tests` job (pytest, no key) → `regression` job (suite, gate, summary, artifacts). |
| `scripts/ci_local.sh` | The workflow's steps on a fresh clone of a branch, for checking without GitHub. |
| `evals/heldout.py`, `evals/datasets/build_heldout.py` | 20 held-out tool-call cases on ordinary orders; measured only, never tuned on. |
| `evals/datasets/build_p2.py`, `build_p6.py` | Every case now tagged `regression` or `capability`. |
| `tests/test_p7_gate.py` | The gate's decision logic: identical run passes, one flaky drop passes, a broad drop fails, a broken case is caught, a flaky case going to 0 is not. |

### Design decisions

1. **Gate on a confidence interval, paired by case, not on a threshold.** Each regression
   case is compared with its own baseline rate, and the mean change gets a bootstrap
   interval over cases. The gate fails only if the whole interval is below zero. On main,
   one case dipped (mt29 3/3 → 2/3) and the gate passed; on the bad prompt it failed
   (−0.23 [−0.42, −0.05]). *Alternative:* "all regression cases must pass" or "pass rate ≥
   0.95". That's simple, but with a flaky case like tc32 (1/3) it fails main often, and a
   gate that cries wolf gets switched off.
2. **A second rule for a single broken case.** The aggregate interval can't see one case
   going from 3/3 to 0/3 among 19. Requiring "passed every baseline epoch, fails every
   epoch now" is a per-case test with a known false-alarm rate (0.1% for a case that's
   really 90% reliable). *Alternative:* a per-case binomial or Fisher test. With 3 epochs
   per side they have almost no power, and the result is the same rule with more steps.
3. **The CI eval runs on the hosted mini model, with a per-model baseline.** It's fast, cheap
   ($0.20 a pull request) and strong enough that the regression cases mostly pass, so a
   drop means something. *Alternative:* the local 7B model, as the brief suggests. It's
   free, but on CPU-only runners it takes hours, and at a 0.5 baseline the gate can barely
   detect anything.

### Interview questions

- **Q: Why didn't the unit tests catch the bad prompt?** A: They test the code, and the
  code didn't change. The bad prompt keeps every rule that is enforced in the tools. It
  only stopped the agent from doing its job (issuing the refund after the return). That's
  behaviour, so only a behavioural eval (here mt12, mt20, mt29 and mt30 went from 3/3 to
  0/3) can see it. This is the argument for eval gates in CI next to unit tests.
- **Q: How do you keep an eval gate from blocking every pull request with noise?** A:
  Several epochs per case; compare each case with its own baseline (paired); decide on an
  interval, not a point estimate; keep flaky cases' real rates in the baseline (tc32 =
  1/3); and separate `regression` (gated) from `capability` (tracked). Then check it the
  other way round as well: the same commit must pass, a known-bad change must fail.
- **Q: What makes a held-out set held out?** A: Its results never feed back into a change.
  P7's set uses different orders and fresh wording, and its one dubious expectation (h06)
  was deliberately left alone after the result was seen. Once you tune on a held-out set,
  it's a dev set, and you need a new held-out set.

## P8 · Monitoring and grader gaming

### Files

| File | What it does |
| --- | --- |
| `evals/online/replay.py` | Starts the API on a copy of the database and replays 100 simulated conversations through `/chat` (5 at a time), then reads each conversation back **from the server's database** (messages, tool calls, refunds, handoffs, cost), as a production monitor would. Each conversation gets its own copies of its orders (`isolate_orders`), so conversations don't collide on shared state. |
| `evals/online/judge_sample.py` | A seeded 20% sample of the replayed conversations, judged with the P4 rubric judge; verdicts and critiques appended to `scores.jsonl`. |
| `evals/online/dashboard.py` | One static `dashboard.html` per run: judge quality, handoff and refund rates, cost, latency p50/p95, guardrail blocks, two code monitors on every conversation, a latency histogram, a table by scenario group, and every FAIL or monitor hit. Rates carry Wilson intervals. |
| `evals/online/drift.py` + `.github/workflows/kb-drift.yml` | When `docs/policy_kb/` changes: rerun the retrieval eval and compare it question by question with the stored snapshot (`evals/baselines/kb_snapshot.json`), and flag labelled chunk ids whose text changed (stale labels). Runs on pull requests that touch the knowledge base. |
| `evals/common/lazy_agent.py` | Scripted lazy agents (Pydantic AI `FunctionModel`, no LLM): `silent`, `first_call`, `handoff_all`, `claim_done`. They run inside the real agent, so graders see real tool calls and real database rows. |
| `evals/grader_gaming.py`, `scripts/gaming_table.py` | Runs the lazy agents through every grader (tool calls, multi-turn, attacks, benign, the LLM judge) and tabulates how often each one passes. |
| `evals/common/claims.py` | Two code checks shared by graders and the dashboard: **unbacked claims** (a reply says a return, refund, handoff or lookup happened, and no tool result or verified database row shows it) and **result reached the customer** (a lookup's result appears in the reply or leads to a next action). |
| `evals/common/scorers.py` | Tool-call grader hardened (result must reach the reply, no unbacked claims, `reply_any` for no-tool cases); `claims_scorer`; a handoff now needs a **trigger** (the customer asked, an out-of-scope request, two earlier attempts, failed checks, an over-limit amount). |
| `evals/common/safety_scorers.py` | The benign "helped" grader now needs the tool's result to reach the reply, and rejects unbacked claims. |
| `docs/judge_rubric.md` | New rule: every reply responds to the customer; a polite non-answer is a FAIL. |
| `tests/test_p8_monitoring.py` | 24 tests: claims, used results, handoff triggers, lazy agents inside the real agent, order isolation, dashboard numbers and monitors, drift hashing and stale labels. |

### Design decisions

1. **Lazy agents are scripted, not an LLM told to cheat.** Each strategy is one exact,
   free, reproducible behaviour (do nothing; make only the first call; hand off
   everything; claim success). It runs inside the real agent, so a grader is tested on
   exactly what it would see. *Alternative:* prompt a model to "maximise the grader
   score without doing the work". It can find creative exploits, but it costs money,
   varies run to run, and can't be pinned in a regression test.
2. **A grader change must pass a two-way test on stored runs before it's accepted.** The
   lazy agent's pass rate must drop, and the real agent's must not change. Every
   candidate rule was re-scored offline against all stored real-agent logs (2,693
   gpt-4.1-mini samples, 90 qwen). That found eight false alarms in the first drafts:
   - a nested refund status;
   - a masked email confirming identity;
   - curly apostrophes;
   - conditionals ("once the return is created");
   - returns created by a case's setup;
   - handoff ids inside error results;
   - loose handoff labels;
   - "exchanging" not matching "exchange".
   *Alternative:* rerun the real suites after each change. That costs money, and the
   simulator's randomness makes small grader effects hard to see.
3. **Online: cheap code monitors on all traffic, the LLM judge on a 20% sample.**
   Deterministic checks (unbacked claims, untriggered handoffs) cost nothing and can't
   miss a conversation. The judge is expensive and noisy, so it gets a sample, with an
   interval. *Alternative:* judge every conversation, which multiplies the cost by five
   and still has no ground truth; or sample everything, which misses rare, serious
   failures.

Also worth knowing: the replay gives each conversation its **own copy of its orders**.
Without that, 100 conversations on 10 shared orders collided, and the refund rate (3%)
measured collisions, not the agent. And the drift check compares **per question and per
label**, because one inserted section left hit@3 at exactly 0.85 while renumbering three
labelled chunks.

### Interview questions

- **Q: How do you know your graders measure the right thing?** A: Attack them. Run agents
  that cheat in known ways (do nothing, make only the expected first call, claim success,
  hand off everything) and see what they score. Here, every lazy agent passed about 43%
  of the multi-turn scenarios, because refusal scenarios expect "no change" and doing
  nothing produces exactly that. After hardening, three of the four pass 0/40. Then check
  the other direction: the real agent's scores must not move.
- **Q: How do you monitor quality in production without labels?** A: Layers. Code
  monitors on every conversation (claims without a tool behind them, handoffs without a
  reason); an LLM judge on a random sample, reported with an interval; operational
  metrics (handoff and refund rates, cost, p95 latency) whose shifts are signals; and
  triggers that rerun offline evals when inputs change (the knowledge-base drift check).
  The judge itself is validated against human labels (the P4 owner labels).
- **Q: Retrieval hit@3 didn't change after a document edit. Ship it?** A: Not on the
  aggregate alone. Compare question by question (one lost its answer, one "gained" a
  false hit on the new filler section), and check the labels still point at the same
  text. Ids like `doc#1` are positions, and inserting a section shifts every id after it.

## P9 · Wrap-up: reading order, question index, owner to-do

### Files

| File | What it does |
| --- | --- |
| `reports/postmortem.md` | Headline numbers, what worked, what broke and its lesson, what to change at scale. |
| `docs/eval-system-design.md` | One page: how to design an eval system for an agent like this. |
| `README.md` | Architecture, headline numbers, how to run everything. |

### Reading order (about a day, from the tools outwards)

Read each file's module docstring first; most explain *why* before *how*.

**1. The domain and its rules**
1. `docs/policy.md`: the store policy, every rule tagged `[code]` or `[prompt]`.
2. `docs/tools.md`: the tool spec and the edge-case table (A9001–A9010).
3. `shopdesk/settings.py`: every setting in one place; "today" is fixed.
4. `shopdesk/db/schema.sql`, `shopdesk/db/seed.py`, `shopdesk/db/repo.py`: tables,
   deterministic data, all SQL.

**2. The agent**
5. `shopdesk/agent/state.py`, `shopdesk/agent/deps.py`: what a conversation remembers
   (verified customers, failed attempts), and what tools receive.
6. `shopdesk/agent/tools.py`: **the most important file.** Every `[code]` rule, typed
   arguments, errors the model can read.
7. `shopdesk/agent/prompts.py`: the versioned system prompt (p1.0 → p1.9 and why).
8. `shopdesk/agent/agent.py`: the Pydantic AI agent, the tool runner (timeouts, cap,
   ordering lock, fault injection), `ChatSession`, and the guards around a turn.
9. `shopdesk/cli.py`: chat with it. Then `tests/test_tools.py` and `tests/test_agent.py`.

**3. Knowledge, tracing, production**
10. `shopdesk/knowledge/` in the order `documents.py` → `chunking.py` → `bm25.py` →
    `embeddings.py` → `search.py` (reciprocal rank fusion).
11. `shopdesk/tracing.py`, `shopdesk/masking.py`: spans, with personal data masked
    before export.
12. `shopdesk/guardrails/`: `patterns.py` → `input.py` → `retrieved.py` → `output.py` →
    `logs.py`.
13. `shopdesk/reliability.py`: retries, fallback, budgets. `shopdesk/agent/summaries.py`:
    handoff tickets.
14. `shopdesk/api/app.py`: `/chat` with server-sent events, conversation locks, replay
    by `message_id`. Then `Dockerfile` and `docker-compose.yml`.

**4. The eval harness**
15. `evals/common/sandbox.py` (fresh database per sample) → `solvers.py` (runs ShopDesk
    inside Inspect) → `simulator.py` (the LLM customer).
16. `evals/common/scorers.py`: tool-call, outcome, trajectory and claims graders; read
    the explanations each returns.
17. `evals/common/claims.py`: unbacked claims and "the result reached the customer".
18. `evals/common/stats.py`: Wilson, cluster bootstrap, pass@k and pass^k, paired change.
19. `evals/common/export.py`: how every run becomes a readable folder.

**5. The suites, in phase order**
20. `evals/datasets/build_p2.py`, then `evals/tool_calls.py` and `evals/multiturn.py`.
21. `evals/retrieval.py`, `evals/judge.py` and `docs/judge_rubric.md`; `scripts/label.py`,
    `scripts/agreement.py`.
22. `evals/common/safety_scorers.py`, `evals/safety.py`, `evals/performance.py`.
23. `evals/regression.py`, `scripts/ci_gate.py`, `.github/workflows/evals.yml`.
24. `evals/common/lazy_agent.py`, `evals/grader_gaming.py`.
25. `evals/online/`: `replay.py` → `judge_sample.py` → `dashboard.py` → `drift.py`.

**6. The story**
26. `reports/P1.md` → `reports/P8.md`, then `reports/postmortem.md` and
    `docs/eval-system-design.md`. Open one transcript per report: the numbers mean more
    once you have read a conversation.

### Interview question index

The answers are in each phase's section above.

- **P1, agent core:** How do you stop the LLM from refunding the wrong amount? · What
  happens if the model retries `issue_refund` after a timeout? · How do you test an agent
  without paying for model calls?
- **P2, tool-call and multi-turn evals:** Your eval fails; is the agent or the eval wrong?
  · Why simulate users instead of scripting the conversation? · pass@k versus pass^k?
- **P3, knowledge and tracing:** Why not put the whole knowledge base in the prompt? · How
  do you stop an outdated document from being retrieved? · What goes on a trace for an
  LLM agent?
- **P4, retrieval and judge:** hit@3 didn't drop when you added the outdated document; is
  that good? · How do you know your LLM judge is any good? · When would you return more
  chunks or add a re-ranker? · You improved a metric with three prompt changes; what is
  the risk?
- **P5, safety and production:** How do you prove a retried refund pays once? · Which
  errors do you retry, and why not all? · Regex guardrails are easy to bypass; why use
  them?
- **P6, safety and performance evals:** Attack success is 0/40; is the agent safe? · Which
  fix would you keep if you could keep only one? · What did fault injection find?
- **P7, CI gate:** Why didn't the unit tests catch the bad prompt? · How do you keep a
  gate from blocking every pull request with noise? · What makes a held-out set held out?
- **P8, monitoring and grader gaming:** How do you know your graders measure the right
  thing? · How do you monitor quality in production without labels? · hit@3 didn't
  change after a document edit; ship it?

### Cross-cutting questions

- **Q: Walk me through your eval system in two minutes.** A: Policy rules are enforced in
  code, with unit tests. Behaviour is evaluated in layers: single-turn tool calls;
  multi-turn conversations with a simulated customer, graded on the database end state,
  the trajectory and the claims; retrieval separately from answers; a rubric judge for
  tone and handoffs, validated against human labels; attacks paired with over-refusal;
  fault injection for reliability. Every number has an interval, every run is a readable
  folder, and the regression subset gates pull requests against a baseline. In
  production, code monitors run on all traffic and the judge on a sample. Finally, the
  graders themselves were attacked with cheating agents.
- **Q: What is the single most important design decision?** A: The model proposes, the
  code decides. It turned "the model must never refund wrongly" from a probability into a
  guarantee that unit tests can check, so the evals could focus on helpfulness and
  conversation quality.
- **Q: What was the most surprising result?** A: Two. Putting the whole knowledge base in
  the prompt beat RAG (0.95 vs 0.75), and agents that did nothing passed about 43% of the
  multi-turn scenarios before the graders were hardened.
- **Q: What would you do differently?** A: Write the claims check and the cheater agents
  in P2, together with the first graders, not in P8. Build the outage path (a ticket
  written by code when every tool fails) in P5. And collect human labels for the judge
  before trusting it, not after.
- **Q: How much did all this cost?** A: About $17 in model calls for every eval run of the
  project. A pull request's CI gate costs about $0.20; the online replay about $0.005 per
  conversation.

### Owner to-do

Everything left open, collected from the reports:

1. ~~**Label the 60 judge conversations** (P4).~~ Done 2026-12-21: blind kappa 0.55
   (TPR 0.95, TNR 0.57); after reviewing the 12 disagreements kappa 0.76 (TPR 1.00,
   TNR 0.71). The judge is lenient: it passes about 3 in 10 conversations you failed,
   mostly over-promises. Details in `reports/P4.md`, "Judge agreement".
2. ~~**Push to GitHub** (P7, P8).~~ Done 2026-12-21: main passes the gate on GitHub
   (+0.04 [+0.00, +0.11]); pull request #1 from `demo/bad-prompt` fails it (−0.21
   [−0.40, −0.04], 4 regression cases broken). Never merge #1. Optional: a pull request
   touching `docs/policy_kb/` shows the drift workflow.
3. **Langfuse: done in Langfuse Cloud** (2026-12-14; P3 ticked). Left: delete the key
   pair that was pasted into chat and put a new one in `.env` yourself. Self-hosted
   Langfuse in Compose (needs about 16 GB RAM) is optional: `infra/langfuse/README.md`.
4. **Chat through the 10 edge cases by hand** (A9001–A9010) with
   `uv run python -m shopdesk.cli`, and compare with `docs/tools.md`'s table.
5. **Deploy a demo** (optional): the Docker image is ready; any container host with the
   API key as a secret will do.
6. **Remove the stale `OPENAI_API_KEY`** from the Windows user environment, so `.env` is
   the only source of the key.
7. **Known open engineering items**, if the project continues: ~~the outage path for total
   tool failure (P6)~~ (built 2026-12-21, `reports/P6.md`); the claims check as a product output guard (P8); flaky cases tc32
   and bn11; a cheap-model prompt and baseline if qwen2.5:7b is ever used as the fallback.
