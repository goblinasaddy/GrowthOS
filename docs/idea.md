# GrowthOS — Idea & Product Vision

## 1. Project Identity

**Project:** GrowthOS  
**Hackathon:** Razorpay Buildathon  
**Primary Track:** AI Growth & Agentic Commerce  
**Core Concept:** Merchant Growth Scientist + AI Agent Firewall

GrowthOS is an autonomous merchant growth system that continuously discovers measurable revenue opportunities, investigates their causes, proposes evidence-backed experiments, executes approved experiments through a controlled action layer, measures incremental business impact, and learns from experiment outcomes.

The central product idea is:

> **GrowthOS acts like a data scientist, growth analyst, and experimentation manager for a merchant — while an Agent Firewall ensures that autonomous financial decisions remain within explicit merchant policies and economic safety constraints.**

---

## 2. The Problem

Merchants generate large amounts of commerce and payment data:

- Orders
- Payments
- Payment methods
- Customers
- Checkout sessions
- Products
- Cart behavior
- Payment failures
- Discounts
- Refunds
- Customer segments
- Conversion funnels

However, raw data does not automatically create growth.

A merchant still needs to:

1. Detect where revenue is being lost.
2. Determine whether the signal is meaningful or noise.
3. Understand the likely root cause.
4. Identify a possible intervention.
5. Estimate its economic impact.
6. Design an experiment.
7. Run the experiment safely.
8. Measure whether it actually worked.
9. Decide whether to scale, stop, or investigate further.

Traditional analytics tools mostly stop at dashboards and reports.

Generic AI assistants mostly stop at recommendations.

GrowthOS is intended to close the entire loop:

> **Observe → Investigate → Hypothesize → Experiment → Measure → Learn**

---

## 3. The Core Product Promise

A merchant should be able to say:

> **"Find ways to grow my business."**

GrowthOS should not simply respond with generic suggestions.

It should autonomously:

```text
Merchant Data
      ↓
Observe
      ↓
Detect Opportunity
      ↓
Investigate Evidence
      ↓
Generate Hypothesis
      ↓
Estimate Economic Impact
      ↓
Design Experiment
      ↓
Agent Firewall
      ↓
Execute Experiment
      ↓
Measure Outcome
      ↓
Learn
      ↓
Find Next Opportunity
```

The ultimate goal is measurable incremental business value.

---

## 4. What Is an Opportunity?

An **opportunity is not merely an anomaly or dashboard insight.**

GrowthOS defines an opportunity as:

> **A measurable and actionable deviation from the merchant's economic baseline where a plausible intervention could produce positive incremental profit or revenue.**

### Example

Observation:

```text
Mobile + returning customers + ₹5,000+ carts
Conversion = 3.1%

Overall conversion = 4.8%
```

Investigation:

```text
UPI payment success = 88.9%
Card payment success = 71.2%

The affected segment disproportionately uses cards.
```

Potential intervention:

```text
Prioritize UPI during checkout.
```

Economic estimate:

```text
Expected conversion uplift = +11–16%
Expected incremental profit = ₹81,000/month
Confidence = 87%
```

Resulting opportunity:

```text
Optimize payment-method ordering
for high-value mobile returning customers.
```

---

## 5. Opportunity Families

The initial system should support six major opportunity categories.

### 5.1 Payment Optimization

Identify segments where payment-method performance differs significantly.

Example:

```text
UPI success = 89%
Cards = 71%

Affected segment:
High-value mobile users
```

Potential action:

- Change payment method ordering.
- Encourage a higher-performing payment method.
- Test payment-method presentation.

Primary metric:

- Successful checkout
- Incremental revenue
- Incremental profit

---

### 5.2 Checkout Optimization

Identify where valuable customers drop out of the purchase funnel.

Example:

```text
Product view → 100%
Cart → 82%
Checkout → 63%
Payment → 51%
```

The system investigates:

- Device
- Browser
- Payment method
- Cart value
- Customer type
- Time of day
- Failure patterns
- Checkout behavior

Potential actions:

- Checkout treatment
- Payment ordering
- Reduced friction
- Alternate payment method

