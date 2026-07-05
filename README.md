# Enterprise Risk & Growth Intelligence Platform

**End-to-end marketplace analytics project using Python, SQL, Machine Learning, Power BI, and Streamlit.**

This project simulates how a marketplace or e-commerce business can monitor transaction risk, track partner health, forecast demand, prioritize business actions, and evaluate intervention ROI.

> This is a portfolio project built using realistic synthetic data. No confidential or company-owned data is used.

---

## Project Summary

Marketplace businesses often lose revenue because of failed transactions, high COD dependency, product returns, weak partner performance, and poor demand visibility.

I built this project to create a full decision intelligence workflow:

1. Generate realistic marketplace data  
2. Validate business KPIs in Excel  
3. Run SQL analytics  
4. Explore patterns using Python  
5. Build a transaction failure prediction model  
6. Score partner/vendor health  
7. Forecast city and category-level demand  
8. Explain model drivers  
9. Generate business recommendations  
10. Simulate ROI  
11. Design A/B experiments  
12. Build Power BI dashboards  
13. Build a Streamlit decision app  

The final result is a complete analytics product, not just a model or dashboard.

---

## Business Problems Solved

This project answers questions such as:

- Which transactions are likely to fail?
- Which payment methods create higher operational risk?
- Which cities or regions show higher failure or demand patterns?
- Which partners are healthy, at risk, or churned?
- Which product categories drive more returns?
- Where should the business expand next?
- Which interventions should be prioritized?
- Will interventions create positive ROI?
- How can recommendations be tested using A/B experiments?

---

## Main Modules

### 1. Transaction Failure Risk Engine

A machine learning model predicts transaction failure risk and assigns each transaction into risk segments.

Outputs include:

- Failure probability
- Risk segment
- Transaction risk score
- Revenue at risk
- High-risk transaction queue

Models compared:

- Logistic Regression
- Random Forest
- XGBoost

Recall was prioritized because missing a truly risky transaction can be more costly than flagging extra cases for review.

---

### 2. Partner Health Scoring

A weighted Partner Health Score was created to monitor vendor/partner performance.

The score uses:

- Growth
- SLA performance
- Rating
- Failure control
- Activity level

Partner segments:

- Champions
- Stable partners
- At-risk partners
- Churned partners

---

### 3. Demand Forecasting

Demand forecasting was built for regional and category-level planning.

Outputs include:

- Forecasted demand trend
- Forecast demand by city
- Forecast demand by region
- Forecast demand by category
- Expansion opportunity score
- Top expansion cities

---

### 4. Recommendation Engine

The recommendation layer converts analytics outputs into business actions.

Examples:

- Prepaid nudges for high-risk COD transactions
- Confirmation calls for risky orders
- Partner outreach for at-risk vendors
- Regional expansion actions
- Operational improvement suggestions

Each recommendation includes:

- Priority band
- Priority score
- Business owner
- Expected impact
- Recommended action

---

### 5. ROI Simulation

The ROI module estimates whether interventions are financially worth doing.

Metrics include:

- Gross savings
- Intervention cost
- Net savings
- ROI percentage

One key insight from the simulation: broad interventions can become unprofitable. Targeted interventions on high-risk and high-value cases are more practical.

---

### 6. A/B Testing Design

An experiment design was created to validate whether interventions reduce transaction failures.

The A/B testing plan includes:

- Control and treatment groups
- Primary metric
- Secondary metrics
- Guardrail metrics
- Sample size logic
- SQL query templates

---

## Power BI Dashboard

A complete 5-page Power BI dashboard was created.

Dashboard pages:

1. Executive Dashboard  
2. Risk Dashboard  
3. Partner Health Dashboard  
4. Demand Forecast Dashboard  
5. Decision Intelligence Dashboard  

The dashboard includes:

- KPI cards
- Slicers
- Trend charts
- Risk segmentation
- Partner health visuals
- Demand forecast visuals
- Recommendation analysis
- ROI scenario analysis
- Conditional formatting

Power BI file:

```text
dashboards/powerbi_dashboard.pbix
