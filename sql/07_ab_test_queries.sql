-- Phase 15 — A/B Test Tracking Queries
-- Experiment: High-risk COD prepaid nudge / confirmation call experiment

-- 1. Group balance check
SELECT
    experiment_group,
    COUNT(*) AS assigned_orders,
    AVG(failure_probability) AS avg_predicted_failure_probability
FROM experiment_assignment_plan
GROUP BY experiment_group;

-- 2. Primary metric: failure rate by group
SELECT
    experiment_group,
    COUNT(*) AS orders,
    SUM(is_failed) AS failed_orders,
    CAST(SUM(is_failed) AS FLOAT) / NULLIF(COUNT(*), 0) AS failure_rate
FROM experiment_assignment_plan
GROUP BY experiment_group;

-- 3. Treatment uplift calculation template
WITH group_metrics AS (
    SELECT
        experiment_group,
        CAST(SUM(is_failed) AS FLOAT) / NULLIF(COUNT(*), 0) AS failure_rate
    FROM experiment_assignment_plan
    GROUP BY experiment_group
)
SELECT
    control.failure_rate AS control_failure_rate,
    treatment.failure_rate AS treatment_failure_rate,
    control.failure_rate - treatment.failure_rate AS absolute_failure_reduction,
    (control.failure_rate - treatment.failure_rate) / NULLIF(control.failure_rate, 0) AS relative_failure_reduction
FROM group_metrics control
CROSS JOIN group_metrics treatment
WHERE control.experiment_group = 'Control'
  AND treatment.experiment_group = 'Treatment';