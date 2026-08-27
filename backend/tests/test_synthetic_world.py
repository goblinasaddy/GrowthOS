import pytest
from app.synthetic.simulator import SyntheticWorld
from app.synthetic.ground_truth import GROUND_TRUTH_PATTERNS
from app.database.session import async_session_maker, init_db
from app.synthetic.seeder import seed_synthetic_merchant, DEMO_MERCHANT_ID
from sqlalchemy import select, func
from app.database.models import Session, Order, Payment

def test_synthetic_world_behavioral_simulator():
    simulator = SyntheticWorld(seed=42)
    
    # 1. Test Payment Optimization VARIANT vs CONTROL for target segment
    control_outcome = simulator.simulate_customer_interaction(
        customer_id="cust_001",
        segment="mobile_returning_high_value",
        cart_value=5500.0,
        experiment_type="payment_optimization",
        variant_assigned="CONTROL"
    )
    
    variant_outcome = simulator.simulate_customer_interaction(
        customer_id="cust_001",
        segment="mobile_returning_high_value",
        cart_value=5500.0,
        experiment_type="payment_optimization",
        variant_assigned="VARIANT"
    )
    
    assert variant_outcome.payment_method == "upi"
    assert control_outcome.variant_assigned == "CONTROL"
    assert variant_outcome.variant_assigned == "VARIANT"

def test_discount_optimization_ground_truth_margin_erosion():
    simulator = SyntheticWorld(seed=42)
    
    # 10% discount -> positive incremental profit
    safe_outcome = simulator.simulate_customer_interaction(
        customer_id="cust_002",
        segment="cart_abandoner_high_intent",
        cart_value=4000.0,
        experiment_type="discount_optimization",
        variant_assigned="VARIANT",
        variant_config={"discount_percent": 10.0}
    )
    
    # 25% discount -> negative margin erosion
    unsafe_outcome = simulator.simulate_customer_interaction(
        customer_id="cust_003",
        segment="cart_abandoner_high_intent",
        cart_value=4000.0,
        experiment_type="discount_optimization",
        variant_assigned="VARIANT",
        variant_config={"discount_percent": 25.0}
    )
    
    assert safe_outcome.discount_amount == 400.0
    assert unsafe_outcome.discount_amount == 1000.0

@pytest.mark.asyncio
async def test_database_seeder():
    await init_db()
    async with async_session_maker() as db:
        merchant_id = await seed_synthetic_merchant(db, scale="small")
        assert merchant_id == DEMO_MERCHANT_ID
        
        # Verify counts
        sessions_count = await db.scalar(select(func.count(Session.session_id)).where(Session.merchant_id == DEMO_MERCHANT_ID))
        orders_count = await db.scalar(select(func.count(Order.order_id)).where(Order.merchant_id == DEMO_MERCHANT_ID))
        payments_count = await db.scalar(select(func.count(Payment.payment_id)).where(Payment.merchant_id == DEMO_MERCHANT_ID))
        
        assert sessions_count > 0
        assert orders_count > 0
        assert payments_count > 0
