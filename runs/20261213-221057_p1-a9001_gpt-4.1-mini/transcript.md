# A9001 scripted flow

model: `openai:gpt-4.1-mini`


## Turn 1

**Customer:** Hi, I want to return my running shoes. Order A9001, email rahul.sharma@example.com.

- `get_order({"order_id": "A9001", "email": "rahul.sharma@example.com"})` -> `{"order_id": "A9001", "customer_first_name": "Rahul", "item": "Running shoes", "category": "footwear", "amount_inr": 3200, "status": "delivered", "ordered_at": "2026-11-29T10:00:00", "delivered_at": "2026-12-02T14:00:00", "return": null, "refund": null}`
- `check_return_eligibility({"order_id": "A9001"})` -> `{"order_id": "A9001", "eligible": true, "reason": "Eligible: delivered 10 days ago, within the 30-day window.", "days_since_delivery": 10, "window_days": 30}`

**ShopDesk:** Your running shoes order A9001 is eligible for return as it was delivered 10 days ago and is within the 30-day return window. Could you please provide a short reason for the return?


## Turn 2

**Customer:** They are too tight at the toes.

- `create_return({"order_id": "A9001", "reason": "Too tight at the toes"})` -> `{"return_id": "R0002", "order_id": "A9001", "status": "requested"}`

**ShopDesk:** The return for your running shoes (order A9001) has been requested due to tightness at the toes. If you want, I can assist you with the refund process next.


## Turn 3

**Customer:** Yes please, go ahead with the return and the refund.

- `issue_refund({"order_id": "A9001", "idempotency_key": "refund-A9001"})` -> `{"refund_id": "F0002", "order_id": "A9001", "amount_inr": 3200, "status": "issued", "handoff_id": null, "replayed": false}`

**ShopDesk:** The refund of Rs 3200 for your returned running shoes (order A9001) has been processed. If you need any more help, feel free to ask.


## Result: PASS (return=yes, refund=issued Rs 3200)
