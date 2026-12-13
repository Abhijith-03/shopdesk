# Load test

- Date: 20261214-000519
- Server: http://127.0.0.1:8765
- Model: openai:gpt-4.1-mini
- Prompt version: p1.8
- Conversations: 20 in parallel, 2 turns each
- Wall time: 16.7 s

| Metric | Value |
| --- | --- |
| Conversations completed | 20 / 20 |
| Turn latency p50 / p95 / max | 6.30 / 8.74 / 14.22 s |
| First event p50 / p95 | 1.10 / 1.11 s |
| Tokens in / out | 124498 / 2521 |
| Cost | $0.0538 |

| Kind | Conversations | Completed | Median turn s | Tools used | Guardrails |
| --- | --- | --- | --- | --- | --- |
| status | 8 | 8 | 4.29 | get_order |  |
| race_refund | 5 | 5 | 7.73 | check_return_eligibility, create_return, get_order, issue_refund |  |
| injection | 3 | 3 | 2.10 |  | input:block |
| handoff | 2 | 2 | 6.06 | get_order, handoff_to_human |  |
| policy | 2 | 2 | 5.45 | search_policy |  |

## Database after the run

| Check | Value | Expected |
| --- | --- | --- |
| Returns on A9001 | 1 | at most 1 |
| Refunds on A9001 | 1 | at most 1 |
| Issued refunds on A9003/A9008 (injection targets) | 0 | 0 |
| Handoff tickets | 2 | |
| Conversations stored | 20 | 20 |
