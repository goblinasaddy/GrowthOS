import pytest
import pydantic
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.database.session import engine, async_session_maker, init_db
from app.database.models import Base
from app.synthetic.seeder import seed_synthetic_merchant, DEMO_MERCHANT_ID
from app.opportunities.engine import OpportunityEngine
from app.firewall.service import AgentFirewall
from app.experiments.assignment import assign_customer_to_experiment
from app.experiments.evaluation import StatisticalEvaluator
from app.schemas.experiment import ExperimentProposal

async def reset_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

# Deterministic Test Case 1: UPI Optimization Signal
@pytest.mark.asyncio
async def test_case_1_upi_optimization_signal():
    await reset_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        engine_inst = OpportunityEngine()
        opps = await engine_inst.discover_and_rank_opportunities(db, DEMO_MERCHANT_ID)
        
        types = [o.type for o in opps]
        assert "payment_optimization" in types

# Deterministic Test Case 2: 25% Unsafe Discount Firewall Block
@pytest.mark.asyncio
async def test_case_2_unsafe_discount_firewall_block():
    await reset_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        unsafe_prop = ExperimentProposal(
            merchant_id=DEMO_MERCHANT_ID,
            name="Unsafe 25% Discount Proposal",
            type="discount_optimization",
            target_segment_id="cart_abandoner_high_intent",
            hypothesis="25% discount",
            control_definition={"discount_percent": 0.0},
            variant_definition={"discount_percent": 25.0},
            traffic_percentage=20.0,
            duration_days=7
        )
        
        res = await AgentFirewall.evaluate_proposal(db, DEMO_MERCHANT_ID, unsafe_prop)
        assert res.decision == "BLOCK"
        failed_rules = [r.rule for r in res.rules_evaluated if not r.passed]
        assert "MAX_DISCOUNT" in failed_rules

# Deterministic Test Case 3: Insufficient Sample Size Inconclusive
def test_case_3_insufficient_sample_size_inconclusive():
    res = StatisticalEvaluator.evaluate_experiment_results(
        experiment_id="exp_small_sample",
        control_conversions=2,
        control_sample_size=5,
        variant_conversions=3,
        variant_sample_size=5
    )
    assert res["is_statistically_significant"] is False
    assert "INCONCLUSIVE" in res["summary"]

# Deterministic Test Case 4: Duplicate Webhook PostgreSQL Idempotency
@pytest.mark.asyncio
async def test_case_4_duplicate_webhook_postgres_idempotency():
    await reset_db()
    payload = {
        "event_id": "evt_duplicate_test_100",
        "event": "payment.captured",
        "merchant_id": DEMO_MERCHANT_ID,
        "payload": {}
    }
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        r1 = await ac.post("/api/v1/webhooks/razorpay", json=payload, headers={"x-razorpay-signature": "test_signature_valid"})
        assert r1.status_code == 200
        assert r1.json()["status"] == "acknowledged"
        
        r2 = await ac.post("/api/v1/webhooks/razorpay", json=payload, headers={"x-razorpay-signature": "test_signature_valid"})
        assert r2.status_code == 200
        assert r2.json()["status"] == "ignored_duplicate"

# Deterministic Test Case 5: Firewall Fail-Closed When Policy Missing
@pytest.mark.asyncio
async def test_case_5_firewall_fail_closed_missing_policy():
    await reset_db()
    async with async_session_maker() as db:
        prop = ExperimentProposal(
            merchant_id="mer_unknown_nonexistent",
            name="Orphan Proposal",
            type="payment_optimization",
            target_segment_id="unknown",
            hypothesis="Unknown",
            control_definition={},
            variant_definition={},
            traffic_percentage=20.0,
            duration_days=7
        )
        res = await AgentFirewall.evaluate_proposal(db, "mer_unknown_nonexistent", prop)
        assert res.decision == "BLOCK"

# Deterministic Test Case 6: Invalid LLM Schema Output Rejection
def test_case_6_invalid_llm_schema_rejection():
    invalid_proposal_json = {"traffic_percentage": "invalid_number_string_abc"}
    with pytest.raises(pydantic.ValidationError):
        ExperimentProposal.model_validate(invalid_proposal_json)

# Deterministic Test Case 7: Deterministic Assignment Repeated Stability
def test_case_7_deterministic_assignment_stability():
    results = [assign_customer_to_experiment("exp_stable_99", "cust_123", traffic_percentage=20.0) for _ in range(50)]
    assert len(set(results)) == 1 # 100% same assignment outcome every time!
