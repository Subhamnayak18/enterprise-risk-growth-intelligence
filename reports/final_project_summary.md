# Enterprise Risk & Growth Intelligence Platform

## Project Overview

This project is an end-to-end analytics and decision intelligence platform designed to simulate how a modern marketplace or e-commerce business can monitor risk, improve partner performance, forecast demand, and prioritize business actions.

The project combines data engineering, SQL analytics, Python analysis, machine learning, forecasting, Power BI dashboards, Streamlit app development, and business decision intelligence.

The main goal of the project is to move from raw business data to actionable recommendations.

---

## Business Problem

Marketplace and e-commerce businesses face multiple operational challenges:

- Transaction failures
- High COD dependency
- Product returns
- Revenue at risk
- Partner churn
- Poor partner SLA performance
- Regional demand imbalance
- Difficulty prioritizing interventions
- Unclear ROI of business actions

This project solves these problems by building a complete analytics system that identifies risk, explains drivers, forecasts demand, scores partner health, and recommends business actions.

---

## Key Business Modules

### 1. Transaction Risk Monitoring

This module identifies risky transactions based on payment method, city, order value, logistics risk, COD dependency, and historical failure patterns.

Key outputs:

- Failure rate
- COD share
- Revenue at risk
- Risk segment
- Transaction-level risk scores
- High-risk action queue

---

### 2. Partner Health Scoring

This module scores partners using business and operational indicators.

Partner Health Score is based on:

- Growth
- SLA performance
- Rating
- Failure control
- Activity level

Partner segments include:

- Champions
- Stable partners
- At-risk partners
- Churned partners

---

### 3. Demand Forecasting

This module forecasts future demand across regions, cities, and categories.

It supports:

- Demand trend monitoring
- Category-level demand forecasting
- Regional growth analysis
- Expansion opportunity scoring
- Top expansion city identification

---

### 4. Recommendation Engine

This module converts analytics outputs into business actions.

Recommendations are created for:

- Transaction risk interventions
- Partner health interventions
- Regional growth actions

Each recommendation includes:

- Priority score
- Priority band
- Business owner
- Expected impact
- Recommended action

---

### 5. ROI Simulation

This module estimates the financial impact of interventions.

It compares:

- Gross savings
- Intervention cost
- Net savings
- ROI percentage

Important insight:

Broad interventions showed negative ROI in some scenarios. This means business actions should be targeted carefully toward high-risk and high-value cases instead of applying costly interventions to all transactions.

---

## Tools and Technologies Used

### Programming and Analysis

- Python
- Pandas
- NumPy
- Scikit-learn
- XGBoost
- Matplotlib

### SQL

- SQLite for local SQL analytics
- Azure SQL setup prepared but deployment paused for later subscription activation

### Business Intelligence

- Power BI
- DAX
- Data modeling
- KPI dashboarding
- Slicers
- Conditional formatting
- Star schema

### App Development

- Streamlit
- Interactive filters
- KPI cards
- Charts
- Data tables

### Documentation

- Markdown reports
- Business case study
- Data dictionary
- Phase-wise reports

---

## Data Sources

The project uses realistic synthetic datasets generated using Python.

Datasets include:

- customers
- partners
- products
- locations
- transactions
- payments
- returns

The data was generated to simulate realistic marketplace behavior, including:

- COD dependency
- transaction failures
- product returns
- partner churn behavior
- demand seasonality
- regional variation
- transaction value distribution

Synthetic data was used because the project is a portfolio project and does not rely on confidential company data.

---

## Machine Learning Model

A transaction failure prediction model was trained using engineered features.

Models compared:

- Logistic Regression
- Random Forest
- XGBoost

The final selected model was chosen based on business priority. Recall was prioritized because missing risky failed transactions is more costly than flagging some extra transactions for review.

Model output:

- Failure probability
- Risk segment
- Transaction risk score
- Action recommendations

---

## Power BI Dashboard

A complete 5-page Power BI dashboard was created.

Pages:

1. Executive Dashboard
2. Risk Dashboard
3. Partner Health Dashboard
4. Demand Forecast Dashboard
5. Decision Intelligence Dashboard

The dashboard includes:

- KPI cards
- Trend charts
- Risk segmentation
- Partner health analysis
- Demand forecasting visuals
- Recommendation analysis
- ROI scenario analysis

---

## Streamlit App

A Streamlit decision intelligence app was created to make the project interactive outside Power BI.

The app includes:

1. Executive Overview
2. Transaction Risk
3. Partner Health
4. Demand Forecast
5. Recommendations & ROI

The app reads processed CSV outputs and allows interactive exploration of project results.

---

## Key Business Insights

1. COD transactions show higher failure risk compared with digital payment methods.
2. Fashion and Footwear categories contribute strongly to return risk.
3. Some cities show higher failure and demand risk patterns.
4. Partner health scoring helps identify partners needing intervention.
5. Demand forecasting highlights regional and city-level growth opportunities.
6. Broad interventions may reduce ROI, so actions should be targeted.
7. Decision intelligence helps convert analytics into prioritized business actions.

---

## Project Outcome

This project demonstrates the ability to build an end-to-end analytics solution from business problem definition to final decision dashboard and app.

The project covers:

- Business understanding
- Data generation
- Data validation
- SQL analytics
- Python EDA
- Feature engineering
- Machine learning
- Forecasting
- Explainability
- Recommendation logic
- ROI simulation
- A/B testing design
- Power BI dashboarding
- Streamlit app development
- Final documentation

---

## Current Status

Completed:

- Business case study
- Synthetic data generation
- Excel validation
- Local SQL analytics
- Python EDA
- Feature engineering
- Failure prediction model
- Partner health scoring
- Demand forecasting
- Model explainability
- Recommendation engine
- ROI simulation
- A/B testing design
- Power BI dashboard
- Streamlit app
- Final documentation packaging

Paused for later:

- Azure SQL deployment, because Azure subscription activation is pending

---

## Final Project Status

Project Status: Completed for local portfolio version.

Azure SQL deployment can be added later as a cloud extension.