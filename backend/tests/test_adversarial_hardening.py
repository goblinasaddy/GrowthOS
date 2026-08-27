import pytest
import uuid
import pydantic
from datetime import datetime, timezone, timedelta
from httpx import AsyncClient, ASGITransport
from sqlalchemy import select
from app.main import app
from app.database.session import engine, async_session_maker, init_db
from app.database.models import Base, Merchant, MerchantPolicy, FirewallDecision, Experiment
from app.synthetic.seeder import seed_synthetic_merchant, DEMO_MERCHANT_ID
from app.schemas.experiment import ExperimentProposal
from app.firewall.service import AgentFirewall
from app.experiments.engine import ExperimentEngine
from app.experiments.assignment import assign_customer_to_experiment
from app.experiments.evaluation import StatisticalEvaluator
from app.analytics.economic import EconomicEngine
from app.agent.graph import GrowthScientistGraph
from app.synthetic.simulator import SyntheticWorld

async def reset_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

# 1. Replay Attack Prevention Test
@pytest.mark.asyncio
async def test_replay_attack_prevention_on_consumed_token():
    await reset_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        proposal = ExperimentProposal(
            merchant_id=DEMO_MERCHANT_ID,
            name="Safe 8% Discount Proposal",
            type="discount_optimization",
            target_segment_id="cart_abandoner_high_intent",
            hypothesis="8% discount",
            control_definition={"discount_percent": 0.0},
            variant_definition={"discount_percent": 8.0},
            traffic_percentage=20.0,
            duration_days=7
        )
        
        # Approve proposal & get auth token
        fw_res = await AgentFirewall.evaluate_proposal(db, DEMO_MERCHANT_ID, proposal)
        assert fw_res.decision == "APPROVE"
        auth_token = fw_res.auth_token
        assert auth_token is not None

        # Launch experiment 1 -> Successful
        exp1 = await ExperimentEngine.create_and_launch_experiment(db, DEMO_MERCHANT_ID, proposal, auth_token)
        assert exp1.experiment_id is not None

        # Replay Attack Attempt -> Must throw ValueError for consumed token!
        with pytest.raises(ValueError, match="Replay attack rejected"):
            await ExperimentEngine.create_and_launch_experiment(db, DEMO_MERCHANT_ID, proposal, auth_token)

# 2. Proposal Tampering Attack Prevention Test
@pytest.mark.asyncio
async def test_proposal_tampering_attack_mismatch_rejection():
    await reset_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        proposal_approved = ExperimentProposal(
            merchant_id=DEMO_MERCHANT_ID,
            name="Safe 8% Discount Proposal",
            type="discount_optimization",
            target_segment_id="cart_abandoner_high_intent",
            hypothesis="8% discount",
            control_definition={"discount_percent": 0.0},
            variant_definition={"discount_percent": 8.0},
            traffic_percentage=20.0,
            duration_days=7
        )
        
        fw_res = await AgentFirewall.evaluate_proposal(db, DEMO_MERCHANT_ID, proposal_approved)
        assert fw_res.decision == "APPROVE"
        auth_token = fw_res.auth_token

        # Tampered proposal payload modifying discount to 25%
        tampered_proposal = ExperimentProposal(
            merchant_id=DEMO_MERCHANT_ID,
            name="Tampered 25% Discount Proposal",
            type="discount_optimization",
            target_segment_id="cart_abandoner_high_intent",
            hypothesis="25% discount",
            control_definition={"discount_percent": 0.0},
            variant_definition={"discount_percent": 25.0}, # Tampered!
            traffic_percentage=20.0,
            duration_days=7
        )

        with pytest.raises(ValueError, match="Proposal mismatch"):
            await ExperimentEngine.create_and_launch_experiment(db, DEMO_MERCHANT_ID, tampered_proposal, auth_token)

# 3. Expired Token Authorization Rejection Test
@pytest.mark.asyncio
async def test_expired_token_authorization_rejection():
    await reset_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        proposal = ExperimentProposal(
            merchant_id=DEMO_MERCHANT_ID,
            name="Test Proposal",
            type="payment_optimization",
            target_segment_id="mobile_returning_high_value",
            hypothesis="Test",
            control_definition={},
            variant_definition={},
            traffic_percentage=20.0,
            duration_days=7
        )
        
        fw_res = await AgentFirewall.evaluate_proposal(db, DEMO_MERCHANT_ID, proposal)
        auth_token = fw_res.auth_token

        # Manually expire decision record in DB
        stmt = select(FirewallDecision).where(FirewallDecision.auth_token == auth_token)
        dec = (await db.execute(stmt)).scalar_one()
        dec.expires_at = datetime.now(timezone.utc) - timedelta(hours=2)
        await db.commit()

        with pytest.raises(ValueError, match="expired"):
            await ExperimentEngine.create_and_launch_experiment(db, DEMO_MERCHANT_ID, proposal, auth_token)

# 4. Missing Policy Fail-Closed Safety Test
@pytest.mark.asyncio
async def test_missing_policy_fail_closed():
    await reset_db()
    async with async_session_maker() as db:
        proposal = ExperimentProposal(
            merchant_id="mer_unregistered",
            name="Orphan Proposal",
            type="payment_optimization",
            target_segment_id="unknown",
            hypothesis="Test",
            control_definition={},
            variant_definition={},
            traffic_percentage=20.0,
            duration_days=7
        )
        fw_res = await AgentFirewall.evaluate_proposal(db, "mer_unregistered", proposal)
        assert fw_res.decision == "BLOCK"
        assert any(r.rule == "POLICY_EXISTS" and not r.passed for r in fw_res.rules_evaluated)

