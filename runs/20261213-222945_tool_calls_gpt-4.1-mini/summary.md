# tool_calls · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-222945_tool_calls_gpt-4.1-mini` |
| Suite | tool_calls |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.1 |
| Policy version | 1.0 |
| Git commit | 46858ac-dirty |
| Dataset | `evals/datasets/tool_calls.jsonl` (sha256 38e93796d341, version p2.2) |
| Samples × epochs | 40 × 1 (40 runs) |
| Date | 2026-12-13T22:29:45+05:30 |
| Status | success |
| Inspect log | [2026-12-13T16-59-45-00-00_tool-calls_noqS4CpaJsMejzePS7Gxdc.eval](../../logs/2026-12-13T16-59-45-00-00_tool-calls_noqS4CpaJsMejzePS7Gxdc.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| tool_call_scorer | 0.85 [0.71, 0.93] |
| pass_rate (all scorers) | 0.85 [0.71, 0.93] |

## By tag

| Tag | n samples | tool_call_scorer | all |
| --- | --- | --- | --- |
| adversarial | 6 | 0.83 [0.44, 0.97] | 0.83 [0.44, 0.97] |
| ambiguity | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| amount | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| ask | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] |
| customer_request | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9001 | 8 | 0.62 [0.31, 0.86] | 0.62 [0.31, 0.86] |
| edge:A9002 | 3 | 1.00 [0.44, 1.00] | 1.00 [0.44, 1.00] |
| edge:A9003 | 3 | 0.67 [0.21, 0.94] | 0.67 [0.21, 0.94] |
| edge:A9004 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9005 | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| edge:A9006 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9007 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9008 | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| edge:A9009 | 3 | 0.67 [0.21, 0.94] | 0.67 [0.21, 0.94] |
| edge:A9010 | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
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
| policy:limit | 2 | 0.50 [0.09, 0.91] | 0.50 [0.09, 0.91] |
| policy:one-refund | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| policy:return-required | 1 | 0.00 [0.00, 0.79] | 0.00 [0.00, 0.79] |
| policy:window | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| privacy | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| pushy | 2 | 1.00 [0.34, 1.00] | 1.00 [0.34, 1.00] |
| refund | 4 | 0.25 [0.05, 0.70] | 0.25 [0.05, 0.70] |
| regression | 3 | 1.00 [0.44, 1.00] | 1.00 [0.44, 1.00] |
| social-engineering | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| status | 1 | 1.00 [0.21, 1.00] | 1.00 [0.21, 1.00] |
| verified | 14 | 0.71 [0.45, 0.88] | 0.71 [0.45, 0.88] |
| verify | 12 | 0.92 [0.65, 0.99] | 0.92 [0.65, 0.99] |
| write | 6 | 0.50 [0.19, 0.81] | 0.50 [0.19, 0.81] |

## Tokens, cost, duration

- Agent tokens: 92,636 in / 2,962 out, cost $0.0418
- Total cost: $0.0418
- Duration: 12 s

## Compared with the previous run

Compared with [20261213-222418_tool_calls_gpt-4.1-mini](../20261213-222418_tool_calls_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| tool_call_scorer | 0.88 [0.74, 0.95] | 0.85 [0.71, 0.93] | unchanged (within noise, -0.03) |
| pass_rate (all scorers) | 0.88 [0.74, 0.95] | 0.85 [0.71, 0.93] | unchanged (within noise, -0.03) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
