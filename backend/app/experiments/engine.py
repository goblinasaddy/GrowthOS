import uuid
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database.models import (
    Experiment, ExperimentAssignment, ExperimentEvent, ExperimentResult, FirewallDecision
)
from app.schemas.experiment import ExperimentProposal, ExperimentResponse, ExperimentResultResponse
from app.experiments.assignment import assign_customer_to_experiment
from app.experiments.evaluation import StatisticalEvaluator
from app.synthetic.simulator import SyntheticWorld

logger = logging.getLogger("growthos.experiment_engine")

class ExperimentEngine:
    """
    Deterministic Experiment Execution Engine.
    Handles creation, firewall authorization validation, customer variant assignment,
    simulation execution, event collection, and statistical evaluation.
    """

    @staticmethod
    async def create_and_launch_experiment(
        db: AsyncSession,
        merchant_id: str,
        proposal: ExperimentProposal,
        auth_token: str
    ) -> ExperimentResponse:
        now = datetime.now(timezone.utc)
        
        # 1. Validate Firewall Auth Token
        stmt = select(FirewallDecision).where(
            FirewallDecision.merchant_id == merchant_id,
            FirewallDecision.auth_token == auth_token,
            FirewallDecision.decision == "APPROVE"
        )
        decision = (await db.execute(stmt)).scalar_one_or_none()
        
        # 2. Check if token already consumed (Single-use security protection)
        if decision.is_consumed:
            raise ValueError(f"Replay attack rejected. Authorization token {auth_token} has already been consumed at {decision.consumed_at}.")

        # 3. Check expiration
        if decision.expires_at:
            exp_at = decision.expires_at if decision.expires_at.tzinfo else decision.expires_at.replace(tzinfo=timezone.utc)
            if exp_at < now:
                raise ValueError(f"Authorization token {auth_token} has expired.")

        # 4. Verify proposal mismatch (Anti-tampering security protection)
        req_action = decision.requested_action or {}
        sub_proposal_id = getattr(proposal, "proposal_id", None)
        if sub_proposal_id and decision.proposal_id and sub_proposal_id != decision.proposal_id:
            raise ValueError(f"Proposal mismatch: Submitted proposal_id {sub_proposal_id} does not match authorized proposal_id {decision.proposal_id}.")
        
        # Verify requested parameters match decision parameters
        req_variant = req_action.get("variant_definition", {})
        sub_variant = proposal.variant_definition or {}
        if req_variant.get("discount_percent") != sub_variant.get("discount_percent"):
            raise ValueError("Proposal mismatch: Submitted discount_percent does not match authorized discount_percent.")

        # 5. Experiment Idempotency Check (Issue 1 Fix)
        active_stmt = select(Experiment).where(
            Experiment.merchant_id == merchant_id,
            Experiment.type == proposal.type,
            Experiment.target_segment_id == proposal.target_segment_id,
            Experiment.status.in_(["RUNNING", "COMPLETED"])
        )
        existing_active = (await db.execute(active_stmt)).scalars().first()
        if existing_active and existing_active.variant_definition == proposal.variant_definition:
            logger.info(f"Equivalent experiment {existing_active.experiment_id} already exists for merchant {merchant_id}. Re-using experiment.")
            resp = ExperimentResponse.model_validate(existing_active)
            resp.status = "ALREADY_UNDER_EXPERIMENT"
            return resp

        # Mark token as consumed
        decision.is_consumed = True
        decision.consumed_at = now
        db.add(decision)

        exp_id = f"exp_{uuid.uuid4().hex[:12]}"
        
        exp = Experiment(
            experiment_id=exp_id,
            merchant_id=merchant_id,
            opportunity_id=proposal.opportunity_id,
            hypothesis_id=proposal.hypothesis_id,
            name=proposal.name,
            type=proposal.type,
            target_segment_id=proposal.target_segment_id,
            hypothesis=proposal.hypothesis,
            control_definition=proposal.control_definition,
            variant_definition=proposal.variant_definition,
            traffic_percentage=proposal.traffic_percentage,
            duration_days=proposal.duration_days,
            status="RUNNING",
            start_time=now,
            primary_metric=proposal.primary_metric,
            budget=proposal.budget,
            risk_level=proposal.risk_level,
            expected_profit=proposal.expected_profit,
            created_at=now,
            updated_at=now
        )
        db.add(exp)
        await db.commit()
        await db.refresh(exp)

        logger.info(f"Experiment {exp.experiment_id} successfully launched for merchant {merchant_id}.")
        return ExperimentResponse.model_validate(exp)

    @staticmethod
    async def simulate_and_evaluate_experiment(
        db: AsyncSession,
        experiment_id: str,
        sample_size_per_arm: int = 1500
    ) -> ExperimentResultResponse:
        """
        Executes simulated experiment run using SyntheticWorld simulator, records events,
        and computes statistical evaluation results.
        """
        stmt = select(Experiment).where(Experiment.experiment_id == experiment_id)
        exp = (await db.execute(stmt)).scalar_one_or_none()
        if not exp:
            raise ValueError(f"Experiment {experiment_id} not found.")

        simulator = SyntheticWorld(seed=100)
        now = datetime.now(timezone.utc)

        control_conversions = 0
        variant_conversions = 0

        # Simulate sample_size_per_arm customers for CONTROL and VARIANT
        for i in range(sample_size_per_arm):
            # CONTROL customer
            c_id_ctrl = f"cust_ctrl_{i:04d}"
            c_outcome = simulator.simulate_customer_interaction(
                customer_id=c_id_ctrl,
                segment=exp.target_segment_id,
                cart_value=5500.0,
                experiment_type=exp.type,
                variant_assigned="CONTROL",
                variant_config=exp.control_definition
            )
            if c_outcome.checkout_completed:
                control_conversions += 1
            
            db.add(ExperimentEvent(
                experiment_id=exp.experiment_id,
                customer_id=c_id_ctrl,
                variant_name="CONTROL",
                event_type="checkout_complete" if c_outcome.checkout_completed else "checkout_failed",
                metric_value=c_outcome.final_amount,
                created_at=now
            ))

            # VARIANT customer
            c_id_var = f"cust_var_{i:04d}"
            v_outcome = simulator.simulate_customer_interaction(
                customer_id=c_id_var,
                segment=exp.target_segment_id,
                cart_value=5500.0,
                experiment_type=exp.type,
                variant_assigned="VARIANT",
                variant_config=exp.variant_definition
            )
            if v_outcome.checkout_completed:
                variant_conversions += 1

            db.add(ExperimentEvent(
                experiment_id=exp.experiment_id,
                customer_id=c_id_var,
                variant_name="VARIANT",
                event_type="checkout_complete" if v_outcome.checkout_completed else "checkout_failed",
                metric_value=v_outcome.final_amount,
                created_at=now
            ))

        await db.flush()

        # Compute Statistical Evaluation
        discount_val = float(exp.variant_definition.get("discount_percent", 0.0)) * 55.0 # e.g. 10% of ₹5500 = ₹550
        eval_data = StatisticalEvaluator.evaluate_experiment_results(
            experiment_id=exp.experiment_id,
            control_conversions=control_conversions,
            control_sample_size=sample_size_per_arm,
            variant_conversions=variant_conversions,
            variant_sample_size=sample_size_per_arm,
            average_order_value=5500.0,
            average_margin=0.35,
            discount_per_order=discount_val
        )

        res_record = ExperimentResult(
            experiment_id=exp.experiment_id,
            control_sample_size=eval_data["control_sample_size"],
            variant_sample_size=eval_data["variant_sample_size"],
            control_metric=eval_data["control_metric"],
            variant_metric=eval_data["variant_metric"],
            absolute_uplift=eval_data["absolute_uplift"],
            relative_uplift=eval_data["relative_uplift"],
            p_value=eval_data["p_value"],
            confidence_interval_low=eval_data["confidence_interval_low"],
            confidence_interval_high=eval_data["confidence_interval_high"],
            is_statistically_significant=eval_data["is_statistically_significant"],
            incremental_revenue=eval_data["incremental_revenue"],
            incremental_profit=eval_data["incremental_profit"],
            roi=eval_data["roi"],
            summary=eval_data["summary"],
            evaluated_at=now
        )
        db.add(res_record)
        exp.status = "COMPLETED"
        await db.commit()
        await db.refresh(res_record)

        return ExperimentResultResponse.model_validate(res_record)
