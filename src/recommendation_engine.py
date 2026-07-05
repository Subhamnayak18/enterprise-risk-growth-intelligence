"""
Phase 13 — Action Recommendation Engine
Enterprise Risk & Growth Intelligence Platform

Converts analytics outputs into business actions for transactions, partners, and regions.

Inputs:
- data/processed/transaction_risk_scores.csv
- data/processed/partner_health_score.csv
- data/processed/expansion_opportunity_score.csv

Outputs:
- data/processed/action_recommendations.csv
- data/processed/recommendation_outputs/*.csv
- reports/phase13_recommendation_engine_report.md
"""

from __future__ import annotations
from pathlib import Path
import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=FutureWarning)


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def ensure_dirs(root: Path):
    for folder in ["data/processed/recommendation_outputs", "reports"]:
        (root / folder).mkdir(parents=True, exist_ok=True)


def to_markdown_safe(df: pd.DataFrame, index=False) -> str:
    try:
        return df.to_markdown(index=index)
    except Exception:
        return df.to_string(index=index)


def load_optional_csv(path: Path) -> pd.DataFrame:
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


def build_transaction_actions(root: Path) -> pd.DataFrame:
    risk = pd.read_csv(root / "data/processed/transaction_risk_scores.csv")
    high_medium = risk[risk["risk_segment"].isin(["High Risk", "Medium Risk"])].copy()
    if high_medium.empty:
        return pd.DataFrame()

    high_medium["action_type"] = "Transaction Risk Intervention"
    high_medium["entity_type"] = "Transaction"
    high_medium["entity_id"] = high_medium["transaction_id"]
    high_medium["priority_score"] = (
        high_medium["failure_probability"].fillna(0) * 100
        + np.where(high_medium["risk_segment"].eq("High Risk"), 20, 0)
        + np.where(high_medium.get("payment_method", "").astype(str).str.upper().eq("COD"), 10, 0)
    ).round(2)
    high_medium["business_owner"] = "Risk Operations"
    high_medium["primary_kpi"] = "Failure rate"
    high_medium["expected_impact"] = "Reduce preventable failed transactions and revenue leakage"
    high_medium["action"] = high_medium["recommended_action"].fillna("Review transaction and confirm customer intent")
    return high_medium[["action_type", "entity_type", "entity_id", "priority_score", "risk_segment", "action", "business_owner", "primary_kpi", "expected_impact"]]


def build_partner_actions(root: Path) -> pd.DataFrame:
    partner_path = root / "data/processed/partner_health_score.csv"
    if not partner_path.exists():
        return pd.DataFrame()
    partners = pd.read_csv(partner_path)
    segment_col = "partner_segment" if "partner_segment" in partners.columns else "health_segment" if "health_segment" in partners.columns else None
    score_col = "partner_health_score" if "partner_health_score" in partners.columns else None
    if segment_col is None or score_col is None:
        return pd.DataFrame()
    target = partners[partners[segment_col].isin(["At-risk", "Churned", "Champions"])].copy()
    if target.empty:
        return pd.DataFrame()

    def action(row):
        seg = row[segment_col]
        if seg == "Champions":
            return "Offer growth support, priority visibility, and selective incentives"
        if seg == "At-risk":
            return "Account manager outreach, SLA improvement plan, and seller training"
        return "Run win-back campaign or plan replacement supply"

    target["action_type"] = "Partner Health Intervention"
    target["entity_type"] = "Partner"
    target["entity_id"] = target["partner_id"]
    target["priority_score"] = np.where(
        target[segment_col].eq("At-risk"),
        100 - target[score_col],
        np.where(target[segment_col].eq("Churned"), 95, target[score_col] / 2),
    ).round(2)
    target["risk_segment"] = target[segment_col]
    target["action"] = target.apply(action, axis=1)
    target["business_owner"] = "Partner Management"
    target["primary_kpi"] = "Partner health score / churn risk"
    target["expected_impact"] = "Reduce partner churn and improve service quality"
    return target[["action_type", "entity_type", "entity_id", "priority_score", "risk_segment", "action", "business_owner", "primary_kpi", "expected_impact"]]


