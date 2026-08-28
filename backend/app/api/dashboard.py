from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database.session import get_db
from app.database.models import Order, Experiment, Opportunity, FirewallDecision, ExperimentResult
from app.analytics.engine import AnalyticsEngine

router = APIRouter()

@router.get("/dashboard", summary="Growth Command Center Baseline Metrics")
async def get_dashboard_metrics(
    merchant_id: str = Query("mer_demo_growthos"),
    db: AsyncSession = Depends(get_db)
):
    # 1. Financial Baseline
    revenue_q = select(func.sum(Order.final_amount)).where(Order.merchant_id == merchant_id, Order.status == "paid")
    total_revenue = (await db.execute(revenue_q)).scalar() or 0.0
    
    # 2. Conversion Metrics
    conv = await AnalyticsEngine.get_conversion_metrics(db, merchant_id)
    
    # 3. Active Opportunities Count
    opp_q = select(func.count(Opportunity.opportunity_id)).where(Opportunity.merchant_id == merchant_id)
    active_opps = (await db.execute(opp_q)).scalar() or 0

    # 4. Total Opportunity Value Identified
    opp_val_q = select(func.sum(Opportunity.estimated_profit)).where(Opportunity.merchant_id == merchant_id)
    total_opp_val = (await db.execute(opp_val_q)).scalar() or 0.0
    
    # 5. Active Experiments Count
    exp_q = select(func.count(Experiment.experiment_id)).where(Experiment.merchant_id == merchant_id, Experiment.status == "RUNNING")
    active_exps = (await db.execute(exp_q)).scalar() or 0

    # 6. Blocked Actions Count
    blocked_q = select(func.count(FirewallDecision.decision_id)).where(FirewallDecision.merchant_id == merchant_id, FirewallDecision.decision == "BLOCK")
    blocked_actions = (await db.execute(blocked_q)).scalar() or 0

    # 7. Dynamic Incremental Profit Generated from PostgreSQL experiment_results (Issue 2 Fix)
    inc_profit_q = (
        select(func.sum(ExperimentResult.incremental_profit))
        .join(Experiment, ExperimentResult.experiment_id == Experiment.experiment_id)
        .where(Experiment.merchant_id == merchant_id)
    )
    incremental_profit_gen = (await db.execute(inc_profit_q)).scalar() or 0.0

    return {
        "merchant_id": merchant_id,
        "revenue": round(total_revenue, 2),
        "profit": round(total_revenue * 0.35, 2),
        "conversion_rate": conv["conversion_rate"],
        "active_opportunities": active_opps,
        "active_experiments": active_exps,
        "blocked_actions": blocked_actions,
        "opportunity_value_identified": round(total_opp_val, 2),
        "incremental_profit_generated": round(incremental_profit_gen, 2)
    }
