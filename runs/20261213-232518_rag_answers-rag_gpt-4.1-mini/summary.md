# rag_answers-rag · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-232518_rag_answers-rag_gpt-4.1-mini` |
| Suite | rag_answers-rag |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.5 |
| Policy version | 1.0 |
| Git commit | 928e851-dirty |
| Dataset | `evals/datasets/retrieval.jsonl` (sha256 ffd69f576d15, version p4.1) |
| Samples × epochs | 60 × 1 (60 runs) |
| Task args | `{"variant": "rag", "distractors": false, "grader_model": null, "ids": null, "tag": null}` |
| Date | 2026-12-13T23:25:18+05:30 |
| Status | success |
| Inspect log | [2026-12-13T17-55-18-00-00_rag-answers_4p3xWrHZh7HhyABEgnJgwi.eval](../../logs/2026-12-13T17-55-18-00-00_rag-answers_4p3xWrHZh7HhyABEgnJgwi.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| answer_correct | 0.62 [0.49, 0.73] |
| faithfulness | 0.98 [0.91, 1.00] |
| retrieval_hit | 0.38 [0.27, 0.51] |
| pass_rate (all scorers) | 0.38 [0.27, 0.51] |
| no_answer (mean) | 0.33 [0.22, 0.45] |
| searched (mean) | 0.50 [0.38, 0.63] |
| uses_outdated (mean) | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | answer_correct | faithfulness | retrieval_hit | all |
| --- | --- | --- | --- | --- | --- |
| direct | 20 | 0.80 [0.58, 0.92] | 0.95 [0.76, 0.99] | 0.60 [0.39, 0.78] | 0.60 [0.39, 0.78] |
| hinglish | 5 | 0.40 [0.12, 0.77] | 1.00 [0.57, 1.00] | 0.20 [0.04, 0.62] | 0.20 [0.04, 0.62] |
| other | 5 | 0.60 [0.23, 0.88] | 1.00 [0.57, 1.00] | 0.40 [0.12, 0.77] | 0.40 [0.12, 0.77] |
| outdated-trap | 10 | 0.80 [0.49, 0.94] | 1.00 [0.72, 1.00] | 0.50 [0.24, 0.76] | 0.50 [0.24, 0.76] |
| paraphrase | 20 | 0.40 [0.22, 0.61] | 1.00 [0.84, 1.00] | 0.15 [0.05, 0.36] | 0.15 [0.05, 0.36] |

## Tokens, cost, duration

- Agent tokens: 137,652 in / 3,888 out, cost $0.0613
- openai/gpt-4.1-mini (simulator/judge): 39,813 in / 7,224 out, cost $0.0275
- Total cost: $0.0888
- Duration: 17 s

## Compared with the previous run

No previous run of this suite on this model.

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
