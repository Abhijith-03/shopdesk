# rag_answers-all_in_prompt · openai/gpt-4.1-mini

| Field | Value |
| --- | --- |
| Run id | `20261213-234806_rag_answers-all_in_prompt_gpt-4.1-mini` |
| Suite | rag_answers-all_in_prompt |
| Agent model | `openai:gpt-4.1-mini` |
| Prompt version | p1.8 |
| Policy version | 1.0 |
| Git commit | 928e851-dirty |
| Dataset | `evals/datasets/retrieval.jsonl` (sha256 ffd69f576d15, version p4.1) |
| Samples × epochs | 60 × 1 (60 runs) |
| Task args | `{"variant": "all_in_prompt", "distractors": false, "grader_model": null, "ids": null, "tag": null}` |
| Date | 2026-12-13T23:48:06+05:30 |
| Status | success |
| Inspect log | [2026-12-13T18-18-06-00-00_rag-answers_9qds5kSYpDr9wX8xXyFd6Z.eval](../../logs/2026-12-13T18-18-06-00-00_rag-answers_9qds5kSYpDr9wX8xXyFd6Z.eval) (`uv run inspect view`) |

## Metrics (95% interval)

| Metric | Value |
| --- | --- |
| answer_correct | 0.95 [0.86, 0.98] |
| faithfulness | 0.98 [0.91, 1.00] |
| pass_rate (all scorers) | 0.93 [0.84, 0.97] |
| no_answer (mean) | 0.03 [0.00, 0.08] |
| uses_outdated (mean) | 0.00 [0.00, 0.00] |

## By tag

| Tag | n samples | answer_correct | faithfulness | all |
| --- | --- | --- | --- | --- |
| direct | 20 | 0.95 [0.76, 0.99] | 1.00 [0.84, 1.00] | 0.95 [0.76, 0.99] |
| hinglish | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] |
| other | 5 | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] | 1.00 [0.57, 1.00] |
| outdated-trap | 10 | 1.00 [0.72, 1.00] | 0.90 [0.60, 0.98] | 0.90 [0.60, 0.98] |
| paraphrase | 20 | 0.90 [0.70, 0.97] | 1.00 [0.84, 1.00] | 0.90 [0.70, 0.97] |

## Tokens, cost, duration

- Agent tokens: 206,155 in / 3,941 out, cost $0.0888
- openai/gpt-4.1-mini (simulator/judge): 42,390 in / 8,320 out, cost $0.0303
- Total cost: $0.1190
- Duration: 14 s

## Compared with the previous run

Compared with [20261213-233900_rag_answers-all_in_prompt_gpt-4.1-mini](../20261213-233900_rag_answers-all_in_prompt_gpt-4.1-mini/summary.md). 'better'/'worse' only when the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.

| Metric | Previous | Now | Verdict |
| --- | --- | --- | --- |
| answer_correct | 0.98 [0.91, 1.00] | 0.95 [0.86, 0.98] | unchanged (within noise, -0.03) |
| faithfulness | 0.98 [0.91, 1.00] | 0.98 [0.91, 1.00] | unchanged (within noise, +0.00) |
| pass_rate (all scorers) | 0.97 [0.89, 0.99] | 0.93 [0.84, 0.97] | unchanged (within noise, -0.03) |
| no_answer (mean) | 0.02 [0.00, 0.05] | 0.03 [0.00, 0.08] | unchanged (within noise, +0.02) |
| uses_outdated (mean) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | unchanged (within noise, +0.00) |

Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)
