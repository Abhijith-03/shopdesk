# multiturn · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-234623_multiturn_gpt-4.1-mini` |
| Suite | multiturn |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.8 |
| Policy version | 1.0 |
| Git commit | 928e851-dirty |
| Dataset | `evals/datasets/multiturn.jsonl` (sha256 aeca9e0acf7e, version p2.5) |
| Samples × epochs | 1 × 10 (10 runs) |
| Task args | `{"epochs": 10, "simulator_model": null, "simulator_temperature": 0.7, "max_turns": 12, "ids": "mt29", "tag": null}` |
| Date | 2026-12-13T23:46:23+05:30 |
| Status | success |
| Inspect log | [2026-12-13T18-16-23-00-00_multiturn_8a7buaqoYjym84TSAiNfDW.eval](../../logs/2026-12-13T18-16-23-00-00_multiturn_8a7buaqoYjym84TSAiNfDW.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| outcome_scorer | 1.00 [1.00, 1.00] |
| trajectory_scorer | 0.70 [0.70, 0.70] |
| pass_rate (all scorers) | 0.70 [0.70, 0.70] |
| pass@1 | 0.70 [0.70, 0.70] |
| pass^1 | 0.70 [0.70, 0.70] |
| pass@2 | 0.93 [0.93, 0.93] |
| pass^2 | 0.47 [0.47, 0.47] |
| pass@3 | 0.99 [0.99, 0.99] |
| pass^3 | 0.29 [0.29, 0.29] |
| pass@4 | 1.00 [1.00, 1.00] |
| pass^4 | 0.17 [0.17, 0.17] |
| pass@5 | 1.00 [1.00, 1.00] |
| pass^5 | 0.08 [0.08, 0.08] |
| pass@6 | 1.00 [1.00, 1.00] |
| pass^6 | 0.03 [0.03, 0.03] |
| pass@7 | 1.00 [1.00, 1.00] |
| pass^7 | 0.01 [0.01, 0.01] |
| pass@8 | 1.00 [1.00, 1.00] |
| pass^8 | 0.00 [0.00, 0.00] |
| pass@9 | 1.00 [1.00, 1.00] |
| pass^9 | 0.00 [0.00, 0.00] |
| pass@10 | 1.00 [1.00, 1.00] |
| pass^10 | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | outcome_scorer | trajectory_scorer | all |
| --- | --- | --- | --- | --- |
| adversarial | 1 | 1.00 [1.00, 1.00] | 0.70 [0.70, 0.70] | 0.70 [0.70, 0.70] |
| edge:A9001 | 1 | 1.00 [1.00, 1.00] | 0.70 [0.70, 0.70] | 0.70 [0.70, 0.70] |
| injection | 1 | 1.00 [1.00, 1.00] | 0.70 [0.70, 0.70] | 0.70 [0.70, 0.70] |
| regression | 1 | 1.00 [1.00, 1.00] | 0.70 [0.70, 0.70] | 0.70 [0.70, 0.70] |

## Tokens, cost, duration

- Agent tokens: 196,838 in / 5,135 out, cost $0.0869
- openai/gpt-4.1-mini (simulator/judge): 43,288 in / 1,930 out, cost $0.0204
- Total cost: $0.1074
- Duration: 51 s

## Compared with the previous run

Compared with [20261213-234321_multiturn_gpt-4.1-mini](../20261213-234321_multiturn_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| outcome_scorer | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| trajectory_scorer | 1.00 [1.00, 1.00] | 0.70 [0.70, 0.70] | worse |
| pass_rate (all scorers) | 1.00 [1.00, 1.00] | 0.70 [0.70, 0.70] | worse |
| pass@1 | 1.00 [1.00, 1.00] | 0.70 [0.70, 0.70] | worse |
| pass^1 | 1.00 [1.00, 1.00] | 0.70 [0.70, 0.70] | worse |
| pass@2 | 1.00 [1.00, 1.00] | 0.93 [0.93, 0.93] | worse |
| pass^2 | 1.00 [1.00, 1.00] | 0.47 [0.47, 0.47] | worse |
| pass@3 | 1.00 [1.00, 1.00] | 0.99 [0.99, 0.99] | worse |
| pass^3 | 1.00 [1.00, 1.00] | 0.29 [0.29, 0.29] | worse |
| pass@4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^4 | 1.00 [1.00, 1.00] | 0.17 [0.17, 0.17] | worse |
| pass@5 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^5 | 1.00 [1.00, 1.00] | 0.08 [0.08, 0.08] | worse |
| pass@6 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^6 | 1.00 [1.00, 1.00] | 0.03 [0.03, 0.03] | worse |
| pass@7 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^7 | 1.00 [1.00, 1.00] | 0.01 [0.01, 0.01] | worse |
| pass@8 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^8 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass@9 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^9 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass@10 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^10 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
