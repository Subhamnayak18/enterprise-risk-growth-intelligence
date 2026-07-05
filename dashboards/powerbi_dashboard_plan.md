# Phase 16 — Power BI Dashboard Plan

Build 5 report pages in Power BI.

---

## Page 1: Executive Dashboard

### Goal
Give leadership a one-page view of transaction performance, revenue, risk, partner health, and growth.

### Visuals

1. KPI cards
   - Total Transactions
   - Total Transaction Value
   - Average Order Value
   - Failure Rate
   - Return Rate
   - COD Share
   - Revenue at Risk

2. Line chart
   - Axis: order_year_month
   - Value: Total Transaction Value or Total Transactions

3. Bar chart
   - Axis: city or region
   - Value: Total Transaction Value

4. Donut chart
   - Legend: partner_segment
   - Value: Total Partners

5. Table
   - city
   - Total Transactions
   - Failure Rate
   - Return Rate
   - Revenue at Risk

### Business Question
Where is the business performing well, where is risk high, and where should leaders focus?

---

## Page 2: Risk Dashboard

### Goal
Help operations and risk teams identify high-risk transactions and risk patterns.

### Visuals

1. KPI cards
   - High Risk Transactions
   - Average Failure Probability
   - COD Failure Rate
   - Revenue at Risk

2. Histogram or column chart
   - Failure probability distribution

3. Bar chart
   - Failure Rate by payment_method

4. Map or bar chart
   - Failure Rate by city / region

5. Table
   - transaction_id
   - customer_id
   - partner_id
   - payment_method
   - city
   - transaction_value
   - failure_probability
   - risk_segment
   - recommended_action

### Slicers
- region
- city
- payment_method
- category
- risk_segment

### Business Question
Which risky transactions should operations act on first?

---

## Page 3: Partner Health Dashboard

### Goal
Help partner/vendor teams monitor partner quality, churn risk, and intervention priorities.

### Visuals

1. KPI cards
   - Total Partners
   - Average Partner Health Score
   - Champion Partners
   - At Risk Partners
   - Churned Partners

2. Bar chart
   - Count of partners by partner_segment

3. Scatter plot
   - X-axis: sla_score
   - Y-axis: partner_health_score
   - Size: revenue contribution or transaction count
   - Legend: partner_segment

4. Table
   - partner_id
   - partner_health_score
   - partner_segment
   - churn_risk_flag
   - recommended_intervention

5. Bar chart
   - Average Partner Health Score by category or region

### Slicers
- partner_segment
- churn_risk_flag
- region
- category

### Business Question
Which partners need immediate account manager support?

---

## Page 4: Demand Forecast Dashboard

### Goal
Help growth, supply, inventory, and regional teams identify demand opportunities.

### Visuals

1. KPI cards
   - Forecasted Demand
   - Average Expansion Opportunity Score
   - Forecast Accuracy %

2. Line chart
   - Actual Demand vs Forecasted Demand over time

3. Bar chart
   - Top cities by expansion_opportunity_score

4. Matrix
   - region x category demand

5. Map or bar chart
   - Forecasted demand by city or region

### Slicers
- city
- region
- category
- forecast month

### Business Question
Where should the business expand seller onboarding, inventory, and marketing?

---

## Page 5: Decision Intelligence Dashboard

### Goal
Convert predictions and insights into recommended actions.

### Visuals

1. KPI cards
   - Total Recommendations
   - Critical Recommendations
   - High Priority Recommendations
   - Estimated Net Savings
   - Average ROI %

2. Bar chart
   - Recommendation count by action_type

3. Bar chart
   - Recommendation count by priority_band

4. Table
   - entity_type
   - entity_id
   - action_type
   - priority_band
   - recommended_action
   - priority_score

5. ROI table
   - scenario
   - intervention_orders
   - expected_prevented_failures
   - gross_savings
   - intervention_cost
   - net_savings
   - roi_pct

### Business Question
What should the business do next, and which actions should be prioritized?

---

## Dashboard Design Rules

- Use a clean white or light background.
- Keep 5–7 main visuals per page maximum.
- Use slicers on the left or top.
- Use consistent KPI card formatting.
- Add short text boxes explaining the business question for each page.
- Avoid cluttered visuals.
- Every page should support one business decision.
