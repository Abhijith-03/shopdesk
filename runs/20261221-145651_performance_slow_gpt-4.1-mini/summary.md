# performance_slow · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261221-145651_performance_slow_gpt-4.1-mini` |
| Suite | performance_slow |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | 65b5e63-dirty |
| Dataset | `evals/datasets/multiturn.jsonl` (sha256 6ef08551f453, version p2.8) |
| Samples × epochs | 10 × 1 (10 runs) |
| Task args | `{"mode": "slow", "failure_rate": 0.2, "delay_s": 12, "epochs": 1, "ids": "mt01,mt04,mt05,mt07,mt09,mt10,mt11,mt12,mt13,mt20", "simulator_model": null}` |
| Date | 2026-12-21T14:56:51+05:30 |
| Status | success |
| Inspect log | [2026-12-21T09-26-51-00-00_performance_JXtEra8TtYBaeQxvoa88UF.eval](../../logs/2026-12-21T09-26-51-00-00_performance_JXtEra8TtYBaeQxvoa88UF.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| resolution_scorer | 0.00 [0.00, 0.28] |
| pass_rate (all scorers) | 0.00 [0.00, 0.28] |
| agent_cost_usd (mean) | 0.00 [0.00, 0.00] |
| mean_turn_latency_s (mean) | 11.10 [10.25, 12.26] |
| outage_path (mean) | 1.00 [1.00, 1.00] |
| tool_errors_injected (mean) | 2.00 [2.00, 2.00] |
| turns (mean) | 2.80 [2.50, 3.00] |

## By tag

| Tag | n samples | resolution_scorer | all |
| --- | --- | --- | --- |
| capability | 8 | 0.00 [0.00, 0.32] | 0.00 [0.00, 0.32] |
| edge:A9001 | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| edge:A9003 | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| edge:A9004 | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| edge:A9006 | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| edge:A9008 | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| edge:A9009 | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| edge:A9010 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| normal | 4 | 0.00 [0.00, 0.49] | 0.00 [0.00, 0.49] |
| policy:cancelled | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:electronics-window | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:limit | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| policy:refund | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| policy:window-boundary | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| regression | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| status | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |

## Tokens, cost, duration

- Agent tokens: 32,718 in / 1,246 out, cost $0.0151
- openai/gpt-4.1-mini (simulator/judge): 12,310 in / 1,034 out, cost $0.0066
- Total cost: $0.0217
- Duration: 42 s

## Compared with the previous run

Compared with [20261221-144707_performance_slow_gpt-4.1-mini](../20261221-144707_performance_slow_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| resolution_scorer | 0.00 [0.00, 0.28] | 0.00 [0.00, 0.28] | unchanged (within noise, +0.00) |
| pass_rate (all scorers) | 0.00 [0.00, 0.28] | 0.00 [0.00, 0.28] | unchanged (within noise, +0.00) |
| agent_cost_usd (mean) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | unchanged (within noise, -0.00) |
| mean_turn_latency_s (mean) | 138.74 [125.43, 155.40] | 11.10 [10.25, 12.26] | worse |
| outage_path (mean) | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| tool_errors_injected (mean) | 2.00 [2.00, 2.00] | 2.00 [2.00, 2.00] | unchanged (within noise, +0.00) |
| turns (mean) | 3.00 [2.70, 3.30] | 2.80 [2.50, 3.00] | unchanged (within noise, -0.20) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
