# Phase 6 — SQL Analytics Guide

## Objective

Phase 6 builds interview-level SQL analytics for the Enterprise Risk & Growth Intelligence Platform.

The goal is to answer real business questions using SQL, including:

- What is the overall business health?
- Which payment methods are riskiest?
- Which partners are at risk of churn?
- Which regions show strong demand and expansion potential?
- Which customers have repeat behavior?
- Which transactions should operations prioritize?

## Important Status Note

Azure SQL deployment is currently paused because Azure subscription setup is pending.

To keep the project moving, this phase includes two tracks:

1. **Azure SQL/T-SQL scripts** in the `sql/` folder for final cloud database execution later.
2. **Local SQLite runner** in `src/run_phase6_sql_locally.py` so the SQL analytics can be practiced and validated now using local CSV files.

## Files Added

| File | Purpose |
|---|---|
| `sql/03_kpi_queries.sql` | Executive KPIs, payment risk, monthly trends, category performance |
| `sql/04_partner_health_queries.sql` | Partner Health Score, segmenting, benchmarking, intervention list |
| `sql/05_demand_queries.sql` | Regional demand, pincode ranking, underserved opportunity score |
| `sql/06_advanced_analysis_queries.sql` | Cohort analysis, repeat customers, rolling averages, action queue |
| `src/run_phase6_sql_locally.py` | Runs local SQL analytics on generated CSVs using SQLite |
| `reports/phase6_sql_analytics_guide.md` | Phase explanation and usage guide |

## How to Run Locally Now

From the project root, run:

```powershell
python src/run_phase6_sql_locally.py
```

This creates:

```text
data/processed/local_analytics.db
data/processed/sql_outputs/
reports/phase6_sql_local_run_summary.md
```

## Local Output Files

The local runner creates CSV outputs for:

| Output | Business Meaning |
|---|---|
| `executive_kpis.csv` | Overall project KPI summary |
| `payment_risk_summary.csv` | Payment method failure and return behavior |
| `regional_demand_summary.csv` | City/region demand and risk summary |
| `category_performance.csv` | Category-level revenue, failure, return, refund analysis |
| `partner_health_score_sql.csv` | Partner Health Score and segment classification |
| `monthly_kpi_trend.csv` | Monthly trend and rolling failure rate |
| `customer_repeat_summary.csv` | Repeat customer behavior |
| `high_risk_action_queue.csv` | Operational action queue for risky transactions |

## SQL Skills Demonstrated

This phase demonstrates:

- Joins
- CTEs
- Aggregations
- CASE WHEN logic
- Window functions
- Ranking
- Rolling averages
- Cohort analysis
- Repeat customer analysis
- Partner performance analysis
- Regional demand analysis
- Revenue-at-risk calculation
- Recommendation/action queue logic

## Interview Explanation

You can explain Phase 6 like this:

> In Phase 6, I wrote advanced SQL queries to turn the synthetic marketplace dataset into business insights. The SQL covered executive KPIs, payment risk, partner health, demand by region, customer repeat behavior, cohort analysis, rolling trends, and revenue-at-risk. Since Azure setup was paused temporarily, I also created a local SQLite runner to validate the logic on CSV data, while keeping Azure SQL/T-SQL scripts ready for cloud execution later.

## Completion Criteria

Phase 6 is complete when:

- SQL query files are added to the `sql/` folder.
- Local SQL runner executes successfully.
- CSV outputs are created in `data/processed/sql_outputs/`.
- `phase6_sql_local_run_summary.md` is generated.
- You can explain at least 5 SQL queries in business language.
