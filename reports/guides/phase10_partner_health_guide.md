# Phase 10 — Partner/Vendor Health Intelligence Engine Guide

## Goal

Create a Partner Health Score to monitor seller/vendor performance, identify churn risk, classify partners into business segments, and recommend intervention actions.

## Required Inputs

The script uses these Phase 3 raw files:

```text
data/raw/partners.csv
data/raw/transactions.csv
data/raw/payments.csv
data/raw/returns.csv
data/raw/locations.csv
```

## Run Command

From the project root:

```powershell
python src/partner_scoring.py
```

## Output Files

```text
data/processed/partner_health_score.csv
data/processed/partner_intervention_recommendations.csv
data/processed/partner_health_outputs/partner_segment_summary.csv
data/processed/partner_health_outputs/partner_churn_risk_summary.csv
data/processed/partner_health_outputs/partner_category_health_summary.csv
data/processed/partner_health_outputs/top_at_risk_partners.csv
data/processed/partner_health_outputs/partner_health_score_formula.csv
data/processed/partner_health_outputs/partner_health_metadata.json
images/partner_health_charts/
reports/phase10_partner_health_report.md
```

## Formula

```text
Partner Health Score =
30% Growth Score
+ 25% SLA Score
+ 20% Rating Score
+ 15% Failure Control Score
+ 10% Activity Score
```

## Segment Logic

| Segment | Logic |
|---|---|
| Champions | Score >= 80 and not churned |
| Stable | Score 60–79 and not churned |
| At-risk | Score < 60 and not churned |
| Churned | Churned flag, churned status, or very high inactivity |

## Business Logic

The Partner Health Score converts multiple operational signals into one explainable number. This helps partner success, operations, and growth teams prioritize which partners need support, which partners can drive growth, and which partners require win-back or replacement planning.

## Interview Explanation

> I built a Partner Health Score using growth, SLA adherence, rating, failure control, and activity. Then I segmented partners into Champions, Stable, At-risk, and Churned. For each segment, I mapped practical interventions such as account manager outreach, SLA improvement plans, seller training, growth incentives, or win-back campaigns. This made the project decision-oriented, not just analytical.
