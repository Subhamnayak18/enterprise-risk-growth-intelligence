"""
Phase 9 — Failure Prediction Model
Enterprise Risk & Growth Intelligence Platform

This script trains three classification models to predict transaction/order failure:
1. Logistic Regression baseline
2. Random Forest
3. XGBoost

Inputs:
- data/processed/modeling_dataset.csv
- data/processed/model_feature_list.csv

Outputs:
- data/processed/model_metrics.csv
- data/processed/transaction_risk_scores.csv
- data/processed/risk_segment_summary.csv
- data/processed/model_thresholds.csv
- models/*.pkl
- images/model_charts/*.png
- reports/phase9_failure_prediction_report.md

Business rule:
Recall is prioritized because missing a truly failed transaction is more expensive
than incorrectly flagging some safe transactions for review.
"""

from __future__ import annotations

import json
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    auc,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

RANDOM_STATE = 42
TARGET_COL = "is_failed"
ID_COL = "transaction_id"
DATE_COL = "transaction_date"
TARGET_RECALL = 0.70


@dataclass
class ModelResult:
    model_name: str
    pipeline: Pipeline
    threshold: float
    auc_roc: float
    precision: float
    recall: float
    f1: float
    tn: int
    fp: int
    fn: int
    tp: int


def get_project_root() -> Path:
    """Return project root based on this script location."""
    return Path(__file__).resolve().parents[1]


def ensure_dirs(root: Path) -> Dict[str, Path]:
    paths = {
        "processed": root / "data" / "processed",
        "models": root / "models",
        "charts": root / "images" / "model_charts",
        "reports": root / "reports",
    }
    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)
    return paths


def read_feature_list(feature_file: Path, df: pd.DataFrame) -> List[str]:
    """Read approved feature list from CSV in a flexible way."""
    feature_df = pd.read_csv(feature_file)

    possible_cols = [
        "feature_name",
        "feature",
        "column_name",
        "columns",
        "model_feature",
    ]
    selected_col = None
    for col in possible_cols:
        if col in feature_df.columns:
            selected_col = col
            break

    if selected_col is None:
        # Fallback: use first column if the file is a one-column feature list.
        selected_col = feature_df.columns[0]

    features = feature_df[selected_col].dropna().astype(str).tolist()

    leakage_cols = {
        TARGET_COL,
        "failure_probability_simulated",
        "payment_status",
        "order_status",
        "is_returned",
        "refund_amount",
        "return_reason",
        "return_date",
        "reverse_logistics_cost",
        "payment_id",
        "return_id",
    }

    features = [f for f in features if f in df.columns and f not in leakage_cols]

    if not features:
        raise ValueError(
            "No valid model features found. Check data/processed/model_feature_list.csv."
        )

    return features


def load_inputs(root: Path) -> Tuple[pd.DataFrame, List[str]]:
    processed = root / "data" / "processed"
    data_file = processed / "modeling_dataset.csv"
    feature_file = processed / "model_feature_list.csv"

    if not data_file.exists():
        raise FileNotFoundError(f"Missing file: {data_file}")
    if not feature_file.exists():
        raise FileNotFoundError(f"Missing file: {feature_file}")

    df = pd.read_csv(data_file)
    if TARGET_COL not in df.columns:
        raise ValueError(f"Target column '{TARGET_COL}' not found in modeling dataset.")

    features = read_feature_list(feature_file, df)
    return df, features


def temporal_or_random_split(
    df: pd.DataFrame, features: List[str]
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, pd.DataFrame, pd.DataFrame]:
    """Use a chronological split if transaction_date exists; otherwise stratified random split."""
    working = df.copy()

    if DATE_COL in working.columns:
        working[DATE_COL] = pd.to_datetime(working[DATE_COL], errors="coerce")
        working = working.sort_values(DATE_COL).reset_index(drop=True)
        split_idx = int(len(working) * 0.8)
        train_df = working.iloc[:split_idx].copy()
        test_df = working.iloc[split_idx:].copy()

        # If rare event distribution becomes unstable, fallback to stratified split.
        if train_df[TARGET_COL].nunique() < 2 or test_df[TARGET_COL].nunique() < 2:
            train_df, test_df = train_test_split(
                working,
                test_size=0.2,
                random_state=RANDOM_STATE,
                stratify=working[TARGET_COL],
            )
    else:
        train_df, test_df = train_test_split(
            working,
            test_size=0.2,
            random_state=RANDOM_STATE,
            stratify=working[TARGET_COL],
        )

    X_train = train_df[features].copy()
    y_train = train_df[TARGET_COL].astype(int).copy()
    X_test = test_df[features].copy()
    y_test = test_df[TARGET_COL].astype(int).copy()

    return X_train, X_test, y_train, y_test, train_df, test_df


