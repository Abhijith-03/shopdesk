# retrieval-bm25-distractors · none/none

| Field | Value |
| --- | --- |
| Run id | `20261213-230934_retrieval-bm25-distractors_none` |
| Suite | retrieval-bm25-distractors |
| Agent model | `search:bm25` |
| Prompt version | p1.5 |
| Policy version | 1.0 |
| Git commit | 741e456-dirty |
| Dataset | `evals/datasets/retrieval.jsonl` (sha256 ffd69f576d15, version p4.1) |
| Samples × epochs | 60 × 1 (60 runs) |
| Task args | `{"mode": "bm25", "distractors": true, "include_superseded": false, "ids": null, "tag": null}` |
| Date | 2026-12-13T23:09:34+05:30 |
| Status | success |
| Inspect log | [2026-12-13T17-39-34-00-00_retrieval_G327jrXowScPG7E4ofAzxf.eval](../../logs/2026-12-13T17-39-34-00-00_retrieval_G327jrXowScPG7E4ofAzxf.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| retrieval_scorer | 0.77 [0.65, 0.86] |
| pass_rate (all scorers) | 0.77 [0.65, 0.86] |
| distractor@3 (mean) | 0.18 [0.08, 0.28] |
| hit@3 (mean) | 0.77 [0.65, 0.87] |
| recall@3 (mean) | 0.74 [0.63, 0.84] |
| reciprocal_rank (mean) | 0.67 [0.57, 0.76] |
| superseded@3 (mean) | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | retrieval_scorer | all |
| --- | --- | --- | --- |
| direct | 20 | 0.90 [0.70, 0.97] | 0.90 [0.70, 0.97] |
| hinglish | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] |
| other | 5 | 0.60 [0.23, 0.88] | 0.60 [0.23, 0.88] |
| outdated-trap | 10 | 0.80 [0.49, 0.94] | 0.80 [0.49, 0.94] |
| paraphrase | 20 | 0.60 [0.39, 0.78] | 0.60 [0.39, 0.78] |

## Tokens, cost, duration

- Agent tokens: 0 in / 0 out, cost unknown
- Total cost: unknown
- Duration: 2 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
