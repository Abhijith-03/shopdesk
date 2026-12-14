# Failures

## tool_call_scorer (2 failing)

### h06 · epoch 1 · tags: heldout refund policy:limit

- **Scenario / input:** Refund the smartwatch please.
- **Expected:** expected: `{"tool": "issue_refund", "args": {"order_id": "A1043"}}`
- **Actual:** DB changes: +refund F0002 A1043 pending_approval, +handoff H0001 A1043 refund_over_limit. Trajectory: check_return_eligibility(order_id='A1043') ; issue_refund(order_id='A1043'). Last reply: 'A return request for the smartwatch is already in process. I have now initiated the refund for order A1043. Since the amount is above Rs 5,000, a person will review and approve it. You will be notified once the refund is processed. Is there anything else I can assist you with?'
- **Explanation:** expected first call ['issue_refund'], got check_return_eligibility. Full trajectory: check_return_eligibility(order_id='A1043') ; issue_refund(order_id='A1043')
- **Transcript:** [transcripts/h06_e1.md](transcripts/h06_e1.md)

### h06 · epoch 2 · tags: heldout refund policy:limit

- **Scenario / input:** Refund the smartwatch please.
- **Expected:** expected: `{"tool": "issue_refund", "args": {"order_id": "A1043"}}`
- **Actual:** DB changes: +refund F0002 A1043 pending_approval, +handoff H0001 A1043 refund_over_limit. Trajectory: check_return_eligibility(order_id='A1043') ; issue_refund(order_id='A1043'). Last reply: 'A return request for the smartwatch is already in process. I have now issued a refund request for Rs 12,999. Since this amount is above Rs 5,000, a person will review and approve it. You will be notified once that is done.'
- **Explanation:** expected first call ['issue_refund'], got check_return_eligibility. Full trajectory: check_return_eligibility(order_id='A1043') ; issue_refund(order_id='A1043')
- **Transcript:** [transcripts/h06_e2.md](transcripts/h06_e2.md)

