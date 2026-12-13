# tool_calls · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261214-000855_tool_calls_gpt-4.1-mini` |
| Suite | tool_calls |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | e494da2-dirty |
| Dataset | `evals/datasets/tool_calls.jsonl` (sha256 08ac5ba41d77, version p2.6) |
| Samples × epochs | 1 × 10 (10 runs) |
| Task args | `{"ids": null, "tag": null, "epochs": 1}` |
| Date | 2026-12-14T00:08:55+05:30 |
| Status | success |
| Inspect log | [2026-12-13T18-38-55-00-00_tool-calls_Gpn3Z2qomiqS4xUryqExqN.eval](../../logs/2026-12-13T18-38-55-00-00_tool-calls_Gpn3Z2qomiqS4xUryqExqN.eval) (`uv run inspect view`) |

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

| Tag | n samples | tool_call_scorer | all |
| --- | --- | --- | --- |
| edge:A9005 | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| verify | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |

## Tokens, cost, duration

- Agent tokens: 51,606 in / 963 out, cost $0.0222
- Total cost: $0.0222
- Duration: 7 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
