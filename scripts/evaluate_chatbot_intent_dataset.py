from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.multilingual_intent_router import INTENTS, route_intent


def compute_macro_f1(y_true, y_pred, labels):
    per_class = {}
    scores = []
    for label in labels:
        tp = sum(1 for a,p in zip(y_true,y_pred) if a==label and p==label)
        fp = sum(1 for a,p in zip(y_true,y_pred) if a!=label and p==label)
        fn = sum(1 for a,p in zip(y_true,y_pred) if a==label and p!=label)
        precision = tp/(tp+fp) if tp+fp else 0.0
        recall = tp/(tp+fn) if tp+fn else 0.0
        f1 = 2*precision*recall/(precision+recall) if precision+recall else 0.0
        scores.append(f1)
        per_class[label] = {
            "precision": precision, "recall": recall, "f1": f1,
            "support": sum(1 for x in y_true if x==label),
        }
    return sum(scores)/len(scores), per_class


def evaluate(dataset: Path, prefix: str):
    rows = list(csv.DictReader(dataset.open("r",encoding="utf-8-sig",newline="")))
    y_true=[]; y_pred=[]; errors=[]
    by_lang=defaultdict(lambda:[0,0])
    predictions=[]

    for row in rows:
        result=route_intent(row["text"],history=[])
        exp=row["expected_intent"]; pred=result["intent"]
        y_true.append(exp); y_pred.append(pred)
        by_lang[row["language"]][1]+=1
        if exp==pred:
            by_lang[row["language"]][0]+=1
        else:
            errors.append({
                "id":row["id"],"language":row["language"],"text":row["text"],
                "expected":exp,"predicted":pred,"source":result.get("source"),
                "confidence":result.get("confidence"),
            })
        predictions.append((row,result))

    accuracy=sum(a==p for a,p in zip(y_true,y_pred))/len(y_true)
    macro,per_class=compute_macro_f1(y_true,y_pred,INTENTS)

    matrix={a:{p:0 for p in INTENTS} for a in INTENTS}
    for a,p in zip(y_true,y_pred):
        matrix[a][p]+=1

    report_dir=ROOT/"reports"
    report_dir.mkdir(parents=True,exist_ok=True)

    summary={
        "dataset":str(dataset.relative_to(ROOT)),
        "total_questions":len(rows),
        "correct":sum(a==p for a,p in zip(y_true,y_pred)),
        "incorrect":len(errors),
        "accuracy":accuracy,
        "macro_f1":macro,
        "language_accuracy":{
            lang:{
                "correct":v[0],"total":v[1],
                "accuracy":v[0]/v[1] if v[1] else 0.0,
            } for lang,v in sorted(by_lang.items())
        },
        "per_class":per_class,
        "errors":errors,
    }

    (report_dir/f"{prefix}_SUMMARY.json").write_text(
        json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8"
    )

    with (report_dir/f"{prefix}_PREDICTIONS.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.writer(f)
        w.writerow(["id","language","text","expected_intent","predicted_intent","correct","source","confidence"])
        for row,result in predictions:
            w.writerow([
                row["id"],row["language"],row["text"],row["expected_intent"],
                result["intent"],row["expected_intent"]==result["intent"],
                result.get("source"),result.get("confidence"),
            ])

    with (report_dir/f"{prefix}_CONFUSION_MATRIX.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.writer(f); w.writerow(["actual\\predicted"]+INTENTS)
        for a in INTENTS:
            w.writerow([a]+[matrix[a][p] for p in INTENTS])

    print(f"Dataset: {dataset.name}")
    print(f"Questions: {len(rows)}")
    print(f"Correct: {summary['correct']}")
    print(f"Incorrect: {summary['incorrect']}")
    print(f"Accuracy: {accuracy*100:.2f}%")
    print(f"Macro F1: {macro*100:.2f}%")
    print("Language accuracy:")
    for lang,v in summary["language_accuracy"].items():
        print(f"- {lang}: {v['correct']}/{v['total']} = {v['accuracy']*100:.2f}%")
    if errors:
        print("Errors:")
        for e in errors:
            print(f"- [{e['language']}] {e['text']}")
            print(f"  expected={e['expected']} predicted={e['predicted']}")
    else:
        print("No routing errors.")
    print()
    return summary


parser=argparse.ArgumentParser()
parser.add_argument(
    "--dataset",
    default="data/chatbot_eval/chatbot_intent_holdout_108.csv",
)
parser.add_argument("--prefix",default="CHATBOT_INTENT_HOLDOUT")
args=parser.parse_args()
evaluate(ROOT/args.dataset,args.prefix)
