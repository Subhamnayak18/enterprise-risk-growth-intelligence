# Phase 9 — Failure Prediction Model Guide

## Goal

Train classification models to predict transaction/order failure risk using the Phase 8 modeling dataset.

## Models

1. Logistic Regression baseline
2. Random Forest
3. XGBoost

## Business Priority

Recall is prioritized because missing a true failed transaction is more expensive than incorrectly flagging a safe transaction for review.

## Input Files

- `data/processed/modeling_dataset.csv`
- `data/processed/model_feature_list.csv`

## Run Command

```powershell
python src/model_training.py
```

## Outputs

- `data/processed/model_metrics.csv`
- `data/processed/model_thresholds.csv`
- `data/processed/transaction_risk_scores.csv`
- `data/processed/risk_segment_summary.csv`
- `data/processed/selected_model_feature_importance.csv`
- `models/logistic_regression_model.pkl`
- `models/random_forest_model.pkl`
- `models/xgboost_model.pkl`
- `models/selected_failure_model.pkl`
- `models/selected_model_metadata.json`
- `images/model_charts/roc_curve_model_comparison.png`
- `images/model_charts/precision_recall_curve_comparison.png`
- `images/model_charts/confusion_matrix_*.png`
- `images/model_charts/top_feature_importance_selected_model.png`
- `reports/phase9_failure_prediction_report.md`

## Interview Explanation

In Phase 9, I trained a transaction failure prediction model using leakage-safe features created in Phase 8. I compared Logistic Regression, Random Forest, and XGBoost using AUC-ROC, precision, recall, F1 score, and confusion matrix. Because the business cost of missing real failures is high, recall was prioritized. The final model output includes failure probability, Low/Medium/High risk segmentation, and recommended business actions.

## Important Note

Do not use these leakage columns as model inputs:

- `failure_probability_simulated`
- `payment_status`
- `order_status`
- `is_returned`
- `refund_amount`
- `return_reason`
- `return_date`
- `reverse_logistics_cost`
