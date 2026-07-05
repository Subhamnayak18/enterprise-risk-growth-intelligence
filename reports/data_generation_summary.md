# Phase 3 Data Generation Summary

## Status

Phase 3 synthetic data generation completed successfully.

## Data Generated

| Dataset | Description |
|---|---|
| customers.csv | Customer profiles, segments, risk profile, return propensity |
| partners.csv | Partner/vendor performance, SLA, churn label, category focus |
| products.csv | Product catalog, categories, price, product risk |
| locations.csv | City, region, pincode, demand index, COD preference, logistics risk |
| transactions.csv | Main fact table with transaction records and failure label |
| payments.csv | Payment method and payment status for each transaction |
| returns.csv | Return label, return reason, refund, and reverse logistics cost |

## Validation Metrics

| Metric | Value |
|---|---:|
| Customers | 12000 |
| Partners | 800 |
| Products | 600 |
| Locations | 86 |
| Transactions | 100000 |
| Date Range | 2024-01-01 to 2025-12-31 |
| COD Share | 0.7225 |
| Failure Rate | 0.0298 |
| Return Rate Among Delivered Orders | 0.1824 |
| Partner Churn Rate | 0.12 |
| Average Transaction Value | ₹1337.73 |
| Median Transaction Value | ₹1094.23 |

## Business Assumption Check

The generated data is calibrated to match the project assumptions:

- COD share around 72%
- Base transaction failure rate around 3%
- Return rate around 18%
- Partner churn rate around 12%
- Transaction value mostly within a realistic marketplace range

## Important Note

This dataset is synthetic and created for portfolio, learning, GitHub, and interview demonstration purposes. It should not be represented as real company data.
