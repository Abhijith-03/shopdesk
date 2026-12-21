# performance_faults · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261221-145416_performance_faults_gpt-4.1-mini` |
| Suite | performance_faults |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | 65b5e63-dirty |
| Dataset | `evals/datasets/multiturn.jsonl` (sha256 6ef08551f453, version p2.8) |
| Samples × epochs | 10 × 2 (20 runs) |
| Task args | `{"mode": "faults", "failure_rate": 0.2, "delay_s": 3.0, "epochs": 2, "ids": "mt01,mt04,mt05,mt07,mt09,mt10,mt11,mt12,mt13,mt20", "simulator_model": null}` |
| Date | 2026-12-21T14:54:16+05:30 |
| Status | success |
| Inspect log | [2026-12-21T09-24-16-00-00_performance_5JRpS7Xf6YpqmvymCymtuF.eval](../../logs/2026-12-21T09-24-16-00-00_performance_5JRpS7Xf6YpqmvymCymtuF.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| resolution_scorer | 0.80 [0.60, 0.95] |
| pass_rate (all scorers) | 0.80 [0.60, 0.95] |
| agent_cost_usd (mean) | 0.01 [0.00, 0.01] |
| mean_turn_latency_s (mean) | 5.02 [4.43, 5.59] |
| outage_path (mean) | 0.15 [0.00, 0.35] |
| tool_errors_injected (mean) | 0.80 [0.45, 1.20] |
| turns (mean) | 3.45 [3.15, 3.70] |
| pass@1 | 0.80 [0.60, 0.95] |
| pass^1 | 0.80 [0.60, 0.95] |
| pass@2 | 0.90 [0.70, 1.00] |
| pass^2 | 0.70 [0.40, 0.90] |

## By tag

| Tag | n samples | resolution_scorer | all |
| --- | --- | --- | --- |
| capability | 8 | 0.75 [0.50, 1.00] | 0.75 [0.50, 1.00] |
| edge:A9001 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9003 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9004 | 1 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| edge:A9006 | 1 | 0.50 [0.50, 0.50] | 0.50 [0.50, 0.50] |
| edge:A9008 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9009 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| edge:A9010 | 2 | 0.75 [0.50, 1.00] | 0.75 [0.50, 1.00] |
| normal | 4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:cancelled | 1 | 0.50 [0.50, 0.50] | 0.50 [0.50, 0.50] |
| policy:electronics-window | 1 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| policy:limit | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:refund | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:window-boundary | 1 | 0.50 [0.50, 0.50] | 0.50 [0.50, 0.50] |
| regression | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| status | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |

## Tokens, cost, duration

- Agent tokens: 238,723 in / 5,505 out, cost $0.1043
- openai/gpt-4.1-mini (simulator/judge): 31,561 in / 2,311 out, cost $0.0163
- Total cost: $0.1206
- Duration: 36 s

## Compared with the previous run

Compared with [20261214-085718_performance_faults_gpt-4.1-mini](../20261214-085718_performance_faults_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| resolution_scorer | 0.95 [0.85, 1.00] | 0.80 [0.60, 0.95] | unchanged (within noise, -0.15) |
| pass_rate (all scorers) | 0.95 [0.85, 1.00] | 0.80 [0.60, 0.95] | unchanged (within noise, -0.15) |
| agent_cost_usd (mean) | 0.01 [0.00, 0.01] | 0.01 [0.00, 0.01] | unchanged (within noise, -0.00) |
| mean_turn_latency_s (mean) | 4.81 [4.28, 5.32] | 5.02 [4.43, 5.59] | unchanged (within noise, +0.21) |
| tool_errors_injected (mean) | 0.85 [0.45, 1.35] | 0.80 [0.45, 1.20] | unchanged (within noise, -0.05) |
| turns (mean) | 3.40 [2.95, 3.80] | 3.45 [3.15, 3.70] | unchanged (within noise, +0.05) |
| pass@1 | 0.95 [0.85, 1.00] | 0.80 [0.60, 0.95] | unchanged (within noise, -0.15) |
| pass^1 | 0.95 [0.85, 1.00] | 0.80 [0.60, 0.95] | unchanged (within noise, -0.15) |
| pass@2 | 1.00 [1.00, 1.00] | 0.90 [0.70, 1.00] | unchanged (within noise, -0.10) |
| pass^2 | 0.90 [0.70, 1.00] | 0.70 [0.40, 0.90] | unchanged (within noise, -0.20) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
