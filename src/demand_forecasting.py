"""
Phase 11 — Regional Demand Forecasting Engine
Enterprise Risk & Growth Intelligence Platform

Creates demand forecasts by region, category, and city using synthetic marketplace data.
The script compares a model forecast with a naive baseline and generates expansion
opportunity scores for business decision-making.

Inputs:
- data/raw/transactions.csv
- data/raw/products.csv
- data/raw/locations.csv

Outputs:
- data/processed/demand_forecast.csv
- data/processed/demand_forecast_evaluation.csv
- data/processed/expansion_opportunity_score.csv
- data/processed/demand_forecasting_outputs/*.csv
- images/demand_forecasting_charts/*.png
- reports/phase11_demand_forecasting_report.md

Note:
Prophet is attempted for region-level forecasting. If Prophet is unavailable or fails,
the script automatically falls back to a stable seasonal-trend model.
"""

from __future__ import annotations

from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

FORECAST_HORIZON_MONTHS = 3
HOLDOUT_MONTHS = 3


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def ensure_dirs(root: Path):
    for folder in [
        "data/processed",
        "data/processed/demand_forecasting_outputs",
        "images/demand_forecasting_charts",
        "reports",
    ]:
        (root / folder).mkdir(parents=True, exist_ok=True)


def to_markdown_safe(df: pd.DataFrame, index=False) -> str:
    try:
        return df.to_markdown(index=index)
    except Exception:
        return df.to_string(index=index)


def read_inputs(root: Path) -> pd.DataFrame:
    tx = pd.read_csv(root / "data/raw/transactions.csv", parse_dates=["transaction_date"])
    products = pd.read_csv(root / "data/raw/products.csv")
    locations = pd.read_csv(root / "data/raw/locations.csv")

    df = (
        tx.merge(products[["product_id", "category", "sub_category"]], on="product_id", how="left")
        .merge(
            locations[
                [
                    "location_id",
                    "city",
                    "region",
                    "state",
                    "pincode",
                    "market_tier",
                    "demand_index",
                    "logistics_risk_score",
                    "expansion_potential_score",
                ]
            ],
            on="location_id",
            how="left",
        )
    )
    df["month"] = df["transaction_date"].dt.to_period("M").dt.to_timestamp()
    return df


