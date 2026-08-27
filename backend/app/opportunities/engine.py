import logging
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.models import Opportunity
from app.schemas.opportunity import OpportunityCreate, OpportunityResponse
from app.opportunities.detectors.base import BaseOpportunityDetector
from app.opportunities.detectors.payment_method import PaymentMethodOpportunityDetector
from app.opportunities.detectors.discount_efficiency import DiscountEfficiencyDetector
from app.opportunities.ranking import calculate_opportunity_score

logger = logging.getLogger("growthos.opportunities")

class OpportunityEngine:
    def __init__(self, detectors: List[BaseOpportunityDetector] = None):
        self.detectors = detectors or [
            PaymentMethodOpportunityDetector(),
            DiscountEfficiencyDetector()
        ]

    async def discover_and_rank_opportunities(
        self,
        db: AsyncSession,
        merchant_id: str
    ) -> List[OpportunityResponse]:
        """
        Runs all registered opportunity detectors against merchant facts,
        scores candidates deterministically, persists them to DB, and returns ranked list.
        """
        logger.info(f"Running Opportunity Engine detectors for merchant {merchant_id}...")
        candidates: List[OpportunityCreate] = []

        for detector in self.detectors:
            try:
                res = await detector.detect(db, merchant_id)
                candidates.extend(res)
                logger.info(f"Detector {detector.detector_name} returned {len(res)} candidate opportunities.")
            except Exception as e:
                logger.error(f"Detector {detector.detector_name} failed: {e}", exc_info=True)

        ranked_opportunities = []

        for cand in candidates:
            # Score candidate using authoritative formula
            score = calculate_opportunity_score(
                estimated_profit=cand.estimated_profit,
                confidence=cand.confidence,
                risk=cand.risk,
                effort=cand.effort
            )

            # Check if opportunity already exists for merchant + type + segment
            stmt = select(Opportunity).where(
                Opportunity.merchant_id == merchant_id,
                Opportunity.type == cand.type,
                Opportunity.segment_id == cand.segment_id
            )
            existing = (await db.execute(stmt)).scalar_one_or_none()

            if existing:
                existing.observation = cand.observation
                existing.evidence_summary = cand.evidence_summary
                existing.estimated_revenue = cand.estimated_revenue
                existing.estimated_profit = cand.estimated_profit
                existing.confidence = cand.confidence
                existing.risk = cand.risk
                existing.effort = cand.effort
                existing.score = score
                opp_model = existing
            else:
                opp_model = Opportunity(
                    merchant_id=cand.merchant_id,
                    type=cand.type,
                    segment_id=cand.segment_id,
                    observation=cand.observation,
                    evidence_summary=cand.evidence_summary,
                    root_cause_hypothesis=cand.root_cause_hypothesis,
                    proposed_interventions=cand.proposed_interventions,
                    estimated_revenue=cand.estimated_revenue,
                    estimated_profit=cand.estimated_profit,
                    confidence=cand.confidence,
                    risk=cand.risk,
                    effort=cand.effort,
                    score=score,
                    status="DETECTED"
                )
                db.add(opp_model)

            await db.flush()
            ranked_opportunities.append(opp_model)

        await db.commit()

        # Sort descending by score
        ranked_opportunities.sort(key=lambda x: x.score, reverse=True)

        return [OpportunityResponse.model_validate(o) for o in ranked_opportunities]