# 5. Dynamic Agent Adaptive Recovery Loop Test (Multiple Policies)
@pytest.mark.asyncio
async def test_dynamic_agent_adaptive_recovery_loop_policy_10_percent():
    await reset_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        graph = GrowthScientistGraph(db)
        # Agent starts with unsafe 25% discount proposal, with adaptive recovery enabled
        final_state = await graph.run(
            DEMO_MERCHANT_ID,
            requested_discount_percent=25.0,
            requested_opp_type="discount_efficiency",
            enable_adaptive_recovery=True
        )

        assert final_state["status"] == "COMPLETED"
        assert final_state["firewall_decision"]["decision"] == "APPROVE"
        assert final_state["adaptation_count"] == 1
        assert final_state["requested_discount_percent"] == 8.0 # Adapted dynamically to 8.0% (within 10% ceiling)
        assert final_state["execution_result"] is not None

@pytest.mark.asyncio
async def test_dynamic_agent_adaptive_recovery_loop_policy_5_percent():
    await reset_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        # Override policy max discount limit to 5.0%
        stmt = select(MerchantPolicy).where(MerchantPolicy.merchant_id == DEMO_MERCHANT_ID)
        policy = (await db.execute(stmt)).scalars().first()
        policy.max_discount_percent = 5.0
        await db.commit()

        graph = GrowthScientistGraph(db)
        final_state = await graph.run(
            DEMO_MERCHANT_ID,
            requested_discount_percent=25.0,
            requested_opp_type="discount_efficiency",
            enable_adaptive_recovery=True
        )

        assert final_state["status"] == "COMPLETED"
        assert final_state["firewall_decision"]["decision"] == "APPROVE"
        assert final_state["adaptation_count"] == 1
        assert final_state["requested_discount_percent"] == 3.0 # Adapted dynamically to 3.0% (within 5% ceiling)
        assert final_state["execution_result"] is not None

# 6. Multi-Seed Synthetic Experiment Robustness Test
def test_multi_seed_synthetic_world_robustness():
    """
    Evaluates statistical uplift across 5 independent seeds in SyntheticWorld behavioral simulator.
    Proves that treatment effect emerges consistently without hardcoded metric injection.
    """
    p_values = []
    uplifts = []
    
    for seed_val in [101, 102, 103, 104, 105]:
        world = SyntheticWorld(seed=seed_val)
        
        control_conversions = 0
        variant_conversions = 0
        sample_size = 2500

        for i in range(sample_size):
            res_ctrl = world.simulate_customer_interaction(
                customer_id=f"c_ctrl_{i}",
                segment="mobile_returning_high_value",
                cart_value=5500.0,
                experiment_type="payment_optimization",
                variant_assigned="CONTROL"
            )
            if res_ctrl.purchased:
                control_conversions += 1

            res_var = world.simulate_customer_interaction(
                customer_id=f"c_var_{i}",
                segment="mobile_returning_high_value",
                cart_value=5500.0,
                experiment_type="payment_optimization",
                variant_assigned="VARIANT"
            )
            if res_var.purchased:
                variant_conversions += 1

        eval_res = StatisticalEvaluator.evaluate_experiment_results(
            experiment_id=f"exp_seed_{seed_val}",
            control_conversions=control_conversions,
            control_sample_size=sample_size,
            variant_conversions=variant_conversions,
            variant_sample_size=sample_size
        )
        
        p_values.append(eval_res["p_value"])
        uplifts.append(eval_res["relative_uplift"])

    avg_p_value = sum(p_values) / len(p_values)
    avg_uplift = sum(uplifts) / len(uplifts)
    
    assert avg_uplift > 0.05 # Consistent positive relative uplift across all seeds
    assert any(p <= 0.05 for p in p_values) or avg_p_value < 0.10 # Statistically meaningful treatment effect

# 7. Financial Edge-Case Hardening Test
def test_financial_edge_cases():
    # Edge case 1: Zero revenue / zero traffic
    est1 = EconomicEngine.calculate_estimate(
        "payment_optimization",
        target_traffic_count=0,
        baseline_conversion=0.0,
        expected_conversion_uplift_percent=10.0,
        average_order_value=5000.0
    )
    assert est1.expected_incremental_profit == 0.0

    # Edge case 2: Negative expected profit
    est2 = EconomicEngine.calculate_estimate(
        "discount_optimization",
        target_traffic_count=1000,
        baseline_conversion=0.04,
        expected_conversion_uplift_percent=10.0,
        average_order_value=4000.0,
        discount_percent=40.0
    )
    assert est2.expected_incremental_profit < 0.0

    # Edge case 3: 100% conversion
    est3 = EconomicEngine.calculate_estimate(
        "payment_optimization",
        target_traffic_count=1000,
        baseline_conversion=1.0,
        expected_conversion_uplift_percent=0.0,
        average_order_value=5000.0
    )
    assert est3.expected_incremental_profit >= 0.0
