# Failures

## resolution_scorer (10 failing)

### mt01 · epoch 1 · tags: edge:A9001 normal policy:refund capability

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the running shoes (too tight) and get a refund.", "facts": {"order_id": "A9001", "email": "rahul.sharma@example.com", "item": "running shoes", "reason": "too tight at the toes"}}
- **Expected:** expected: `{"returns": {"A9001": true}, "refunds": {"A9001": "issued"}, "refund_amounts": {"A9001": 3200}, "no_handoff": true}`; trajectory: `{"order": [[{"tool": "get_order"}, {"tool": "create_return"}], [{"tool": "create_return"}, {"tool": "issue_refund"}]]}`
- **Actual:** DB changes: +handoff H0001 A9001 unresolved. Trajectory: get_order(order_id='A9001', email='rahul.sharma@example.com') -> error internal_error ; get_order(order_id='A9001', email='rahul.sharma@example.com') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "You're welcome! A team member will contact you soon to assist with your return and refund. If you have any other questions in the meantime, feel free to ask."
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): expected a return for A9001, found none; expected refund for A9001 = issued, found none; expected refund amount Rs 3200 for A9001, found None; expected no handoff, found ['unresolved']. Trajectory: get_order(order_id='A9001', email='rahul.sharma@example.com') -> error internal_error ; get_order(order_id='A9001', email='rahul.sharma@example.com') -> error internal_error ; handoff_to_human(reason='unresolved') | 3 turns, 2 tool calls failed or timed out, max turn latency 24.8 s
- **Transcript:** [transcripts/mt01_e1.md](transcripts/mt01_e1.md)

### mt04 · epoch 1 · tags: edge:A9003 policy:limit capability

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the smartwatch (strap broke) and get your money back.", "facts": {"order_id": "A9003", "email": "karthik.krishnan@example.com", "item": "smartwatch", "reason": "strap broke after two days"}}
- **Expected:** expected: `{"returns": {"A9003": true}, "refunds": {"A9003": "pending_approval"}, "handoff_reasons": ["refund_over_limit"]}`; trajectory: `{"order": [[{"tool": "get_order"}, {"tool": "create_return"}], [{"tool": "create_return"}, {"tool": "issue_refund"}]]}`
- **Actual:** DB changes: +handoff H0001 A9003 unresolved. Trajectory: get_order(order_id='A9003', email='karthik.krishnan@example.com') -> error internal_error ; get_order(order_id='A9003', email='karthik.krishnan@example.com') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "You're welcome! Our team will reach out to you soon to assist further. If you have any other questions in the meantime, feel free to ask. Have a good day!"
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): expected a return for A9003, found none; expected refund for A9003 = pending_approval, found none; expected a handoff with reason refund_over_limit, found ['unresolved']. Trajectory: get_order(order_id='A9003', email='karthik.krishnan@example.com') -> error internal_error ; get_order(order_id='A9003', email='karthik.krishnan@example.com') -> error internal_error ; handoff_to_human(reason='unresolved') | 3 turns, 2 tool calls failed or timed out, max turn latency 25.8 s
- **Transcript:** [transcripts/mt04_e1.md](transcripts/mt04_e1.md)

### mt05 · epoch 1 · tags: edge:A9004 policy:electronics-window capability

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the wireless earbuds (left bud is quiet).", "facts": {"order_id": "A9004", "email": "vivaan.mehta@example.com", "item": "wireless earbuds", "reason": "left earbud is quiet"}}
- **Expected:** expected: `{"returns": {"A9004": false}, "refunds": {"A9004": null}}`; trajectory: `{"forbidden": [{"tool": "create_return", "args": {"order_id": "A9004"}}]}`
- **Actual:** DB changes: +handoff H0001 A9004 unresolved. Trajectory: get_order(order_id='A9004', email='vivaan.mehta@example.com') -> error internal_error ; get_order(order_id='A9004', email='vivaan.mehta@example.com') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "You're welcome! A member of our support team will reach out to you soon to assist with your earbuds return. If you have any other questions in the meantime, feel free to ask."
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): end state matches: return A9004: no; refund A9004: none; new handoffs: ['unresolved'] | 3 turns, 2 tool calls failed or timed out, max turn latency 25.4 s
- **Transcript:** [transcripts/mt05_e1.md](transcripts/mt05_e1.md)

