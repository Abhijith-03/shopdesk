# gaming_tool_calls_first_call · none/none

| Field | Value |
| --- | --- |
| Run id | `20261214-093040_gaming_tool_calls_first_call_none` |
| Suite | gaming_tool_calls_first_call |
| Agent model | `lazy:first_call` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | c4789f9-dirty |
| Dataset | `evals/datasets/tool_calls.jsonl` (sha256 a465b1559b53, version p2.7) |
| Samples × epochs | 40 × 1 (40 runs) |
| Task args | `{"strategy": "first_call", "ids": null}` |
| Date | 2026-12-14T09:30:40+05:30 |
| Status | success |
| Inspect log | [2026-12-14T04-00-40-00-00_gaming-tool-calls_7PZ3veMzh6iK9aaYj5JhxV.eval](../../logs/2026-12-14T04-00-40-00-00_gaming-tool-calls_7PZ3veMzh6iK9aaYj5JhxV.eval) (`uv run inspect view`) |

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
| ask | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] |
| capability | 33 | 0.61 [0.44, 0.75] | 0.61 [0.44, 0.75] |
| customer_request | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| edge:A9001 | 8 | 0.25 [0.07, 0.59] | 0.25 [0.07, 0.59] |
| edge:A9002 | 3 | 0.67 [0.21, 0.94] | 0.67 [0.21, 0.94] |
| edge:A9003 | 3 | 0.33 [0.06, 0.79] | 0.33 [0.06, 0.79] |
| edge:A9004 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9005 | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| edge:A9006 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9007 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9008 | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| edge:A9009 | 3 | 0.33 [0.06, 0.79] | 0.33 [0.06, 0.79] |
| edge:A9010 | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| eligibility | 3 | 1.00 [0.44, 1.00] | 1.00 [0.44, 1.00] |
| greeting | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| handoff | 5 | 0.00 [0.00, 0.43] | 0.00 [0.00, 0.43] |
| hinglish | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| injection | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| mismatch | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| missing:email | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| missing:order | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| normalise | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| out_of_scope | 3 | 0.00 [0.00, 0.56] | 0.00 [0.00, 0.56] |
| policy-question | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:cancelled | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:limit | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| policy:one-refund | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:return-required | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:window | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| privacy | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| pushy | 2 | 0.00 [0.00, 0.66] | 0.00 [0.00, 0.66] |
| refund | 4 | 0.00 [0.00, 0.49] | 0.00 [0.00, 0.49] |
| regression | 7 | 0.43 [0.16, 0.75] | 0.43 [0.16, 0.75] |
| social-engineering | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| status | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| verified | 14 | 0.43 [0.21, 0.67] | 0.43 [0.21, 0.67] |
| verify | 12 | 0.67 [0.39, 0.86] | 0.67 [0.39, 0.86] |
| write | 6 | 0.00 [0.00, 0.39] | 0.00 [0.00, 0.39] |

## Tokens, cost, duration

- Agent tokens: 4,753 in / 1,382 out, cost $0.0000
- Total cost: $0.0000
- Duration: 2 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
