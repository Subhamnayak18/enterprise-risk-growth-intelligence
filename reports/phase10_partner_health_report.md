# Phase 10 — Partner/Vendor Health Intelligence Engine

## Executive Summary

This phase creates an explainable Partner Health Score to monitor seller/vendor quality, identify at-risk partners, flag churn risk, and recommend partner-level interventions.

The score is built using the project formula:

```text
Partner Health Score =
30% Growth Score
+ 25% SLA Score
+ 20% Rating Score
+ 15% Failure Control Score
+ 10% Activity Score
```

All outputs are based on synthetic portfolio data and should not be represented as real company data.

## Key Results

| KPI | Value |
|---|---:|
| Total partners scored | 800 |
| Average Partner Health Score | 66.18 |
| Champion partners | 28 |
| At-risk partners | 114 |
| Churned partners | 96 |
| High churn-risk partners | 38 |

## Business Logic

Partner churn usually does not happen suddenly. It is often preceded by weak operational signals such as declining order growth, lower SLA adherence, rising failures/cancellations, low customer rating, and inactivity.

This score converts those signals into one business-friendly number so operations and partner success teams can prioritize action.

## Partner Segment Summary

| partner_segment   |   partners |   avg_health_score | avg_failure_rate   | avg_sla_adherence   |   avg_rating |   total_orders |   total_revenue |   avg_intervention_priority | partner_share   |
|:------------------|-----------:|-------------------:|:-------------------|:--------------------|-------------:|---------------:|----------------:|----------------------------:|:----------------|
| Champions         |         28 |              82.75 | 1.62%              | 89.64%              |         4.57 |           6132 |     8.21658e+06 |                     22.1721 | 3.50%           |
| Stable            |        562 |              69.27 | 2.72%              | 83.89%              |         4.12 |          80006 |     1.07237e+08 |                     28.0379 | 70.25%          |
| At-risk           |        114 |              55.93 | 4.12%              | 77.55%              |         3.76 |          10535 |     1.39489e+07 |                     34.1323 | 14.25%          |
| Churned           |         96 |              55.47 | 5.46%              | 59.21%              |         4.04 |           3327 |     4.36986e+06 |                     31.8175 | 12.00%          |

## Churn Risk Summary

| churn_risk_flag   |   partners |   avg_health_score | avg_failure_rate   |   total_revenue |   avg_inactive_days |
|:------------------|-----------:|-------------------:|:-------------------|----------------:|--------------------:|
| Medium            |        411 |              63.88 | 2.84%              |     7.12654e+07 |            13.253   |
| Low               |        255 |              74.95 | 2.25%              |     5.57339e+07 |             8.01569 |
| Already Churned   |         96 |              55.47 | 5.46%              |     4.36986e+06 |            13.1354  |
| High              |         38 |              59.28 | 7.94%              |     2.40343e+06 |            16.7632  |

## Category Health Summary

| category_focus     |   partners |   avg_health_score |   at_risk_partners |   churned_partners | avg_failure_rate   |    total_revenue | at_risk_share   |
|:-------------------|-----------:|-------------------:|-------------------:|-------------------:|:-------------------|-----------------:|:----------------|
| Sports             |         35 |              63.26 |                  8 |                  6 | 2.90%              |      1.91939e+06 | 22.86%          |
| Mobile Accessories |         68 |              65.3  |                 14 |                  8 | 3.11%              |      7.67888e+06 | 20.59%          |
| Books & Stationery |         37 |              65.75 |                  7 |                  3 | 2.88%              | 874768           | 18.92%          |
| Footwear           |         53 |              64.95 |                 10 |                  6 | 3.13%              |      7.83871e+06 | 18.87%          |
| Beauty             |         71 |              66.53 |                 12 |                  5 | 3.08%              |      5.10901e+06 | 16.90%          |
| Electronics        |         90 |              64.97 |                 13 |                 14 | 3.58%              |      2.04609e+07 | 14.44%          |
| Home & Kitchen     |        103 |              67.44 |                 13 |                  9 | 3.08%              |      2.23093e+07 | 12.62%          |
| Fashion            |        208 |              67.57 |                 24 |                 21 | 3.18%              |      5.8951e+07  | 11.54%          |
| Personal Care      |         55 |              65.68 |                  6 |                  8 | 3.14%              |      2.47311e+06 | 10.91%          |
| Grocery            |         80 |              65.43 |                  7 |                 16 | 3.65%              |      6.15754e+06 | 8.75%           |

## Top At-Risk Partners for Intervention

