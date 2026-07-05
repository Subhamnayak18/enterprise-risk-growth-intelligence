# Phase 16 — Power BI DAX Measures

Create these measures in Power BI after importing the Power BI-ready CSV files.

Recommended table for measures: create a blank table named `Measures` and store all measures there.

---

## Executive KPI Measures

```DAX
Total Transactions =
COUNTROWS(fact_transactions_powerbi)
```

```DAX
Total Transaction Value =
SUM(fact_transactions_powerbi[transaction_value])
```

```DAX
Average Order Value =
DIVIDE([Total Transaction Value], [Total Transactions])
```

```DAX
Failed Transactions =
CALCULATE(
    [Total Transactions],
    fact_transactions_powerbi[is_failed] = 1
)
```

```DAX
Failure Rate =
DIVIDE([Failed Transactions], [Total Transactions])
```

```DAX
COD Transactions =
CALCULATE(
    [Total Transactions],
    fact_transactions_powerbi[is_cod] = 1
)
```

```DAX
COD Share =
DIVIDE([COD Transactions], [Total Transactions])
```

```DAX
Returned Transactions =
CALCULATE(
    [Total Transactions],
    fact_transactions_powerbi[is_returned] = 1
)
```

```DAX
Return Rate =
DIVIDE([Returned Transactions], [Total Transactions])
```

```DAX
Revenue at Risk =
SUM(fact_transactions_powerbi[revenue_at_risk])
```

```DAX
Refund Loss =
SUM(fact_transactions_powerbi[refund_amount])
```

---

## Risk Dashboard Measures

```DAX
High Risk Transactions =
CALCULATE(
    [Total Transactions],
    fact_transactions_powerbi[risk_segment] = "High"
)
```

```DAX
Medium Risk Transactions =
CALCULATE(
    [Total Transactions],
    fact_transactions_powerbi[risk_segment] = "Medium"
)
```

```DAX
Low Risk Transactions =
CALCULATE(
    [Total Transactions],
    fact_transactions_powerbi[risk_segment] = "Low"
)
```

```DAX
High Risk Share =
DIVIDE([High Risk Transactions], [Total Transactions])
```

```DAX
Average Failure Probability =
AVERAGE(fact_transactions_powerbi[failure_probability])
```

```DAX
COD Failure Rate =
DIVIDE(
    CALCULATE([Failed Transactions], fact_transactions_powerbi[is_cod] = 1),
    [COD Transactions]
)
```

---

## Partner Dashboard Measures

```DAX
Total Partners =
DISTINCTCOUNT(dim_partners_powerbi[partner_id])
```

```DAX
Average Partner Health Score =
AVERAGE(dim_partners_powerbi[partner_health_score])
```

```DAX
Champion Partners =
CALCULATE(
    DISTINCTCOUNT(dim_partners_powerbi[partner_id]),
    dim_partners_powerbi[partner_segment] = "Champions"
)
```

```DAX
At Risk Partners =
CALCULATE(
    DISTINCTCOUNT(dim_partners_powerbi[partner_id]),
    dim_partners_powerbi[partner_segment] = "At-risk"
)
```

```DAX
Churned Partners =
CALCULATE(
    DISTINCTCOUNT(dim_partners_powerbi[partner_id]),
    dim_partners_powerbi[partner_segment] = "Churned"
)
```

```DAX
At Risk Partner Share =
DIVIDE([At Risk Partners], [Total Partners])
```

---

## Demand Dashboard Measures

```DAX
Forecasted Demand =
SUM(demand_forecast_powerbi[forecasted_demand])
```

```DAX
Actual Demand =
SUM(demand_forecast_powerbi[actual_demand])
```

```DAX
Forecast Error =
[Actual Demand] - [Forecasted Demand]
```

```DAX
Forecast Accuracy % =
1 - DIVIDE(ABS([Forecast Error]), [Actual Demand])
```

```DAX
Average Expansion Opportunity Score =
AVERAGE(expansion_opportunity_powerbi[expansion_opportunity_score])
```

---

## Decision Intelligence Measures

```DAX
Total Recommendations =
COUNTROWS(action_recommendations_powerbi)
```

```DAX
Critical Recommendations =
CALCULATE(
    [Total Recommendations],
    action_recommendations_powerbi[priority_band] = "Critical"
)
```

```DAX
High Priority Recommendations =
CALCULATE(
    [Total Recommendations],
    action_recommendations_powerbi[priority_band] = "High"
)
```

```DAX
Estimated Net Savings =
SUM(roi_simulation_powerbi[net_savings])
```

```DAX
Average ROI % =
AVERAGE(roi_simulation_powerbi[roi_pct])
```

---

## Formatting Recommendations

Format these as currency:

- Total Transaction Value
- Average Order Value
- Revenue at Risk
- Refund Loss
- Estimated Net Savings

Format these as percentages:

- Failure Rate
- COD Share
- Return Rate
- High Risk Share
- COD Failure Rate
- At Risk Partner Share
- Forecast Accuracy %
- Average ROI %
