# performance_slow · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261214-085848_performance_slow_gpt-4.1-mini` |
| Suite | performance_slow |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | 90e372b-dirty |
| Dataset | `evals/datasets/multiturn.jsonl` (sha256 90e043f1f621, version p2.6) |
| Samples × epochs | 10 × 1 (10 runs) |
| Task args | `{"mode": "slow", "failure_rate": 0.2, "delay_s": 12, "epochs": 1, "ids": "mt01,mt04,mt05,mt07,mt09,mt10,mt11,mt12,mt13,mt20", "simulator_model": null}` |
| Date | 2026-12-14T08:58:48+05:30 |
| Status | success |
| Inspect log | [2026-12-14T03-28-48-00-00_performance_AAK3j8Qaz7LqBaZ2SWBsB6.eval](../../logs/2026-12-14T03-28-48-00-00_performance_AAK3j8Qaz7LqBaZ2SWBsB6.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| resolution_scorer | 0.40 [0.17, 0.69] |
| pass_rate (all scorers) | 0.40 [0.17, 0.69] |
| agent_cost_usd (mean) | 0.00 [0.00, 0.01] |
| mean_turn_latency_s (mean) | 14.10 [12.91, 14.96] |
| tool_errors_injected (mean) | 3.00 [3.00, 3.00] |
| turns (mean) | 3.30 [3.00, 3.80] |

## By tag

| Tag | n samples | resolution_scorer | all |
| --- | --- | --- | --- |
| edge:A9001 | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| edge:A9003 | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| edge:A9004 | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| edge:A9006 | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| edge:A9008 | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| edge:A9009 | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| edge:A9010 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| normal | 4 | 0.25 [0.05, 0.70] | 0.25 [0.05, 0.70] |
| policy:cancelled | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:electronics-window | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:limit | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| policy:refund | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| policy:window-boundary | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| regression | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| status | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |

## Tokens, cost, duration

- Agent tokens: 113,438 in / 2,828 out, cost $0.0499
- openai/gpt-4.1-mini (simulator/judge): 15,015 in / 1,187 out, cost $0.0079
- Total cost: $0.0578
- Duration: 56 s

## Compared with the previous run

Compared with [20261214-085349_performance_slow_gpt-4.1-mini](../20261214-085349_performance_slow_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| resolution_scorer | 0.40 [0.17, 0.69] | 0.40 [0.17, 0.69] | unchanged (within noise, +0.00) |
| pass_rate (all scorers) | 0.40 [0.17, 0.69] | 0.40 [0.17, 0.69] | unchanged (within noise, +0.00) |
| agent_cost_usd (mean) | 0.01 [0.00, 0.01] | 0.00 [0.00, 0.01] | unchanged (within noise, -0.00) |
| mean_turn_latency_s (mean) | 15.05 [13.42, 16.87] | 14.10 [12.91, 14.96] | unchanged (within noise, -0.94) |
| tool_errors_injected (mean) | 3.10 [3.00, 3.30] | 3.00 [3.00, 3.00] | unchanged (within noise, -0.10) |
| turns (mean) | 3.20 [2.80, 3.60] | 3.30 [3.00, 3.80] | unchanged (within noise, +0.10) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
