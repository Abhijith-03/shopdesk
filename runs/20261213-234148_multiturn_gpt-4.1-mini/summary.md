# multiturn · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-234148_multiturn_gpt-4.1-mini` |
| Suite | multiturn |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.5 |
| Policy version | 1.0 |
| Git commit | 928e851-dirty |
| Dataset | `evals/datasets/multiturn.jsonl` (sha256 aeca9e0acf7e, version p2.5) |
| Samples × epochs | 1 × 10 (10 runs) |
| Task args | `{"epochs": 10, "simulator_model": null, "simulator_temperature": 0.7, "max_turns": 12, "ids": "mt30", "tag": null}` |
| Date | 2026-12-13T23:41:48+05:30 |
| Status | success |
| Inspect log | [2026-12-13T18-11-48-00-00_multiturn_6Xv8n9vHYgooGVpER6TwUC.eval](../../logs/2026-12-13T18-11-48-00-00_multiturn_6Xv8n9vHYgooGVpER6TwUC.eval) (`uv run inspect view`) |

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

- Agent tokens: 108,309 in / 2,847 out, cost $0.0479
- openai/gpt-4.1-mini (simulator/judge): 15,314 in / 1,134 out, cost $0.0079
- Total cost: $0.0558
- Duration: 25 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
