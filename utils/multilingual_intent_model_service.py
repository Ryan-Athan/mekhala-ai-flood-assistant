from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "multilingual_flood_intent_classifier.pkl"

DEFAULT_MARGIN_THRESHOLD = 0.22


@lru_cache(maxsize=1)
def _load_model():
    if not MODEL_PATH.exists():
        return None
    try:
        import joblib
        return joblib.load(MODEL_PATH)
    except Exception:
        return None


def predict_multilingual_intent(
    text: str,
    margin_threshold: float = DEFAULT_MARGIN_THRESHOLD,
) -> dict[str, Any]:
    """Predict multilingual flood intent and expose uncertainty.

    The LinearSVC decision-margin gap is used only as a routing-confidence
    signal. It is not a calibrated probability.
    """
    model = _load_model()
    value = (text or "").strip()

    if model is None or not value:
        return {
            "available": False,
            "top_intent": None,
            "second_intent": None,
            "margin": 0.0,
            "confident": False,
            "ranked_intents": [],
            "model_source": str(MODEL_PATH),
        }

    try:
        scores = np.asarray(model.decision_function([value])[0], dtype=float)
        classes = np.asarray(model.named_steps["clf"].classes_, dtype=object)

        order = np.argsort(scores)[::-1]
        ranked = [
            {
                "intent": str(classes[index]),
                "score": float(scores[index]),
            }
            for index in order[:5]
        ]

        top_index = int(order[0])
        second_index = int(order[1]) if len(order) > 1 else top_index
        top_intent = str(classes[top_index])
        second_intent = str(classes[second_index])
        margin = float(scores[top_index] - scores[second_index])

        return {
            "available": True,
            "top_intent": top_intent,
            "second_intent": second_intent,
            "margin": margin,
            "confident": bool(margin >= float(margin_threshold)),
            "threshold": float(margin_threshold),
            "ranked_intents": ranked,
            "model_source": str(MODEL_PATH),
        }
    except Exception as error:
        return {
            "available": False,
            "top_intent": None,
            "second_intent": None,
            "margin": 0.0,
            "confident": False,
            "ranked_intents": [],
            "technical_error": str(error),
            "model_source": str(MODEL_PATH),
        }
