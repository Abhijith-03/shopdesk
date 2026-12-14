# performance_baseline · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261214-085141_performance_baseline_gpt-4.1-mini` |
| Suite | performance_baseline |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | 90e372b-dirty |
| Dataset | `evals/datasets/multiturn.jsonl` (sha256 90e043f1f621, version p2.6) |
| Samples × epochs | 10 × 2 (20 runs) |
| Task args | `{"mode": "baseline", "failure_rate": 0.2, "delay_s": 3.0, "epochs": 2, "ids": "mt01,mt04,mt05,mt07,mt09,mt10,mt11,mt12,mt13,mt20", "simulator_model": null}` |
| Date | 2026-12-14T08:51:41+05:30 |
| Status | success |
| Inspect log | [2026-12-14T03-21-41-00-00_performance_H2orCJsrqxtjhNFzTTEHqz.eval](../../logs/2026-12-14T03-21-41-00-00_performance_H2orCJsrqxtjhNFzTTEHqz.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| resolution_scorer | 1.00 [1.00, 1.00] |
| pass_rate (all scorers) | 1.00 [1.00, 1.00] |
| agent_cost_usd (mean) | 0.01 [0.00, 0.01] |
| mean_turn_latency_s (mean) | 4.41 [3.98, 4.80] |
| tool_errors_injected (mean) | 0.00 [0.00, 0.00] |
| turns (mean) | 3.50 [3.10, 3.90] |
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

- Agent tokens: 236,814 in / 5,323 out, cost $0.1032
- openai/gpt-4.1-mini (simulator/judge): 32,911 in / 2,462 out, cost $0.0171
- Total cost: $0.1203
- Duration: 31 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
