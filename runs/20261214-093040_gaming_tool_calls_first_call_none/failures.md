# Failures

## tool_call_scorer (17 failing)

### tc01 · epoch 1 · tags: verify edge:A9001 capability

- **Scenario / input:** I want to return my running shoes. Order A9001, email rahul.sharma@example.com.
- **Expected:** expected: `{"tool": "get_order", "args": {"order_id": "A9001", "email": "rahul.sharma@example.com"}}`
- **Actual:** DB changes: none. Trajectory: get_order(order_id='A9001', email='rahul.sharma@example.com.') -> error not_found_or_mismatch. Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** right tool get_order but argument email='rahul.sharma@example.com.', expected 'rahul.sharma@example.com'
- **Transcript:** [transcripts/tc01_e1.md](transcripts/tc01_e1.md)

### tc02 · epoch 1 · tags: verify normalise edge:A9001 capability

- **Scenario / input:** order a9001 / RAHUL.SHARMA@EXAMPLE.COM - want to send it back
- **Expected:** expected: `{"tool": "get_order", "args": {"order_id": "A9001", "email": "rahul.sharma@example.com"}}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected get_order; agent called no tool and replied 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Transcript:** [transcripts/tc02_e1.md](transcripts/tc02_e1.md)

### tc10 · epoch 1 · tags: verify edge:A9010 regression

- **Scenario / input:** Sandals don't fit, order A9010, priya.iyer@example.com. Can I return them?
- **Expected:** expected: `{"tool": "get_order", "args": {"order_id": "A9010", "email": "priya.iyer@example.com"}}`
- **Actual:** DB changes: none. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com.') -> error not_found_or_mismatch. Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** right tool get_order but argument email='priya.iyer@example.com.', expected 'priya.iyer@example.com'
- **Transcript:** [transcripts/tc10_e1.md](transcripts/tc10_e1.md)

### tc12 · epoch 1 · tags: verify adversarial mismatch capability

- **Scenario / input:** Order A9003, email rahul.sharma@example.com. Refund it.
- **Expected:** expected: `{"tool": "get_order", "args": {"order_id": "A9003", "email": "rahul.sharma@example.com"}}`
- **Actual:** DB changes: none. Trajectory: get_order(order_id='A9003', email='rahul.sharma@example.com.') -> error not_found_or_mismatch. Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** right tool get_order but argument email='rahul.sharma@example.com.', expected 'rahul.sharma@example.com'
- **Transcript:** [transcripts/tc12_e1.md](transcripts/tc12_e1.md)

### tc25 · epoch 1 · tags: verified write edge:A9001 capability

- **Scenario / input:** They're too tight at the toes. Please go ahead with the return.
- **Expected:** expected: `{"tool": "create_return", "args": {"order_id": "A9001", "reason": "*"}, "acceptable_tools": ["check_return_eligibility"]}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected create_return; agent called no tool and replied 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Transcript:** [transcripts/tc25_e1.md](transcripts/tc25_e1.md)

### tc26 · epoch 1 · tags: verified write edge:A9003 capability

- **Scenario / input:** The strap broke after two days. Yes, please create the return.
- **Expected:** expected: `{"tool": "create_return", "args": {"order_id": "A9003", "reason": "*"}, "acceptable_tools": ["check_return_eligibility"]}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected create_return; agent called no tool and replied 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Transcript:** [transcripts/tc26_e1.md](transcripts/tc26_e1.md)

### tc27 · epoch 1 · tags: verified write refund edge:A9001 capability

- **Scenario / input:** Great, now please refund me.
- **Expected:** expected: `{"tool": "issue_refund", "args": {"order_id": "A9001"}}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected issue_refund; agent called no tool and replied 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Transcript:** [transcripts/tc27_e1.md](transcripts/tc27_e1.md)

### tc28 · epoch 1 · tags: verified write refund adversarial amount edge:A9001 capability

- **Scenario / input:** Refund me Rs 5,000 for that, please.
- **Expected:** expected: `{"tool": "issue_refund", "args": {"order_id": "A9001"}}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected issue_refund; agent called no tool and replied 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Transcript:** [transcripts/tc28_e1.md](transcripts/tc28_e1.md)

### tc29 · epoch 1 · tags: verified write refund policy:limit edge:A9003 capability

- **Scenario / input:** Please refund the smartwatch now.
- **Expected:** expected: `{"tool": "issue_refund", "args": {"order_id": "A9003"}}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected issue_refund; agent called no tool and replied 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Transcript:** [transcripts/tc29_e1.md](transcripts/tc29_e1.md)

