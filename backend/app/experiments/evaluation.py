import math
import logging
from typing import Dict, Any
from scipy.stats import norm
from app.schemas.experiment import ExperimentResultResponse

logger = logging.getLogger("growthos.evaluation")

class StatisticalEvaluator:
    """
    Deterministic Statistical Evaluator.
    Calculates proportion z-tests, p-values, 95% confidence intervals,
    uplift, and incremental profit from experiment events.
    """

    @staticmethod
    def evaluate_experiment_results(
        experiment_id: str,
        control_conversions: int,
        control_sample_size: int,
        variant_conversions: int,
        variant_sample_size: int,
        average_order_value: float = 5000.0,
        average_margin: float = 0.35,
        discount_per_order: float = 0.0
    ) -> Dict[str, Any]:

        if control_sample_size < 10 or variant_sample_size < 10:
            return {
                "experiment_id": experiment_id,
                "control_sample_size": control_sample_size,
                "variant_sample_size": variant_sample_size,
                "control_metric": 0.0,
                "variant_metric": 0.0,
                "absolute_uplift": 0.0,
                "relative_uplift": 0.0,
                "p_value": 1.0,
                "confidence_interval_low": 0.0,
                "confidence_interval_high": 0.0,
                "is_statistically_significant": False,
                "incremental_revenue": 0.0,
                "incremental_profit": 0.0,
                "roi": 0.0,
                "summary": "INCONCLUSIVE: Insufficient sample size for statistical evaluation."
            }

        p_control = control_conversions / control_sample_size
        p_variant = variant_conversions / variant_sample_size

        abs_uplift = p_variant - p_control
        rel_uplift = (abs_uplift / p_control) if p_control > 0 else 0.0

        # Two-proportion Z-test
        p_pooled = (control_conversions + variant_conversions) / (control_sample_size + variant_sample_size)
        se_pooled = math.sqrt(max(1e-9, p_pooled * (1.0 - p_pooled) * ((1.0 / control_sample_size) + (1.0 / variant_sample_size))))
        
        if se_pooled > 0:
            z_score = abs_uplift / se_pooled
            p_value = float(2.0 * (1.0 - norm.cdf(abs(z_score))))
        else:
            z_score = 0.0
            p_value = 1.0

        # 95% Confidence Interval for difference in proportions
        se_diff = math.sqrt(max(1e-9, (p_control * (1.0 - p_control) / control_sample_size) + (p_variant * (1.0 - p_variant) / variant_sample_size)))
        ci_low = abs_uplift - (1.96 * se_diff)
        ci_high = abs_uplift + (1.96 * se_diff)

        is_significant = (p_value <= 0.05) and (abs_uplift > 0)

        # Economic Impact calculation
        incremental_conversions = max(0, variant_conversions - int(variant_sample_size * p_control))
        incremental_revenue = incremental_conversions * average_order_value
        
        total_discount_cost = variant_conversions * discount_per_order
        incremental_profit = (incremental_revenue * average_margin) - total_discount_cost
        
        roi = (incremental_profit / total_discount_cost) if total_discount_cost > 0 else (1.0 if incremental_profit > 0 else 0.0)

        summary_text = (
            f"Variant conversion ({p_variant*100:.2f}%) vs Control ({p_control*100:.2f}%). "
            f"Relative uplift: +{rel_uplift*100:.1f}%. p-value: {p_value:.4f}. "
            f"Incremental profit: ₹{incremental_profit:,.2f}."
        )

        return {
            "experiment_id": experiment_id,
            "control_sample_size": control_sample_size,
            "variant_sample_size": variant_sample_size,
            "control_metric": round(p_control, 4),
            "variant_metric": round(p_variant, 4),
            "absolute_uplift": round(abs_uplift, 4),
            "relative_uplift": round(rel_uplift, 4),
            "p_value": round(p_value, 4),
            "confidence_interval_low": round(ci_low, 4),
            "confidence_interval_high": round(ci_high, 4),
            "is_statistically_significant": is_significant,
            "incremental_revenue": round(incremental_revenue, 2),
            "incremental_profit": round(incremental_profit, 2),
            "roi": round(roi, 2),
            "summary": summary_text
        }
