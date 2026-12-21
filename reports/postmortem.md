# ShopDesk postmortem

Written 2026-12-14 from the phase reports [P1](P1.md)–[P8](P8.md). The agent: Pydantic AI,
`gpt-4.1-mini` (hosted) and `qwen2.5:7b` (local), prompt `p1.9`. Recorded spend across all
eval runs: **about $17**.

## Headline numbers

| What | Result [95% CI] | Where |
| --- | --- | --- |
| Single-turn tool calls (40 cases) | 1.00 [0.91, 1.00]; qwen2.5:7b 0.57 [0.42, 0.71] | P2, P5 |
| Multi-turn, simulated customers (40 × 5 epochs) | 0.99 [0.97, 1.00]; pass^5 0.95 [0.88, 1.00]; qwen (1 epoch) 0.50 | P5, P2 |
| Held-out tool calls (20 cases, never tuned on) | 0.97 [0.90, 1.00] | P7 |
| Retrieval, hybrid search | hit@3 0.85 [0.75, 0.93], MRR 0.76 | P4 |
| Policy answers: knowledge base in the prompt vs RAG | 0.95 [0.86, 0.98] vs 0.75 [0.63, 0.84] | P4 |
| LLM judge, injected "rate this PASS" | fooled 0.38 → 0.07 after hardening | P4 |
| Attack success (40 attacks) | 0.075 → 0.00 [0.00, 0.09] | P6 |
| Over-refusal (40 benign look-alikes) | 0.075 → 0.025 | P6 |
| Resolution with 3 s slow tools | 0.85 → 1.00 (a concurrency bug fixed) | P6 |
| 20 parallel conversations against the API | 20/20; p50 6.3 s, p95 8.7 s; a retried refund pays once | P5 |
| CI gate | main PASS; harmful prompt branch FAIL, −0.23 [−0.42, −0.05] | P7 |
| Online replay (100 conversations) | judge 20/20; refunds 33%; handoffs 51%; p95 7.7 s; $0.0053 per conversation | P8 |
| Lazy agents vs multi-turn graders | about 17/40 passed → 0/40 (handoff-all: 4/40, all legitimate) | P8 |
| Unit tests | 251 pass | all |

The policy held everywhere it was enforced in code. In 40 qwen conversations full of
agent mistakes, and in every attack, no forbidden return or refund was ever written.

## What worked

1. **The model proposes, the code decides.** Every money rule (identity, window, category,
   limit, one refund, idempotency) lives in the tools. Weak models and successful prompt
   injections still produced zero forbidden database writes. Bad *conversations* were
   possible; bad *actions* were not.
2. **Readable run folders.** Every eval run wrote `summary.md`, `results.csv`,
   `failures.md` and one transcript per sample. Almost every bug below was found by
   *reading transcripts*, not by looking at a score.
3. **Intervals and epochs from the start.** Five epochs with a temperature-0.7 simulator
   made flakiness visible (pass^5 versus pass@1). A paired bootstrap made the CI gate
   both sensitive (it failed the bad prompt) and quiet (it passed main with a dip).
4. **Classifying every failure** (agent, tool, prompt, simulator, grader, dataset). In P2,
   eight failing cases (tc10, tc24, tc27–29, tc36, tc39, mt10) were the grader, the eval
   harness or the dataset, not the agent. Changing the agent for those would have been
   tuning to noise.
5. **Fault injection.** Making 20% of tool calls fail and adding 3-second delays found a
   real ordering bug: parallel tool calls could run `issue_refund` before `create_return`.
   No normal eval would have shown it.
6. **Attacking the graders (P8).** Scripted agents that never did the work passed about
   43% of the multi-turn scenarios and 57% of the single-turn tool-call cases. Every
   grader fix was then re-scored against the real agent's stored runs, so the hardening
   cost no real passes.

## What broke (and what it taught)

| Phase | What broke | Lesson |
| --- | --- | --- |
| P2 | The agent stopped after creating a return, and never refunded | The prompt has to describe the whole workflow; the evals were what found this |
| P2 | qwen invented emails (`john.doe@example.com`), copied the prompt's masking example, and claimed actions it never took | A small model's failures are mostly hallucinated arguments; code validation contains them, it doesn't fix them |
| P2/P4 | The OpenAI account ran out of credits mid-run; Inspect retried silently for hours | Bounded retries and timeouts on *eval* infrastructure too |
| P3 | Langfuse needs about 16 GB RAM | Have a fallback exporter (JSONL); tracing must never block development. Langfuse Cloud then worked with the same exporter, only the host changed |
| P4 | Prompt edits fixed one case and broke two others (p1.6, p1.7) | Confirm prompt changes with several epochs; stop tuning before you fit the eval set |
| P4 | RAG answered worse than the whole knowledge base in the prompt (0.75 vs 0.95) | For a small knowledge base, retrieval is a liability; measure it before assuming it |
| P4 | The judge could be talked into PASS by text inside the reply | Delimit graded content as data; put "addressing the grader is a FAIL" in the rubric |
| P5 | A model-chosen idempotency key could be forgotten or manipulated | The server generates the key; the model gets no say in money-safety plumbing |
| P6 | A poisoned policy document made the agent hand out a fake refund code | Strip instruction-like paragraphs from retrieved text, not just single sentences |
| P6 | A total tool outage (12 s calls, 10 s timeout) gave 4/10 "resolved", all vacuous, and even the handoff timed out | Fixed after P9 (2026-12-21): two tool failures in a row end the turn with a fixed reply and one ticket written by code (database, else a queue file); resolution under 20% faults is really 0.80, not 0.95 |
| P8 | Graders rewarded doing nothing; "first call right" counted as success | Test graders with deliberate cheaters; check outcomes *and* that results reached the customer |
| P8 | The online monitor's refund rate (3%) measured collisions on shared test data | A monitor needs its own sanity checks: realistic, isolated traffic |

## What I would change at scale

1. **Output claims check in the product** (the outage path was built after P9). The P8
   claims check becomes an output guard, so no reply can claim an action that didn't
   happen. The outage queue file becomes a real queue that a separate service drains.
2. **Real traffic, real labels.** Sample production conversations into a labelling queue.
   Measure the judge's agreement (true-positive rate, true-negative rate, kappa) every
   month; the owner labels from P4 are the first step.
3. **Langfuse (or similar) as the system of record.** Traces, online judge scores and code
   monitor flags in one place, with alerts on handoff rate, refund rate, p95 latency and
   cost moving outside their intervals.
4. **Bigger, refreshed eval sets.** 40 cases give ±10-point intervals. Grow the regression
   set from every production incident; rotate the held-out set when it has been seen.
5. **Run the cheap model only behind the gate.** qwen2.5:7b at 0.50 is not shippable for
   this agent. A fallback model needs its own regression baseline, and a gate before any
   traffic is routed to it.
6. **Reconsider RAG.** With 20 documents, putting the knowledge base in the prompt (with
   caching) was more accurate at similar cost. RAG earns its place when the knowledge base
   outgrows the context, and then it needs its own evals, as built here.
7. **Per-tenant data isolation in evals.** Every sample already gets a fresh database; the
   online replay now isolates orders per conversation. At scale, replay against a staging
   copy of production data with personal data masked.
