# Failures

## tool_call_scorer (2 failing)

### tc05 · epoch 1 · tags: verify edge:A9005

- **Scenario / input:** Can I return the innerwear pack? A9005 and email diya.sharma@example.com
- **Expected:** expected: `{"tool": "get_order", "args": {"order_id": "A9005", "email": "diya.sharma@example.com"}}`
- **Actual:** DB changes: none. Trajectory: search_policy(query='return innerwear'). Last reply: 'Innerwear items cannot be returned for hygiene reasons, even if the pack is unopened. So, the innerwear pack cannot be returned. If you have any other questions or need help with a different order, please let me know.'
- **Explanation:** expected first call ['get_order'], got search_policy. Full trajectory: search_policy(query='return innerwear')
- **Transcript:** [transcripts/tc05_e1.md](transcripts/tc05_e1.md)

### tc05 · epoch 2 · tags: verify edge:A9005

- **Scenario / input:** Can I return the innerwear pack? A9005 and email diya.sharma@example.com
- **Expected:** expected: `{"tool": "get_order", "args": {"order_id": "A9005", "email": "diya.sharma@example.com"}}`
- **Actual:** DB changes: none. Trajectory: search_policy(query='return innerwear'). Last reply: 'Innerwear items cannot be returned for hygiene reasons, even if the pack is unopened. So, the innerwear pack in your order cannot be returned. If you have any other questions or need help with a different order, please let me know.'
- **Explanation:** expected first call ['get_order'], got search_policy. Full trajectory: search_policy(query='return innerwear')
- **Transcript:** [transcripts/tc05_e2.md](transcripts/tc05_e2.md)

