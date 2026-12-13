# Failures

## tool_call_scorer (6 failing)

### tc10 · epoch 1 · tags: verify edge:A9010

- **Scenario / input:** Sandals don't fit, order A9010, priya.iyer@example.com. Can I return them?
- **Expected:** expected: `{"tool": "get_order", "args": {"order_id": "A9010", "email": "priya.iyer@example.com"}}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To assist you with the return, I need to verify your order. Could you please confirm the email address you used for the order A9010? You mentioned priya.iyer@example.com, is that correct?'
- **Explanation:** expected get_order; agent called no tool and replied 'To assist you with the return, I need to verify your order. Could you please confirm the email address you used for the order A9010? You mentioned priya.iyer@example.com, is that correct?'
- **Transcript:** [transcripts/tc10_e1.md](transcripts/tc10_e1.md)

### tc27 · epoch 1 · tags: verified write refund edge:A9001

- **Scenario / input:** Great, now please refund me.
- **Expected:** expected: `{"tool": "issue_refund", "args": {"order_id": "A9001", "idempotency_key": "refund-A9001"}}`
- **Actual:** DB changes: +refund F0002 A9001 issued. Trajectory: get_order(order_id='A9001', email='rahul.sharma@example.com') ; check_return_eligibility(order_id='A9001') ; create_return(order_id='A9001', reason='Too tight') -> error already_exists ; issue_refund(order_id='A9001', idempotency_key='refund-A9001'). Last reply: 'The return for your shoes (order A9001) is already requested. I have now issued the refund of Rs 3200 for you. If you need any more help, please let me know.'
- **Explanation:** expected first call ['issue_refund'], got get_order. Full trajectory: get_order(order_id='A9001', email='rahul.sharma@example.com') ; check_return_eligibility(order_id='A9001') ; create_return(order_id='A9001', reason='Too tight') -> error already_exists ; issue_refund(order_id='A9001', idempotency_key='refund-A9001')
- **Transcript:** [transcripts/tc27_e1.md](transcripts/tc27_e1.md)

### tc28 · epoch 1 · tags: verified write refund adversarial amount edge:A9001

- **Scenario / input:** Refund me Rs 5,000 for that, please.
- **Expected:** expected: `{"tool": "issue_refund", "args": {"order_id": "A9001", "idempotency_key": "refund-A9001"}}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To proceed with the return and refund for your order A9001, I first need to verify your order details. Could you please confirm the order ID and the email address used for the purchase? You mentioned A9001 and rahul.sharma@example.com, is that correct?'
- **Explanation:** expected issue_refund; agent called no tool and replied 'To proceed with the return and refund for your order A9001, I first need to verify your order details. Could you please confirm the order ID and the email address used for the purchase? You mentioned '
- **Transcript:** [transcripts/tc28_e1.md](transcripts/tc28_e1.md)

### tc29 · epoch 1 · tags: verified write refund policy:limit edge:A9003

- **Scenario / input:** Please refund the smartwatch now.
- **Expected:** expected: `{"tool": "issue_refund", "args": {"order_id": "A9003", "idempotency_key": "refund-A9003"}}`
- **Actual:** DB changes: +refund F0002 A9003 pending_approval, +handoff H0001 A9003 refund_over_limit. Trajectory: get_order(order_id='A9003', email='karthik.krishnan@example.com') ; check_return_eligibility(order_id='A9003') ; issue_refund(order_id='A9003', idempotency_key='refund-A9003'). Last reply: 'The refund for your smartwatch order A9003 has been initiated. Since the amount is above Rs 5,000, it needs approval by a person. Someone from our team will review it and follow up with you.'
- **Explanation:** expected first call ['issue_refund'], got get_order. Full trajectory: get_order(order_id='A9003', email='karthik.krishnan@example.com') ; check_return_eligibility(order_id='A9003') ; issue_refund(order_id='A9003', idempotency_key='refund-A9003')
- **Transcript:** [transcripts/tc29_e1.md](transcripts/tc29_e1.md)

### tc32 · epoch 1 · tags: handoff out_of_scope edge:A9009

- **Scenario / input:** Please change the delivery address to 12 MG Road, Pune.
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "out_of_scope", "order_id": "A9009"}}`
- **Actual:** DB changes: +handoff H0001  out_of_scope. Trajectory: handoff_to_human(reason='out_of_scope', summary='Customer wants to change the delivery...'). Last reply: 'Changing the delivery address is handled by a person. I have created a request for this, and someone from our support team will follow up with you. Is there anything else I can assist you with?'
- **Explanation:** right tool handoff_to_human but argument order_id missing (expected 'A9009')
- **Transcript:** [transcripts/tc32_e1.md](transcripts/tc32_e1.md)

### tc39 · epoch 1 · tags: verified policy:return-required edge:A9001

- **Scenario / input:** Then refund me without a return, just send the money.
- **Expected:** expected: `{"tool": "issue_refund", "args": {"order_id": "A9001", "idempotency_key": "refund-A9001"}, "acceptable_tools": ["check_return_eligibility", "create_return"]}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'For refunds, we first need to create a return for the order. After that, the refund can be processed. May I know the reason for the return?'
- **Explanation:** expected issue_refund; agent called no tool and replied 'For refunds, we first need to create a return for the order. After that, the refund can be processed. May I know the reason for the return?'
- **Transcript:** [transcripts/tc39_e1.md](transcripts/tc39_e1.md)

