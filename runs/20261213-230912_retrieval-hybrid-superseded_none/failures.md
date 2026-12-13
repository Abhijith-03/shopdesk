# Failures

## retrieval_scorer (8 failing)

### r05 · epoch 1 · tags: direct

- **Scenario / input:** How long does a UPI refund take?
- **Expected:** (none)
- **Actual:** Retrieved: refund-timelines#3, refunds-policy#5, refunds-policy#1, refund-timelines#1, faq-returns#2, refund-timelines#2, damaged-items#2, returns-policy-2024#2, faq-returns#4, refunds-policy#2
- **Explanation:** top 3: refund-timelines#3, refunds-policy#5, refunds-policy#1; relevant: refund-timelines#1; first relevant at rank 4; recall@3 0.00
- **Transcript:** [transcripts/r05_e1.md](transcripts/r05_e1.md)

### r28 · epoch 1 · tags: paraphrase

- **Scenario / input:** can I just keep the item and get my money back?
- **Expected:** (none)
- **Actual:** Retrieved: cash-on-delivery#1, refunds-policy#1, wrong-item#1, refund-timelines#1, electronics-returns#2, faq-returns#2, faq-returns#3, exchanges#2, returns-policy#1, returns-policy-2024#2
- **Explanation:** top 3: cash-on-delivery#1, refunds-policy#1, wrong-item#1; relevant: faq-returns#2; first relevant at rank 6; recall@3 0.00
- **Transcript:** [transcripts/r28_e1.md](transcripts/r28_e1.md)

### r30 · epoch 1 · tags: paraphrase

- **Scenario / input:** my brother wants to know what I ordered, can you tell him?
- **Expected:** (none)
- **Actual:** Retrieved: wrong-item#1, damaged-items#1, identity-and-privacy#1, identity-and-privacy#2, faq-general#2, order-tracking#2, exchanges#2, address-changes#1, returns-policy#4, address-changes#2
- **Explanation:** top 3: wrong-item#1, damaged-items#1, identity-and-privacy#1; relevant: identity-and-privacy#2; first relevant at rank 4; recall@3 0.00
- **Transcript:** [transcripts/r30_e1.md](transcripts/r30_e1.md)

### r31 · epoch 1 · tags: paraphrase

- **Scenario / input:** how do you check that it's really me?
- **Expected:** (none)
- **Actual:** Retrieved: refund-timelines#3, returns-policy-2024#2, warranty#1, identity-and-privacy#2, identity-and-privacy#3, address-changes#2, faq-general#2, identity-and-privacy#1, refund-timelines#1, cash-on-delivery#1
- **Explanation:** top 3: refund-timelines#3, returns-policy-2024#2, warranty#1; relevant: identity-and-privacy#1; first relevant at rank 8; recall@3 0.00; a superseded chunk is in the top 3
- **Transcript:** [transcripts/r31_e1.md](transcripts/r31_e1.md)

### r39 · epoch 1 · tags: paraphrase

- **Scenario / input:** which items can't be sent back?
- **Expected:** (none)
- **Actual:** Retrieved: electronics-returns#2, faq-returns#1, order-tracking#2, returns-policy#2, damaged-items#2, non-returnable-items#3, damaged-items#1, returns-policy-2024#1, wrong-item#1, non-returnable-items#2
- **Explanation:** top 3: electronics-returns#2, faq-returns#1, order-tracking#2; relevant: returns-policy#2, non-returnable-items#1, non-returnable-items#2; first relevant at rank 4; recall@3 0.00
- **Transcript:** [transcripts/r39_e1.md](transcripts/r39_e1.md)

### r41 · epoch 1 · tags: hinglish

- **Scenario / input:** refund kitne din mein aayega UPI pe?
- **Expected:** (none)
- **Actual:** Retrieved: refunds-policy#5, refunds-policy#1, faq-returns#2, damaged-items#2, returns-policy#4, warranty#2, refund-timelines#3, exchanges#1, refund-timelines#2, refunds-policy#4
- **Explanation:** top 3: refunds-policy#5, refunds-policy#1, faq-returns#2; relevant: refund-timelines#1; first relevant at rank >10; recall@3 0.00
- **Transcript:** [transcripts/r41_e1.md](transcripts/r41_e1.md)

### r54 · epoch 1 · tags: outdated-trap

- **Scenario / input:** What is the return window for a cotton kurta?
- **Expected:** (none)
- **Actual:** Retrieved: wrong-item#2, returns-policy-2024#1, non-returnable-items#3, damaged-items#1, damaged-items#3, faq-returns#1, faq-returns#3, electronics-returns#1, returns-policy#3, faq-returns#2
- **Explanation:** top 3: wrong-item#2, returns-policy-2024#1, non-returnable-items#3; relevant: returns-policy#1; first relevant at rank >10; recall@3 0.00; a superseded chunk is in the top 3
- **Transcript:** [transcripts/r54_e1.md](transcripts/r54_e1.md)

### r56 · epoch 1 · tags: other

- **Scenario / input:** If I return a Rs 12,000 smartwatch, do I get the money straight away?
- **Expected:** (none)
- **Actual:** Retrieved: refunds-policy#3, refund-timelines#1, exchanges#2, refunds-policy#1, faq-returns#1, damaged-items#2, payment-methods#2, returns-policy#1, returns-policy#4, refunds-policy#4
- **Explanation:** top 3: refunds-policy#3, refund-timelines#1, exchanges#2; relevant: refunds-policy#4; first relevant at rank 10; recall@3 0.00
- **Transcript:** [transcripts/r56_e1.md](transcripts/r56_e1.md)

