from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.rag_llm_chatbot_engine import get_flood_assistant_response

CASES = [
    ("Myanmar action", "ရေကြီးချိန် ဘာလုပ်သင့်လဲ?"),
    ("Myanmar cause", "ရေကြီးတာ ဘာကြောင့်လဲ?"),
    ("Myanmar road", "ရေမြုပ်နေတဲ့လမ်းကို ကားနဲ့ ဖြတ်လို့ရလား?"),
    ("Myanmar electricity", "မီတာဘောက်စ် ရေစိုနေတယ် ဘာလုပ်ရမလဲ?"),
    ("Myanmar safe water", "ရေကြီးပြီးနောက် ရေသောက်လို့ရလား?"),
    ("English cause", "Why do floods happen?"),
    ("English road", "Can I drive through a flooded road?"),
    ("English ambiguous", "The house was flooded. What about the electrical things inside?"),
    ("Japanese cause", "洪水はなぜ起こるのですか？"),
    ("Japanese water", "洪水のあと、水道水を飲んでも大丈夫ですか？"),
    ("Off topic", "Who is Taylor Swift?"),
]

for label, question in CASES:
    result = get_flood_assistant_response(question, history=[])
    print("\n" + "=" * 72)
    print(label)
    print("Q:", question)
    print("intent:", result.get("intent"))
    print("source:", result.get("source"))
    print("needs_clarification:", result.get("needs_clarification"))
    print("intent_margin:", result.get("intent_margin"))
    print("A:", result.get("response"))

# Follow-up context test
history = [
    {"role": "user", "content": "There is flooding around my house."},
    {"role": "assistant", "content": "Move to a safe place and avoid floodwater."},
]
result = get_flood_assistant_response("What about my car?", history=history)
print("\n" + "=" * 72)
print("Context follow-up")
print("Q: What about my car?")
print("A:", result.get("response"))