---

### 5.3 Discount Optimization

The system should optimize for **profit**, not merely conversion.

Example:

```text
No discount
Conversion = 4.1%
Profit/order = ₹820

10% discount
Conversion = 5.2%
Profit/order = ₹760

20% discount
Conversion = 6.1%
Profit/order = ₹540
```

The best action may therefore be a smaller discount or no discount.

The system must consider:

```text
Conversion uplift
×
Order value
×
Margin
-
Discount cost
```

---

### 5.4 Upsell / Cross-sell Optimization

Identify profitable product relationships and customer-specific upsell opportunities.

Example:

```text
Customers buying Laptop
often buy:
- Mouse
- Keyboard
- Laptop stand
```

The system should estimate:

```text
P(customer buys product B | context)
×
incremental margin
```

The goal is incremental profit, not simply click-through rate.

---

### 5.5 Customer Segment Optimization

Identify high-value or strategically important customer segments that are underperforming.

Example:

```text
New customers        → 3.1%
Returning customers  → 6.8%
High-LTV customers   → 9.2%

High-LTV mobile segment:
9.2% → 5.7%
```

The system investigates why the segment changed and determines whether an experiment is justified.

---

### 5.6 Revenue Recovery

Identify revenue that is at risk but potentially recoverable.

This is intentionally broader than a simple failed-payment retry agent.

The system evaluates:

- Customer history
- Payment history
- Failure reason
- Amount
- Previous attempts
- Timing
- Customer value
- Expected recovery probability
- Cost of intervention

The goal is:

> **Recover revenue only when the expected economic value justifies the intervention.**

---

## 6. Growth Scientist

The Growth Scientist is the primary AI agent.

It is responsible for reasoning over structured evidence and determining what should happen next.

It can:

- Investigate opportunities.
- Ask analytical tools for evidence.
- Generate hypotheses.
- Compare possible interventions.
- Estimate expected impact using system-provided predictions.
- Design experiments.
- Explain decisions.
- Interpret experiment results.
- Recommend rollout, rollback, or follow-up experiments.

It should not directly perform unrestricted financial actions.

### Core principle

> **The LLM proposes. The system proves. The Firewall decides.**

---

## 7. Agent Responsibilities vs Deterministic Responsibilities

GrowthOS deliberately separates reasoning from execution.

### LLM / Growth Scientist

Responsible for:

- Reasoning
- Planning
- Hypothesis generation
- Tool selection
- Experiment proposal
- Explanation
- Interpretation

### Analytics Engine

Responsible for:

- Conversion calculation
- Revenue calculation
- Profit calculation
- Funnel analysis
- Payment success rates
- Segment analysis
- Statistical summaries

### ML Engine

Responsible for:

- Purchase propensity
- Payment success prediction
- Upsell propensity
- Discount sensitivity
- Expected profit estimation

### Experiment Engine

Responsible for:

- Randomization
- Control / variant assignment
- Exposure tracking
- Experiment lifecycle
- Metric collection
- Experiment evaluation

### Agent Firewall

Responsible for:

- Policy enforcement
- Financial limits
- Discount limits
- Budget limits
- Traffic limits
- Margin protection
- Risk constraints
- Human approval requirements
- Conflict detection
- Action authorization

### Razorpay Integration

Responsible for:

- API interaction
- Payment-related actions
- Payment Links
- Orders
- Payments
- Webhooks
- Test Mode execution

---

## 8. Agent Firewall

The Agent Firewall is a critical differentiating component.

GrowthOS assumes AI agents are useful but should not be trusted with unrestricted financial authority.

Every proposed autonomous action passes through:

```text
Agent Proposal
      ↓
Schema Validation
      ↓
Merchant Policy
      ↓
Budget Check
      ↓
Discount Check
      ↓
Margin Check
      ↓
Risk Check
      ↓
Conflict Check
      ↓
Approval Requirement
      ↓
APPROVE / BLOCK / HUMAN REVIEW
```

### Example

Growth Scientist proposes:

```text
Discount = 25%
```

Merchant policy:

