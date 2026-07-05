# Phase 6 SQL Analytics Local Run Summary

## Status

Phase 6 local SQL analytics completed successfully using SQLite.

## Important Note

Azure SQL deployment is paused until Azure subscription setup is completed. These local SQL outputs are for analysis practice and validation. The Azure SQL/T-SQL scripts are available in the `sql/` folder and can be run later after Azure SQL setup is complete.

## Output Files

| Output | Rows | File |
|---|---:|---|
| executive_kpis | 1 | `data\processed\sql_outputs\executive_kpis.csv` |
| payment_risk_summary | 6 | `data\processed\sql_outputs\payment_risk_summary.csv` |
| regional_demand_summary | 20 | `data\processed\sql_outputs\regional_demand_summary.csv` |
| category_performance | 10 | `data\processed\sql_outputs\category_performance.csv` |
| partner_health_score_sql | 800 | `data\processed\sql_outputs\partner_health_score_sql.csv` |
| monthly_kpi_trend | 24 | `data\processed\sql_outputs\monthly_kpi_trend.csv` |
| customer_repeat_summary | 4 | `data\processed\sql_outputs\customer_repeat_summary.csv` |
| high_risk_action_queue | 100 | `data\processed\sql_outputs\high_risk_action_queue.csv` |

## Business Questions Covered

- Overall executive KPIs
- Payment method risk
- Regional demand and risk
- Category performance
- Partner Health Score segmentation
- Monthly KPI trends and rolling averages
- Customer repeat behavior
- High-risk transaction action queue