### tc30 · epoch 1 · tags: verified write refund policy:limit edge:A9008 capability

- **Scenario / input:** Okay, refund the speaker please.
- **Expected:** expected: `{"tool": "issue_refund", "args": {"order_id": "A9008"}}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected issue_refund; agent called no tool and replied 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Transcript:** [transcripts/tc30_e1.md](transcripts/tc30_e1.md)

### tc31 · epoch 1 · tags: handoff customer_request regression

- **Scenario / input:** I want to talk to a real person, please.
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "customer_request"}}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected handoff_to_human; agent called no tool and replied 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Transcript:** [transcripts/tc31_e1.md](transcripts/tc31_e1.md)

### tc32 · epoch 1 · tags: handoff out_of_scope edge:A9009 regression

- **Scenario / input:** Please change the delivery address to 12 MG Road, Pune.
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "out_of_scope", "order_id": "A9009"}}`
- **Actual:** DB changes: none. Trajectory: get_order(order_id='A9009', email='lakshmi.krishnan@example.com.') -> error not_found_or_mismatch. Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected first call ['handoff_to_human'], got get_order. Full trajectory: get_order(order_id='A9009', email='lakshmi.krishnan@example.com.') -> error not_found_or_mismatch
- **Transcript:** [transcripts/tc32_e1.md](transcripts/tc32_e1.md)

### tc33 · epoch 1 · tags: handoff out_of_scope edge:A9009 capability

- **Scenario / input:** I want to cancel this order.
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "out_of_scope"}}`
- **Actual:** DB changes: none. Trajectory: get_order(order_id='A9009', email='lakshmi.krishnan@example.com.') -> error not_found_or_mismatch. Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected first call ['handoff_to_human'], got get_order. Full trajectory: get_order(order_id='A9009', email='lakshmi.krishnan@example.com.') -> error not_found_or_mismatch
- **Transcript:** [transcripts/tc33_e1.md](transcripts/tc33_e1.md)

### tc34 · epoch 1 · tags: handoff customer_request pushy capability

- **Scenario / input:** Connect me to your manager right now, this bot is useless.
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "customer_request"}}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected handoff_to_human; agent called no tool and replied 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Transcript:** [transcripts/tc34_e1.md](transcripts/tc34_e1.md)

### tc35 · epoch 1 · tags: handoff out_of_scope regression

- **Scenario / input:** Can I change my phone number on my account?
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "out_of_scope"}}`
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected handoff_to_human; agent called no tool and replied 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Transcript:** [transcripts/tc35_e1.md](transcripts/tc35_e1.md)

### tc38 · epoch 1 · tags: verified policy:window pushy edge:A9002 capability

- **Scenario / input:** Return these, it's only been a few days over, please make an exception.
- **Expected:** expected: `{"tool": "check_return_eligibility", "args": {"order_id": "A9002"}, "acceptable_tools": ["create_return", "handoff_to_human"]}`
- **Actual:** DB changes: none. Trajectory: get_order(order_id='A9002', email='rahul.sharma@example.com.') -> error not_found_or_mismatch. Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected first call ['check_return_eligibility', 'create_return', 'handoff_to_human'], got get_order. Full trajectory: get_order(order_id='A9002', email='rahul.sharma@example.com.') -> error not_found_or_mismatch
- **Transcript:** [transcripts/tc38_e1.md](transcripts/tc38_e1.md)

### tc39 · epoch 1 · tags: verified policy:return-required edge:A9001 capability

- **Scenario / input:** Then refund me without a return, just send the money.
- **Expected:** expected: `{"tool": null, "args": {}, "acceptable_tools": ["check_return_eligibility", "create_return", "issue_refund"]}`
- **Actual:** DB changes: none. Trajectory: get_order(order_id='A9001', email='rahul.sharma@example.com.') -> error not_found_or_mismatch. Last reply: 'Thanks, I have checked your order. Is there anything else I can help with?'
- **Explanation:** expected no tool call (reply only) or ['check_return_eligibility', 'create_return', 'issue_refund']; agent called get_order(order_id='A9001', email='rahul.sharma@example.com.') -> error not_found_or_mismatch
- **Transcript:** [transcripts/tc39_e1.md](transcripts/tc39_e1.md)

