"""
Phase 15 — A/B Testing & Experiment Design
Enterprise Risk & Growth Intelligence Platform

Designs an experiment to validate whether interventions reduce failures among high-risk COD transactions.

Inputs:
- data/processed/transaction_risk_scores.csv

Outputs:
- data/processed/ab_test_design/experiment_assignment_plan.csv
- data/processed/ab_test_design/ab_test_metrics_framework.csv
- data/processed/ab_test_design/sample_size_logic.csv
- reports/ab_testing_plan.md
- sql/07_ab_test_queries.sql
"""

from __future__ import annotations
from pathlib import Path
import hashlib
import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=FutureWarning)

EXPECTED_RELATIVE_REDUCTION = 0.20
ALPHA = 0.05
POWER = 0.80


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def ensure_dirs(root: Path):
    for folder in ["data/processed/ab_test_design", "reports", "sql"]:
        (root / folder).mkdir(parents=True, exist_ok=True)


def to_markdown_safe(df: pd.DataFrame, index=False) -> str:
    try:
        return df.to_markdown(index=index)
    except Exception:
        return df.to_string(index=index)


def stable_random_group(transaction_id: str) -> str:
    h = hashlib.md5(str(transaction_id).encode()).hexdigest()
    return "Treatment" if int(h[:8], 16) % 2 == 0 else "Control"


def build_experiment_population(risk: pd.DataFrame) -> pd.DataFrame:
    work = risk.copy()
    if "payment_method" in work.columns:
        eligible = work[(work["risk_segment"].isin(["High Risk", "Medium Risk"])) & (work["payment_method"].astype(str).str.upper().eq("COD"))].copy()
    else:
        eligible = work[work["risk_segment"].isin(["High Risk", "Medium Risk"])].copy()
    if eligible.empty:
        eligible = work.sort_values("failure_probability", ascending=False).head(min(5000, len(work))).copy()
    eligible["experiment_name"] = "High-risk COD prepaid nudge experiment"
    eligible["experiment_group"] = eligible["transaction_id"].apply(stable_random_group)
    eligible["treatment_action"] = np.where(
        eligible["experiment_group"].eq("Treatment"),
        "Prepaid nudge or customer confirmation call",
        "Normal process",
    )
    eligible["primary_metric"] = "failure_rate"
    eligible["assignment_note"] = "Deterministic 50/50 split using transaction_id hash for reproducibility"
    return eligible


def sample_size_two_proportions(p1: float, p2: float, alpha=0.05, power=0.80) -> int:
    # Normal approximation constants for alpha=0.05 and power=0.80.
    z_alpha = 1.96
    z_power = 0.84
    p_bar = (p1 + p2) / 2
    numerator = (z_alpha * np.sqrt(2 * p_bar * (1 - p_bar)) + z_power * np.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    denominator = (p1 - p2) ** 2
    return int(np.ceil(numerator / denominator)) if denominator > 0 else 0


def create_metric_framework() -> pd.DataFrame:
    return pd.DataFrame(
        [
            ["Primary", "Failure rate", "Failed orders / eligible orders", "Should decrease", "Scale if treatment decreases failure rate meaningfully"],
            ["Secondary", "Prepaid conversion rate", "Prepaid orders / treatment orders", "Should increase", "Shows whether nudge changes payment behavior"],
            ["Secondary", "Delivery success rate", "Delivered orders / eligible orders", "Should increase", "Confirms operational improvement"],
            ["Secondary", "Net savings", "Prevented failure cost - intervention cost", "Should be positive", "Validates business value"],
            ["Guardrail", "Customer drop-off rate", "Dropped orders / eligible orders", "Should not increase materially", "Prevents harming conversion"],
            ["Guardrail", "Cancellation rate", "Cancelled orders / eligible orders", "Should not increase materially", "Checks customer friction"],
            ["Guardrail", "Conversion rate", "Completed orders / eligible users", "Should remain stable", "Protects revenue growth"],
        ],
        columns=["metric_type", "metric", "definition", "desired_direction", "decision_use"],
    )


def create_sample_size_logic(assignment: pd.DataFrame) -> pd.DataFrame:
    baseline_failure_rate = assignment["is_failed"].mean() if "is_failed" in assignment.columns else 0.03
    expected_treatment_failure_rate = baseline_failure_rate * (1 - EXPECTED_RELATIVE_REDUCTION)
    n_per_group = sample_size_two_proportions(baseline_failure_rate, expected_treatment_failure_rate, ALPHA, POWER)
    return pd.DataFrame(
        [
            {
                "baseline_failure_rate": round(baseline_failure_rate, 4),
                "expected_relative_reduction": EXPECTED_RELATIVE_REDUCTION,
                "expected_treatment_failure_rate": round(expected_treatment_failure_rate, 4),
                "alpha": ALPHA,
                "power": POWER,
                "required_sample_size_per_group": n_per_group,
                "required_total_sample_size": n_per_group * 2,
                "available_eligible_transactions": len(assignment),
                "sample_size_status": "Enough data" if len(assignment) >= n_per_group * 2 else "Need longer experiment window or larger eligible population",
            }
        ]
    )


def write_sql(root: Path):
    sql = """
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
"""
    (root / "sql/07_ab_test_queries.sql").write_text(sql.strip(), encoding="utf-8")


def write_report(root: Path, assignment: pd.DataFrame, metrics: pd.DataFrame, sample_logic: pd.DataFrame):
    group_balance = assignment.groupby("experiment_group").agg(orders=("transaction_id", "count"), actual_failure_rate=("is_failed", "mean"), avg_model_risk=("failure_probability", "mean")).round(4).reset_index()
    content = f"""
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

{to_markdown_safe(group_balance, index=False)}

## Metrics Framework

{to_markdown_safe(metrics, index=False)}

## Sample Size Logic

{to_markdown_safe(sample_logic, index=False)}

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
"""
    (root / "reports/ab_testing_plan.md").write_text(content.strip(), encoding="utf-8")


def main():
    root = get_project_root()
    ensure_dirs(root)
    print("Loading transaction risk scores...")
    risk = pd.read_csv(root / "data/processed/transaction_risk_scores.csv")
    print("Creating A/B test population and assignment plan...")
    assignment = build_experiment_population(risk)
    metrics = create_metric_framework()
    sample_logic = create_sample_size_logic(assignment)

    out_dir = root / "data/processed/ab_test_design"
    assignment.to_csv(out_dir / "experiment_assignment_plan.csv", index=False)
    metrics.to_csv(out_dir / "ab_test_metrics_framework.csv", index=False)
    sample_logic.to_csv(out_dir / "sample_size_logic.csv", index=False)
    write_sql(root)
    write_report(root, assignment, metrics, sample_logic)

    print("\nPhase 15 A/B Testing Design completed successfully.\n")
    print("Experiment group counts:")
    print(assignment["experiment_group"].value_counts().to_string())
    print("\nSample size logic:")
    print(sample_logic.to_string(index=False))
    print("\nFiles saved to:")
    print(f"- {out_dir}")
    print(f"- {root / 'reports/ab_testing_plan.md'}")
    print(f"- {root / 'sql/07_ab_test_queries.sql'}")


if __name__ == "__main__":
    main()
