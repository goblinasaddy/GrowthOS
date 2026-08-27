import logging
from app.schemas.opportunity import OpportunityCreate

logger = logging.getLogger("growthos.ranking")

def calculate_opportunity_score(
    estimated_profit: float,
    confidence: float,
    evidence_quality: float = 0.85,
    actionability: float = 0.90,
    risk: float = 0.10,
    effort: float = 1.0
) -> float:
    """
    Authoritative Bounded Opportunity Ranking Formula:
    
    Opportunity Score =
        ExpectedProfit
        × Confidence (0.0 to 1.0)
        × EvidenceQuality (0.0 to 1.0)
        × Actionability (0.0 to 1.0)
        × (1.0 - Risk) (Risk in 0.0 to 1.0)
        ÷ Effort (Effort >= 1.0)

    Guarantees strict bounded safety.
    """
    # Enforce strict bounds
    conf = max(0.0, min(1.0, float(confidence)))
    ev_qual = max(0.0, min(1.0, float(evidence_quality)))
    act = max(0.0, min(1.0, float(actionability)))
    r_val = max(0.0, min(1.0, float(risk)))
    eff = max(1.0, float(effort))

    profit_factor = max(0.0, float(estimated_profit))
    risk_multiplier = max(0.0, 1.0 - r_val)

    score = (profit_factor * conf * ev_qual * act * risk_multiplier) / eff
    return round(score, 2)