def identify_column_types(X: pd.DataFrame) -> Tuple[List[str], List[str]]:
    numeric_cols = X.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical_cols = [col for col in X.columns if col not in numeric_cols]
    return numeric_cols, categorical_cols


def build_preprocessors(
    numeric_cols: List[str], categorical_cols: List[str]
) -> Tuple[ColumnTransformer, ColumnTransformer]:
    try:
        ohe = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:
        ohe = OneHotEncoder(handle_unknown="ignore", sparse=False)

    linear_preprocessor = ColumnTransformer(
        transformers=[
            (
                "numeric",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                numeric_cols,
            ),
            (
                "categorical",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("onehot", ohe),
                    ]
                ),
                categorical_cols,
            ),
        ],
        remainder="drop",
    )

    try:
        ohe_tree = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:
        ohe_tree = OneHotEncoder(handle_unknown="ignore", sparse=False)

    tree_preprocessor = ColumnTransformer(
        transformers=[
            (
                "numeric",
                Pipeline(steps=[("imputer", SimpleImputer(strategy="median"))]),
                numeric_cols,
            ),
            (
                "categorical",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("onehot", ohe_tree),
                    ]
                ),
                categorical_cols,
            ),
        ],
        remainder="drop",
    )

    return linear_preprocessor, tree_preprocessor


