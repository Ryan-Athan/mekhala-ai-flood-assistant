from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.model_selection import train_test_split

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT_DIR / "data" / "processed" / "flood_risk_clean_full.csv"
MODEL_DIR = ROOT_DIR / "models"
REPORT_DIR = ROOT_DIR / "reports"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"

FEATURES = [
    "rainfall",
    "land_drainage",
    "river_mgmt",
    "storm_freq",
    "dam_quality",
    "drainage",
    "coastal_risk",
]
TARGET = "flood_probability"

UI_TO_FEATURE = {
    "rainfall": "rainfall",
    "weather_worse": "storm_freq",
    "area_type": "land_drainage",
    "coast_distance": "coastal_risk",
    "river_control": "river_mgmt",
    "dam_condition": "dam_quality",
    "drainage_quality": "drainage",
}

UI_VALUE_TO_QUANTILE = {
    "rainfall": {"0": "q05", "1": "q25", "2": "q75", "3": "q95"},
    "weather_worse": {"0": "q05", "1": "q50", "2": "q95", "3": "q50"},
    "area_type": {"0": "q95", "1": "q50", "2": "q05", "3": "q50"},
    "coast_distance": {"0": "q05", "1": "q50", "2": "q95", "3": "q50"},
    "river_control": {"0": "q95", "1": "q50", "2": "q05", "3": "q50"},
    "dam_condition": {"0": "q95", "1": "q50", "2": "q05", "3": "q50"},
    "drainage_quality": {"0": "q95", "1": "q50", "2": "q05", "3": "q50"},
}


def risk_band(values):
    values = np.asarray(values)
    return np.where(
        values < 0.45,
        "Low Risk",
        np.where(values < 0.55, "Medium Risk", "High Risk"),
    )


def main() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATA_PATH, usecols=FEATURES + [TARGET])
    df = df.apply(pd.to_numeric, errors="coerce").dropna().drop_duplicates().reset_index(drop=True)

    X = df[FEATURES].astype("float32")
    y = df[TARGET].astype("float32")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )

    correlations = df[FEATURES + [TARGET]].corr(numeric_only=True)[TARGET].drop(TARGET)
    if not (correlations > 0).all():
        raise RuntimeError(
            "Feature direction changed. Re-audit the UI semantic mapping before retraining."
        )

    quantiles = X_train.quantile([0.05, 0.25, 0.50, 0.75, 0.95]).T
    quantiles.columns = ["q05", "q25", "q50", "q75", "q95"]
    quantiles.to_csv(PROCESSED_DIR / "flood_risk_feature_quantiles.csv")

    mapping = {
        "feature_order": FEATURES,
        "target": TARGET,
        "ui_key_to_feature_mapping": UI_TO_FEATURE,
        "ui_value_to_quantile": UI_VALUE_TO_QUANTILE,
        "unknown_strategy": "q50 neutral",
    }
    (PROCESSED_DIR / "flood_risk_feature_ui_mapping.json").write_text(
        json.dumps(mapping, indent=2), encoding="utf-8"
    )

    model = HistGradientBoostingRegressor(
        loss="squared_error",
        learning_rate=0.05,
        max_iter=400,
        max_leaf_nodes=31,
        min_samples_leaf=40,
        l2_regularization=0.5,
        monotonic_cst=[1, 1, 1, 1, 1, 1, 1],
        random_state=42,
    )
    model.fit(X_train, y_train)

    y_pred = np.clip(model.predict(X_test), 0.0, 1.0)
    true_band = risk_band(y_test)
    pred_band = risk_band(y_pred)

    metrics = {
        "model_name": "Mekhala Flood Risk Predictor - Monotonic Regression",
        "model_type": "HistGradientBoostingRegressor with monotonic constraints",
        "sklearn_version": sklearn.__version__,
        "rows": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "features": FEATURES,
        "target": TARGET,
        "feature_target_pearson_correlations": {
            k: float(v) for k, v in correlations.items()
        },
        "regression": {
            "mae": float(mean_absolute_error(y_test, y_pred)),
            "rmse": float(mean_squared_error(y_test, y_pred) ** 0.5),
            "r2_score": float(r2_score(y_test, y_pred)),
            "prediction_min": float(np.min(y_pred)),
            "prediction_max": float(np.max(y_pred)),
        },
        "risk_band_classification": {
            "accuracy": float(accuracy_score(true_band, pred_band)),
            "balanced_accuracy": float(balanced_accuracy_score(true_band, pred_band)),
            "macro_f1": float(f1_score(true_band, pred_band, average="macro")),
            "weighted_f1": float(f1_score(true_band, pred_band, average="weighted")),
        },
        "risk_thresholds": {
            "Low Risk": "flood_probability < 0.45",
            "Medium Risk": "0.45 <= flood_probability < 0.55",
            "High Risk": "flood_probability >= 0.55",
        },
        "ui_mapping": mapping,
    }

    joblib.dump(model, MODEL_DIR / "flood_risk_predictor_model.pkl")
    (MODEL_DIR / "flood_risk_predictor_metadata.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )
    (REPORT_DIR / "02_MODEL_TRAINING_METRICS.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )
    (REPORT_DIR / "02_RISK_BAND_CLASSIFICATION_REPORT.txt").write_text(
        classification_report(
            true_band,
            pred_band,
            labels=["Low Risk", "Medium Risk", "High Risk"],
            zero_division=0,
        ),
        encoding="utf-8",
    )
    pd.DataFrame(
        confusion_matrix(
            true_band,
            pred_band,
            labels=["Low Risk", "Medium Risk", "High Risk"],
        ),
        index=["true_low", "true_medium", "true_high"],
        columns=["pred_low", "pred_medium", "pred_high"],
    ).to_csv(REPORT_DIR / "02_RISK_BAND_CONFUSION_MATRIX.csv")

    print("Flood risk predictor trained successfully.")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