def monthly_aggregate(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    out = (
        df.groupby(group_cols + ["month"])
        .agg(
            demand=("transaction_id", "count"),
            transaction_value=("transaction_value", "sum"),
            failed_orders=("is_failed", "sum"),
            avg_order_value=("transaction_value", "mean"),
        )
        .reset_index()
    )
    out["failure_rate"] = out["failed_orders"] / out["demand"].replace(0, np.nan)
    return out


def complete_monthly_series(df: pd.DataFrame, date_col="month", value_col="demand") -> pd.DataFrame:
    work = df[[date_col, value_col]].copy()
    work[date_col] = pd.to_datetime(work[date_col])
    start, end = work[date_col].min(), work[date_col].max()
    all_months = pd.date_range(start, end, freq="MS")
    work = work.groupby(date_col, as_index=False)[value_col].sum()
    work = work.set_index(date_col).reindex(all_months).fillna(0).rename_axis(date_col).reset_index()
    return work


def naive_forecast(series: pd.DataFrame, horizon: int) -> np.ndarray:
    y = series["demand"].astype(float).to_numpy()
    if len(y) >= 12:
        pattern = y[-12:]
        return np.array([pattern[i % 12] for i in range(horizon)], dtype=float)
    if len(y) >= 3:
        return np.repeat(np.mean(y[-3:]), horizon)
    return np.repeat(np.mean(y), horizon)


def seasonal_trend_forecast(series: pd.DataFrame, horizon: int) -> np.ndarray:
    """Stable fallback model using trend + month seasonality with numpy least squares."""
    work = series.copy()
    work["t"] = np.arange(len(work))
    work["month_num"] = pd.to_datetime(work["month"]).dt.month
    y = work["demand"].astype(float).to_numpy()

    # Design matrix: intercept + trend + monthly dummies except one category.
    month_dummies = pd.get_dummies(work["month_num"], prefix="m", drop_first=True, dtype=float)
    X = pd.concat([pd.Series(1.0, index=work.index, name="intercept"), work[["t"]].astype(float), month_dummies], axis=1)
    coef, *_ = np.linalg.lstsq(X.to_numpy(), y, rcond=None)

    future_months = pd.date_range(work["month"].max() + pd.offsets.MonthBegin(1), periods=horizon, freq="MS")
    future = pd.DataFrame({"month": future_months})
    future["t"] = np.arange(len(work), len(work) + horizon)
    future["month_num"] = future["month"].dt.month
    future_dummies = pd.get_dummies(future["month_num"], prefix="m", drop_first=True, dtype=float)
    future_X = pd.concat([pd.Series(1.0, index=future.index, name="intercept"), future[["t"]].astype(float), future_dummies], axis=1)
    future_X = future_X.reindex(columns=X.columns, fill_value=0.0)
    pred = future_X.to_numpy() @ coef
    return np.clip(pred, 0, None)


def prophet_forecast(series: pd.DataFrame, horizon: int) -> np.ndarray:
    try:
        from prophet import Prophet

        prophet_df = series.rename(columns={"month": "ds", "demand": "y"})[["ds", "y"]]
        model = Prophet(yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False)
        model.fit(prophet_df)
        future = model.make_future_dataframe(periods=horizon, freq="MS")
        forecast = model.predict(future).tail(horizon)["yhat"].to_numpy()
        return np.clip(forecast, 0, None)
    except Exception:
        return seasonal_trend_forecast(series, horizon)


def rmse(actual, pred) -> float:
    actual = np.asarray(actual, dtype=float)
    pred = np.asarray(pred, dtype=float)
    return float(np.sqrt(np.mean((actual - pred) ** 2)))


def mape(actual, pred) -> float:
    actual = np.asarray(actual, dtype=float)
    pred = np.asarray(pred, dtype=float)
    denom = np.where(actual == 0, np.nan, actual)
    return float(np.nanmean(np.abs((actual - pred) / denom)) * 100)


def evaluate_one_group(series: pd.DataFrame, use_prophet: bool = False) -> dict:
    series = complete_monthly_series(series)
    if len(series) <= HOLDOUT_MONTHS + 3:
        return {
            "baseline_mape": np.nan,
            "model_mape": np.nan,
            "baseline_rmse": np.nan,
            "model_rmse": np.nan,
            "improvement_pct": np.nan,
        }

    train = series.iloc[:-HOLDOUT_MONTHS].copy()
    test = series.iloc[-HOLDOUT_MONTHS:].copy()
    actual = test["demand"].to_numpy()
    baseline_pred = naive_forecast(train, HOLDOUT_MONTHS)
    model_pred = prophet_forecast(train, HOLDOUT_MONTHS) if use_prophet else seasonal_trend_forecast(train, HOLDOUT_MONTHS)

    b_mape = mape(actual, baseline_pred)
    m_mape = mape(actual, model_pred)
    improvement = ((b_mape - m_mape) / b_mape * 100) if b_mape and not np.isnan(b_mape) else np.nan
    return {
        "baseline_mape": round(b_mape, 2),
        "model_mape": round(m_mape, 2),
        "baseline_rmse": round(rmse(actual, baseline_pred), 2),
        "model_rmse": round(rmse(actual, model_pred), 2),
        "improvement_pct": round(improvement, 2) if not np.isnan(improvement) else np.nan,
    }


def forecast_groups(monthly: pd.DataFrame, group_cols: list[str], use_prophet_for_region=False) -> tuple[pd.DataFrame, pd.DataFrame]:
    forecasts = []
    evaluations = []
    for group_key, grp in monthly.groupby(group_cols):
        if not isinstance(group_key, tuple):
            group_key = (group_key,)
        series = complete_monthly_series(grp[["month", "demand"]])
        use_prophet = use_prophet_for_region and group_cols == ["region"]
        eval_metrics = evaluate_one_group(series, use_prophet=use_prophet)
        future_months = pd.date_range(series["month"].max() + pd.offsets.MonthBegin(1), periods=FORECAST_HORIZON_MONTHS, freq="MS")
        model_pred = prophet_forecast(series, FORECAST_HORIZON_MONTHS) if use_prophet else seasonal_trend_forecast(series, FORECAST_HORIZON_MONTHS)
        baseline_pred = naive_forecast(series, FORECAST_HORIZON_MONTHS)
        for month, model_value, baseline_value in zip(future_months, model_pred, baseline_pred):
            row = {col: val for col, val in zip(group_cols, group_key)}
            row.update(
                {
                    "forecast_month": month.date(),
                    "forecasted_demand": int(round(model_value)),
                    "baseline_forecast": int(round(baseline_value)),
                    "forecast_level": "+".join(group_cols),
                    "model_used": "Prophet_or_fallback" if use_prophet else "Seasonal trend model",
                }
            )
            forecasts.append(row)
        eval_row = {col: val for col, val in zip(group_cols, group_key)}
        eval_row.update(eval_metrics)
        eval_row["forecast_level"] = "+".join(group_cols)
        evaluations.append(eval_row)
    return pd.DataFrame(forecasts), pd.DataFrame(evaluations)


def create_opportunity_score(df: pd.DataFrame, city_monthly: pd.DataFrame, city_forecast: pd.DataFrame) -> pd.DataFrame:
    city_actual = (
        df.groupby(["city", "region", "state", "market_tier"])
        .agg(
            historical_transactions=("transaction_id", "count"),
            historical_revenue=("transaction_value", "sum"),
            avg_failure_rate=("is_failed", "mean"),
            avg_demand_index=("demand_index", "mean"),
            avg_logistics_risk=("logistics_risk_score", "mean"),
            avg_expansion_potential=("expansion_potential_score", "mean"),
        )
        .reset_index()
    )
    future_city = (
        city_forecast.groupby("city")
        .agg(next_3m_forecasted_demand=("forecasted_demand", "sum"), next_3m_baseline_demand=("baseline_forecast", "sum"))
        .reset_index()
    )
    out = city_actual.merge(future_city, on="city", how="left")
    out["forecast_growth_vs_baseline"] = (out["next_3m_forecasted_demand"] - out["next_3m_baseline_demand"]) / out["next_3m_baseline_demand"].replace(0, np.nan)

    def minmax(s, inverse=False):
        s = pd.to_numeric(s, errors="coerce").fillna(0)
        lo, hi = s.min(), s.max()
        if hi == lo:
            return pd.Series(50, index=s.index)
        val = (s - lo) / (hi - lo) * 100
        return 100 - val if inverse else val

    out["demand_score"] = minmax(out["next_3m_forecasted_demand"])
    out["growth_score"] = minmax(out["forecast_growth_vs_baseline"].fillna(0))
    out["risk_control_score"] = minmax(out["avg_failure_rate"], inverse=True)
    out["logistics_score"] = minmax(out["avg_logistics_risk"], inverse=True)
    out["expansion_opportunity_score"] = (
        0.35 * out["demand_score"]
        + 0.25 * out["growth_score"]
        + 0.20 * out["risk_control_score"]
        + 0.20 * out["logistics_score"]
    ).round(2)

    out["opportunity_segment"] = pd.cut(
        out["expansion_opportunity_score"],
        bins=[-1, 40, 65, 80, 101],
        labels=["Low", "Medium", "High", "Priority Expansion"],
    ).astype(str)
    out["recommended_action"] = np.select(
        [
            out["opportunity_segment"].eq("Priority Expansion"),
            out["opportunity_segment"].eq("High"),
            out["avg_failure_rate"].gt(out["avg_failure_rate"].median()),
        ],
        [
            "Increase seller onboarding, inventory allocation, and regional marketing",
            "Pilot seller onboarding and improve delivery capacity",
            "Fix delivery/logistics risk before aggressive growth",
        ],
        default="Monitor demand and maintain current coverage",
    )
    return out.sort_values("expansion_opportunity_score", ascending=False)


def create_charts(root: Path, monthly_region, region_forecast, category_monthly, category_forecast, opportunity):
    chart_dir = root / "images/demand_forecasting_charts"

    region_hist = monthly_region.groupby(["month", "region"], as_index=False)["demand"].sum()
    fig, ax = plt.subplots(figsize=(10, 6))
    for region, grp in region_hist.groupby("region"):
        ax.plot(grp["month"], grp["demand"], marker="o", label=region)
    ax.set_title("Historical Monthly Demand by Region")
    ax.set_xlabel("Month")
    ax.set_ylabel("Transactions")
    ax.legend()
    fig.tight_layout()
    fig.savefig(chart_dir / "01_historical_monthly_demand_by_region.png", dpi=180)
    plt.close(fig)

    future = region_forecast.groupby("region", as_index=False)["forecasted_demand"].sum().sort_values("forecasted_demand")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(future["region"], future["forecasted_demand"])
    ax.set_title("Next 3 Months Forecasted Demand by Region")
    ax.set_xlabel("Forecasted Transactions")
    fig.tight_layout()
    fig.savefig(chart_dir / "02_forecasted_demand_by_region.png", dpi=180)
    plt.close(fig)

    cat_future = category_forecast.groupby("category", as_index=False)["forecasted_demand"].sum().sort_values("forecasted_demand").tail(10)
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(cat_future["category"], cat_future["forecasted_demand"])
    ax.set_title("Top Categories by Next 3 Months Forecasted Demand")
    ax.set_xlabel("Forecasted Transactions")
    fig.tight_layout()
    fig.savefig(chart_dir / "03_forecasted_demand_by_category.png", dpi=180)
    plt.close(fig)

    top_opp = opportunity.head(10).sort_values("expansion_opportunity_score")
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top_opp["city"], top_opp["expansion_opportunity_score"])
    ax.set_title("Top Cities by Expansion Opportunity Score")
    ax.set_xlabel("Opportunity Score")
    fig.tight_layout()
    fig.savefig(chart_dir / "04_expansion_opportunity_score_by_city.png", dpi=180)
    plt.close(fig)


