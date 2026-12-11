from __future__ import annotations

import itertools
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from utils.flood_risk_model_service import (
    FEATURE_ORDER,
    predict_flood_risk_from_ui,
    ui_inputs_to_feature_row,
    _load_model,
)

TEST_CASES = [
    {
        "name": "Safe conditions",
        "values": {
            "rainfall": 0,
            "weather_worse": 0,
            "area_type": 2,
            "coast_distance": 0,
            "river_control": 2,
            "dam_condition": 2,
            "drainage_quality": 2,
        },
        "expected": "Low Risk",
    },
    {
        "name": "Balanced / neutral conditions",
        "values": {
            "rainfall": 1,
            "weather_worse": 1,
            "area_type": 1,
            "coast_distance": 1,
            "river_control": 1,
            "dam_condition": 1,
            "drainage_quality": 1,
        },
        "expected": "Medium Risk",
    },
    {
        "name": "Dangerous screenshot conditions",
        "values": {
            "rainfall": 2,
            "weather_worse": 2,
            "area_type": 0,
            "coast_distance": 2,
            "river_control": 0,
            "dam_condition": 0,
            "drainage_quality": 0,
        },
        "expected": "High Risk",
    },
    {
        "name": "Extreme dangerous conditions",
        "values": {
            "rainfall": 3,
            "weather_worse": 2,
            "area_type": 0,
            "coast_distance": 2,
            "river_control": 0,
            "dam_condition": 0,
            "drainage_quality": 0,
        },
        "expected": "High Risk",
    },
]

print("SCENARIO TEST")
print("=" * 72)

scenario_pass = True
for case in TEST_CASES:
    result = predict_flood_risk_from_ui(case["values"])
    ok = result["risk_label"] == case["expected"]
    scenario_pass = scenario_pass and ok

    print(
        f"{'PASS' if ok else 'FAIL'} | {case['name']}: "
        f"{result['probability']}% {result['risk_label']} | "
        f"expected {case['expected']}"
    )
    print(" mapped:", result.get("mapped_quantiles"))

print()
print("MONOTONIC UI AUDIT")
print("=" * 72)

keys = [
    "rainfall",
    "weather_worse",
    "area_type",
    "coast_distance",
    "river_control",
    "dam_condition",
    "drainage_quality",
]

# Each list is ordered from safer -> riskier.
# "Not sure" is q50 neutral, so it is intentionally excluded.
orders = {
    "rainfall": [0, 1, 2, 3],
    "weather_worse": [0, 1, 2],
    "area_type": [2, 1, 0],
    "coast_distance": [0, 1, 2],
    "river_control": [2, 1, 0],
    "dam_condition": [2, 1, 0],
    "drainage_quality": [2, 1, 0],
}

# Build all 4^7 UI combinations, then predict them in one batch.
combos = list(itertools.product(range(4), repeat=7))
feature_rows = []

for combo in combos:
    ui = dict(zip(keys, combo))
    feature_rows.append(ui_inputs_to_feature_row(ui).iloc[0].to_dict())

model = _load_model()
batch = pd.DataFrame(feature_rows, columns=FEATURE_ORDER)
probabilities = np.clip(model.predict(batch), 0.0, 1.0)
pred_map = {
    combo: float(probability)
    for combo, probability in zip(combos, probabilities)
}

checks = 0
violations = 0

for key, order in orders.items():
    index = keys.index(key)
    other_indexes = [i for i in range(7) if i != index]

    for background in itertools.product(range(4), repeat=6):
        base = [None] * 7
        for i, value in zip(other_indexes, background):
            base[i] = value

        sequence = []
        for value in order:
            current = base.copy()
            current[index] = value
            sequence.append(pred_map[tuple(current)])

        for before, after in zip(sequence, sequence[1:]):
            checks += 1
            if after + 1e-12 < before:
                violations += 1
                break

print(f"Checks: {checks}")
print(f"Violations: {violations}")
print("PASS" if violations == 0 and scenario_pass else "FAIL")

if not scenario_pass or violations:
    raise SystemExit(1)
