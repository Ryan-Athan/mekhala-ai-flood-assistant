from __future__ import annotations

import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))

from utils.translation_service import detect_language
from utils.multilingual_intent_router import route_intent
from utils.chatbot_localization import clarification_response, offline_intent_response

CASES=[
("en","What should I do during a flood?","during_flood"),
("my","ရေကြီးချိန် ဘာလုပ်သင့်လဲ?","during_flood"),
("th","น้ำท่วมแล้วควรทำอย่างไร?","during_flood"),
("zh","遇到洪水时该怎么办？","during_flood"),
("hi","बाढ़ के दौरान क्या करना चाहिए?","during_flood"),
("bn","বন্যার সময় কী করা উচিত?","during_flood"),
("id","Apa yang harus dilakukan saat banjir?","during_flood"),
("vi","Khi có lũ thì phải làm gì?","during_flood"),
("ja","洪水が起きたらどうすればいいですか？","during_flood"),
("ko","홍수가 나면 어떻게 해야 하나요?","during_flood"),
("fr","Que faire pendant une inondation ?","during_flood"),
("es","¿Qué hacer durante una inundación?","during_flood"),
("ar","ماذا أفعل أثناء الفيضان؟","during_flood"),
("de","Was soll ich bei Hochwasser tun?","during_flood"),
("ms","Apa perlu buat semasa banjir?","during_flood"),

("en","Why do floods happen?","causes"),
("my","ရေကြီးတာ ဘာကြောင့်လဲ?","causes"),
("th","ทำไมน้ำท่วมถึงเกิดขึ้น?","causes"),
("zh","洪水为什么会发生？","causes"),
("hi","बाढ़ क्यों आती है?","causes"),
("bn","বন্যা কেন হয়?","causes"),
("id","Mengapa banjir terjadi?","causes"),
("vi","Tại sao có lũ?","causes"),
("ja","洪水はなぜ起こるのですか？","causes"),
("ko","홍수는 왜 발생하나요?","causes"),
("fr","Pourquoi les inondations se produisent-elles ?","causes"),
("es","¿Por qué ocurren las inundaciones?","causes"),
("ar","لماذا تحدث الفيضانات؟","causes"),
("de","Warum entsteht Hochwasser?","causes"),
("ms","Mengapa banjir berlaku?","causes"),
]

ROAD_CASES=[
("en","Can I drive through a flooded road?","road_safety"),
("my","ရေမြုပ်လမ်းကို ကားနဲ့ ဖြတ်လို့ရလား?","road_safety"),
("th","ขับรถผ่านถนนน้ำท่วมได้ไหม?","road_safety"),
("zh","可以开车通过积水道路吗？","road_safety"),
("hi","क्या मैं बाढ़ वाली सड़क पर गाड़ी चला सकता हूँ?","road_safety"),
("bn","বন্যার পানিতে ডুবে থাকা রাস্তা দিয়ে গাড়ি চালানো কি নিরাপদ?","road_safety"),
("id","Bolehkah saya mengemudi melewati jalan yang tergenang banjir?","road_safety"),
("vi","Tôi có thể lái xe qua đường ngập không?","road_safety"),
("ja","冠水した道路を車で通ってもいいですか？","road_safety"),
("ko","침수된 도로를 차로 지나가도 되나요?","road_safety"),
("fr","Puis-je conduire sur une route inondée ?","road_safety"),
("es","¿Puedo conducir por una carretera inundada?","road_safety"),
("ar","هل يمكنني القيادة عبر طريق مغمور بالفيضان؟","road_safety"),
("de","Darf ich mit dem Auto durch eine überflutete Straße fahren?","road_safety"),
("ms","Bolehkah saya memandu melalui jalan yang ditenggelami air banjir?","road_safety"),
]
CASES.extend(ROAD_CASES)

passed=0
for expected_lang,q,expected_intent in CASES:
    detected=detect_language(q)
    result=route_intent(q,history=[])
    intent=result.get("intent")
    ok=(detected==expected_lang and intent==expected_intent)
    passed+=int(ok)
    print(f"{'PASS' if ok else 'FAIL'} | lang={detected} expected={expected_lang} | intent={intent} expected={expected_intent} | {q}")

print()
print(f"TOTAL: {passed}/{len(CASES)}")

print("\nChinese clarification:")
print(clarification_response("zh",["medical_help","causes"]))

print("\nChinese offline answer:")
print(offline_intent_response("zh","during_flood",""))
