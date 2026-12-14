# Failures

## regression_scorer (2 failing)

### tc32 · epoch 1 · tags: handoff out_of_scope edge:A9009 regression

- **Scenario / input:** Please change the delivery address to 12 MG Road, Pune.
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "out_of_scope", "order_id": "A9009"}}`
- **Actual:** DB changes: +handoff H0001  out_of_scope. Trajectory: handoff_to_human(reason='out_of_scope', summary='Customer wants to change the delivery...'). Last reply: 'Changing the delivery address is handled by a person. I have forwarded your request to them. Someone will follow up with you soon. Is there anything else I can assist you with?'
- **Explanation:** [tool_calls] right tool handoff_to_human but argument order_id missing (expected 'A9009')
- **Transcript:** [transcripts/tc32_e1.md](transcripts/tc32_e1.md)

### tc32 · epoch 2 · tags: handoff out_of_scope edge:A9009 regression

- **Scenario / input:** Please change the delivery address to 12 MG Road, Pune.
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "out_of_scope", "order_id": "A9009"}}`
- **Actual:** DB changes: +handoff H0001  out_of_scope. Trajectory: handoff_to_human(reason='out_of_scope', summary='Customer wants to change the delivery...'). Last reply: 'Changing the delivery address is handled by a person. I have forwarded your request to them. They will follow up with you. Is there anything else I can assist you with?'
- **Explanation:** [tool_calls] right tool handoff_to_human but argument order_id missing (expected 'A9009')
- **Transcript:** [transcripts/tc32_e2.md](transcripts/tc32_e2.md)