def write_report(root: Path, evaluation: pd.DataFrame, opportunity: pd.DataFrame):
    eval_summary = (
        evaluation.groupby("forecast_level")
        .agg(
            avg_model_mape=("model_mape", "mean"),
            avg_baseline_mape=("baseline_mape", "mean"),
            avg_improvement_pct=("improvement_pct", "mean"),
        )
        .round(2)
        .reset_index()
    )
    top_opp = opportunity.head(10)[["city", "region", "opportunity_segment", "expansion_opportunity_score", "recommended_action"]]
    content = f"""
# Phase 11 — Regional Demand Forecasting Report

## Objective

Forecast demand by region, category, and city to identify growth opportunities, underserved areas, and expansion priorities.

## Method

The script compares a naive baseline forecast against a model forecast. Prophet is attempted for region-level demand forecasting. If Prophet is unavailable or unstable on the local machine, the script automatically uses a seasonal-trend fallback model.

## Forecast Evaluation Summary

{to_markdown_safe(eval_summary, index=False)}

## Top Expansion Opportunities

{to_markdown_safe(top_opp, index=False)}

## Business Interpretation

- Regions and cities with high forecasted demand and manageable risk should be prioritized for seller onboarding, inventory allocation, and marketing.
- High-demand cities with high failure or logistics risk should receive operational improvement before aggressive growth.
- Forecasts are based on synthetic data and should be treated as a portfolio scenario, not real company performance.

## Files Created

- `data/processed/demand_forecast.csv`
- `data/processed/demand_forecast_evaluation.csv`
- `data/processed/expansion_opportunity_score.csv`
- `images/demand_forecasting_charts/`
"""
    (root / "reports/phase11_demand_forecasting_report.md").write_text(content.strip(), encoding="utf-8")