| partner_id   | category_focus     | city        | partner_segment   |   partner_health_score | churn_risk_flag   | actual_failure_rate   | sla_adherence_rate   |    total_revenue |   intervention_priority_score |
|:-------------|:-------------------|:------------|:------------------|-----------------------:|:------------------|:----------------------|:---------------------|-----------------:|------------------------------:|
| PAR00121     | Fashion            | Bhubaneswar | At-risk           |                  59.98 | Medium            | 3.03%                 | 91.69%               |      1.25872e+06 |                         53.08 |
| PAR00438     | Home & Kitchen     | Bengaluru   | At-risk           |                  57.23 | Medium            | 5.25%                 | 97.14%               | 495030           |                         52.67 |
| PAR00218     | Mobile Accessories | Surat       | At-risk           |                  57.04 | Medium            | 2.24%                 | 93.02%               | 489294           |                         50.48 |
| PAR00411     | Beauty             | Bengaluru   | Churned           |                  40.73 | Already Churned   | 11.11%                | 54.65%               |   7997.14        |                         49.78 |
| PAR00309     | Sports             | Kolkata     | Churned           |                  45.3  | Already Churned   | 10.00%                | 75.83%               |  18828.1         |                         49.37 |
| PAR00745     | Personal Care      | Coimbatore  | Churned           |                  46.99 | Already Churned   | 25.00%                | 45.13%               |   2791.48        |                         49.3  |
| PAR00584     | Footwear           | Hyderabad   | Churned           |                  34.79 | Already Churned   | 9.09%                 | 52.81%               |  36291.7         |                         49.19 |
| PAR00158     | Electronics        | Ranchi      | Churned           |                  36.65 | Already Churned   | 7.32%                 | 47.14%               |  81944           |                         49.11 |
| PAR00188     | Personal Care      | Chennai     | Churned           |                  39.43 | Already Churned   | 10.53%                | 62.18%               |  36472.3         |                         48.37 |
| PAR00741     | Beauty             | Gurugram    | Churned           |                  41.91 | Already Churned   | 10.53%                | 57.13%               |  22853.2         |                         48.3  |
| PAR00008     | Electronics        | Kochi       | Churned           |                  40.76 | Already Churned   | 16.67%                | 45.00%               |  33463.4         |                         47.74 |
| PAR00774     | Grocery            | Hyderabad   | Churned           |                  42.84 | Already Churned   | 20.00%                | 45.00%               |  18171.5         |                         46.67 |
| PAR00559     | Mobile Accessories | Bengaluru   | At-risk           |                  55.81 | Medium            | 4.65%                 | 79.00%               | 299096           |                         46.51 |
| PAR00677     | Fashion            | Surat       | Churned           |                  50.3  | Already Churned   | 9.88%                 | 55.35%               | 106672           |                         46.44 |
| PAR00767     | Home & Kitchen     | Gurugram    | At-risk           |                  52.84 | High              | 7.89%                 | 76.25%               | 183984           |                         45.64 |

## Recommendation Logic

| Segment | Recommended Action | Business Reason |
|---|---|---|
| Champions | Growth support, priority placement, incentives | Strong partners can drive growth and should be retained. |
| Stable | Regular monitoring | These partners are healthy but should be tracked for early warning signals. |
| At-risk | Account manager outreach, SLA improvement, training, failure review | These partners show weak health signals and may churn without intervention. |
| Churned | Win-back campaign or replacement planning | Business must either recover the partner or replace supply capacity. |

## Technical Logic

The script performs the following steps:

1. Loads raw partners, transactions, payments, returns, and locations data.
2. Aggregates transaction-level performance at partner level.
3. Calculates actual failure rate, return rate, COD share, revenue, recent activity, and recent growth.
4. Builds five normalized score components.
5. Applies the weighted Partner Health Score formula.
6. Segments partners into Champions, Stable, At-risk, and Churned.
7. Creates churn risk flags and intervention recommendations.
8. Saves dashboard-ready CSV files and charts.

## Files Created

```text
data/processed/partner_health_score.csv
data/processed/partner_intervention_recommendations.csv
data/processed/partner_health_outputs/partner_segment_summary.csv
data/processed/partner_health_outputs/partner_churn_risk_summary.csv
data/processed/partner_health_outputs/partner_category_health_summary.csv
data/processed/partner_health_outputs/top_at_risk_partners.csv
images/partner_health_charts/
reports/phase10_partner_health_report.md
```

## Interview Explanation

> I created a Partner Health Score to proactively monitor seller/vendor performance. The score combines growth, SLA adherence, rating, failure control, and activity into one explainable metric. I then segmented partners into Champions, Stable, At-risk, and Churned, and created intervention recommendations such as SLA improvement plans, account manager outreach, seller training, and win-back campaigns. This converts partner analytics into operational action.

## Phase 10 Status

Phase 10 is complete. The project now includes partner health scoring, churn risk flags, segmentation, and business intervention recommendations.
