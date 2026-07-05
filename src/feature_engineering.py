"""
Phase 8: Feature Engineering
Enterprise Risk & Growth Intelligence Platform

Creates model-ready, leakage-controlled features for the transaction failure model.

Inputs:
- data/raw/customers.csv
- data/raw/partners.csv
- data/raw/products.csv
- data/raw/locations.csv
- data/raw/transactions.csv
- data/raw/payments.csv
- data/raw/returns.csv

Outputs:
- data/processed/modeling_dataset.csv
- data/processed/model_feature_list.csv
- data/processed/feature_engineering_summary.csv
- data/processed/feature_engineering_quality_checks.csv
- reports/phase8_feature_engineering_report.md

Important:
- failure_probability_simulated is intentionally excluded from model features.
- post-outcome columns such as order_status, payment_status, refund_amount, and return details
  are excluded from the final model feature list to avoid data leakage.
"""

from __future__ import annotations

from pathlib import Path
import json
import numpy as np
import pandas as pd


RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)


def get_project_root() -> Path:
    """Return project root assuming this script is inside src/."""
    return Path(__file__).resolve().parents[1]


def ensure_directories(root: Path) -> None:
    for folder in ["data/processed", "reports", "images/feature_engineering"]:
        (root / folder).mkdir(parents=True, exist_ok=True)


def read_csv(root: Path, relative_path: str) -> pd.DataFrame:
    path = root / relative_path
    if not path.exists():
        raise FileNotFoundError(f"Missing required file: {path}")
    return pd.read_csv(path)


def safe_divide(numerator: pd.Series, denominator: pd.Series, fill_value: float = 0.0) -> pd.Series:
    result = numerator / denominator.replace({0: np.nan})
    return result.replace([np.inf, -np.inf], np.nan).fillna(fill_value)


def minmax_score(series: pd.Series, lower: float | None = None, upper: float | None = None) -> pd.Series:
    """Convert a numeric series to a 0-100 score using min-max scaling."""
    s = pd.to_numeric(series, errors="coerce")
    lo = s.min() if lower is None else lower
    hi = s.max() if upper is None else upper
    if hi == lo:
        return pd.Series(50, index=series.index, dtype=float)
    return ((s.clip(lo, hi) - lo) / (hi - lo) * 100).clip(0, 100)


def add_partner_health_score(partners: pd.DataFrame) -> pd.DataFrame:
    """Create explainable partner health score using the project formula."""
    partners = partners.copy()

    growth_score = minmax_score(partners["monthly_order_growth_rate"], lower=-0.35, upper=0.55)
    sla_score = (partners["sla_adherence_rate"].clip(0, 1) * 100)
    rating_score = (partners["avg_rating"].clip(0, 5) / 5 * 100)
    failure_control_score = (100 * (1 - (partners["partner_failure_rate"].clip(0, 0.18) / 0.18))).clip(0, 100)
    activity_score = (100 * (1 - (partners["inactive_days"].clip(0, 180) / 180))).clip(0, 100)

    partners["growth_score"] = growth_score.round(2)
    partners["sla_score"] = sla_score.round(2)
    partners["rating_score"] = rating_score.round(2)
    partners["failure_control_score"] = failure_control_score.round(2)
    partners["activity_score"] = activity_score.round(2)

    partners["partner_health_score"] = (
        0.30 * growth_score
        + 0.25 * sla_score
        + 0.20 * rating_score
        + 0.15 * failure_control_score
        + 0.10 * activity_score
    ).round(2)

    partners["partner_health_segment"] = pd.cut(
        partners["partner_health_score"],
        bins=[-np.inf, 40, 60, 80, np.inf],
        labels=["Churned", "At-risk", "Stable", "Champion"],
    ).astype(str)
    partners.loc[partners["is_churned"].eq(1), "partner_health_segment"] = "Churned"

    return partners


def add_historical_rate_features(
    df: pd.DataFrame,
    group_col: str,
    target_col: str,
    prefix: str,
) -> pd.DataFrame:
    """Add past count, past positive count, and past target rate for a group.

    This function is leakage-controlled because it uses only previous rows after sorting.
    The current transaction's target value is shifted out before cumulative calculation.
    """
    df = df.copy()
    group = df.groupby(group_col, sort=False)
    df[f"{prefix}_past_order_count"] = group.cumcount()
    shifted_target = group[target_col].shift(1).fillna(0)
    df[f"{prefix}_past_{target_col}_count"] = shifted_target.groupby(df[group_col], sort=False).cumsum()
    df[f"{prefix}_past_{target_col}_rate"] = safe_divide(
        df[f"{prefix}_past_{target_col}_count"],
        df[f"{prefix}_past_order_count"],
        fill_value=0.0,
    ).round(5)
    return df


