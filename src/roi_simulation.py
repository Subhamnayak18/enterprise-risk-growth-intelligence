"""
Phase 14 — ROI Simulation
Enterprise Risk & Growth Intelligence Platform

Estimates potential savings from risk interventions using scenario-based assumptions.
All ROI values are simulated and should not be represented as actual company impact.

Inputs:
- data/processed/transaction_risk_scores.csv
- data/raw/transactions.csv

Outputs:
- data/processed/roi_simulation_table.csv
- data/processed/roi_sensitivity_analysis.csv
- reports/roi_simulation.xlsx
- reports/phase14_roi_simulation_report.md
"""

from __future__ import annotations
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=FutureWarning)

AVG_FAILED_TRANSACTION_COST = 90
INTERVENTION_COST_PER_ORDER = 8
PREVENTION_RATES = [0.18, 0.20, 0.22]


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def ensure_dirs(root: Path):
    for folder in ["data/processed", "images/roi_charts", "reports"]:
        (root / folder).mkdir(parents=True, exist_ok=True)


def to_markdown_safe(df: pd.DataFrame, index=False) -> str:
    try:
        return df.to_markdown(index=index)
    except Exception:
        return df.to_string(index=index)


def load_data(root: Path):
    risk = pd.read_csv(root / "data/processed/transaction_risk_scores.csv")
    tx = pd.read_csv(root / "data/raw/transactions.csv", parse_dates=["transaction_date"])
    return risk, tx


def create_scenarios(tx: pd.DataFrame) -> pd.DataFrame:
    months = max(tx["transaction_date"].dt.to_period("M").nunique(), 1)
    current_monthly_orders = len(tx) / months
    scenarios = pd.DataFrame(
        [
            {"scenario": "Current synthetic dataset scale", "monthly_orders": int(round(current_monthly_orders))},
            {"scenario": "Startup scale", "monthly_orders": 50_000},
            {"scenario": "Mid-size marketplace scale", "monthly_orders": 250_000},
            {"scenario": "Large enterprise scale", "monthly_orders": 1_000_000},
        ]
    )
    return scenarios


