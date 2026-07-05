# Phase 14 — ROI Simulation Report

## Objective

Estimate the financial impact of applying targeted interventions to high-risk transactions.

## Important Note

All values are simulated using synthetic portfolio data. These are not real company savings.

## Key Assumptions

| Assumption | Value |
|---|---:|
| Average failed transaction cost | ₹90 |
| Intervention cost per reviewed order | ₹8 |
| Prevention success rates tested | 18%, 20%, 22% |

## Top ROI Scenarios

| scenario                        |   monthly_orders |   high_or_medium_risk_share |   intervention_orders |   assumed_failure_rate_in_intervention_pool |   prevention_rate |   avg_failed_transaction_cost |   intervention_cost_per_order |   expected_prevented_failures |   gross_savings |   intervention_cost |       net_savings |   roi_pct |
|:--------------------------------|-----------------:|----------------------------:|----------------------:|--------------------------------------------:|------------------:|------------------------------:|------------------------------:|------------------------------:|----------------:|--------------------:|------------------:|----------:|
| Current synthetic dataset scale |             4167 |                       0.468 |                  1950 |                                        0.05 |              0.22 |                            90 |                             8 |                            21 |         1929    |     15601.6         |  -13672.6         |    -87.64 |
| Current synthetic dataset scale |             4167 |                       0.468 |                  1950 |                                        0.05 |              0.2  |                            90 |                             8 |                            19 |         1753.64 |     15601.6         |  -13847.9         |    -88.76 |
| Current synthetic dataset scale |             4167 |                       0.468 |                  1950 |                                        0.05 |              0.18 |                            90 |                             8 |                            18 |         1578.28 |     15601.6         |  -14023.3         |    -89.88 |
| Startup scale                   |            50000 |                       0.468 |                 23400 |                                        0.05 |              0.22 |                            90 |                             8 |                           257 |        23146.2  |    187204           | -164058           |    -87.64 |
| Startup scale                   |            50000 |                       0.468 |                 23400 |                                        0.05 |              0.2  |                            90 |                             8 |                           234 |        21042    |    187204           | -166162           |    -88.76 |
| Startup scale                   |            50000 |                       0.468 |                 23400 |                                        0.05 |              0.18 |                            90 |                             8 |                           210 |        18937.8  |    187204           | -168266           |    -89.88 |
| Mid-size marketplace scale      |           250000 |                       0.468 |                117002 |                                        0.05 |              0.22 |                            90 |                             8 |                          1286 |       115731    |    936020           | -820289           |    -87.64 |
| Mid-size marketplace scale      |           250000 |                       0.468 |                117002 |                                        0.05 |              0.2  |                            90 |                             8 |                          1169 |       105210    |    936020           | -830810           |    -88.76 |
| Mid-size marketplace scale      |           250000 |                       0.468 |                117002 |                                        0.05 |              0.18 |                            90 |                             8 |                          1052 |        94689    |    936020           | -841331           |    -89.88 |
| Large enterprise scale          |          1000000 |                       0.468 |                468010 |                                        0.05 |              0.22 |                            90 |                             8 |                          5144 |       462924    |         3.74408e+06 |      -3.28116e+06 |    -87.64 |

## Business Interpretation

The ROI model helps leadership understand whether interventions such as prepaid nudges, confirmation calls, or address verification can be financially justified. The model should be treated as a scenario calculator, not a confirmed business result.

## Files Created

- `data/processed/roi_simulation_table.csv`
- `data/processed/roi_sensitivity_analysis.csv`
- `reports/roi_simulation.xlsx`
- `images/roi_charts/01_roi_net_savings_by_scale.png`