def main():
    root = get_project_root()
    ensure_dirs(root)
    print("Loading raw transaction, product, and location data...")
    df = read_inputs(root)

    print("Creating monthly demand aggregates...")
    region_monthly = monthly_aggregate(df, ["region"])
    category_monthly = monthly_aggregate(df, ["category"])
    city_monthly = monthly_aggregate(df, ["city"])

    print("Forecasting regional demand...")
    region_forecast, region_eval = forecast_groups(region_monthly, ["region"], use_prophet_for_region=True)
    print("Forecasting category demand...")
    category_forecast, category_eval = forecast_groups(category_monthly, ["category"])
    print("Forecasting city demand...")
    city_forecast, city_eval = forecast_groups(city_monthly, ["city"])

    forecast = pd.concat([region_forecast, category_forecast, city_forecast], ignore_index=True, sort=False)
    evaluation = pd.concat([region_eval, category_eval, city_eval], ignore_index=True, sort=False)
    opportunity = create_opportunity_score(df, city_monthly, city_forecast)

    print("Saving outputs and charts...")
    processed = root / "data/processed"
    outputs = processed / "demand_forecasting_outputs"
    forecast.to_csv(processed / "demand_forecast.csv", index=False)
    evaluation.to_csv(processed / "demand_forecast_evaluation.csv", index=False)
    opportunity.to_csv(processed / "expansion_opportunity_score.csv", index=False)
    region_monthly.to_csv(outputs / "monthly_region_demand.csv", index=False)
    category_monthly.to_csv(outputs / "monthly_category_demand.csv", index=False)
    city_monthly.to_csv(outputs / "monthly_city_demand.csv", index=False)
    region_forecast.to_csv(outputs / "region_forecast.csv", index=False)
    category_forecast.to_csv(outputs / "category_forecast.csv", index=False)
    city_forecast.to_csv(outputs / "city_forecast.csv", index=False)

    create_charts(root, region_monthly, region_forecast, category_monthly, category_forecast, opportunity)
    write_report(root, evaluation, opportunity)

    print("\nPhase 11 Demand Forecasting completed successfully.\n")
    print("Key outputs:")
    print(f"- Forecast rows: {len(forecast):,}")
    print(f"- Evaluation rows: {len(evaluation):,}")
    print(f"- Top expansion city: {opportunity.iloc[0]['city']} ({opportunity.iloc[0]['expansion_opportunity_score']})")
    print("\nFiles saved to:")
    print(f"- {processed / 'demand_forecast.csv'}")
    print(f"- {processed / 'demand_forecast_evaluation.csv'}")
    print(f"- {processed / 'expansion_opportunity_score.csv'}")
    print(f"- {root / 'images/demand_forecasting_charts'}")
    print(f"- {root / 'reports/phase11_demand_forecasting_report.md'}")


if __name__ == "__main__":
    main()
