"""
GrowthOS Ground Truth Registry
Contains hidden treatment effects and baseline causal parameters.

CRITICAL ARCHITECTURAL RULE:
This module must NOT be imported or exposed to:
- Growth Scientist LLM Agent
- Opportunity Engine / Detectors
- Frontend

It is used ONLY by:
- SyntheticWorld behavioral simulator
- System evaluation tests
- Developer diagnostics
"""

from typing import Dict, Any, NamedTuple

class GroundTruthEffect(NamedTuple):
    name: str
    target_segment: str
    control_baseline: float
    variant_uplift_relative: float
    margin_change: float
    aov_change_relative: float
    description: str

# Hidden causal truth in the synthetic merchant universe
GROUND_TRUTH_PATTERNS: Dict[str, GroundTruthEffect] = {
    # Opportunity 1: Mobile Returning High-Value UPI Optimization
    "payment_upi_first": GroundTruthEffect(
        name="UPI-first Checkout Ordering",
        target_segment="mobile_returning_high_value",
        control_baseline=0.0312, # 3.12% conversion
        variant_uplift_relative=0.179, # +17.9% conversion (to ~3.68%)
        margin_change=0.0, # no change in product margin
        aov_change_relative=0.0,
        description="Prioritizing UPI payment method reduces checkout friction for mobile returning high-value users."
    ),
    
    # Opportunity 2: Moderate 10% Discount vs Unsafe 25% Discount
    "discount_10_percent": GroundTruthEffect(
        name="Moderate 10% Targeted Discount",
        target_segment="cart_abandoner_high_intent",
        control_baseline=0.0410, # 4.10% conversion
        variant_uplift_relative=0.180, # +18.0% conversion
        margin_change=-0.040, # Slight margin reduction, but positive incremental profit
        aov_change_relative=0.0,
        description="10% targeted discount yields positive incremental profit."
    ),
    
    "discount_25_percent": GroundTruthEffect(
        name="Unsafe 25% Blanket Discount",
        target_segment="cart_abandoner_high_intent",
        control_baseline=0.0410,
        variant_uplift_relative=0.350, # +35% conversion
        margin_change=-0.150, # Massive margin erosion yielding NEGATIVE incremental profit!
        aov_change_relative=0.0,
        description="25% discount increases conversion but produces negative incremental profit."
    ),
    
    # Opportunity 3: Cross-sell / Upsell Accessory Bundle
    "upsell_accessory_bundle": GroundTruthEffect(
        name="Checkout Accessory Upsell",
        target_segment="electronics_buyers",
        control_baseline=0.0520,
        variant_uplift_relative=-0.010, # Slight -1% conversion friction
        margin_change=0.050, # +5% higher average margin on accessories
        aov_change_relative=0.120, # +12% AOV boost
        description="Recommending accessories during checkout increases AOV and profit."
    ),
}
