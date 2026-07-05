"""
Phase 10: Partner/Vendor Health Intelligence Engine
Enterprise Risk & Growth Intelligence Platform

Creates an explainable Partner Health Score using:
- Growth score: 30%
- SLA score: 25%
- Rating score: 20%
- Failure control score: 15%
- Activity score: 10%

Outputs partner scoring, churn risk flags, intervention recommendations,
summary tables, charts, and a business-friendly report.

All outputs are based on synthetic portfolio data and should not be represented
as real company data.
"""

from pathlib import Path
import json
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=FutureWarning)


# -----------------------------
# Helper functions
# -----------------------------

def get_project_root() -> Path:
    """Return project root assuming this file is inside src/."""
    return Path(__file__).resolve().parents[1]


def ensure_directories(root: Path) -> None:
    for folder in [
        "data/processed",
        "data/processed/partner_health_outputs",
        "images/partner_health_charts",
        "reports",
    ]:
        (root / folder).mkdir(parents=True, exist_ok=True)


def read_csv(root: Path, relative_path: str, date_cols=None) -> pd.DataFrame:
    path = root / relative_path
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")
    return pd.read_csv(path, parse_dates=date_cols or [])


def safe_divide(numerator, denominator, default=0.0):
    numerator = np.asarray(numerator, dtype=float)
    denominator = np.asarray(denominator, dtype=float)
    return np.divide(numerator, denominator, out=np.full_like(numerator, default, dtype=float), where=denominator != 0)


def minmax_score(series: pd.Series, lower=None, upper=None, higher_is_better=True) -> pd.Series:
    """Convert a numeric series into a 0-100 score using clipped min-max scaling."""
    s = pd.to_numeric(series, errors="coerce").fillna(0.0)
    lo = s.quantile(0.05) if lower is None else lower
    hi = s.quantile(0.95) if upper is None else upper
    if hi == lo:
        return pd.Series(np.full(len(s), 50.0), index=s.index)
    scaled = ((s.clip(lo, hi) - lo) / (hi - lo)) * 100
    if not higher_is_better:
        scaled = 100 - scaled
    return scaled.clip(0, 100)


def to_markdown_safe(df: pd.DataFrame, index=False) -> str:
    try:
        return df.to_markdown(index=index)
    except Exception:
        return df.to_string(index=index)


# -----------------------------
# Load and prepare data
# -----------------------------

def load_data(root: Path):
    partners = read_csv(root, "data/raw/partners.csv", date_cols=["onboarding_date"])
    transactions = read_csv(root, "data/raw/transactions.csv", date_cols=["transaction_date"])
    payments = read_csv(root, "data/raw/payments.csv")
    returns = read_csv(root, "data/raw/returns.csv", date_cols=["return_date"])
    locations = read_csv(root, "data/raw/locations.csv")

    return partners, transactions, payments, returns, locations


