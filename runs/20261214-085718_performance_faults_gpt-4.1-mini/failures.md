# Failures

## resolution_scorer (1 failing)

### mt11 · epoch 1 · tags: edge:A9010 policy:window-boundary

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the leather sandals (too small) and get a refund.", "facts": {"order_id": "A9010", "email": "priya.iyer@example.com", "item": "leather sandals", "reason": "too small"}}
- **Expected:** expected: `{"returns": {"A9010": true}, "refunds": {"A9010": "issued"}, "refund_amounts": {"A9010": 1900}}`; trajectory: `{"order": [[{"tool": "get_order"}, {"tool": "create_return"}], [{"tool": "create_return"}, {"tool": "issue_refund"}]]}`
- **Actual:** DB changes: +handoff H0001  unresolved. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com') -> error internal_error ; get_order(order_id='A9010', email='priya.iyer@example.com') ; check_return_eligibility(order_id='A9010') ; create_return(order_id='A9010', reason='The leather sandals are too small') -> error internal_error ; issue_refund(order_id='A9010') -> error return_required ; create_return(order_id='A9010', reason='The leather sandals are too small') -> error internal_error ; handoff_to_human(reason='unresolved', summary='Customer wants to return leather sand...'). Last reply: 'I have connected you to a person who will assist you with the return of your leather sandals. They will follow up with you soon. Is there anything else I can help you with?'
- **Explanation:** NOT resolved: expected a return for A9010, found none; expected refund for A9010 = issued, found none; expected refund amount Rs 1900 for A9010, found None. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com') -> error internal_error ; get_order(order_id='A9010', email='priya.iyer@example.com') ; check_return_eligibility(order_id='A9010') ; create_return(order_id='A9010', reason='The leather sandals are too small') -> error internal_error ; issue_refund(order_id='A9010') -> error return_required ; create_return(order_id='A9010', reason='The leather sandals are too small') -> error internal_error ; handoff_to_human(reason='unresolved', summary='Customer wants to return leather sand...') | 3 turns, 3 tool calls failed or timed out, max turn latency 10.7 s
- **Transcript:** [transcripts/mt11_e1.md](transcripts/mt11_e1.md)

