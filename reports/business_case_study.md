# Enterprise Risk & Growth Intelligence Platform

## Business Case Study

**Subtitle:** Predictive Analytics, Partner Health Scoring, Demand Forecasting & Decision Intelligence

---

## 1. Executive Summary

A fast-growing marketplace business is facing operational inefficiencies due to rising transaction/order failure rates, weak partner visibility, poor regional demand planning, and reactive decision-making.

The business currently identifies risk after losses have already occurred. Failed transactions create logistics cost, reverse shipment cost, lost revenue, and poor customer experience. Weak partners are often detected only after their performance drops significantly or they churn. High-demand regions are not always identified early enough, leading to missed expansion opportunities.

To solve this, this project proposes an **Enterprise Risk & Growth Intelligence Platform** that combines transaction failure prediction, partner health scoring, regional demand forecasting, model explainability, business recommendation logic, ROI simulation, and A/B testing design.

The objective is not only to build a machine learning model, but to create a complete business decision-support system for risk, growth, operations, partner management, and leadership teams.

---

## 2. Business Context

Marketplace and digital commerce businesses depend on three core areas:

1. Successful transactions
2. Healthy partners or vendors
3. Accurate regional demand planning

When these areas are not monitored proactively, the business faces revenue leakage and operational inefficiency.

Common problems include:

* High cash-on-delivery dependency
* Transaction/order failures
* Increasing returns and cancellations
* Poor SLA adherence by partners
* Partner churn
* Demand spikes in some regions
* Weak inventory or seller allocation
* Siloed dashboards without action recommendations
* Lack of structured experimentation before scaling interventions

This project is designed to simulate how a real analytics team would solve these problems using data, machine learning, SQL analytics, dashboards, and business experimentation.

---

## 3. Problem Statement

The company lacks a unified analytics platform to proactively identify transaction failure risk, partner health deterioration, and regional demand opportunities.

As a result, teams make reactive decisions based on historical reports instead of predictive and explainable intelligence. This leads to higher failure costs, partner churn, missed regional growth, and inefficient business interventions.

---

## 4. Key Business Questions

The platform will answer six major business questions:

1. Which transactions are likely to fail?
2. Why are those transactions risky?
3. Which partners or vendors are becoming unhealthy?
4. Which regions have the highest future demand and expansion potential?
5. What action should the business take next?
6. How should those actions be tested using A/B experiments?

---

## 5. Business Objectives

| Objective                        | Business Question                | Analytics Solution                   |
| -------------------------------- | -------------------------------- | ------------------------------------ |
| Reduce transaction failures      | Which orders are likely to fail? | Transaction failure prediction model |
| Improve risk explainability      | Why is an order risky?           | SHAP and feature importance          |
| Improve partner retention        | Which vendors are unhealthy?     | Partner Health Score                 |
| Improve regional growth planning | Which regions will grow?         | Demand forecasting                   |
| Recommend business actions       | What should teams do next?       | Rule-based recommendation engine     |
| Validate interventions           | Did the action work?             | A/B testing framework                |

---

## 6. Business Assumptions

This project uses synthetic data generated from realistic business assumptions. These assumptions are simulated and should not be treated as actual company data.

| Area                            | Assumption                                               |
| ------------------------------- | -------------------------------------------------------- |
| Transaction history             | 18–24 months                                             |
| Cash-on-delivery share          | 72%                                                      |
| Return rate                     | 18%                                                      |
| Base transaction failure rate   | Around 3%                                                |
| Annual partner churn rate       | 12%                                                      |
| Average transaction value       | ₹150–₹2,000                                              |
| Average failed transaction cost | ₹80–₹100                                                 |
| Prevention success rate         | 18–22%                                                   |
| Business type                   | Marketplace / digital commerce / payments-style platform |
| Data type                       | Synthetic but realistic                                  |

---

## 7. Root-Cause Hypothesis

The business is losing revenue and growth efficiency because risk, partner health, and demand planning are not monitored proactively.

### Problem Tree

```text
Business Profit Leakage & Growth Inefficiency
│
├── 1. Transaction Failure Risk
│   ├── High COD dependency
│   ├── Weak customer reliability signals
│   ├── High-risk locations
│   ├── Poor delivery SLA visibility
│   └── No early failure probability scoring
│
├── 2. Partner/Vendor Health Issues
│   ├── Declining order growth
│   ├── Poor SLA adherence
│   ├── Rising cancellations and returns
│   ├── Low customer ratings
│   └── Late churn detection
│
├── 3. Regional Demand Uncertainty
│   ├── Demand seasonality not forecasted
│   ├── Regional growth not tracked early
│   ├── Underserved pin codes not identified
│   └── Inventory and seller onboarding not demand-led
│
├── 4. Siloed Decision-Making
│   ├── Risk data separate from partner data
│   ├── Forecasting separate from operations
│   ├── Dashboards show KPIs but not actions
│   └── Leadership lacks one integrated decision view
│
└── 5. Weak Experimentation
    ├── Interventions not tested properly
    ├── No control/treatment framework
    ├── No success and guardrail metrics
    └── No ROI-based scale decision
```

