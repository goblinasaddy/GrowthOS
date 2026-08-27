from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel

class FirewallRuleEvaluation(BaseModel):
    rule: str # MAX_DISCOUNT, MIN_MARGIN, MAX_TRAFFIC, MAX_BUDGET, FINANCIAL_EXPOSURE
    passed: bool
    requested: Any
    allowed: Any
    message: str

class FirewallDecisionResponse(BaseModel):
    decision_id: str
    merchant_id: str
    proposal_id: str
    decision: str # APPROVE, BLOCK, HUMAN_REVIEW
    requested_action: Dict[str, Any]
    rules_evaluated: List[FirewallRuleEvaluation]
    policy_version: int
    auth_token: Optional[str] = None
    expires_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}
