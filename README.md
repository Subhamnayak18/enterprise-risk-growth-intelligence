# Enterprise Risk & Growth Intelligence Platform

**End-to-end marketplace analytics and decision intelligence project using Python, SQL, Machine Learning, Power BI, and Streamlit.**

This project simulates how a marketplace or e-commerce business can monitor transaction risk, track partner health, forecast demand, prioritize business actions, and evaluate intervention ROI.

> This is a portfolio project built using realistic synthetic data. No confidential or company-owned data is used. All business impact, savings, and benchmark values are simulated for learning and demonstration purposes.

---

## Project Overview

Marketplace businesses often lose revenue because of failed transactions, high COD dependency, product returns, weak partner performance, poor demand visibility, and reactive decision-making.

I built this project to create a full decision intelligence workflow that moves from raw business data to business-ready recommendations.

The project covers:

1. Realistic synthetic marketplace data generation  
2. Excel-based validation of KPIs  
3. SQL analytics pipeline  
4. Python exploratory data analysis  
5. Feature engineering  
6. Transaction failure prediction model  
7. Partner health scoring  
8. Demand forecasting  
9. Model explainability  
10. Recommendation engine  
11. ROI simulation  
12. A/B testing design  
13. Power BI dashboard  
14. Streamlit decision app  
15. Final business documentation  

The final result is a complete analytics product, not just a machine learning model or a dashboard.

---

## Business Problem

A fast-growing marketplace needs to reduce operational leakage and improve decision-making across risk, partner performance, demand planning, and business interventions.

Common problems include:

- Failed transactions
- High Cash-on-Delivery dependency
- Product returns
- Revenue at risk
- Partner churn
- Poor partner SLA performance
- Regional demand imbalance
- Lack of clear recommendation prioritization
- Unclear ROI of business actions

This project solves the problem by combining analytics, machine learning, forecasting, recommendations, dashboards, and experimentation into one decision layer.

---

## Key Business Questions

This project answers questions such as:

- Which transactions are most likely to fail?
- Why are some transactions riskier than others?
- Which payment methods create higher operational risk?
- Which cities or regions show higher failure patterns?
- Which product categories drive higher returns?
- Which partners are healthy, at risk, or churned?
- Which regions or cities have future demand potential?
- What action should the business take next?
- Which recommendations should be prioritized?
- Will interventions create positive ROI?
- How can recommended actions be validated using A/B testing?

---

## Solution Architecture

```text
Raw Synthetic Data
        ↓
Excel Validation + Data Dictionary
        ↓
SQL Analytics
        ↓
Python EDA + Feature Engineering
        ↓
Machine Learning + Forecasting + Partner Scoring
        ↓
Explainability + Recommendations + ROI Simulation
        ↓
Power BI Dashboard + Streamlit App
        ↓
Business Decision Intelligence
```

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

A weighted Partner Health Score was created to monitor vendor and partner performance.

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

Demand forecasting was built for city, region, and category-level planning.

Outputs include:

- Forecasted demand trend
- Forecast demand by city
- Forecast demand by region
- Forecast demand by category
- Expansion opportunity score
- Top expansion cities

---

### 4. Model Explainability

The explainability layer helps understand why the model predicts certain transactions as risky.

It includes:

- Feature importance
- Global risk drivers
- Business interpretation of model behavior
- Explainability outputs for dashboarding and reporting

---

### 5. Recommendation Engine

The recommendation layer converts analytics outputs into business actions.

Example recommendations:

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

### 6. ROI Simulation

The ROI module estimates whether interventions are financially worth doing.

Metrics include:

- Gross savings
- Intervention cost
- Net savings
- ROI percentage

One key insight from the simulation is that broad interventions can become unprofitable. Targeted interventions on high-risk and high-value cases are more practical.

---

### 7. A/B Testing Design

