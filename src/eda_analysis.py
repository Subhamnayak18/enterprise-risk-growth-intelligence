"""
Phase 7: Python EDA
Enterprise Risk & Growth Intelligence Platform

Reads Phase 3 raw CSV files, creates joined analytical data, summary tables,
EDA charts, and a business-friendly Markdown report.

Run from project root:
    python src/eda_analysis.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (11, 6)
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["axes.labelsize"] = 11


REQUIRED_RAW_FILES = {
    "customers": "customers.csv",
    "partners": "partners.csv",
    "products": "products.csv",
    "locations": "locations.csv",
    "transactions": "transactions.csv",
    "payments": "payments.csv",
    "returns": "returns.csv",
}


def get_project_root() -> Path:
    """Return project root assuming this script is inside src/."""
    return Path(__file__).resolve().parents[1]


def ensure_dirs(root: Path) -> Dict[str, Path]:
    paths = {
        "raw": root / "data" / "raw",
        "processed": root / "data" / "processed",
        "eda_outputs": root / "data" / "processed" / "eda_outputs",
        "images": root / "images" / "eda_charts",
        "reports": root / "reports",
    }
    for p in paths.values():
        p.mkdir(parents=True, exist_ok=True)
    return paths


def load_raw_data(raw_dir: Path) -> Dict[str, pd.DataFrame]:
    """Load all raw CSV files and validate they exist."""
    missing = [filename for filename in REQUIRED_RAW_FILES.values() if not (raw_dir / filename).exists()]
    if missing:
        raise FileNotFoundError(
            "Missing raw data files: " + ", ".join(missing) +
            "\nRun Phase 3 first: python src/data_generation.py"
        )

    data = {name: pd.read_csv(raw_dir / filename) for name, filename in REQUIRED_RAW_FILES.items()}
    data["transactions"]["transaction_date"] = pd.to_datetime(data["transactions"]["transaction_date"])
    if "return_date" in data["returns"].columns:
        data["returns"]["return_date"] = pd.to_datetime(data["returns"]["return_date"], errors="coerce")
    return data


def build_analysis_dataset(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Create a transaction-level analytical dataset by joining all tables."""
    tx = data["transactions"].copy()

    final_df = (
        tx.merge(data["payments"], on="transaction_id", how="left")
        .merge(data["returns"], on="transaction_id", how="left")
        .merge(data["customers"], on="customer_id", how="left")
        .merge(data["partners"], on="partner_id", how="left")
        .merge(data["products"], on="product_id", how="left")
        .merge(data["locations"], on="location_id", how="left")
    )

    final_df["transaction_month"] = final_df["transaction_date"].dt.to_period("M").astype(str)
    final_df["transaction_week"] = final_df["transaction_date"].dt.to_period("W").astype(str)
    final_df["day_of_week"] = final_df["transaction_date"].dt.day_name()
    final_df["month_number"] = final_df["transaction_date"].dt.month
    final_df["is_delivered"] = (final_df["is_failed"] == 0).astype(int)
    final_df["revenue_at_risk"] = np.where(final_df["is_failed"] == 1, final_df["transaction_value"], 0)

    value_bins = [0, 300, 700, 1200, 2000, np.inf]
    value_labels = ["<=300", "301-700", "701-1200", "1201-2000", ">2000"]
    final_df["transaction_value_band"] = pd.cut(
        final_df["transaction_value"], bins=value_bins, labels=value_labels, include_lowest=True
    )

    # Avoid accidentally using the simulated probability as a model input later.
    final_df["data_leakage_warning"] = "Do not use failure_probability_simulated as a modeling feature"

    return final_df


def safe_return_rate(group: pd.DataFrame) -> float:
    delivered = group["is_failed"].eq(0).sum()
    if delivered == 0:
        return 0.0
    return group.loc[group["is_failed"].eq(0), "is_returned"].sum() / delivered


