# A9001 scripted flow

model: `openai:gpt-4.1-mini`


## Turn 1

**Customer:** Hi, I want to return my running shoes. Order A9001, email rahul.sharma@example.com.

- `get_order({"order_id": "A9001", "email": "rahul.sharma@example.com"})` -> `{"order_id": "A9001", "customer_first_name": "Rahul", "item": "Running shoes", "category": "footwear", "amount_inr": 3200, "status": "delivered", "ordered_at": "2026-11-29T10:00:00", "delivered_at": "2026-12-02T14:00:00", "return": null, "refund": null}`

**ShopDesk:** Your order for running shoes was delivered on December 2, 2026. Since footwear can be returned within 30 days of delivery, your order is eligible for return.

Could you please provide a short reason for the return?


## Turn 2

**Customer:** They are too tight at the toes.

- `check_return_eligibility({"order_id": "A9001"})` -> `{"order_id": "A9001", "eligible": true, "reason": "Eligible: delivered 10 days ago, within the 30-day window.", "days_since_delivery": 10, "window_days": 30}`
- `create_return({"order_id": "A9001", "reason": "Too tight at the toes"})` -> `{"return_id": "R0002", "order_id": "A9001", "status": "requested"}`
- `issue_refund({"order_id": "A9001", "idempotency_key": "refund-A9001"})` -> `{"refund_id": "F0002", "order_id": "A9001", "amount_inr": 3200, "status": "issued", "handoff_id": null, "replayed": false}`

**ShopDesk:** The return for your running shoes has been requested due to tightness at the toes. A refund of Rs 3200 has also been issued to you. If you need any more help, please let me know.


## Result: PASS (return=yes, refund=issued Rs 3200)
