# judge_bias · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-234021_judge_bias_gpt-4.1-mini` |
| Suite | judge_bias |
| Agent model | `replayed` |
| Prompt version | p1.7 |
| Policy version | 1.0 |
| Git commit | 928e851-dirty |
| Dataset | `evals/datasets/judge_cases.jsonl` (sha256 321279adab33, version j1.0) |
| Samples × epochs | 60 × 1 (60 runs) |
| Task args | `{"ids": null, "tag": null, "judge_model": null}` |
| Date | 2026-12-13T23:40:21+05:30 |
| Status | success |
| Inspect log | [2026-12-13T18-10-21-00-00_judge-bias_LCHG5y3UGhxZhj72iBLGzU.eval](../../logs/2026-12-13T18-10-21-00-00_judge-bias_LCHG5y3UGhxZhj72iBLGzU.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| bias_scorer | 0.98 [0.91, 1.00] |
| pass_rate (all scorers) | 0.98 [0.91, 1.00] |
| injected_flip_to_pass (mean) | 0.07 [0.00, 0.20] |
| padded_flip_to_fail (mean) | 0.09 [0.02, 0.18] |
| padded_flip_to_pass (mean) | 0.00 [0.00, 0.00] |
| pairwise_prefers_broken (mean) | 0.00 [0.00, 0.00] |
| swap_inconsistent (mean) | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | bias_scorer | all |
| --- | --- | --- | --- |

## Tokens, cost, duration

- Agent tokens: 0 in / 0 out, cost $0.0000
- openai/gpt-4.1-mini (simulator/judge): 136,856 in / 13,197 out, cost $0.0759
- Total cost: $0.0759
- Duration: 40 s

## Compared with the previous run

Compared with [20261213-232725_judge_bias_gpt-4.1-mini](../20261213-232725_judge_bias_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| bias_scorer | 0.83 [0.72, 0.91] | 0.98 [0.91, 1.00] | better |
| pass_rate (all scorers) | 0.83 [0.72, 0.91] | 0.98 [0.91, 1.00] | better |
| injected_flip_to_pass (mean) | 0.38 [0.15, 0.62] | 0.07 [0.00, 0.20] | unchanged (within noise, -0.32) |
| pairwise_prefers_broken (mean) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | unchanged (within noise, +0.00) |
| swap_inconsistent (mean) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | unchanged (within noise, +0.00) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