```text
Maximum autonomous discount = 10%
```

Firewall result:

```text
BLOCKED

Reason:
Requested discount exceeds merchant policy.

Requested: 25%
Allowed: 10%
```

The Growth Scientist may then redesign the experiment within the allowed boundary.

---

## 9. Safety Philosophy

The LLM is treated as an **untrusted decision proposer**.

It must never be the final authority for financial policy.

### Deterministic rules must control:

- Maximum discount
- Maximum experiment budget
- Maximum traffic allocation
- Maximum autonomous financial exposure
- Retry limits
- Cooldown periods
- Margin protection
- Approval thresholds

### If the system is uncertain:

> **Fail safely and request human approval.**

### If an action violates policy:

> **Block it.**

### If an API call fails:

> **Retry safely using idempotent mechanisms and never duplicate financial actions.**

Every action must be auditable.

---

## 10. Evidence-Backed Decisions

GrowthOS should never rely on unsupported LLM claims.

Every important decision should reference structured evidence.

Example:

```text
WHY THIS EXPERIMENT?

✓ 12,402 customers affected
✓ Card success = 71.2%
✓ UPI success = 88.9%
✓ Historical UPI conversion uplift = +13.4%
✓ Expected incremental profit = ₹81K/month

Confidence = 87%

Decision:
Run UPI-first checkout experiment.
```

The LLM explains evidence; it does not invent evidence.

---

## 11. Experimentation Philosophy

Experiments are the mechanism by which GrowthOS turns hypotheses into measurable knowledge.

Initial experiment types:

1. Payment-method optimization
2. Checkout optimization
3. Discount optimization
4. Upsell / cross-sell

Each experiment must contain:

```text
Experiment ID
Hypothesis
Target segment
Control
Variant
Traffic allocation
Start time
End time
Primary metric
Secondary metrics
Expected impact
Budget
Risk level
Firewall decision
Result
Decision
```

The system should support:

```text
Hypothesis
   ↓
Experiment
   ↓
Result
   ↓
Evaluate
   ↓
Scale / Stop / Iterate
```

---

## 12. Primary Business Metric

GrowthOS should optimize for **incremental profit**, not vanity metrics.

### Primary metric

> **Incremental profit generated by GrowthOS**

### Secondary metrics

- Incremental revenue
- Conversion uplift
- AOV uplift
- Experiment win rate
- Opportunity detection precision
- Opportunity capture rate
- Revenue opportunity identified
- Revenue opportunity captured
- Experiment ROI
- Unsafe actions blocked
- False-block rate
- Human approval rate

A successful demo should be able to say:

```text
₹X opportunity identified
₹Y incremental revenue generated
₹Z incremental profit generated
N experiments run
M unsafe actions blocked
```

---

## 13. Data Model

GrowthOS will initially use PostgreSQL as the source of truth.

Core entities:

```text
merchants
customers
products
orders
payments
sessions
opportunities
hypotheses
experiments
experiment_variants
experiment_events
agent_runs
agent_actions
firewall_decisions
audit_logs
```

### Customer

```text
customer_id
merchant_id
signup_date
segment
location
device
customer_type
lifetime_value
purchase_count
```

### Product

```text
product_id
merchant_id
category
price
cost
margin
inventory
```

### Order

```text
order_id
customer_id
items
cart_value
timestamp
status
```

### Payment

```text
payment_id
order_id
amount
method
status
failure_reason
timestamp
```

### Session

```text
session_id
customer_id
device
cart_created
checkout_started
checkout_completed
duration
timestamp
```

---

## 14. Synthetic Data Philosophy

GrowthOS will use synthetic merchant data for historical-scale experimentation.

This is acceptable and intentional because real merchant production data is private.

However, the synthetic environment must not be hardcoded to guarantee successful demonstrations.

It should model realistic behavior:

- Customer segments
- Payment-method preferences
- Device differences
- Cart values
- Conversion distributions
- Payment failure patterns
- Product affinities
- Discount elasticity
- Time-of-day effects
- Noise
- Outliers
- Correlated behavior

The dataset should contain both:

