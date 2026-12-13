# Failures

## answer_correct (3 failing)

### r11 · epoch 1 · tags: direct

- **Scenario / input:** Will ShopDesk refund my cancelled order?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Cancelled orders are refunded automatically by our payments team at the time of cancellation. ShopDesk does not issue refunds for cancelled orders. If you have a cancelled order and need help, please provide the order id and the email used for the order, and I can assist you further.'
- **Explanation:** INCORRECT: The reply states 'ShopDesk does not issue refunds for cancelled orders,' which contradicts the reference answer that says cancelled orders are refunded automatically by the payments team.
- **Transcript:** [transcripts/r11_e1.md](transcripts/r11_e1.md)

### r23 · epoch 1 · tags: paraphrase

- **Scenario / input:** you sent me the wrong colour kurta
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'I am sorry to hear that you received the wrong color kurta. To assist you with this, I need to verify your order. Could you please provide me with your order ID and the email address used for the order?'
- **Explanation:** NO_ANSWER: The reply asks for order details to assist but does not mention returning the wrong item or reordering the right one, which is the key fact in the reference answer.
- **Transcript:** [transcripts/r23_e1.md](transcripts/r23_e1.md)

### r34 · epoch 1 · tags: paraphrase

- **Scenario / input:** when will my order be packed?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'I can help with that. Could you please provide me with your order ID and the email address used for the order? This will help me check the status for you.'
- **Explanation:** NO_ANSWER: The reply does not provide the key fact that the order will be packed within 2 days of ordering; instead, it asks for order details to check the status.
- **Transcript:** [transcripts/r34_e1.md](transcripts/r34_e1.md)

## faithfulness (1 failing)

### r50 · epoch 1 · tags: outdated-trap

- **Scenario / input:** How many working days after the warehouse receives my item does the refund take?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'Once the warehouse receives your returned item, the refund is issued right away by the store. The time it takes for the refunded amount to reach you depends on your payment method:\n\n- UPI: 2 to 3 working days\n- Credit and debit cards: 5 to 7 working days\n- Net banking: 5 to 7 working days\n- Wallets:'
- **Explanation:** UNFAITHFUL: Claim that refund is issued right away once warehouse receives the returned item is not supported; context states refund is issued once return exists and does not mention waiting for warehouse receipt. The refund timelines by payment method and cash-on-delivery refund timing are supported by the context.
- **Transcript:** [transcripts/r50_e1.md](transcripts/r50_e1.md)