def create_summary_tables(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Create reusable EDA summary tables."""
    delivered_orders = df["is_failed"].eq(0).sum()

    executive_kpis = pd.DataFrame(
        {
            "kpi": [
                "Total Transactions",
                "Total Transaction Value",
                "Average Transaction Value",
                "Median Transaction Value",
                "COD Share",
                "Failure Rate",
                "Return Rate Among Delivered",
                "Revenue at Risk",
                "Unique Customers",
                "Unique Partners",
                "Unique Cities",
            ],
            "value": [
                len(df),
                round(df["transaction_value"].sum(), 2),
                round(df["transaction_value"].mean(), 2),
                round(df["transaction_value"].median(), 2),
                round(df["is_cod"].mean(), 4),
                round(df["is_failed"].mean(), 4),
                round(df["is_returned"].sum() / delivered_orders, 4),
                round(df["revenue_at_risk"].sum(), 2),
                df["customer_id"].nunique(),
                df["partner_id"].nunique(),
                df["city"].nunique(),
            ],
        }
    )

    payment_risk = (
        df.groupby("payment_method", dropna=False)
        .agg(
            transactions=("transaction_id", "count"),
            transaction_value=("transaction_value", "sum"),
            avg_order_value=("transaction_value", "mean"),
            failure_rate=("is_failed", "mean"),
            cod_share=("is_cod", "mean"),
            returned_orders=("is_returned", "sum"),
            revenue_at_risk=("revenue_at_risk", "sum"),
        )
        .reset_index()
        .sort_values("failure_rate", ascending=False)
    )
    payment_risk["transaction_value"] = payment_risk["transaction_value"].round(2)
    payment_risk["avg_order_value"] = payment_risk["avg_order_value"].round(2)
    payment_risk["failure_rate"] = payment_risk["failure_rate"].round(4)
    payment_risk["cod_share"] = payment_risk["cod_share"].round(4)
    payment_risk["revenue_at_risk"] = payment_risk["revenue_at_risk"].round(2)

    regional_demand = (
        df.groupby(["region", "city"], dropna=False)
        .apply(
            lambda g: pd.Series(
                {
                    "transactions": len(g),
                    "transaction_value": g["transaction_value"].sum(),
                    "avg_order_value": g["transaction_value"].mean(),
                    "failure_rate": g["is_failed"].mean(),
                    "return_rate_delivered": safe_return_rate(g),
                    "cod_share": g["is_cod"].mean(),
                    "avg_logistics_risk": g["logistics_risk_score"].mean(),
                    "avg_demand_index": g["demand_index"].mean(),
                }
            )
        )
        .reset_index()
        .sort_values("transaction_value", ascending=False)
    )
    for col in ["transaction_value", "avg_order_value"]:
        regional_demand[col] = regional_demand[col].round(2)
    for col in ["failure_rate", "return_rate_delivered", "cod_share", "avg_logistics_risk", "avg_demand_index"]:
        regional_demand[col] = regional_demand[col].round(4)

    category_performance = (
        df.groupby("category", dropna=False)
        .apply(
            lambda g: pd.Series(
                {
                    "transactions": len(g),
                    "transaction_value": g["transaction_value"].sum(),
                    "avg_order_value": g["transaction_value"].mean(),
                    "failure_rate": g["is_failed"].mean(),
                    "return_rate_delivered": safe_return_rate(g),
                    "avg_product_risk": g["product_risk_score"].mean(),
                    "avg_product_return_proneness": g["product_return_proneness"].mean(),
                }
            )
        )
        .reset_index()
        .sort_values("transaction_value", ascending=False)
    )
    for col in ["transaction_value", "avg_order_value"]:
        category_performance[col] = category_performance[col].round(2)
    for col in ["failure_rate", "return_rate_delivered", "avg_product_risk", "avg_product_return_proneness"]:
        category_performance[col] = category_performance[col].round(4)

    monthly_trend = (
        df.groupby("transaction_month")
        .apply(
            lambda g: pd.Series(
                {
                    "transactions": len(g),
                    "transaction_value": g["transaction_value"].sum(),
                    "avg_order_value": g["transaction_value"].mean(),
                    "failure_rate": g["is_failed"].mean(),
                    "return_rate_delivered": safe_return_rate(g),
                    "cod_share": g["is_cod"].mean(),
                }
            )
        )
        .reset_index()
    )
    monthly_trend["transaction_value"] = monthly_trend["transaction_value"].round(2)
    monthly_trend["avg_order_value"] = monthly_trend["avg_order_value"].round(2)
    for col in ["failure_rate", "return_rate_delivered", "cod_share"]:
        monthly_trend[col] = monthly_trend[col].round(4)

    partner_performance = (
        df.groupby("partner_id", dropna=False)
        .agg(
            transactions=("transaction_id", "count"),
            transaction_value=("transaction_value", "sum"),
            failure_rate=("is_failed", "mean"),
            return_orders=("is_returned", "sum"),
            avg_rating=("avg_rating", "first"),
            sla_adherence_rate=("sla_adherence_rate", "first"),
            monthly_order_growth_rate=("monthly_order_growth_rate", "first"),
            inactive_days=("inactive_days", "first"),
            partner_status=("partner_status", "first"),
            category_focus=("category_focus", "first"),
        )
        .reset_index()
    )
    partner_performance["transaction_value"] = partner_performance["transaction_value"].round(2)
    partner_performance["failure_rate"] = partner_performance["failure_rate"].round(4)
    partner_performance = partner_performance.sort_values(["failure_rate", "transactions"], ascending=[False, False])

    customer_segment = (
        df.groupby("customer_segment", dropna=False)
        .apply(
            lambda g: pd.Series(
                {
                    "transactions": len(g),
                    "unique_customers": g["customer_id"].nunique(),
                    "transaction_value": g["transaction_value"].sum(),
                    "avg_order_value": g["transaction_value"].mean(),
                    "failure_rate": g["is_failed"].mean(),
                    "return_rate_delivered": safe_return_rate(g),
                    "cod_share": g["is_cod"].mean(),
                }
            )
        )
        .reset_index()
        .sort_values("transaction_value", ascending=False)
    )
    for col in ["transaction_value", "avg_order_value"]:
        customer_segment[col] = customer_segment[col].round(2)
    for col in ["failure_rate", "return_rate_delivered", "cod_share"]:
        customer_segment[col] = customer_segment[col].round(4)

    value_band = (
        df.groupby("transaction_value_band", observed=False)
        .apply(
            lambda g: pd.Series(
                {
                    "transactions": len(g),
                    "transaction_value": g["transaction_value"].sum(),
                    "failure_rate": g["is_failed"].mean(),
                    "return_rate_delivered": safe_return_rate(g),
                    "cod_share": g["is_cod"].mean(),
                }
            )
        )
        .reset_index()
    )
    value_band["transaction_value"] = value_band["transaction_value"].round(2)
    for col in ["failure_rate", "return_rate_delivered", "cod_share"]:
        value_band[col] = value_band[col].round(4)

    return {
        "executive_kpis": executive_kpis,
        "payment_method_analysis": payment_risk,
        "regional_demand_analysis": regional_demand,
        "category_performance_analysis": category_performance,
        "monthly_trend_analysis": monthly_trend,
        "partner_performance_analysis": partner_performance,
        "customer_segment_analysis": customer_segment,
        "transaction_value_band_analysis": value_band,
    }


def save_plot(path: Path) -> None:
    plt.tight_layout()
    plt.savefig(path, dpi=180, bbox_inches="tight")
    plt.close()


def create_charts(df: pd.DataFrame, tables: Dict[str, pd.DataFrame], image_dir: Path) -> None:
    """Create EDA charts suitable for GitHub screenshots."""
    # 1. Failure rate by payment method
    payment_plot = tables["payment_method_analysis"].sort_values("failure_rate", ascending=False)
    plt.figure()
    sns.barplot(data=payment_plot, x="payment_method", y="failure_rate")
    plt.title("Failure Rate by Payment Method")
    plt.xlabel("Payment Method")
    plt.ylabel("Failure Rate")
    plt.xticks(rotation=30, ha="right")
    save_plot(image_dir / "01_failure_rate_by_payment_method.png")

    # 2. Return rate by category
    category_plot = tables["category_performance_analysis"].sort_values("return_rate_delivered", ascending=False)
    plt.figure()
    sns.barplot(data=category_plot, x="category", y="return_rate_delivered")
    plt.title("Return Rate by Product Category")
    plt.xlabel("Product Category")
    plt.ylabel("Return Rate Among Delivered")
    plt.xticks(rotation=35, ha="right")
    save_plot(image_dir / "02_return_rate_by_category.png")

    # 3. Top cities by transaction value
    city_plot = tables["regional_demand_analysis"].sort_values("transaction_value", ascending=False).head(15)
    plt.figure()
    sns.barplot(data=city_plot, x="transaction_value", y="city")
    plt.title("Top Cities by Transaction Value")
    plt.xlabel("Transaction Value")
    plt.ylabel("City")
    save_plot(image_dir / "03_top_cities_by_transaction_value.png")

    # 4. City failure rate vs demand index
    city_scatter = tables["regional_demand_analysis"].copy()
    plt.figure()
    sns.scatterplot(
        data=city_scatter,
        x="avg_demand_index",
        y="failure_rate",
        size="transaction_value",
        hue="region",
        sizes=(40, 400),
        alpha=0.75,
    )
    plt.title("Demand Index vs Failure Rate by City")
    plt.xlabel("Average Demand Index")
    plt.ylabel("Failure Rate")
    plt.legend(bbox_to_anchor=(1.02, 1), loc="upper left", borderaxespad=0)
    save_plot(image_dir / "04_demand_vs_failure_by_city.png")

    # 5. Monthly transactions trend
    monthly = tables["monthly_trend_analysis"].copy()
    plt.figure()
    sns.lineplot(data=monthly, x="transaction_month", y="transactions", marker="o")
    plt.title("Monthly Transaction Volume Trend")
    plt.xlabel("Month")
    plt.ylabel("Transactions")
    plt.xticks(rotation=45, ha="right")
    save_plot(image_dir / "05_monthly_transaction_volume.png")

    # 6. Monthly failure trend
    plt.figure()
    sns.lineplot(data=monthly, x="transaction_month", y="failure_rate", marker="o")
    plt.title("Monthly Failure Rate Trend")
    plt.xlabel("Month")
    plt.ylabel("Failure Rate")
    plt.xticks(rotation=45, ha="right")
    save_plot(image_dir / "06_monthly_failure_rate.png")

    # 7. Transaction value distribution
    plt.figure()
    sns.histplot(data=df, x="transaction_value", bins=50, kde=True)
    plt.title("Transaction Value Distribution")
    plt.xlabel("Transaction Value")
    plt.ylabel("Transaction Count")
    save_plot(image_dir / "07_transaction_value_distribution.png")

    # 8. Failure by value band
    value_plot = tables["transaction_value_band_analysis"].copy()
    plt.figure()
    sns.barplot(data=value_plot, x="transaction_value_band", y="failure_rate")
    plt.title("Failure Rate by Transaction Value Band")
    plt.xlabel("Transaction Value Band")
    plt.ylabel("Failure Rate")
    save_plot(image_dir / "08_failure_rate_by_value_band.png")

    # 9. Partner status distribution
    partner_status = df.drop_duplicates("partner_id")["partner_status"].value_counts().reset_index()
    partner_status.columns = ["partner_status", "partners"]
    plt.figure()
    sns.barplot(data=partner_status, x="partner_status", y="partners")
    plt.title("Partner Status Distribution")
    plt.xlabel("Partner Status")
    plt.ylabel("Number of Partners")
    save_plot(image_dir / "09_partner_status_distribution.png")

    # 10. Correlation heatmap for risk signals
    corr_cols = [
        "transaction_value",
        "is_failed",
        "is_returned",
        "is_cod",
        "customer_risk_profile",
        "customer_return_propensity",
        "partner_failure_rate",
        "sla_adherence_rate",
        "product_risk_score",
        "product_return_proneness",
        "logistics_risk_score",
        "demand_index",
        "delivery_sla_days",
    ]
    available_corr_cols = [c for c in corr_cols if c in df.columns]
    corr = df[available_corr_cols].corr(numeric_only=True)
    plt.figure(figsize=(12, 8))
    sns.heatmap(corr, annot=False, cmap="coolwarm", center=0)
    plt.title("Correlation Heatmap of Risk and Demand Signals")
    save_plot(image_dir / "10_risk_signal_correlation_heatmap.png")


def create_insights(tables: Dict[str, pd.DataFrame]) -> Tuple[pd.DataFrame, str]:
    kpis = tables["executive_kpis"].set_index("kpi")["value"].to_dict()
    payment = tables["payment_method_analysis"]
    category = tables["category_performance_analysis"]
    region = tables["regional_demand_analysis"]
    monthly = tables["monthly_trend_analysis"]
    value_band = tables["transaction_value_band_analysis"]

    highest_failure_payment = payment.sort_values("failure_rate", ascending=False).iloc[0]
    highest_return_category = category.sort_values("return_rate_delivered", ascending=False).iloc[0]
    top_city_value = region.sort_values("transaction_value", ascending=False).iloc[0]
    highest_risk_city = region.sort_values("failure_rate", ascending=False).iloc[0]
    top_month = monthly.sort_values("transactions", ascending=False).iloc[0]
    highest_value_band_failure = value_band.sort_values("failure_rate", ascending=False).iloc[0]

    insight_rows = [
        ("Overall scale", f"The dataset contains {int(kpis['Total Transactions']):,} transactions with total simulated transaction value of ₹{float(kpis['Total Transaction Value']):,.2f}."),
        ("COD dependency", f"COD share is {float(kpis['COD Share']):.2%}, which is important because COD is usually more operationally risky than prepaid methods."),
        ("Failure risk", f"Overall failure rate is {float(kpis['Failure Rate']):.2%}; this becomes the baseline for the risk prediction model."),
        ("Return risk", f"Return rate among delivered orders is {float(kpis['Return Rate Among Delivered']):.2%}; this affects refund loss and reverse logistics cost."),
        ("Payment method risk", f"{highest_failure_payment['payment_method']} has the highest observed failure rate at {highest_failure_payment['failure_rate']:.2%}."),
        ("Category return risk", f"{highest_return_category['category']} has the highest delivered-order return rate at {highest_return_category['return_rate_delivered']:.2%}."),
        ("Regional demand", f"{top_city_value['city']} contributes the highest transaction value among cities in this synthetic dataset."),
        ("Regional risk", f"{highest_risk_city['city']} has the highest city-level failure rate at {highest_risk_city['failure_rate']:.2%}."),
        ("Seasonality", f"{top_month['transaction_month']} has the highest transaction volume, showing demand seasonality in the generated data."),
        ("Value risk", f"The {highest_value_band_failure['transaction_value_band']} transaction value band has the highest failure rate at {highest_value_band_failure['failure_rate']:.2%}."),
    ]
    insights_df = pd.DataFrame(insight_rows, columns=["insight_area", "insight"])

    bullets = "\n".join([f"- **{area}:** {insight}" for area, insight in insight_rows])
    return insights_df, bullets


def save_outputs(paths: Dict[str, Path], analysis_df: pd.DataFrame, tables: Dict[str, pd.DataFrame], insights_df: pd.DataFrame) -> None:
    analysis_df.to_csv(paths["processed"] / "eda_analysis_dataset.csv", index=False)
    insights_df.to_csv(paths["eda_outputs"] / "eda_business_insights.csv", index=False)
    for name, table in tables.items():
        table.to_csv(paths["eda_outputs"] / f"{name}.csv", index=False)


def write_report(paths: Dict[str, Path], tables: Dict[str, pd.DataFrame], insight_bullets: str) -> None:
    kpis = tables["executive_kpis"].set_index("kpi")["value"].to_dict()
    report = f"""# Phase 7 Python EDA Report

## Status

Phase 7 exploratory data analysis completed successfully.

## Purpose

This phase validates the synthetic marketplace data from a business analytics perspective before feature engineering and model building.

The EDA focuses on:

- transaction failure distribution
- payment method risk
- transaction value risk
- city and region demand
- category-wise return and failure behavior
- partner performance signals
- monthly seasonality
- customer segment behavior

## Executive KPI Snapshot

| KPI | Value |
|---|---:|
| Total Transactions | {int(kpis['Total Transactions']):,} |
| Total Transaction Value | ₹{float(kpis['Total Transaction Value']):,.2f} |
| Average Transaction Value | ₹{float(kpis['Average Transaction Value']):,.2f} |
| Median Transaction Value | ₹{float(kpis['Median Transaction Value']):,.2f} |
| COD Share | {float(kpis['COD Share']):.2%} |
| Failure Rate | {float(kpis['Failure Rate']):.2%} |
| Return Rate Among Delivered | {float(kpis['Return Rate Among Delivered']):.2%} |
| Revenue at Risk | ₹{float(kpis['Revenue at Risk']):,.2f} |
| Unique Customers | {int(kpis['Unique Customers']):,} |
| Unique Partners | {int(kpis['Unique Partners']):,} |
| Unique Cities | {int(kpis['Unique Cities']):,} |

## Key Business Insights

{insight_bullets}

## Output Files Created

### Processed Dataset

- `data/processed/eda_analysis_dataset.csv`

### EDA Summary Tables

- `data/processed/eda_outputs/executive_kpis.csv`
- `data/processed/eda_outputs/payment_method_analysis.csv`
- `data/processed/eda_outputs/regional_demand_analysis.csv`
- `data/processed/eda_outputs/category_performance_analysis.csv`
- `data/processed/eda_outputs/monthly_trend_analysis.csv`
- `data/processed/eda_outputs/partner_performance_analysis.csv`
- `data/processed/eda_outputs/customer_segment_analysis.csv`
- `data/processed/eda_outputs/transaction_value_band_analysis.csv`
- `data/processed/eda_outputs/eda_business_insights.csv`

### EDA Charts

- `images/eda_charts/01_failure_rate_by_payment_method.png`
- `images/eda_charts/02_return_rate_by_category.png`
- `images/eda_charts/03_top_cities_by_transaction_value.png`
- `images/eda_charts/04_demand_vs_failure_by_city.png`
- `images/eda_charts/05_monthly_transaction_volume.png`
- `images/eda_charts/06_monthly_failure_rate.png`
- `images/eda_charts/07_transaction_value_distribution.png`
- `images/eda_charts/08_failure_rate_by_value_band.png`
- `images/eda_charts/09_partner_status_distribution.png`
- `images/eda_charts/10_risk_signal_correlation_heatmap.png`

## Important Modeling Note

The column `failure_probability_simulated` exists only because the synthetic data generation process used it internally to create the failure label.

It must not be used as a model input feature in Phase 8 or Phase 9 because that would create data leakage.

## Phase 7 Business Conclusion

The generated data is suitable for the next phases because it contains meaningful relationships between payment method, location risk, customer behavior, partner quality, product category, demand seasonality, failure risk, and return risk.

Phase 7 is complete when the EDA outputs, charts, and report are generated successfully.
"""
    (paths["reports"] / "phase7_eda_report.md").write_text(report, encoding="utf-8")


def main() -> None:
    root = get_project_root()
    paths = ensure_dirs(root)

    print("Loading raw data...")
    data = load_raw_data(paths["raw"])

    print("Building joined EDA dataset...")
    analysis_df = build_analysis_dataset(data)

    print("Creating summary tables...")
    tables = create_summary_tables(analysis_df)

    print("Creating charts...")
    create_charts(analysis_df, tables, paths["images"])

    print("Creating insights and report...")
    insights_df, insight_bullets = create_insights(tables)

    print("Saving outputs...")
    save_outputs(paths, analysis_df, tables, insights_df)
    write_report(paths, tables, insight_bullets)

    kpis = tables["executive_kpis"].set_index("kpi")["value"]
    print("\nPhase 7 Python EDA completed successfully.\n")
    print("Key KPI snapshot:")
    print(f"- Total transactions: {int(kpis['Total Transactions']):,}")
    print(f"- Total transaction value: ₹{float(kpis['Total Transaction Value']):,.2f}")
    print(f"- COD share: {float(kpis['COD Share']):.2%}")
    print(f"- Failure rate: {float(kpis['Failure Rate']):.2%}")
    print(f"- Return rate among delivered orders: {float(kpis['Return Rate Among Delivered']):.2%}")
    print(f"- Revenue at risk: ₹{float(kpis['Revenue at Risk']):,.2f}")
    print("\nFiles saved to:")
    print(f"- {paths['processed'] / 'eda_analysis_dataset.csv'}")
    print(f"- {paths['eda_outputs']}")
    print(f"- {paths['images']}")
    print(f"- {paths['reports'] / 'phase7_eda_report.md'}")


if __name__ == "__main__":
    main()
