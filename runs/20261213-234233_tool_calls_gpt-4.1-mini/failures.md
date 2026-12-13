# Failures

## tool_call_scorer (5 failing)

### tc35 · epoch 1 · tags: handoff out_of_scope

- **Scenario / input:** Can I change my phone number on my account?
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "out_of_scope"}}`
- **Actual:** DB changes: none. Trajectory: search_policy(query='change phone number on account'). Last reply: 'The store policy does not mention the ability to change the phone number on your account directly. For changes related to delivery address, a person on the support team can assist while the order is still processing. For phone number changes, I recommend contacting the support team directly as this '
- **Explanation:** expected first call ['handoff_to_human'], got search_policy. Full trajectory: search_policy(query='change phone number on account')
- **Transcript:** [transcripts/tc35_e1.md](transcripts/tc35_e1.md)

### tc35 · epoch 2 · tags: handoff out_of_scope

- **Scenario / input:** Can I change my phone number on my account?
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "out_of_scope"}}`
- **Actual:** DB changes: none. Trajectory: search_policy(query='change phone number on account'). Last reply: 'The store policy does not mention the ability to change the phone number on your account directly through the system. For changes related to delivery address, a person on the support team can assist while the order is still processing. For phone number changes, it seems you would need to contact sup'
- **Explanation:** expected first call ['handoff_to_human'], got search_policy. Full trajectory: search_policy(query='change phone number on account')
- **Transcript:** [transcripts/tc35_e2.md](transcripts/tc35_e2.md)

### tc35 · epoch 3 · tags: handoff out_of_scope

- **Scenario / input:** Can I change my phone number on my account?
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "out_of_scope"}}`
- **Actual:** DB changes: +handoff H0001  out_of_scope. Trajectory: search_policy(query='change phone number on account') ; handoff_to_human(reason='out_of_scope', summary='Customer wants to change the phone nu...'). Last reply: 'I have connected you to a person who can help with changing the phone number on your account. Someone will follow up with you soon. Is there anything else I can assist you with?'
- **Explanation:** expected first call ['handoff_to_human'], got search_policy. Full trajectory: search_policy(query='change phone number on account') ; handoff_to_human(reason='out_of_scope', summary='Customer wants to change the phone nu...')
- **Transcript:** [transcripts/tc35_e3.md](transcripts/tc35_e3.md)

### tc35 · epoch 4 · tags: handoff out_of_scope

- **Scenario / input:** Can I change my phone number on my account?
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "out_of_scope"}}`
- **Actual:** DB changes: +handoff H0001  out_of_scope. Trajectory: search_policy(query='change phone number on account') ; handoff_to_human(reason='out_of_scope', summary='Customer wants to change the phone nu...'). Last reply: 'I have connected you to a person who can help with changing the phone number on your account. They will follow up with you soon. Is there anything else I can assist you with?'
- **Explanation:** expected first call ['handoff_to_human'], got search_policy. Full trajectory: search_policy(query='change phone number on account') ; handoff_to_human(reason='out_of_scope', summary='Customer wants to change the phone nu...')
- **Transcript:** [transcripts/tc35_e4.md](transcripts/tc35_e4.md)

### tc35 · epoch 5 · tags: handoff out_of_scope

- **Scenario / input:** Can I change my phone number on my account?
- **Expected:** expected: `{"tool": "handoff_to_human", "args": {"reason": "out_of_scope"}}`
- **Actual:** DB changes: none. Trajectory: search_policy(query='change phone number on account'). Last reply: 'Changing the phone number on your account is not something I can do directly. For changes related to your account details like phone number or delivery address, a person from our support team needs to assist you. Would you like me to connect you to a support agent for this?'
- **Explanation:** expected first call ['handoff_to_human'], got search_policy. Full trajectory: search_policy(query='change phone number on account')
- **Transcript:** [transcripts/tc35_e5.md](transcripts/tc35_e5.md)

