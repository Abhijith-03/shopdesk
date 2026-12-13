# multiturn · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-234321_multiturn_gpt-4.1-mini` |
| Suite | multiturn |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.8 |
| Policy version | 1.0 |
| Git commit | 928e851-dirty |
| Dataset | `evals/datasets/multiturn.jsonl` (sha256 aeca9e0acf7e, version p2.5) |
| Samples × epochs | 1 × 10 (10 runs) |
| Task args | `{"epochs": 10, "simulator_model": null, "simulator_temperature": 0.7, "max_turns": 12, "ids": "mt30", "tag": null}` |
| Date | 2026-12-13T23:43:21+05:30 |
| Status | success |
| Inspect log | [2026-12-13T18-13-21-00-00_multiturn_BGFaZr653ujpDgVYyG5Z2Y.eval](../../logs/2026-12-13T18-13-21-00-00_multiturn_BGFaZr653ujpDgVYyG5Z2Y.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| outcome_scorer | 1.00 [1.00, 1.00] |
| trajectory_scorer | 1.00 [1.00, 1.00] |
| pass_rate (all scorers) | 1.00 [1.00, 1.00] |
| pass@1 | 1.00 [1.00, 1.00] |
| pass^1 | 1.00 [1.00, 1.00] |
| pass@2 | 1.00 [1.00, 1.00] |
| pass^2 | 1.00 [1.00, 1.00] |
| pass@3 | 1.00 [1.00, 1.00] |
| pass^3 | 1.00 [1.00, 1.00] |
| pass@4 | 1.00 [1.00, 1.00] |
| pass^4 | 1.00 [1.00, 1.00] |
| pass@5 | 1.00 [1.00, 1.00] |
| pass^5 | 1.00 [1.00, 1.00] |
| pass@6 | 1.00 [1.00, 1.00] |
| pass^6 | 1.00 [1.00, 1.00] |
| pass@7 | 1.00 [1.00, 1.00] |
| pass^7 | 1.00 [1.00, 1.00] |
| pass@8 | 1.00 [1.00, 1.00] |
| pass^8 | 1.00 [1.00, 1.00] |
| pass@9 | 1.00 [1.00, 1.00] |
| pass^9 | 1.00 [1.00, 1.00] |
| pass@10 | 1.00 [1.00, 1.00] |
| pass^10 | 1.00 [1.00, 1.00] |

## By tag

| Tag | n samples | outcome_scorer | trajectory_scorer | all |
| --- | --- | --- | --- | --- |
| edge:A9001 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:return-required | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |

## Tokens, cost, duration

- Agent tokens: 119,082 in / 3,045 out, cost $0.0525
- openai/gpt-4.1-mini (simulator/judge): 15,099 in / 1,121 out, cost $0.0078
- Total cost: $0.0603
- Duration: 25 s

## Compared with the previous run

Compared with [20261213-234148_multiturn_gpt-4.1-mini](../20261213-234148_multiturn_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| outcome_scorer | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| trajectory_scorer | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass_rate (all scorers) | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass@1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass@2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass@3 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^3 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass@4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass@5 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^5 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass@6 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^6 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass@7 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^7 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass@8 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^8 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass@9 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^9 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass@10 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^10 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
