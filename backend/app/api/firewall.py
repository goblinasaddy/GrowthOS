from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.session import get_db
from app.database.models import FirewallDecision
from app.schemas.firewall import FirewallDecisionResponse

router = APIRouter()

@router.get("/firewall/decisions", response_model=List[FirewallDecisionResponse], summary="List Agent Firewall decisions")
async def list_firewall_decisions(
    merchant_id: str = Query("mer_demo_growthos"),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(FirewallDecision).where(FirewallDecision.merchant_id == merchant_id).order_by(FirewallDecision.created_at.desc())
    decisions = (await db.execute(stmt)).scalars().all()
    return [FirewallDecisionResponse.model_validate(d) for d in decisions]
