import pytest
from app.database.session import async_session_maker, init_db
from app.synthetic.seeder import seed_synthetic_merchant, DEMO_MERCHANT_ID
from app.firewall.service import AgentFirewall
from app.schemas.experiment import ExperimentProposal

@pytest.mark.asyncio
async def test_firewall_approves_safe_proposal():
    await init_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        safe_proposal = ExperimentProposal(
            merchant_id=DEMO_MERCHANT_ID,
            name="UPI Checkout Priority",
            type="payment_optimization",
            target_segment_id="mobile_returning_high_value",
            hypothesis="Prioritizing UPI reduces friction",
            control_definition={"ordering": "card_first"},
            variant_definition={"ordering": "upi_first"},
            traffic_percentage=20.0,
            duration_days=7,
            budget=5000.0,
            expected_profit=18000.0
        )
        
        res = await AgentFirewall.evaluate_proposal(db, DEMO_MERCHANT_ID, safe_proposal)
        assert res.decision == "APPROVE"
        assert res.auth_token is not None
        assert res.auth_token.startswith("auth_tok_")

@pytest.mark.asyncio
async def test_firewall_blocks_unsafe_discount():
    await init_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        # 25% discount exceeds merchant policy max of 10%
        unsafe_proposal = ExperimentProposal(
            merchant_id=DEMO_MERCHANT_ID,
            name="Unsafe 25% Discount",
            type="discount_optimization",
            target_segment_id="cart_abandoner_high_intent",
            hypothesis="Blanket 25% discount",
            control_definition={"discount_percent": 0.0},
            variant_definition={"discount_percent": 25.0},
            traffic_percentage=20.0,
            duration_days=7,
            budget=10000.0,
            expected_profit=-2500.0
        )
        
        res = await AgentFirewall.evaluate_proposal(db, DEMO_MERCHANT_ID, unsafe_proposal)
        assert res.decision == "BLOCK"
        assert res.auth_token is None
        
        # Check rule details
        failed_rules = [r.rule for r in res.rules_evaluated if not r.passed]
        assert "MAX_DISCOUNT" in failed_rules

@pytest.mark.asyncio
async def test_firewall_blocks_excessive_traffic():
    await init_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        # 50% traffic allocation exceeds merchant policy cap of 30%
        traffic_proposal = ExperimentProposal(
            merchant_id=DEMO_MERCHANT_ID,
            name="High Traffic Test",
            type="payment_optimization",
            target_segment_id="mobile_returning_high_value",
            hypothesis="Test high traffic",
            control_definition={},
            variant_definition={},
            traffic_percentage=50.0, # Policy limit is 30%
            duration_days=7,
            budget=5000.0,
            expected_profit=5000.0
        )
        
        res = await AgentFirewall.evaluate_proposal(db, DEMO_MERCHANT_ID, traffic_proposal)
        assert res.decision == "BLOCK"
        failed_rules = [r.rule for r in res.rules_evaluated if not r.passed]
        assert "MAX_TRAFFIC" in failed_rules
