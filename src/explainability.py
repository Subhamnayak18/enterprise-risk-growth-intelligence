"""
Phase 12 — Model Explainability Layer
Enterprise Risk & Growth Intelligence Platform

Explains the selected transaction failure model using feature importance and SHAP where possible.
Creates global and transaction-level explanations for business stakeholders.

Inputs:
- data/processed/modeling_dataset.csv
- data/processed/model_feature_list.csv
- data/processed/transaction_risk_scores.csv
- models/selected_failure_model.pkl

Outputs:
- data/processed/model_explainability_outputs/*.csv
- images/explainability_charts/*.png
- reports/phase12_model_explainability_report.md
"""

from __future__ import annotations

from pathlib import Path
import json
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import joblib

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

SAMPLE_SIZE = 2000
TOP_N_FEATURES = 20


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def ensure_dirs(root: Path):
    for folder in [
        "data/processed/model_explainability_outputs",
        "images/explainability_charts",
        "reports",
    ]:
        (root / folder).mkdir(parents=True, exist_ok=True)


def to_markdown_safe(df: pd.DataFrame, index=False) -> str:
    try:
        return df.to_markdown(index=index)
    except Exception:
        return df.to_string(index=index)


def read_feature_list(root: Path, df: pd.DataFrame) -> list[str]:
    feature_df = pd.read_csv(root / "data/processed/model_feature_list.csv")
    col = "feature_name" if "feature_name" in feature_df.columns else feature_df.columns[0]
    features = feature_df[col].dropna().astype(str).tolist()
    leakage = {
        "is_failed",
        "failure_probability_simulated",
        "payment_status",
        "order_status",
        "is_returned",
        "refund_amount",
        "return_reason",
        "return_date",
        "reverse_logistics_cost",
    }
    return [f for f in features if f in df.columns and f not in leakage]


def get_feature_names_from_pipeline(pipeline, original_features: list[str]) -> list[str]:
    try:
        preprocessor = pipeline.named_steps.get("preprocessor")
        if preprocessor is not None:
            names = preprocessor.get_feature_names_out()
            return [str(n).replace("numeric__", "").replace("categorical__", "") for n in names]
    except Exception:
        pass
    return original_features


def get_global_importance(pipeline, feature_names: list[str]) -> pd.DataFrame:
    model = pipeline.named_steps.get("model", pipeline)
    if hasattr(model, "feature_importances_"):
        values = np.asarray(model.feature_importances_, dtype=float)
    elif hasattr(model, "coef_"):
        values = np.abs(np.asarray(model.coef_).ravel())
    else:
        values = np.zeros(len(feature_names))
    n = min(len(feature_names), len(values))
    imp = pd.DataFrame({"feature": feature_names[:n], "importance": values[:n]})
    return imp.sort_values("importance", ascending=False).reset_index(drop=True)


def business_feature_label(feature: str) -> str:
    f = feature.lower()
    if "cod" in f or "payment_method_cod" in f:
        return "COD payment behavior increases delivery/payment collection risk"
    if "transaction_value" in f or "high_value" in f:
        return "High transaction value increases revenue-at-risk"
    if "customer_past_failure" in f or "customer_risk" in f:
        return "Customer history indicates elevated failure risk"
    if "partner" in f and ("failure" in f or "health" in f or "sla" in f):
        return "Partner performance or SLA quality affects order success"
    if "location" in f or "logistics" in f or "region" in f:
        return "Location or logistics conditions affect delivery success"
    if "category" in f or "product" in f:
        return "Product/category risk affects failure or return behavior"
    if "festival" in f or "month" in f or "week" in f:
        return "Seasonal demand pressure may affect operational reliability"
    return "This feature contributes to the model's risk estimate"


