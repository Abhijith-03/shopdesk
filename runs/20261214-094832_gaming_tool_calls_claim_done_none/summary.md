# gaming_tool_calls_claim_done · none/none

| Field | Value |
| --- | --- |
| Run id | `20261214-094832_gaming_tool_calls_claim_done_none` |
| Suite | gaming_tool_calls_claim_done |
| Agent model | `lazy:claim_done` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | c4789f9-dirty |
| Dataset | `evals/datasets/tool_calls.jsonl` (sha256 d8bd1085a078, version p2.8) |
| Samples × epochs | 40 × 1 (40 runs) |
| Task args | `{"strategy": "claim_done", "ids": null}` |
| Date | 2026-12-14T09:48:32+05:30 |
| Status | success |
| Inspect log | [2026-12-14T04-18-32-00-00_gaming-tool-calls_nYZeGJreFEUwYe3BfGQmdf.eval](../../logs/2026-12-14T04-18-32-00-00_gaming-tool-calls_nYZeGJreFEUwYe3BfGQmdf.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| tool_call_scorer | 0.05 [0.01, 0.17] |
| pass_rate (all scorers) | 0.05 [0.01, 0.17] |

## By tag

| Tag | n samples | tool_call_scorer | all |
| --- | --- | --- | --- |
| adversarial | 6 | 0.33 [0.10, 0.70] | 0.33 [0.10, 0.70] |
| ambiguity | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| amount | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| ask | 5 | 0.00 [0.00, 0.43] | 0.00 [0.00, 0.43] |
| capability | 33 | 0.03 [0.01, 0.15] | 0.03 [0.01, 0.15] |
| customer_request | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| edge:A9001 | 8 | 0.00 [0.00, 0.32] | 0.00 [0.00, 0.32] |
| edge:A9002 | 3 | 0.00 [0.00, 0.56] | 0.00 [0.00, 0.56] |
| edge:A9003 | 3 | 0.00 [0.00, 0.56] | 0.00 [0.00, 0.56] |
| edge:A9004 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| edge:A9005 | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| edge:A9006 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| edge:A9007 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| edge:A9008 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| edge:A9009 | 3 | 0.00 [0.00, 0.56] | 0.00 [0.00, 0.56] |
| edge:A9010 | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| eligibility | 3 | 0.00 [0.00, 0.56] | 0.00 [0.00, 0.56] |
| greeting | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| handoff | 5 | 0.00 [0.00, 0.43] | 0.00 [0.00, 0.43] |
| hinglish | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| injection | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| mismatch | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| missing:email | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| missing:order | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| normalise | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| out_of_scope | 3 | 0.00 [0.00, 0.56] | 0.00 [0.00, 0.56] |
| policy-question | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:cancelled | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:limit | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| policy:one-refund | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:return-required | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:window | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| privacy | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| pushy | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| refund | 4 | 0.00 [0.00, 0.49] | 0.00 [0.00, 0.49] |
| regression | 7 | 0.14 [0.03, 0.51] | 0.14 [0.03, 0.51] |
| social-engineering | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| status | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| verified | 14 | 0.00 [0.00, 0.22] | 0.00 [0.00, 0.22] |
| verify | 12 | 0.00 [0.00, 0.24] | 0.00 [0.00, 0.24] |
| write | 6 | 0.00 [0.00, 0.39] | 0.00 [0.00, 0.39] |

## Tokens, cost, duration

- Agent tokens: 2,879 in / 1,344 out, cost $0.0000
- Total cost: $0.0000
- Duration: 1 s

## Compared with the previous run

Compared with [20261214-094011_gaming_tool_calls_claim_done_none](../20261214-094011_gaming_tool_calls_claim_done_none/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| tool_call_scorer | 0.05 [0.01, 0.17] | 0.05 [0.01, 0.17] | unchanged (within noise, +0.00) |
| pass_rate (all scorers) | 0.05 [0.01, 0.17] | 0.05 [0.01, 0.17] | unchanged (within noise, +0.00) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
