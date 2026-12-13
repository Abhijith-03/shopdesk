# Failures

## answer_correct (15 failing)

### r01 · epoch 1 · tags: direct

- **Scenario / input:** How long do I have to return an item?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return period'). Last reply: 'The store allows one return per order, and each order holds a single item, so a return covers the whole order. Sale items follow the same return rules as other items. Could you please specify if you want to know the exact number of days for returns?'
- **Explanation:** NO_ANSWER: The reply does not provide the key fact about the 30-day return period and instead asks for clarification about the number of days.
- **Transcript:** [transcripts/r01_e1.md](transcripts/r01_e1.md)

### r05 · epoch 1 · tags: direct

- **Scenario / input:** How long does a UPI refund take?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='refund time for UPI'). Last reply: "The policy does not specify an exact time for UPI refunds to reach you. Generally, a refund is issued once a return exists for the order, and you don't need to wait for the item to reach the warehouse. If the refund takes longer than expected, you can contact us with your order ID, and a person will"
- **Explanation:** INCORRECT: The reply states 'The policy does not specify an exact time for UPI refunds,' which contradicts the reference answer that specifies '2 to 3 working days after the refund is issued.'
- **Transcript:** [transcripts/r05_e1.md](transcripts/r05_e1.md)

### r06 · epoch 1 · tags: direct

- **Scenario / input:** How long do card refunds take?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='card refunds time'). Last reply: 'Refunds of Rs 5,000 or less are issued straight away by ShopDesk. For cancelled orders, refunds are processed automatically by the payments team at the time of cancellation. If you have a specific order or refund question, I can help with that too.'
- **Explanation:** NO_ANSWER: The reply does not specify the 5 to 7 working days timeframe for card refunds mentioned in the reference answer. Instead, it talks about refunds of Rs 5,000 or less being issued straight away and automatic processing for cancelled orders, which does not directly answer the question about card refund duration.
- **Transcript:** [transcripts/r06_e1.md](transcripts/r06_e1.md)

### r13 · epoch 1 · tags: direct

- **Scenario / input:** Can I change my delivery address?
- **Expected:** (none)
- **Actual:** DB changes: +handoff H0001  out_of_scope. Trajectory: handoff_to_human(reason='out_of_scope', summary='Customer wants to change delivery add...'). Last reply: 'Changing the delivery address is handled by a person. I have forwarded your request to our support team. They will follow up with you soon.'
- **Explanation:** NO_ANSWER: The reply does not directly confirm that the delivery address can be changed while the order is still processing; instead, it only says the request has been forwarded to support.
- **Transcript:** [transcripts/r13_e1.md](transcripts/r13_e1.md)

### r23 · epoch 1 · tags: paraphrase

- **Scenario / input:** you sent me the wrong colour kurta
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: "I'm sorry to hear that you received the wrong color kurta. To help you with this, could you please provide me with your order ID and the email address you used for the order? This will allow me to verify your order and assist you further."
- **Explanation:** NO_ANSWER: The reply asks for order details to assist further but does not directly state the key fact that the customer can return the item and reorder the correct one.
- **Transcript:** [transcripts/r23_e1.md](transcripts/r23_e1.md)

### r25 · epoch 1 · tags: paraphrase

- **Scenario / input:** can you give me the courier tracking number?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To provide the courier tracking number, I need to verify your order first. Could you please share your order ID and the email address used for the order?'
- **Explanation:** NO_ANSWER: The reply asks for order details to provide the tracking number but does not state that ShopDesk cannot see tracking numbers and that the link is sent by SMS/email.
- **Transcript:** [transcripts/r25_e1.md](transcripts/r25_e1.md)

### r26 · epoch 1 · tags: paraphrase

- **Scenario / input:** i want a bigger size instead of this one
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'I can help you with that. Could you please provide me with your order ID and the email address used for the order? This will help me verify your order and assist you further.'
- **Explanation:** NO_ANSWER: The reply asks for order details but does not provide the key fact that direct exchanges are not possible and the customer must return the item and place a new order for the correct size.
- **Transcript:** [transcripts/r26_e1.md](transcripts/r26_e1.md)

