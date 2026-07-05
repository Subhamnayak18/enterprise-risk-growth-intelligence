# Phase 7 Python EDA Guide

## Goal

Phase 7 performs exploratory data analysis on the generated marketplace data before feature engineering and modeling.

## Run Command

From the project root:

```powershell
python src/eda_analysis.py
```

## Inputs

The script reads:

- `data/raw/customers.csv`
- `data/raw/partners.csv`
- `data/raw/products.csv`
- `data/raw/locations.csv`
- `data/raw/transactions.csv`
- `data/raw/payments.csv`
- `data/raw/returns.csv`

## Outputs

Processed dataset:

- `data/processed/eda_analysis_dataset.csv`

EDA tables:

- `data/processed/eda_outputs/executive_kpis.csv`
- `data/processed/eda_outputs/payment_method_analysis.csv`
- `data/processed/eda_outputs/regional_demand_analysis.csv`
- `data/processed/eda_outputs/category_performance_analysis.csv`
- `data/processed/eda_outputs/monthly_trend_analysis.csv`
- `data/processed/eda_outputs/partner_performance_analysis.csv`
- `data/processed/eda_outputs/customer_segment_analysis.csv`
- `data/processed/eda_outputs/transaction_value_band_analysis.csv`
- `data/processed/eda_outputs/eda_business_insights.csv`

Charts:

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

Report:

- `reports/phase7_eda_report.md`

## Important Note

Do not use `failure_probability_simulated` as an input feature in ML modeling. It exists only because synthetic data generation used it internally to create the target label.
