# Phase 15 — A/B Testing Plan

## Experiment Name

High-risk COD prepaid nudge / confirmation call experiment

## Business Objective

Validate whether targeted interventions reduce failed transactions among high-risk COD orders without harming customer conversion or increasing drop-off.

## Hypothesis

High-risk COD orders that receive prepaid nudges or confirmation calls will have a lower failure rate than similar high-risk COD orders that follow the normal process.

## Groups

| Group | Description |
|---|---|
| Control | Normal order process |
| Treatment | Prepaid nudge or customer confirmation call |

## Group Balance Snapshot

| experiment_group   |   orders |   actual_failure_rate |   avg_model_risk |
|:-------------------|---------:|----------------------:|-----------------:|
| Control            |    22295 |                0.0466 |           0.5262 |
| Treatment          |    22298 |                0.0474 |           0.5262 |

## Metrics Framework

| metric_type   | metric                  | definition                                 | desired_direction              | decision_use                                           |
|:--------------|:------------------------|:-------------------------------------------|:-------------------------------|:-------------------------------------------------------|
| Primary       | Failure rate            | Failed orders / eligible orders            | Should decrease                | Scale if treatment decreases failure rate meaningfully |
| Secondary     | Prepaid conversion rate | Prepaid orders / treatment orders          | Should increase                | Shows whether nudge changes payment behavior           |
| Secondary     | Delivery success rate   | Delivered orders / eligible orders         | Should increase                | Confirms operational improvement                       |
| Secondary     | Net savings             | Prevented failure cost - intervention cost | Should be positive             | Validates business value                               |
| Guardrail     | Customer drop-off rate  | Dropped orders / eligible orders           | Should not increase materially | Prevents harming conversion                            |
| Guardrail     | Cancellation rate       | Cancelled orders / eligible orders         | Should not increase materially | Checks customer friction                               |
| Guardrail     | Conversion rate         | Completed orders / eligible users          | Should remain stable           | Protects revenue growth                                |

## Sample Size Logic

|   baseline_failure_rate |   expected_relative_reduction |   expected_treatment_failure_rate |   alpha |   power |   required_sample_size_per_group |   required_total_sample_size |   available_eligible_transactions | sample_size_status   |
|------------------------:|------------------------------:|----------------------------------:|--------:|--------:|---------------------------------:|-----------------------------:|----------------------------------:|:---------------------|
|                   0.047 |                           0.2 |                            0.0376 |    0.05 |     0.8 |                             7188 |                        14376 |                             44593 | Enough data          |

## Decision Rule

Scale the intervention only if:

1. Treatment failure rate decreases meaningfully versus control.
2. Customer drop-off and cancellation do not increase materially.
3. Net savings are positive after intervention cost.
4. Operational effort is manageable for risk or support teams.

## Risks and Guardrails

- The intervention may reduce failures but increase customer friction.
- Confirmation calls may not scale if operational effort is too high.
- Treatment should be randomized only among eligible high-risk orders to avoid bias.
- Results should be monitored by payment method, city, risk segment, and customer segment.

## Files Created

- `data/processed/ab_test_design/experiment_assignment_plan.csv`
- `data/processed/ab_test_design/ab_test_metrics_framework.csv`
- `data/processed/ab_test_design/sample_size_logic.csv`
- `sql/07_ab_test_queries.sql`