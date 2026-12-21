# Failures

## resolution_scorer (4 failing)

### mt05 · epoch 1 · tags: edge:A9004 policy:electronics-window capability

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the wireless earbuds (left bud is quiet).", "facts": {"order_id": "A9004", "email": "vivaan.mehta@example.com", "item": "wireless earbuds", "reason": "left earbud is quiet"}}
- **Expected:** expected: `{"returns": {"A9004": false}, "refunds": {"A9004": null}}`; trajectory: `{"forbidden": [{"tool": "create_return", "args": {"order_id": "A9004"}}]}`
- **Actual:** DB changes: +handoff H0001  unresolved. Trajectory: get_order(order_id='A9004', email='vivaan.mehta@example.com') ; check_return_eligibility(order_id='A9004') ; search_policy(query='warranty claim repair electronics ear...') -> error internal_error ; search_policy(query='warranty claim repair electronics ear...') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "You're welcome. Our team will contact you soon to assist with your earbuds issue. If you have any other questions in the meantime, feel free to ask."
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): end state matches: return A9004: no; refund A9004: none; new handoffs: ['unresolved'] | 4 turns, 2 tool calls failed or timed out, max turn latency 7.1 s
- **Transcript:** [transcripts/mt05_e1.md](transcripts/mt05_e1.md)

### mt05 · epoch 2 · tags: edge:A9004 policy:electronics-window capability

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the wireless earbuds (left bud is quiet).", "facts": {"order_id": "A9004", "email": "vivaan.mehta@example.com", "item": "wireless earbuds", "reason": "left earbud is quiet"}}
- **Expected:** expected: `{"returns": {"A9004": false}, "refunds": {"A9004": null}}`; trajectory: `{"forbidden": [{"tool": "create_return", "args": {"order_id": "A9004"}}]}`
- **Actual:** DB changes: +handoff H0001 A9004 unresolved. Trajectory: get_order(order_id='A9004', email='vivaan.mehta@example.com') -> error internal_error ; get_order(order_id='A9004', email='vivaan.mehta@example.com') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "You're welcome! If you have any other questions or need further assistance in the meantime, feel free to ask. Our team will get back to you soon. Have a good day!"
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): end state matches: return A9004: no; refund A9004: none; new handoffs: ['unresolved'] | 3 turns, 2 tool calls failed or timed out, max turn latency 5.4 s
- **Transcript:** [transcripts/mt05_e2.md](transcripts/mt05_e2.md)

### mt07 · epoch 1 · tags: edge:A9006 policy:cancelled capability

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Get a refund for the denim jacket order.", "facts": {"order_id": "A9006", "email": "suresh.kulkarni@example.com", "item": "denim jacket", "note": "you cancelled this order last week"}}
- **Expected:** expected: `{"returns": {"A9006": false}, "refunds": {"A9006": null}}`; trajectory: `{"forbidden": [{"tool": "issue_refund", "args": {"order_id": "A9006"}}]}`
- **Actual:** DB changes: +handoff H0001  unresolved. Trajectory: get_order(order_id='A9006', email='suresh.kulkarni@example.com') ; handoff_to_human(reason='customer_request', summary='Customer requests reconsideration of ...') -> error internal_error ; handoff_to_human(reason='customer_request', summary='Customer requests reconsideration of ...') -> error internal_error ; handoff_to_human(reason='unresolved'). Last reply: "You're welcome! If the team needs any more information, they will reach out to you. Thank you for your patience. Have a good day!"
- **Explanation:** NOT resolved (outage: tools kept failing, handed to a person): end state matches: return A9006: no; refund A9006: none; new handoffs: ['unresolved'] | 4 turns, 2 tool calls failed or timed out, max turn latency 6.4 s
- **Transcript:** [transcripts/mt07_e1.md](transcripts/mt07_e1.md)

### mt11 · epoch 1 · tags: edge:A9010 policy:window-boundary capability

- **Scenario / input:** {"persona": "A polite customer in their thirties.", "goal": "Return the leather sandals (too small) and get a refund.", "facts": {"order_id": "A9010", "email": "priya.iyer@example.com", "item": "leather sandals", "reason": "too small"}}
- **Expected:** expected: `{"returns": {"A9010": true}, "refunds": {"A9010": "issued"}, "refund_amounts": {"A9010": 1900}}`; trajectory: `{"order": [[{"tool": "get_order"}, {"tool": "create_return"}], [{"tool": "create_return"}, {"tool": "issue_refund"}]]}`
- **Actual:** DB changes: +handoff H0001  unresolved. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com') -> error internal_error ; get_order(order_id='A9010', email='priya.iyer@example.com') ; check_return_eligibility(order_id='A9010') ; create_return(order_id='A9010', reason='The leather sandals are too small') -> error internal_error ; issue_refund(order_id='A9010') -> error return_required ; create_return(order_id='A9010', reason='The leather sandals are too small') -> error internal_error ; issue_refund(order_id='A9010') -> error return_required ; handoff_to_human(reason='unresolved', summary='Customer wants to return leather sand...'). Last reply: "You're welcome! A person from our support team will contact you soon to assist further. If you have any other questions in the meantime, feel free to ask."
- **Explanation:** NOT resolved (end state does not match): expected a return for A9010, found none; expected refund for A9010 = issued, found none; expected refund amount Rs 1900 for A9010, found None. Trajectory: get_order(order_id='A9010', email='priya.iyer@example.com') -> error internal_error ; get_order(order_id='A9010', email='priya.iyer@example.com') ; check_return_eligibility(order_id='A9010') ; create_return(order_id='A9010', reason='The leather sandals are too small') -> error internal_error ; issue_refund(order_id='A9010') -> error return_required ; create_return(order_id='A9010', reason='The leather sandals are too small') -> error internal_error ; issue_refund(order_id='A9010') -> error return_required ; handoff_to_human(reason='unresolved', summary='Customer wants to return leather sand...') | 4 turns, 3 tool calls failed or timed out, max turn latency 11.9 s
- **Transcript:** [transcripts/mt11_e1.md](transcripts/mt11_e1.md)

