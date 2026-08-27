import pytest
from app.database.session import async_session_maker, init_db
from app.synthetic.seeder import seed_synthetic_merchant, DEMO_MERCHANT_ID
from app.opportunities.engine import OpportunityEngine
from app.opportunities.ranking import calculate_opportunity_score

def test_opportunity_score_formula_bounded():
    # Test bounded opportunity ranking score formula
    score1 = calculate_opportunity_score(
        estimated_profit=81000.0,
        confidence=0.87,
        risk=0.10,
        effort=1.0
    )
    assert score1 > 0
    
    # Test bounding on inputs (out-of-range confidence capped at 1.0)
    score_bounded = calculate_opportunity_score(
        estimated_profit=81000.0,
        confidence=1.50, # Should cap at 1.0
        risk=-0.5, # Should floor at 0.0
        effort=0.5 # Should floor at 1.0
    )
    assert score_bounded > 0

@pytest.mark.asyncio
async def test_opportunity_engine_detection_and_ranking():
    await init_db()
    async with async_session_maker() as db:
        await seed_synthetic_merchant(db, scale="small")
        
        engine = OpportunityEngine()
        opps = await engine.discover_and_rank_opportunities(db, merchant_id=DEMO_MERCHANT_ID)
        
        assert len(opps) > 0
        top_opp = opps[0]
        assert top_opp.score > 0
        assert top_opp.type in ["payment_optimization", "discount_efficiency"]
        assert top_opp.merchant_id == DEMO_MERCHANT_ID