def build_region_actions(root: Path) -> pd.DataFrame:
    opp_path = root / "data/processed/expansion_opportunity_score.csv"
    if not opp_path.exists():
        return pd.DataFrame()
    opp = pd.read_csv(opp_path)
    target = opp[opp["opportunity_segment"].isin(["High", "Priority Expansion"])].copy()
    if target.empty:
        return pd.DataFrame()
    target["action_type"] = "Regional Growth Action"
    target["entity_type"] = "Region/City"
    target["entity_id"] = target["city"]
    target["priority_score"] = target["expansion_opportunity_score"]
    target["risk_segment"] = target["opportunity_segment"]
    target["action"] = target["recommended_action"].fillna("Increase regional growth investment")
    target["business_owner"] = "Growth / Supply Planning"
    target["primary_kpi"] = "Forecasted demand / expansion opportunity"
    target["expected_impact"] = "Improve regional growth, supply allocation, and demand capture"
    return target[["action_type", "entity_type", "entity_id", "priority_score", "risk_segment", "action", "business_owner", "primary_kpi", "expected_impact"]]


def add_priority_band(actions: pd.DataFrame) -> pd.DataFrame:
    if actions.empty:
        return actions
    actions = actions.copy()
    actions["priority_band"] = pd.cut(
        actions["priority_score"],
        bins=[-1, 40, 70, 90, 10_000],
        labels=["Low", "Medium", "High", "Critical"],
    ).astype(str)
    actions["recommended_timeline"] = np.select(
        [actions["priority_band"].eq("Critical"), actions["priority_band"].eq("High"), actions["priority_band"].eq("Medium")],
        ["Act within 24-48 hours", "Act this week", "Monitor this month"],
        default="Backlog / periodic review",
    )
    return actions.sort_values(["priority_score"], ascending=False).reset_index(drop=True)


def write_report(root: Path, actions: pd.DataFrame, summary: pd.DataFrame):
    top_actions = actions.head(15) if not actions.empty else pd.DataFrame()
    content = f"""
# Phase 13 — Action Recommendation Engine Report

## Objective

Convert model outputs, partner health scores, and demand forecasts into practical business actions.

## Recommendation Summary

{to_markdown_safe(summary, index=False)}

## Top Priority Actions

{to_markdown_safe(top_actions, index=False)}

## Business Logic

- High-risk transactions receive prepaid nudges, confirmation calls, address verification, or manual review.
- At-risk partners receive account manager outreach, SLA improvement support, and training.
- High-opportunity regions receive seller onboarding, inventory allocation, delivery capacity, and marketing recommendations.

## Why This Matters

This phase makes the project decision-oriented. The platform does not stop at prediction or dashboards; it translates analytics into operational actions.

## Files Created

- `data/processed/action_recommendations.csv`
- `data/processed/recommendation_outputs/recommendation_summary.csv`
- `data/processed/recommendation_outputs/top_priority_actions.csv`
"""
    (root / "reports/phase13_recommendation_engine_report.md").write_text(content.strip(), encoding="utf-8")


def main():
    root = get_project_root()
    ensure_dirs(root)
    print("Loading analytics outputs and creating recommendations...")
    tx_actions = build_transaction_actions(root)
    partner_actions = build_partner_actions(root)
    region_actions = build_region_actions(root)
    actions = pd.concat([tx_actions, partner_actions, region_actions], ignore_index=True, sort=False)
    actions = add_priority_band(actions)

    out_dir = root / "data/processed/recommendation_outputs"
    actions.to_csv(root / "data/processed/action_recommendations.csv", index=False)
    actions.head(200).to_csv(out_dir / "top_priority_actions.csv", index=False)
    summary = (
        actions.groupby(["action_type", "priority_band"])
        .agg(actions=("entity_id", "count"), avg_priority_score=("priority_score", "mean"))
        .round(2)
        .reset_index()
        if not actions.empty
        else pd.DataFrame(columns=["action_type", "priority_band", "actions", "avg_priority_score"])
    )
    summary.to_csv(out_dir / "recommendation_summary.csv", index=False)
    write_report(root, actions, summary)

    print("\nPhase 13 Recommendation Engine completed successfully.\n")
    print(f"Total recommendations created: {len(actions):,}")
    if not summary.empty:
        print(summary.to_string(index=False))
    print("\nFiles saved to:")
    print(f"- {root / 'data/processed/action_recommendations.csv'}")
    print(f"- {out_dir}")
    print(f"- {root / 'reports/phase13_recommendation_engine_report.md'}")


if __name__ == "__main__":
    main()