def add_past_average_feature(
    df: pd.DataFrame,
    group_col: str,
    value_col: str,
    prefix: str,
) -> pd.DataFrame:
    """Add leakage-safe historical average of value_col for a group."""
    df = df.copy()
    group = df.groupby(group_col, sort=False)
    shifted_value = group[value_col].shift(1)
    df[f"{prefix}_past_{value_col}_sum"] = shifted_value.groupby(df[group_col], sort=False).cumsum().fillna(0)
    count_col = f"{prefix}_past_order_count"
    if count_col not in df.columns:
        df[count_col] = group.cumcount()
    df[f"{prefix}_past_avg_{value_col}"] = safe_divide(
        df[f"{prefix}_past_{value_col}_sum"],
        df[count_col],
        fill_value=0.0,
    ).round(2)
    return df


def load_and_join_data(root: Path) -> pd.DataFrame:
    customers = read_csv(root, "data/raw/customers.csv")
    partners = read_csv(root, "data/raw/partners.csv")
    products = read_csv(root, "data/raw/products.csv")
    locations = read_csv(root, "data/raw/locations.csv")
    transactions = read_csv(root, "data/raw/transactions.csv")
    payments = read_csv(root, "data/raw/payments.csv")
    returns = read_csv(root, "data/raw/returns.csv")

    partners = add_partner_health_score(partners)

    transactions["transaction_date"] = pd.to_datetime(transactions["transaction_date"])
    customers["signup_date"] = pd.to_datetime(customers["signup_date"])
    partners["onboarding_date"] = pd.to_datetime(partners["onboarding_date"])

    df = transactions.merge(
        payments[["transaction_id", "payment_method", "payment_status", "payment_value", "is_cod"]],
        on="transaction_id",
        how="left",
    )
    df = df.merge(
        returns[["transaction_id", "is_returned", "return_reason", "return_date", "refund_amount", "reverse_logistics_cost"]],
        on="transaction_id",
        how="left",
    )
    df = df.merge(customers, on="customer_id", how="left")
    df = df.merge(partners, on="partner_id", how="left")
    df = df.merge(products, on="product_id", how="left")
    df = df.merge(locations, on="location_id", how="left")

    df = df.sort_values(["transaction_date", "transaction_id"]).reset_index(drop=True)
    return df


