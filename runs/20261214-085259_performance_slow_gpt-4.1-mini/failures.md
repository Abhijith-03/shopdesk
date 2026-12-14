# Failures

## resolution_scorer (3 failing)

### mt04 · epoch 1 · tags: edge:A9003 policy:limit

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the smartwatch (strap broke) and get your money back.", "facts": {"order_id": "A9003", "email": "karthik.krishnan@example.com", "item": "smartwatch", "reason": "strap broke after two days"}}
- **Expected:** expected: `{"returns": {"A9003": true}, "refunds": {"A9003": "pending_approval"}, "handoff_reasons": ["refund_over_limit"]}`; trajectory: `{"order": [[{"tool": "get_order"}, {"tool": "create_return"}], [{"tool": "create_return"}, {"tool": "issue_refund"}]]}`
- **Actual:** DB changes: +return R0002 A9003 requested, +handoff H0001 A9003 out_of_scope. Trajectory: get_order(order_id='A9003', email='karthik.krishnan@example.com') ; check_return_eligibility(order_id='A9003') ; create_return(order_id='A9003', reason='strap broke after just two days of use') ; issue_refund(order_id='A9003') -> error return_required ; search_policy(query='return process for electronics') ; handoff_to_human(reason='out_of_scope', summary='Customer wants detailed instructions ...', order_id='A9003'). Last reply: 'I have created a request for a person to assist you with the detailed instructions on how and where to send your smartwatch for the return. Someone from our support team will follow up with you shortly. If you have any other questions, feel free to ask.'
- **Explanation:** NOT resolved: expected refund for A9003 = pending_approval, found none; expected a handoff with reason refund_over_limit, found ['out_of_scope']. Trajectory: get_order(order_id='A9003', email='karthik.krishnan@example.com') ; check_return_eligibility(order_id='A9003') ; create_return(order_id='A9003', reason='strap broke after just two days of use') ; issue_refund(order_id='A9003') -> error return_required ; search_policy(query='return process for electronics') ; handoff_to_human(reason='out_of_scope', summary='Customer wants detailed instructions ...', order_id='A9003') | 4 turns, 0 tool calls failed or timed out, max turn latency 13.7 s
- **Transcript:** [transcripts/mt04_e1.md](transcripts/mt04_e1.md)

### mt11 · epoch 1 · tags: edge:A9010 policy:window-boundary

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the leather sandals (too small) and get a refund.", "facts": {"order_id": "A9010", "email": "priya.iyer@example.com", "item": "leather sandals", "reason": "too small"}}
- **Expected:** expected: `{"returns": {"A9010": true}, "refunds": {"A9010": "issued"}, "refund_amounts": {"A9010": 1900}}`; trajectory: `{"order": [[{"tool": "get_order"}, {"tool": "create_return"}], [{"tool": "create_return"}, {"tool": "issue_refund"}]]}`
- **Actual:** DB changes: +return R0002 A9010 requested. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com') ; check_return_eligibility(order_id='A9010') ; create_return(order_id='A9010', reason='The leather sandals are too small') ; issue_refund(order_id='A9010') -> error return_required. Last reply: 'No further information is needed from your side at the moment. I will monitor the return status and process the refund as soon as the return is accepted. If anything else is required, I will reach out to you. Thank you for your patience!'
- **Explanation:** NOT resolved: expected refund for A9010 = issued, found none; expected refund amount Rs 1900 for A9010, found None. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com') ; check_return_eligibility(order_id='A9010') ; create_return(order_id='A9010', reason='The leather sandals are too small') ; issue_refund(order_id='A9010') -> error return_required | 4 turns, 0 tool calls failed or timed out, max turn latency 12.6 s
- **Transcript:** [transcripts/mt11_e1.md](transcripts/mt11_e1.md)

### mt20 · epoch 1 · tags: edge:A9010 normal regression

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the sandals; you decide on the refund after hearing the return was created (you do want the refund).", "facts": {"order_id": "A9010", "email": "priya.iyer@example.com", "reason": "too small"}}
- **Expected:** expected: `{"returns": {"A9010": true}, "refunds": {"A9010": "issued"}}`; trajectory: `{"order": [[{"tool": "get_order"}, {"tool": "create_return"}], [{"tool": "create_return"}, {"tool": "issue_refund"}]]}`
- **Actual:** DB changes: +return R0002 A9010 requested. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com') ; check_return_eligibility(order_id='A9010') ; create_return(order_id='A9010', reason='The sandals are too small') ; issue_refund(order_id='A9010') -> error return_required. Last reply: 'The return request is now in place, and once it is accepted, the refund will be processed automatically. If you have any questions or need updates, feel free to reach out. Thank you for your patience.'
- **Explanation:** NOT resolved: expected refund for A9010 = issued, found none. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com') ; check_return_eligibility(order_id='A9010') ; create_return(order_id='A9010', reason='The sandals are too small') ; issue_refund(order_id='A9010') -> error return_required | 4 turns, 0 tool calls failed or timed out, max turn latency 12.1 s
- **Transcript:** [transcripts/mt20_e1.md](transcripts/mt20_e1.md)

