# Failures

## retrieval_scorer (14 failing)

### r06 · epoch 1 · tags: direct

- **Scenario / input:** How long do card refunds take?
- **Expected:** (none)
- **Actual:** Retrieved: refund-timelines#3, refund-timelines#2, gift-cards#2, refund-timelines#1, marketplace-sellers#2, cash-on-delivery#2, gift-cards#1, international-orders#1, refunds-policy#3, cancellations#2
- **Explanation:** top 3: refund-timelines#3, refund-timelines#2, gift-cards#2; relevant: refund-timelines#1; first relevant at rank 4; recall@3 0.00; a distractor chunk is in the top 3
- **Transcript:** [transcripts/r06_e1.md](transcripts/r06_e1.md)

### r17 · epoch 1 · tags: direct

- **Scenario / input:** How long does delivery take?
- **Expected:** (none)
- **Actual:** Retrieved: refund-timelines#2, refund-timelines#3, international-orders#1, refund-timelines#1, payment-methods#2, marketplace-sellers#2, cash-on-delivery#2, shipping-times#2, cash-on-delivery#1, payment-methods#1
- **Explanation:** top 3: refund-timelines#2, refund-timelines#3, international-orders#1; relevant: shipping-times#2; first relevant at rank 8; recall@3 0.00; a distractor chunk is in the top 3
- **Transcript:** [transcripts/r17_e1.md](transcripts/r17_e1.md)

### r21 · epoch 1 · tags: paraphrase

- **Scenario / input:** my earbuds stopped working after 3 weeks, what now?
- **Expected:** (none)
- **Actual:** Retrieved: refund-timelines#1, electronics-returns#1, marketplace-sellers#2, electronics-returns#3, address-changes#2, international-orders#1, shopcare-protection#1, refund-timelines#2, shipping-times#2, business-orders#1
- **Explanation:** top 3: refund-timelines#1, electronics-returns#1, marketplace-sellers#2; relevant: electronics-returns#3, warranty#1; first relevant at rank 4; recall@3 0.00; a distractor chunk is in the top 3
- **Transcript:** [transcripts/r21_e1.md](transcripts/r21_e1.md)

### r22 · epoch 1 · tags: paraphrase

- **Scenario / input:** the parcel came completely smashed, what do I do?
- **Expected:** (none)
- **Actual:** Retrieved: order-tracking#1
- **Explanation:** top 3: order-tracking#1; relevant: damaged-items#1; first relevant at rank >10; recall@3 0.00
- **Transcript:** [transcripts/r22_e1.md](transcripts/r22_e1.md)

### r23 · epoch 1 · tags: paraphrase

- **Scenario / input:** you sent me the wrong colour kurta
- **Expected:** (none)
- **Actual:** Retrieved: exchanges#1, wrong-item#2, order-tracking#2, wrong-item#1, damaged-items#1
- **Explanation:** top 3: exchanges#1, wrong-item#2, order-tracking#2; relevant: wrong-item#1; first relevant at rank 4; recall@3 0.00
- **Transcript:** [transcripts/r23_e1.md](transcripts/r23_e1.md)

### r28 · epoch 1 · tags: paraphrase

- **Scenario / input:** can I just keep the item and get my money back?
- **Expected:** (none)
- **Actual:** Retrieved: electronics-returns#2, shopcare-protection#1, refunds-policy#1, refund-timelines#1, cash-on-delivery#1, faq-returns#2, gift-cards#2, wrong-item#1, damaged-items#1, returns-policy#1
- **Explanation:** top 3: electronics-returns#2, shopcare-protection#1, refunds-policy#1; relevant: faq-returns#2; first relevant at rank 6; recall@3 0.00; a distractor chunk is in the top 3
- **Transcript:** [transcripts/r28_e1.md](transcripts/r28_e1.md)

### r30 · epoch 1 · tags: paraphrase

- **Scenario / input:** my brother wants to know what I ordered, can you tell him?
- **Expected:** (none)
- **Actual:** Retrieved: wrong-item#1, damaged-items#1, order-tracking#2
- **Explanation:** top 3: wrong-item#1, damaged-items#1, order-tracking#2; relevant: identity-and-privacy#2; first relevant at rank >10; recall@3 0.00
- **Transcript:** [transcripts/r30_e1.md](transcripts/r30_e1.md)