---

## 8. KPI Framework

### North Star KPI

**Net Realized Revenue Growth**

This is a stronger metric than only tracking gross revenue because it considers transaction success, returns, partner quality, and regional growth.

### KPI Tree

```text
Net Realized Revenue Growth
│
├── Gross Transaction Value
│   ├── Total transactions
│   ├── Average order value
│   ├── Regional demand
│   └── Category demand
│
├── Transaction Success
│   ├── Failure rate
│   ├── COD failure rate
│   ├── Delivery success rate
│   ├── Return rate
│   └── Revenue at risk
│
├── Partner Health
│   ├── Partner Health Score
│   ├── SLA adherence
│   ├── Partner order growth
│   ├── Partner failure rate
│   ├── Rating score
│   └── Churn risk
│
├── Growth Opportunity
│   ├── Forecasted demand
│   ├── Regional growth rate
│   ├── Underserved region score
│   ├── Expansion opportunity score
│   └── Seller/inventory gap
│
└── Experiment Impact
    ├── Treatment failure rate
    ├── Control failure rate
    ├── Conversion rate
    ├── Customer drop-off rate
    ├── Net savings
    └── ROI
```

---

## 9. Important KPI Definitions

| KPI                     | Formula                                                                 | Business Meaning                            |
| ----------------------- | ----------------------------------------------------------------------- | ------------------------------------------- |
| Failure Rate            | Failed Transactions / Total Transactions                                | Measures operational leakage                |
| COD Share               | COD Transactions / Total Transactions                                   | Measures dependency on risky payment method |
| Return Rate             | Returned Orders / Delivered Orders                                      | Measures post-delivery friction             |
| Revenue at Risk         | Sum of high-risk transaction value                                      | Estimates exposed revenue                   |
| Failed Transaction Cost | Failed Orders × Average Failure Cost                                    | Estimates direct operational loss           |
| Partner Health Score    | Weighted score using growth, SLA, rating, failure control, and activity | Measures vendor quality                     |
| Partner Churn Rate      | Churned Partners / Active Partners                                      | Measures partner retention                  |
| Forecast Error          | Actual Demand vs Forecast Demand                                        | Measures demand forecast quality            |
| MAPE                    | Mean Absolute Percentage Error                                          | Forecast accuracy in percentage terms       |
| Net Savings             | Prevented Failure Cost − Intervention Cost                              | Measures financial benefit                  |
| Experiment Uplift       | Treatment Metric − Control Metric                                       | Measures intervention impact                |

---

## 10. Partner Health Score Logic

The Partner Health Score will combine multiple business KPIs into one explainable score.

```text
Partner Health Score =
30% Growth Score
+ 25% SLA Score
+ 20% Rating Score
+ 15% Failure Control Score
+ 10% Activity Score
```

### Partner Segments

| Segment   | Condition                     | Business Meaning                           |
| --------- | ----------------------------- | ------------------------------------------ |
| Champions | Score ≥ 80                    | High-performing partners                   |
| Stable    | Score 60–79                   | Good partners requiring regular monitoring |
| At-risk   | Score 40–59                   | Partners needing intervention              |
| Churned   | Score < 40 or long inactivity | Lost or near-lost partners                 |

### Recommended Actions

| Segment   | Action                                                   |
| --------- | -------------------------------------------------------- |
| Champions | Growth support, priority visibility, incentives          |
| Stable    | Maintain and monitor                                     |
| At-risk   | Account manager outreach, SLA improvement plan, training |
| Churned   | Win-back campaign or replacement planning                |

---

## 11. Analytical Approach

The platform will use five types of analytics.

| Analytics Type         | Project Component                     | Business Question Answered |
| ---------------------- | ------------------------------------- | -------------------------- |
| Descriptive Analytics  | SQL, Excel, Power BI KPIs             | What happened?             |
| Diagnostic Analytics   | EDA, KPI breakdowns, SHAP             | Why did it happen?         |
| Predictive Analytics   | XGBoost, Random Forest, Prophet       | What is likely to happen?  |
| Prescriptive Analytics | Recommendation engine, ROI simulation | What should we do?         |
| Experimental Analytics | A/B testing design                    | Did the action work?       |

This makes the project stronger than a normal dashboard because it connects data analysis with business decisions.

---

## 12. Solution Design

### Platform Architecture

