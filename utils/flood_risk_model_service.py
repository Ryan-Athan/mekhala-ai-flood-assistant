from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT_DIR / "models" / "flood_risk_predictor_model.pkl"
METADATA_PATH = ROOT_DIR / "models" / "flood_risk_predictor_metadata.json"
QUANTILES_PATH = ROOT_DIR / "data" / "processed" / "flood_risk_feature_quantiles.csv"
UI_MAPPING_PATH = ROOT_DIR / "data" / "processed" / "flood_risk_feature_ui_mapping.json"

FEATURE_ORDER = [
    "rainfall",
    "land_drainage",
    "river_mgmt",
    "storm_freq",
    "dam_quality",
    "drainage",
    "coastal_risk",
]

UI_TO_FEATURE = {
    "rainfall": "rainfall",
    "weather_worse": "storm_freq",
    "area_type": "land_drainage",
    "coast_distance": "coastal_risk",
    "river_control": "river_mgmt",
    "dam_condition": "dam_quality",
    "drainage_quality": "drainage",
}

# Safe fallback if the JSON mapping file is missing.
DEFAULT_UI_VALUE_TO_QUANTILE = {
    "rainfall": {"0": "q05", "1": "q25", "2": "q75", "3": "q95"},
    "weather_worse": {"0": "q05", "1": "q50", "2": "q95", "3": "q50"},
    "area_type": {"0": "q95", "1": "q50", "2": "q05", "3": "q50"},
    "coast_distance": {"0": "q05", "1": "q50", "2": "q95", "3": "q50"},
    "river_control": {"0": "q95", "1": "q50", "2": "q05", "3": "q50"},
    "dam_condition": {"0": "q95", "1": "q50", "2": "q05", "3": "q50"},
    "drainage_quality": {"0": "q95", "1": "q50", "2": "q05", "3": "q50"},
}

_model_cache = None
_quantiles_cache = None
_metadata_cache = None
_ui_mapping_cache = None


def _load_model():
    global _model_cache
    if _model_cache is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "Flood risk model is missing. Run: "
                "python scripts/00_rebuild_flood_risk_model_local.py"
            )
        try:
            _model_cache = joblib.load(MODEL_PATH)
        except (ModuleNotFoundError, ImportError, AttributeError) as exc:
            raise RuntimeError(
                "The saved flood-risk model is not compatible with this "
                "computer's scikit-learn version. Rebuild it locally with: "
                "python scripts/00_rebuild_flood_risk_model_local.py"
            ) from exc
    return _model_cache


def _load_quantiles() -> pd.DataFrame:
    global _quantiles_cache
    if _quantiles_cache is None:
        _quantiles_cache = pd.read_csv(QUANTILES_PATH, index_col=0)
    return _quantiles_cache


def _load_metadata() -> dict[str, Any]:
    global _metadata_cache
    if _metadata_cache is None:
        _metadata_cache = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    return _metadata_cache


def _load_ui_mapping() -> dict[str, Any]:
    global _ui_mapping_cache
    if _ui_mapping_cache is None:
        if UI_MAPPING_PATH.exists():
            _ui_mapping_cache = json.loads(UI_MAPPING_PATH.read_text(encoding="utf-8"))
        else:
            _ui_mapping_cache = {
                "ui_value_to_quantile": DEFAULT_UI_VALUE_TO_QUANTILE
            }
    return _ui_mapping_cache


def _risk_label(probability: float) -> str:
    if probability < 0.45:
        return "Low Risk"
    if probability < 0.55:
        return "Medium Risk"
    return "High Risk"


def _actions_for_risk(risk_label: str) -> list[dict[str, str]]:
    if risk_label == "Low Risk":
        return [
            {"icon": "✅", "title": "Continue Monitoring", "text": "Current flood risk is low, but keep checking weather and water-level updates."},
            {"icon": "📍", "title": "Review Safe Routes", "text": "Confirm evacuation routes and avoid low-lying roads during heavy rain."},
            {"icon": "🎒", "title": "Keep Essentials Ready", "text": "Keep basic emergency supplies ready in case rainfall increases."},
        ]
    if risk_label == "Medium Risk":
        return [
            {"icon": "📢", "title": "Notify Residents", "text": "Send early warning notifications to residents in flood-risk zones to stay alert and monitor updates."},
            {"icon": "🛡️", "title": "Prepare Flood Barriers", "text": "Check and prepare flood gates and barriers in case water levels rise."},
            {"icon": "⛑️", "title": "Standby Emergency Teams", "text": "Keep response teams ready for quick deployment."},
        ]
    return [
        {"icon": "🚨", "title": "Issue Flood Warning", "text": "Alert residents immediately and prepare evacuation support for high-risk areas."},
        {"icon": "🛑", "title": "Close Unsafe Roads", "text": "Block flooded roads and low bridges before vehicles enter dangerous water."},
        {"icon": "⛑️", "title": "Deploy Emergency Teams", "text": "Move rescue and medical teams closer to affected zones for fast response."},
    ]


def _quantile_for_ui_value(ui_key: str, selected_index: int) -> str:
    mapping = _load_ui_mapping().get(
        "ui_value_to_quantile",
        DEFAULT_UI_VALUE_TO_QUANTILE,
    )
    feature_map = mapping.get(ui_key, DEFAULT_UI_VALUE_TO_QUANTILE[ui_key])
    return str(feature_map.get(str(selected_index), "q50"))


