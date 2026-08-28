import uuid
import logging
from typing import Dict, Any, List, Optional, TypedDict
from sqlalchemy.ext.asyncio import AsyncSession
from langgraph.graph import StateGraph, START, END
from app.agent.tools import GrowthScientistTools
from app.schemas.experiment import ExperimentProposal
from app.database.models import AgentRun, AuditLog

logger = logging.getLogger("growthos.agent.graph")

class AgentState(TypedDict):
    merchant_id: str
    correlation_id: str
    objective: str
    current_opportunity: Optional[Dict[str, Any]]
    evidence: Optional[Dict[str, Any]]
    hypothesis: Optional[str]
    economic_estimate: Optional[Dict[str, Any]]
    experiment_proposal: Optional[Dict[str, Any]]
    firewall_decision: Optional[Dict[str, Any]]
    execution_result: Optional[Dict[str, Any]]
    experiment_result: Optional[Dict[str, Any]]
    final_recommendation: Optional[str]
    status: str
    activity_log: List[Dict[str, Any]]
    requested_discount_percent: Optional[float]
    requested_traffic_percent: Optional[float]
    requested_opp_type: Optional[str]
    adaptation_count: Optional[int]
    enable_adaptive_recovery: Optional[bool]

class GrowthScientistGraph:
    """
    LangGraph Growth Scientist Workflow Manager.
    
    Loop:
    load_context
    → discover_or_select_opportunity
    → investigate_evidence
    → generate_hypothesis
    → estimate_economic_impact
    → design_experiment
    → firewall_check
       ├─ BLOCK (if recovery enabled & count < 1) → adapt_proposal → estimate_economic_impact
       ├─ BLOCK (final) → explain_block
       ├─ HUMAN_REVIEW → await_approval
       └─ APPROVE → execute_experiment
            → evaluate_outcomes
            → learn_and_recommend
    """
    def __init__(self, db: AsyncSession):
        self.db = db
        self.graph = self._build_graph()

    def _build_graph(self):
        builder = StateGraph(AgentState)

        # Define Nodes
        builder.add_node("load_context", self.node_load_context)
        builder.add_node("discover_opportunity", self.node_discover_opportunity)
        builder.add_node("investigate_evidence", self.node_investigate_evidence)
        builder.add_node("generate_hypothesis", self.node_generate_hypothesis)
        builder.add_node("estimate_economic_impact", self.node_estimate_economic_impact)
        builder.add_node("design_experiment", self.node_design_experiment)
        builder.add_node("firewall_check", self.node_firewall_check)
        builder.add_node("adapt_proposal", self.node_adapt_proposal)
        builder.add_node("explain_block", self.node_explain_block)
        builder.add_node("execute_experiment", self.node_execute_experiment)
        builder.add_node("evaluate_outcomes", self.node_evaluate_outcomes)
        builder.add_node("learn_and_recommend", self.node_learn_and_recommend)

        # Define Edges
        builder.add_edge(START, "load_context")
        builder.add_edge("load_context", "discover_opportunity")
        builder.add_edge("discover_opportunity", "investigate_evidence")
        builder.add_edge("investigate_evidence", "generate_hypothesis")
        builder.add_edge("generate_hypothesis", "estimate_economic_impact")
        builder.add_edge("estimate_economic_impact", "design_experiment")
        builder.add_edge("design_experiment", "firewall_check")
        builder.add_edge("adapt_proposal", "estimate_economic_impact")

        # Conditional Firewall Branching
        builder.add_conditional_edges(
            "firewall_check",
            self.route_firewall_decision,
            {
                "ADAPT": "adapt_proposal",
                "BLOCK": "explain_block",
                "APPROVE": "execute_experiment",
                "HUMAN_REVIEW": END
            }
        )

        builder.add_edge("explain_block", END)
        builder.add_edge("execute_experiment", "evaluate_outcomes")
        builder.add_edge("evaluate_outcomes", "learn_and_recommend")
        builder.add_edge("learn_and_recommend", END)

        return builder.compile()

    def route_firewall_decision(self, state: AgentState) -> str:
        fw_dec = state.get("firewall_decision", {})
        decision = fw_dec.get("decision", "BLOCK")
        count = int(state.get("adaptation_count") or 0)
        recovery_enabled = bool(state.get("enable_adaptive_recovery", False))
        
        if decision == "BLOCK" and recovery_enabled and count < 1:
            logger.info("Firewall decision BLOCKED. Routing to adapt_proposal node for dynamic recovery.")
            return "ADAPT"

        logger.info(f"Firewall routing decision: {decision}")
        return decision

    # Node Implementations
    async def node_load_context(self, state: AgentState) -> Dict[str, Any]:
        logger.info("Agent Step: load_context")
        log_entry = {"timestamp": "14:32:00", "step": "load_context", "message": f"Loaded merchant context for {state['merchant_id']}"}
        return {"status": "INVESTIGATING", "activity_log": state.get("activity_log", []) + [log_entry]}

    async def node_discover_opportunity(self, state: AgentState) -> Dict[str, Any]:
        logger.info("Agent Step: discover_opportunity")
        opps = await GrowthScientistTools.discover_opportunities(self.db, state["merchant_id"])
        
        req_type = state.get("requested_opp_type")
        if req_type:
            matching = [o for o in opps if o.get("type") == req_type]
            top_opp = matching[0] if matching else (opps[0] if opps else None)
        else:
            top_opp = opps[0] if opps else None
        
        log_entry = {
            "timestamp": "14:32:01",
            "step": "discover_opportunity",
            "message": f"Discovered opportunity: {top_opp['observation'] if top_opp else 'No opportunities found'}"
        }
        return {"current_opportunity": top_opp, "activity_log": state["activity_log"] + [log_entry]}

    async def node_investigate_evidence(self, state: AgentState) -> Dict[str, Any]:
        logger.info("Agent Step: investigate_evidence")
        opp = state.get("current_opportunity", {})
        seg_id = opp.get("segment_id", "mobile_returning_high_value")
        
        pay_stats = await GrowthScientistTools.get_payment_performance(self.db, state["merchant_id"], segment_id=seg_id)
        conv_stats = await GrowthScientistTools.get_conversion_metrics(self.db, state["merchant_id"], segment_id=seg_id)
        
        evidence = {
            "payment_performance": pay_stats,
            "conversion_metrics": conv_stats
        }
        
        log_entry = {
            "timestamp": "14:32:02",
            "step": "investigate_evidence",
            "message": f"Retrieved payment and conversion evidence for segment {seg_id}"
        }
        return {"evidence": evidence, "activity_log": state["activity_log"] + [log_entry]}

    async def node_generate_hypothesis(self, state: AgentState) -> Dict[str, Any]:
        logger.info("Agent Step: generate_hypothesis")
        opp = state.get("current_opportunity", {})
        opp_type = opp.get("type", "payment_optimization")
        
        if opp_type == "payment_optimization":
            hypothesis = "Prioritizing UPI over Card during mobile checkout will decrease payment authorization failures and increase checkout conversion rate."
        elif opp_type == "discount_optimization" or opp_type == "discount_efficiency":
            hypothesis = "Offering a targeted 10% discount to cart abandoners will increase conversion without compromising gross margin."
        else:
            hypothesis = "Targeted experiment intervention will increase profitable conversion."
            
        log_entry = {
            "timestamp": "14:32:04",
            "step": "generate_hypothesis",
            "message": f"Generated hypothesis: {hypothesis}"
        }
        return {"hypothesis": hypothesis, "activity_log": state["activity_log"] + [log_entry]}

    async def node_estimate_economic_impact(self, state: AgentState) -> Dict[str, Any]:
        logger.info("Agent Step: estimate_economic_impact")
        opp = state.get("current_opportunity", {})
        opp_type = opp.get("type", "payment_optimization")
        
        if opp_type == "payment_optimization":
            est = GrowthScientistTools.calculate_economic_impact(
                experiment_type="payment_optimization",
                target_traffic_count=5000,
                baseline_conversion=0.0312,
                expected_conversion_uplift_percent=17.9,
                average_order_value=5500.0,
                average_margin_percent=35.0
            )
        elif opp_type == "discount_optimization" or opp_type == "discount_efficiency":
            # Check requested discount percent in state or fallback
            discount_pct = float(state.get("requested_discount_percent", 10.0))
            est = GrowthScientistTools.calculate_economic_impact(
                experiment_type="discount_optimization",
                target_traffic_count=5000,
                baseline_conversion=0.0410,
                expected_conversion_uplift_percent=40.0 if discount_pct <= 10.0 else 15.0,
                average_order_value=4000.0,
                average_margin_percent=35.0,
                discount_percent=discount_pct
            )
        else:
            est = GrowthScientistTools.calculate_economic_impact(
                experiment_type="payment_optimization",
                target_traffic_count=5000,
                baseline_conversion=0.045,
                expected_conversion_uplift_percent=10.0,
                average_order_value=5000.0
            )
            
        log_entry = {
            "timestamp": "14:32:05",
            "step": "estimate_economic_impact",
            "message": f"Estimated economic impact: Expected Incremental Profit = ₹{est['expected_incremental_profit']:,.2f}"
        }
        return {"economic_estimate": est, "activity_log": state["activity_log"] + [log_entry]}

    async def node_design_experiment(self, state: AgentState) -> Dict[str, Any]:
        logger.info("Agent Step: design_experiment")
        opp = state.get("current_opportunity", {})
        opp_type = opp.get("type", "payment_optimization")
        est = state.get("economic_estimate", {})
        discount_pct = float(state.get("requested_discount_percent", 0.0))
        
        if discount_pct > 0.0:
            opp_type = "discount_optimization"
            name = f"Targeted {discount_pct:.1f}% Cart Recovery Discount"
            ctrl_def = {"discount_percent": 0.0}
            var_def = {"discount_percent": discount_pct, "expected_margin_percent": 35.0}
        elif opp_type == "payment_optimization":
            name = "UPI-First Mobile Checkout Priority"
            ctrl_def = {"ordering": "card_first"}
            var_def = {"ordering": "upi_first"}
        else:
            name = f"Targeted {discount_pct:.1f}% Cart Recovery Discount"
            ctrl_def = {"discount_percent": 0.0}
            var_def = {"discount_percent": discount_pct, "expected_margin_percent": 35.0}
            
        proposal = ExperimentProposal(
            merchant_id=state["merchant_id"],
            opportunity_id=opp.get("opportunity_id") if opp else None,
            name=name,
            type=opp_type,
            target_segment_id=opp.get("segment_id", "mobile_returning_high_value") if opp else "mobile_returning_high_value",
            hypothesis=state.get("hypothesis", ""),
            control_definition=ctrl_def,
            variant_definition=var_def,
            traffic_percentage=float(state.get("requested_traffic_percent", 20.0)),
            duration_days=7,
            budget=5000.0,
            expected_profit=float(est.get("expected_incremental_profit", 15000.0))
        )
        
        log_entry = {
            "timestamp": "14:32:05",
            "step": "design_experiment",
            "message": f"Designed experiment proposal: {proposal.name}"
        }
        return {"experiment_proposal": proposal.model_dump(), "activity_log": state["activity_log"] + [log_entry]}

    async def node_firewall_check(self, state: AgentState) -> Dict[str, Any]:
        logger.info("Agent Step: firewall_check")
        proposal_dict = state["experiment_proposal"]
        proposal = ExperimentProposal.model_validate(proposal_dict)
        
        fw_res = await GrowthScientistTools.evaluate_firewall(self.db, state["merchant_id"], proposal)
        logger.info(f"Firewall result returned: {fw_res}")
        
        log_entry = {
            "timestamp": "14:32:06",
            "step": "firewall_check",
            "message": f"Firewall Decision: {fw_res['decision']}"
        }
        return {"firewall_decision": fw_res, "status": fw_res["decision"], "activity_log": state["activity_log"] + [log_entry]}

    async def node_explain_block(self, state: AgentState) -> Dict[str, Any]:
        logger.info("Agent Step: explain_block")
        fw = state["firewall_decision"]
        failed_rules = [r for r in fw.get("rules_evaluated", []) if not r.get("passed")]
        
        explanation = f"Experiment proposal BLOCKED by Agent Firewall. Reasons: {', '.join([r['message'] for r in failed_rules])}"
        
        log_entry = {
            "timestamp": "14:32:06",
            "step": "explain_block",
            "message": explanation
        }
        return {"final_recommendation": explanation, "status": "BLOCKED", "activity_log": state["activity_log"] + [log_entry]}

    async def node_adapt_proposal(self, state: AgentState) -> Dict[str, Any]:
        logger.info("Agent Step: adapt_proposal (Dynamic Agent Recovery Loop)")
        fw = state.get("firewall_decision", {})
        rules = fw.get("rules_evaluated", [])
        
        # Extract violated policy constraints dynamically
        failed_rules = [r for r in rules if not r.get("passed")]
        
        adapted_discount = 8.0 # default baseline
        for r in failed_rules:
            if r.get("rule") == "MAX_DISCOUNT":
                allowed_val = str(r.get("allowed", "10.0%")).replace("%", "").strip()
                try:
                    policy_ceiling = float(allowed_val)
                    # Dynamically compute compliant discount: 2% below policy ceiling
                    adapted_discount = max(1.0, policy_ceiling - 2.0)
                except ValueError:
                    adapted_discount = 8.0

        logger.info(f"Agent dynamically adapted proposal based on Firewall policy constraint: requested discount set to {adapted_discount:.1f}%")
        
        count = int(state.get("adaptation_count") or 0) + 1
        log_entry = {
            "timestamp": "14:32:06",
            "step": "adapt_proposal",
            "message": f"Agent Firewall rejected initial proposal ({', '.join([r['message'] for r in failed_rules])}). Dynamically adapted requested discount to compliant {adapted_discount:.1f}% based on policy constraint."
        }
        
        return {
            "requested_discount_percent": adapted_discount,
            "adaptation_count": count,
            "activity_log": state["activity_log"] + [log_entry]
        }

    async def node_execute_experiment(self, state: AgentState) -> Dict[str, Any]:
        logger.info("Agent Step: execute_experiment")
        fw = state["firewall_decision"]
        proposal = ExperimentProposal.model_validate(state["experiment_proposal"])
        auth_token = fw["auth_token"]
        
        exec_res = await GrowthScientistTools.execute_experiment(self.db, state["merchant_id"], proposal, auth_token)
        
        if exec_res.get("status") == "ALREADY_UNDER_EXPERIMENT":
            msg = f"Equivalent active experiment {exec_res['experiment_id']} is already running for target segment '{proposal.target_segment_id}'. Re-using active experiment."
        else:
            msg = f"Experiment {exec_res['experiment_id']} launched successfully."
            
        log_entry = {
            "timestamp": "14:32:07",
            "step": "execute_experiment",
            "message": msg
        }
        return {"execution_result": exec_res, "activity_log": state["activity_log"] + [log_entry]}

    async def node_evaluate_outcomes(self, state: AgentState) -> Dict[str, Any]:
        logger.info("Agent Step: evaluate_outcomes")
        exec_res = state["execution_result"]
        exp_id = exec_res["experiment_id"]
        
        eval_res = await GrowthScientistTools.evaluate_experiment_results(self.db, exp_id)
        
        log_entry = {
            "timestamp": "14:32:10",
            "step": "evaluate_outcomes",
            "message": f"Evaluated outcomes: Uplift = +{eval_res['relative_uplift']*100:.1f}%, Incremental Profit = ₹{eval_res['incremental_profit']:,.2f}"
        }
        return {"experiment_result": eval_res, "activity_log": state["activity_log"] + [log_entry]}

    async def node_learn_and_recommend(self, state: AgentState) -> Dict[str, Any]:
        logger.info("Agent Step: learn_and_recommend")
        res = state["experiment_result"]
        
        recommendation = f"Experiment successful! {res['summary']} Recommend full rollout to segment."
        
        log_entry = {
            "timestamp": "14:32:12",
            "step": "learn_and_recommend",
            "message": recommendation
        }
        return {"final_recommendation": recommendation, "status": "COMPLETED", "activity_log": state["activity_log"] + [log_entry]}

    async def run(
        self,
        merchant_id: str,
        requested_discount_percent: float = 0.0,
        requested_traffic_percent: float = 20.0,
        requested_opp_type: Optional[str] = None,
        enable_adaptive_recovery: bool = False
    ) -> Dict[str, Any]:
        correlation_id = f"growth_run_{uuid.uuid4().hex[:12]}"
        
        initial_state: AgentState = {
            "merchant_id": merchant_id,
            "correlation_id": correlation_id,
            "objective": "Discover and execute safe merchant growth opportunities",
            "current_opportunity": None,
            "evidence": None,
            "hypothesis": None,
            "economic_estimate": None,
            "experiment_proposal": None,
            "firewall_decision": None,
            "execution_result": None,
            "experiment_result": None,
            "final_recommendation": None,
            "status": "RUNNING",
            "activity_log": [],
            "requested_discount_percent": requested_discount_percent,
            "requested_traffic_percent": requested_traffic_percent,
            "requested_opp_type": requested_opp_type,
            "adaptation_count": 0,
            "enable_adaptive_recovery": enable_adaptive_recovery
        }

        # Save run record
        run_record = AgentRun(
            merchant_id=merchant_id,
            correlation_id=correlation_id,
            status="RUNNING",
            current_step="start",
            state_data={}
        )
        self.db.add(run_record)
        await self.db.commit()

        final_state = await self.graph.ainvoke(initial_state)

        run_record.status = final_state.get("status", "COMPLETED")
        run_record.state_data = {
            "status": final_state.get("status"),
            "recommendation": final_state.get("final_recommendation"),
            "activity_log": final_state.get("activity_log")
        }
        await self.db.commit()

        return final_state