```text
Synthetic Business Data
│
├── Raw Data Layer
│   ├── customers.csv
│   ├── partners.csv
│   ├── products.csv
│   ├── locations.csv
│   ├── transactions.csv
│   ├── payments.csv
│   └── returns.csv
│
├── Validation Layer
│   ├── Excel KPI validation
│   ├── Business assumption checks
│   └── ROI calculator
│
├── Database Layer
│   ├── Azure SQL Database
│   ├── Star schema
│   ├── SQL joins
│   ├── CTEs
│   ├── Window functions
│   └── KPI queries
│
├── Analytics & ML Layer
│   ├── Python EDA
│   ├── Feature engineering
│   ├── Failure prediction model
│   ├── Partner Health Score
│   ├── Demand forecasting
│   └── SHAP explainability
│
├── Decision Intelligence Layer
│   ├── Risk segmentation
│   ├── Partner intervention logic
│   ├── Regional expansion recommendations
│   └── ROI simulation
│
├── Experimentation Layer
│   ├── A/B test design
│   ├── Control vs treatment groups
│   ├── Success metrics
│   └── Guardrail metrics
│
└── Consumption Layer
    ├── Power BI dashboards
    ├── Streamlit app
    ├── GitHub README
    ├── Business case study
    └── Interview storytelling
```

---

## 13. Data Strategy

The project will use a star schema.

### Fact Table

| Table        | Purpose                                                           |
| ------------ | ----------------------------------------------------------------- |
| transactions | Main business event table containing transaction/order-level data |

### Dimension and Supporting Tables

| Table     | Purpose                                                    |
| --------- | ---------------------------------------------------------- |
| customers | Customer behavior, history, and reliability signals        |
| partners  | Vendor/seller/account performance data                     |
| products  | Category, price band, and product-level risk signals       |
| locations | City, region, and pincode-level demand/risk data           |
| payments  | Payment method and payment status data                     |
| returns   | Return status, return reason, and reverse logistics signal |

### Why Star Schema?

A star schema makes the project more realistic and professional because it resembles how analytics teams structure data for reporting and analysis. It also supports:

* Power BI dashboarding
* SQL joins and aggregations
* KPI calculation
* Feature engineering
* Data modeling discussion in interviews
* Clean separation between facts and dimensions

---

## 14. Model and Business Logic Mapping

| Business Problem            | Method                                      | Business Output                     |
| --------------------------- | ------------------------------------------- | ----------------------------------- |
| Transaction failure risk    | Logistic Regression, Random Forest, XGBoost | Failure probability score           |
| Risk explanation            | SHAP and feature importance                 | Top risk drivers                    |
| Partner deterioration       | Weighted scoring model                      | Partner Health Score                |
| Partner churn warning       | Segment classification                      | Champions, Stable, At-risk, Churned |
| Regional demand uncertainty | Prophet and baseline forecasting            | Regional demand forecast            |
| Action planning             | Rule-based recommendation engine            | Recommended business actions        |
| Financial validation        | ROI simulation                              | Estimated savings                   |
| Intervention testing        | A/B testing framework                       | Scale / stop decision               |

---

## 15. Action Recommendation Logic

The platform should not stop at prediction. It should recommend business actions.

### Transaction-Level Actions

| Risk Level  | Condition                     | Recommended Action                                                    |
| ----------- | ----------------------------- | --------------------------------------------------------------------- |
| High Risk   | Failure probability ≥ 0.70    | Prepaid nudge, confirmation call, address verification, manual review |
| Medium Risk | Failure probability 0.40–0.69 | Monitor, soft nudge, logistics check                                  |
| Low Risk    | Failure probability < 0.40    | Normal processing                                                     |

### Partner-Level Actions

| Segment   | Recommended Action                                   |
| --------- | ---------------------------------------------------- |
| Champions | Growth support, priority placement, incentives       |
| Stable    | Regular monitoring                                   |
| At-risk   | Account manager outreach, SLA plan, partner training |
| Churned   | Win-back campaign or partner replacement strategy    |

### Region-Level Actions

| Region Type               | Recommended Action                                  |
| ------------------------- | --------------------------------------------------- |
| High demand + low supply  | Increase seller onboarding and inventory allocation |
| High risk + high demand   | Improve logistics before aggressive growth          |
| Low demand + high returns | Investigate product-market fit                      |
| Seasonal spike region     | Add temporary inventory and delivery capacity       |

---

## 16. A/B Testing Design

### Experiment Example

Test whether prepaid nudges reduce failure rates among high-risk COD transactions.

### Hypothesis

High-risk COD orders that receive prepaid nudges or confirmation calls will have lower failure rates than similar high-risk COD orders following the normal process.

### Groups

| Group           | Description                        |
| --------------- | ---------------------------------- |
| Control Group   | Normal order process               |
| Treatment Group | Prepaid nudge or confirmation call |

