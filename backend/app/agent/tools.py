import logging
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.analytics.engine import AnalyticsEngine
from app.analytics.economic import EconomicEngine
from app.opportunities.engine import OpportunityEngine
from app.firewall.service import AgentFirewall
from app.experiments.engine import ExperimentEngine
from app.schemas.experiment import ExperimentProposal

logger = logging.getLogger("growthos.agent.tools")

class GrowthScientistTools:
    """
    Controlled, typed tools for the Growth Scientist Agent.
    
    TOOL PERMISSIONS:
    - READ_ONLY: Analytics & Opportunity investigation tools.
    - PROPOSAL: Experiment proposal creation.
    - GOVERNANCE: Agent Firewall evaluation.
    - EXECUTION: Requires valid Firewall auth token.
    """

    @staticmethod
    async def get_conversion_metrics(db: AsyncSession, merchant_id: str, segment_id: Optional[str] = None) -> Dict[str, Any]:
        return await AnalyticsEngine.get_conversion_metrics(db, merchant_id, segment_id)

    @staticmethod
    async def get_payment_performance(db: AsyncSession, merchant_id: str, segment_id: Optional[str] = None) -> Dict[str, Any]:
        return await AnalyticsEngine.get_payment_performance(db, merchant_id, segment_id)

    @staticmethod
    async def get_checkout_funnel(db: AsyncSession, merchant_id: str, segment_id: Optional[str] = None) -> Dict[str, Any]:
        return await AnalyticsEngine.get_checkout_funnel(db, merchant_id, segment_id)

    @staticmethod
    async def get_customer_segments(db: AsyncSession, merchant_id: str) -> List[Dict[str, Any]]:
        return await AnalyticsEngine.get_customer_segments(db, merchant_id)

    @staticmethod
    async def discover_opportunities(db: AsyncSession, merchant_id: str) -> List[Dict[str, Any]]:
        engine = OpportunityEngine()
        opps = await engine.discover_and_rank_opportunities(db, merchant_id)
        return [o.model_dump() for o in opps]

    @staticmethod
    def calculate_economic_impact(
        experiment_type: str,
        target_traffic_count: int,
        baseline_conversion: float,
        expected_conversion_uplift_percent: float,
        average_order_value: float,
        average_margin_percent: float = 35.0,
        discount_percent: float = 0.0
    ) -> Dict[str, Any]:
        est = EconomicEngine.calculate_estimate(
            experiment_type=experiment_type,
            target_traffic_count=target_traffic_count,
            baseline_conversion=baseline_conversion,
            expected_conversion_uplift_percent=expected_conversion_uplift_percent,
            average_order_value=average_order_value,
            average_margin_percent=average_margin_percent,
            discount_percent=discount_percent
        )
        return est.model_dump()

    @staticmethod
    async def evaluate_firewall(db: AsyncSession, merchant_id: str, proposal: ExperimentProposal) -> Dict[str, Any]:
        res = await AgentFirewall.evaluate_proposal(db, merchant_id, proposal)
        return res.model_dump()

    @staticmethod
    async def execute_experiment(db: AsyncSession, merchant_id: str, proposal: ExperimentProposal, auth_token: str) -> Dict[str, Any]:
        res = await ExperimentEngine.create_and_launch_experiment(db, merchant_id, proposal, auth_token)
        return res.model_dump()

    @staticmethod
    async def evaluate_experiment_results(db: AsyncSession, experiment_id: str) -> Dict[str, Any]:
        res = await ExperimentEngine.simulate_and_evaluate_experiment(db, experiment_id)
        return res.model_dump()
