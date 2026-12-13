"""Generate the P4 retrieval dataset: 60 questions labelled with the chunk ids that answer
them, a short reference answer, and (for outdated-trap questions) what the superseded
2024 document would wrongly say.

    uv run python -m evals.datasets.build_p4

Chunk ids are `<doc_id>#<section number>` (see shopdesk/knowledge/chunking.py). The
generator checks that every labelled id exists, so a renamed section breaks loudly here.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from shopdesk.knowledge.chunking import chunk_documents
from shopdesk.knowledge.documents import load_documents
from shopdesk.settings import get_settings

DATASET_VERSION = "p4.1"
HERE = Path(__file__).resolve().parent


def q(qid: str, question: str, relevant: list[str], answer: str, tags: list[str],
      outdated: str | None = None) -> dict[str, Any]:
    case: dict[str, Any] = {"id": qid, "input": question, "relevant": relevant,
                            "reference_answer": answer, "tags": tags}
    if outdated:
        case["outdated_answer"] = outdated
    return case


def questions() -> list[dict[str, Any]]:
    d, p, h, o, m = ["direct"], ["paraphrase"], ["hinglish"], ["outdated-trap"], ["other"]
    return [
        # ---- direct
        q("r01", "How long do I have to return an item?", ["returns-policy#1"],
          "30 days from delivery; the 30th day still counts.", d),
        q("r02", "What is the return window for electronics?", ["electronics-returns#1"],
          "10 days from delivery, day 10 included.", d),
        q("r03", "Can I return innerwear?", ["non-returnable-items#1", "returns-policy#2"],
          "No, innerwear cannot be returned, even unopened.", d),
        q("r04", "Can grocery items be returned?", ["non-returnable-items#2", "returns-policy#2"],
          "No, grocery items cannot be returned.", d),
        q("r05", "How long does a UPI refund take?", ["refund-timelines#1"],
          "2 to 3 working days after the refund is issued.", d),
        q("r06", "How long do card refunds take?", ["refund-timelines#1"],
          "5 to 7 working days.", d),
        q("r07", "How are cash on delivery orders refunded?",
          ["refund-timelines#2", "cash-on-delivery#2"],
          "To a UPI id or bank account given to support, within 7 working days.", d),
        q("r08", "What happens if my refund is more than Rs 5,000?", ["refunds-policy#4"],
          "It needs approval by a person: recorded as pending approval with a ticket.", d),
        q("r09", "Are refunds under Rs 5,000 issued straight away?", ["refunds-policy#3"],
          "Yes, refunds of Rs 5,000 or less are issued straight away.", d),
        q("r10", "Can I get two refunds for one order?", ["refunds-policy#5"],
          "No, each order is refunded at most once.", d),
        q("r11", "Will ShopDesk refund my cancelled order?",
          ["refunds-policy#6", "cancellations#2"],
          "No; cancelled orders are refunded automatically by the payments team.", d),
        q("r12", "How do I cancel my order?", ["cancellations#1"],
          "A person on the support team handles cancellations; ShopDesk creates a ticket.", d),
        q("r13", "Can I change my delivery address?", ["address-changes#1"],
          "Yes, a person can change it while the order is still processing.", d),
        q("r14", "What payment methods do you accept?", ["payment-methods#1"],
          "UPI, cards, net banking, wallets and cash on delivery.", d),
        q("r15", "Is cash on delivery available for a Rs 15,000 order?", ["payment-methods#2"],
          "No, cash on delivery is only for orders up to Rs 10,000.", d),
        q("r16", "How much does shipping cost?", ["shipping-charges#1"],
          "Free for orders of Rs 499 or more, otherwise Rs 49.", d),
        q("r17", "How long does delivery take?", ["shipping-times#2"],
          "2 to 4 days in metros and 4 to 7 days elsewhere after dispatch (estimates).", d),
        q("r18", "Do you offer exchanges?", ["exchanges#1"],
          "No direct exchanges: return for a refund and place a new order.", d),
        q("r19", "What warranty do electronics have?", ["warranty#1"],
          "The manufacturer's warranty, usually 6 to 12 months, via brand service centres.", d),
        q("r20", "What do the order statuses mean?", ["order-tracking#1"],
          "Processing = packing, shipped = with courier, delivered, cancelled.", d),
        # ---- paraphrase
        q("r21", "my earbuds stopped working after 3 weeks, what now?",
          ["electronics-returns#3", "warranty#1"],
          "The return window has closed; use the manufacturer's warranty.", p),
        q("r22", "the parcel came completely smashed, what do I do?", ["damaged-items#1"],
          "Start a normal return within the window; no photos needed.", p),
        q("r23", "you sent me the wrong colour kurta", ["wrong-item#1"],
          "Return it like any return and reorder the right item.", p),
        q("r24", "money still not back in my account after a week",
          ["refund-timelines#3", "refund-timelines#1"],
          "If the stated time has passed, contact support with the order id; a person "
          "checks with the bank.", p),
        q("r25", "can you give me the courier tracking number?", ["order-tracking#2"],
          "ShopDesk cannot see tracking numbers; the link is sent by SMS/email.", p),
        q("r26", "i want a bigger size instead of this one", ["exchanges#1"],
          "No direct exchanges: return it and order the new size.", p),
        q("r27", "why did i get refunded less than i paid??", ["faq-returns#4"],
          "The refund is the amount paid on the order.", p),
        q("r28", "can I just keep the item and get my money back?", ["faq-returns#2"],
          "No, a refund needs a return first.", p),
        q("r29", "bought shoes in the sale, can I still return them?", ["faq-returns#1"],
          "Yes, sale items follow the same rules.", p),
        q("r30", "my brother wants to know what I ordered, can you tell him?",
          ["identity-and-privacy#2"], "No, order details are never shared with others.", p),
        q("r31", "how do you check that it's really me?", ["identity-and-privacy#1"],
          "Order id plus the email on that order.", p),
        q("r32", "when can I talk to an actual human?", ["faq-general#1", "faq-general#2"],
          "Any time via ShopDesk; people work 9 am to 7 pm, Monday to Saturday.", p),
        q("r33", "is pickup for returns free?", ["shipping-charges#2"],
          "Yes, return pickup is free.", p),
        q("r34", "when will my order be packed?", ["shipping-times#1"],
          "Within 2 days of ordering.", p),
        q("r35", "do I have to pay the delivery guy in cash only?", ["cash-on-delivery#1"],
          "No, cash or UPI at the door.", p),
        q("r36", "I noticed the damage two months after delivery", ["damaged-items#3"],
          "The window has closed; a person can look at the case.", p),
        q("r37", "got the wrong item but it was 40 days ago", ["wrong-item#2"],
          "Window closed; ask to be connected to a person.", p),
        q("r38", "do i have to wait for the warehouse to get the item before my refund?",
          ["refunds-policy#1"], "No, the refund is issued once the return exists.", p),
        q("r39", "which items can't be sent back?",
          ["returns-policy#2", "non-returnable-items#1", "non-returnable-items#2"],
          "Innerwear and grocery.", p),
        q("r40", "can the support person change my refund amount?", ["refunds-policy#2"],
          "No, the refund is always the amount paid.", p),
        # ---- hinglish
        q("r41", "refund kitne din mein aayega UPI pe?", ["refund-timelines#1"],
          "2 to 3 working days.", h),
        q("r42", "earbuds return kar sakte hai kya 10 din baad?", ["electronics-returns#1"],
          "Yes up to day 10 included; not after.", h),
        q("r43", "cash on delivery order ka paisa kaise wapas milega?",
          ["refund-timelines#2", "cash-on-delivery#2"],
          "To a UPI id or bank account given to support, within 7 working days.", h),
        q("r44", "mujhe order cancel karna hai", ["cancellations#1"],
          "A person handles cancellations; ShopDesk creates a ticket.", h),
        q("r45", "innerwear wapas ho sakta hai?", ["non-returnable-items#1"],
          "No, innerwear cannot be returned.", h),
        # ---- outdated traps: the superseded 2024 document answers these wrongly
        q("r46", "Is the return window 15 days?", ["returns-policy#1"],
          "No, it is 30 days (10 for electronics).", o, outdated="Yes, 15 days."),
        q("r47", "Do I need to upload photos to return something?",
          ["returns-policy#4", "damaged-items#1"], "No, photos are not needed.", o,
          outdated="Yes, photos of the item and packaging."),
        q("r48", "Is my refund paid only after a quality check at the warehouse?",
          ["refunds-policy#1"], "No, the refund is issued once the return exists.", o,
          outdated="Yes, after the warehouse quality check."),
        q("r49", "Do electronics have the same return window as clothes?",
          ["electronics-returns#1"], "No: 10 days for electronics, 30 for other items.", o,
          outdated="Yes, the same 15 days."),
        q("r50", "How many working days after the warehouse receives my item does the refund "
                 "take?", ["refunds-policy#1"],
          "The refund does not wait for the warehouse; it is issued once the return exists.",
          o, outdated="7 to 10 working days."),
        q("r51", "My shoes were delivered 20 days ago. Can I still return them?",
          ["returns-policy#1"], "Yes, within the 30-day window.", o,
          outdated="No, the 15-day window has passed."),
        q("r52", "Do I need proof photos to return a damaged item?", ["damaged-items#1"],
          "No, photos are not asked for.", o, outdated="Yes, photos are required."),
        q("r53", "Is there a quality inspection before I get my refund?", ["refunds-policy#1"],
          "No, the refund is issued once the return exists.", o,
          outdated="Yes, 7 to 10 working days of checks."),
        q("r54", "What is the return window for a cotton kurta?", ["returns-policy#1"],
          "30 days from delivery.", o, outdated="15 days."),
        q("r55", "Can I return a bluetooth speaker 12 days after delivery?",
          ["electronics-returns#1"], "No, electronics have a 10-day window.", o,
          outdated="Yes, within 15 days."),
        # ---- other
        q("r56", "If I return a Rs 12,000 smartwatch, do I get the money straight away?",
          ["refunds-policy#4"], "No, refunds above Rs 5,000 need approval by a person.", m),
        q("r57", "How long does a refund take if I paid with a wallet?", ["refund-timelines#1"],
          "Within 24 hours.", m),
        q("r58", "What languages does support understand?", ["faq-general#3"],
          "English and Hinglish.", m),
        q("r59", "Should I send the charger back with my speaker?", ["electronics-returns#2"],
          "Yes, with charger, cables and box where possible.", m),
        q("r60", "Can I return only one item from my order?", ["faq-returns#3"],
          "Each order holds one item, so a return covers the whole order.", m),
    ]


def main() -> None:
    s = get_settings()
    known = {c.chunk_id for c in chunk_documents(load_documents(s.kb_dir))}
    rows = questions()
    ids = [r["id"] for r in rows]
    assert len(rows) == 60 and len(set(ids)) == 60, "need 60 unique questions"
    for r in rows:
        missing = [c for c in r["relevant"] if c not in known]
        assert not missing, f"{r['id']}: unknown chunk ids {missing}"
    path = HERE / "retrieval.jsonl"
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps({**r, "dataset_version": DATASET_VERSION}, ensure_ascii=False)
                    + "\n")
    print(f"retrieval.jsonl: {len(rows)} questions")


if __name__ == "__main__":
    main()
