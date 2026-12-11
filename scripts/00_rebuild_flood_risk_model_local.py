from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "models" / "flood_risk_predictor_model.pkl"
DATASET = ROOT / "data" / "processed" / "flood_risk_clean_full.csv"

def run(cmd: list[str]) -> None:
    print()
    print(">", " ".join(cmd))
    completed = subprocess.run(cmd, cwd=ROOT)
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)

print("Mekhala Flood Risk Local Model Rebuild")
print("=" * 60)

try:
    import sklearn
    print("Python:", sys.version.split()[0])
    print("scikit-learn:", sklearn.__version__)
except Exception as exc:
    raise SystemExit(f"scikit-learn is not available: {exc}")

if not DATASET.exists():
    raise SystemExit(
        "Missing dataset:\n"
        f"{DATASET}\n\n"
        "Copy flood_risk_clean_full.csv to:\n"
        "data/processed/flood_risk_clean_full.csv"
    )

if MODEL.exists():
    print("Removing old/incompatible model:", MODEL)
    MODEL.unlink()

print("Training a model with THIS computer's scikit-learn version...")
run([sys.executable, "scripts/02_train_flood_risk_predictor_model.py"])

if not MODEL.exists():
    raise SystemExit("Training finished but the model file was not created.")

print()
print("Running scenario + monotonicity validation...")
run([sys.executable, "scripts/02_test_flood_risk_predictor_model.py"])

print()
print("=" * 60)
print("LOCAL MODEL BUILD: PASS")
print("The model is now compatible with this environment.")
print("You can run:")
print("streamlit run app.py")
