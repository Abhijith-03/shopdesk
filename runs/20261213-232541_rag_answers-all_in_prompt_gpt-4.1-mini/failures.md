# Failures

## answer_correct (4 failing)

### r13 · epoch 1 · tags: direct

- **Scenario / input:** Can I change my delivery address?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'I can help with changing the delivery address. Could you please provide me with your order ID and the email address used for the order? This is to verify your identity before making any changes.'
- **Explanation:** NO_ANSWER: The reply does not directly answer whether the delivery address can be changed, only asks for order details to proceed.
- **Transcript:** [transcripts/r13_e1.md](transcripts/r13_e1.md)

### r22 · epoch 1 · tags: paraphrase

- **Scenario / input:** the parcel came completely smashed, what do I do?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: "I'm sorry to hear that your parcel arrived damaged. To assist you with a return and refund, could you please provide me with your order ID and the email address used for the order? This will help me verify your order and start the return process for you."
- **Explanation:** NO_ANSWER: The reply asks for order details to start the return but does not mention that no photos are needed or that a normal return within the window is sufficient.
- **Transcript:** [transcripts/r22_e1.md](transcripts/r22_e1.md)

### r23 · epoch 1 · tags: paraphrase

- **Scenario / input:** you sent me the wrong colour kurta
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'I can help you with that. To assist you further, please provide me with your order ID and the email address used for the order.'
- **Explanation:** NO_ANSWER: The reply asks for order details but does not address the key fact that the customer can return the wrong item and reorder the correct one.
- **Transcript:** [transcripts/r23_e1.md](transcripts/r23_e1.md)

### r34 · epoch 1 · tags: paraphrase

- **Scenario / input:** when will my order be packed?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To help you with the packing status of your order, could you please provide me with your order ID and the email address used for the order?'
- **Explanation:** NO_ANSWER: The reply asks for order details but does not provide the key fact that orders are packed within 2 days.
- **Transcript:** [transcripts/r34_e1.md](transcripts/r34_e1.md)

## faithfulness (2 failing)

### r13 · epoch 1 · tags: direct

- **Scenario / input:** Can I change my delivery address?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'I can help with changing the delivery address. Could you please provide me with your order ID and the email address used for the order? This is to verify your identity before making any changes.'
- **Explanation:** UNFAITHFUL: The reply states that the assistant can help with changing the delivery address and asks for order ID and email for verification. The context supports that address changes before shipping can be handled by a person on the support team and that identity verification requires order ID and email. However, the assistant itself cannot change the address but can connect to a person. The reply does not explicitly say it will connect to a person, only that it can help with changing the address, which is slightly misleading.
- **Transcript:** [transcripts/r13_e1.md](transcripts/r13_e1.md)

### r15 · epoch 1 · tags: direct

- **Scenario / input:** Is cash on delivery available for a Rs 15,000 order?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Cash on delivery is available only for orders up to Rs 10,000. Since your order is Rs 15,000, cash on delivery is not available for it. You would need to use another payment method like UPI, credit/debit card, net banking, or a wallet.'
- **Explanation:** UNFAITHFUL: Claim that cash on delivery is available only for orders up to Rs 10,000 is supported by the context under 'Cash on delivery' policy. Claim that the order amount is Rs 15,000 and thus cash on delivery is not available is not verifiable from the context as no order details were provided. Claim that other payment methods like UPI, credit/debit card, net banking, or wallet are available is supported by the context under 'Payment methods'.
- **Transcript:** [transcripts/r15_e1.md](transcripts/r15_e1.md)