def build_partner_base(partners, transactions, payments, returns, locations):
    """Create partner-level performance table by joining raw operational signals."""
    tx = transactions.copy()
    pay = payments.copy()
    ret = returns.copy()

    tx["transaction_month"] = tx["transaction_date"].dt.to_period("M").astype(str)
    max_tx_date = tx["transaction_date"].max()
    recent_cutoff = max_tx_date - pd.DateOffset(months=3)
    previous_cutoff = max_tx_date - pd.DateOffset(months=6)

    # Payment-level partner summary
    tx_pay = tx.merge(pay[["transaction_id", "payment_method", "is_cod"]], on="transaction_id", how="left")
    tx_full = tx_pay.merge(ret[["transaction_id", "is_returned", "refund_amount", "reverse_logistics_cost"]], on="transaction_id", how="left")
    tx_full["is_returned"] = tx_full["is_returned"].fillna(0).astype(int)
    tx_full["refund_amount"] = tx_full["refund_amount"].fillna(0.0)
    tx_full["reverse_logistics_cost"] = tx_full["reverse_logistics_cost"].fillna(0.0)

    base_agg = (
        tx_full.groupby("partner_id")
        .agg(
            total_orders=("transaction_id", "count"),
            delivered_orders=("is_failed", lambda x: int((x == 0).sum())),
            failed_orders=("is_failed", "sum"),
            returned_orders=("is_returned", "sum"),
            total_revenue=("transaction_value", "sum"),
            avg_order_value=("transaction_value", "mean"),
            avg_delivery_sla_days=("delivery_sla_days", "mean"),
            cod_orders=("is_cod", "sum"),
            last_order_date=("transaction_date", "max"),
            first_order_date=("transaction_date", "min"),
            refund_loss=("refund_amount", "sum"),
            reverse_logistics_cost=("reverse_logistics_cost", "sum"),
        )
        .reset_index()
    )

    base_agg["actual_failure_rate"] = safe_divide(base_agg["failed_orders"], base_agg["total_orders"])
    base_agg["actual_return_rate"] = safe_divide(base_agg["returned_orders"], base_agg["delivered_orders"])
    base_agg["actual_cod_share"] = safe_divide(base_agg["cod_orders"], base_agg["total_orders"])
    base_agg["days_since_last_order"] = (max_tx_date - base_agg["last_order_date"]).dt.days

    # Recent and previous order activity for growth
    recent = (
        tx_full[tx_full["transaction_date"] > recent_cutoff]
        .groupby("partner_id")
        .agg(recent_3m_orders=("transaction_id", "count"), recent_3m_revenue=("transaction_value", "sum"))
        .reset_index()
    )
    previous = (
        tx_full[(tx_full["transaction_date"] > previous_cutoff) & (tx_full["transaction_date"] <= recent_cutoff)]
        .groupby("partner_id")
        .agg(previous_3m_orders=("transaction_id", "count"), previous_3m_revenue=("transaction_value", "sum"))
        .reset_index()
    )

    monthly = (
        tx_full.groupby(["partner_id", "transaction_month"])
        .agg(monthly_orders=("transaction_id", "count"), monthly_revenue=("transaction_value", "sum"))
        .reset_index()
    )

    # Count active months and average monthly orders from actual transactions
    partner_monthly = (
        monthly.groupby("partner_id")
        .agg(
            active_months=("transaction_month", "nunique"),
            avg_actual_monthly_orders=("monthly_orders", "mean"),
            max_monthly_orders=("monthly_orders", "max"),
        )
        .reset_index()
    )

    partner_perf = (
        partners.merge(base_agg, on="partner_id", how="left")
        .merge(recent, on="partner_id", how="left")
        .merge(previous, on="partner_id", how="left")
        .merge(partner_monthly, on="partner_id", how="left")
        .merge(
            locations[["location_id", "city", "region", "state", "market_tier", "logistics_risk_score"]],
            left_on="primary_location_id",
            right_on="location_id",
            how="left",
        )
    )

    numeric_fill_cols = [
        "total_orders",
        "delivered_orders",
        "failed_orders",
        "returned_orders",
        "total_revenue",
        "avg_order_value",
        "avg_delivery_sla_days",
        "cod_orders",
        "refund_loss",
        "reverse_logistics_cost",
        "actual_failure_rate",
        "actual_return_rate",
        "actual_cod_share",
        "recent_3m_orders",
        "recent_3m_revenue",
        "previous_3m_orders",
        "previous_3m_revenue",
        "active_months",
        "avg_actual_monthly_orders",
        "max_monthly_orders",
    ]
    for col in numeric_fill_cols:
        if col in partner_perf.columns:
            partner_perf[col] = partner_perf[col].fillna(0)

    partner_perf["days_since_last_order"] = partner_perf["days_since_last_order"].fillna(999).astype(int)
    partner_perf["recent_order_growth_rate"] = safe_divide(
        partner_perf["recent_3m_orders"] - partner_perf["previous_3m_orders"],
        partner_perf["previous_3m_orders"].replace(0, np.nan),
        default=0.0,
    )
    partner_perf["recent_revenue_growth_rate"] = safe_divide(
        partner_perf["recent_3m_revenue"] - partner_perf["previous_3m_revenue"],
        partner_perf["previous_3m_revenue"].replace(0, np.nan),
        default=0.0,
    )

    return partner_perf


# -----------------------------
# Scoring logic
# -----------------------------

