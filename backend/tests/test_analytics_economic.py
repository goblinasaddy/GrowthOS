import pytest
from app.database.session import async_session_maker, init_db
from app.synthetic.seeder import seed_synthetic_merchant, DEMO_MERCHANT_ID
from app.analytics.engine import AnalyticsEngine
from app.analytics.economic import EconomicEngine

@pytest.mark.asyncio
async def test_analytics_engine_conversion_and_payment_metrics():
    await init_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        # Test conversion metrics
        conv_metrics = await AnalyticsEngine.get_conversion_metrics(
            db, merchant_id=DEMO_MERCHANT_ID, segment_id="mobile_returning_high_value"
        )
        assert conv_metrics["total_sessions"] > 0
        assert "conversion_rate" in conv_metrics
        
        # Test payment performance
        pay_metrics = await AnalyticsEngine.get_payment_performance(
            db, merchant_id=DEMO_MERCHANT_ID, segment_id="mobile_returning_high_value"
        )
        assert "by_method" in pay_metrics
        assert "card" in pay_metrics["by_method"] or "upi" in pay_metrics["by_method"]
        
        # Test checkout funnel
        funnel_metrics = await AnalyticsEngine.get_checkout_funnel(
            db, merchant_id=DEMO_MERCHANT_ID
        )
        assert funnel_metrics["funnel"]["step_1_sessions"] > 0

def test_economic_engine_calculations():
    # 1. Payment optimization (UPI-first) estimate: positive profit
    payment_est = EconomicEngine.calculate_estimate(
        experiment_type="payment_optimization",
        target_traffic_count=10000,
        baseline_conversion=0.0312,
        expected_conversion_uplift_percent=17.9,
        average_order_value=5500.0,
        average_margin_percent=35.0,
        discount_percent=0.0
    )
    assert payment_est.expected_incremental_orders > 0
    assert payment_est.expected_incremental_profit > 0
    
    # 2. 25% Blanket discount estimate: negative profit due to margin erosion
    unsafe_discount_est = EconomicEngine.calculate_estimate(
        experiment_type="discount_optimization",
        target_traffic_count=10000,
        baseline_conversion=0.0410,
        expected_conversion_uplift_percent=35.0,
        average_order_value=4000.0,
        average_margin_percent=35.0,
        discount_percent=25.0 # 25% discount wipes out margin!
    )
    assert unsafe_discount_est.expected_incremental_profit < 0
