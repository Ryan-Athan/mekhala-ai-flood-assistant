from __future__ import annotations
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from utils.translation_service import detect_language
from utils.multilingual_intent_router import route_intent
from utils.chatbot_localization import clarification_response
CASES=[('de', 'Was sollte man im Falle einer Überschwemmung tun?', 'during_flood'), ('de', 'Was soll ich bei Hochwasser tun?', 'during_flood'), ('de', 'Was muss man im Falle einer Überschwemmung tun?', 'during_flood'), ('es', '¿Qué debe hacer en caso de inundación?', 'during_flood'), ('es', '¿Qué debería hacer durante una inundación?', 'during_flood'), ('es', '¿Qué hacer en una inundación?', 'during_flood'), ('fr', "Que doit-on faire en cas d'inondation ?", 'during_flood'), ('zh', '遇到洪水时该怎么办？', 'during_flood'), ('ja', '洪水が起きたらどうすればいいですか？', 'during_flood'), ('ko', '홍수가 나면 어떻게 해야 하나요?', 'during_flood'), ('th', 'เกิดน้ำท่วมแล้วควรทำอย่างไร?', 'during_flood'), ('hi', 'बाढ़ के समय क्या करना चाहिए?', 'during_flood'), ('bn', 'বন্যার সময় কী করা উচিত?', 'during_flood'), ('id', 'Apa yang harus dilakukan saat banjir?', 'during_flood'), ('vi', 'Khi có lũ thì phải làm gì?', 'during_flood'), ('ar', 'ماذا يجب أن أفعل أثناء الفيضان؟', 'during_flood'), ('ms', 'Apa yang perlu dilakukan semasa banjir?', 'during_flood'), ('my', 'ရေကြီးချိန်မှာ ဘာလုပ်သင့်လဲ?', 'during_flood'), ('en', 'What should a person do in case of a flood?', 'during_flood')]
passed=0
for expected_lang,q,expected_intent in CASES:
    detected=detect_language(q); r=route_intent(q,history=[]); intent=r.get("intent")
    ok=(detected==expected_lang and intent==expected_intent); passed+=int(ok)
    print(f"{'PASS' if ok else 'FAIL'} | lang={detected} expected={expected_lang} | intent={intent} expected={expected_intent} | {q}")
print(f"TOTAL: {passed}/{len(CASES)}")
print("Clarification formatting:",clarification_response("de",["medical_help","cleanup"]))