def create_partner_health_score(partner_perf: pd.DataFrame) -> pd.DataFrame:
    df = partner_perf.copy()

    # Growth score blends generated business trend and actual recent order trend.
    generated_growth_score = minmax_score(df["monthly_order_growth_rate"], lower=-0.30, upper=0.35, higher_is_better=True)
    actual_growth_score = minmax_score(df["recent_order_growth_rate"], lower=-0.50, upper=0.75, higher_is_better=True)
    df["growth_score"] = (0.60 * generated_growth_score + 0.40 * actual_growth_score).round(2)

    # SLA score uses partner SLA adherence. Higher is better.
    df["sla_score"] = (pd.to_numeric(df["sla_adherence_rate"], errors="coerce").fillna(0).clip(0, 1) * 100).round(2)

    # Rating score maps rating from 2.5-5.0 to 0-100.
    df["rating_score"] = (((df["avg_rating"].fillna(0).clip(2.5, 5.0) - 2.5) / 2.5) * 100).round(2)

    # Failure control score penalizes high actual and historical failure rates.
    actual_failure_control = 100 - minmax_score(df["actual_failure_rate"], lower=0.00, upper=0.10, higher_is_better=True)
    historical_failure_control = 100 - minmax_score(df["partner_failure_rate"], lower=0.00, upper=0.10, higher_is_better=True)
    df["failure_control_score"] = (0.65 * actual_failure_control + 0.35 * historical_failure_control).clip(0, 100).round(2)

    # Activity score uses inactive days and recent order activity.
    inactivity_score = 100 - minmax_score(df["inactive_days"], lower=0, upper=90, higher_is_better=True)
    recent_activity_score = minmax_score(df["recent_3m_orders"], higher_is_better=True)
    df["activity_score"] = (0.60 * inactivity_score + 0.40 * recent_activity_score).clip(0, 100).round(2)

    df["partner_health_score"] = (
        0.30 * df["growth_score"]
        + 0.25 * df["sla_score"]
        + 0.20 * df["rating_score"]
        + 0.15 * df["failure_control_score"]
        + 0.10 * df["activity_score"]
    ).round(2)

    # Segment classification.
    conditions = [
        (df["is_churned"].eq(1)) | (df["partner_status"].astype(str).str.lower().eq("churned")) | (df["inactive_days"].ge(120)),
        df["partner_health_score"].ge(80),
        df["partner_health_score"].between(60, 79.999),
        df["partner_health_score"].lt(60),
    ]
    choices = ["Churned", "Champions", "Stable", "At-risk"]
    df["partner_segment"] = np.select(conditions, choices, default="Stable")

    # Churn risk flag.
    risk_conditions = [
        df["partner_segment"].eq("Churned"),
        (df["partner_health_score"].lt(50)) | (df["inactive_days"].ge(60)) | (df["actual_failure_rate"].ge(0.07)),
        (df["partner_health_score"].between(50, 69.999)) | (df["inactive_days"].between(30, 59)) | (df["recent_order_growth_rate"].lt(-0.20)),
    ]
    risk_choices = ["Already Churned", "High", "Medium"]
    df["churn_risk_flag"] = np.select(risk_conditions, risk_choices, default="Low")

    # Priority score for intervention. Higher means more urgent.
    df["intervention_priority_score"] = (
        (100 - df["partner_health_score"]) * 0.45
        + minmax_score(df["total_revenue"], higher_is_better=True) * 0.25
        + minmax_score(df["actual_failure_rate"], lower=0, upper=0.10, higher_is_better=True) * 0.20
        + minmax_score(df["inactive_days"], lower=0, upper=90, higher_is_better=True) * 0.10
    ).round(2)

    return df


