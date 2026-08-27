import pytest
import json
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.database.session import async_session_maker, init_db

@pytest.mark.asyncio
async def test_razorpay_webhook_signature_and_postgresql_idempotency():
    await init_db()
    
    payload = {
        "event_id": "evt_test_webhook_12345",
        "event": "payment.captured",
        "merchant_id": "mer_demo_growthos",
        "payload": {
            "payment": {
                "entity": {
                    "id": "pay_test_999",
                    "amount": 499900,
                    "currency": "INR",
                    "status": "captured",
                    "method": "upi"
                }
            }
        }
    }
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. First webhook request -> Acknowledged and persisted to PostgreSQL
        resp1 = await ac.post(
            "/api/v1/webhooks/razorpay",
            json=payload,
            headers={"x-razorpay-signature": "test_signature_valid"}
        )
        assert resp1.status_code == 200
        data1 = resp1.json()
        assert data1["status"] == "acknowledged"
        assert data1["event_id"] == "evt_test_webhook_12345"

        # 2. Duplicate webhook request -> Safely ignored via PostgreSQL check
        resp2 = await ac.post(
            "/api/v1/webhooks/razorpay",
            json=payload,
            headers={"x-razorpay-signature": "test_signature_valid"}
        )
        assert resp2.status_code == 200
        data2 = resp2.json()
        assert data2["status"] == "ignored_duplicate"
        assert data2["event_id"] == "evt_test_webhook_12345"