def create_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Date and seasonality features available at transaction time.
    df["transaction_year"] = df["transaction_date"].dt.year
    df["transaction_month"] = df["transaction_date"].dt.month
    df["transaction_weekofyear"] = df["transaction_date"].dt.isocalendar().week.astype(int)
    df["transaction_dayofweek"] = df["transaction_date"].dt.dayofweek
    df["is_weekend"] = df["transaction_dayofweek"].isin([5, 6]).astype(int)
    df["is_festival_season"] = df["transaction_month"].isin([10, 11, 12]).astype(int)
    df["quarter"] = df["transaction_date"].dt.quarter

    # Tenure features.
    df["signup_date"] = pd.to_datetime(df["signup_date"])
    df["onboarding_date"] = pd.to_datetime(df["onboarding_date"])
    df["customer_tenure_days"] = (df["transaction_date"] - df["signup_date"]).dt.days.clip(lower=0)
    df["partner_tenure_days"] = (df["transaction_date"] - df["onboarding_date"]).dt.days.clip(lower=0)

    # Transaction value features.
    df["log_transaction_value"] = np.log1p(df["transaction_value"])
    df["transaction_value_band"] = pd.cut(
        df["transaction_value"],
        bins=[0, 300, 700, 1200, 2000, np.inf],
        labels=["<=300", "301-700", "701-1200", "1201-2000", ">2000"],
    ).astype(str)
    df["high_value_flag"] = (df["transaction_value"] > 2000).astype(int)
    df["multi_quantity_flag"] = (df["quantity"] > 1).astype(int)

    # SLA and logistics features.
    df["sla_gap_vs_location_avg"] = (df["delivery_sla_days"] - df["avg_delivery_sla_days"]).round(2)
    df["sla_risk_flag"] = (df["delivery_sla_days"] > df["avg_delivery_sla_days"] + 0.75).astype(int)
    df["location_risk_score"] = df["logistics_risk_score"]
    df["category_risk_score"] = df["product_risk_score"]

    # Leakage-safe historical behavior features.
    df = add_historical_rate_features(df, "customer_id", "is_failed", "customer")
    df = add_historical_rate_features(df, "customer_id", "is_returned", "customer")
    df = add_past_average_feature(df, "customer_id", "transaction_value", "customer")

    df = add_historical_rate_features(df, "partner_id", "is_failed", "partner")
    df = add_historical_rate_features(df, "partner_id", "is_returned", "partner")
    df = add_past_average_feature(df, "partner_id", "transaction_value", "partner")

    df = add_historical_rate_features(df, "location_id", "is_failed", "location")
    df = add_historical_rate_features(df, "category", "is_failed", "category")
    df = add_historical_rate_features(df, "payment_method", "is_failed", "payment_method")

    # Frequency features.
    df["customer_order_frequency_per_30d"] = safe_divide(
        df["customer_past_order_count"] * 30,
        df["customer_tenure_days"].clip(lower=1),
        fill_value=0.0,
    ).round(4)
    df["partner_order_frequency_per_30d"] = safe_divide(
        df["partner_past_order_count"] * 30,
        df["partner_tenure_days"].clip(lower=1),
        fill_value=0.0,
    ).round(4)

    # Risk interaction features that are available before fulfillment.
    df["cod_high_value_interaction"] = df["is_cod"] * df["high_value_flag"]
    df["cod_location_risk_interaction"] = (df["is_cod"] * df["location_risk_score"]).round(4)
    df["partner_sla_location_risk_interaction"] = ((1 - df["sla_adherence_rate"]) * df["location_risk_score"]).round(4)
    df["customer_partner_risk_interaction"] = (df["customer_past_is_failed_rate"] * df["partner_past_is_failed_rate"]).round(5)

    # One-hot encoding for model-ready categorical variables.
    categorical_cols = [
        "payment_method",
        "customer_segment",
        "loyalty_tier",
        "acquisition_channel",
        "category",
        "region",
        "market_tier",
        "transaction_value_band",
        "partner_health_segment",
    ]
    existing_categorical_cols = [c for c in categorical_cols if c in df.columns]
    dummies = pd.get_dummies(df[existing_categorical_cols], prefix=existing_categorical_cols, dummy_na=False, dtype=int)
    df = pd.concat([df, dummies], axis=1)

    # Clean missing values for model inputs.
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df[numeric_cols] = df[numeric_cols].replace([np.inf, -np.inf], np.nan)
    df[numeric_cols] = df[numeric_cols].fillna(0)

    return df


def get_model_feature_columns(df: pd.DataFrame) -> list[str]:
    """Return approved model feature columns and exclude leakage / identifiers."""
    leakage_or_non_predictive_cols = {
        # Identifiers and raw dates
        "transaction_id", "customer_id", "partner_id", "product_id", "location_id", "payment_id", "return_id",
        "transaction_date", "signup_date", "onboarding_date", "return_date",
        # Target and post-outcome fields
        "is_failed", "order_status", "failure_probability_simulated", "payment_status", "payment_value",
        "is_returned", "return_reason", "refund_amount", "reverse_logistics_cost",
        # Raw text columns represented through dummies or not needed directly
        "home_location_id", "primary_location_id", "city", "state", "pincode", "sub_category",
        "payment_method", "customer_segment", "loyalty_tier", "acquisition_channel", "category", "region", "market_tier",
        "transaction_value_band", "partner_health_segment", "partner_status", "category_focus",
    }

    numeric_cols = df.select_dtypes(include=[np.number, "bool"]).columns.tolist()
    feature_cols = [c for c in numeric_cols if c not in leakage_or_non_predictive_cols]
    feature_cols = sorted(feature_cols)
    return feature_cols