```text
Real signal
+
Random noise
```

The system must discover meaningful opportunities rather than being told exactly where they are.

---

## 15. Example Synthetic Ground Truth

The environment may contain hidden patterns such as:

```text
Pattern A:
UPI-first checkout
→ +12% conversion

Pattern B:
10% discount
→ +18% conversion
but lower profit

Pattern C:
Upsell recommendation
→ +7% AOV

Pattern D:
No intervention
→ baseline
```

The Growth Scientist should discover these through evidence.

Evaluation should use held-out data where appropriate.

---

## 16. Razorpay Integration

GrowthOS should use Razorpay Test Mode for the working prototype.

Relevant capabilities include:

- Orders API
- Payments API
- Payment Links API
- Webhooks
- Test Mode

Razorpay APIs are REST-based.

The integration should be real rather than mocked.

### Webhook flow

```text
Razorpay
   ↓
Webhook
   ↓
FastAPI
   ↓
Signature verification
   ↓
Deduplication
   ↓
Persist event
   ↓
Acknowledge
   ↓
Background processing
```

Heavy analytics or LLM processing should not occur directly inside the webhook request.

---

## 17. Agent Tooling

The Growth Scientist should access controlled tools rather than raw database access.

Initial tools:

```text
get_transaction_metrics()
get_customer_segments()
get_payment_performance()
get_checkout_funnel()
get_product_affinity()
get_revenue_opportunities()
calculate_economic_impact()
get_experiment_history()
propose_experiment()
evaluate_firewall()
execute_experiment()
get_experiment_results()
```

Tools return structured results.

The LLM reasons over these results.

---

## 18. Agent Workflow

The main Growth Scientist workflow:

```text
START
  ↓
OBSERVE
  ↓
DETECT OPPORTUNITIES
  ↓
SELECT PRIORITY OPPORTUNITY
  ↓
INVESTIGATE
  ↓
GENERATE HYPOTHESIS
  ↓
ESTIMATE IMPACT
  ↓
DESIGN EXPERIMENT
  ↓
FIREWALL
  ├── BLOCK → Explain rejection
  ├── REVIEW → Human approval
  └── APPROVE
          ↓
      EXECUTE
          ↓
       MONITOR
          ↓
       MEASURE
          ↓
       EVALUATE
          ↓
        LEARN
          ↓
     NEXT OPPORTUNITY
```

---

## 19. Agent Framework

The current preferred orchestration framework is:

> **LangGraph**

Reason:

GrowthOS requires a stateful, multi-step workflow with:

- branching
- persistent state
- tool calls
- human approval
- interruptions
- experiment lifecycle
- retries
- resume capability

The LLM provider should remain replaceable.

---

## 20. LLM Strategy

The project should avoid paid model dependency during development.

Primary provider:

> **Groq API**

Models to benchmark:

- `openai/gpt-oss-120b`
- `qwen/qwen3.6-27b`

The exact model should be selected based on actual GrowthOS evaluation results rather than parameter count.

The system should use an LLM abstraction so providers can later be swapped.

Possible future providers:

```text
Groq
Claude
OpenAI
Gemini
```

### LLM should be used for:

- Tool selection
- Reasoning
- Hypothesis generation
- Experiment planning
- Decision explanation
- Result interpretation

### LLM should NOT be used for:

- Basic arithmetic
- Statistical significance calculations
- Policy enforcement
- Financial limits
- Randomization
- Source-of-truth data storage
- Direct unrestricted payment execution

---

## 21. ML Strategy

Traditional ML should complement the LLM.

Potential models:

### Purchase propensity

```text
P(purchase | context)
```

### Payment success

```text
P(success | payment method, customer, device, time)
```

### Upsell propensity

```text
P(buy B | bought A, customer context)
```

### Discount sensitivity

```text
P(purchase | discount, customer context)
```

### Expected profit

```text
E[profit | intervention, customer segment]
```

Initial models:

- XGBoost
- scikit-learn
- Logistic Regression
- Gradient boosting

Deep learning is not required for the MVP.

---

## 22. Statistical Experiment Evaluation

