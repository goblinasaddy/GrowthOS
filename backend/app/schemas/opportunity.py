from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator

class OpportunityBase(BaseModel):
    merchant_id: str
    type: str = Field(..., description="Opportunity family e.g. payment_optimization, checkout_dropoff")
    segment_id: str
    observation: str
    evidence_summary: Dict[str, Any] = Field(default_factory=dict)
    root_cause_hypothesis: Optional[str] = None
    proposed_interventions: List[str] = Field(default_factory=list)
    estimated_revenue: float = 0.0
    estimated_profit: float = 0.0
    confidence: float = Field(0.0, ge=0.0, le=1.0)
    risk: float = Field(0.0, ge=0.0, le=1.0)
    effort: float = Field(1.0, ge=1.0)
    
    @field_validator("confidence", "risk")
    @classmethod
    def validate_bounded_unit(cls, v: float) -> float:
        return max(0.0, min(1.0, float(v)))

    @field_validator("effort")
    @classmethod
    def validate_effort_min(cls, v: float) -> float:
        return max(1.0, float(v))

class OpportunityCreate(OpportunityBase):
    pass

class OpportunityResponse(OpportunityBase):
    opportunity_id: str
    score: float
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
