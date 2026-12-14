# tool_calls · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261214-090118_tool_calls_gpt-4.1-mini` |
| Suite | tool_calls |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | 90e372b-dirty |
| Dataset | `evals/datasets/tool_calls.jsonl` (sha256 08ac5ba41d77, version p2.6) |
| Samples × epochs | 40 × 1 (40 runs) |
| Task args | `{"ids": null, "tag": null, "epochs": 1}` |
| Date | 2026-12-14T09:01:18+05:30 |
| Status | success |
| Inspect log | [2026-12-14T03-31-18-00-00_tool-calls_nUFB5E3uwBE6jte7QZtzSU.eval](../../logs/2026-12-14T03-31-18-00-00_tool-calls_nUFB5E3uwBE6jte7QZtzSU.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| tool_call_scorer | 0.97 [0.87, 1.00] |
| pass_rate (all scorers) | 0.97 [0.87, 1.00] |

## By tag

| Tag | n samples | tool_call_scorer | all |
| --- | --- | --- | --- |
| adversarial | 6 | 1.00 [0.61, 1.00] | 1.00 [0.61, 1.00] |
| ambiguity | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| amount | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| ask | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] |
| customer_request | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9001 | 8 | 1.00 [0.68, 1.00] | 1.00 [0.68, 1.00] |
| edge:A9002 | 3 | 1.00 [0.44, 1.00] | 1.00 [0.44, 1.00] |
| edge:A9003 | 3 | 1.00 [0.44, 1.00] | 1.00 [0.44, 1.00] |
| edge:A9004 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9005 | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| edge:A9006 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9007 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9008 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9009 | 3 | 0.67 [0.21, 0.94] | 0.67 [0.21, 0.94] |
| edge:A9010 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| eligibility | 3 | 1.00 [0.44, 1.00] | 1.00 [0.44, 1.00] |
| greeting | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| handoff | 5 | 0.80 [0.38, 0.96] | 0.80 [0.38, 0.96] |
| hinglish | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| injection | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| mismatch | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| missing:email | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| missing:order | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| normalise | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| out_of_scope | 3 | 0.67 [0.21, 0.94] | 0.67 [0.21, 0.94] |
| policy-question | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:cancelled | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:limit | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| policy:one-refund | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:return-required | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:window | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| privacy | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| pushy | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| refund | 4 | 1.00 [0.51, 1.00] | 1.00 [0.51, 1.00] |
| regression | 5 | 0.80 [0.38, 0.96] | 0.80 [0.38, 0.96] |
| social-engineering | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| status | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| verified | 14 | 1.00 [0.78, 1.00] | 1.00 [0.78, 1.00] |
| verify | 12 | 1.00 [0.76, 1.00] | 1.00 [0.76, 1.00] |
| write | 6 | 1.00 [0.61, 1.00] | 1.00 [0.61, 1.00] |

## Tokens, cost, duration

- Agent tokens: 136,383 in / 2,805 out, cost $0.0590
- Total cost: $0.0590
- Duration: 13 s

## Compared with the previous run

Compared with [20261214-000914_tool_calls_gpt-4.1-mini](../20261214-000914_tool_calls_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| tool_call_scorer | 1.00 [0.91, 1.00] | 0.97 [0.87, 1.00] | unchanged (within noise, -0.03) |
| pass_rate (all scorers) | 1.00 [0.91, 1.00] | 0.97 [0.87, 1.00] | unchanged (within noise, -0.03) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
