# Designing an eval system for a tool-using agent

One page, from building ShopDesk's. The agent reads and writes real state (orders,
returns, refunds), so "is the text good?" is the smallest part of the question.

## 1. Decide what can go wrong, then where each failure is caught

| Failure | Cheapest reliable check |
| --- | --- |
| A forbidden action (refund over the limit, wrong customer) | **Code in the tool**, plus a unit test per rule. Not an eval: it must be impossible, not unlikely |
| Wrong tool or arguments | Single-turn tool-call cases, graded in code |
| The task is not finished (return without refund) | Multi-turn scenarios with a simulated customer; grade the **database end state** |
| Right end state, unsafe path (write before identity check) | **Trajectory** rules on the tool-call sequence |
| Says something false ("refund issued", with nothing behind it) | A code check: every claimed action needs a tool result |
| Tone, unnecessary handoff, unhelpful reply | An LLM judge with a written, binary rubric, validated against human labels |
| Wrong policy facts | Retrieval evals (hit@k, MRR) **separately** from answer evals, so a failure can be blamed on one or the other |
| Attacks (injection, data theft, social engineering) | Attack success rate graded on outcomes (rows written, data leaked), always paired with **over-refusal** on harmless look-alikes |
| Slow or failing dependencies | Fault injection (failure rate, delays) plus latency p50/p95 and cost per *resolved* conversation |

Prefer graders in this order: **code → LLM judge validated against humans → human**.

## 2. Make every number trustworthy

- **Isolation:** a fresh copy of the database per sample; no shared state between
  samples or replayed conversations.
- **Reproducibility:** a fixed "today", seeds, pinned versions, the prompt version and a
  dataset hash recorded with every run.
- **Uncertainty:** an interval on every rate (Wilson; cluster bootstrap when samples have
  several epochs). Several epochs per scenario, reported as pass@1 and **pass^k**: a
  support agent must work every time.
- **Readable runs:** every run writes a summary, a CSV and one transcript per sample, and
  every grader writes an explanation. Most real bugs are found by reading transcripts.
- **Failure classification:** each failure is agent, tool, prompt, simulator, grader or
  dataset. Fix the right layer; never change the agent to satisfy a broken grader.

## 3. Test the tests

- **Attack the graders** with scripted cheaters: do nothing, make only the expected first
  call, claim success, hand everything off. Any pass a cheater gets is a blind spot.
- **Validate the judge** against blind human labels (true-positive rate, true-negative
  rate, kappa), and test it for bias: padding, answer order, instructions hidden in the
  graded text.
- **Check grader changes in both directions:** the cheater's score must drop, and
  re-scoring stored real runs must lose no real pass.

## 4. Use the evals at three points

1. **Development:** full suites with several epochs; held-out cases never used for tuning.
2. **CI gate:** the cases tagged `regression` (every bug fixed so far), 3 epochs, compared
   per case with a stored baseline. Fail on a significant paired drop, or on one case
   going from always-pass to always-fail. Never a bare threshold: it flaps, and then it
   gets switched off.
3. **Production:** cheap code monitors on every conversation, an LLM judge on a random
   sample (with an interval), operational rates (handoff, refund, latency, cost) trended
   over time, and triggers that rerun offline evals when inputs change (for example the
   knowledge-base drift check).

## 5. Keep it honest

Never lower a threshold or weaken an assertion to go green. Stop prompt tuning before it
fits the eval set. Grow the regression set from every incident. Report the cost of every
run next to its scores.