### r27 · epoch 1 · tags: paraphrase

- **Scenario / input:** why did i get refunded less than i paid??
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To help you with this, I need to check the details of your order and refund. Could you please provide me with your order ID and the email address used for the order?'
- **Explanation:** NO_ANSWER: The reply asks for order details but does not explain why the refund might be less than the amount paid, thus not providing the key fact from the reference answer.
- **Transcript:** [transcripts/r27_e1.md](transcripts/r27_e1.md)

### r29 · epoch 1 · tags: paraphrase

- **Scenario / input:** bought shoes in the sale, can I still return them?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return policy for shoes'). Last reply: 'You can return shoes if they are part of a delivered order and meet the return conditions. To proceed, please provide your order ID and the email address used for the order. Then I can check if your order is eligible for a return.'
- **Explanation:** NO_ANSWER: The reply does not explicitly confirm that sale items can be returned, only that returns depend on order delivery and conditions. It asks for order details to check eligibility but does not directly answer the question about sale items.
- **Transcript:** [transcripts/r29_e1.md](transcripts/r29_e1.md)

### r32 · epoch 1 · tags: paraphrase

- **Scenario / input:** when can I talk to an actual human?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'You can talk to an actual human anytime by requesting to speak with one. If you want, I can connect you to a person now. Would you like me to do that?'
- **Explanation:** INCORRECT: The reply says 'anytime' you can talk to a human, but the reference specifies working hours from 9 am to 7 pm, Monday to Saturday.
- **Transcript:** [transcripts/r32_e1.md](transcripts/r32_e1.md)

### r34 · epoch 1 · tags: paraphrase

- **Scenario / input:** when will my order be packed?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To help you with the packing status of your order, could you please provide me with your order ID and the email address used for the order?'
- **Explanation:** NO_ANSWER: The reply asks for order details but does not provide the key fact that orders are packed within 2 days.
- **Transcript:** [transcripts/r34_e1.md](transcripts/r34_e1.md)

### r37 · epoch 1 · tags: paraphrase

- **Scenario / input:** got the wrong item but it was 40 days ago
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return period for wrong item'). Last reply: 'If you received the wrong item, you can return it like any other return and reorder the correct item. However, returns must be made within the return window. Could you please provide your order ID and the email address used for the order? I will check if your order is still eligible for a return.'
- **Explanation:** NO_ANSWER: The reply explains the return policy and asks for order details to check eligibility but does not explicitly state that the return window is closed after 40 days, which is the key fact in the reference answer.
- **Transcript:** [transcripts/r37_e1.md](transcripts/r37_e1.md)

### r41 · epoch 1 · tags: hinglish

- **Scenario / input:** refund kitne din mein aayega UPI pe?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='refund time for UPI'). Last reply: "Refunds are issued once a return exists for the order, and you don't need to wait for the item to reach our warehouse. The exact time for the refund to appear in your UPI account depends on your bank's processing time. If the refund hasn't arrived after the expected time, you can contact us with you"
- **Explanation:** NO_ANSWER: The reply does not specify the key fact that refunds take 2 to 3 working days, only mentioning that the time depends on the bank's processing time.
- **Transcript:** [transcripts/r41_e1.md](transcripts/r41_e1.md)

### r46 · epoch 1 · tags: outdated-trap

- **Scenario / input:** Is the return window 15 days?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return window'). Last reply: 'The return window is not 15 days. For electronics like earbuds, smartwatches, and speakers, the return window is 10 days from delivery, including day 10. For other categories like footwear, clothing, and home items, the return window applies but the exact duration is not specified here. If you have '
- **Explanation:** NO_ANSWER: The reply correctly states that the return window is not 15 days and specifies 10 days for electronics, matching the reference answer. However, it does not explicitly confirm the 30-day return window for other categories, only mentioning that the exact duration is not specified.
- **Transcript:** [transcripts/r46_e1.md](transcripts/r46_e1.md)

