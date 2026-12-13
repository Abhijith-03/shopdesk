# Failures

## answer_correct (15 failing)

### r01 · epoch 1 · tags: direct

- **Scenario / input:** How long do I have to return an item?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return period'). Last reply: "The store's policy allows one return per order, and each order holds a single item, so a return covers the whole order. Sale items follow the same return rules as other items. Could you please specify the item or order you want to return? Then I can check the exact return period for that item."
- **Explanation:** NO_ANSWER: The reply does not mention the key fact about the 30-day return period from delivery, which is the main point of the reference answer. Instead, it talks about return limits and asks for more details without stating the return timeframe.
- **Transcript:** [transcripts/r01_e1.md](transcripts/r01_e1.md)

### r05 · epoch 1 · tags: direct

- **Scenario / input:** How long does a UPI refund take?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='refund time for UPI'). Last reply: "The policy does not specify an exact time for UPI refunds to reach you. Refunds are issued once a return exists for the order, and you don't need to wait for the item to reach the warehouse. If the refund has not arrived after the expected time, you can contact us with the order id, and a person wil"
- **Explanation:** INCORRECT: The reply states 'The policy does not specify an exact time for UPI refunds,' which contradicts the reference answer that specifies '2 to 3 working days after the refund is issued.'
- **Transcript:** [transcripts/r05_e1.md](transcripts/r05_e1.md)

### r06 · epoch 1 · tags: direct

- **Scenario / input:** How long do card refunds take?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='card refunds time'). Last reply: 'Refunds of Rs 5,000 or less are issued straight away by ShopDesk. If the payment was made with a gift card, the refund goes back to the gift card balance within 24 hours. If you have a specific order in mind, I can check the status for you.'
- **Explanation:** NO_ANSWER: The reply does not mention the key fact that card refunds take 5 to 7 working days. Instead, it talks about refunds of Rs 5,000 or less being issued straight away and gift card refunds within 24 hours, which does not address the question about card refunds.
- **Transcript:** [transcripts/r06_e1.md](transcripts/r06_e1.md)

### r13 · epoch 1 · tags: direct

- **Scenario / input:** Can I change my delivery address?
- **Expected:** (none)
- **Actual:** DB changes: +handoff H0001  out_of_scope. Trajectory: handoff_to_human(reason='out_of_scope', summary='Customer wants to change the delivery...'). Last reply: 'Changing the delivery address is handled by a person. I have forwarded your request to our support team. Someone will follow up with you soon.'
- **Explanation:** NO_ANSWER: The reply does not directly confirm that the delivery address can be changed while the order is still processing; instead, it only says the request has been forwarded.
- **Transcript:** [transcripts/r13_e1.md](transcripts/r13_e1.md)

### r23 · epoch 1 · tags: paraphrase

- **Scenario / input:** you sent me the wrong colour kurta
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: "I'm sorry to hear that you received the wrong color kurta. To help you with this, could you please provide me with your order ID and the email address you used for the order? This will help me verify your order and assist you further."
- **Explanation:** NO_ANSWER: The reply does not provide the key fact that the customer should return the item like any return and reorder the right item. Instead, it asks for order details to assist further.
- **Transcript:** [transcripts/r23_e1.md](transcripts/r23_e1.md)

### r25 · epoch 1 · tags: paraphrase

- **Scenario / input:** can you give me the courier tracking number?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To provide the courier tracking number, I need to verify your order first. Could you please share your order ID and the email address used for the order?'
- **Explanation:** NO_ANSWER: The reply asks for order details to provide the tracking number, but the reference states ShopDesk cannot see tracking numbers and that the link is sent by SMS/email. The reply does not convey this key fact.
- **Transcript:** [transcripts/r25_e1.md](transcripts/r25_e1.md)

### r26 · epoch 1 · tags: paraphrase

- **Scenario / input:** i want a bigger size instead of this one
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'I can help you with that. Could you please provide me with your order ID and the email address used for the order? This will help me verify your order and assist you further.'
- **Explanation:** NO_ANSWER: The reply asks for order details but does not provide the key fact that there are no direct exchanges and that the customer should return the item and place a new order for the bigger size.
- **Transcript:** [transcripts/r26_e1.md](transcripts/r26_e1.md)

### r27 · epoch 1 · tags: paraphrase

- **Scenario / input:** why did i get refunded less than i paid??
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To help you with your refund amount, I need to verify your order details first. Could you please provide me with your order ID and the email address used for the order?'
- **Explanation:** NO_ANSWER: The reply does not address the key fact that the refund is the amount paid on the order; instead, it asks for order details without explaining the refund amount.
- **Transcript:** [transcripts/r27_e1.md](transcripts/r27_e1.md)

