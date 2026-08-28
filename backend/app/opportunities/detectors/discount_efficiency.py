import logging
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from app.opportunities.detectors.base import BaseOpportunityDetector
from app.schemas.opportunity import OpportunityCreate
from app.analytics.engine import AnalyticsEngine
from app.analytics.economic import EconomicEngine

logger = logging.getLogger("growthos.detectors.discount")

class DiscountEfficiencyDetector(BaseOpportunityDetector):
    @property
    def detector_name(self) -> str:
        return "DiscountEfficiencyDetector"

    async def detect(self, db: AsyncSession, merchant_id: str) -> List[OpportunityCreate]:
        opportunities = []
        seg_id = "cart_abandoner_high_intent"
        
        conv_stats = await AnalyticsEngine.get_conversion_metrics(db, merchant_id, segment_id=seg_id)
        total_traffic = conv_stats.get("total_sessions", 0)
        
        if total_traffic >= 10:
            est = EconomicEngine.calculate_estimate(
                experiment_type="discount_optimization",
                target_traffic_count=total_traffic,
                baseline_conversion=conv_stats.get("conversion_rate", 0.041),
                expected_conversion_uplift_percent=18.0,
                average_order_value=4000.0,
                average_margin_percent=35.0,
                discount_percent=10.0 # 10% targeted discount
            )
            
            opp = OpportunityCreate(
                merchant_id=merchant_id,
                type="discount_efficiency",
                segment_id=seg_id,
                observation=f"High-intent cart abandoners in '{seg_id}' show dropoff prior to payment completion. Moderate targeted discount can recover high-margin conversion.",
                evidence_summary={
                    "detector": "DiscountEfficiencyDetector",
                    "target_segment": seg_id,
                    "total_traffic": total_traffic,
                    "baseline_conversion": conv_stats.get("conversion_rate", 0.041),
                    "abandonment_rate": round(1.0 - conv_stats.get("conversion_rate", 0.041), 3),
                    "proposed_discount": "10.0% targeted cart recovery discount",
                    "expected_incremental_revenue": round(est.expected_incremental_revenue, 2),
                    "expected_incremental_profit": round(est.expected_incremental_profit, 2),
                    "confidence": 0.82,
                    "risk": 0.20,
                    "effort": 1.2,
                    "firewall_constraints": "Max Discount <= 10.0%, Net Margin >= 12.0%"
                },
                root_cause_hypothesis="Price sensitivity at checkout causes high-intent users to abandon cart; a 10% targeted discount incentivizes immediate conversion while preserving net margin.",
                proposed_interventions=[
                    "Offer 10% exit-intent or cart recovery discount code",
                    "Limit discount window to 15 minutes to preserve urgency"
                ],
                estimated_revenue=est.expected_incremental_revenue,
                estimated_profit=est.expected_incremental_profit,
                confidence=0.82,
                risk=0.20,
                effort=1.2
            )
            opportunities.append(opp)
            
        return opportunities
