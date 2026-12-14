# performance_slow · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261214-085758_performance_slow_gpt-4.1-mini` |
| Suite | performance_slow |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | 90e372b-dirty |
| Dataset | `evals/datasets/multiturn.jsonl` (sha256 90e043f1f621, version p2.6) |
| Samples × epochs | 10 × 2 (20 runs) |
| Task args | `{"mode": "slow", "failure_rate": 0.2, "delay_s": 3.0, "epochs": 2, "ids": "mt01,mt04,mt05,mt07,mt09,mt10,mt11,mt12,mt13,mt20", "simulator_model": null}` |
| Date | 2026-12-14T08:57:58+05:30 |
| Status | success |
| Inspect log | [2026-12-14T03-27-58-00-00_performance_4CTUiz9va2AzUMWS5TaLG3.eval](../../logs/2026-12-14T03-27-58-00-00_performance_4CTUiz9va2AzUMWS5TaLG3.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| resolution_scorer | 1.00 [1.00, 1.00] |
| pass_rate (all scorers) | 1.00 [1.00, 1.00] |
| agent_cost_usd (mean) | 0.01 [0.00, 0.01] |
| mean_turn_latency_s (mean) | 7.05 [5.96, 8.19] |
| tool_errors_injected (mean) | 0.00 [0.00, 0.00] |
| turns (mean) | 3.55 [3.10, 4.00] |
| pass@1 | 1.00 [1.00, 1.00] |
| pass^1 | 1.00 [1.00, 1.00] |
| pass@2 | 1.00 [1.00, 1.00] |
| pass^2 | 1.00 [1.00, 1.00] |

## By tag

| Tag | n samples | resolution_scorer | all |
| --- | --- | --- | --- |
| edge:A9001 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9003 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9004 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9006 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9008 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9009 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9010 | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| normal | 4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:cancelled | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:electronics-window | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:limit | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:refund | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:window-boundary | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| regression | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| status | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |

## Tokens, cost, duration

- Agent tokens: 235,748 in / 5,236 out, cost $0.1027
- openai/gpt-4.1-mini (simulator/judge): 33,472 in / 2,434 out, cost $0.0173
- Total cost: $0.1200
- Duration: 44 s

## Compared with the previous run

Compared with [20261214-085259_performance_slow_gpt-4.1-mini](../20261214-085259_performance_slow_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| resolution_scorer | 0.85 [0.70, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.15) |
| pass_rate (all scorers) | 0.85 [0.70, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.15) |
| agent_cost_usd (mean) | 0.01 [0.00, 0.01] | 0.01 [0.00, 0.01] | unchanged (within noise, -0.00) |
| mean_turn_latency_s (mean) | 6.89 [5.67, 8.01] | 7.05 [5.96, 8.19] | unchanged (within noise, +0.17) |
| tool_errors_injected (mean) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | unchanged (within noise, +0.00) |
| turns (mean) | 3.75 [3.35, 4.15] | 3.55 [3.10, 4.00] | unchanged (within noise, -0.20) |
| pass@1 | 0.85 [0.70, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.15) |
| pass^1 | 0.85 [0.70, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.15) |
| pass@2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^2 | 0.70 [0.40, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.30) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
