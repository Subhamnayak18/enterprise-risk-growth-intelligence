# Phase 11 to Phase 15 Run Guide

Copy the files from this ZIP into your project root. Then run each command one by one from VS Code terminal with `.venv` activated.

## Phase 11 — Demand Forecasting

```powershell
python src/demand_forecasting.py
```

Main outputs:
- `data/processed/demand_forecast.csv`
- `data/processed/demand_forecast_evaluation.csv`
- `data/processed/expansion_opportunity_score.csv`
- `reports/phase11_demand_forecasting_report.md`

## Phase 12 — Model Explainability

```powershell
python src/explainability.py
```

Main outputs:
- `data/processed/model_explainability_outputs/`
- `images/explainability_charts/`
- `reports/phase12_model_explainability_report.md`

## Phase 13 — Recommendation Engine

```powershell
python src/recommendation_engine.py
```

Main outputs:
- `data/processed/action_recommendations.csv`
- `data/processed/recommendation_outputs/`
- `reports/phase13_recommendation_engine_report.md`

## Phase 14 — ROI Simulation

```powershell
python src/roi_simulation.py
```

Main outputs:
- `data/processed/roi_simulation_table.csv`
- `data/processed/roi_sensitivity_analysis.csv`
- `reports/roi_simulation.xlsx`
- `reports/phase14_roi_simulation_report.md`

## Phase 15 — A/B Testing Design

```powershell
python src/ab_testing_design.py
```

Main outputs:
- `data/processed/ab_test_design/`
- `reports/ab_testing_plan.md`
- `sql/07_ab_test_queries.sql`

## Important Sequence

Run these phases in this exact order:

1. Phase 11
2. Phase 12
3. Phase 13
4. Phase 14
5. Phase 15

Phase 13 needs Phase 11 output. Phase 12 needs Phase 9 output. Phase 14 and 15 need Phase 9 risk scores.
