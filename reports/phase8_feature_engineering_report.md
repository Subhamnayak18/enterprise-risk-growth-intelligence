# Phase 8 Feature Engineering Report

## Status

Phase 8 feature engineering completed successfully.

## Objective

The objective of this phase was to convert raw synthetic marketplace data into a model-ready dataset for transaction failure prediction.

## Output Files

| File | Purpose |
|---|---|
| `data/processed/modeling_dataset.csv` | Main feature-engineered dataset for ML modeling |
| `data/processed/model_feature_list.csv` | Approved feature columns for the failure prediction model |
| `data/processed/feature_engineering_summary.csv` | Feature explanation table |
| `data/processed/feature_engineering_quality_checks.csv` | Leakage and data quality checks |

## Dataset Summary

| Metric | Value |
|---|---:|
| Rows | 100,000 |
| Total columns in modeling dataset | 157 |
| Approved model features | 122 |
| Failure rate | 0.0298 |
| COD share | 0.7225 |

## Feature Groups

| feature_group           |   feature_count |
|:------------------------|----------------:|
| Other engineered signal |              39 |
| Product/category        |              18 |
| Partner health          |              17 |
| Customer behavior       |              16 |
| Transaction value/time  |              13 |
| Payment behavior        |              10 |
| Location/logistics      |               7 |
| Risk interaction        |               2 |

## Leakage Controls

The following columns are intentionally excluded from the approved model feature list:

- `failure_probability_simulated`: internal synthetic probability used to generate the label
- `order_status`: directly reveals whether the order failed
- `payment_status`: can reveal failure after the event
- `is_returned`, `refund_amount`, `return_reason`, `return_date`, `reverse_logistics_cost`: post-transaction outcome fields
- IDs and raw text fields that are not direct model inputs

Historical rate features are calculated using only prior transactions through shifted cumulative calculations. This avoids using the current transaction result while creating past behavior features.

## Quality Checks

| check                                  |       value | status   |
|:---------------------------------------|------------:|:---------|
| rows_in_modeling_dataset               | 100000      | OK       |
| target_failure_rate                    |      0.0298 | OK       |
| feature_count                          |    122      | OK       |
| failure_probability_simulated_excluded |      1      | OK       |
| payment_status_excluded                |      1      | OK       |
| order_status_excluded                  |      1      | OK       |
| missing_values_in_features             |      0      | OK       |
| duplicate_transaction_ids              |      0      | OK       |

## Business Interpretation

The engineered features are designed to represent business-readable risk signals:

- Customer reliability and past failure behavior
- Partner SLA performance and health score
- Location/logistics risk
- Product/category risk
- COD/payment risk
- Transaction value and seasonality
- Interaction effects between COD, value, partner risk, and location risk

These features will be used in Phase 9 to train Logistic Regression, Random Forest, and XGBoost models for transaction failure prediction.
