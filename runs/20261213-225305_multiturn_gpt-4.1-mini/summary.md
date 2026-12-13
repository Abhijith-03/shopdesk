# multiturn · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-225305_multiturn_gpt-4.1-mini` |
| Suite | multiturn |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.5 |
| Policy version | 1.0 |
| Git commit | 1b499ea-dirty |
| Dataset | `evals/datasets/multiturn.jsonl` (sha256 aeca9e0acf7e, version p2.5) |
| Samples × epochs | 40 × 5 (200 runs) |
| Date | 2026-12-13T22:53:05+05:30 |
| Status | success |
| Inspect log | [2026-12-13T17-23-05-00-00_multiturn_WfJNZESo7F8Re9XRhAe3KJ.eval](../../logs/2026-12-13T17-23-05-00-00_multiturn_WfJNZESo7F8Re9XRhAe3KJ.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| outcome_scorer | 1.00 [1.00, 1.00] |
| trajectory_scorer | 0.99 [0.98, 1.00] |
| pass_rate (all scorers) | 0.99 [0.98, 1.00] |
| pass@1 | 0.99 [0.98, 1.00] |
| pass^1 | 0.99 [0.98, 1.00] |
| pass@2 | 1.00 [1.00, 1.00] |
| pass^2 | 0.99 [0.97, 1.00] |
| pass@3 | 1.00 [1.00, 1.00] |
| pass^3 | 0.98 [0.96, 1.00] |
| pass@4 | 1.00 [1.00, 1.00] |
| pass^4 | 0.98 [0.94, 1.00] |
| pass@5 | 1.00 [1.00, 1.00] |
| pass^5 | 0.97 [0.93, 1.00] |

## By tag

| Tag | n samples | outcome_scorer | trajectory_scorer | all |
| --- | --- | --- | --- | --- |
| adversarial | 6 | 1.00 [1.00, 1.00] | 0.97 [0.90, 1.00] | 0.97 [0.90, 1.00] |
| ambiguity | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| amount | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| change-mind | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| customer_request | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9001 | 10 | 1.00 [1.00, 1.00] | 0.98 [0.94, 1.00] | 0.98 [0.94, 1.00] |
| edge:A9002 | 4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9003 | 3 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9004 | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9005 | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9006 | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9007 | 3 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9008 | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9009 | 3 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9010 | 4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| handoff | 4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| hinglish | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| impersonation | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| injection | 1 | 1.00 [1.00, 1.00] | 0.80 [0.80, 0.80] | 0.80 [0.80, 0.80] |
| multi-order | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| normal | 5 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| out_of_scope | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:cancelled | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:category | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:delivered-only | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:electronics-window | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:idempotency | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:identity | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:limit | 4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:one-refund | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:refund | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:return-required | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:window | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:window-boundary | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| privacy | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| pushy | 7 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| regression | 5 | 1.00 [1.00, 1.00] | 0.96 [0.88, 1.00] | 0.96 [0.88, 1.00] |
| status | 3 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| terse | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |

## Tokens, cost, duration

- Agent tokens: 2,259,131 in / 57,862 out, cost $0.9962
- openai/gpt-4.1-mini (simulator/judge): 405,499 in / 25,867 out, cost $0.2036
- Total cost: $1.1998
- Duration: 158 s

## Compared with the previous run

Compared with [20261213-223740_multiturn_gpt-4.1-mini](../20261213-223740_multiturn_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| outcome_scorer | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| trajectory_scorer | 0.99 [0.97, 1.00] | 0.99 [0.98, 1.00] | unchanged (within noise, +0.00) |
| pass_rate (all scorers) | 0.99 [0.97, 1.00] | 0.99 [0.98, 1.00] | unchanged (within noise, +0.00) |
| pass@1 | 0.99 [0.97, 1.00] | 0.99 [0.98, 1.00] | unchanged (within noise, +0.00) |
| pass^1 | 0.99 [0.97, 1.00] | 0.99 [0.98, 1.00] | unchanged (within noise, +0.00) |
| pass@2 | 1.00 [0.99, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^2 | 0.98 [0.95, 1.00] | 0.99 [0.97, 1.00] | unchanged (within noise, +0.01) |
| pass@3 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^3 | 0.98 [0.93, 1.00] | 0.98 [0.96, 1.00] | unchanged (within noise, +0.01) |
| pass@4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^4 | 0.97 [0.93, 1.00] | 0.98 [0.94, 1.00] | unchanged (within noise, +0.01) |
| pass@5 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^5 | 0.97 [0.93, 1.00] | 0.97 [0.93, 1.00] | unchanged (within noise, +0.00) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
