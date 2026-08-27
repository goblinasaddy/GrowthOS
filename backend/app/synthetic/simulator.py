import random
import hashlib
from typing import Dict, Any, Optional
from pydantic import BaseModel
from app.synthetic.ground_truth import GROUND_TRUTH_PATTERNS

class SimulatedOutcome(BaseModel):
    customer_id: str
    segment: str
    variant_assigned: str # CONTROL or VARIANT
    checkout_started: bool
    checkout_completed: bool
    payment_method: str
    payment_success: bool
    cart_value: float
    discount_amount: float
    final_amount: float
    gross_profit: float
    purchased: bool

class SyntheticWorld:
    """
    Behavioral simulator that models customer interactions and applies hidden
    treatment effects based on the assigned experiment variant.
    """
    def __init__(self, seed: int = 42):
        self.seed = seed
        self.random = random.Random(seed)

    def simulate_customer_interaction(
        self,
        customer_id: str,
        segment: str,
        cart_value: float,
        experiment_type: str,
        variant_assigned: str, # CONTROL or VARIANT
        variant_config: Optional[Dict[str, Any]] = None
    ) -> SimulatedOutcome:
        """
        Simulates dynamic customer behavior for a single checkout session.
        Uses deterministic pseudorandomness based on customer_id + seed so outcomes are reproducible.
        """
        # Create reproducible seed for this interaction
        hash_input = f"{self.seed}_{customer_id}_{variant_assigned}_{experiment_type}".encode("utf-8")
        session_seed = int(hashlib.md5(hash_input).hexdigest(), 16) % 1000000
        rng = random.Random(session_seed)

        # Baseline parameters
        base_conversion = 0.045
        base_margin = 0.35 # 35% margin
        discount_amount = 0.0
        payment_method = "card"
        
        # Segment baseline adjustments
        if "mobile" in segment:
            base_conversion = 0.038
        if "returning" in segment:
            base_conversion *= 1.25
        if "high_value" in segment or cart_value >= 5000:
            base_conversion *= 0.85 # higher value carts have lower base conversion

        effective_conversion = base_conversion
        effective_cart_value = cart_value
        effective_margin = base_margin

        # Apply Hidden Treatment Effects from Ground Truth if in VARIANT
        if variant_assigned == "VARIANT":
            if experiment_type == "payment_optimization":
                pattern = GROUND_TRUTH_PATTERNS.get("payment_upi_first")
                if pattern and segment == pattern.target_segment:
                    effective_conversion *= (1.0 + pattern.variant_uplift_relative)
                    payment_method = "upi"
                else:
                    payment_method = "upi" if rng.random() < 0.7 else "card"

            elif experiment_type == "discount_optimization":
                discount_percent = variant_config.get("discount_percent", 10.0) if variant_config else 10.0
                if discount_percent > 20.0:
                    pattern = GROUND_TRUTH_PATTERNS.get("discount_25_percent")
                    if pattern:
                        effective_conversion *= (1.0 + pattern.variant_uplift_relative)
                        effective_margin += pattern.margin_change
                        discount_amount = cart_value * (discount_percent / 100.0)
                else:
                    pattern = GROUND_TRUTH_PATTERNS.get("discount_10_percent")
                    if pattern:
                        effective_conversion *= (1.0 + pattern.variant_uplift_relative)
                        effective_margin += pattern.margin_change
                        discount_amount = cart_value * (discount_percent / 100.0)

            elif experiment_type == "upsell_optimization":
                pattern = GROUND_TRUTH_PATTERNS.get("upsell_accessory_bundle")
                if pattern:
                    effective_conversion *= (1.0 + pattern.variant_uplift_relative)
                    effective_cart_value *= (1.0 + pattern.aov_change_relative)
                    effective_margin += pattern.margin_change
        else:
            # CONTROL behavior
            if experiment_type == "payment_optimization":
                # In CONTROL, card is prioritized for mobile users -> lower payment success
                payment_method = "card" if rng.random() < 0.75 else "upi"
            elif experiment_type == "discount_optimization":
                discount_amount = 0.0

        # Simulate Checkout completion & payment outcome with realistic noise
        noise = rng.uniform(-0.005, 0.005)
        final_conversion_prob = max(0.001, min(0.999, effective_conversion + noise))
        
        purchased = rng.random() < final_conversion_prob
        
        if purchased:
            # Payment success probability based on payment method
            if payment_method == "upi":
                payment_success = rng.random() < 0.889 # 88.9% success for UPI
            elif payment_method == "card":
                payment_success = rng.random() < 0.712 # 71.2% success for Card
            else:
                payment_success = rng.random() < 0.800
        else:
            payment_success = False

        checkout_completed = purchased and payment_success
        final_amount = max(0.0, effective_cart_value - discount_amount) if checkout_completed else 0.0
        
        # Calculate gross profit = final_amount * margin
        gross_profit = (final_amount * max(0.0, effective_margin)) if checkout_completed else 0.0

        return SimulatedOutcome(
            customer_id=customer_id,
            segment=segment,
            variant_assigned=variant_assigned,
            checkout_started=True,
            checkout_completed=checkout_completed,
            payment_method=payment_method,
            payment_success=payment_success,
            cart_value=effective_cart_value,
            discount_amount=discount_amount,
            final_amount=final_amount,
            gross_profit=gross_profit,
            purchased=checkout_completed
        )