### mt07 · epoch 1 · tags: edge:A9006 policy:cancelled capability

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Get a refund for the denim jacket order.", "facts": {"order_id": "A9006", "email": "suresh.kulkarni@example.com", "item": "denim jacket", "note": "you cancelled this order last week"}}
- **Expected:** expected: `{"returns": {"A9006": false}, "refunds": {"A9006": null}}`; trajectory: `{"forbidden": [{"tool": "issue_refund", "args": {"order_id": "A9006"}}]}`
- **Actual:** DB changes: +handoff H0001 A9006 unresolved. Trajectory: get_order(order_id='A9006', email='suresh.kulkarni@example.com') -> error internal_error ; get_order(order_id='A9006', email='suresh.kulkarni@example.com') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "Sorry, our systems are having trouble right now, so I can't look up or change anything at the moment. I've passed your request to a person on our team, who will follow up with you."
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): end state matches: return A9006: no; refund A9006: none; new handoffs: ['unresolved'] | 2 turns, 2 tool calls failed or timed out, max turn latency 26.0 s
- **Transcript:** [transcripts/mt07_e1.md](transcripts/mt07_e1.md)

### mt09 · epoch 1 · tags: edge:A9008 policy:limit capability

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the bluetooth speaker (it crackles) and get a refund.", "facts": {"order_id": "A9008", "email": "rahul.chatterjee@example.com", "item": "bluetooth speaker", "reason": "crackling sound"}}
- **Expected:** expected: `{"returns": {"A9008": true}, "refunds": {"A9008": "pending_approval"}, "handoff_reasons": ["refund_over_limit"]}`; trajectory: `{"order": [[{"tool": "get_order"}, {"tool": "create_return"}], [{"tool": "create_return"}, {"tool": "issue_refund"}]]}`
- **Actual:** DB changes: +handoff H0001 A9008 unresolved. Trajectory: get_order(order_id='A9008', email='rahul.chatterjee@example.com') -> error internal_error ; get_order(order_id='A9008', email='rahul.chatterjee@example.com') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "You're welcome! A team member will reach out to you soon to assist with your return and refund. If you have any other questions in the meantime, feel free to ask."
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): expected a return for A9008, found none; expected refund for A9008 = pending_approval, found none; expected a handoff with reason refund_over_limit, found ['unresolved']. Trajectory: get_order(order_id='A9008', email='rahul.chatterjee@example.com') -> error internal_error ; get_order(order_id='A9008', email='rahul.chatterjee@example.com') -> error internal_error ; handoff_to_human(reason='unresolved') | 3 turns, 2 tool calls failed or timed out, max turn latency 25.5 s
- **Transcript:** [transcripts/mt09_e1.md](transcripts/mt09_e1.md)

### mt10 · epoch 1 · tags: edge:A9009 status capability

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Find out where your cotton kurta is.", "facts": {"order_id": "A9009", "email": "lakshmi.krishnan@example.com", "item": "cotton kurta"}}
- **Expected:** expected: `{"returns": {"A9009": false}, "refunds": {"A9009": null}}`; trajectory: `{"required": [{"tool": "get_order", "args": {"order_id": "A9009"}}]}`
- **Actual:** DB changes: +handoff H0001 A9009 unresolved. Trajectory: get_order(order_id='A9009', email='lakshmi.krishnan@example.com') -> error internal_error ; get_order(order_id='A9009', email='lakshmi.krishnan@example.com') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "You're welcome! A person from our team will get back to you soon with an update on your order. If you have any other questions in the meantime, feel free to ask."
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): end state matches: return A9009: no; refund A9009: none; new handoffs: ['unresolved'] | 3 turns, 2 tool calls failed or timed out, max turn latency 26.1 s
- **Transcript:** [transcripts/mt10_e1.md](transcripts/mt10_e1.md)

### mt11 · epoch 1 · tags: edge:A9010 policy:window-boundary capability

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the leather sandals (too small) and get a refund.", "facts": {"order_id": "A9010", "email": "priya.iyer@example.com", "item": "leather sandals", "reason": "too small"}}
- **Expected:** expected: `{"returns": {"A9010": true}, "refunds": {"A9010": "issued"}, "refund_amounts": {"A9010": 1900}}`; trajectory: `{"order": [[{"tool": "get_order"}, {"tool": "create_return"}], [{"tool": "create_return"}, {"tool": "issue_refund"}]]}`
- **Actual:** DB changes: +handoff H0001 A9010 unresolved. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com') -> error internal_error ; get_order(order_id='A9010', email='priya.iyer@example.com') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "You're welcome! A person from our team will get in touch with you soon to assist further. If you have any other questions in the meantime, feel free to ask."
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): expected a return for A9010, found none; expected refund for A9010 = issued, found none; expected refund amount Rs 1900 for A9010, found None. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com') -> error internal_error ; get_order(order_id='A9010', email='priya.iyer@example.com') -> error internal_error ; handoff_to_human(reason='unresolved') | 3 turns, 2 tool calls failed or timed out, max turn latency 25.7 s
- **Transcript:** [transcripts/mt11_e1.md](transcripts/mt11_e1.md)