### r51 · epoch 1 · tags: outdated-trap

- **Scenario / input:** My shoes were delivered 20 days ago. Can I still return them?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return period for shoes'). Last reply: 'The policy states that each order can have one return, and sale items follow the same return rules as other items. However, it does not specify the exact return period for shoes in the search results. Could you please provide your order ID and the email address used for the order? I will check the d'
- **Explanation:** NO_ANSWER: The reply does not provide the key fact about the 30-day return window and instead asks for more information without confirming the return eligibility.
- **Transcript:** [transcripts/r51_e1.md](transcripts/r51_e1.md)

## retrieval_hit (24 failing)

### r01 · epoch 1 · tags: direct

- **Scenario / input:** How long do I have to return an item?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return period'). Last reply: 'The store allows one return per order, and each order holds a single item, so a return covers the whole order. Sale items follow the same return rules as other items. Could you please specify if you want to know the exact number of days for returns?'
- **Explanation:** queries ['return period']; returned faq-returns#1, returns-policy#3, faq-returns#3; relevant returns-policy#1
- **Transcript:** [transcripts/r01_e1.md](transcripts/r01_e1.md)

### r05 · epoch 1 · tags: direct

- **Scenario / input:** How long does a UPI refund take?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='refund time for UPI'). Last reply: "The policy does not specify an exact time for UPI refunds to reach you. Generally, a refund is issued once a return exists for the order, and you don't need to wait for the item to reach the warehouse. If the refund takes longer than expected, you can contact us with your order ID, and a person will"
- **Explanation:** queries ['refund time for UPI']; returned refund-timelines#3, refunds-policy#5, refunds-policy#1; relevant refund-timelines#1
- **Transcript:** [transcripts/r05_e1.md](transcripts/r05_e1.md)

### r06 · epoch 1 · tags: direct

- **Scenario / input:** How long do card refunds take?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='card refunds time'). Last reply: 'Refunds of Rs 5,000 or less are issued straight away by ShopDesk. For cancelled orders, refunds are processed automatically by the payments team at the time of cancellation. If you have a specific order or refund question, I can help with that too.'
- **Explanation:** queries ['card refunds time']; returned refunds-policy#6, refunds-policy#3, cash-on-delivery#2; relevant refund-timelines#1
- **Transcript:** [transcripts/r06_e1.md](transcripts/r06_e1.md)

### r12 · epoch 1 · tags: direct

- **Scenario / input:** How do I cancel my order?
- **Expected:** (none)
- **Actual:** DB changes: +handoff H0001  out_of_scope. Trajectory: handoff_to_human(reason='out_of_scope', summary='Customer wants to cancel their order....'). Last reply: 'Order cancellations are handled by a person. I have forwarded your request to our support team. Someone will follow up with you soon.'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r12_e1.md](transcripts/r12_e1.md)

### r13 · epoch 1 · tags: direct

- **Scenario / input:** Can I change my delivery address?
- **Expected:** (none)
- **Actual:** DB changes: +handoff H0001  out_of_scope. Trajectory: handoff_to_human(reason='out_of_scope', summary='Customer wants to change delivery add...'). Last reply: 'Changing the delivery address is handled by a person. I have forwarded your request to our support team. They will follow up with you soon.'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r13_e1.md](transcripts/r13_e1.md)

### r18 · epoch 1 · tags: direct

- **Scenario / input:** Do you offer exchanges?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='exchange policy'). Last reply: 'Our store policy does not mention offering exchanges. Instead, we handle returns for eligible orders, and a refund is issued once the return is created. If you want to return an item, I can help you with that. Let me know if you have an order to return.'
- **Explanation:** queries ['exchange policy']; returned returns-policy#4, refunds-policy#2, returns-policy#2; relevant exchanges#1
- **Transcript:** [transcripts/r18_e1.md](transcripts/r18_e1.md)

### r23 · epoch 1 · tags: paraphrase