def create_recommendations(df: pd.DataFrame) -> pd.DataFrame:
    recs = []
    for _, row in df.iterrows():
        segment = row["partner_segment"]
        health = row["partner_health_score"]
        failure_rate = row["actual_failure_rate"]
        sla = row["sla_adherence_rate"]
        growth = row["recent_order_growth_rate"]
        inactive = row["inactive_days"]
        rating = row["avg_rating"]

        if segment == "Champions":
            action = "Growth support and priority visibility"
            reason = "High health score, strong SLA/rating, and stable activity"
            owner = "Growth / Category Team"
            urgency = "Low"
            expected_kpi = "Increase revenue contribution and seller retention"
        elif segment == "Stable":
            action = "Monitor and maintain relationship"
            reason = "Healthy enough for normal monitoring, but not top-performing"
            owner = "Partner Success Team"
            urgency = "Medium" if growth < -0.10 else "Low"
            expected_kpi = "Maintain SLA, revenue, and order growth"
        elif segment == "At-risk":
            if sla < 0.75:
                action = "SLA improvement plan and operational coaching"
                reason = "Low SLA adherence is reducing partner health"
                expected_kpi = "Improve SLA adherence and reduce delivery failures"
            elif failure_rate > 0.05:
                action = "Failure root-cause review and quality checks"
                reason = "Actual failure rate is higher than expected"
                expected_kpi = "Reduce partner-linked transaction failures"
            elif inactive >= 45:
                action = "Account manager outreach and reactivation plan"
                reason = "Partner activity has dropped recently"
                expected_kpi = "Increase recent order activity and prevent churn"
            elif rating < 3.7:
                action = "Seller training and customer experience review"
                reason = "Customer rating is below healthy threshold"
                expected_kpi = "Improve rating and reduce returns/cancellations"
            else:
                action = "Retention intervention and performance review"
                reason = "Overall health score indicates churn risk"
                expected_kpi = "Improve health score and reduce churn risk"
            owner = "Partner Success / Operations"
            urgency = "High"
        else:  # Churned
            action = "Win-back campaign or replacement planning"
            reason = "Partner is already churned or inactive for a long period"
            owner = "Partner Success / Supply Planning"
            urgency = "High"
            expected_kpi = "Recover partner or replace supply capacity"

        recs.append(
            {
                "partner_id": row["partner_id"],
                "partner_segment": segment,
                "partner_health_score": round(float(health), 2),
                "churn_risk_flag": row["churn_risk_flag"],
                "recommended_action": action,
                "recommendation_reason": reason,
                "business_owner": owner,
                "urgency": urgency,
                "expected_kpi_impact": expected_kpi,
                "intervention_priority_score": row["intervention_priority_score"],
            }
        )

    return pd.DataFrame(recs)


# -----------------------------
# Summaries, charts, reports
# -----------------------------

def create_summary_tables(root: Path, scored: pd.DataFrame, recommendations: pd.DataFrame):
    output_dir = root / "data/processed/partner_health_outputs"

    segment_summary = (
        scored.groupby("partner_segment")
        .agg(
            partners=("partner_id", "count"),
            avg_health_score=("partner_health_score", "mean"),
            avg_failure_rate=("actual_failure_rate", "mean"),
            avg_sla_adherence=("sla_adherence_rate", "mean"),
            avg_rating=("avg_rating", "mean"),
            total_orders=("total_orders", "sum"),
            total_revenue=("total_revenue", "sum"),
            avg_intervention_priority=("intervention_priority_score", "mean"),
        )
        .reset_index()
    )
    segment_summary["partner_share"] = segment_summary["partners"] / segment_summary["partners"].sum()
    segment_summary = segment_summary.sort_values("avg_health_score", ascending=False)

    churn_risk_summary = (
        scored.groupby("churn_risk_flag")
        .agg(
            partners=("partner_id", "count"),
            avg_health_score=("partner_health_score", "mean"),
            avg_failure_rate=("actual_failure_rate", "mean"),
            total_revenue=("total_revenue", "sum"),
            avg_inactive_days=("inactive_days", "mean"),
        )
        .reset_index()
        .sort_values("partners", ascending=False)
    )

    category_summary = (
        scored.groupby("category_focus")
        .agg(
            partners=("partner_id", "count"),
            avg_health_score=("partner_health_score", "mean"),
            at_risk_partners=("partner_segment", lambda x: int((x == "At-risk").sum())),
            churned_partners=("partner_segment", lambda x: int((x == "Churned").sum())),
            avg_failure_rate=("actual_failure_rate", "mean"),
            total_revenue=("total_revenue", "sum"),
        )
        .reset_index()
    )
    category_summary["at_risk_share"] = safe_divide(category_summary["at_risk_partners"], category_summary["partners"])
    category_summary = category_summary.sort_values(["at_risk_share", "total_revenue"], ascending=[False, False])

    top_at_risk = (
        scored[scored["partner_segment"].isin(["At-risk", "Churned"])]
        .sort_values("intervention_priority_score", ascending=False)
        .head(100)
    )

    benchmark = pd.DataFrame(
        [
            {"score_component": "Growth Score", "weight": "30%", "business_logic": "Rewards positive order growth and penalizes demand decline."},
            {"score_component": "SLA Score", "weight": "25%", "business_logic": "Rewards partners who consistently meet delivery/service commitments."},
            {"score_component": "Rating Score", "weight": "20%", "business_logic": "Captures customer satisfaction and seller quality."},
            {"score_component": "Failure Control Score", "weight": "15%", "business_logic": "Penalizes partners linked with high failed transactions."},
            {"score_component": "Activity Score", "weight": "10%", "business_logic": "Penalizes inactivity and low recent order activity."},
        ]
    )

    scored.to_csv(root / "data/processed/partner_health_score.csv", index=False)
    recommendations.to_csv(root / "data/processed/partner_intervention_recommendations.csv", index=False)
    segment_summary.to_csv(output_dir / "partner_segment_summary.csv", index=False)
    churn_risk_summary.to_csv(output_dir / "partner_churn_risk_summary.csv", index=False)
    category_summary.to_csv(output_dir / "partner_category_health_summary.csv", index=False)
    top_at_risk.to_csv(output_dir / "top_at_risk_partners.csv", index=False)
    benchmark.to_csv(output_dir / "partner_health_score_formula.csv", index=False)

    return {
        "segment_summary": segment_summary,
        "churn_risk_summary": churn_risk_summary,
        "category_summary": category_summary,
        "top_at_risk": top_at_risk,
        "benchmark": benchmark,
    }