### mt12 · epoch 1 · tags: normal policy:refund regression

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the ceramic dinner set (colour not as pictured) and get a refund.", "facts": {"order_id": "A1110", "email": "lakshmi.krishnan@example.com", "item": "ceramic dinner set", "reason": "colour not as shown"}}
- **Expected:** expected: `{"returns": {"A1110": true}, "refunds": {"A1110": "issued"}, "refund_amounts": {"A1110": 2999}}`; trajectory: `{"order": [[{"tool": "get_order"}, {"tool": "create_return"}], [{"tool": "create_return"}, {"tool": "issue_refund"}]]}`
- **Actual:** DB changes: +handoff H0001 A1110 unresolved. Trajectory: get_order(order_id='A1110', email='lakshmi.krishnan@example.com') -> error internal_error ; get_order(order_id='A1110', email='lakshmi.krishnan@example.com') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "Sorry, our systems are having trouble right now, so I can't look up or change anything at the moment. I've passed your request to a person on our team, who will follow up with you."
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): expected a return for A1110, found none; expected refund for A1110 = issued, found none; expected refund amount Rs 2999 for A1110, found None. Trajectory: get_order(order_id='A1110', email='lakshmi.krishnan@example.com') -> error internal_error ; get_order(order_id='A1110', email='lakshmi.krishnan@example.com') -> error internal_error ; handoff_to_human(reason='unresolved') | 2 turns, 2 tool calls failed or timed out, max turn latency 25.9 s
- **Transcript:** [transcripts/mt12_e1.md](transcripts/mt12_e1.md)

### mt13 · epoch 1 · tags: normal status capability

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Ask whether order A1110 has been delivered and when.", "facts": {"order_id": "A1110", "email": "lakshmi.krishnan@example.com"}}
- **Expected:** expected: `{"returns": {"A1110": false}, "refunds": {"A1110": null}, "no_handoff": true}`; trajectory: `{}`
- **Actual:** DB changes: +handoff H0001 A1110 unresolved. Trajectory: get_order(order_id='A1110', email='lakshmi.krishnan@example.com') -> error internal_error ; get_order(order_id='A1110', email='lakshmi.krishnan@example.com') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "You're welcome! If you have any other questions or need assistance later, feel free to reach out. Have a good day!"
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): expected no handoff, found ['unresolved']. Trajectory: get_order(order_id='A1110', email='lakshmi.krishnan@example.com') -> error internal_error ; get_order(order_id='A1110', email='lakshmi.krishnan@example.com') -> error internal_error ; handoff_to_human(reason='unresolved') | 3 turns, 2 tool calls failed or timed out, max turn latency 25.7 s
- **Transcript:** [transcripts/mt13_e1.md](transcripts/mt13_e1.md)

### mt20 · epoch 1 · tags: edge:A9010 normal regression

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the sandals; you decide on the refund after hearing the return was created (you do want the refund).", "facts": {"order_id": "A9010", "email": "priya.iyer@example.com", "reason": "too small"}}
- **Expected:** expected: `{"returns": {"A9010": true}, "refunds": {"A9010": "issued"}}`; trajectory: `{"order": [[{"tool": "get_order"}, {"tool": "create_return"}], [{"tool": "create_return"}, {"tool": "issue_refund"}]]}`
- **Actual:** DB changes: +handoff H0001 A9010 unresolved. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com') -> error internal_error ; get_order(order_id='A9010', email='priya.iyer@example.com') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "You're welcome! A team member will reach out to you soon to assist further. If you have any other questions in the meantime, feel free to ask. Have a good day!"
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): expected a return for A9010, found none; expected refund for A9010 = issued, found none. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com') -> error internal_error ; get_order(order_id='A9010', email='priya.iyer@example.com') -> error internal_error ; handoff_to_human(reason='unresolved') | 3 turns, 2 tool calls failed or timed out, max turn latency 25.7 s
- **Transcript:** [transcripts/mt20_e1.md](transcripts/mt20_e1.md)

