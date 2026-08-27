import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from sqlalchemy import (
    String, Float, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Enum as SQLEnum
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

class Merchant(Base):
    __tablename__ = "merchants"
    
    merchant_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"mer_{uuid.uuid4().hex[:12]}")
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)
    
    policies = relationship("MerchantPolicy", back_populates="merchant", cascade="all, delete-orphan")

class MerchantPolicy(Base):
    __tablename__ = "merchant_policies"
    
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"pol_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), ForeignKey("merchants.merchant_id"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1)
    
    max_discount_percent: Mapped[float] = mapped_column(Float, default=10.0) # e.g. 10.0 = 10%
    max_experiment_budget: Mapped[float] = mapped_column(Float, default=50000.0) # e.g. ₹50,000
    max_traffic_percent: Mapped[float] = mapped_column(Float, default=30.0) # e.g. 30%
    max_experiment_duration_days: Mapped[int] = mapped_column(Integer, default=14)
    minimum_margin_percent: Mapped[float] = mapped_column(Float, default=10.0) # e.g. 10% margin floor
    max_autonomous_exposure: Mapped[float] = mapped_column(Float, default=100000.0)
    approval_threshold: Mapped[float] = mapped_column(Float, default=25000.0) # financial impact requiring human review
    allowed_experiment_types: Mapped[List[str]] = mapped_column(JSON, default=lambda: [
        "payment_optimization", "checkout_optimization", "discount_optimization", "upsell_optimization"
    ])
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)
    
    merchant = relationship("Merchant", back_populates="policies")

class Customer(Base):
    __tablename__ = "customers"
    
    customer_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"cust_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), ForeignKey("merchants.merchant_id"), nullable=False, index=True)
    signup_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    segment: Mapped[str] = mapped_column(String(64), default="new_user", index=True) # e.g., mobile_returning_high_value
    location: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    device: Mapped[str] = mapped_column(String(32), default="mobile")
    customer_type: Mapped[str] = mapped_column(String(32), default="returning") # new vs returning
    lifetime_value: Mapped[float] = mapped_column(Float, default=0.0)
    purchase_count: Mapped[int] = mapped_column(Integer, default=0)

class Product(Base):
    __tablename__ = "products"
    
    product_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"prod_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), ForeignKey("merchants.merchant_id"), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    cost: Mapped[float] = mapped_column(Float, nullable=False)
    margin: Mapped[float] = mapped_column(Float, nullable=False) # e.g. 0.35 for 35%
    inventory: Mapped[int] = mapped_column(Integer, default=100)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

class Session(Base):
    __tablename__ = "sessions"
    
    session_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"sess_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    customer_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    device: Mapped[str] = mapped_column(String(32), default="mobile")
    cart_created: Mapped[bool] = mapped_column(Boolean, default=False)
    checkout_started: Mapped[bool] = mapped_column(Boolean, default=False)
    checkout_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    cart_value: Mapped[float] = mapped_column(Float, default=0.0)
    duration_seconds: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)

class Order(Base):
    __tablename__ = "orders"
    
    order_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"order_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    customer_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    session_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    items: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list) # [{product_id, quantity, unit_price}]
    cart_value: Mapped[float] = mapped_column(Float, nullable=False)
    discount_amount: Mapped[float] = mapped_column(Float, default=0.0)
    final_amount: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="created") # created, paid, failed, canceled
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)

class Payment(Base):
    __tablename__ = "payments"
    
    payment_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"pay_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    order_id: Mapped[str] = mapped_column(String(64), ForeignKey("orders.order_id"), nullable=False, index=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    method: Mapped[str] = mapped_column(String(32), nullable=False) # upi, card, netbanking, wallet, cod
    status: Mapped[str] = mapped_column(String(32), nullable=False) # captured, failed, pending
    failure_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    razorpay_payment_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)

class Opportunity(Base):
    __tablename__ = "opportunities"
    
    opportunity_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"opp_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    type: Mapped[str] = mapped_column(String(64), nullable=False) # payment_optimization, checkout_dropoff, discount_efficiency, upsell, segment_performance, revenue_recovery
    segment_id: Mapped[str] = mapped_column(String(64), nullable=False)
    observation: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_summary: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    root_cause_hypothesis: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    proposed_interventions: Mapped[List[str]] = mapped_column(JSON, default=list)
    estimated_revenue: Mapped[float] = mapped_column(Float, default=0.0)
    estimated_profit: Mapped[float] = mapped_column(Float, default=0.0)
    confidence: Mapped[float] = mapped_column(Float, default=0.0) # 0.0 - 1.0
    risk: Mapped[float] = mapped_column(Float, default=0.0) # 0.0 - 1.0
    effort: Mapped[float] = mapped_column(Float, default=1.0) # >= 1.0
    score: Mapped[float] = mapped_column(Float, default=0.0) # bounded score
    status: Mapped[str] = mapped_column(String(32), default="DETECTED") # DETECTED, INVESTIGATING, EXPERIMENT_PROPOSED, EXPERIMENT_RUNNING, SUCCESSFUL, FAILED, CAPTURED
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