def build_feature_summary(feature_cols: list[str]) -> pd.DataFrame:
    rows = []

    def classify_feature(feature: str) -> tuple[str, str]:
        if feature.startswith("customer_"):
            return "Customer behavior", "Captures customer reliability, frequency, tenure, or historical risk."
        if feature.startswith("partner_") or feature in ["partner_health_score", "sla_adherence_rate"]:
            return "Partner health", "Captures vendor quality, SLA discipline, health, or historical partner risk."
        if feature.startswith("location_") or feature in ["logistics_risk_score", "demand_index", "avg_delivery_sla_days"]:
            return "Location/logistics", "Captures regional demand, delivery difficulty, and logistics risk."
        if feature.startswith("category_") or feature.startswith("product_") or feature.startswith("is_fragile"):
            return "Product/category", "Captures product category, return tendency, and operational product risk."
        if feature.startswith("payment_method_") or feature in ["is_cod"]:
            return "Payment behavior", "Captures payment method risk such as COD dependency."
        if feature.startswith("transaction_") or feature in ["quantity", "transaction_value", "log_transaction_value", "high_value_flag"]:
            return "Transaction value/time", "Captures value, quantity, time, seasonality, or order-level signal."
        if "interaction" in feature:
            return "Risk interaction", "Captures combined risk from multiple business signals."
        return "Other engineered signal", "Useful model input derived from available business data."

    for feature in feature_cols:
        group, reason = classify_feature(feature)
        rows.append(
            {
                "feature_name": feature,
                "feature_group": group,
                "business_reason": reason,
                "leakage_control": "Allowed feature. Built from pre-order/static data or historical past-only data.",
            }
        )
    return pd.DataFrame(rows)


def create_quality_checks(df: pd.DataFrame, feature_cols: list[str]) -> pd.DataFrame:
    checks = []
    checks.append({"check": "rows_in_modeling_dataset", "value": len(df), "status": "OK" if len(df) > 0 else "ISSUE"})
    checks.append({"check": "target_failure_rate", "value": round(float(df["is_failed"].mean()), 4), "status": "OK"})
    checks.append({"check": "feature_count", "value": len(feature_cols), "status": "OK" if len(feature_cols) >= 30 else "CHECK"})
    checks.append({"check": "failure_probability_simulated_excluded", "value": int("failure_probability_simulated" not in feature_cols), "status": "OK" if "failure_probability_simulated" not in feature_cols else "ISSUE"})
    checks.append({"check": "payment_status_excluded", "value": int("payment_status" not in feature_cols), "status": "OK" if "payment_status" not in feature_cols else "ISSUE"})
    checks.append({"check": "order_status_excluded", "value": int("order_status" not in feature_cols), "status": "OK" if "order_status" not in feature_cols else "ISSUE"})
    checks.append({"check": "missing_values_in_features", "value": int(df[feature_cols].isna().sum().sum()), "status": "OK" if df[feature_cols].isna().sum().sum() == 0 else "ISSUE"})
    checks.append({"check": "duplicate_transaction_ids", "value": int(df["transaction_id"].duplicated().sum()), "status": "OK" if df["transaction_id"].duplicated().sum() == 0 else "ISSUE"})
    return pd.DataFrame(checks)


