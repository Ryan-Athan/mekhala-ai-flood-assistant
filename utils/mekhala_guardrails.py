from __future__ import annotations
import re
from typing import Any
from utils.translation_service import NAME_RESPONSES, SCOPE_RESPONSES, detect_language

FLOOD_TERMS = {
    "en": ["flood","flooding","flooded","flash flood","heavy rain","rainfall","water level","river","overflow","storm","monsoon","cyclone","typhoon","evacuate","evacuation","emergency kit","safe water","road safety","electricity","power line","drainage","dam","levee","sandbag","cleanup","sewage","mudslide","shelter"],
    "my": ["ရေကြီး","ရေမြုပ်","ရေလွှမ်း","မိုးကြီး","မိုးရွာ","မုန်တိုင်း","ဘေးလွတ်ရာ","ရွှေ့ပြောင်း","အရေးပေါ်","ရေသန့်","လျှပ်စစ်","လမ်း","မြစ်ရေ","ရေတက်","ရေကျ","ကယ်ဆယ်"],
    "th": ["น้ำท่วม","ฝนตกหนัก","พายุ","ระดับน้ำ","อพยพ","ฉุกเฉิน","แม่น้ำ","เตือนภัย"],
    "ja": ["洪水","浸水","大雨","避難","台風","河川","氾濫","警報","水害","非常用"],
    "zh": ["洪水","水灾","暴雨","撤离","疏散","预警","积水","河水","应急"],
    "ko": ["홍수","침수","폭우","대피","태풍","경보","비상","하천"],
    "hi": ["बाढ़","बारिश","निकासी","चेतावनी","आपातकाल","नदी","जलभराव"],
    "bn": ["বন্যা","ভারী বৃষ্টি","সরিয়ে","সতর্কতা","জরুরি","নদী","পানি"],
    "id": ["banjir","hujan lebat","evakuasi","peringatan","darurat","sungai","genangan"],
    "vi": ["lũ","lụt","ngập","mưa lớn","sơ tán","cảnh báo","khẩn cấp","sông"],
    "fr": ["inondation","crue","pluie","évacuation","alerte","urgence","rivière"],
    "es": ["inundación","inundacion","lluvia","evacuación","evacuacion","alerta","emergencia","río","rio"],
    "ar": ["فيضان","فيضانات","أمطار","إخلاء","تحذير","طوارئ","نهر"],
    "de": ["hochwasser","überschwemmung","ueberschwemmung","starkregen","evakuierung","warnung","notfall","fluss"],
    "ms": ["banjir","hujan lebat","pemindahan","amaran","kecemasan","sungai","air naik"],
}
NAME_PATTERNS = [r"\bwhat\s+is\s+your\s+name\b",r"\bwhat's\s+your\s+name\b",r"\bwho\s+are\s+you\b",r"\byour\s+name\b"]
NAME_TERMS = ["နာမည်","မင်းကဘယ်သူ","သင်ကဘယ်သူ","ชื่ออะไร","คุณคือใคร","名前","お名前","あなたは誰","你是谁","名字","이름","누구","اسمك","من أنت"]

def _normalize(text: str) -> str:
    return " ".join((text or "").lower().replace("_"," ").replace("-"," ").split())

def is_name_question(text: str) -> bool:
    normalized = _normalize(text)
    return any(re.search(p, normalized) for p in NAME_PATTERNS) or any(term in (text or "") for term in NAME_TERMS)

def is_flood_related(text: str, language: str | None = None) -> bool:
    value = text or ""
    normalized = _normalize(value)
    language = language or detect_language(value)
    candidates = list(FLOOD_TERMS.get(language, [])) + FLOOD_TERMS["en"]
    return any(term.lower() in normalized or term in value for term in candidates)

def get_mekhala_guardrail_response(user_message: str) -> dict[str, Any] | None:
    text = (user_message or "").strip()
    language = detect_language(text)
    if not text:
        return {"response": SCOPE_RESPONSES.get(language,SCOPE_RESPONSES["en"]), "language": language, "source": "mekhala_guardrail_empty"}
    if is_name_question(text):
        return {"response": NAME_RESPONSES.get(language,NAME_RESPONSES["en"]), "language": language, "source": "mekhala_guardrail_name"}
    if not is_flood_related(text, language):
        return {"response": SCOPE_RESPONSES.get(language,SCOPE_RESPONSES["en"]), "language": language, "source": "mekhala_guardrail_scope"}
    return None
