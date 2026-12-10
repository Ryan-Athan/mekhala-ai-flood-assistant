from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"

required_any = [
    MODELS / "flood_image_classifier_cnn_torchscript.pt",
    MODELS / "flood_image_classifier_cnn.pth",
]
metadata_path = MODELS / "flood_image_classifier_metadata.json"
mapping_path = MODELS / "image_class_mapping.json"

print("Mekhala Image Model Setup Check")
print("=" * 40)
print("Metadata:", "OK" if metadata_path.exists() else "MISSING")
print("Class mapping:", "OK" if mapping_path.exists() else "MISSING")
print(
    "Model binary:",
    "OK" if any(path.exists() for path in required_any) else "MISSING",
)

if metadata_path.exists():
    data = json.loads(metadata_path.read_text(encoding="utf-8"))
    print("Model:", data.get("model_name"))
    print("Architecture:", data.get("architecture"))
    print("Classes:", data.get("classes"))
    if isinstance(data.get("test_accuracy"), (int, float)):
        print(f"Test accuracy: {data['test_accuracy'] * 100:.2f}%")
    if isinstance(data.get("test_macro_f1"), (int, float)):
        print(f"Test macro F1: {data['test_macro_f1'] * 100:.2f}%")

if not any(path.exists() for path in required_any):
    raise SystemExit(
        "No trained image model was found. Keep your existing "
        "flood_image_classifier_cnn_torchscript.pt or flood_image_classifier_cnn.pth "
        "inside models/."
    )

print("Setup check passed.")