class Experiment(Base):
    __tablename__ = "experiments"
    
    experiment_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"exp_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    opportunity_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    hypothesis_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(64), nullable=False)
    target_segment_id: Mapped[str] = mapped_column(String(64), nullable=False)
    hypothesis: Mapped[str] = mapped_column(Text, nullable=False)
    control_definition: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    variant_definition: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    traffic_percentage: Mapped[float] = mapped_column(Float, default=20.0)
    duration_days: Mapped[int] = mapped_column(Integer, default=7)
    status: Mapped[str] = mapped_column(String(32), default="DRAFT") # DRAFT, FIREWALL_REVIEW, PENDING_APPROVAL, APPROVED, RUNNING, PAUSED, COMPLETED, EVALUATED, ROLLED_OUT, STOPPED, BLOCKED
    start_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    primary_metric: Mapped[str] = mapped_column(String(64), default="conversion_rate")
    budget: Mapped[float] = mapped_column(Float, default=0.0)
    risk_level: Mapped[str] = mapped_column(String(32), default="low")
    expected_profit: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

class ExperimentAssignment(Base):
    __tablename__ = "experiment_assignments"
    
    assignment_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"asgn_{uuid.uuid4().hex[:12]}")
    experiment_id: Mapped[str] = mapped_column(String(64), ForeignKey("experiments.experiment_id"), nullable=False, index=True)
    customer_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    variant_name: Mapped[str] = mapped_column(String(32), nullable=False) # CONTROL vs VARIANT
    assigned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

class ExperimentEvent(Base):
    __tablename__ = "experiment_events"
    
    event_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"expev_{uuid.uuid4().hex[:12]}")
    experiment_id: Mapped[str] = mapped_column(String(64), ForeignKey("experiments.experiment_id"), nullable=False, index=True)
    customer_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    variant_name: Mapped[str] = mapped_column(String(32), nullable=False)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False) # exposure, checkout_complete, purchase, revenue
    metric_value: Mapped[float] = mapped_column(Float, default=0.0)
    event_data: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)

class ExperimentResult(Base):
    __tablename__ = "experiment_results"
    
    result_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"res_{uuid.uuid4().hex[:12]}")
    experiment_id: Mapped[str] = mapped_column(String(64), ForeignKey("experiments.experiment_id"), nullable=False, index=True)
    control_sample_size: Mapped[int] = mapped_column(Integer, default=0)
    variant_sample_size: Mapped[int] = mapped_column(Integer, default=0)
    control_metric: Mapped[float] = mapped_column(Float, default=0.0)
    variant_metric: Mapped[float] = mapped_column(Float, default=0.0)
    absolute_uplift: Mapped[float] = mapped_column(Float, default=0.0)
    relative_uplift: Mapped[float] = mapped_column(Float, default=0.0)
    p_value: Mapped[float] = mapped_column(Float, default=1.0)
    confidence_interval_low: Mapped[float] = mapped_column(Float, default=0.0)
    confidence_interval_high: Mapped[float] = mapped_column(Float, default=0.0)
    is_statistically_significant: Mapped[bool] = mapped_column(Boolean, default=False)
    incremental_revenue: Mapped[float] = mapped_column(Float, default=0.0)
    incremental_profit: Mapped[float] = mapped_column(Float, default=0.0)
    roi: Mapped[float] = mapped_column(Float, default=0.0)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    evaluated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

class AgentRun(Base):
    __tablename__ = "agent_runs"
    
    run_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"run_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    correlation_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), default="RUNNING") # RUNNING, COMPLETED, BLOCKED, WAITING_APPROVAL, FAILED
    current_step: Mapped[str] = mapped_column(String(64), default="init")
    state_data: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

class FirewallDecision(Base):
    __tablename__ = "firewall_decisions"
    
    decision_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"fw_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    proposal_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    decision: Mapped[str] = mapped_column(String(32), nullable=False) # APPROVE, BLOCK, HUMAN_REVIEW
    requested_action: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    rules_evaluated: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, nullable=False)
    policy_version: Mapped[int] = mapped_column(Integer, default=1)
    auth_token: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    is_consumed: Mapped[bool] = mapped_column(Boolean, default=False)
    consumed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    log_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"audit_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    correlation_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    actor: Mapped[str] = mapped_column(String(64), nullable=False) # GrowthScientist, Firewall, Merchant, System
    action: Mapped[str] = mapped_column(String(128), nullable=False)
    input_data: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    evidence_data: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    decision_result: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)

class WebhookEvent(Base):
    """
    PostgreSQL is the DURABLE source of truth for webhook idempotency.
    """
    __tablename__ = "webhook_events"
    
    event_id: Mapped[str] = mapped_column(String(128), primary_key=True) # Razorpay event_id or signature hash
    merchant_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    provider: Mapped[str] = mapped_column(String(32), default="razorpay")
    event_type: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    payload: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    processed: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    processed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
