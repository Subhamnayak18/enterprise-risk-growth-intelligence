## Phase 17 — Streamlit Decision Intelligence App

A Streamlit-based decision intelligence web application was created to make the analytics outputs interactive and accessible outside Power BI.

The app includes five major sections:

1. Executive Overview
- Displays key business KPIs such as transactions, transaction value, failure rate, return rate, COD share, and revenue at risk.
- Provides a quick snapshot of transaction risk by segment.

2. Transaction Risk
- Shows filtered transaction risk metrics.
- Displays failure rate by payment method.
- Identifies cities with higher transaction failure rates.

3. Partner Health
- Shows total partners, average partner health score, and at-risk partner count.
- Displays partner segment distribution.
- Provides a partner health data table for inspection.

4. Demand Forecast
- Shows forecast records, total forecast demand, and average forecast demand.
- Displays forecasted demand trends and top forecast-demand cities.
- Provides demand forecast data for review.

5. Recommendations & ROI
- Shows recommendation counts, critical actions, and average priority score.
- Displays recommendations by priority and action type.
- Provides top recommended actions and ROI simulation data.

The app reads processed project outputs directly from CSV files generated in earlier phases and uses Streamlit caching for efficient loading.

Phase 17 Status: Completed.