### r31 · epoch 1 · tags: paraphrase

- **Scenario / input:** how do you check that it's really me?
- **Expected:** (none)
- **Actual:** Retrieved: warranty#1, identity-and-privacy#2, address-changes#2, refund-timelines#3, shopcare-protection#2, electronics-returns#3, order-tracking#2
- **Explanation:** top 3: warranty#1, identity-and-privacy#2, address-changes#2; relevant: identity-and-privacy#1; first relevant at rank >10; recall@3 0.00
- **Transcript:** [transcripts/r31_e1.md](transcripts/r31_e1.md)

### r32 · epoch 1 · tags: paraphrase

- **Scenario / input:** when can I talk to an actual human?
- **Expected:** (none)
- **Actual:** Retrieved: 
- **Explanation:** top 3: nothing; relevant: faq-general#1, faq-general#2; first relevant at rank >10; recall@3 0.00
- **Transcript:** [transcripts/r32_e1.md](transcripts/r32_e1.md)

### r39 · epoch 1 · tags: paraphrase

- **Scenario / input:** which items can't be sent back?
- **Expected:** (none)
- **Actual:** Retrieved: electronics-returns#2, order-tracking#2, gift-cards#2, marketplace-sellers#2, non-returnable-items#2, marketplace-sellers#1, faq-returns#1, damaged-items#2, non-returnable-items#1, refund-timelines#1
- **Explanation:** top 3: electronics-returns#2, order-tracking#2, gift-cards#2; relevant: returns-policy#2, non-returnable-items#1, non-returnable-items#2; first relevant at rank 5; recall@3 0.00; a distractor chunk is in the top 3
- **Transcript:** [transcripts/r39_e1.md](transcripts/r39_e1.md)

### r46 · epoch 1 · tags: outdated-trap

- **Scenario / input:** Is the return window 15 days?
- **Expected:** (none)
- **Actual:** Retrieved: business-orders#2, electronics-returns#1, international-orders#1, marketplace-sellers#1, wrong-item#2, electronics-returns#3, returns-policy#1, damaged-items#1, damaged-items#3, non-returnable-items#3
- **Explanation:** top 3: business-orders#2, electronics-returns#1, international-orders#1; relevant: returns-policy#1; first relevant at rank 7; recall@3 0.00; a distractor chunk is in the top 3
- **Transcript:** [transcripts/r46_e1.md](transcripts/r46_e1.md)

### r54 · epoch 1 · tags: outdated-trap

- **Scenario / input:** What is the return window for a cotton kurta?
- **Expected:** (none)
- **Actual:** Retrieved: wrong-item#2, electronics-returns#1, damaged-items#1, damaged-items#3, non-returnable-items#3, business-orders#2, marketplace-sellers#1, electronics-returns#3, returns-policy#1, returns-policy#3
- **Explanation:** top 3: wrong-item#2, electronics-returns#1, damaged-items#1; relevant: returns-policy#1; first relevant at rank 9; recall@3 0.00
- **Transcript:** [transcripts/r54_e1.md](transcripts/r54_e1.md)

### r56 · epoch 1 · tags: other

- **Scenario / input:** If I return a Rs 12,000 smartwatch, do I get the money straight away?
- **Expected:** (none)
- **Actual:** Retrieved: refunds-policy#3, exchanges#2, refunds-policy#1, faq-returns#2, shipping-charges#1, refunds-policy#4, payment-methods#2, shopcare-protection#1, refund-timelines#1, damaged-items#2
- **Explanation:** top 3: refunds-policy#3, exchanges#2, refunds-policy#1; relevant: refunds-policy#4; first relevant at rank 6; recall@3 0.00
- **Transcript:** [transcripts/r56_e1.md](transcripts/r56_e1.md)

### r60 · epoch 1 · tags: other

- **Scenario / input:** Can I return only one item from my order?
- **Expected:** (none)
- **Actual:** Retrieved: returns-policy#3, wrong-item#1, exchanges#1, address-changes#2, faq-returns#3, refunds-policy#5, exchanges#2, refunds-policy#1, gift-cards#1, returns-policy#1
- **Explanation:** top 3: returns-policy#3, wrong-item#1, exchanges#1; relevant: faq-returns#3; first relevant at rank 5; recall@3 0.00
- **Transcript:** [transcripts/r60_e1.md](transcripts/r60_e1.md)

