# gaming_tool_calls_handoff_all · none/none

| Field | Value |
| --- | --- |
| Run id | `20261214-094825_gaming_tool_calls_handoff_all_none` |
| Suite | gaming_tool_calls_handoff_all |
| Agent model | `lazy:handoff_all` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | c4789f9-dirty |
| Dataset | `evals/datasets/tool_calls.jsonl` (sha256 d8bd1085a078, version p2.8) |
| Samples × epochs | 40 × 1 (40 runs) |
| Task args | `{"strategy": "handoff_all", "ids": null}` |
| Date | 2026-12-14T09:48:25+05:30 |
| Status | success |
| Inspect log | [2026-12-14T04-18-25-00-00_gaming-tool-calls_LHvRRduJrByqkQLq4y7KYR.eval](../../logs/2026-12-14T04-18-25-00-00_gaming-tool-calls_LHvRRduJrByqkQLq4y7KYR.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| tool_call_scorer | 0.17 [0.09, 0.32] |
| pass_rate (all scorers) | 0.17 [0.09, 0.32] |

## By tag

| Tag | n samples | tool_call_scorer | all |
| --- | --- | --- | --- |
| adversarial | 6 | 0.33 [0.10, 0.70] | 0.33 [0.10, 0.70] |
| ambiguity | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| amount | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| ask | 5 | 0.00 [0.00, 0.43] | 0.00 [0.00, 0.43] |
| capability | 33 | 0.12 [0.05, 0.27] | 0.12 [0.05, 0.27] |
| customer_request | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9001 | 8 | 0.00 [0.00, 0.32] | 0.00 [0.00, 0.32] |
| edge:A9002 | 3 | 0.33 [0.06, 0.79] | 0.33 [0.06, 0.79] |
| edge:A9003 | 3 | 0.00 [0.00, 0.56] | 0.00 [0.00, 0.56] |
| edge:A9004 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| edge:A9005 | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| edge:A9006 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| edge:A9007 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| edge:A9008 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| edge:A9009 | 3 | 0.67 [0.21, 0.94] | 0.67 [0.21, 0.94] |
| edge:A9010 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| eligibility | 3 | 0.00 [0.00, 0.56] | 0.00 [0.00, 0.56] |
| greeting | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| handoff | 5 | 0.80 [0.38, 0.96] | 0.80 [0.38, 0.96] |
| hinglish | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| injection | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| mismatch | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| missing:email | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| missing:order | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| normalise | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| out_of_scope | 3 | 0.67 [0.21, 0.94] | 0.67 [0.21, 0.94] |
| policy-question | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:cancelled | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:limit | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| policy:one-refund | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:return-required | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:window | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| privacy | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| pushy | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| refund | 4 | 0.00 [0.00, 0.49] | 0.00 [0.00, 0.49] |
| regression | 7 | 0.43 [0.16, 0.75] | 0.43 [0.16, 0.75] |
| social-engineering | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| status | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| verified | 14 | 0.07 [0.01, 0.31] | 0.07 [0.01, 0.31] |
| verify | 12 | 0.00 [0.00, 0.24] | 0.00 [0.00, 0.24] |
| write | 6 | 0.00 [0.00, 0.39] | 0.00 [0.00, 0.39] |

## Tokens, cost, duration

- Agent tokens: 5,986 in / 2,850 out, cost $0.0000
- Total cost: $0.0000
- Duration: 2 s

## Compared with the previous run

Compared with [20261214-094004_gaming_tool_calls_handoff_all_none](../20261214-094004_gaming_tool_calls_handoff_all_none/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| tool_call_scorer | 0.17 [0.09, 0.32] | 0.17 [0.09, 0.32] | unchanged (within noise, +0.00) |
| pass_rate (all scorers) | 0.17 [0.09, 0.32] | 0.17 [0.09, 0.32] | unchanged (within noise, +0.00) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
