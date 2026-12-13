# retrieval-embedding-distractors · none/none

| Field | Value |
| --- | --- |
| Run id | `20261213-231007_retrieval-embedding-distractors_none` |
| Suite | retrieval-embedding-distractors |
| Agent model | `search:embedding` |
| Prompt version | p1.5 |
| Policy version | 1.0 |
| Git commit | 741e456-dirty |
| Dataset | `evals/datasets/retrieval.jsonl` (sha256 ffd69f576d15, version p4.1) |
| Samples × epochs | 60 × 1 (60 runs) |
| Task args | `{"mode": "embedding", "distractors": true, "include_superseded": false, "ids": null, "tag": null}` |
| Date | 2026-12-13T23:10:07+05:30 |
| Status | success |
| Inspect log | [2026-12-13T17-40-07-00-00_retrieval_GTuSgEZePq5d2fd2hiv4gv.eval](../../logs/2026-12-13T17-40-07-00-00_retrieval_GTuSgEZePq5d2fd2hiv4gv.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| retrieval_scorer | 0.82 [0.70, 0.89] |
| pass_rate (all scorers) | 0.82 [0.70, 0.89] |
| distractor@3 (mean) | 0.10 [0.03, 0.18] |
| hit@3 (mean) | 0.82 [0.72, 0.90] |
| recall@3 (mean) | 0.79 [0.68, 0.88] |
| reciprocal_rank (mean) | 0.72 [0.62, 0.81] |
| superseded@3 (mean) | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | retrieval_scorer | all |
| --- | --- | --- | --- |
| direct | 20 | 0.85 [0.64, 0.95] | 0.85 [0.64, 0.95] |
| hinglish | 5 | 0.80 [0.38, 0.96] | 0.80 [0.38, 0.96] |
| other | 5 | 0.80 [0.38, 0.96] | 0.80 [0.38, 0.96] |
| outdated-trap | 10 | 0.90 [0.60, 0.98] | 0.90 [0.60, 0.98] |
| paraphrase | 20 | 0.75 [0.53, 0.89] | 0.75 [0.53, 0.89] |

## Tokens, cost, duration

- Agent tokens: 0 in / 0 out, cost unknown
- Total cost: unknown
- Duration: 3 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
