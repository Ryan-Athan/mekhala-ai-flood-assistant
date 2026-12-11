from __future__ import annotations

import csv
import json
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "data" / "chatbot_eval" / "chatbot_intent_training_augmented.csv"
MODEL_PATH = ROOT / "models" / "multilingual_flood_intent_classifier.pkl"
METADATA_PATH = ROOT / "models" / "multilingual_flood_intent_metadata.json"

rows = list(csv.DictReader(DATASET.open("r", encoding="utf-8-sig", newline="")))
texts = [row["text"] for row in rows]
labels = [row["expected_intent"] for row in rows]

model = Pipeline([
    ("features", FeatureUnion([
        ("word", TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            min_df=1,
            max_features=30000,
            sublinear_tf=True,
        )),
        ("char", TfidfVectorizer(
            analyzer="char",
            ngram_range=(2, 5),
            min_df=1,
            max_features=80000,
            sublinear_tf=True,
        )),
    ])),
    ("clf", LinearSVC(C=1.8, class_weight="balanced")),
])

model.fit(texts, labels)
MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
joblib.dump(model, MODEL_PATH)

metadata = {
    "model_name": "Mekhala Multilingual Flood Intent Classifier",
    "model_type": "TF-IDF (word + character n-grams) + LinearSVC",
    "languages": ["en", "my", "ja"],
    "training_rows": len(rows),
    "training_dataset": str(DATASET.relative_to(ROOT)),
    "intents": sorted(set(labels)),
    "uncertainty_margin_threshold": 0.22,
}
METADATA_PATH.write_text(
    json.dumps(metadata, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print("Training complete.")
print("Rows:", len(rows))
print("Saved model:", MODEL_PATH)
print("Saved metadata:", METADATA_PATH)
