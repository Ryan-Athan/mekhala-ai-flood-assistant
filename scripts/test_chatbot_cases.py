from __future__ import annotations

import sys
from pathlib import Path

# Make project root importable when this file is run directly:
# python scripts/test_chatbot_cases.py
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.rag_llm_chatbot_engine import get_flood_assistant_response


CASES = [
    ("English flood", "What should I do during a flood?"),
    ("English off-topic", "Who is Taylor Swift?"),
    ("Myanmar flood", "ရေကြီးရင် ဘာလုပ်သင့်လဲ"),
    ("Myanmar off-topic", "Python ဆိုတာဘာလဲ"),
    ("Japanese flood", "洪水が発生した場合、どうすればよいですか？"),
    ("Japanese off-topic", "日本の首都はどこですか？"),
    ("Chinese flood", "发生洪水时应该怎么办？"),
    ("Korean flood", "홍수가 발생하면 어떻게 해야 하나요?"),
    ("Identity", "What is your name?"),
]

print("Mekhala Chatbot Smoke Test")
print("=" * 70)

for label, question in CASES:
    result = get_flood_assistant_response(question, history=[])

    print(f"\n[{label}]")
    print("Q:", question)
    print("language:", result.get("language"))
    print("source:", result.get("source"))
    print("intent:", result.get("intent"))
    print("localization:", result.get("localization"))
    print("A:", result.get("response"))