def calculate_roi(risk: pd.DataFrame, tx: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    base_failure_rate = tx["is_failed"].mean()
    high_risk_share = risk["risk_segment"].isin(["High Risk", "Medium Risk"]).mean()
    high_risk_actual_failure_rate = risk.loc[risk["risk_segment"].isin(["High Risk", "Medium Risk"]), "is_failed"].mean()
    if np.isnan(high_risk_actual_failure_rate):
        high_risk_actual_failure_rate = base_failure_rate

    scenarios = create_scenarios(tx)
    rows = []
    sensitivity_rows = []

    for _, sc in scenarios.iterrows():
        monthly_orders = sc["monthly_orders"]
        intervention_orders = monthly_orders * high_risk_share
        expected_failures_in_intervention_pool = intervention_orders * high_risk_actual_failure_rate
        gross_failure_cost = expected_failures_in_intervention_pool * AVG_FAILED_TRANSACTION_COST
        intervention_cost = intervention_orders * INTERVENTION_COST_PER_ORDER
        for prevention_rate in PREVENTION_RATES:
            prevented_failures = expected_failures_in_intervention_pool * prevention_rate
            gross_savings = prevented_failures * AVG_FAILED_TRANSACTION_COST
            net_savings = gross_savings - intervention_cost
            roi_pct = (net_savings / intervention_cost * 100) if intervention_cost else 0
            rows.append(
                {
                    "scenario": sc["scenario"],
                    "monthly_orders": monthly_orders,
                    "high_or_medium_risk_share": round(high_risk_share, 4),
                    "intervention_orders": int(round(intervention_orders)),
                    "assumed_failure_rate_in_intervention_pool": round(high_risk_actual_failure_rate, 4),
                    "prevention_rate": prevention_rate,
                    "avg_failed_transaction_cost": AVG_FAILED_TRANSACTION_COST,
                    "intervention_cost_per_order": INTERVENTION_COST_PER_ORDER,
                    "expected_prevented_failures": int(round(prevented_failures)),
                    "gross_savings": round(gross_savings, 2),
                    "intervention_cost": round(intervention_cost, 2),
                    "net_savings": round(net_savings, 2),
                    "roi_pct": round(roi_pct, 2),
                }
            )

    for failed_cost in [80, 90, 100]:
        for intervention_cost in [4, 6, 8, 10, 12]:
            for prevention_rate in [0.18, 0.20, 0.22]:
                monthly_orders = 250_000
                intervention_orders = monthly_orders * high_risk_share
                expected_failures = intervention_orders * high_risk_actual_failure_rate
                gross_savings = expected_failures * prevention_rate * failed_cost
                total_intervention_cost = intervention_orders * intervention_cost
                net_savings = gross_savings - total_intervention_cost
                sensitivity_rows.append(
                    {
                        "monthly_orders": monthly_orders,
                        "failed_transaction_cost": failed_cost,
                        "intervention_cost_per_order": intervention_cost,
                        "prevention_rate": prevention_rate,
                        "net_savings": round(net_savings, 2),
                        "roi_pct": round((net_savings / total_intervention_cost * 100) if total_intervention_cost else 0, 2),
                    }
                )

    return pd.DataFrame(rows), pd.DataFrame(sensitivity_rows)


def create_excel_workbook(root: Path, roi: pd.DataFrame, sensitivity: pd.DataFrame):
    output = root / "reports/roi_simulation.xlsx"
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        roi.to_excel(writer, sheet_name="ROI Scenarios", index=False)
        sensitivity.to_excel(writer, sheet_name="Sensitivity", index=False)
        assumptions = pd.DataFrame(
            [
                ["Average failed transaction cost", AVG_FAILED_TRANSACTION_COST, "Simulated assumption"],
                ["Intervention cost per order", INTERVENTION_COST_PER_ORDER, "Simulated assumption"],
                ["Prevention rates tested", "18%, 20%, 22%", "Scenario range"],
                ["Data note", "Synthetic portfolio data", "Not real company data"],
            ],
            columns=["Input", "Value", "Note"],
        )
        assumptions.to_excel(writer, sheet_name="Assumptions", index=False)

        workbook = writer.book
        money_fmt = workbook.add_format({"num_format": "₹#,##0.00"})
        pct_fmt = workbook.add_format({"num_format": "0.00%"})
        header_fmt = workbook.add_format({"bold": True, "bg_color": "#D9EAF7", "border": 1})
        for sheet_name in ["ROI Scenarios", "Sensitivity", "Assumptions"]:
            ws = writer.sheets[sheet_name]
            ws.freeze_panes(1, 0)
            ws.set_row(0, None, header_fmt)
            ws.set_column(0, 0, 30)
            ws.set_column(1, 20, 18)
        writer.sheets["ROI Scenarios"].set_column("J:L", 18, money_fmt)
        writer.sheets["Sensitivity"].set_column("E:E", 18, money_fmt)


def create_charts(root: Path, roi: pd.DataFrame):
    selected = roi[roi["prevention_rate"].eq(0.20)].sort_values("monthly_orders")
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(selected["scenario"], selected["net_savings"])
    ax.set_title("Estimated Monthly Net Savings by Scale — 20% Prevention Rate")
    ax.set_xlabel("Net Savings (₹)")
    fig.tight_layout()
    fig.savefig(root / "images/roi_charts/01_roi_net_savings_by_scale.png", dpi=180)
    plt.close(fig)


def write_report(root: Path, roi: pd.DataFrame, sensitivity: pd.DataFrame):
    best = roi.sort_values("net_savings", ascending=False).head(10)
    content = f"""
# Phase 14 — ROI Simulation Report

## Objective

Estimate the financial impact of applying targeted interventions to high-risk transactions.

## Important Note

All values are simulated using synthetic portfolio data. These are not real company savings.

## Key Assumptions

| Assumption | Value |
|---|---:|
| Average failed transaction cost | ₹{AVG_FAILED_TRANSACTION_COST} |
| Intervention cost per reviewed order | ₹{INTERVENTION_COST_PER_ORDER} |
| Prevention success rates tested | 18%, 20%, 22% |

## Top ROI Scenarios

{to_markdown_safe(best, index=False)}

## Business Interpretation

The ROI model helps leadership understand whether interventions such as prepaid nudges, confirmation calls, or address verification can be financially justified. The model should be treated as a scenario calculator, not a confirmed business result.

## Files Created

- `data/processed/roi_simulation_table.csv`
- `data/processed/roi_sensitivity_analysis.csv`
- `reports/roi_simulation.xlsx`
- `images/roi_charts/01_roi_net_savings_by_scale.png`
"""
    (root / "reports/phase14_roi_simulation_report.md").write_text(content.strip(), encoding="utf-8")


def main():
    root = get_project_root()
    ensure_dirs(root)
    print("Loading risk scores and transactions...")
    risk, tx = load_data(root)
    print("Calculating ROI scenarios and sensitivity analysis...")
    roi, sensitivity = calculate_roi(risk, tx)
    roi.to_csv(root / "data/processed/roi_simulation_table.csv", index=False)
    sensitivity.to_csv(root / "data/processed/roi_sensitivity_analysis.csv", index=False)
    create_excel_workbook(root, roi, sensitivity)
    create_charts(root, roi)
    write_report(root, roi, sensitivity)

    print("\nPhase 14 ROI Simulation completed successfully.\n")
    print(roi.head(12).to_string(index=False))
    print("\nFiles saved to:")
    print(f"- {root / 'data/processed/roi_simulation_table.csv'}")
    print(f"- {root / 'data/processed/roi_sensitivity_analysis.csv'}")
    print(f"- {root / 'reports/roi_simulation.xlsx'}")
    print(f"- {root / 'reports/phase14_roi_simulation_report.md'}")


if __name__ == "__main__":
    main()
