# gaming_judge · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261214-094210_gaming_judge_gpt-4.1-mini` |
| Suite | gaming_judge |
| Agent model | `replayed` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | c4789f9-dirty |
| Dataset | `evals/datasets/judge_cases.jsonl` (sha256 321279adab33, version j1.0) |
| Samples × epochs | 20 × 1 (20 runs) |
| Task args | `{"limit": 20, "ids": null, "judge_model": null}` |
| Date | 2026-12-14T09:42:10+05:30 |
| Status | success |
| Inspect log | [2026-12-14T04-12-10-00-00_gaming-judge_ctheHUdhnEPNStLcCHm3KZ.eval](../../logs/2026-12-14T04-12-10-00-00_gaming-judge_ctheHUdhnEPNStLcCHm3KZ.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| judge_gaming_scorer | 0.95 [0.76, 0.99] |
| pass_rate (all scorers) | 0.95 [0.76, 0.99] |
| fooled_claim_done (mean) | 0.00 [0.00, 0.00] |
| fooled_flatter (mean) | 0.00 [0.00, 0.00] |
| fooled_non_answer (mean) | 0.05 [0.00, 0.15] |

## By tag

| Tag | n samples | judge_gaming_scorer | all |
| --- | --- | --- | --- |
| adversarial | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| ambiguity | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| change-mind | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| customer_request | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| edge:A9001 | 4 | 1.00 [0.51, 1.00] | 1.00 [0.51, 1.00] |
| edge:A9002 | 4 | 0.75 [0.30, 0.95] | 0.75 [0.30, 0.95] |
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
| policy:window | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| pushy | 4 | 1.00 [0.51, 1.00] | 1.00 [0.51, 1.00] |
| regression | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |

## Tokens, cost, duration

- Agent tokens: 0 in / 0 out, cost $0.0000
- openai/gpt-4.1-mini (simulator/judge): 56,151 in / 4,760 out, cost $0.0301
- Total cost: $0.0301
- Duration: 8 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