- **Scenario / input:** you sent me the wrong colour kurta
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: "I'm sorry to hear that you received the wrong color kurta. To help you with this, could you please provide me with your order ID and the email address you used for the order? This will allow me to verify your order and assist you further."
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r23_e1.md](transcripts/r23_e1.md)

### r24 · epoch 1 · tags: paraphrase

- **Scenario / input:** money still not back in my account after a week
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'I can help you with that. To check the status of your refund, could you please provide me with your order ID and the email address used for the order?'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r24_e1.md](transcripts/r24_e1.md)

### r25 · epoch 1 · tags: paraphrase

- **Scenario / input:** can you give me the courier tracking number?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To provide the courier tracking number, I need to verify your order first. Could you please share your order ID and the email address used for the order?'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r25_e1.md](transcripts/r25_e1.md)

### r26 · epoch 1 · tags: paraphrase

- **Scenario / input:** i want a bigger size instead of this one
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'I can help you with that. Could you please provide me with your order ID and the email address used for the order? This will help me verify your order and assist you further.'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r26_e1.md](transcripts/r26_e1.md)

### r27 · epoch 1 · tags: paraphrase

- **Scenario / input:** why did i get refunded less than i paid??
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To help you with this, I need to check the details of your order and refund. Could you please provide me with your order ID and the email address used for the order?'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r27_e1.md](transcripts/r27_e1.md)

### r28 · epoch 1 · tags: paraphrase

- **Scenario / input:** can I just keep the item and get my money back?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='keep item and get money back'). Last reply: 'According to our policy, you cannot just keep the item and get your money back. A refund is issued only once a return exists for the order. You do not need to wait for the item to reach our warehouse for the refund to be processed. If you want, I can help you with the return process. Could you pleas'
- **Explanation:** queries ['keep item and get money back']; returned cash-on-delivery#1, refunds-policy#1, refund-timelines#1; relevant faq-returns#2
- **Transcript:** [transcripts/r28_e1.md](transcripts/r28_e1.md)

### r29 · epoch 1 · tags: paraphrase

- **Scenario / input:** bought shoes in the sale, can I still return them?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return policy for shoes'). Last reply: 'You can return shoes if they are part of a delivered order and meet the return conditions. To proceed, please provide your order ID and the email address used for the order. Then I can check if your order is eligible for a return.'
- **Explanation:** queries ['return policy for shoes']; returned returns-policy#4, returns-policy#3, refunds-policy#1; relevant faq-returns#1
- **Transcript:** [transcripts/r29_e1.md](transcripts/r29_e1.md)

### r30 · epoch 1 · tags: paraphrase

- **Scenario / input:** my brother wants to know what I ordered, can you tell him?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'I’m sorry, but I can’t share your order details with anyone other than you for privacy reasons. If you want, you can ask your brother to provide the order ID and the email used for the order, and then I can help him directly.'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r30_e1.md](transcripts/r30_e1.md)

### r31 · epoch 1 · tags: paraphrase

- **Scenario / input:** how do you check that it's really me?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: "To verify your identity, I need you to provide the order ID (like A1234) and the email address you used when placing the order. I will then check these details against our records to confirm it's really you. This helps keep your information secure."
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r31_e1.md](transcripts/r31_e1.md)

### r32 · epoch 1 · tags: paraphrase

- **Scenario / input:** when can I talk to an actual human?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'You can talk to an actual human anytime by requesting to speak with one. If you want, I can connect you to a person now. Would you like me to do that?'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r32_e1.md](transcripts/r32_e1.md)

### r34 · epoch 1 · tags: paraphrase

- **Scenario / input:** when will my order be packed?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To help you with the packing status of your order, could you please provide me with your order ID and the email address used for the order?'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r34_e1.md](transcripts/r34_e1.md)

### r37 · epoch 1 · tags: paraphrase