def build_models(
    linear_preprocessor: ColumnTransformer,
    tree_preprocessor: ColumnTransformer,
    y_train: pd.Series,
) -> Dict[str, Pipeline]:
    positive = int(y_train.sum())
    negative = int(len(y_train) - positive)
    scale_pos_weight = max(negative / max(positive, 1), 1)

    models = {
        "Logistic Regression": Pipeline(
            steps=[
                ("preprocessor", linear_preprocessor),
                (
                    "model",
                    LogisticRegression(
                        max_iter=1000,
                        class_weight="balanced",
                        solver="lbfgs",
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
        "Random Forest": Pipeline(
            steps=[
                ("preprocessor", tree_preprocessor),
                (
                    "model",
                    RandomForestClassifier(
                        n_estimators=250,
                        max_depth=12,
                        min_samples_leaf=20,
                        class_weight="balanced_subsample",
                        n_jobs=-1,
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
        "XGBoost": Pipeline(
            steps=[
                ("preprocessor", tree_preprocessor),
                (
                    "model",
                    XGBClassifier(
                        n_estimators=220,
                        max_depth=4,
                        learning_rate=0.05,
                        subsample=0.9,
                        colsample_bytree=0.9,
                        objective="binary:logistic",
                        eval_metric="logloss",
                        scale_pos_weight=scale_pos_weight,
                        tree_method="hist",
                        random_state=RANDOM_STATE,
                        n_jobs=-1,
                    ),
                ),
            ]
        ),
    }
    return models


def choose_business_threshold(y_true: pd.Series, y_prob: np.ndarray) -> float:
    """Choose threshold prioritizing recall while keeping precision reasonable.

    We first try to meet the business recall target. Among thresholds that meet it,
    choose the one with the highest F1. If no threshold meets the target, choose
    the threshold with the best F2 score to prioritize recall.
    """
    thresholds = np.linspace(0.05, 0.95, 181)
    candidates = []
    for threshold in thresholds:
        y_pred = (y_prob >= threshold).astype(int)
        precision = precision_score(y_true, y_pred, zero_division=0)
        recall = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        beta = 2
        f2 = (
            (1 + beta**2) * precision * recall / ((beta**2 * precision) + recall)
            if (precision + recall) > 0
            else 0
        )
        candidates.append((threshold, precision, recall, f1, f2))

    results = pd.DataFrame(
        candidates, columns=["threshold", "precision", "recall", "f1", "f2"]
    )
    feasible = results[results["recall"] >= TARGET_RECALL]
    if not feasible.empty:
        best = feasible.sort_values(["f1", "precision"], ascending=False).iloc[0]
    else:
        best = results.sort_values(["f2", "recall"], ascending=False).iloc[0]

    return float(best["threshold"])


def evaluate_model(
    model_name: str, pipeline: Pipeline, X_test: pd.DataFrame, y_test: pd.Series
) -> ModelResult:
    y_prob = pipeline.predict_proba(X_test)[:, 1]
    threshold = choose_business_threshold(y_test, y_prob)
    y_pred = (y_prob >= threshold).astype(int)

    tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()

    return ModelResult(
        model_name=model_name,
        pipeline=pipeline,
        threshold=threshold,
        auc_roc=roc_auc_score(y_test, y_prob),
        precision=precision_score(y_test, y_pred, zero_division=0),
        recall=recall_score(y_test, y_pred, zero_division=0),
        f1=f1_score(y_test, y_pred, zero_division=0),
        tn=int(tn),
        fp=int(fp),
        fn=int(fn),
        tp=int(tp),
    )


def train_and_evaluate(
    models: Dict[str, Pipeline],
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
) -> List[ModelResult]:
    results = []
    for model_name, pipeline in models.items():
        print(f"Training {model_name}...")
        pipeline.fit(X_train, y_train)
        result = evaluate_model(model_name, pipeline, X_test, y_test)
        results.append(result)
        print(
            f"  AUC={result.auc_roc:.4f} | Precision={result.precision:.4f} | "
            f"Recall={result.recall:.4f} | F1={result.f1:.4f} | Threshold={result.threshold:.2f}"
        )
    return results


def select_best_model(results: List[ModelResult]) -> ModelResult:
    metrics_df = pd.DataFrame(
        [
            {
                "model_name": r.model_name,
                "auc_roc": r.auc_roc,
                "precision": r.precision,
                "recall": r.recall,
                "f1": r.f1,
            }
            for r in results
        ]
    )
    metrics_df["business_score"] = (
        0.45 * metrics_df["recall"]
        + 0.30 * metrics_df["auc_roc"]
        + 0.15 * metrics_df["f1"]
        + 0.10 * metrics_df["precision"]
    )
    best_name = metrics_df.sort_values("business_score", ascending=False).iloc[0][
        "model_name"
    ]
    return next(r for r in results if r.model_name == best_name)


def save_metrics(results: List[ModelResult], paths: Dict[str, Path]) -> pd.DataFrame:
    rows = []
    for r in results:
        rows.append(
            {
                "model_name": r.model_name,
                "threshold": round(r.threshold, 4),
                "auc_roc": round(r.auc_roc, 4),
                "precision": round(r.precision, 4),
                "recall": round(r.recall, 4),
                "f1_score": round(r.f1, 4),
                "true_negative": r.tn,
                "false_positive": r.fp,
                "false_negative": r.fn,
                "true_positive": r.tp,
                "business_note": "Recall prioritized because missing real failures is costly.",
            }
        )
    metrics_df = pd.DataFrame(rows).sort_values(
        ["recall", "auc_roc"], ascending=False
    )
    metrics_df.to_csv(paths["processed"] / "model_metrics.csv", index=False)
    metrics_df[["model_name", "threshold"]].to_csv(
        paths["processed"] / "model_thresholds.csv", index=False
    )
    return metrics_df


def plot_confusion_matrices(
    results: List[ModelResult],
    X_test: pd.DataFrame,
    y_test: pd.Series,
    paths: Dict[str, Path],
) -> None:
    for r in results:
        y_prob = r.pipeline.predict_proba(X_test)[:, 1]
        y_pred = (y_prob >= r.threshold).astype(int)
        fig, ax = plt.subplots(figsize=(7, 5))
        ConfusionMatrixDisplay.from_predictions(
            y_test,
            y_pred,
            display_labels=["Successful", "Failed"],
            values_format="d",
            ax=ax,
        )
        ax.set_title(f"Confusion Matrix — {r.model_name}")
        fig.tight_layout()
        filename = f"confusion_matrix_{r.model_name.lower().replace(' ', '_')}.png"
        fig.savefig(paths["charts"] / filename, dpi=180)
        plt.close(fig)


def plot_roc_curves(
    results: List[ModelResult],
    X_test: pd.DataFrame,
    y_test: pd.Series,
    paths: Dict[str, Path],
) -> None:
    fig, ax = plt.subplots(figsize=(8, 6))
    for r in results:
        y_prob = r.pipeline.predict_proba(X_test)[:, 1]
        fpr, tpr, _ = roc_curve(y_test, y_prob)
        ax.plot(fpr, tpr, label=f"{r.model_name} (AUC={r.auc_roc:.3f})")
    ax.plot([0, 1], [0, 1], linestyle="--", label="Random baseline")
    ax.set_title("ROC Curve Comparison")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate / Recall")
    ax.legend()
    fig.tight_layout()
    fig.savefig(paths["charts"] / "roc_curve_model_comparison.png", dpi=180)
    plt.close(fig)


def plot_precision_recall_curves(
    results: List[ModelResult],
    X_test: pd.DataFrame,
    y_test: pd.Series,
    paths: Dict[str, Path],
) -> None:
    fig, ax = plt.subplots(figsize=(8, 6))
    for r in results:
        y_prob = r.pipeline.predict_proba(X_test)[:, 1]
        precision, recall, _ = precision_recall_curve(y_test, y_prob)
        ax.plot(recall, precision, label=r.model_name)
    ax.set_title("Precision-Recall Curve Comparison")
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.legend()
    fig.tight_layout()
    fig.savefig(paths["charts"] / "precision_recall_curve_comparison.png", dpi=180)
    plt.close(fig)


def extract_feature_names(pipeline: Pipeline, input_features: List[str]) -> List[str]:
    preprocessor = pipeline.named_steps["preprocessor"]
    try:
        return preprocessor.get_feature_names_out().tolist()
    except Exception:
        return input_features


def plot_feature_importance(
    best: ModelResult,
    input_features: List[str],
    paths: Dict[str, Path],
) -> pd.DataFrame:
    model = best.pipeline.named_steps["model"]
    feature_names = extract_feature_names(best.pipeline, input_features)

    importance_values = None
    if hasattr(model, "feature_importances_"):
        importance_values = model.feature_importances_
    elif hasattr(model, "coef_"):
        importance_values = np.abs(model.coef_[0])

    if importance_values is None:
        return pd.DataFrame()

    n = min(len(feature_names), len(importance_values))
    importance_df = pd.DataFrame(
        {
            "feature": feature_names[:n],
            "importance": importance_values[:n],
        }
    ).sort_values("importance", ascending=False)

    top_df = importance_df.head(20).sort_values("importance", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 8))
    ax.barh(top_df["feature"], top_df["importance"])
    ax.set_title(f"Top Feature Importance — {best.model_name}")
    ax.set_xlabel("Importance")
    fig.tight_layout()
    fig.savefig(paths["charts"] / "top_feature_importance_selected_model.png", dpi=180)
    plt.close(fig)

    importance_df.to_csv(
        paths["processed"] / "selected_model_feature_importance.csv", index=False
    )
    return importance_df


def assign_risk_segment(probability: float) -> str:
    if probability >= 0.70:
        return "High Risk"
    if probability >= 0.40:
        return "Medium Risk"
    return "Low Risk"


def recommended_action(risk_segment: str, row: pd.Series) -> str:
    payment_method = str(row.get("payment_method", ""))
    transaction_value = float(row.get("transaction_value", 0) or 0)

    if risk_segment == "High Risk":
        if payment_method.upper() == "COD":
            return "Prepaid nudge + customer confirmation + address verification"
        if transaction_value > 2000:
            return "Manual review + customer confirmation"
        return "Customer confirmation + logistics check"
    if risk_segment == "Medium Risk":
        return "Monitor order + soft nudge if COD"
    return "Normal processing"


def save_risk_scores(
    best: ModelResult,
    df: pd.DataFrame,
    features: List[str],
    paths: Dict[str, Path],
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    X_all = df[features].copy()
    probabilities = best.pipeline.predict_proba(X_all)[:, 1]

    output_cols = [col for col in [ID_COL, DATE_COL, "customer_id", "partner_id", "product_id", "location_id", "payment_method", "transaction_value", TARGET_COL] if col in df.columns]
    risk_df = df[output_cols].copy()
    risk_df["failure_probability"] = probabilities
    risk_df["risk_segment"] = risk_df["failure_probability"].apply(assign_risk_segment)
    risk_df["recommended_action"] = risk_df.apply(
        lambda row: recommended_action(row["risk_segment"], row), axis=1
    )
    risk_df["selected_model"] = best.model_name

    risk_df.to_csv(paths["processed"] / "transaction_risk_scores.csv", index=False)

    risk_summary = (
        risk_df.groupby("risk_segment")
        .agg(
            transactions=(ID_COL if ID_COL in risk_df.columns else TARGET_COL, "count"),
            actual_failures=(TARGET_COL, "sum"),
            avg_failure_probability=("failure_probability", "mean"),
            total_transaction_value=("transaction_value", "sum")
            if "transaction_value" in risk_df.columns
            else (TARGET_COL, "count"),
        )
        .reset_index()
    )
    risk_summary["actual_failure_rate"] = (
        risk_summary["actual_failures"] / risk_summary["transactions"]
    )
    risk_summary.to_csv(paths["processed"] / "risk_segment_summary.csv", index=False)

    return risk_df, risk_summary


def save_models(results: List[ModelResult], best: ModelResult, paths: Dict[str, Path]) -> None:
    for r in results:
        filename = r.model_name.lower().replace(" ", "_") + "_model.pkl"
        joblib.dump(r.pipeline, paths["models"] / filename)
    joblib.dump(best.pipeline, paths["models"] / "selected_failure_model.pkl")

    metadata = {
        "selected_model": best.model_name,
        "selected_threshold": best.threshold,
        "business_rule": "Recall prioritized because missing true failures is expensive.",
        "risk_thresholds": {
            "High Risk": ">= 0.70",
            "Medium Risk": "0.40 to 0.69",
            "Low Risk": "< 0.40",
        },
    }
    with open(paths["models"] / "selected_model_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)


def write_report(
    paths: Dict[str, Path],
    metrics_df: pd.DataFrame,
    risk_summary: pd.DataFrame,
    best: ModelResult,
    features: List[str],
    train_size: int,
    test_size: int,
) -> None:
    try:
        metrics_md = metrics_df.to_markdown(index=False)
        risk_md = risk_summary.to_markdown(index=False)
    except Exception:
        metrics_md = metrics_df.to_string(index=False)
        risk_md = risk_summary.to_string(index=False)

    report = f"""# Phase 9 — Failure Prediction Model Report

## Objective

This phase trains and compares classification models to predict whether a transaction/order is likely to fail.

The business goal is to identify risky transactions early so that teams can apply interventions such as prepaid nudges, customer confirmation, address verification, logistics checks, or manual review.

## Business Priority

Recall is prioritized because missing a real failed transaction is more expensive than incorrectly flagging some safe transactions for additional review.

## Dataset

- Training rows: {train_size:,}
- Test rows: {test_size:,}
- Approved model features used: {len(features):,}
- Target variable: `{TARGET_COL}`

## Models Trained

1. Logistic Regression baseline
2. Random Forest
3. XGBoost

## Model Comparison

{metrics_md}

## Selected Model

**Selected model:** {best.model_name}

The selected model was chosen using a business-weighted score that prioritizes recall, then AUC-ROC, F1 score, and precision.

## Risk Segmentation Logic

| Risk Segment | Probability Rule | Business Action |
|---|---|---|
| High Risk | Failure probability >= 0.70 | Prepaid nudge, confirmation call, address verification, manual review |
| Medium Risk | Failure probability 0.40 to 0.69 | Monitor, soft nudge, logistics check |
| Low Risk | Failure probability < 0.40 | Normal processing |

## Risk Segment Summary

{risk_md}

## Outputs Created

- `data/processed/model_metrics.csv`
- `data/processed/model_thresholds.csv`
- `data/processed/transaction_risk_scores.csv`
- `data/processed/risk_segment_summary.csv`
- `data/processed/selected_model_feature_importance.csv`
- `models/selected_failure_model.pkl`
- `models/selected_model_metadata.json`
- `images/model_charts/roc_curve_model_comparison.png`
- `images/model_charts/precision_recall_curve_comparison.png`
- `images/model_charts/confusion_matrix_*.png`
- `images/model_charts/top_feature_importance_selected_model.png`

## Model Limitations

- The dataset is synthetic and based on simulated business assumptions.
- Model performance should be interpreted as portfolio-project performance, not real company performance.
- Probability thresholds should be tuned with real business cost data in production.
- The model does not replace business judgment; it helps prioritize risk review.

## Interview Explanation

In this phase, I trained a baseline Logistic Regression model and compared it with Random Forest and XGBoost. Since the business cost of missing a failed transaction is high, I prioritized recall over precision. I then converted model probabilities into Low, Medium, and High risk segments and attached recommended actions to make the output useful for operations and risk teams.
"""

    report_path = paths["reports"] / "phase9_failure_prediction_report.md"
    report_path.write_text(report, encoding="utf-8")


def main() -> None:
    root = get_project_root()
    paths = ensure_dirs(root)

    print("Loading Phase 8 modeling dataset and approved feature list...")
    df, features = load_inputs(root)

    print("Creating train/test split...")
    X_train, X_test, y_train, y_test, train_df, test_df = temporal_or_random_split(
        df, features
    )

    numeric_cols, categorical_cols = identify_column_types(X_train)
    print(f"Approved features: {len(features)}")
    print(f"Numeric features: {len(numeric_cols)}")
    print(f"Categorical features: {len(categorical_cols)}")
    print(f"Training rows: {len(X_train):,}")
    print(f"Test rows: {len(X_test):,}")
    print(f"Training failure rate: {y_train.mean():.2%}")
    print(f"Test failure rate: {y_test.mean():.2%}")

    linear_preprocessor, tree_preprocessor = build_preprocessors(
        numeric_cols, categorical_cols
    )
    models = build_models(linear_preprocessor, tree_preprocessor, y_train)

    print("Training and evaluating models...")
    results = train_and_evaluate(models, X_train, X_test, y_train, y_test)
    best = select_best_model(results)

    print(f"Selected model: {best.model_name}")

    print("Saving metrics, models, risk scores, and charts...")
    metrics_df = save_metrics(results, paths)
    plot_confusion_matrices(results, X_test, y_test, paths)
    plot_roc_curves(results, X_test, y_test, paths)
    plot_precision_recall_curves(results, X_test, y_test, paths)
    plot_feature_importance(best, features, paths)
    save_models(results, best, paths)
    _, risk_summary = save_risk_scores(best, df, features, paths)

    write_report(
        paths=paths,
        metrics_df=metrics_df,
        risk_summary=risk_summary,
        best=best,
        features=features,
        train_size=len(X_train),
        test_size=len(X_test),
    )

    print("\nPhase 9 Failure Prediction Modeling completed successfully.\n")
    print("Model comparison:")
    print(metrics_df[["model_name", "auc_roc", "precision", "recall", "f1_score", "threshold"]].to_string(index=False))
    print("\nFiles saved to:")
    print(f"- {paths['processed'] / 'model_metrics.csv'}")
    print(f"- {paths['processed'] / 'transaction_risk_scores.csv'}")
    print(f"- {paths['processed'] / 'risk_segment_summary.csv'}")
    print(f"- {paths['models'] / 'selected_failure_model.pkl'}")
    print(f"- {paths['charts']}")
    print(f"- {paths['reports'] / 'phase9_failure_prediction_report.md'}")


if __name__ == "__main__":
    main()
