from typing import List
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.session import get_db
from app.database.models import Opportunity
from app.schemas.opportunity import OpportunityResponse
from app.opportunities.engine import OpportunityEngine

router = APIRouter()

@router.get("/opportunities", response_model=List[OpportunityResponse], summary="List ranked merchant growth opportunities")
async def list_opportunities(
    merchant_id: str = Query("mer_demo_growthos"),
    db: AsyncSession = Depends(get_db)
):
    engine = OpportunityEngine()
    opps = await engine.discover_and_rank_opportunities(db, merchant_id)
    return opps

@router.get("/opportunities/{id}", response_model=OpportunityResponse, summary="Get opportunity details by ID")
async def get_opportunity(
    id: str,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(Opportunity).where(Opportunity.opportunity_id == id)
    opp = (await db.execute(stmt)).scalar_one_or_none()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return OpportunityResponse.model_validate(opp)
