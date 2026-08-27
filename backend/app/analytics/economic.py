import logging
from typing import Dict, Any, Optional
from pydantic import BaseModel

logger = logging.getLogger("growthos.economic")

class EconomicEstimate(BaseModel):
    experiment_type: str
    target_traffic_count: int
    baseline_conversion: float
    expected_conversion_uplift: float
    expected_variant_conversion: float
    average_order_value: float
    average_margin: float
    discount_cost_per_order: float
    intervention_cost: float
    expected_incremental_orders: float
    expected_incremental_revenue: float
    expected_discount_cost: float
    expected_incremental_profit: float
    confidence_score: float

class EconomicEngine:
    """
    Deterministic Economic Engine.
    
    Formula:
    Expected Incremental Profit =
        Expected Incremental Revenue
        - Incremental Discount Cost
        - Intervention Cost
        - Expected Risk Loss
    """

    @staticmethod
    def calculate_estimate(
        experiment_type: str,
        target_traffic_count: int,
        baseline_conversion: float,
        expected_conversion_uplift_percent: float, # e.g. 15.0 for 15% uplift
        average_order_value: float,
        average_margin_percent: float = 35.0, # e.g. 35% margin
        discount_percent: float = 0.0, # e.g. 10.0 for 10% discount
        aov_uplift_percent: float = 0.0,
        intervention_cost: float = 0.0,
        confidence_score: float = 0.85
    ) -> EconomicEstimate:
        
        # 1. Conversion rates
        expected_variant_conversion = baseline_conversion * (1.0 + (expected_conversion_uplift_percent / 100.0))
        
        # 2. Expected incremental orders
        baseline_orders = target_traffic_count * baseline_conversion
        variant_orders = target_traffic_count * expected_variant_conversion
        incremental_orders = max(0.0, variant_orders - baseline_orders)

        # 3. Order Value & Margin
        effective_aov = average_order_value * (1.0 + (aov_uplift_percent / 100.0))
        discount_cost_per_order = effective_aov * (discount_percent / 100.0)
        margin_decimal = average_margin_percent / 100.0

        # 4. Incremental Revenue
        incremental_gross_revenue = incremental_orders * effective_aov
        
        # 5. Discount Cost across all variant orders
        total_discount_cost = variant_orders * discount_cost_per_order

        # 6. Incremental Profit calculation
        # Profit = (Incremental Revenue * Margin) - Total Discount Cost - Intervention Cost
        incremental_gross_profit = incremental_gross_revenue * margin_decimal
        expected_incremental_profit = incremental_gross_profit - total_discount_cost - intervention_cost

        return EconomicEstimate(
            experiment_type=experiment_type,
            target_traffic_count=target_traffic_count,
            baseline_conversion=round(baseline_conversion, 4),
            expected_conversion_uplift=round(expected_conversion_uplift_percent, 2),
            expected_variant_conversion=round(expected_variant_conversion, 4),
            average_order_value=round(effective_aov, 2),
            average_margin=round(margin_decimal, 4),
            discount_cost_per_order=round(discount_cost_per_order, 2),
            intervention_cost=round(intervention_cost, 2),
            expected_incremental_orders=round(incremental_orders, 1),
            expected_incremental_revenue=round(incremental_gross_revenue, 2),
            expected_discount_cost=round(total_discount_cost, 2),
            expected_incremental_profit=round(expected_incremental_profit, 2),
            confidence_score=round(confidence_score, 2)
        )
