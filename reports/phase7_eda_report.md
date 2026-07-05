# Phase 7 Python EDA Report

## Status

Phase 7 exploratory data analysis completed successfully.

## Purpose

This phase validates the synthetic marketplace data from a business analytics perspective before feature engineering and model building.

The EDA focuses on:

- transaction failure distribution
- payment method risk
- transaction value risk
- city and region demand
- category-wise return and failure behavior
- partner performance signals
- monthly seasonality
- customer segment behavior

## Executive KPI Snapshot

| KPI | Value |
|---|---:|
| Total Transactions | 100,000 |
| Total Transaction Value | ₹133,772,599.28 |
| Average Transaction Value | ₹1,337.73 |
| Median Transaction Value | ₹1,094.23 |
| COD Share | 72.25% |
| Failure Rate | 2.98% |
| Return Rate Among Delivered | 18.24% |
| Revenue at Risk | ₹4,435,845.38 |
| Unique Customers | 11,638 |
| Unique Partners | 800 |
| Unique Cities | 20 |

## Key Business Insights

- **Overall scale:** The dataset contains 100,000 transactions with total simulated transaction value of ₹133,772,599.28.
- **COD dependency:** COD share is 72.25%, which is important because COD is usually more operationally risky than prepaid methods.
- **Failure risk:** Overall failure rate is 2.98%; this becomes the baseline for the risk prediction model.
- **Return risk:** Return rate among delivered orders is 18.24%; this affects refund loss and reverse logistics cost.
- **Payment method risk:** COD has the highest observed failure rate at 3.56%.
- **Category return risk:** Fashion has the highest delivered-order return rate at 20.91%.
- **Regional demand:** Bengaluru contributes the highest transaction value among cities in this synthetic dataset.
- **Regional risk:** Guwahati has the highest city-level failure rate at 4.26%.
- **Seasonality:** 2025-10 has the highest transaction volume, showing demand seasonality in the generated data.
- **Value risk:** The >2000 transaction value band has the highest failure rate at 4.19%.

## Output Files Created

### Processed Dataset

- `data/processed/eda_analysis_dataset.csv`

### EDA Summary Tables

- `data/processed/eda_outputs/executive_kpis.csv`
- `data/processed/eda_outputs/payment_method_analysis.csv`
- `data/processed/eda_outputs/regional_demand_analysis.csv`
- `data/processed/eda_outputs/category_performance_analysis.csv`
- `data/processed/eda_outputs/monthly_trend_analysis.csv`
- `data/processed/eda_outputs/partner_performance_analysis.csv`
- `data/processed/eda_outputs/customer_segment_analysis.csv`
- `data/processed/eda_outputs/transaction_value_band_analysis.csv`
- `data/processed/eda_outputs/eda_business_insights.csv`

### EDA Charts

- `images/eda_charts/01_failure_rate_by_payment_method.png`
- `images/eda_charts/02_return_rate_by_category.png`
- `images/eda_charts/03_top_cities_by_transaction_value.png`
- `images/eda_charts/04_demand_vs_failure_by_city.png`
- `images/eda_charts/05_monthly_transaction_volume.png`
- `images/eda_charts/06_monthly_failure_rate.png`
- `images/eda_charts/07_transaction_value_distribution.png`
- `images/eda_charts/08_failure_rate_by_value_band.png`
- `images/eda_charts/09_partner_status_distribution.png`
- `images/eda_charts/10_risk_signal_correlation_heatmap.png`

## Important Modeling Note

The column `failure_probability_simulated` exists only because the synthetic data generation process used it internally to create the failure label.

It must not be used as a model input feature in Phase 8 or Phase 9 because that would create data leakage.

## Phase 7 Business Conclusion

The generated data is suitable for the next phases because it contains meaningful relationships between payment method, location risk, customer behavior, partner quality, product category, demand seasonality, failure risk, and return risk.

Phase 7 is complete when the EDA outputs, charts, and report are generated successfully.
