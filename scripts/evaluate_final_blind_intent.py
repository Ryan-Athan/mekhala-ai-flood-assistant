from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from sklearn.metrics import accuracy_score, f1_score

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.chatbot_intent_resolver import resolve_chatbot_intent
from utils.multilingual_intent_model_service import (
    DEFAULT_MARGIN_THRESHOLD,
    predict_multilingual_intent,
)

DATASET = ROOT / "data" / "chatbot_eval" / "chatbot_intent_final_blind_72.csv"
REPORT_DIR = ROOT / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

rows = list(csv.DictReader(DATASET.open("r", encoding="utf-8-sig", newline="")))

expected = []
raw_predicted = []
resolved_rows = []
language_stats = {}

for row in rows:
    expected_intent = row["expected_intent"]
    expected.append(expected_intent)

    model_result = predict_multilingual_intent(row["text"])
    raw_predicted.append(model_result.get("top_intent"))

    resolution = resolve_chatbot_intent(row["text"], history=[])
    auto_answer = not bool(resolution.get("needs_clarification"))
    resolved_intent = resolution.get("intent") if auto_answer else None

    lang = row["language"]
    language_stats.setdefault(lang, {
        "total": 0,
        "raw_correct": 0,
        "auto_answered": 0,
        "auto_answer_correct": 0,
        "clarified": 0,
    })
    language_stats[lang]["total"] += 1

    if model_result.get("top_intent") == expected_intent:
        language_stats[lang]["raw_correct"] += 1

    if auto_answer:
        language_stats[lang]["auto_answered"] += 1
        if resolved_intent == expected_intent:
            language_stats[lang]["auto_answer_correct"] += 1
    else:
        language_stats[lang]["clarified"] += 1

    resolved_rows.append({
        "id": row["id"],
        "language": lang,
        "text": row["text"],
        "expected_intent": expected_intent,
        "raw_model_intent": model_result.get("top_intent"),
        "raw_model_margin": model_result.get("margin"),
        "resolved_intent": resolved_intent,
        "auto_answer": auto_answer,
        "clarification": not auto_answer,
        "resolver_source": resolution.get("source"),
        "resolved_correct": (
            resolved_intent == expected_intent
            if auto_answer else ""
        ),
    })

raw_accuracy = accuracy_score(expected, raw_predicted)
raw_macro_f1 = f1_score(expected, raw_predicted, average="macro")

auto_rows = [x for x in resolved_rows if x["auto_answer"]]
auto_correct = sum(bool(x["resolved_correct"]) for x in auto_rows)
coverage = len(auto_rows) / len(resolved_rows)
auto_accuracy = auto_correct / len(auto_rows) if auto_rows else 0.0

summary = {
    "dataset": str(DATASET.relative_to(ROOT)),
    "questions": len(rows),
    "raw_model_top1_accuracy": raw_accuracy,
    "raw_model_macro_f1": raw_macro_f1,
    "uncertainty_margin_threshold": DEFAULT_MARGIN_THRESHOLD,
    "deployed_auto_answered": len(auto_rows),
    "deployed_clarified": len(rows) - len(auto_rows),
    "deployed_auto_answer_coverage": coverage,
    "deployed_auto_answer_intent_accuracy": auto_accuracy,
    "language_stats": {},
}

for lang, values in sorted(language_stats.items()):
    summary["language_stats"][lang] = {
        "total": values["total"],
        "raw_accuracy": values["raw_correct"] / values["total"],
        "auto_answered": values["auto_answered"],
        "clarified": values["clarified"],
        "auto_answer_coverage": values["auto_answered"] / values["total"],
        "auto_answer_accuracy": (
            values["auto_answer_correct"] / values["auto_answered"]
            if values["auto_answered"] else None
        ),
    }

(REPORT_DIR / "CHATBOT_FINAL_BLIND_EVALUATION.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

with (REPORT_DIR / "CHATBOT_FINAL_BLIND_PREDICTIONS.csv").open(
    "w", newline="", encoding="utf-8-sig"
) as f:
    writer = csv.DictWriter(f, fieldnames=list(resolved_rows[0].keys()))
    writer.writeheader()
    writer.writerows(resolved_rows)

print("Mekhala Final Blind Intent Evaluation")
print("=" * 60)
print(f"Questions: {len(rows)}")
print(f"Raw model top-1 accuracy: {raw_accuracy * 100:.2f}%")
print(f"Raw model Macro F1: {raw_macro_f1 * 100:.2f}%")
print(f"Uncertainty margin threshold: {DEFAULT_MARGIN_THRESHOLD:.2f}")
print(
    f"Deployed auto-answer coverage: {coverage * 100:.2f}% "
    f"({len(auto_rows)}/{len(rows)})"
)
print(f"Auto-answered intent accuracy: {auto_accuracy * 100:.2f}%")
print(
    f"Clarification instead of forced answer: "
    f"{len(rows) - len(auto_rows)}/{len(rows)}"
)
print()
print("Language breakdown:")
for lang, values in summary["language_stats"].items():
    print(
        f"- {lang}: raw={values['raw_accuracy']*100:.2f}% | "
        f"coverage={values['auto_answer_coverage']*100:.2f}% | "
        f"answered_acc={values['auto_answer_accuracy']*100:.2f}%"
    )
