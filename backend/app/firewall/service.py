import uuid
import logging
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.models import MerchantPolicy, FirewallDecision, AuditLog
from app.schemas.experiment import ExperimentProposal
from app.schemas.firewall import FirewallDecisionResponse, FirewallRuleEvaluation

logger = logging.getLogger("growthos.firewall")

class AgentFirewall:
    """
    Deterministic Agent Firewall Service.
    
    NON-NEGOTIABLE SAFETY PRINCIPLES:
    - Never uses an LLM to judge financial policy or authorization.
    - Fails CLOSED if error, corrupt proposal, or missing policy.
    - Enforces merchant limits: max discount %, min margin %, traffic caps, budget caps, approval thresholds.
    """

    @staticmethod
    async def evaluate_proposal(
        db: AsyncSession,
        merchant_id: str,
        proposal: ExperimentProposal
    ) -> FirewallDecisionResponse:
        proposal_id = f"prop_{uuid.uuid4().hex[:12]}"
        now = datetime.now(timezone.utc)
        
        # 1. Fetch Merchant Policy
        stmt = select(MerchantPolicy).where(MerchantPolicy.merchant_id == merchant_id).order_by(MerchantPolicy.version.desc())
        policy = (await db.execute(stmt)).scalars().first()

        rules_evaluated: List[FirewallRuleEvaluation] = []
        is_blocked = False
        requires_human_review = False

        if not policy:
            logger.warning(f"Firewall fail-closed: No active policy found for merchant {merchant_id}.")
            is_blocked = True
            rules_evaluated.append(FirewallRuleEvaluation(
                rule="POLICY_EXISTS",
                passed=False,
                requested=None,
                allowed=None,
                message="Merchant policy not found; failing closed for safety."
            ))
        else:
            # Rule 1: Maximum Discount Check
            discount_requested = 0.0
            if proposal.type == "discount_optimization" or "discount_percent" in proposal.variant_definition:
                discount_requested = float(proposal.variant_definition.get("discount_percent", 0.0))

            if discount_requested > policy.max_discount_percent:
                is_blocked = True
                rules_evaluated.append(FirewallRuleEvaluation(
                    rule="MAX_DISCOUNT",
                    passed=False,
                    requested=f"{discount_requested}%",
                    allowed=f"{policy.max_discount_percent}%",
                    message=f"Requested discount of {discount_requested}% exceeds maximum merchant policy limit of {policy.max_discount_percent}%."
                ))
            else:
                rules_evaluated.append(FirewallRuleEvaluation(
                    rule="MAX_DISCOUNT",
                    passed=True,
                    requested=f"{discount_requested}%",
                    allowed=f"{policy.max_discount_percent}%",
                    message="Discount request complies with merchant policy limits."
                ))

            # Rule 2: Minimum Margin Floor Check
            estimated_margin = float(proposal.variant_definition.get("expected_margin_percent", 35.0))
            if discount_requested > 0:
                estimated_margin -= discount_requested

            if estimated_margin < policy.minimum_margin_percent:
                is_blocked = True
                rules_evaluated.append(FirewallRuleEvaluation(
                    rule="MIN_MARGIN",
                    passed=False,
                    requested=f"{estimated_margin:.1f}% net margin",
                    allowed=f"{policy.minimum_margin_percent}% floor",
                    message=f"Estimated net margin {estimated_margin:.1f}% violates minimum margin floor of {policy.minimum_margin_percent}%."
                ))
            else:
                rules_evaluated.append(FirewallRuleEvaluation(
                    rule="MIN_MARGIN",
                    passed=True,
                    requested=f"{estimated_margin:.1f}% net margin",
                    allowed=f"{policy.minimum_margin_percent}% floor",
                    message="Margin floor requirement satisfied."
                ))

            # Rule 3: Traffic Allocation Cap
            if proposal.traffic_percentage > policy.max_traffic_percent:
                is_blocked = True
                rules_evaluated.append(FirewallRuleEvaluation(
                    rule="MAX_TRAFFIC",
                    passed=False,
                    requested=f"{proposal.traffic_percentage}%",
                    allowed=f"{policy.max_traffic_percent}%",
                    message=f"Requested traffic allocation of {proposal.traffic_percentage}% exceeds maximum allowed limit of {policy.max_traffic_percent}%."
                ))
            else:
                rules_evaluated.append(FirewallRuleEvaluation(
                    rule="MAX_TRAFFIC",
                    passed=True,
                    requested=f"{proposal.traffic_percentage}%",
                    allowed=f"{policy.max_traffic_percent}%",
                    message="Traffic allocation complies with policy caps."
                ))

            # Rule 4: Financial Exposure & Human Approval Threshold
            if proposal.expected_profit < 0:
                is_blocked = True
                rules_evaluated.append(FirewallRuleEvaluation(
                    rule="EXPECTED_PROFIT",
                    passed=False,
                    requested=f"₹{proposal.expected_profit:,.2f}",
                    allowed="> ₹0.00",
                    message="Proposal is estimated to generate negative incremental profit."
                ))
            elif proposal.expected_profit > policy.approval_threshold or proposal.budget > policy.approval_threshold:
                requires_human_review = True
                rules_evaluated.append(FirewallRuleEvaluation(
                    rule="HUMAN_APPROVAL_THRESHOLD",
                    passed=True,
                    requested=f"₹{proposal.expected_profit:,.2f} profit / ₹{proposal.budget:,.2f} budget",
                    allowed=f"<= ₹{policy.approval_threshold:,.2f} autonomous",
                    message=f"Financial impact exceeds autonomous threshold of ₹{policy.approval_threshold:,.2f}; human review required."
                ))

        # Final Decision determination
        if is_blocked:
            decision = "BLOCK"
            auth_token = None
            expires_at = None
        elif requires_human_review:
            decision = "HUMAN_REVIEW"
            auth_token = None
            expires_at = None
        else:
            decision = "APPROVE"
            auth_token = f"auth_tok_{uuid.uuid4().hex}"
            expires_at = now + timedelta(hours=24)

        # Persist Firewall Decision in Database
        fw_record = FirewallDecision(
            merchant_id=merchant_id,
            proposal_id=proposal_id,
            decision=decision,
            requested_action=proposal.model_dump(),
            rules_evaluated=[r.model_dump() for r in rules_evaluated],
            policy_version=policy.version if policy else 0,
            auth_token=auth_token,
            expires_at=expires_at,
            created_at=now
        )
        db.add(fw_record)

        # Create Immutable Audit Log Record
        audit_log = AuditLog(
            merchant_id=merchant_id,
            correlation_id=proposal_id,
            actor="AgentFirewall",
            action="EVALUATE_PROPOSAL",
            input_data={"proposal_name": proposal.name, "type": proposal.type},
            evidence_data={"rules_evaluated": [r.model_dump() for r in rules_evaluated]},
            decision_result={"decision": decision, "auth_token": auth_token},
            created_at=now
        )
        db.add(audit_log)
        await db.commit()

        return FirewallDecisionResponse(
            decision_id=fw_record.decision_id,
            merchant_id=merchant_id,
            proposal_id=proposal_id,
            decision=decision,
            requested_action=proposal.model_dump(),
            rules_evaluated=rules_evaluated,
            policy_version=policy.version if policy else 0,
            auth_token=auth_token,
            expires_at=expires_at,
            created_at=now
        )