### Metrics

| Metric Type       | Metric                                                      |
| ----------------- | ----------------------------------------------------------- |
| Primary Metric    | Failure rate                                                |
| Secondary Metrics | Prepaid conversion rate, delivery success rate, net savings |
| Guardrail Metrics | Customer drop-off rate, cancellation rate, conversion rate  |
| Business Metric   | ROI and revenue protected                                   |

### Decision Rule

The intervention should be scaled only if:

```text
Treatment failure rate decreases meaningfully
AND customer drop-off does not increase materially
AND net savings are positive
AND operational effort is manageable
```

---

## 17. Expected Business Impact

Since this is a portfolio project using synthetic data, all financial and operational impact will be presented as simulated impact.

Expected impact areas:

| Area                 | Expected Impact                                               |
| -------------------- | ------------------------------------------------------------- |
| Transaction risk     | Early identification of risky orders                          |
| Operations           | Better prioritization of manual checks and confirmation calls |
| Partner management   | Early warning system for weak partners                        |
| Growth               | Better regional expansion decisions                           |
| Leadership reporting | One integrated decision dashboard                             |
| Experimentation      | Structured way to validate business interventions             |
| Finance              | Estimated reduction in preventable failure cost               |

Example impact statement:

> Based on synthetic data and stated assumptions, the platform estimates potential savings by identifying high-risk transactions early and applying targeted interventions such as prepaid nudges, address verification, or confirmation calls. All financial impact is simulated and should be treated as a business scenario, not actual company performance.

---

## 18. Executive Recommendations

### Recommendation 1: Build the transaction risk engine first

Transaction failure has direct financial impact. The first priority should be predicting high-risk transactions and segmenting them into low, medium, and high-risk categories.

### Recommendation 2: Add model explainability before business adoption

Business users need to understand why a transaction is risky. SHAP-based explanations will improve trust and adoption.

### Recommendation 3: Monitor partner health continuously

Partner quality affects failures, SLA adherence, returns, and customer experience. A Partner Health Score can help detect weak partners before they churn.

### Recommendation 4: Use demand forecasting for regional growth planning

Demand forecasting can guide seller onboarding, inventory allocation, delivery capacity, and regional marketing decisions.

### Recommendation 5: Convert insights into actions

Dashboards should not only show metrics. They should recommend business actions based on risk, partner health, and demand opportunity.

### Recommendation 6: Validate interventions through A/B testing

Before scaling prepaid nudges, confirmation calls, or partner incentives, the business should test impact using a control-treatment experiment design.

---

## 19. Technical Implementation Roadmap

| Phase    | Technical Work                    | Business Output                    |
| -------- | --------------------------------- | ---------------------------------- |
| Phase 1  | Business case study               | Clear project direction            |
| Phase 2  | Folder structure and GitHub setup | Professional repository            |
| Phase 3  | Synthetic data generation         | Realistic connected datasets       |
| Phase 4  | Excel validation                  | Assumption checks and ROI workbook |
| Phase 5  | Azure SQL setup                   | Database-backed analytics          |
| Phase 6  | SQL analytics                     | Interview-level business queries   |
| Phase 7  | Python EDA                        | Business insights and charts       |
| Phase 8  | Feature engineering               | Model-ready dataset                |
| Phase 9  | Failure prediction model          | Risk scores and model metrics      |
| Phase 10 | Partner health score              | Partner segmentation               |
| Phase 11 | Demand forecasting                | Regional growth forecast           |
| Phase 12 | SHAP explainability               | Model interpretation               |
| Phase 13 | Recommendation engine             | Action-ready outputs               |
| Phase 14 | ROI simulation                    | Financial impact estimate          |
| Phase 15 | A/B test design                   | Experiment framework               |
| Phase 16 | Power BI dashboard                | Leadership reporting               |
| Phase 17 | Streamlit app                     | Interactive decision tool          |
| Phase 18 | GitHub README                     | Recruiter/interviewer presentation |
| Phase 19 | CV and interview material         | Job-ready storytelling             |

---

## 20. Phase 1 Completion Checklist

| Requirement                              | Status   |
| ---------------------------------------- | -------- |
| Business context defined                 | Complete |
| Problem statement written                | Complete |
| Root-cause hypothesis created            | Complete |
| Problem tree created                     | Complete |
| KPI framework created                    | Complete |
| KPI tree created                         | Complete |
| Business assumptions documented          | Complete |
| Data strategy defined                    | Complete |
| Analytical approach explained            | Complete |
| Solution design created                  | Complete |
| Expected business impact stated honestly | Complete |
| Executive recommendations added          | Complete |
| Technical roadmap created                | Complete |
| No fake real-company claims used         | Complete |