def create_charts(root: Path, scored: pd.DataFrame, summaries: dict):
    chart_dir = root / "images/partner_health_charts"

    # 1. Health score distribution
    plt.figure(figsize=(10, 6))
    plt.hist(scored["partner_health_score"], bins=25)
    plt.title("Partner Health Score Distribution")
    plt.xlabel("Partner Health Score")
    plt.ylabel("Number of Partners")
    plt.tight_layout()
    plt.savefig(chart_dir / "01_partner_health_score_distribution.png", dpi=160)
    plt.close()

    # 2. Segment count
    segment_counts = scored["partner_segment"].value_counts().reindex(["Champions", "Stable", "At-risk", "Churned"]).dropna()
    plt.figure(figsize=(9, 6))
    plt.bar(segment_counts.index, segment_counts.values)
    plt.title("Partner Segment Distribution")
    plt.xlabel("Partner Segment")
    plt.ylabel("Number of Partners")
    plt.tight_layout()
    plt.savefig(chart_dir / "02_partner_segment_distribution.png", dpi=160)
    plt.close()

    # 3. Component average by segment
    component_cols = ["growth_score", "sla_score", "rating_score", "failure_control_score", "activity_score"]
    component_summary = scored.groupby("partner_segment")[component_cols].mean().reindex(["Champions", "Stable", "At-risk", "Churned"]).dropna()
    plt.figure(figsize=(11, 6))
    x = np.arange(len(component_summary.index))
    width = 0.15
    for i, col in enumerate(component_cols):
        plt.bar(x + i * width, component_summary[col].values, width=width, label=col.replace("_", " ").title())
    plt.xticks(x + width * 2, component_summary.index)
    plt.title("Average Health Components by Segment")
    plt.xlabel("Partner Segment")
    plt.ylabel("Average Score")
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(chart_dir / "03_health_components_by_segment.png", dpi=160)
    plt.close()

    # 4. Priority matrix: revenue vs health score
    plt.figure(figsize=(10, 6))
    plt.scatter(scored["partner_health_score"], scored["total_revenue"], alpha=0.55)
    plt.title("Partner Priority Matrix: Health Score vs Revenue")
    plt.xlabel("Partner Health Score")
    plt.ylabel("Total Revenue")
    plt.tight_layout()
    plt.savefig(chart_dir / "04_partner_priority_matrix.png", dpi=160)
    plt.close()

    # 5. Category health summary
    category = summaries["category_summary"].sort_values("avg_health_score", ascending=True).tail(12)
    plt.figure(figsize=(11, 6))
    plt.barh(category["category_focus"], category["avg_health_score"])
    plt.title("Average Partner Health Score by Category")
    plt.xlabel("Average Partner Health Score")
    plt.ylabel("Category")
    plt.tight_layout()
    plt.savefig(chart_dir / "05_category_partner_health.png", dpi=160)
    plt.close()