def ui_inputs_to_feature_row(ui_inputs: dict[str, Any]) -> pd.DataFrame:
    """Convert UI semantic choices to the exact trained-model feature row."""
    quantiles = _load_quantiles()
    row: dict[str, float] = {}

    for ui_key, feature_name in UI_TO_FEATURE.items():
        try:
            selected_index = int(ui_inputs.get(ui_key, 1))
        except (TypeError, ValueError):
            selected_index = 1

        selected_index = max(0, min(3, selected_index))
        quantile_col = _quantile_for_ui_value(ui_key, selected_index)
        row[feature_name] = float(quantiles.loc[feature_name, quantile_col])

    return pd.DataFrame([row], columns=FEATURE_ORDER)


def ui_mapping_details(ui_inputs: dict[str, Any]) -> dict[str, str]:
    details: dict[str, str] = {}
    for ui_key in UI_TO_FEATURE:
        try:
            selected_index = max(0, min(3, int(ui_inputs.get(ui_key, 1))))
        except (TypeError, ValueError):
            selected_index = 1
        details[ui_key] = _quantile_for_ui_value(ui_key, selected_index)
    return details


def _regional_rainfall_quantile(rain_mm: float) -> str:
    rain_mm = max(0.0, float(rain_mm or 0.0))
    if rain_mm < 1.0:
        return "q05"
    if rain_mm < 10.0:
        return "q25"
    if rain_mm < 30.0:
        return "q75"
    return "q95"


def _regional_storm_quantile(rain_probability: float, weather_code: int) -> str:
    prob = max(0.0, min(100.0, float(rain_probability or 0.0)))
    code = int(weather_code or 0)
    if code in {95, 96, 99} or prob >= 80:
        return "q95"
    if code in {63, 65, 80, 81, 82} or prob >= 50:
        return "q75"
    if code in {51, 53, 55, 61} or prob >= 20:
        return "q25"
    return "q05"


def regional_weather_to_feature_row(day: dict[str, Any]) -> pd.DataFrame:
    """Build model input for Regional Forecast.

    Rainfall and storm evidence come from the forecast.
    Unknown local infrastructure/topography factors stay at q50 neutral.
    """
    quantiles = _load_quantiles()

    rainfall_q = _regional_rainfall_quantile(day.get("rain_mm", 0))
    storm_q = _regional_storm_quantile(
        day.get("rain_probability", 0),
        day.get("weather_code", 0),
    )

    row = {
        "rainfall": float(quantiles.loc["rainfall", rainfall_q]),
        "land_drainage": float(quantiles.loc["land_drainage", "q50"]),
        "river_mgmt": float(quantiles.loc["river_mgmt", "q50"]),
        "storm_freq": float(quantiles.loc["storm_freq", storm_q]),
        "dam_quality": float(quantiles.loc["dam_quality", "q50"]),
        "drainage": float(quantiles.loc["drainage", "q50"]),
        "coastal_risk": float(quantiles.loc["coastal_risk", "q50"]),
    }
    return pd.DataFrame([row], columns=FEATURE_ORDER)


def predict_regional_flood_risk(day: dict[str, Any]) -> dict[str, Any]:
    model = _load_model()
    row = regional_weather_to_feature_row(day)
    probability = float(np.clip(model.predict(row)[0], 0.0, 1.0))
    return {
        "probability": int(round(probability * 100)),
        "probability_raw": probability,
        "risk_label": _risk_label(probability),
        "model_source": "flood_risk_predictor_model.pkl",
    }


def predict_flood_risk_from_ui(ui_inputs: dict[str, Any]) -> dict[str, Any]:
    model = _load_model()
    row = ui_inputs_to_feature_row(ui_inputs)

    probability = float(np.clip(model.predict(row)[0], 0.0, 1.0))
    probability_percent = int(round(probability * 100))
    risk_label = _risk_label(probability)

    if risk_label == "Low Risk":
        explanation = (
            f"AI model predicts a low flood probability of {probability_percent}%. "
            "Current selected conditions are comparatively safer, but monitoring should continue."
        )
    elif risk_label == "Medium Risk":
        explanation = (
            f"AI model predicts a moderate flood probability of {probability_percent}%. "
            "Flooding is possible if weather, water levels or local conditions worsen."
        )
    else:
        explanation = (
            f"AI model predicts a high flood probability of {probability_percent}%. "
            "The selected conditions indicate elevated flood risk and preparation is recommended."
        )

    return {
        "probability": probability_percent,
        "probability_raw": probability,
        "risk_label": risk_label,
        "confidence": None,
        "confidence_note": "No calibrated per-prediction confidence is claimed; use held-out model evaluation metrics.",
        "predicted_peak": "Monitor current conditions",
        "explanation": explanation,
        "actions": _actions_for_risk(risk_label),
        "model_source": "flood_risk_predictor_model.pkl",
        "mapped_quantiles": ui_mapping_details(ui_inputs),
    }


if __name__ == "__main__":
    demo = {
        "rainfall": 2,
        "weather_worse": 2,
        "area_type": 0,
        "coast_distance": 2,
        "river_control": 0,
        "dam_condition": 0,
        "drainage_quality": 0,
    }
    print(predict_flood_risk_from_ui(demo))
