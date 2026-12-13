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