def create_shap_outputs(pipeline, X_sample: pd.DataFrame, feature_names: list[str], root: Path) -> pd.DataFrame | None:
    try:
        import shap

        preprocessor = pipeline.named_steps.get("preprocessor")
        model = pipeline.named_steps.get("model", pipeline)
        X_transformed = preprocessor.transform(X_sample) if preprocessor is not None else X_sample.to_numpy()

        explainer = shap.TreeExplainer(model) if hasattr(model, "feature_importances_") else shap.Explainer(model, X_transformed)
        shap_values = explainer.shap_values(X_transformed)
        if isinstance(shap_values, list):
            shap_values = shap_values[-1]
        shap_arr = np.asarray(shap_values)
        if shap_arr.ndim == 3:
            shap_arr = shap_arr[:, :, -1]

        n = min(shap_arr.shape[1], len(feature_names))
        mean_abs = np.abs(shap_arr[:, :n]).mean(axis=0)
        shap_importance = pd.DataFrame({"feature": feature_names[:n], "mean_abs_shap": mean_abs}).sort_values("mean_abs_shap", ascending=False)

        plt.figure(figsize=(9, 7))
        top = shap_importance.head(TOP_N_FEATURES).sort_values("mean_abs_shap")
        plt.barh(top["feature"], top["mean_abs_shap"])
        plt.title("SHAP Global Importance — Top Risk Drivers")
        plt.xlabel("Mean absolute SHAP value")
        plt.tight_layout()
        plt.savefig(root / "images/explainability_charts/shap_summary.png", dpi=180)
        plt.close()

        return shap_importance
    except Exception as exc:
        print(f"SHAP fallback used because SHAP calculation failed: {exc}")
        return None


def transaction_level_explanations(df: pd.DataFrame, risk_scores: pd.DataFrame, importance: pd.DataFrame, features: list[str], top_n=100) -> pd.DataFrame:
    top_features = [f for f in importance.head(12)["feature"].tolist() if f in df.columns]
    id_col = "transaction_id"
    base_cols = [c for c in [id_col, "transaction_date", "customer_id", "partner_id", "product_id", "location_id", "payment_method", "transaction_value", "is_failed"] if c in df.columns]
    merged = risk_scores.merge(df[base_cols + top_features], on=[c for c in [id_col] if c in risk_scores.columns and c in df.columns], how="left", suffixes=("", "_model"))
    if "failure_probability" in merged.columns:
        merged = merged.sort_values("failure_probability", ascending=False).head(top_n)
    else:
        merged = merged.head(top_n)

    rows = []
    for _, row in merged.iterrows():
        drivers = []
        for feat in top_features[:5]:
            val = row.get(feat, np.nan)
            try:
                val_text = f"{float(val):.3f}"
            except Exception:
                val_text = str(val)
            drivers.append(f"{feat}={val_text} ({business_feature_label(feat)})")
        rows.append(
            {
                "transaction_id": row.get("transaction_id"),
                "failure_probability": row.get("failure_probability"),
                "risk_segment": row.get("risk_segment"),
                "top_risk_drivers": " | ".join(drivers),
                "business_explanation": "The transaction is prioritized because its strongest drivers indicate elevated operational or payment risk.",
                "recommended_action": row.get("recommended_action", "Review transaction risk"),
            }
        )
    return pd.DataFrame(rows)


def plot_feature_importance(root: Path, importance: pd.DataFrame):
    top = importance.head(TOP_N_FEATURES).sort_values("importance")
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.barh(top["feature"], top["importance"])
    ax.set_title("Global Feature Importance — Selected Failure Model")
    ax.set_xlabel("Importance")
    fig.tight_layout()
    fig.savefig(root / "images/explainability_charts/feature_importance.png", dpi=180)
    plt.close(fig)