An experiment design was created to validate whether recommended interventions reduce transaction failures.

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
```

---

## Streamlit App

A Streamlit app was created to make the project interactive outside Power BI.

App sections:

1. Executive Overview  
2. Transaction Risk  
3. Partner Health  
4. Demand Forecast  
5. Recommendations & ROI  

Run the app:

```bash
streamlit run streamlit_app/app.py
```

---

## Tech Stack

### Programming and Analysis

- Python
- Pandas
- NumPy
- Scikit-learn
- XGBoost
- Matplotlib

### SQL

- SQLite for local SQL analytics
- Azure SQL scripts prepared for cloud deployment

### BI and Dashboarding

- Power BI
- DAX
- Star schema modeling
- KPI cards
- Slicers
- Conditional formatting

### App Development

- Streamlit

### Documentation and Validation

- Excel
- Markdown reports
- Data dictionary
- Business case documentation

---

## Repository Structure

```text
enterprise-risk-growth-intelligence/
│
├── data/
│   ├── raw/                         # Synthetic source datasets
│   └── processed/                   # Processed analytics outputs
│
├── dashboards/                      # Power BI dashboard file
│
├── images/                          # Charts and dashboard screenshots
│
├── models/                          # Trained model artifacts
│
├── notebooks/                       # Notebook notes / README
│
├── reports/                         # Business and phase reports
│   └── guides/                      # Development/run guides
│
├── sql/                             # SQL scripts and query templates
│
├── src/                             # Main Python scripts
│
├── streamlit_app/                   # Streamlit application
│
├── README.md
├── requirements.txt
├── .gitignore
└── LICENSE
```

---

## Key Outputs

### Data Outputs

```text
data/raw/
data/processed/transaction_risk_scores.csv
data/processed/partner_health_score.csv
data/processed/demand_forecast.csv
data/processed/action_recommendations.csv
data/processed/roi_simulation_table.csv
```

### Reports

```text
reports/business_case_study.md
reports/final_project_summary.md
reports/phase9_failure_prediction_report.md
reports/phase10_partner_health_report.md
reports/phase11_demand_forecasting_report.md
reports/phase13_recommendation_engine_report.md
reports/phase14_roi_simulation_report.md
reports/phase16_powerbi_dashboard_report.md
reports/phase17_streamlit_app_report.md
```

### Dashboard

```text
dashboards/powerbi_dashboard.pbix
```

### Streamlit App

```text
streamlit_app/app.py
```

---

## How to Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/Subhamnayak18/enterprise-risk-growth-intelligence.git
cd enterprise-risk-growth-intelligence
```

### 2. Create virtual environment

```bash
python -m venv .venv
```

### 3. Activate virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Mac/Linux:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run Streamlit app

```bash
streamlit run streamlit_app/app.py
```

---

## Project Workflow

The project was built in phases:

- Business case study
- Project setup
- Synthetic data generation
- Excel validation
- SQL analytics
- Python EDA
- Feature engineering
- Failure prediction modeling
- Partner health scoring
- Demand forecasting
- Model explainability
- Recommendation engine
- ROI simulation
- A/B testing design
- Power BI dashboard
- Streamlit app
- Final documentation and packaging

---

## Key Business Insights

- COD transactions show higher failure risk than digital payment methods.
- Fashion and Footwear categories contribute strongly to return risk.
- Partner health scoring helps identify vendors that need early intervention.
- Demand forecasting highlights cities and regions with expansion potential.
- Recommendation prioritization helps assign actions to the right business owner.
- ROI simulation shows that interventions should be targeted, not applied broadly.
- A/B testing is needed before scaling interventions in production.

---

## Current Status

Completed:

- Synthetic data generation
- Excel validation
- SQL analytics
- Python EDA
- Feature engineering
- Machine learning model
- Partner health scoring
- Demand forecasting
- Explainability
- Recommendation engine
- ROI simulation
- A/B testing design
- Power BI dashboard
- Streamlit app
- Final reports and documentation

Paused for later:

- Azure SQL deployment  
  Azure SQL scripts are prepared, but actual deployment is paused because subscription activation is pending.

---

## What I Learned

This project helped me practice:

- Turning a business problem into measurable KPIs
- Designing connected datasets
- Writing SQL analytics queries
- Building ML models with business trade-offs
- Explaining model outputs
- Creating executive Power BI dashboards
- Building a Streamlit analytics app
- Thinking about ROI and experimentation
- Packaging an end-to-end project for portfolio presentation

---

## Disclaimer

This project uses synthetic data generated for learning and portfolio purposes.  
All business impact, savings, and benchmark values are simulated and should not be interpreted as real company performance.
