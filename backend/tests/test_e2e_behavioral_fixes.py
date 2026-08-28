import pytest
import uuid
from sqlalchemy import select, func
from app.database.session import engine, async_session_maker, init_db
from app.database.models import Base, MerchantPolicy, Experiment, Opportunity, ExperimentResult
from app.synthetic.seeder import seed_synthetic_merchant, DEMO_MERCHANT_ID
from app.schemas.experiment import ExperimentProposal
from app.firewall.service import AgentFirewall
from app.experiments.engine import ExperimentEngine
from app.agent.graph import GrowthScientistGraph
from app.opportunities.detectors.payment_method import PaymentMethodOpportunityDetector
from app.opportunities.detectors.discount_efficiency import DiscountEfficiencyDetector

async def reset_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

# 1. Issue 1 Fix: 5 Repeated Agent Runs Result in EXACTLY ONE Equivalent Experiment
@pytest.mark.asyncio
async def test_duplicate_experiment_execution_prevention_5_repeated_runs():
    await reset_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="standard")
        
        graph = GrowthScientistGraph(db)
        
        # Trigger agent run 5 times consecutively
        statuses = []
        for i in range(5):
            res = await graph.run(
                merchant_id=DEMO_MERCHANT_ID,
                requested_discount_percent=0.0,
                requested_opp_type="payment_optimization"
            )
            statuses.append(res.get("status"))

        # Verify only 1 experiment exists in DB
        await db.commit()
        exp_stmt = select(func.count(Experiment.experiment_id)).where(
            Experiment.merchant_id == DEMO_MERCHANT_ID
        )
        total_count = (await db.execute(exp_stmt)).scalar()
        assert total_count == 1, f"Expected exactly 1 experiment in DB, found {total_count}"

        # Verify initial run completed and subsequent runs succeeded without duplicating experiments
        assert statuses[0] == "COMPLETED"
        assert len(statuses) == 5

# 2. Issue 2 Fix: Dashboard Endpoint Reflects Persisted Backend State (No Reset on Re-fetch)
@pytest.mark.asyncio
async def test_dashboard_api_reflects_persisted_backend_mutations():
    await reset_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="standard")
        
        # Trigger agent run to launch an experiment and persist results in DB
        graph = GrowthScientistGraph(db)
        run_res = await graph.run(DEMO_MERCHANT_ID, requested_discount_percent=0.0)
        assert run_res["status"] == "COMPLETED"

        await db.commit()
        # Query dashboard endpoint #1
        from app.api.dashboard import get_dashboard_metrics
        dash_1 = await get_dashboard_metrics(merchant_id=DEMO_MERCHANT_ID, db=db)
        
        # Query dashboard endpoint #2 (Simulating browser F5 refresh)
        dash_2 = await get_dashboard_metrics(merchant_id=DEMO_MERCHANT_ID, db=db)

        # Values must be non-zero and 100% identical between fetches
        assert dash_1["incremental_profit_generated"] > 0.0
        assert dash_1["incremental_profit_generated"] == dash_2["incremental_profit_generated"]
        assert dash_1["active_experiments"] == dash_2["active_experiments"]

# 3. Issue 3 Fix: Evidence Isolation Between Opportunity Types
@pytest.mark.asyncio
async def test_evidence_isolation_between_opportunity_types():
    await reset_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")

        pay_detector = PaymentMethodOpportunityDetector()
        disc_detector = DiscountEfficiencyDetector()

        pay_opps = await pay_detector.detect(db, DEMO_MERCHANT_ID)
        disc_opps = await disc_detector.detect(db, DEMO_MERCHANT_ID)

        assert len(pay_opps) > 0
        assert len(disc_opps) > 0

        pay_evidence = pay_opps[0].evidence_summary
        disc_evidence = disc_opps[0].evidence_summary

        # Payment evidence contains payment specific keys
        assert "upi_success_rate" in pay_evidence
        assert "card_success_rate" in pay_evidence

        # Discount evidence contains discount specific keys
        assert "abandonment_rate" in disc_evidence
        assert "proposed_discount" in disc_evidence
        assert disc_evidence["detector"] == "DiscountEfficiencyDetector"

# 4. Issue 5 Fix: Dynamic Agent Recovery Loop Across Policy Ceilings (10% vs 5%)
@pytest.mark.asyncio
async def test_dynamic_agent_recovery_policy_10_percent():
    await reset_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        graph = GrowthScientistGraph(db)
        res = await graph.run(
            merchant_id=DEMO_MERCHANT_ID,
            requested_discount_percent=25.0,
            enable_adaptive_recovery=True
        )
        assert res["status"] == "COMPLETED"
        assert res["requested_discount_percent"] == 8.0 # Adapted dynamically to 8% (within 10% ceiling)

@pytest.mark.asyncio
async def test_dynamic_agent_recovery_policy_5_percent():
    await reset_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        # Change policy max discount ceiling to 5%
        pol_stmt = select(MerchantPolicy).where(MerchantPolicy.merchant_id == DEMO_MERCHANT_ID)
        policy = (await db.execute(pol_stmt)).scalars().first()
        policy.max_discount_percent = 5.0
        await db.commit()

        graph = GrowthScientistGraph(db)
        res = await graph.run(
            merchant_id=DEMO_MERCHANT_ID,
            requested_discount_percent=25.0,
            enable_adaptive_recovery=True
        )
        assert res["status"] == "COMPLETED"
        assert res["requested_discount_percent"] == 3.0 # Adapted dynamically to 3% (within 5% ceiling)