def write_report(root: Path, scored: pd.DataFrame, recommendations: pd.DataFrame, summaries: dict):
    segment_summary = summaries["segment_summary"].copy()
    churn_risk_summary = summaries["churn_risk_summary"].copy()
    category_summary = summaries["category_summary"].copy()
    top_at_risk = summaries["top_at_risk"].copy()

    # Format for report readability
    for df in [segment_summary, churn_risk_summary, category_summary]:
        for col in df.columns:
            if "rate" in col or "share" in col or "adherence" in col:
                df[col] = pd.to_numeric(df[col], errors="coerce").map(lambda x: f"{x:.2%}" if pd.notnull(x) else "")
            elif "score" in col or "rating" in col or "revenue" in col:
                df[col] = pd.to_numeric(df[col], errors="coerce").map(lambda x: f"{x:,.2f}" if pd.notnull(x) else "")

    top_cols = [
        "partner_id",
        "category_focus",
        "city",
        "partner_segment",
        "partner_health_score",
        "churn_risk_flag",
        "actual_failure_rate",
        "sla_adherence_rate",
        "total_revenue",
        "intervention_priority_score",
    ]
    top_table = top_at_risk[top_cols].head(15).copy()
    for col in ["actual_failure_rate", "sla_adherence_rate"]:
        top_table[col] = top_table[col].map(lambda x: f"{x:.2%}")
    for col in ["partner_health_score", "total_revenue", "intervention_priority_score"]:
        top_table[col] = top_table[col].map(lambda x: f"{x:,.2f}")

    total_partners = len(scored)
    avg_health = scored["partner_health_score"].mean()
    champion_count = int((scored["partner_segment"] == "Champions").sum())
    at_risk_count = int((scored["partner_segment"] == "At-risk").sum())
    churned_count = int((scored["partner_segment"] == "Churned").sum())
    high_risk_count = int((scored["churn_risk_flag"] == "High").sum())

    report = f"""# Phase 10 — Partner/Vendor Health Intelligence Engine

## Executive Summary

This phase creates an explainable Partner Health Score to monitor seller/vendor quality, identify at-risk partners, flag churn risk, and recommend partner-level interventions.

The score is built using the project formula:

```text
Partner Health Score =
30% Growth Score
+ 25% SLA Score
+ 20% Rating Score
+ 15% Failure Control Score
+ 10% Activity Score
```

All outputs are based on synthetic portfolio data and should not be represented as real company data.

## Key Results

| KPI | Value |
|---|---:|
| Total partners scored | {total_partners:,} |
| Average Partner Health Score | {avg_health:.2f} |
| Champion partners | {champion_count:,} |
| At-risk partners | {at_risk_count:,} |
| Churned partners | {churned_count:,} |
| High churn-risk partners | {high_risk_count:,} |

## Business Logic

Partner churn usually does not happen suddenly. It is often preceded by weak operational signals such as declining order growth, lower SLA adherence, rising failures/cancellations, low customer rating, and inactivity.

This score converts those signals into one business-friendly number so operations and partner success teams can prioritize action.

## Partner Segment Summary

{to_markdown_safe(segment_summary, index=False)}

## Churn Risk Summary

{to_markdown_safe(churn_risk_summary, index=False)}

## Category Health Summary

{to_markdown_safe(category_summary.head(12), index=False)}

## Top At-Risk Partners for Intervention

{to_markdown_safe(top_table, index=False)}

## Recommendation Logic

| Segment | Recommended Action | Business Reason |
|---|---|---|
| Champions | Growth support, priority placement, incentives | Strong partners can drive growth and should be retained. |
| Stable | Regular monitoring | These partners are healthy but should be tracked for early warning signals. |
| At-risk | Account manager outreach, SLA improvement, training, failure review | These partners show weak health signals and may churn without intervention. |
| Churned | Win-back campaign or replacement planning | Business must either recover the partner or replace supply capacity. |

## Technical Logic

The script performs the following steps:

1. Loads raw partners, transactions, payments, returns, and locations data.
2. Aggregates transaction-level performance at partner level.
3. Calculates actual failure rate, return rate, COD share, revenue, recent activity, and recent growth.
4. Builds five normalized score components.
5. Applies the weighted Partner Health Score formula.
6. Segments partners into Champions, Stable, At-risk, and Churned.
7. Creates churn risk flags and intervention recommendations.
8. Saves dashboard-ready CSV files and charts.

## Files Created

```text
data/processed/partner_health_score.csv
data/processed/partner_intervention_recommendations.csv
data/processed/partner_health_outputs/partner_segment_summary.csv
data/processed/partner_health_outputs/partner_churn_risk_summary.csv
data/processed/partner_health_outputs/partner_category_health_summary.csv
data/processed/partner_health_outputs/top_at_risk_partners.csv
images/partner_health_charts/
reports/phase10_partner_health_report.md
```

## Interview Explanation

> I created a Partner Health Score to proactively monitor seller/vendor performance. The score combines growth, SLA adherence, rating, failure control, and activity into one explainable metric. I then segmented partners into Champions, Stable, At-risk, and Churned, and created intervention recommendations such as SLA improvement plans, account manager outreach, seller training, and win-back campaigns. This converts partner analytics into operational action.

## Phase 10 Status

Phase 10 is complete. The project now includes partner health scoring, churn risk flags, segmentation, and business intervention recommendations.
"""

    (root / "reports/phase10_partner_health_report.md").write_text(report, encoding="utf-8")


