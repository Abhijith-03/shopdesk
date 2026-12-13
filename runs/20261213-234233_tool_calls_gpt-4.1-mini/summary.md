# tool_calls · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-234233_tool_calls_gpt-4.1-mini` |
| Suite | tool_calls |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.7 |
| Policy version | 1.0 |
| Git commit | 928e851-dirty |
| Dataset | `evals/datasets/tool_calls.jsonl` (sha256 91c6c9c57a03, version p2.5) |
| Samples × epochs | 1 × 5 (5 runs) |
| Task args | `{"ids": "tc35", "tag": null, "epochs": 5}` |
| Date | 2026-12-13T23:42:33+05:30 |
| Status | success |
| Inspect log | [2026-12-13T18-12-33-00-00_tool-calls_XX2u5PYtYTeEnVNjrDkKq8.eval](../../logs/2026-12-13T18-12-33-00-00_tool-calls_XX2u5PYtYTeEnVNjrDkKq8.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| tool_call_scorer | 0.00 [0.00, 0.00] |
| pass_rate (all scorers) | 0.00 [0.00, 0.00] |
| pass@1 | 0.00 [0.00, 0.00] |
| pass^1 | 0.00 [0.00, 0.00] |
| pass@2 | 0.00 [0.00, 0.00] |
| pass^2 | 0.00 [0.00, 0.00] |
| pass@3 | 0.00 [0.00, 0.00] |
| pass^3 | 0.00 [0.00, 0.00] |
| pass@4 | 0.00 [0.00, 0.00] |
| pass^4 | 0.00 [0.00, 0.00] |
| pass@5 | 0.00 [0.00, 0.00] |
| pass^5 | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | tool_call_scorer | all |
| --- | --- | --- | --- |
| handoff | 1 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| out_of_scope | 1 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |

## Tokens, cost, duration

- Agent tokens: 20,232 in / 641 out, cost $0.0091
- Total cost: $0.0091
- Duration: 9 s

## Compared with the previous run

Compared with [20261213-234219_tool_calls_gpt-4.1-mini](../20261213-234219_tool_calls_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| tool_call_scorer | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass_rate (all scorers) | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass@1 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass^1 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass@2 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass^2 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass@3 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass^3 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass@4 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass^4 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass@5 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |
| pass^5 | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | worse |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