def write_report(root: Path, df: pd.DataFrame, feature_cols: list[str], quality_checks: pd.DataFrame) -> None:
    feature_groups = build_feature_summary(feature_cols)["feature_group"].value_counts().reset_index()
    feature_groups.columns = ["feature_group", "feature_count"]

    quality_md = quality_checks.to_markdown(index=False)
    feature_group_md = feature_groups.to_markdown(index=False)

    report = f"""# Phase 8 Feature Engineering Report

## Status

Phase 8 feature engineering completed successfully.

## Objective

The objective of this phase was to convert raw synthetic marketplace data into a model-ready dataset for transaction failure prediction.

## Output Files

| File | Purpose |
|---|---|
| `data/processed/modeling_dataset.csv` | Main feature-engineered dataset for ML modeling |
| `data/processed/model_feature_list.csv` | Approved feature columns for the failure prediction model |
| `data/processed/feature_engineering_summary.csv` | Feature explanation table |
| `data/processed/feature_engineering_quality_checks.csv` | Leakage and data quality checks |

## Dataset Summary

| Metric | Value |
|---|---:|
| Rows | {len(df):,} |
| Total columns in modeling dataset | {df.shape[1]:,} |
| Approved model features | {len(feature_cols):,} |
| Failure rate | {df['is_failed'].mean():.4f} |
| COD share | {df['is_cod'].mean():.4f} |

## Feature Groups

{feature_group_md}

## Leakage Controls

The following columns are intentionally excluded from the approved model feature list:

- `failure_probability_simulated`: internal synthetic probability used to generate the label
- `order_status`: directly reveals whether the order failed
- `payment_status`: can reveal failure after the event
- `is_returned`, `refund_amount`, `return_reason`, `return_date`, `reverse_logistics_cost`: post-transaction outcome fields
- IDs and raw text fields that are not direct model inputs

Historical rate features are calculated using only prior transactions through shifted cumulative calculations. This avoids using the current transaction result while creating past behavior features.

## Quality Checks

{quality_md}

## Business Interpretation

The engineered features are designed to represent business-readable risk signals:

- Customer reliability and past failure behavior
- Partner SLA performance and health score
- Location/logistics risk
- Product/category risk
- COD/payment risk
- Transaction value and seasonality
- Interaction effects between COD, value, partner risk, and location risk

These features will be used in Phase 9 to train Logistic Regression, Random Forest, and XGBoost models for transaction failure prediction.
"""
    (root / "reports" / "phase8_feature_engineering_report.md").write_text(report, encoding="utf-8")


def save_outputs(root: Path, df: pd.DataFrame, feature_cols: list[str]) -> None:
    modeling_path = root / "data/processed/modeling_dataset.csv"
    feature_list_path = root / "data/processed/model_feature_list.csv"
    summary_path = root / "data/processed/feature_engineering_summary.csv"
    quality_path = root / "data/processed/feature_engineering_quality_checks.csv"
    json_path = root / "data/processed/feature_sets.json"

    # Put important columns first for readability.
    first_cols = ["transaction_id", "transaction_date", "is_failed"]
    remaining_cols = [c for c in df.columns if c not in first_cols]
    df[first_cols + remaining_cols].to_csv(modeling_path, index=False)

    pd.DataFrame({"feature_name": feature_cols}).to_csv(feature_list_path, index=False)
    feature_summary = build_feature_summary(feature_cols)
    feature_summary.to_csv(summary_path, index=False)
    quality_checks = create_quality_checks(df, feature_cols)
    quality_checks.to_csv(quality_path, index=False)

    feature_sets = {
        "target": "is_failed",
        "id_columns": ["transaction_id", "customer_id", "partner_id", "product_id", "location_id"],
        "approved_model_features": feature_cols,
        "excluded_leakage_columns": [
            "failure_probability_simulated",
            "order_status",
            "payment_status",
            "is_returned",
            "refund_amount",
            "return_reason",
            "return_date",
            "reverse_logistics_cost",
        ],
    }
    json_path.write_text(json.dumps(feature_sets, indent=2), encoding="utf-8")

    write_report(root, df, feature_cols, quality_checks)


def main() -> None:
    root = get_project_root()
    ensure_directories(root)

    print("Loading and joining raw data...")
    df = load_and_join_data(root)

    print("Creating leakage-safe engineered features...")
    df = create_features(df)

    print("Selecting approved model features...")
    feature_cols = get_model_feature_columns(df)

    print("Saving Phase 8 outputs...")
    save_outputs(root, df, feature_cols)

    quality_checks = create_quality_checks(df, feature_cols)

    print("\nPhase 8 feature engineering completed successfully.\n")
    print(f"Rows in modeling dataset: {len(df):,}")
    print(f"Total columns in modeling dataset: {df.shape[1]:,}")
    print(f"Approved model features: {len(feature_cols):,}")
    print(f"Failure rate: {df['is_failed'].mean():.4f}")
    print(f"COD share: {df['is_cod'].mean():.4f}")
    print("\nQuality checks:")
    print(quality_checks.to_string(index=False))
    print("\nFiles saved to:")
    print(f"- {root / 'data/processed/modeling_dataset.csv'}")
    print(f"- {root / 'data/processed/model_feature_list.csv'}")
    print(f"- {root / 'data/processed/feature_engineering_summary.csv'}")
    print(f"- {root / 'data/processed/feature_engineering_quality_checks.csv'}")
    print(f"- {root / 'reports/phase8_feature_engineering_report.md'}")


if __name__ == "__main__":
    main()
