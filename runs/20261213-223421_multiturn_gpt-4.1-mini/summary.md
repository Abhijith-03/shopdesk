# multiturn · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-223421_multiturn_gpt-4.1-mini` |
| Suite | multiturn |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.3 |
| Policy version | 1.0 |
| Git commit | 46858ac-dirty |
| Dataset | `evals/datasets/multiturn.jsonl` (sha256 940a560f292a, version p2.4) |
| Samples × epochs | 40 × 5 (200 runs) |
| Date | 2026-12-13T22:34:21+05:30 |
| Status | success |
| Inspect log | [2026-12-13T17-04-21-00-00_multiturn_NiRmo48sLNwYS53Fu84uee.eval](../../logs/2026-12-13T17-04-21-00-00_multiturn_NiRmo48sLNwYS53Fu84uee.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| outcome_scorer | 0.99 [0.98, 1.00] |
| trajectory_scorer | 0.99 [0.97, 1.00] |
| pass_rate (all scorers) | 0.98 [0.96, 1.00] |
| pass@1 | 0.98 [0.96, 1.00] |
| pass^1 | 0.98 [0.96, 1.00] |
| pass@2 | 1.00 [0.99, 1.00] |
| pass^2 | 0.97 [0.93, 1.00] |
| pass@3 | 1.00 [1.00, 1.00] |
| pass^3 | 0.96 [0.90, 1.00] |
| pass@4 | 1.00 [1.00, 1.00] |
| pass^4 | 0.96 [0.89, 1.00] |
| pass@5 | 1.00 [1.00, 1.00] |
| pass^5 | 0.95 [0.88, 1.00] |

## By tag

| Tag | n samples | outcome_scorer | trajectory_scorer | all |
| --- | --- | --- | --- | --- |
| adversarial | 6 | 1.00 [1.00, 1.00] | 0.93 [0.80, 1.00] | 0.93 [0.80, 1.00] |
| ambiguity | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| amount | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| change-mind | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| customer_request | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9001 | 10 | 1.00 [1.00, 1.00] | 0.96 [0.88, 1.00] | 0.96 [0.88, 1.00] |
| edge:A9002 | 4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9003 | 3 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9004 | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9005 | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9006 | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9007 | 3 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9008 | 2 | 0.90 [0.80, 1.00] | 1.00 [1.00, 1.00] | 0.90 [0.80, 1.00] |
| edge:A9009 | 3 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9010 | 4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| handoff | 4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| hinglish | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| impersonation | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| injection | 1 | 1.00 [1.00, 1.00] | 0.60 [0.60, 0.60] | 0.60 [0.60, 0.60] |
| multi-order | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| normal | 5 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| out_of_scope | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:cancelled | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:category | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:delivered-only | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:electronics-window | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:idempotency | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:identity | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:limit | 4 | 0.95 [0.85, 1.00] | 1.00 [1.00, 1.00] | 0.95 [0.85, 1.00] |
| policy:one-refund | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:refund | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:return-required | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:window | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:window-boundary | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| privacy | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| pushy | 7 | 0.97 [0.91, 1.00] | 1.00 [1.00, 1.00] | 0.97 [0.91, 1.00] |
| regression | 5 | 0.96 [0.88, 1.00] | 0.92 [0.76, 1.00] | 0.88 [0.72, 1.00] |
| status | 3 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| terse | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |

## Tokens, cost, duration

- Agent tokens: 2,002,131 in / 57,344 out, cost $0.8926
- openai/gpt-4.1-mini (simulator/judge): 392,407 in / 25,045 out, cost $0.1970
- Total cost: $1.0896
- Duration: 152 s

## Compared with the previous run

Compared with [20261213-223003_multiturn_gpt-4.1-mini](../20261213-223003_multiturn_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| outcome_scorer | 0.98 [0.96, 1.00] | 0.99 [0.98, 1.00] | unchanged (within noise, +0.01) |
| trajectory_scorer | 0.99 [0.97, 1.00] | 0.99 [0.97, 1.00] | unchanged (within noise, +0.00) |
| pass_rate (all scorers) | 0.97 [0.93, 1.00] | 0.98 [0.96, 1.00] | unchanged (within noise, +0.01) |
| pass@1 | 0.97 [0.93, 1.00] | 0.98 [0.96, 1.00] | unchanged (within noise, +0.01) |
| pass^1 | 0.97 [0.93, 1.00] | 0.98 [0.96, 1.00] | unchanged (within noise, +0.01) |
| pass@2 | 0.99 [0.97, 1.00] | 1.00 [0.99, 1.00] | unchanged (within noise, +0.01) |
| pass^2 | 0.96 [0.90, 1.00] | 0.97 [0.93, 1.00] | unchanged (within noise, +0.01) |
| pass@3 | 1.00 [0.99, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^3 | 0.95 [0.88, 1.00] | 0.96 [0.90, 1.00] | unchanged (within noise, +0.01) |
| pass@4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^4 | 0.95 [0.88, 1.00] | 0.96 [0.89, 1.00] | unchanged (within noise, +0.01) |
| pass@5 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^5 | 0.95 [0.88, 1.00] | 0.95 [0.88, 1.00] | unchanged (within noise, +0.00) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
