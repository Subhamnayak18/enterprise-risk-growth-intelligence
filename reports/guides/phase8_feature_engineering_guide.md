# Phase 8 Feature Engineering Guide

## Goal

Convert the raw synthetic marketplace tables into a model-ready dataset for transaction failure prediction.

## Inputs

The script reads:

- `data/raw/customers.csv`
- `data/raw/partners.csv`
- `data/raw/products.csv`
- `data/raw/locations.csv`
- `data/raw/transactions.csv`
- `data/raw/payments.csv`
- `data/raw/returns.csv`

## Run Command

From the project root:

```powershell
python src/feature_engineering.py
```

## Outputs

- `data/processed/modeling_dataset.csv`
- `data/processed/model_feature_list.csv`
- `data/processed/feature_engineering_summary.csv`
- `data/processed/feature_engineering_quality_checks.csv`
- `data/processed/feature_sets.json`
- `reports/phase8_feature_engineering_report.md`

## Feature Groups Created

- Customer historical behavior
- Partner historical behavior
- Partner Health Score
- Location risk
- Product/category risk
- Payment method and COD signals
- Transaction value bands
- Date and seasonality features
- SLA risk features
- Risk interaction features
- One-hot encoded categorical variables

## Important Leakage Rule

Do not use `failure_probability_simulated` as a model feature. It was used internally while creating synthetic data and would make the model unfairly strong.

Also avoid post-outcome columns such as:

- `order_status`
- `payment_status`
- `is_returned`
- `refund_amount`
- `return_reason`
- `return_date`
- `reverse_logistics_cost`

The approved model features are saved in:

```text
 data/processed/model_feature_list.csv
```

Use this feature list in Phase 9 model training.
