from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

class ExperimentProposal(BaseModel):
    merchant_id: str
    opportunity_id: Optional[str] = None
    hypothesis_id: Optional[str] = None
    name: str
    type: str = Field(..., description="Experiment type: payment_optimization, checkout_optimization, discount_optimization, upsell_optimization")
    target_segment_id: str
    hypothesis: str
    control_definition: Dict[str, Any]
    variant_definition: Dict[str, Any]
    traffic_percentage: float = Field(20.0, ge=1.0, le=100.0)
    duration_days: int = Field(7, ge=1, le=30)
    primary_metric: str = "conversion_rate"
    budget: float = 0.0
    risk_level: str = "low"
    expected_profit: float = 0.0

class ExperimentResponse(ExperimentProposal):
    experiment_id: str
    status: str
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

class ExperimentResultResponse(BaseModel):
    result_id: str
    experiment_id: str
    control_sample_size: int
    variant_sample_size: int
    control_metric: float
    variant_metric: float
    absolute_uplift: float
    relative_uplift: float
    p_value: float
    confidence_interval_low: float
    confidence_interval_high: float
    is_statistically_significant: bool
    incremental_revenue: float
    incremental_profit: float
    roi: float
    summary: str
    evaluated_at: datetime

    model_config = {"from_attributes": True}