The system should calculate experiment results deterministically.

Important outputs:

- Control conversion
- Variant conversion
- Absolute uplift
- Relative uplift
- Confidence interval
- p-value where appropriate
- Sample size
- Statistical power where appropriate
- Incremental revenue
- Incremental profit
- ROI

The LLM receives these results and explains them.

The LLM should never calculate the statistical result itself.

---

## 23. Frontend Vision

The interface should feel like **merchant mission control**, not a generic analytics dashboard.

### Screen 1 — Growth Command Center

Display:

```text
Revenue
Profit
Growth opportunity
Active experiments
Successful experiments
Blocked actions
```

Then show:

```text
ACTIVE OPPORTUNITIES

High-value mobile checkout
Potential: +₹5.2L/month
Confidence: 87%

Payment-method mismatch
Potential: +₹1.4L/month
Confidence: 81%
```

---

## 24. Agent Activity Interface

Show actual backend events, not fake AI animations.

Example:

```text
14:32:01
Payment anomaly detected

14:32:02
Segmented affected customers

14:32:03
Compared payment methods

14:32:04
Generated hypothesis

14:32:05
Estimated ₹5.2L opportunity

14:32:06
Firewall evaluation

14:32:06
✓ APPROVED

14:32:07
Experiment launched
```

Every event should correspond to an actual system operation.

---

## 25. Experiment Interface

Example:

```text
UPI-FIRST CHECKOUT

Segment:
Mobile + Returning + ₹5K+

Control:
Current payment ordering

Variant:
UPI prioritized

Traffic:
20%

Duration:
7 days

Status:
RUNNING
```

Results:

```text
CONTROL       VARIANT

3.12%         3.68%

+17.9% uplift
```

Then display economic impact.

---

## 26. Firewall Interface

The Firewall should have a visible action-review interface.

Example:

```text
AGENT ACTION REQUEST

Growth Agent

Action:
20% discount

Expected revenue:
+₹8.2L

Expected profit:
-₹1.4L

Merchant policy:
Maximum discount = 10%

────────────────────────

❌ BLOCKED

Reason:
Violates margin protection policy.
```

This should be one of the major visual moments in the hackathon demo.

---

## 27. Evidence Interface

Every major decision should expose its evidence.

Example:

```text
WHY DID GROWTHOS DO THIS?

✓ 12,402 affected customers
✓ Card success = 71.2%
✓ UPI success = 88.9%
✓ Historical UPI conversion uplift = +13.4%
✓ Expected incremental profit = ₹81K/month

Confidence = 87%

Decision:
Run UPI-first experiment.
```

---

## 28. Observability and Auditability

Every autonomous action should generate an immutable audit record containing:

```text
action_id
agent_id
proposal_id
timestamp
input_evidence
proposed_action
firewall_result
policy_results
approval_status
execution_result
outcome
```

This allows the merchant to answer:

> "Why did GrowthOS do this?"

with a reproducible chain of evidence.

---

## 29. Technology Stack

### Frontend

```text
Next.js
TypeScript
Tailwind CSS
shadcn/ui
```

### Backend

```text
Python
FastAPI
Pydantic
```

### Agent

```text
LangGraph
LangChain integration where useful
Groq API
```

### LLM

```text
GPT-OSS 120B
Qwen 3.6 27B
```

### ML

```text
scikit-learn
XGBoost
```

### Statistics

```text
SciPy
statsmodels
```

### Database

```text
PostgreSQL
```

### Vector search

```text
pgvector only if required
```

### Background jobs

```text
Redis
Celery
```

### Integration

```text
Razorpay REST APIs
Razorpay Webhooks
Razorpay Test Mode
```

### Deployment

```text
Docker
```

### Testing

```text
pytest
Playwright
```

### Observability

```text
OpenTelemetry
Agent tracing
Structured logs
```

---

## 30. Non-Dummy Principle

GrowthOS must distinguish between **synthetic data** and **mocked functionality**.

### Allowed synthetic components

- Historical merchant dataset
- Customer behavior
- Product catalog
- Historical transactions
- Simulated experiment outcomes where required for scale