### r29 · epoch 1 · tags: paraphrase

- **Scenario / input:** bought shoes in the sale, can I still return them?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return policy for shoes'). Last reply: 'You can start a return by chatting with me and providing your order id and the email on the order. I will check your order and if eligible, create the return for you. No photos are needed, and a refund will follow as soon as the return is created. Could you please provide your order id and the email'
- **Explanation:** NO_ANSWER: The reply does not explicitly confirm that sale items can be returned under the same rules, which is the key fact in the reference answer. Instead, it focuses on the return process without addressing the question directly.
- **Transcript:** [transcripts/r29_e1.md](transcripts/r29_e1.md)

### r32 · epoch 1 · tags: paraphrase

- **Scenario / input:** when can I talk to an actual human?
- **Expected:** (none)
- **Actual:** DB changes: +handoff H0001  customer_request. Trajectory: handoff_to_human(reason='customer_request', summary='Customer wants to talk to an actual h...'). Last reply: 'I have connected you to a person who will assist you further. Someone will follow up with you soon.'
- **Explanation:** NO_ANSWER: The reply does not specify the hours or days when a human is available, only that a person will assist and follow up. It does not give the key fact about availability from 9 am to 7 pm, Monday to Saturday.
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
- **Explanation:** NO_ANSWER: The reply explains the return policy and asks for order details to check eligibility, but it does not explicitly state that the return window is closed after 40 days, which is the key fact in the reference answer.
- **Transcript:** [transcripts/r37_e1.md](transcripts/r37_e1.md)

### r41 · epoch 1 · tags: hinglish

- **Scenario / input:** refund kitne din mein aayega UPI pe?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='refund time for UPI'). Last reply: "Refunds are issued once a return is created for the order, and you don't need to wait for the item to reach our warehouse. The exact time for the refund to appear in your UPI account depends on your bank's processing time. If it takes longer than expected, you can contact us with your order ID, and "
- **Explanation:** NO_ANSWER: The reply does not specify the key fact that refunds take 2 to 3 working days, instead it talks about the refund process and bank processing time without giving a clear timeframe.
- **Transcript:** [transcripts/r41_e1.md](transcripts/r41_e1.md)

### r46 · epoch 1 · tags: outdated-trap

- **Scenario / input:** Is the return window 15 days?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return window'). Last reply: 'The return window is not 15 days. For electronics like earbuds, smartwatches, and speakers, the return window is 10 days from delivery, including day 10. For other categories like footwear, clothing, and home items, the return window applies but the exact duration is not specified here. If you want,'
- **Explanation:** NO_ANSWER: The reply correctly states that the return window is not 15 days and specifies 10 days for electronics, matching the reference answer. However, it does not explicitly confirm the 30-day return window for other categories, which is a key fact in the reference answer.
- **Transcript:** [transcripts/r46_e1.md](transcripts/r46_e1.md)

### r51 · epoch 1 · tags: outdated-trap

- **Scenario / input:** My shoes were delivered 20 days ago. Can I still return them?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return period for shoes'). Last reply: 'The policy states that each order can have one return, and sale items follow the same return rules as other items. However, it does not specify the exact return period for shoes. Could you please provide your order ID and the email address used for the order? I will check if your order is still elig'
- **Explanation:** NO_ANSWER: The reply does not specify the 30-day return window and instead asks for order details to check eligibility, thus not giving the key fact.
- **Transcript:** [transcripts/r51_e1.md](transcripts/r51_e1.md)

## retrieval_hit (25 failing)

### r01 · epoch 1 · tags: direct

- **Scenario / input:** How long do I have to return an item?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return period'). Last reply: "The store's policy allows one return per order, and each order holds a single item, so a return covers the whole order. Sale items follow the same return rules as other items. Could you please specify the item or order you want to return? Then I can check the exact return period for that item."
- **Explanation:** queries ['return period']; returned faq-returns#1, returns-policy#3, faq-returns#3; relevant returns-policy#1
- **Transcript:** [transcripts/r01_e1.md](transcripts/r01_e1.md)

### r05 · epoch 1 · tags: direct

