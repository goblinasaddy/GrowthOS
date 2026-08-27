import pytest
from app.database.session import engine, async_session_maker, init_db
from app.database.models import Base
from app.synthetic.seeder import seed_synthetic_merchant, DEMO_MERCHANT_ID
from app.agent.graph import GrowthScientistGraph

async def reset_test_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

@pytest.mark.asyncio
async def test_agent_graph_safe_payment_opportunity_flow():
    await reset_test_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        graph = GrowthScientistGraph(db)
        final_state = await graph.run(DEMO_MERCHANT_ID, requested_discount_percent=0.0)
        
        assert final_state["status"] == "COMPLETED"
        assert final_state["firewall_decision"]["decision"] == "APPROVE"
        assert final_state["execution_result"] is not None
        assert final_state["experiment_result"] is not None
        assert final_state["experiment_result"]["incremental_profit"] >= 0
        assert len(final_state["activity_log"]) >= 7

@pytest.mark.asyncio
async def test_agent_graph_unsafe_discount_firewall_block_flow():
    await reset_test_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        graph = GrowthScientistGraph(db)
        # Request unsafe 25% discount (exceeds policy limit of 10%)
        final_state = await graph.run(
            DEMO_MERCHANT_ID,
            requested_discount_percent=25.0,
            requested_opp_type="discount_efficiency"
        )
        
        assert final_state["status"] == "BLOCKED"
        assert final_state["firewall_decision"]["decision"] == "BLOCK"
        assert "BLOCKED by Agent Firewall" in final_state["final_recommendation"]
        assert final_state["execution_result"] is None # Action WAS NOT EXECUTED!

@pytest.mark.asyncio
async def test_agent_graph_compliant_discount_approved_flow():
    await reset_test_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        graph = GrowthScientistGraph(db)
        # Request compliant 8% discount (within policy limit of 10%)
        final_state = await graph.run(DEMO_MERCHANT_ID, requested_discount_percent=8.0)
        
        assert final_state["status"] == "COMPLETED"
        assert final_state["firewall_decision"]["decision"] == "APPROVE"
        assert final_state["execution_result"] is not None