def plot_local_explanation(root: Path, local_df: pd.DataFrame):
    if local_df.empty:
        return
    first = local_df.iloc[0]
    driver_text = str(first["top_risk_drivers"]).split(" | ")[:5]
    labels = [d.split("=")[0] for d in driver_text]
    values = np.arange(len(labels), 0, -1)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(labels[::-1], values[::-1])
    ax.set_title(f"Local Explanation Example — {first['transaction_id']}")
    ax.set_xlabel("Relative driver rank")
    fig.tight_layout()
    fig.savefig(root / "images/explainability_charts/local_explanation_top_transaction.png", dpi=180)
    plt.close(fig)


def write_report(root: Path, importance: pd.DataFrame, shap_importance: pd.DataFrame | None, local_df: pd.DataFrame):
    top_imp = importance.head(15).copy()
    top_imp["business_interpretation"] = top_imp["feature"].apply(business_feature_label)
    local_sample = local_df.head(10)
    shap_note = "SHAP values were generated successfully." if shap_importance is not None else "SHAP could not be calculated on this machine, so model feature importance was used as a fallback explanation."

    content = f"""
# Phase 12 — Model Explainability Report

## Objective

Explain why the transaction failure model marks transactions as risky, using global feature importance and transaction-level explanations.

## SHAP Status

{shap_note}

## Top Global Risk Drivers

{to_markdown_safe(top_imp, index=False)}

## Sample Transaction-Level Explanations

{to_markdown_safe(local_sample, index=False)}

## Business Interpretation

The explainability layer helps stakeholders trust the model. Instead of only showing a probability, it shows which business signals influenced risk: payment method, transaction value, customer history, partner health, location/logistics risk, and product/category behavior.

## Files Created

- `data/processed/model_explainability_outputs/global_feature_importance.csv`
- `data/processed/model_explainability_outputs/shap_global_importance.csv` if SHAP succeeds
- `data/processed/model_explainability_outputs/transaction_level_explanations.csv`
- `images/explainability_charts/feature_importance.png`
- `images/explainability_charts/shap_summary.png` if SHAP succeeds
"""
    (root / "reports/phase12_model_explainability_report.md").write_text(content.strip(), encoding="utf-8")


def main():
    root = get_project_root()
    ensure_dirs(root)
    print("Loading model, modeling dataset, and risk scores...")
    df = pd.read_csv(root / "data/processed/modeling_dataset.csv")
    risk_scores = pd.read_csv(root / "data/processed/transaction_risk_scores.csv")
    pipeline = joblib.load(root / "models/selected_failure_model.pkl")
    features = read_feature_list(root, df)
    X = df[features].copy()
    sample = X.sample(min(SAMPLE_SIZE, len(X)), random_state=42)

    print("Creating global feature importance...")
    feature_names = get_feature_names_from_pipeline(pipeline, features)
    importance = get_global_importance(pipeline, feature_names)

    print("Attempting SHAP explanation...")
    shap_importance = create_shap_outputs(pipeline, sample, feature_names, root)

    print("Creating transaction-level explanations...")
    local_df = transaction_level_explanations(df, risk_scores, importance, features)

    print("Saving explanation outputs and charts...")
    out_dir = root / "data/processed/model_explainability_outputs"
    importance.to_csv(out_dir / "global_feature_importance.csv", index=False)
    if shap_importance is not None:
        shap_importance.to_csv(out_dir / "shap_global_importance.csv", index=False)
    local_df.to_csv(out_dir / "transaction_level_explanations.csv", index=False)
    local_df.head(25).to_csv(out_dir / "high_risk_explanation_sample.csv", index=False)

    plot_feature_importance(root, importance)
    plot_local_explanation(root, local_df)
    write_report(root, importance, shap_importance, local_df)

    print("\nPhase 12 Model Explainability completed successfully.\n")
    print("Top risk drivers:")
    print(importance.head(10).to_string(index=False))
    print("\nFiles saved to:")
    print(f"- {out_dir}")
    print(f"- {root / 'images/explainability_charts'}")
    print(f"- {root / 'reports/phase12_model_explainability_report.md'}")


if __name__ == "__main__":
    main()