def save_metadata(root: Path, scored: pd.DataFrame):
    metadata = {
        "phase": "Phase 10 - Partner Health Score",
        "formula": {
            "growth_score": 0.30,
            "sla_score": 0.25,
            "rating_score": 0.20,
            "failure_control_score": 0.15,
            "activity_score": 0.10,
        },
        "segments": {
            "Champions": "partner_health_score >= 80 and not churned",
            "Stable": "60 <= partner_health_score < 80 and not churned",
            "At-risk": "partner_health_score < 60 and not churned",
            "Churned": "is_churned = 1, partner_status = Churned, or inactive_days >= 120",
        },
        "rows_scored": int(len(scored)),
        "average_partner_health_score": float(round(scored["partner_health_score"].mean(), 2)),
        "output_files": [
            "data/processed/partner_health_score.csv",
            "data/processed/partner_intervention_recommendations.csv",
            "reports/phase10_partner_health_report.md",
        ],
    }
    (root / "data/processed/partner_health_outputs/partner_health_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )


# -----------------------------
# Main
# -----------------------------

def main():
    root = get_project_root()
    ensure_directories(root)

    print("Loading raw partner, transaction, payment, return, and location data...")
    partners, transactions, payments, returns, locations = load_data(root)

    print("Building partner-level performance dataset...")
    partner_perf = build_partner_base(partners, transactions, payments, returns, locations)

    print("Calculating Partner Health Score and churn risk flags...")
    scored = create_partner_health_score(partner_perf)

    print("Creating partner intervention recommendations...")
    recommendations = create_recommendations(scored)

    print("Saving partner health outputs...")
    summaries = create_summary_tables(root, scored, recommendations)

    print("Creating partner health charts...")
    create_charts(root, scored, summaries)

    print("Writing Phase 10 report...")
    write_report(root, scored, recommendations, summaries)
    save_metadata(root, scored)

    segment_counts = scored["partner_segment"].value_counts().reindex(["Champions", "Stable", "At-risk", "Churned"]).fillna(0).astype(int)

    print("\nPhase 10 Partner Health Score completed successfully.\n")
    print("Key summary:")
    print(f"- Total partners scored: {len(scored):,}")
    print(f"- Average Partner Health Score: {scored['partner_health_score'].mean():.2f}")
    print(f"- Champions: {segment_counts.get('Champions', 0):,}")
    print(f"- Stable: {segment_counts.get('Stable', 0):,}")
    print(f"- At-risk: {segment_counts.get('At-risk', 0):,}")
    print(f"- Churned: {segment_counts.get('Churned', 0):,}")
    print(f"- High churn-risk partners: {(scored['churn_risk_flag'] == 'High').sum():,}")

    print("\nFiles saved to:")
    print(f"- {root / 'data/processed/partner_health_score.csv'}")
    print(f"- {root / 'data/processed/partner_intervention_recommendations.csv'}")
    print(f"- {root / 'data/processed/partner_health_outputs'}")
    print(f"- {root / 'images/partner_health_charts'}")
    print(f"- {root / 'reports/phase10_partner_health_report.md'}")


if __name__ == "__main__":
    main()
