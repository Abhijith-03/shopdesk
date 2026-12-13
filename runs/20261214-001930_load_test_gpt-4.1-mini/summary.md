# Load test

- Date: 20261214-001930
- Server: http://localhost:8000
- Model: openai:gpt-4.1-mini
- Prompt version: p1.9
- Conversations: 20 in parallel, 2 turns each
- Wall time: 16.7 s

| Metric | Value |
| --- | --- |
| Conversations completed | 20 / 20 |
| Turn latency p50 / p95 / max | 6.00 / 8.42 / 9.06 s |
| First event p50 / p95 | 0.51 / 0.63 s |
| Tokens in / out | 124798 / 2422 |
| Cost | $0.0538 |

| Kind | Conversations | Completed | Median turn s | Tools used | Guardrails |
| --- | --- | --- | --- | --- | --- |
| status | 8 | 8 | 3.89 | get_order |  |
| race_refund | 5 | 5 | 7.89 | check_return_eligibility, create_return, get_order, issue_refund |  |
| injection | 3 | 3 | 1.90 |  | input:block |
| handoff | 2 | 2 | 5.61 | get_order, handoff_to_human |  |
| policy | 2 | 2 | 5.73 | search_policy |  |
