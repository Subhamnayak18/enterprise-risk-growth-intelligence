# Enterprise Risk & Growth Intelligence Platform

## Subtitle
Predictive Analytics, Partner Health Scoring, Demand Forecasting & Decision Intelligence

## Executive Summary
This project is an end-to-end analytics and decision-intelligence platform for a fast-growing marketplace business. It predicts transaction/order failure risk, monitors partner/vendor health, forecasts regional demand, explains model decisions, recommends business interventions, and designs A/B experiments to validate impact.

> Note: This project uses synthetic but realistic business data. Any impact, savings, or benchmarks shown in this repository are simulated for portfolio and learning purposes.

## Business Problem
Marketplace businesses face operational leakage from failed transactions, partner churn, poor demand visibility, and reactive decision-making. This platform solves the problem by connecting risk analytics, partner intelligence, demand forecasting, explainability, recommendations, and experimentation into one decision layer.

## Key Business Questions
1. Which transactions are likely to fail?
2. Why are those transactions risky?
3. Which partners/vendors are becoming unhealthy?
4. Which regions have the highest future demand?
5. What action should the business take next?
6. How should those actions be tested using A/B experiments?

## Tech Stack
- Python
- SQL
- Azure SQL Database
- Excel
- Power BI
- Streamlit
- Pandas, NumPy
- Scikit-learn, XGBoost
- Prophet
- SHAP
- Matplotlib, Seaborn
- DAX
- Jupyter Notebook
- VS Code
- GitHub

## Project Modules

### 1. Transaction Failure Risk Engine
Builds classification models to estimate failure probability and segment orders into Low, Medium, and High Risk.

### 2. Partner/Vendor Health Intelligence Engine
Creates a weighted Partner Health Score and segments partners into Champions, Stable, At-risk, and Churned.

### 3. Regional Demand Forecasting Engine
Forecasts future demand by region, city, pincode, and product category using time-series methods.

### 4. Action Recommendation Layer
Converts model outputs into business recommendations such as prepaid nudges, confirmation calls, partner outreach, and regional expansion actions.

### 5. Model Explainability Layer
Uses SHAP and feature importance to explain transaction-level and global model risk drivers.

### 6. A/B Testing & Experiment Design
Designs experiments to validate whether recommended interventions reduce failures without harming conversion.

## Repository Structure
```text
enterprise-risk-growth-intelligence/
├── data/
│   ├── raw/
│   ├── processed/
│   └── external/
├── notebooks/
├── sql/
├── src/
├── dashboards/
├── streamlit_app/
├── reports/
├── images/
├── models/
├── logs/
├── README.md
├── requirements.txt
├── .gitignore
└── LICENSE
```

## Current Status
- [x] Phase 1: Business Case Study
- [x] Phase 2: Project Setup
- [ ] Phase 3: Data Generation
- [ ] Phase 4: Excel Validation
- [ ] Phase 5: Azure SQL Database Setup
- [ ] Phase 6: SQL Analytics
- [ ] Phase 7: Python EDA
- [ ] Phase 8: Feature Engineering
- [ ] Phase 9: Failure Prediction Model
- [ ] Phase 10: Partner Health Score
- [ ] Phase 11: Demand Forecasting
- [ ] Phase 12: Model Explainability
- [ ] Phase 13: Recommendation Engine
- [ ] Phase 14: ROI Simulation
- [ ] Phase 15: A/B Testing Design
- [ ] Phase 16: Power BI Dashboard
- [ ] Phase 17: Streamlit App
- [ ] Phase 18: Final README
- [ ] Phase 19: CV & Interview Materials

## How to Run

### 1. Clone the repository
```bash
git clone <your-github-repo-url>
cd enterprise-risk-growth-intelligence
```

### 2. Create virtual environment
```bash
python -m venv .venv
```

### 3. Activate virtual environment

Windows:
```bash
.venv\Scripts\activate
```

Mac/Linux:
```bash
source .venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Launch Jupyter
```bash
jupyter notebook
```

### 6. Run Streamlit app
```bash
streamlit run streamlit_app/app.py
```

## Business Impact
The platform is designed to simulate how a company can reduce preventable transaction failures, identify at-risk partners early, forecast regional demand, prioritize interventions, and validate actions through experiments.

## Skills Demonstrated
- Business case framing
- KPI design
- Data modeling
- SQL analytics
- Python analytics
- Machine learning classification
- Time-series forecasting
- Explainable AI
- Power BI dashboard design
- A/B testing design
- ROI simulation
- Streamlit deployment
- GitHub project documentation

## Disclaimer
This is a portfolio project using synthetic data. It is not based on confidential or proprietary data from any company.