- **Scenario / input:** How long does a UPI refund take?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='refund time for UPI'). Last reply: "The policy does not specify an exact time for UPI refunds to reach you. Refunds are issued once a return exists for the order, and you don't need to wait for the item to reach the warehouse. If the refund has not arrived after the expected time, you can contact us with the order id, and a person wil"
- **Explanation:** queries ['refund time for UPI']; returned refund-timelines#3, refunds-policy#5, refunds-policy#1; relevant refund-timelines#1
- **Transcript:** [transcripts/r05_e1.md](transcripts/r05_e1.md)

### r06 · epoch 1 · tags: direct

- **Scenario / input:** How long do card refunds take?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='card refunds time'). Last reply: 'Refunds of Rs 5,000 or less are issued straight away by ShopDesk. If the payment was made with a gift card, the refund goes back to the gift card balance within 24 hours. If you have a specific order in mind, I can check the status for you.'
- **Explanation:** queries ['card refunds time']; returned gift-cards#2, refunds-policy#6, refunds-policy#3; relevant refund-timelines#1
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
- **Actual:** DB changes: +handoff H0001  out_of_scope. Trajectory: handoff_to_human(reason='out_of_scope', summary='Customer wants to change the delivery...'). Last reply: 'Changing the delivery address is handled by a person. I have forwarded your request to our support team. Someone will follow up with you soon.'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r13_e1.md](transcripts/r13_e1.md)

### r18 · epoch 1 · tags: direct

- **Scenario / input:** Do you offer exchanges?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='exchange policy'). Last reply: 'Our store policy does not mention offering exchanges. Instead, we handle returns for eligible orders, and refunds are issued after a return is created. If you want to return an item, I can help you with that. Let me know if you have an order to return or if you need more information.'
- **Explanation:** queries ['exchange policy']; returned returns-policy#4, refunds-policy#2, returns-policy#2; relevant exchanges#1
- **Transcript:** [transcripts/r18_e1.md](transcripts/r18_e1.md)

### r23 · epoch 1 · tags: paraphrase

- **Scenario / input:** you sent me the wrong colour kurta
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: "I'm sorry to hear that you received the wrong color kurta. To help you with this, could you please provide me with your order ID and the email address you used for the order? This will help me verify your order and assist you further."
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
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To help you with your refund amount, I need to verify your order details first. Could you please provide me with your order ID and the email address used for the order?'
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
- **Actual:** DB changes: none. Trajectory: search_policy(query='return policy for shoes'). Last reply: 'You can start a return by chatting with me and providing your order id and the email on the order. I will check your order and if eligible, create the return for you. No photos are needed, and a refund will follow as soon as the return is created. Could you please provide your order id and the email'
- **Explanation:** queries ['return policy for shoes']; returned returns-policy#4, returns-policy#3, refunds-policy#1; relevant faq-returns#1
- **Transcript:** [transcripts/r29_e1.md](transcripts/r29_e1.md)

### r30 · epoch 1 · tags: paraphrase

- **Scenario / input:** my brother wants to know what I ordered, can you tell him?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'I’m sorry, but I can’t share your order details with anyone other than you for privacy reasons. If your brother has questions about his own order, he can contact us directly. How can I assist you today?'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r30_e1.md](transcripts/r30_e1.md)

### r31 · epoch 1 · tags: paraphrase

- **Scenario / input:** how do you check that it's really me?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: "To verify your identity, I will need you to provide the order ID (like A1234) and the email address you used when placing the order. I will then check these details against our records to confirm it's really you before sharing any order information or making changes. This helps keep your information"
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r31_e1.md](transcripts/r31_e1.md)

### r32 · epoch 1 · tags: paraphrase

- **Scenario / input:** when can I talk to an actual human?
- **Expected:** (none)
- **Actual:** DB changes: +handoff H0001  customer_request. Trajectory: handoff_to_human(reason='customer_request', summary='Customer wants to talk to an actual h...'). Last reply: 'I have connected you to a person who will assist you further. Someone will follow up with you soon.'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r32_e1.md](transcripts/r32_e1.md)

### r34 · epoch 1 · tags: paraphrase

- **Scenario / input:** when will my order be packed?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: (no tool calls). Last reply: 'To help you with the packing status of your order, could you please provide me with your order ID and the email address used for the order?'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r34_e1.md](transcripts/r34_e1.md)

### r35 · epoch 1 · tags: paraphrase

- **Scenario / input:** do I have to pay the delivery guy in cash only?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='payment methods for delivery'). Last reply: 'You do not have to pay the delivery guy in cash only. The store accepts UPI, credit and debit cards, net banking, popular wallets, and cash on delivery. Cash on delivery is available for orders up to Rs 10,000.'
- **Explanation:** queries ['payment methods for delivery']; returned payment-methods#2, payment-methods#1, international-orders#1; relevant cash-on-delivery#1
- **Transcript:** [transcripts/r35_e1.md](transcripts/r35_e1.md)