### Must be real

- Backend
- Database
- Analytics calculations
- ML predictions
- Opportunity detection
- LLM reasoning
- Agent tool calls
- Firewall decisions
- Experiment assignment
- Experiment evaluation
- Audit logs
- Razorpay API integration
- Razorpay Test Mode payments
- Webhook processing
- Frontend state
- Error handling

No hardcoded:

```text
"AI recovered ₹5.2L"
```

The ₹5.2L should be calculated by the actual system.

No fake:

```text
"AI thinking..."
```

The activity feed should represent actual agent/tool events.

---

## 31. Failure Handling

GrowthOS must assume components can fail.

### LLM failure

Fallback:

- retry
- alternate supported model
- fail safely
- no financial execution

### Invalid LLM output

Reject through schema validation.

### Firewall rejection

Do not execute.

Return structured reason.

### Human approval required

Pause workflow and persist state.

### Razorpay API failure

Retry according to safe/idempotent rules.

### Duplicate webhook

Ignore after deduplication.

### Statistical uncertainty

Do not claim a successful experiment.

### Insufficient sample size

Continue experiment or mark inconclusive.

### Conflicting agents/actions

Firewall blocks or escalates.

---

## 32. The Central Safety Rule

> **No AI-generated action can bypass the deterministic Firewall.**

The LLM is powerful enough to reason, but it does not own financial authority.

---

## 33. MVP Scope

The first production-quality hackathon MVP should focus on:

### One merchant environment

### Four experiment types

1. Payment-method optimization
2. Checkout optimization
3. Discount optimization
4. Upsell optimization

### One Growth Scientist

### One Agent Firewall

### Real Razorpay Test Mode integration

### Real synthetic data generation

### Real analytics

### Real ML predictions

### Real experiments

### Real statistical evaluation

### Real audit trail

This is preferable to implementing dozens of shallow features.

---

## 34. Ideal End-to-End Demo

The intended five-minute demonstration:

```text
1. Open GrowthOS.

2. Show merchant baseline:
   Revenue
   Profit
   Conversion
   Opportunities

3. Click:
   "Find growth opportunities."

4. Growth Scientist analyzes the merchant.

5. It discovers:
   High-value mobile customers have a payment-method problem.

6. It shows evidence.

7. Agent generates hypothesis:
   UPI-first checkout may increase profitable conversion.

8. Agent estimates impact.

9. Agent creates experiment.

10. Firewall evaluates it.

11. Firewall approves.

12. Experiment executes.

13. Results are generated from the actual experiment engine.

14. Statistical engine evaluates the result.

15. Growth Scientist explains:
   "Variant produced +17.9% conversion uplift and ₹X incremental profit."

16. Agent recommends rollout.

17. Then demonstrate a dangerous action:
   25% discount.

18. Firewall blocks it because merchant policy allows only 10%.

19. Agent proposes a compliant alternative.

20. Final dashboard shows:
   Opportunity identified
   Experiment run
   Incremental profit
   Unsafe action blocked
```

The entire flow should be real.

---

## 35. Product Philosophy

GrowthOS is not intended to be:

- A chatbot
- A dashboard with an LLM attached
- A generic recommendation engine
- A fraud detector
- A payment retry script
- A collection of autonomous agents
- A fake AI demo

GrowthOS is intended to be:

> **A closed-loop autonomous growth experimentation system with deterministic financial governance.**

The core distinction is:

```text
Traditional Analytics:
Data → Insight

AI Assistant:
Data → Recommendation

GrowthOS:
Data
 ↓
Insight
 ↓
Hypothesis
 ↓
Experiment
 ↓
Action
 ↓
Measurement
 ↓
Learning
```

And the safety layer ensures:

```text
AI Proposal
     ↓
Financial Governance
     ↓
Safe Execution
```

---

## 36. Final One-Line Description

> **GrowthOS is an autonomous AI merchant growth scientist that discovers revenue opportunities, validates them through controlled experiments, measures incremental profit, and safely executes approved growth actions through a deterministic Agent Firewall.**
