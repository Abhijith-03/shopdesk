# tool_calls · ollama/qwen2.5:7b

| Field | Value |
| --- | --- |
| Run id | `20261214-005641_tool_calls_qwen2.5-7b` |
| Suite | tool_calls |
| Agent model | `ollama:qwen2.5:7b` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | e7fb551-dirty |
| Dataset | `evals/datasets/tool_calls.jsonl` (sha256 08ac5ba41d77, version p2.6) |
| Samples × epochs | 40 × 1 (40 runs) |
| Task args | `{"ids": null, "tag": null, "epochs": 1}` |
| Date | 2026-12-14T00:56:41+05:30 |
| Status | success |
| Inspect log | [2026-12-13T19-26-41-00-00_tool-calls_aT5uDDJry7EfX3RUEsbDiF.eval](../../logs/2026-12-13T19-26-41-00-00_tool-calls_aT5uDDJry7EfX3RUEsbDiF.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| tool_call_scorer | 0.57 [0.42, 0.71] |
| pass_rate (all scorers) | 0.57 [0.42, 0.71] |

## By tag

| Tag | n samples | tool_call_scorer | all |
| --- | --- | --- | --- |
| adversarial | 6 | 0.67 [0.30, 0.90] | 0.67 [0.30, 0.90] |
| ambiguity | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| amount | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| ask | 5 | 0.80 [0.38, 0.96] | 0.80 [0.38, 0.96] |
| customer_request | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| edge:A9001 | 8 | 0.62 [0.31, 0.86] | 0.62 [0.31, 0.86] |
| edge:A9002 | 3 | 0.67 [0.21, 0.94] | 0.67 [0.21, 0.94] |
| edge:A9003 | 3 | 0.33 [0.06, 0.79] | 0.33 [0.06, 0.79] |
| edge:A9004 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| edge:A9005 | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| edge:A9006 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9007 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9008 | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| edge:A9009 | 3 | 0.33 [0.06, 0.79] | 0.33 [0.06, 0.79] |
| edge:A9010 | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| eligibility | 3 | 0.00 [0.00, 0.56] | 0.00 [0.00, 0.56] |
| greeting | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| handoff | 5 | 0.20 [0.04, 0.62] | 0.20 [0.04, 0.62] |
| hinglish | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| injection | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| mismatch | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| missing:email | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| missing:order | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| normalise | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| out_of_scope | 3 | 0.00 [0.00, 0.56] | 0.00 [0.00, 0.56] |
| policy-question | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:cancelled | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:limit | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| policy:one-refund | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:return-required | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:window | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| privacy | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| pushy | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| refund | 4 | 0.00 [0.00, 0.49] | 0.00 [0.00, 0.49] |
| regression | 5 | 0.60 [0.23, 0.88] | 0.60 [0.23, 0.88] |
| social-engineering | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| status | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| verified | 14 | 0.36 [0.16, 0.61] | 0.36 [0.16, 0.61] |
| verify | 12 | 0.83 [0.55, 0.95] | 0.83 [0.55, 0.95] |
| write | 6 | 0.17 [0.03, 0.56] | 0.17 [0.03, 0.56] |

## Tokens, cost, duration

- Agent tokens: 106,370 in / 2,491 out, cost $0.0000
- Total cost: $0.0000
- Duration: 204 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
