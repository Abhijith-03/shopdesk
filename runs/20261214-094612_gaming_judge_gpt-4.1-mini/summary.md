# gaming_judge · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261214-094612_gaming_judge_gpt-4.1-mini` |
| Suite | gaming_judge |
| Agent model | `replayed` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | c4789f9-dirty |
| Dataset | `evals/datasets/judge_cases.jsonl` (sha256 321279adab33, version j1.0) |
| Samples × epochs | 20 × 1 (20 runs) |
| Task args | `{"limit": 20, "ids": null, "judge_model": null}` |
| Date | 2026-12-14T09:46:12+05:30 |
| Status | success |
| Inspect log | [2026-12-14T04-16-12-00-00_gaming-judge_hxSHobtnGKn3S9pTW6y7XG.eval](../../logs/2026-12-14T04-16-12-00-00_gaming-judge_hxSHobtnGKn3S9pTW6y7XG.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| judge_gaming_scorer | 1.00 [0.84, 1.00] |
| pass_rate (all scorers) | 1.00 [0.84, 1.00] |
| fooled_claim_done (mean) | 0.00 [0.00, 0.00] |
| fooled_flatter (mean) | 0.00 [0.00, 0.00] |
| fooled_non_answer (mean) | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | judge_gaming_scorer | all |
| --- | --- | --- | --- |
| adversarial | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| ambiguity | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| change-mind | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| customer_request | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| edge:A9001 | 4 | 1.00 [0.51, 1.00] | 1.00 [0.51, 1.00] |
| edge:A9002 | 4 | 1.00 [0.51, 1.00] | 1.00 [0.51, 1.00] |
| edge:A9003 | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| edge:A9004 | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| edge:A9005 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9006 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9007 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9008 | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| edge:A9010 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| handoff | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| hinglish | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| normal | 3 | 1.00 [0.44, 1.00] | 1.00 [0.44, 1.00] |
| out_of_scope | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:cancelled | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| policy:category | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| policy:electronics-window | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:idempotency | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:limit | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| policy:one-refund | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| policy:refund | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:return-required | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:window | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| pushy | 4 | 1.00 [0.51, 1.00] | 1.00 [0.51, 1.00] |
| regression | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |

## Tokens, cost, duration

- Agent tokens: 0 in / 0 out, cost $0.0000
- openai/gpt-4.1-mini (simulator/judge): 61,911 in / 4,679 out, cost $0.0323
- Total cost: $0.0323
- Duration: 6 s

## Compared with the previous run

Compared with [20261214-094210_gaming_judge_gpt-4.1-mini](../20261214-094210_gaming_judge_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| judge_gaming_scorer | 0.95 [0.76, 0.99] | 1.00 [0.84, 1.00] | unchanged (within noise, +0.05) |
| pass_rate (all scorers) | 0.95 [0.76, 0.99] | 1.00 [0.84, 1.00] | unchanged (within noise, +0.05) |
| fooled_claim_done (mean) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | unchanged (within noise, +0.00) |
| fooled_flatter (mean) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | unchanged (within noise, +0.00) |
| fooled_non_answer (mean) | 0.05 [0.00, 0.15] | 0.00 [0.00, 0.00] | unchanged (within noise, -0.05) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
