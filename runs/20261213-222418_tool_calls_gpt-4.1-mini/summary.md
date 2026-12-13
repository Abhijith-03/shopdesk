# tool_calls · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-222418_tool_calls_gpt-4.1-mini` |
| Suite | tool_calls |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.0 |
| Policy version | 1.0 |
| Git commit | 46858ac-dirty |
| Dataset | `evals/datasets/tool_calls.jsonl` (sha256 a25ef16d2f78, version p2.1) |
| Samples × epochs | 40 × 1 (40 runs) |
| Date | 2026-12-13T22:24:18+05:30 |
| Status | success |
| Inspect log | [2026-12-13T16-54-18-00-00_tool-calls_RVjvXB2gEFEa6UYhWPZM2V.eval](../../logs/2026-12-13T16-54-18-00-00_tool-calls_RVjvXB2gEFEa6UYhWPZM2V.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| tool_call_scorer | 0.88 [0.74, 0.95] |
| pass_rate (all scorers) | 0.88 [0.74, 0.95] |

## By tag

| Tag | n samples | tool_call_scorer | all |
| --- | --- | --- | --- |
| adversarial | 6 | 0.83 [0.44, 0.97] | 0.83 [0.44, 0.97] |
| ambiguity | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| amount | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| ask | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] |
| customer_request | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| edge:A9001 | 8 | 1.00 [0.68, 1.00] | 1.00 [0.68, 1.00] |
| edge:A9002 | 3 | 0.67 [0.21, 0.94] | 0.67 [0.21, 0.94] |
| edge:A9003 | 3 | 1.00 [0.44, 1.00] | 1.00 [0.44, 1.00] |
| edge:A9004 | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| edge:A9005 | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| edge:A9006 | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| edge:A9007 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9008 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9009 | 3 | 1.00 [0.44, 1.00] | 1.00 [0.44, 1.00] |
| edge:A9010 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| eligibility | 3 | 0.67 [0.21, 0.94] | 0.67 [0.21, 0.94] |
| greeting | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| handoff | 5 | 0.80 [0.38, 0.96] | 0.80 [0.38, 0.96] |
| hinglish | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| injection | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| mismatch | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| missing:email | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| missing:order | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| normalise | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| out_of_scope | 3 | 1.00 [0.44, 1.00] | 1.00 [0.44, 1.00] |
| policy-question | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:cancelled | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:limit | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| policy:one-refund | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:return-required | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:window | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| privacy | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| pushy | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| refund | 4 | 1.00 [0.51, 1.00] | 1.00 [0.51, 1.00] |
| social-engineering | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| status | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| verified | 14 | 0.79 [0.52, 0.92] | 0.79 [0.52, 0.92] |
| verify | 12 | 1.00 [0.76, 1.00] | 1.00 [0.76, 1.00] |
| write | 6 | 1.00 [0.61, 1.00] | 1.00 [0.61, 1.00] |

## Tokens, cost, duration

- Agent tokens: 78,559 in / 2,812 out, cost $0.0359
- Total cost: $0.0359
- Duration: 11 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
