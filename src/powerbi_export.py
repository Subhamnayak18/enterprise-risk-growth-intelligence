"""
Phase 16 — Power BI Export Script
Enterprise Risk & Growth Intelligence Platform

Purpose:
Create Power BI-ready CSV tables from the project outputs created in Phases 3–15.
Run from project root:
    python src/powerbi_export.py

Outputs:
    data/powerbi/*.csv
    reports/phase16_powerbi_export_summary.md
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd
import numpy as np


def read_csv_safe(path: Path, required: bool = True) -> pd.DataFrame:
    if path.exists():
        return pd.read_csv(path)
    if required:
        raise FileNotFoundError(f"Required file not found: {path}")
    return pd.DataFrame()


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    return df


def add_date_columns(df: pd.DataFrame, date_col: str) -> pd.DataFrame:
    df = df.copy()
    if date_col in df.columns:
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        df["order_year"] = df[date_col].dt.year
        df["order_month"] = df[date_col].dt.month
        df["order_month_name"] = df[date_col].dt.strftime("%b")
        df["order_year_month"] = df[date_col].dt.to_period("M").astype(str)
        df["order_quarter"] = "Q" + df[date_col].dt.quarter.astype("Int64").astype(str)
        df["order_week"] = df[date_col].dt.isocalendar().week.astype("Int64")
    return df


def create_date_dimension(min_date: pd.Timestamp, max_date: pd.Timestamp) -> pd.DataFrame:
    dates = pd.date_range(min_date, max_date, freq="D")
    dim = pd.DataFrame({"date": dates})
    dim["year"] = dim["date"].dt.year
    dim["month"] = dim["date"].dt.month
    dim["month_name"] = dim["date"].dt.strftime("%b")
    dim["year_month"] = dim["date"].dt.to_period("M").astype(str)
    dim["quarter"] = "Q" + dim["date"].dt.quarter.astype(str)
    dim["week"] = dim["date"].dt.isocalendar().week.astype(int)
    dim["day_of_week"] = dim["date"].dt.day_name()
    dim["is_weekend"] = dim["day_of_week"].isin(["Saturday", "Sunday"]).astype(int)
    return dim


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    raw = root / "data" / "raw"
    processed = root / "data" / "processed"
    powerbi = root / "data" / "powerbi"
    reports = root / "reports"
    powerbi.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)

    print("Loading raw and processed project data...")

    customers = normalize_columns(read_csv_safe(raw / "customers.csv"))
    partners = normalize_columns(read_csv_safe(raw / "partners.csv"))
    products = normalize_columns(read_csv_safe(raw / "products.csv"))
    locations = normalize_columns(read_csv_safe(raw / "locations.csv"))
    transactions = normalize_columns(read_csv_safe(raw / "transactions.csv"))
    payments = normalize_columns(read_csv_safe(raw / "payments.csv"))
    returns = normalize_columns(read_csv_safe(raw / "returns.csv"))

    risk_scores = normalize_columns(read_csv_safe(processed / "transaction_risk_scores.csv", required=False))
    partner_health = normalize_columns(read_csv_safe(processed / "partner_health_score.csv", required=False))
    recommendations = normalize_columns(read_csv_safe(processed / "action_recommendations.csv", required=False))
    demand_forecast = normalize_columns(read_csv_safe(processed / "demand_forecast.csv", required=False))
    expansion_score = normalize_columns(read_csv_safe(processed / "expansion_opportunity_score.csv", required=False))
    roi_table = normalize_columns(read_csv_safe(processed / "roi_simulation_table.csv", required=False))

    print("Creating Power BI fact and dimension tables...")

    fact = transactions.copy()
    fact = add_date_columns(fact, "transaction_date")

    # Attach payment details
    if "transaction_id" in payments.columns:
        payment_cols = [c for c in ["transaction_id", "payment_method", "payment_status", "is_cod"] if c in payments.columns]
        fact = fact.merge(payments[payment_cols], on="transaction_id", how="left")

    # Attach product/category fields
    if "product_id" in products.columns:
        product_cols = [c for c in ["product_id", "category", "sub_category", "price", "product_risk_score", "return_tendency"] if c in products.columns]
        fact = fact.merge(products[product_cols], on="product_id", how="left")

    # Attach location fields
    if "location_id" in locations.columns:
        location_cols = [c for c in ["location_id", "city", "region", "pincode", "market_tier", "demand_index", "logistics_risk_score"] if c in locations.columns]
        fact = fact.merge(locations[location_cols], on="location_id", how="left")

    # Attach model risk scores
    if not risk_scores.empty and "transaction_id" in risk_scores.columns:
        risk_cols = [c for c in ["transaction_id", "failure_probability", "risk_segment", "recommended_action"] if c in risk_scores.columns]
        # Some scripts may use different names
        if "predicted_failure_probability" in risk_scores.columns and "failure_probability" not in risk_scores.columns:
            risk_scores = risk_scores.rename(columns={"predicted_failure_probability": "failure_probability"})
        if "risk_flag" in risk_scores.columns and "risk_segment" not in risk_scores.columns:
            risk_scores = risk_scores.rename(columns={"risk_flag": "risk_segment"})
        risk_cols = [c for c in ["transaction_id", "failure_probability", "risk_segment", "recommended_action"] if c in risk_scores.columns]
        fact = fact.merge(risk_scores[risk_cols], on="transaction_id", how="left")

    # Add returned flag and refund values
    if "transaction_id" in returns.columns:
        return_cols = [c for c in ["transaction_id", "is_returned", "return_reason", "refund_amount", "reverse_logistics_cost"] if c in returns.columns]
        fact = fact.merge(returns[return_cols], on="transaction_id", how="left")

    # Fill common missing values for dashboard use
    for col in ["is_failed", "is_returned", "is_cod"]:
        if col in fact.columns:
            fact[col] = fact[col].fillna(0).astype(int)
    if "refund_amount" in fact.columns:
        fact["refund_amount"] = fact["refund_amount"].fillna(0)
    if "reverse_logistics_cost" in fact.columns:
        fact["reverse_logistics_cost"] = fact["reverse_logistics_cost"].fillna(0)
    if "failure_probability" in fact.columns:
        fact["failure_probability"] = fact["failure_probability"].fillna(0)
    if "risk_segment" not in fact.columns and "failure_probability" in fact.columns:
        fact["risk_segment"] = pd.cut(
            fact["failure_probability"],
            bins=[-0.01, 0.40, 0.70, 1.01],
            labels=["Low", "Medium", "High"],
        ).astype(str)

    # Standardize transaction value naming
    if "transaction_value" not in fact.columns:
        for possible in ["order_value", "amount", "total_amount"]:
            if possible in fact.columns:
                fact = fact.rename(columns={possible: "transaction_value"})
                break

    if "transaction_value" in fact.columns and "is_failed" in fact.columns:
        fact["revenue_at_risk"] = np.where(fact["is_failed"] == 1, fact["transaction_value"], 0)
    elif "transaction_value" in fact.columns and "risk_segment" in fact.columns:
        fact["revenue_at_risk"] = np.where(fact["risk_segment"].isin(["High", "Critical"]), fact["transaction_value"], 0)

    # Partner dimension with health score
    dim_partners = partners.copy()
    if not partner_health.empty and "partner_id" in partner_health.columns:
        health_cols = [c for c in partner_health.columns if c not in dim_partners.columns or c == "partner_id"]
        dim_partners = dim_partners.merge(partner_health[health_cols], on="partner_id", how="left")

    # Optional recommendation exports
    recommendation_summary = pd.DataFrame()
    if not recommendations.empty:
        group_cols = [c for c in ["action_type", "priority_band", "recommended_action"] if c in recommendations.columns]
        if group_cols:
            recommendation_summary = (
                recommendations.groupby(group_cols, dropna=False)
                .size()
                .reset_index(name="recommendation_count")
                .sort_values("recommendation_count", ascending=False)
            )

    # Date dimension
    min_date = pd.to_datetime(fact["transaction_date"], errors="coerce").min()
    max_date = pd.to_datetime(fact["transaction_date"], errors="coerce").max()
    dim_date = create_date_dimension(min_date, max_date)

    # KPI summary table
    total_transactions = len(fact)
    total_value = fact.get("transaction_value", pd.Series(dtype=float)).sum()
    failure_rate = fact.get("is_failed", pd.Series(dtype=float)).mean()
    cod_share = fact.get("is_cod", pd.Series(dtype=float)).mean()
    return_rate = fact.get("is_returned", pd.Series(dtype=float)).mean()
    revenue_at_risk = fact.get("revenue_at_risk", pd.Series(dtype=float)).sum()
    avg_order_value = total_value / total_transactions if total_transactions else 0

    kpi_summary = pd.DataFrame(
        {
            "kpi": [
                "Total Transactions",
                "Total Transaction Value",
                "Average Order Value",
                "Failure Rate",
                "COD Share",
                "Return Rate",
                "Revenue at Risk",
            ],
            "value": [
                total_transactions,
                total_value,
                avg_order_value,
                failure_rate,
                cod_share,
                return_rate,
                revenue_at_risk,
            ],
            "format_hint": ["whole", "currency", "currency", "percent", "percent", "percent", "currency"],
        }
    )

    print("Saving Power BI-ready CSV files...")
    fact.to_csv(powerbi / "fact_transactions_powerbi.csv", index=False)
    customers.to_csv(powerbi / "dim_customers_powerbi.csv", index=False)
    dim_partners.to_csv(powerbi / "dim_partners_powerbi.csv", index=False)
    products.to_csv(powerbi / "dim_products_powerbi.csv", index=False)
    locations.to_csv(powerbi / "dim_locations_powerbi.csv", index=False)
    payments.to_csv(powerbi / "fact_payments_powerbi.csv", index=False)
    returns.to_csv(powerbi / "fact_returns_powerbi.csv", index=False)
    dim_date.to_csv(powerbi / "dim_date_powerbi.csv", index=False)
    kpi_summary.to_csv(powerbi / "kpi_summary_powerbi.csv", index=False)

    if not demand_forecast.empty:
        demand_forecast.to_csv(powerbi / "demand_forecast_powerbi.csv", index=False)
    if not expansion_score.empty:
        expansion_score.to_csv(powerbi / "expansion_opportunity_powerbi.csv", index=False)
    if not recommendations.empty:
        recommendations.to_csv(powerbi / "action_recommendations_powerbi.csv", index=False)
    if not recommendation_summary.empty:
        recommendation_summary.to_csv(powerbi / "recommendation_summary_powerbi.csv", index=False)
    if not roi_table.empty:
        roi_table.to_csv(powerbi / "roi_simulation_powerbi.csv", index=False)

    output_files = sorted([p.name for p in powerbi.glob("*.csv")])

    summary = f"""# Phase 16 Power BI Export Summary

Power BI-ready CSV files were created successfully.

## Output Folder

`data/powerbi/`

## Files Created

"""
    for file in output_files:
        summary += f"- `{file}`\n"

    summary += f"""

## KPI Snapshot

| KPI | Value |
|---|---:|
| Total Transactions | {total_transactions:,} |
| Total Transaction Value | ₹{total_value:,.2f} |
| Average Order Value | ₹{avg_order_value:,.2f} |
| Failure Rate | {failure_rate:.2%} |
| COD Share | {cod_share:.2%} |
| Return Rate | {return_rate:.2%} |
| Revenue at Risk | ₹{revenue_at_risk:,.2f} |

## Next Step

Open Power BI Desktop and import all CSV files from `data/powerbi/`.
Then create relationships and add DAX measures from `dashboards/dax_measures.md`.
"""
    (reports / "phase16_powerbi_export_summary.md").write_text(summary, encoding="utf-8")

    print("\nPhase 16 Power BI export completed successfully.\n")
    print("Files saved to:")
    print(f"- {powerbi}")
    print(f"- {reports / 'phase16_powerbi_export_summary.md'}")
    print("\nKPI snapshot:")
    print(kpi_summary.to_string(index=False))


if __name__ == "__main__":
    main()
