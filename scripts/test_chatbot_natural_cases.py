from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.rag_llm_chatbot_engine import get_flood_assistant_response


def run(label, question, history=None):
    result = get_flood_assistant_response(question, history=history or [])
    print("\n" + "=" * 72)
    print(label)
    print("Q:", question)
    print("intent:", result.get("intent"))
    print("source:", result.get("source"))
    print("language:", result.get("language"))
    print("localization:", result.get("localization"))
    print("A:", result.get("response"))
    return result


run("Direct emergency question", "What should I do if my street is flooding now?")
run("Specific road question", "Can I drive through a flooded road?")
run("Specific water question", "Is tap water safe after a flood?")
run("Cause question", "Why do floods happen?")
run("Preparedness question", "What should I put in a flood emergency kit?")
run("Home question", "How can I protect my house before flooding?")
run("Off-topic", "Who is Taylor Swift?")
run("Myanmar", "ရေမြုပ်နေတဲ့လမ်းကို ကားနဲ့ ဖြတ်လို့ရလား")
run("Japanese", "洪水のあと、水道水を飲んでも大丈夫ですか？")

history = [
    {"role": "user", "content": "There is flooding near my house. What should I do?"},
    {"role": "assistant", "content": "Move to a safer place and avoid floodwater."},
]
run("Contextual follow-up", "What about my car?", history=history)
run("Contextual follow-up 2", "Can I go back home now?", history=history)
