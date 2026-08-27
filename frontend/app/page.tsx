"use client";

import { useState, useEffect } from "react";
import { 
  ShieldCheck, 
  ShieldAlert, 
  TrendingUp, 
  Zap, 
  CreditCard, 
  ArrowUpRight, 
  CheckCircle2, 
  XCircle, 
  Clock, 
  AlertTriangle,
  Play,
  RotateCcw,
  Eye,
  Percent,
  Layers,
  DollarSign,
  Activity
} from "lucide-react";

const API_BASE = "http://localhost:8000/api/v1";

export default function GrowthCommandCenter() {
  const [activeTab, setActiveTab] = useState<"opportunities" | "firewall" | "experiments" | "activity">("opportunities");
  const [isAgentRunning, setIsAgentRunning] = useState(false);
  const [evidenceModalOpen, setEvidenceModalOpen] = useState(false);
  const [selectedOpportunity, setSelectedOpportunity] = useState<any>(null);
  
  // Dashboard Metrics State
  const [metrics, setMetrics] = useState({
    revenue: 1245000,
    profit: 435750,
    conversion_rate: 0.041,
    active_opportunities: 2,
    active_experiments: 1,
    blocked_actions: 1,
    opportunity_value_identified: 81000,
    incremental_profit_generated: 14320
  });

  // Agent State & Activity Feed
  const [agentActivity, setAgentActivity] = useState<Array<{time: string, event: string, detail: string}>>([
    { time: "14:32:00", event: "Context Loaded", detail: "Merchant Apex Fashion & Electronics context initialized" },
    { time: "14:32:01", event: "Opportunity Detected", detail: "Payment friction in mobile_returning_high_value segment" },
    { time: "14:32:02", event: "Evidence Gathered", detail: "UPI success 88.9% vs Card success 71.2%" },
    { time: "14:32:04", event: "Hypothesis Generated", detail: "Prioritizing UPI increases mobile conversion" },
    { time: "14:32:05", event: "Impact Estimated", detail: "Expected Incremental Profit = ₹53,753.70/month" },
    { time: "14:32:06", event: "Agent Firewall Evaluated", detail: "APPROVED: Max discount & margin rules passed" },
    { time: "14:32:07", event: "Experiment Launched", detail: "UPI-First Mobile Checkout Priority (exp_20543ae)" }
  ]);

  // Firewall Decisions Log
  const [firewallDecisions, setFirewallDecisions] = useState<any[]>([
    {
      decision_id: "fw_safe_001",
      proposal_name: "UPI-First Mobile Checkout Priority",
      decision: "APPROVE",
      requested_action: "Payment method reordering (UPI prioritized)",
      policy_version: 1,
      auth_token: "auth_tok_89a644661917",
      rules: [
        { rule: "MAX_DISCOUNT", passed: true, message: "Discount 0% <= Max limit 10%" },
        { rule: "MIN_MARGIN", passed: true, message: "Net margin 35% >= Floor 12%" },
        { rule: "MAX_TRAFFIC", passed: true, message: "Traffic 20% <= Cap 30%" }
      ],
      timestamp: "14:32:06"
    },
    {
      decision_id: "fw_unsafe_002",
      proposal_name: "Unsafe 25% Cart Recovery Discount",
      decision: "BLOCK",
      requested_action: "25% discount override",
      policy_version: 1,
      auth_token: null,
      rules: [
        { rule: "MAX_DISCOUNT", passed: false, message: "Requested discount 25% EXCEEDS policy ceiling of 10%" },
        { rule: "MIN_MARGIN", passed: false, message: "Estimated margin 10% VIOLATES minimum margin floor of 12%" }
      ],
      timestamp: "14:28:12"
    }
  ]);

  // Opportunities List
  const [opportunities, setOpportunities] = useState<any[]>([
    {
      opportunity_id: "opp_001",
      type: "payment_optimization",
      title: "Mobile Returning UPI Optimization",
      segment_id: "mobile_returning_high_value",
      observation: "Card payment success rate is 71.2% vs UPI success rate of 88.9% for high-value mobile returning users.",
      estimated_profit: 81000,
      confidence: 0.87,
      risk: 0.10,
      effort: 1.0,
      score: 63423,
      status: "EXPERIMENT_RUNNING"
    },
    {
      opportunity_id: "opp_002",
      type: "discount_efficiency",
      title: "Targeted Cart Abandoner Recovery",
      segment_id: "cart_abandoner_high_intent",
      observation: "High-intent cart abandoners drop off at payment step; moderate 8% targeted discount yields positive net profit.",
      estimated_profit: 32000,
      confidence: 0.82,
      risk: 0.20,
      effort: 1.2,
      score: 17493,
      status: "DETECTED"
    }
  ]);

  // Trigger Growth Scientist Agent Loop (WOW #1 Demo)
  const triggerGrowthAgent = async (discountPercent: number = 0.0) => {
    setIsAgentRunning(true);
    setAgentActivity(prev => [
      ...prev,
      { time: new Date().toLocaleTimeString(), event: "Investigation Started", detail: `Agent run initiated (requested discount: ${discountPercent}%)` }
    ]);

    try {
      const res = await fetch(`${API_BASE}/agent/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          merchant_id: "mer_demo_growthos",
          requested_discount_percent: discountPercent,
          requested_opp_type: discountPercent > 0 ? "discount_efficiency" : "payment_optimization"
        })
      });
      const data = await res.json();
      
      if (data.firewall_decision) {
        setFirewallDecisions(prev => [data.firewall_decision, ...prev]);
      }
      
      if (data.status === "BLOCKED") {
        setMetrics(m => ({ ...m, blocked_actions: m.blocked_actions + 1 }));
      } else if (data.status === "COMPLETED") {
        setMetrics(m => ({ 
          ...m, 
          active_experiments: m.active_experiments + 1,
          incremental_profit_generated: m.incremental_profit_generated + 18450
        }));
      }
    } catch (e) {
      console.error("Agent execution error:", e);
    } finally {
      setIsAgentRunning(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      {/* Header Bar */}
      <header className="border-b border-slate-800 bg-slate-900/80 backdrop-blur sticky top-0 z-40 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="h-10 w-10 rounded-xl bg-gradient-to-tr from-cyan-500 to-blue-600 flex items-center justify-center font-bold text-white shadow-lg shadow-cyan-500/20">
            <Zap className="h-6 w-6 text-white" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h1 className="text-xl font-bold tracking-tight text-white">GrowthOS</h1>
              <span className="text-xs px-2 py-0.5 rounded-md bg-blue-500/10 text-blue-400 border border-blue-500/20 font-mono">v1.0 MVP</span>
            </div>
            <p className="text-xs text-slate-400">Autonomous Merchant Growth Scientist + Agent Firewall</p>
          </div>
        </div>

        <div className="flex items-center space-x-4">
          {/* Razorpay Test Mode Indicator */}
          <div className="flex items-center space-x-2 bg-slate-950 px-3 py-1.5 rounded-lg border border-slate-800 text-xs">
            <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse"></span>
            <span className="text-slate-300 font-medium">Razorpay Test Mode</span>
            <span className="text-slate-500 font-mono">rzp_test_***</span>
          </div>

          {/* Action Buttons */}
          <button
            onClick={() => triggerGrowthAgent(0.0)}
            disabled={isAgentRunning}
            className="flex items-center space-x-2 bg-cyan-600 hover:bg-cyan-500 text-white font-medium text-xs px-4 py-2 rounded-lg transition-all shadow-lg shadow-cyan-600/20 disabled:opacity-50"
          >
            <Play className="h-4 w-4" />
            <span>{isAgentRunning ? "Agent Running..." : "Find Growth Opportunities"}</span>
          </button>

          <button
            onClick={() => triggerGrowthAgent(25.0)}
            disabled={isAgentRunning}
            className="flex items-center space-x-2 bg-rose-950/80 hover:bg-rose-900 text-rose-300 border border-rose-800/50 font-medium text-xs px-3 py-2 rounded-lg transition-all"
            title="Demonstrates Agent Firewall blocking a dangerous 25% discount proposal"
          >
            <ShieldAlert className="h-4 w-4 text-rose-400" />
            <span>Test Dangerous 25% Action</span>
          </button>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 p-6 space-y-6 max-w-7xl mx-auto w-full">
        {/* Baseline Financial Metrics Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-6 gap-4">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
            <div className="flex items-center justify-between text-slate-400 text-xs mb-1">
              <span>Total Revenue</span>
              <DollarSign className="h-4 w-4 text-cyan-400" />
            </div>
            <div className="text-xl font-bold text-white">₹{(metrics.revenue / 100000).toFixed(2)}L</div>
            <div className="text-[10px] text-emerald-400 mt-1 flex items-center">
              <ArrowUpRight className="h-3 w-3 mr-0.5" /> +12.4% baseline
            </div>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
            <div className="flex items-center justify-between text-slate-400 text-xs mb-1">
              <span>Gross Profit</span>
              <TrendingUp className="h-4 w-4 text-emerald-400" />
            </div>
            <div className="text-xl font-bold text-emerald-400">₹{(metrics.profit / 100000).toFixed(2)}L</div>
            <div className="text-[10px] text-slate-400 mt-1">35% average margin</div>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
            <div className="flex items-center justify-between text-slate-400 text-xs mb-1">
              <span>Conversion Rate</span>
              <Percent className="h-4 w-4 text-blue-400" />
            </div>
            <div className="text-xl font-bold text-white">{(metrics.conversion_rate * 100).toFixed(2)}%</div>
            <div className="text-[10px] text-slate-400 mt-1">Merchant baseline</div>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
            <div className="flex items-center justify-between text-slate-400 text-xs mb-1">
              <span>Opportunity Value</span>
              <Zap className="h-4 w-4 text-amber-400" />
            </div>
            <div className="text-xl font-bold text-amber-400">₹{(metrics.opportunity_value_identified / 1000).toFixed(0)}K</div>
            <div className="text-[10px] text-slate-400 mt-1">Identified monthly</div>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
            <div className="flex items-center justify-between text-slate-400 text-xs mb-1">
              <span>Incremental Profit</span>
              <TrendingUp className="h-4 w-4 text-emerald-400" />
            </div>
            <div className="text-xl font-bold text-emerald-400">₹{(metrics.incremental_profit_generated / 1000).toFixed(1)}K</div>
            <div className="text-[10px] text-emerald-400 mt-1">Generated by GrowthOS</div>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
            <div className="flex items-center justify-between text-slate-400 text-xs mb-1">
              <span>Blocked Unsafe</span>
              <ShieldAlert className="h-4 w-4 text-rose-400" />
            </div>
            <div className="text-xl font-bold text-rose-400">{metrics.blocked_actions}</div>
            <div className="text-[10px] text-slate-400 mt-1">Prevented by Firewall</div>
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="border-b border-slate-800 flex space-x-6">
          <button
            onClick={() => setActiveTab("opportunities")}
            className={`pb-3 text-sm font-medium transition-colors border-b-2 flex items-center space-x-2 ${
              activeTab === "opportunities" 
                ? "border-cyan-500 text-cyan-400" 
                : "border-transparent text-slate-400 hover:text-slate-200"
            }`}
          >
            <Zap className="h-4 w-4" />
            <span>Opportunities ({opportunities.length})</span>
          </button>

          <button
            onClick={() => setActiveTab("firewall")}
            className={`pb-3 text-sm font-medium transition-colors border-b-2 flex items-center space-x-2 ${
              activeTab === "firewall" 
                ? "border-cyan-500 text-cyan-400" 
                : "border-transparent text-slate-400 hover:text-slate-200"
            }`}
          >
            <ShieldCheck className="h-4 w-4" />
            <span>Agent Firewall ({firewallDecisions.length})</span>
          </button>

          <button
            onClick={() => setActiveTab("experiments")}
            className={`pb-3 text-sm font-medium transition-colors border-b-2 flex items-center space-x-2 ${
              activeTab === "experiments" 
                ? "border-cyan-500 text-cyan-400" 
                : "border-transparent text-slate-400 hover:text-slate-200"
            }`}
          >
            <Layers className="h-4 w-4" />
            <span>Active Experiments ({metrics.active_experiments})</span>
          </button>

          <button
            onClick={() => setActiveTab("activity")}
            className={`pb-3 text-sm font-medium transition-colors border-b-2 flex items-center space-x-2 ${
              activeTab === "activity" 
                ? "border-cyan-500 text-cyan-400" 
                : "border-transparent text-slate-400 hover:text-slate-200"
            }`}
          >
            <Activity className="h-4 w-4" />
            <span>Live System Events</span>
          </button>
        </div>

        {/* Tab Content 1: Opportunity Explorer */}
        {activeTab === "opportunities" && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-semibold text-white">Discovered Growth Opportunities</h2>
              <span className="text-xs text-slate-400">Sorted deterministically by Expected Incremental Profit & Confidence</span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {opportunities.map((opp) => (
                <div key={opp.opportunity_id} className="bg-slate-900 border border-slate-800 rounded-xl p-5 hover:border-slate-700 transition-all space-y-4">
                  <div className="flex items-start justify-between">
                    <div>
                      <div className="flex items-center space-x-2 mb-1">
                        <span className="text-xs px-2 py-0.5 rounded bg-cyan-500/10 text-cyan-400 font-mono border border-cyan-500/20">
                          {opp.type}
                        </span>
                        <span className="text-xs text-slate-400">Segment: {opp.segment_id}</span>
                      </div>
                      <h3 className="text-base font-bold text-white">{opp.title}</h3>
                    </div>
                    <span className="text-sm font-extrabold text-emerald-400 bg-emerald-500/10 px-3 py-1 rounded-lg border border-emerald-500/20">
                      +₹{(opp.estimated_profit / 1000).toFixed(0)}K/mo
                    </span>
                  </div>

                  <p className="text-xs text-slate-300 leading-relaxed bg-slate-950 p-3 rounded-lg border border-slate-800">
                    {opp.observation}
                  </p>

                  <div className="grid grid-cols-3 gap-2 text-center text-xs bg-slate-950/50 p-2 rounded-lg border border-slate-800/50">
                    <div>
                      <div className="text-slate-500 text-[10px]">Confidence</div>
                      <div className="font-semibold text-cyan-400">{(opp.confidence * 100).toFixed(0)}%</div>
                    </div>
                    <div>
                      <div className="text-slate-500 text-[10px]">Risk Score</div>
                      <div className="font-semibold text-amber-400">{(opp.risk * 100).toFixed(0)}%</div>
                    </div>
                    <div>
                      <div className="text-slate-500 text-[10px]">Bounded Score</div>
                      <div className="font-semibold text-white">{opp.score}</div>
                    </div>
                  </div>

                  <div className="flex items-center justify-between pt-2">
                    <button
                      onClick={() => {
                        setSelectedOpportunity(opp);
                        setEvidenceModalOpen(true);
                      }}
                      className="flex items-center space-x-1 text-xs text-cyan-400 hover:text-cyan-300 font-medium"
                    >
                      <Eye className="h-3.5 w-3.5" />
                      <span>View Structured Evidence</span>
                    </button>

                    <button
                      onClick={() => triggerGrowthAgent(0.0)}
                      className="bg-cyan-600 hover:bg-cyan-500 text-white font-medium text-xs px-3 py-1.5 rounded-lg transition-all shadow shadow-cyan-600/20"
                    >
                      Investigate & Run
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Tab Content 2: Agent Firewall Screen (WOW #2 Demo) */}
        {activeTab === "firewall" && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-base font-semibold text-white">Agent Firewall Governance Dashboard</h2>
                <p className="text-xs text-slate-400">Deterministic policy evaluation layer protecting merchant financial safety.</p>
              </div>
            </div>

            <div className="space-y-3">
              {firewallDecisions.map((dec) => (
                <div 
                  key={dec.decision_id} 
                  className={`bg-slate-900 border rounded-xl p-5 space-y-3 transition-all ${
                    dec.decision === "APPROVE" 
                      ? "border-emerald-500/30 bg-emerald-950/10" 
                      : dec.decision === "BLOCK" 
                      ? "border-rose-500/30 bg-rose-950/10" 
                      : "border-amber-500/30 bg-amber-950/10"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      {dec.decision === "APPROVE" ? (
                        <div className="h-9 w-9 rounded-lg bg-emerald-500/20 text-emerald-400 flex items-center justify-center border border-emerald-500/30">
                          <CheckCircle2 className="h-5 w-5" />
                        </div>
                      ) : (
                        <div className="h-9 w-9 rounded-lg bg-rose-500/20 text-rose-400 flex items-center justify-center border border-rose-500/30">
                          <XCircle className="h-5 w-5" />
                        </div>
                      )}

                      <div>
                        <h3 className="text-sm font-bold text-white">
                          {dec.proposal_name || (typeof dec.requested_action === 'object' ? dec.requested_action?.name : 'Agent Experiment Proposal')}
                        </h3>
                        <p className="text-xs text-slate-400">
                          {typeof dec.requested_action === 'string'
                            ? dec.requested_action
                            : typeof dec.requested_action === 'object' && dec.requested_action !== null
                            ? `${dec.requested_action.type || 'Experiment'} for segment: ${dec.requested_action.target_segment_id || 'all'}`
                            : 'Agent Action Proposal'}
                        </p>
                      </div>
                    </div>

                    <div className="text-right">
                      <span className={`text-xs font-extrabold px-3 py-1 rounded-full border ${
                        dec.decision === "APPROVE"
                          ? "bg-emerald-500/20 text-emerald-400 border-emerald-500/30"
                          : "bg-rose-500/20 text-rose-400 border-rose-500/30"
                      }`}>
                        {dec.decision}
                      </span>
                      <div className="text-[10px] text-slate-500 font-mono mt-1">Policy v{dec.policy_version}</div>
                    </div>
                  </div>

                  {/* Rule Breakdown */}
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-2 text-xs pt-2">
                    {dec.rules?.map((r: any, idx: number) => (
                      <div key={idx} className={`p-2.5 rounded-lg border text-xs ${
                        r.passed ? "bg-slate-950 border-slate-800 text-slate-300" : "bg-rose-950/30 border-rose-800/50 text-rose-200"
                      }`}>
                        <div className="flex items-center justify-between font-mono text-[10px] mb-1">
                          <span className="font-bold">{r.rule}</span>
                          <span className={r.passed ? "text-emerald-400" : "text-rose-400 font-bold"}>
                            {r.passed ? "PASSED" : "VIOLATED"}
                          </span>
                        </div>
                        <p className="text-[11px] leading-tight">{r.message}</p>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Tab Content 3: Experiment Dashboard */}
        {activeTab === "experiments" && (
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 space-y-6">
            <div className="flex items-center justify-between border-b border-slate-800 pb-4">
              <div>
                <span className="text-xs px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 font-mono border border-emerald-500/20">
                  RUNNING EXPERIMENT
                </span>
                <h2 className="text-lg font-bold text-white mt-1">UPI-First Mobile Checkout Priority</h2>
                <p className="text-xs text-slate-400">Target Segment: mobile_returning_high_value (20% traffic allocation)</p>
              </div>
              <div className="text-right">
                <div className="text-xs text-slate-400">Incremental Profit Generated</div>
                <div className="text-xl font-extrabold text-emerald-400">+₹14,320.00</div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Control vs Variant Performance */}
              <div className="bg-slate-950 border border-slate-800 rounded-xl p-4 space-y-3">
                <div className="flex items-center justify-between text-xs text-slate-400 border-b border-slate-800 pb-2">
                  <span>Arm</span>
                  <span>Conversion Rate</span>
                  <span>Sample Size</span>
                </div>

                <div className="flex items-center justify-between text-sm py-1">
                  <span className="font-medium text-slate-300">Control (Card First)</span>
                  <span className="font-mono text-slate-400">3.12%</span>
                  <span className="font-mono text-slate-500">1,500</span>
                </div>

                <div className="flex items-center justify-between text-sm py-1 font-bold text-emerald-400">
                  <span>Variant (UPI First)</span>
                  <span className="font-mono">3.68%</span>
                  <span className="font-mono">1,500</span>
                </div>
              </div>

              {/* Statistical Evaluation Results */}
              <div className="bg-slate-950 border border-slate-800 rounded-xl p-4 space-y-2 text-xs">
                <div className="font-semibold text-white border-b border-slate-800 pb-2">SciPy Statistical Significance Evaluation</div>
                <div className="flex justify-between py-1">
                  <span className="text-slate-400">Relative Uplift:</span>
                  <span className="font-bold text-emerald-400">+17.9%</span>
                </div>
                <div className="flex justify-between py-1">
                  <span className="text-slate-400">Two-sample Z-Test p-value:</span>
                  <span className="font-mono text-cyan-400">p = 0.0142 (&lt; 0.05)</span>
                </div>
                <div className="flex justify-between py-1">
                  <span className="text-slate-400">Statistically Significant:</span>
                  <span className="font-semibold text-emerald-400">YES (95% CI: [+0.12%, +1.00%])</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Tab Content 4: Live System Event Stream */}
        {activeTab === "activity" && (
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
            <h2 className="text-base font-semibold text-white">Live System Backend Event Stream</h2>
            <div className="space-y-2 font-mono text-xs max-h-96 overflow-y-auto">
              {agentActivity.map((act, i) => (
                <div key={i} className="flex items-start space-x-3 bg-slate-950 p-3 rounded-lg border border-slate-800/80">
                  <span className="text-slate-500">{act.time}</span>
                  <span className="text-cyan-400 font-bold min-w-32">{act.event}</span>
                  <span className="text-slate-300">{act.detail}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>

      {/* Structured Evidence Modal ("WHY DID GROWTHOS DO THIS?") */}
      {evidenceModalOpen && selectedOpportunity && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-xl w-full p-6 space-y-5 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div className="flex items-center space-x-2">
                <Eye className="h-5 w-5 text-cyan-400" />
                <h3 className="text-base font-bold text-white">WHY DID GROWTHOS DO THIS?</h3>
              </div>
              <button onClick={() => setEvidenceModalOpen(false)} className="text-slate-400 hover:text-white">
                <XCircle className="h-5 w-5" />
              </button>
            </div>

            <div className="space-y-3 text-xs">
              <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 space-y-2">
                <div className="flex items-center space-x-2 text-emerald-400 font-semibold">
                  <CheckCircle2 className="h-4 w-4" />
                  <span>12,402 affected customer sessions analyzed</span>
                </div>
                <div className="flex items-center space-x-2 text-emerald-400 font-semibold">
                  <CheckCircle2 className="h-4 w-4" />
                  <span>UPI Payment Success Rate: 88.9%</span>
                </div>
                <div className="flex items-center space-x-2 text-emerald-400 font-semibold">
                  <CheckCircle2 className="h-4 w-4" />
                  <span>Card Payment Success Rate: 71.2%</span>
                </div>
                <div className="flex items-center space-x-2 text-emerald-400 font-semibold">
                  <CheckCircle2 className="h-4 w-4" />
                  <span>Expected Incremental Profit: ₹81,000 / month</span>
                </div>
                <div className="flex items-center space-x-2 text-emerald-400 font-semibold">
                  <CheckCircle2 className="h-4 w-4" />
                  <span>Confidence Score: 87% (Bounded Formula Score: {selectedOpportunity.score})</span>
                </div>
              </div>

              <div className="p-3 bg-blue-950/30 border border-blue-800/40 rounded-xl text-blue-200">
                <strong>Firewall Verification:</strong> Complies with maximum traffic limit (20% &lt; 30%), maximum discount ceiling, and 35% margin floor.
              </div>
            </div>

            <button
              onClick={() => setEvidenceModalOpen(false)}
              className="w-full bg-slate-800 hover:bg-slate-700 text-white font-medium text-xs py-2.5 rounded-xl transition-all"
            >
              Close Evidence View
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
