# Phase 11 — Regional Demand Forecasting Report

## Objective

Forecast demand by region, category, and city to identify growth opportunities, underserved areas, and expansion priorities.

## Method

The script compares a naive baseline forecast against a model forecast. Prophet is attempted for region-level demand forecasting. If Prophet is unavailable or unstable on the local machine, the script automatically uses a seasonal-trend fallback model.

## Forecast Evaluation Summary

| forecast_level   |   avg_model_mape |   avg_baseline_mape |   avg_improvement_pct |
|:-----------------|-----------------:|--------------------:|----------------------:|
| category         |            12.47 |               17.42 |                 26.18 |
| city             |            12.19 |               16.68 |                 22.31 |
| region           |             9.65 |               16.64 |                 42.18 |

## Top Expansion Opportunities

| city      | region   | opportunity_segment   |   expansion_opportunity_score | recommended_action                                    |
|:----------|:---------|:----------------------|------------------------------:|:------------------------------------------------------|
| Bengaluru | South    | High                  |                         73.98 | Pilot seller onboarding and improve delivery capacity |
| Mumbai    | West     | High                  |                         66.85 | Pilot seller onboarding and improve delivery capacity |
| Delhi     | North    | Medium                |                         64.12 | Monitor demand and maintain current coverage          |
| Gurugram  | North    | Medium                |                         56.86 | Monitor demand and maintain current coverage          |
| Ahmedabad | West     | Medium                |                         56.68 | Fix delivery/logistics risk before aggressive growth  |
| Hyderabad | South    | Medium                |                         56.48 | Monitor demand and maintain current coverage          |
| Chennai   | South    | Medium                |                         56.32 | Monitor demand and maintain current coverage          |
| Pune      | West     | Medium                |                         54.77 | Monitor demand and maintain current coverage          |
| Kolkata   | East     | Medium                |                         54.56 | Monitor demand and maintain current coverage          |
| Surat     | West     | Medium                |                         47.17 | Fix delivery/logistics risk before aggressive growth  |

## Business Interpretation

- Regions and cities with high forecasted demand and manageable risk should be prioritized for seller onboarding, inventory allocation, and marketing.
- High-demand cities with high failure or logistics risk should receive operational improvement before aggressive growth.
- Forecasts are based on synthetic data and should be treated as a portfolio scenario, not real company performance.

## Files Created

- `data/processed/demand_forecast.csv`
- `data/processed/demand_forecast_evaluation.csv`
- `data/processed/expansion_opportunity_score.csv`
- `images/demand_forecasting_charts/`