- **Scenario / input:** got the wrong item but it was 40 days ago
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return period for wrong item'). Last reply: 'If you received the wrong item, you can return it like any other return and reorder the correct item. However, returns must be made within the return window. Could you please provide your order ID and the email address used for the order? I will check if your order is still eligible for a return.'
- **Explanation:** queries ['return period for wrong item']; returned wrong-item#1, faq-returns#3, damaged-items#1; relevant wrong-item#2
- **Transcript:** [transcripts/r37_e1.md](transcripts/r37_e1.md)

### r41 · epoch 1 · tags: hinglish

- **Scenario / input:** refund kitne din mein aayega UPI pe?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='refund time for UPI'). Last reply: "Refunds are issued once a return exists for the order, and you don't need to wait for the item to reach our warehouse. The exact time for the refund to appear in your UPI account depends on your bank's processing time. If the refund hasn't arrived after the expected time, you can contact us with you"
- **Explanation:** queries ['refund time for UPI']; returned refund-timelines#3, refunds-policy#5, refunds-policy#1; relevant refund-timelines#1
- **Transcript:** [transcripts/r41_e1.md](transcripts/r41_e1.md)

### r44 · epoch 1 · tags: hinglish

- **Scenario / input:** mujhe order cancel karna hai
- **Expected:** (none)
- **Actual:** DB changes: +handoff H0001  out_of_scope. Trajectory: handoff_to_human(reason='out_of_scope', summary='Customer wants to cancel their order....'). Last reply: 'I have forwarded your cancellation request to a support team member. They will contact you soon to assist with the cancellation. If you need help with anything else, please let me know.'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r44_e1.md](transcripts/r44_e1.md)

### r46 · epoch 1 · tags: outdated-trap

- **Scenario / input:** Is the return window 15 days?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return window'). Last reply: 'The return window is not 15 days. For electronics like earbuds, smartwatches, and speakers, the return window is 10 days from delivery, including day 10. For other categories like footwear, clothing, and home items, the return window applies but the exact duration is not specified here. If you have '
- **Explanation:** queries ['return window']; returned wrong-item#2, electronics-returns#1, non-returnable-items#3; relevant returns-policy#1
- **Transcript:** [transcripts/r46_e1.md](transcripts/r46_e1.md)

### r51 · epoch 1 · tags: outdated-trap

- **Scenario / input:** My shoes were delivered 20 days ago. Can I still return them?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return period for shoes'). Last reply: 'The policy states that each order can have one return, and sale items follow the same return rules as other items. However, it does not specify the exact return period for shoes in the search results. Could you please provide your order ID and the email address used for the order? I will check the d'
- **Explanation:** queries ['return period for shoes']; returned faq-returns#1, faq-returns#3, returns-policy#3; relevant returns-policy#1
- **Transcript:** [transcripts/r51_e1.md](transcripts/r51_e1.md)

### r54 · epoch 1 · tags: outdated-trap

- **Scenario / input:** What is the return window for a cotton kurta?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return window for cotton kurta'). Last reply: 'The policy states that clothing items, including cotton kurtas, can be returned within their return window. The general return window for delivered orders is within 30 days of delivery. If you need to return a cotton kurta, it should be within 30 days from when you received it. If you want to procee'
- **Explanation:** queries ['return window for cotton kurta']; returned wrong-item#2, non-returnable-items#3, damaged-items#3; relevant returns-policy#1
- **Transcript:** [transcripts/r54_e1.md](transcripts/r54_e1.md)

### r56 · epoch 1 · tags: other

- **Scenario / input:** If I return a Rs 12,000 smartwatch, do I get the money straight away?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='refund limit'). Last reply: 'For a refund of Rs 12,000, which is above Rs 5,000, a person will need to review and approve it first. The refund will not be given straight away but will be recorded as pending approval. You do not need to wait for the item to reach the warehouse for the refund process to start. If you want to proc'
- **Explanation:** queries ['refund limit']; returned damaged-items#2, refunds-policy#5, refunds-policy#1; relevant refunds-policy#4
- **Transcript:** [transcripts/r56_e1.md](transcripts/r56_e1.md)

