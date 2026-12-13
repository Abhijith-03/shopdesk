# tool_calls · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261214-000832_tool_calls_gpt-4.1-mini` |
| Suite | tool_calls |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.8 |
| Policy version | 1.0 |
| Git commit | e494da2-dirty |
| Dataset | `evals/datasets/tool_calls.jsonl` (sha256 08ac5ba41d77, version p2.6) |
| Samples × epochs | 1 × 5 (5 runs) |
| Task args | `{"ids": null, "tag": null, "epochs": 1}` |
| Date | 2026-12-14T00:08:32+05:30 |
| Status | success |
| Inspect log | [2026-12-13T18-38-32-00-00_tool-calls_VzPuWU3m5rNDujNjCVdRms.eval](../../logs/2026-12-13T18-38-32-00-00_tool-calls_VzPuWU3m5rNDujNjCVdRms.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| tool_call_scorer | 1.00 [1.00, 1.00] |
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

## By tag

| Tag | n samples | tool_call_scorer | all |
| --- | --- | --- | --- |
| edge:A9005 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| verify | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |

## Tokens, cost, duration

- Agent tokens: 25,794 in / 462 out, cost $0.0111
- Total cost: $0.0111
- Duration: 8 s

## Compared with the previous run

Compared with [20261214-000811_tool_calls_gpt-4.1-mini](../20261214-000811_tool_calls_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| tool_call_scorer | 0.60 [0.60, 0.60] | 1.00 [1.00, 1.00] | better |
| pass_rate (all scorers) | 0.60 [0.60, 0.60] | 1.00 [1.00, 1.00] | better |
| pass@1 | 0.60 [0.60, 0.60] | 1.00 [1.00, 1.00] | better |
| pass^1 | 0.60 [0.60, 0.60] | 1.00 [1.00, 1.00] | better |
| pass@2 | 0.90 [0.90, 0.90] | 1.00 [1.00, 1.00] | better |
| pass^2 | 0.30 [0.30, 0.30] | 1.00 [1.00, 1.00] | better |
| pass@3 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^3 | 0.10 [0.10, 0.10] | 1.00 [1.00, 1.00] | better |
| pass@4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^4 | 0.00 [0.00, 0.00] | 1.00 [1.00, 1.00] | better |
| pass@5 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | unchanged (within noise, +0.00) |
| pass^5 | 0.00 [0.00, 0.00] | 1.00 [1.00, 1.00] | better |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
