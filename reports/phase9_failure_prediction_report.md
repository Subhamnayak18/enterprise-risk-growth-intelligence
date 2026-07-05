# Phase 9 — Failure Prediction Model Report

## Objective

This phase trains and compares classification models to predict whether a transaction/order is likely to fail.

The business goal is to identify risky transactions early so that teams can apply interventions such as prepaid nudges, customer confirmation, address verification, logistics checks, or manual review.

## Business Priority

Recall is prioritized because missing a real failed transaction is more expensive than incorrectly flagging some safe transactions for additional review.

## Dataset

- Training rows: 80,000
- Test rows: 20,000
- Approved model features used: 122
- Target variable: `is_failed`

## Models Trained

1. Logistic Regression baseline
2. Random Forest
3. XGBoost

## Model Comparison

| model_name          |   threshold |   auc_roc |   precision |   recall |   f1_score |   true_negative |   false_positive |   false_negative |   true_positive | business_note                                               |
|:--------------------|------------:|----------:|------------:|---------:|-----------:|----------------:|-----------------:|-----------------:|----------------:|:------------------------------------------------------------|
| XGBoost             |       0.16  |    0.5566 |      0.0366 |   0.812  |     0.0701 |            5127 |            14208 |              125 |             540 | Recall prioritized because missing real failures is costly. |
| Logistic Regression |       0.475 |    0.6299 |      0.0442 |   0.7128 |     0.0832 |            9084 |            10251 |              191 |             474 | Recall prioritized because missing real failures is costly. |
| Random Forest       |       0.28  |    0.6007 |      0.044  |   0.7083 |     0.0828 |            9090 |            10245 |              194 |             471 | Recall prioritized because missing real failures is costly. |

## Selected Model

**Selected model:** XGBoost

The selected model was chosen using a business-weighted score that prioritizes recall, then AUC-ROC, F1 score, and precision.

## Risk Segmentation Logic

| Risk Segment | Probability Rule | Business Action |
|---|---|---|
| High Risk | Failure probability >= 0.70 | Prepaid nudge, confirmation call, address verification, manual review |
| Medium Risk | Failure probability 0.40 to 0.69 | Monitor, soft nudge, logistics check |
| Low Risk | Failure probability < 0.40 | Normal processing |

## Risk Segment Summary

| risk_segment   |   transactions |   actual_failures |   avg_failure_probability |   total_transaction_value |   actual_failure_rate |
|:---------------|---------------:|------------------:|--------------------------:|--------------------------:|----------------------:|
| High Risk      |           1221 |               308 |                  0.731265 |               2.52803e+06 |             0.252252  |
| Low Risk       |          53199 |               643 |                  0.256105 |               6.62989e+07 |             0.0120867 |
| Medium Risk    |          45580 |              2030 |                  0.517323 |               6.49457e+07 |             0.0445371 |

## Outputs Created

- `data/processed/model_metrics.csv`
- `data/processed/model_thresholds.csv`
- `data/processed/transaction_risk_scores.csv`
- `data/processed/risk_segment_summary.csv`
- `data/processed/selected_model_feature_importance.csv`
- `models/selected_failure_model.pkl`
- `models/selected_model_metadata.json`
- `images/model_charts/roc_curve_model_comparison.png`
- `images/model_charts/precision_recall_curve_comparison.png`
- `images/model_charts/confusion_matrix_*.png`
- `images/model_charts/top_feature_importance_selected_model.png`

## Model Limitations

- The dataset is synthetic and based on simulated business assumptions.
- Model performance should be interpreted as portfolio-project performance, not real company performance.
- Probability thresholds should be tuned with real business cost data in production.
- The model does not replace business judgment; it helps prioritize risk review.

## Interview Explanation

In this phase, I trained a baseline Logistic Regression model and compared it with Random Forest and XGBoost. Since the business cost of missing a failed transaction is high, I prioritized recall over precision. I then converted model probabilities into Low, Medium, and High risk segments and attached recommended actions to make the output useful for operations and risk teams.
