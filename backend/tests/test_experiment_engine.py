import pytest
from app.experiments.assignment import assign_customer_to_experiment
from app.experiments.evaluation import StatisticalEvaluator
from app.database.session import async_session_maker, init_db
from app.synthetic.seeder import seed_synthetic_merchant, DEMO_MERCHANT_ID
from app.firewall.service import AgentFirewall
from app.experiments.engine import ExperimentEngine
from app.schemas.experiment import ExperimentProposal

def test_deterministic_assignment_stability():
    exp_id = "exp_test_123"
    cust_id = "cust_user_456"
    
    res1 = assign_customer_to_experiment(exp_id, cust_id, traffic_percentage=30.0)
    res2 = assign_customer_to_experiment(exp_id, cust_id, traffic_percentage=30.0)
    
    assert res1 == res2
    assert res1 in ["VARIANT", "CONTROL", "EXCLUDED"]

def test_statistical_evaluator_sci_py():
    res = StatisticalEvaluator.evaluate_experiment_results(
        experiment_id="exp_001",
        control_conversions=31,
        control_sample_size=1000,
        variant_conversions=55,
        variant_sample_size=1000,
        average_order_value=5000.0,
        average_margin=0.35
    )
    
    assert res["control_metric"] == 0.031
    assert res["variant_metric"] == 0.055
    assert res["relative_uplift"] > 0
    assert res["p_value"] < 0.05
    assert res["is_statistically_significant"] is True
    assert res["incremental_profit"] > 0

@pytest.mark.asyncio
async def test_experiment_engine_launch_and_simulation():
    await init_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        proposal = ExperimentProposal(
            merchant_id=DEMO_MERCHANT_ID,
            name="UPI First Checkout Priority",
            type="payment_optimization",
            target_segment_id="mobile_returning_high_value",
            hypothesis="UPI priority reduces checkout friction",
            control_definition={"ordering": "card_first"},
            variant_definition={"ordering": "upi_first"},
            traffic_percentage=20.0,
            duration_days=7,
            budget=5000.0,
            expected_profit=18000.0
        )
        
        # 1. Evaluate with Firewall to obtain authorized token
        fw_res = await AgentFirewall.evaluate_proposal(db, DEMO_MERCHANT_ID, proposal)
        assert fw_res.decision == "APPROVE"
        assert fw_res.auth_token is not None
        
        # 2. Launch experiment with token
        exp_res = await ExperimentEngine.create_and_launch_experiment(
            db, DEMO_MERCHANT_ID, proposal, fw_res.auth_token
        )
        assert exp_res.status == "RUNNING"
        
        # 3. Simulate and evaluate experiment
        result_res = await ExperimentEngine.simulate_and_evaluate_experiment(
            db, exp_res.experiment_id, sample_size_per_arm=300
        )
        assert result_res.experiment_id == exp_res.experiment_id
        assert result_res.control_sample_size == 300
        assert result_res.variant_sample_size == 300
        assert result_res.summary is not None
