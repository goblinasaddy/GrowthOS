import logging
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from app.opportunities.detectors.base import BaseOpportunityDetector
from app.schemas.opportunity import OpportunityCreate
from app.analytics.engine import AnalyticsEngine
from app.analytics.economic import EconomicEngine

logger = logging.getLogger("growthos.detectors.payment")

class PaymentMethodOpportunityDetector(BaseOpportunityDetector):
    @property
    def detector_name(self) -> str:
        return "PaymentMethodOpportunityDetector"

    async def detect(self, db: AsyncSession, merchant_id: str) -> List[OpportunityCreate]:
        opportunities = []
        
        # Scan customer segments
        segments = await AnalyticsEngine.get_customer_segments(db, merchant_id)
        
        for seg in segments:
            seg_id = seg["segment"]
            pay_stats = await AnalyticsEngine.get_payment_performance(db, merchant_id, segment_id=seg_id)
            by_method = pay_stats.get("by_method", {})
            
            card_data = by_method.get("card", {})
            upi_data = by_method.get("upi", {})
            
            card_success = card_data.get("success_rate", 0.0)
            upi_success = upi_data.get("success_rate", 0.0)
            card_attempts = card_data.get("attempts", 0)
            
            # Detect significant payment performance mismatch (e.g. Card success < 75% while UPI > 85%)
            if card_attempts >= 10 and (upi_success - card_success) >= 0.10:
                conv_stats = await AnalyticsEngine.get_conversion_metrics(db, merchant_id, segment_id=seg_id)
                baseline_conv = conv_stats.get("conversion_rate", 0.03)
                total_traffic = conv_stats.get("total_sessions", 1000)
                
                # Estimate economic impact of UPI-first optimization
                est = EconomicEngine.calculate_estimate(
                    experiment_type="payment_optimization",
                    target_traffic_count=total_traffic,
                    baseline_conversion=baseline_conv,
                    expected_conversion_uplift_percent=17.9,
                    average_order_value=5200.0,
                    average_margin_percent=35.0
                )
                
                opp = OpportunityCreate(
                    merchant_id=merchant_id,
                    type="payment_optimization",
                    segment_id=seg_id,
                    observation=f"Payment friction detected in segment '{seg_id}'. Card success rate is {card_success*100:.1f}% vs UPI success rate of {upi_success*100:.1f}%. Affected segment heavily attempts card checkout.",
                    evidence_summary={
                        "card_success_rate": card_success,
                        "upi_success_rate": upi_success,
                        "card_attempts": card_attempts,
                        "affected_sessions": total_traffic,
                        "delta_success": round(upi_success - card_success, 4)
                    },
                    root_cause_hypothesis="Default payment method presentation prioritizes cards over UPI for high-value mobile users, leading to higher payment authorization failures.",
                    proposed_interventions=[
                        "Prioritize UPI as primary payment option during checkout",
                        "Show UPI QR code directly on mobile checkout landing"
                    ],
                    estimated_revenue=est.expected_incremental_revenue,
                    estimated_profit=est.expected_incremental_profit,
                    confidence=0.87,
                    risk=0.10,
                    effort=1.0
                )
                opportunities.append(opp)
                
        return opportunities