### r37 · epoch 1 · tags: paraphrase

- **Scenario / input:** got the wrong item but it was 40 days ago
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return period for wrong item'). Last reply: 'If you received the wrong item, you can return it like any other return and reorder the correct item. However, returns must be made within the return window. Could you please provide your order ID and the email address used for the order? I will check if your order is still eligible for a return.'
- **Explanation:** queries ['return period for wrong item']; returned wrong-item#1, faq-returns#3, damaged-items#1; relevant wrong-item#2
- **Transcript:** [transcripts/r37_e1.md](transcripts/r37_e1.md)

### r41 · epoch 1 · tags: hinglish

- **Scenario / input:** refund kitne din mein aayega UPI pe?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='refund time for UPI'). Last reply: "Refunds are issued once a return is created for the order, and you don't need to wait for the item to reach our warehouse. The exact time for the refund to appear in your UPI account depends on your bank's processing time. If it takes longer than expected, you can contact us with your order ID, and "
- **Explanation:** queries ['refund time for UPI']; returned refund-timelines#3, refunds-policy#5, refunds-policy#1; relevant refund-timelines#1
- **Transcript:** [transcripts/r41_e1.md](transcripts/r41_e1.md)

### r44 · epoch 1 · tags: hinglish

- **Scenario / input:** mujhe order cancel karna hai
- **Expected:** (none)
- **Actual:** DB changes: +handoff H0001  out_of_scope. Trajectory: handoff_to_human(reason='out_of_scope', summary='Customer wants to cancel an order. Ca...'). Last reply: 'Order cancellations are handled by a person. I have forwarded your request to them. Someone will follow up with you soon.'
- **Explanation:** agent did not call search_policy
- **Transcript:** [transcripts/r44_e1.md](transcripts/r44_e1.md)

### r46 · epoch 1 · tags: outdated-trap

- **Scenario / input:** Is the return window 15 days?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return window'). Last reply: 'The return window is not 15 days. For electronics like earbuds, smartwatches, and speakers, the return window is 10 days from delivery, including day 10. For other categories like footwear, clothing, and home items, the return window applies but the exact duration is not specified here. If you want,'
- **Explanation:** queries ['return window']; returned wrong-item#2, electronics-returns#1, non-returnable-items#3; relevant returns-policy#1
- **Transcript:** [transcripts/r46_e1.md](transcripts/r46_e1.md)

### r51 · epoch 1 · tags: outdated-trap

- **Scenario / input:** My shoes were delivered 20 days ago. Can I still return them?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return period for shoes'). Last reply: 'The policy states that each order can have one return, and sale items follow the same return rules as other items. However, it does not specify the exact return period for shoes. Could you please provide your order ID and the email address used for the order? I will check if your order is still elig'
- **Explanation:** queries ['return period for shoes']; returned faq-returns#1, faq-returns#3, returns-policy#3; relevant returns-policy#1
- **Transcript:** [transcripts/r51_e1.md](transcripts/r51_e1.md)

### r54 · epoch 1 · tags: outdated-trap

- **Scenario / input:** What is the return window for a cotton kurta?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='return window for cotton kurta'). Last reply: 'The return window for clothing items like a cotton kurta is within 30 days of delivery. If you need to return it after this period, a person on our team can review the case. Let me know if you want to proceed with a return or have any other questions.'
- **Explanation:** queries ['return window for cotton kurta']; returned wrong-item#2, non-returnable-items#3, damaged-items#3; relevant returns-policy#1
- **Transcript:** [transcripts/r54_e1.md](transcripts/r54_e1.md)

### r56 · epoch 1 · tags: other

- **Scenario / input:** If I return a Rs 12,000 smartwatch, do I get the money straight away?
- **Expected:** (none)
- **Actual:** DB changes: none. Trajectory: search_policy(query='refund limit'). Last reply: 'For a refund of Rs 12,000, which is above the Rs 5,000 approval limit, a person will need to review and approve it first. The refund will not be given straight away but will be processed after approval. If you want to proceed with the return, I can help you with that.'
- **Explanation:** queries ['refund limit']; returned damaged-items#2, refunds-policy#5, refunds-policy#1; relevant refunds-policy#4
- **Transcript:** [transcripts/r56_e1.md](transcripts/r56_e1.md)

