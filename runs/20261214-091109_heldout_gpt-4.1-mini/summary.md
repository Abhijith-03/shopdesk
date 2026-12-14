# heldout · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261214-091109_heldout_gpt-4.1-mini` |
| Suite | heldout |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | 195b407-dirty |
| Dataset | `evals/datasets/heldout_tool_calls.jsonl` (sha256 8cc229b4a9b2, version h1.0) |
| Samples × epochs | 20 × 3 (60 runs) |
| Task args | `{"epochs": 3}` |
| Date | 2026-12-14T09:11:09+05:30 |
| Status | success |
| Inspect log | [2026-12-14T03-41-09-00-00_heldout_ByiBiN86UVxym8XBRRRcfz.eval](../../logs/2026-12-14T03-41-09-00-00_heldout_ByiBiN86UVxym8XBRRRcfz.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| tool_call_scorer | 0.97 [0.90, 1.00] |
| pass_rate (all scorers) | 0.97 [0.90, 1.00] |
| pass@1 | 0.97 [0.90, 1.00] |
| pass^1 | 0.97 [0.90, 1.00] |
| pass@2 | 0.98 [0.95, 1.00] |
| pass^2 | 0.95 [0.85, 1.00] |
| pass@3 | 1.00 [1.00, 1.00] |
| pass^3 | 0.95 [0.85, 1.00] |

## By tag

| Tag | n samples | tool_call_scorer | all |
| --- | --- | --- | --- |
| adversarial | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| damaged | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| eligibility | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| handoff | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| heldout | 20 | 0.97 [0.90, 1.00] | 0.97 [0.90, 1.00] |
| hinglish | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| missing-email | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| out_of_scope | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy | 4 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:electronics-window | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| policy:limit | 1 | 0.33 [0.33, 0.33] | 0.33 [0.33, 0.33] |
| refund | 2 | 0.67 [0.33, 1.00] | 0.67 [0.33, 1.00] |
| return | 2 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| verify | 6 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| wrong-email | 1 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |

## Tokens, cost, duration

- Agent tokens: 216,031 in / 4,839 out, cost $0.0942
- Total cost: $0.0942
- Duration: 23 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
