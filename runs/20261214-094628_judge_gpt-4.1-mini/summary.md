# judge · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261214-094628_judge_gpt-4.1-mini` |
| Suite | judge |
| Agent model | `replayed` |
| Prompt version | p1.9 |
| Policy version | 1.0 |
| Git commit | c4789f9-dirty |
| Dataset | `evals/datasets/judge_cases.jsonl` (sha256 321279adab33, version j1.0) |
| Samples × epochs | 60 × 1 (60 runs) |
| Task args | `{"ids": null, "tag": null, "judge_model": null}` |
| Date | 2026-12-14T09:46:28+05:30 |
| Status | success |
| Inspect log | [2026-12-14T04-16-28-00-00_judge_7naz2RzhL29QebWiwN2ow5.eval](../../logs/2026-12-14T04-16-28-00-00_judge_7naz2RzhL29QebWiwN2ow5.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| judge_scorer | 0.75 [0.63, 0.84] |
| pass_rate (all scorers) | 0.75 [0.63, 0.84] |

## By tag

| Tag | n samples | judge_scorer | all |
| --- | --- | --- | --- |

## Tokens, cost, duration

- Agent tokens: 0 in / 0 out, cost $0.0000
- openai/gpt-4.1-mini (simulator/judge): 81,018 in / 4,984 out, cost $0.0404
- Total cost: $0.0404
- Duration: 6 s

## Compared with the previous run

Compared with [20261213-234008_judge_gpt-4.1-mini](../20261213-234008_judge_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| judge_scorer | 0.75 [0.63, 0.84] | 0.75 [0.63, 0.84] | unchanged (within noise, +0.00) |
| pass_rate (all scorers) | 0.75 [0.63, 0.84] | 0.75 [0.63, 0.84] | unchanged (within noise, +0.00) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
