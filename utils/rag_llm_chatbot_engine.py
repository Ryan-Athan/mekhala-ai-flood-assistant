from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from utils.flood_rag_retriever import retrieve_flood_knowledge
from utils.mekhala_guardrails import get_mekhala_guardrail_response
from utils.chatbot_intent_resolver import resolve_chatbot_intent
from utils.chatbot_localization import clarification_response, offline_intent_response
from utils.multilingual_intent_router import route_intent
from utils.translation_service import (
    detect_language,
    same_language_fallback,
    translate_from_english,
    translate_to_english,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = PROJECT_ROOT / "models"
OLD_INTENT_MODEL_PATH = MODELS_DIR / "flood_disaster_intent_classifier.pkl"

OLD_INTENT_MAP = {
    "flood_event": "during_flood",
    "storm_weather": "warning_signs",
    "weather_warning": "warning_signs",
    "water_supply": "safe_water",
    "food_supply": "emergency_kit",
    "shelter_evacuation": "evacuation",
    "medical_help": "medical_help",
    "search_and_rescue": "during_flood",
    "road_transport": "road_safety",
    "infrastructure_damage": "electricity_safety",
    "security_services": "general",
    "general_aid_request": "during_flood",
}

VALID_INTENTS = {
    "during_flood", "causes", "road_safety", "electricity_safety",
    "safe_water", "evacuation", "emergency_kit", "medical_help",
    "cleanup", "home_protection", "warning_signs", "general",
}

INTENT_LABELS = {
    "en": {
        "during_flood": "what to do during active flooding",
        "causes": "why flooding happens",
        "road_safety": "road or driving safety",
        "electricity_safety": "electricity safety",
        "safe_water": "safe drinking or household water",
        "evacuation": "when or how to evacuate",
        "emergency_kit": "what to pack in an emergency kit",
        "medical_help": "injury or medical help",
        "cleanup": "returning home or cleanup after flooding",
        "home_protection": "protecting your home before flooding",
        "warning_signs": "flood warning signs",
    },
    "my": {
        "during_flood": "ရေကြီးနေချိန် ဘာလုပ်ရမလဲဆိုတာ",
        "causes": "ရေကြီးရတဲ့အကြောင်းရင်း",
        "road_safety": "လမ်း/ကား ဘေးကင်းရေး",
        "electricity_safety": "လျှပ်စစ်ဘေးကင်းရေး",
        "safe_water": "သောက်ရေ/အသုံးပြုရေ ဘေးကင်းရေး",
        "evacuation": "ဘေးလွတ်ရာရွှေ့ပြောင်းမှု",
        "emergency_kit": "အရေးပေါ်အိတ်ထဲ ဘာထည့်ရမလဲဆိုတာ",
        "medical_help": "ဒဏ်ရာ/ဆေးဘက်ဆိုင်ရာအကူအညီ",
        "cleanup": "ရေကျပြီးနောက် အိမ်ပြန်ဝင်ခြင်း/သန့်ရှင်းရေး",
        "home_protection": "ရေမကြီးခင် အိမ်ကာကွယ်ရေး",
        "warning_signs": "ရေကြီးသတိပေးလက္ခဏာ",
    },
    "ja": {
        "during_flood": "洪水が起きているときの行動",
        "causes": "洪水が起こる原因",
        "road_safety": "道路・運転の安全",
        "electricity_safety": "電気の安全",
        "safe_water": "飲み水・生活用水の安全",
        "evacuation": "避難のタイミングや方法",
        "emergency_kit": "非常用バッグに入れる物",
        "medical_help": "けが・医療対応",
        "cleanup": "洪水後の帰宅・清掃",
        "home_protection": "洪水前の家の対策",
        "warning_signs": "洪水の警告サイン",
    },
}

OFFLINE_MY = {
    "during_flood": "ရေကြီးနေပြီဆိုရင် အရင်ဆုံး ကိုယ့်ကိုယ်ကို ဘေးကင်းတဲ့နေရာရောက်အောင်လုပ်ပါ။ ရေမြုပ်လမ်းနဲ့ ရေစီးသန်တဲ့နေရာကို မဖြတ်ပါနဲ့။ ရေတက်မြန်နေရင် မြင့်တဲ့နေရာ ဒါမှမဟုတ် သတ်မှတ်ထားတဲ့ ဘေးလွတ်ရာကို စောစောရွှေ့ပါ။",
    "causes": "ရေကြီးတာက ဝင်လာတဲ့ရေပမာဏကို မြေ၊ drainage ဒါမှမဟုတ် မြစ်တွေက အချိန်မီမထုတ်နိုင်တဲ့အခါ ဖြစ်တတ်ပါတယ်။ Heavy rainfall, river overflow, poor drainage, low-lying terrain, storm surge နဲ့ dam/levee problem တွေက အဓိကအကြောင်းရင်းတွေပါ။",
    "road_safety": "ရေမြုပ်နေတဲ့လမ်းကို ကားနဲ့ မဖြတ်တာအကောင်းဆုံးပါ။ ရေက မနက်ရှိုင်းသလိုမြင်ရပေမယ့် လမ်းပျက်နေမှုနဲ့ ရေစီးအားကို မမြင်နိုင်ပါဘူး။ လမ်းပိတ်ထားရင် လှည့်ပြန်ပြီး တခြားလမ်းကိုရွေးပါ။",
    "electricity_safety": "ရေက လျှပ်စစ်ပစ္စည်း၊ socket၊ fuse box ဒါမှမဟုတ် မီးကြိုးနားရောက်နေပြီဆိုရင် မထိပါနဲ့။ ရေထဲရပ်နေရင်း switch မဖွင့်/မပိတ်ပါနဲ့။ ပြတ်ကျနေတဲ့ မီးကြိုးတွေကနေ ဝေးဝေးနေပါ။",
    "safe_water": "ရေကြီးပြီးနောက် ရေကို သန့်တယ်လို့ မယူဆပါနဲ့။ bottled water ဒါမှမဟုတ် အာဏာပိုင်တွေ safe လို့အတည်ပြုထားတဲ့ရေကို သောက်ခြင်း၊ ဟင်းချက်ခြင်းနဲ့ သွားတိုက်ခြင်းအတွက် သုံးပါ။",
    "evacuation": "အာဏာပိုင်တွေ evacuation ပြောထားရင် ဒါမှမဟုတ် ရေတက်မြန်နေရင် မစောင့်ဘဲ စောစောထွက်တာ ပိုဘေးကင်းပါတယ်။ Official route ကိုသုံးပြီး ရေမြုပ်လမ်းနဲ့ underpass တွေကိုရှောင်ပါ။",
    "emergency_kit": "အရေးပေါ်အိတ်မှာ သောက်ရေ၊ ready-to-eat food၊ မဖြစ်မနေသောက်ရတဲ့ဆေး၊ first-aid kit၊ ID copy၊ flashlight၊ battery/power bank နဲ့ hygiene items တွေထည့်ထားပါ။",
    "medical_help": "အပြင်းအထန်ဒဏ်ရာ၊ အသက်ရှူခက်ခြင်း၊ လျှပ်စစ်ထိခိုက်မှု၊ သွေးထွက်များခြင်း၊ ရေနစ်မိခြင်း ဒါမှမဟုတ် ညစ်ပတ်တဲ့ရေထိထားတဲ့အနာရှိရင် ဆေးဘက်ဆိုင်ရာအကူအညီယူပါ။",
    "cleanup": "ရေကျပြီးနောက် အာဏာပိုင်တွေ safe လို့ပြောမှ အိမ်ပြန်ဝင်ပါ။ sewage၊ ညစ်ပတ်တဲ့ရေ၊ ချွန်ထက်တဲ့ debris နဲ့ ရေစိုနေတဲ့ လျှပ်စစ်ပစ္စည်းတွေကို သတိထားပါ။",
    "home_protection": "ရေမတက်ခင် အရေးကြီးစာရွက်စာတမ်း၊ ဆေး၊ electronics နဲ့တန်ဖိုးရှိပစ္စည်းတွေကို အမြင့်နေရာတင်ထားပါ။ Drain/gutter ကို ဘေးကင်းရင်ရှင်းပြီး barrier သုံးရင် evacuation route မပိတ်ပါစေနဲ့။",
    "warning_signs": "ရေတက်မြန်လာတာ၊ drain overflow ဖြစ်တာ၊ မြစ်/ချောင်းရေ မြန်မြန်တက်လာတာ၊ လမ်းနိမ့်ပိုင်းမှာရေဝင်လာတာနဲ့ official heavy-rain / flash-flood warning တွေကို အထူးသတိထားပါ။",
    "general": "ရေကြီးမှုနဲ့သက်ဆိုင်တဲ့အခြေအနေကို နည်းနည်းအသေးစိတ်ပြောပါ။ မေးတာနဲ့ကိုက်ညီအောင် တိတိကျကျ ဖြေပေးမယ်။",
}

OFFLINE_JA = {
    "during_flood": "洪水が起きているなら、まず安全な場所へ移動することを優先してください。冠水した道路や流れの速い水を歩いたり車で通ったりせず、必要なら早めに高い場所や指定避難所へ移動してください。",
    "causes": "洪水は、降った水や流れ込む水の量が、地面・排水設備・河川が処理できる量を上回ると起こります。大雨、河川の氾濫、排水不良、低地などが主な原因です。",
    "road_safety": "冠水した道路は、浅く見えても車や徒歩で通らない方が安全です。水の下の道路損傷や流れの強さは見えません。別の安全なルートを選んでください。",
    "electricity_safety": "水がコンセント、分電盤、電気機器の近くまで来ている場合は触らないでください。水の中に立ったままスイッチを操作せず、切れた電線から離れてください。",
    "safe_water": "洪水後の水は、見た目がきれいでも安全とは限りません。飲用や調理にはボトル水や安全が確認された水を使い、水道水は地域の指示に従ってください。",
    "evacuation": "避難指示が出た場合や水位が急に上がっている場合は、待ちすぎず早めに避難してください。公式ルートを使い、冠水した道路や地下道は避けてください。",
    "emergency_kit": "非常用バッグには、飲料水、食料、必要な薬、救急用品、身分証のコピー、ライト、電池やモバイルバッテリー、衛生用品を入れてください。",
    "medical_help": "重いけが、呼吸困難、感電、大量出血、溺水の疑い、または汚れた洪水の水に触れた深い傷がある場合は医療を受けてください。",
    "cleanup": "洪水後は、当局が安全と確認してから戻ってください。汚染水、下水、鋭いがれき、濡れた電気設備に注意して清掃してください。",
    "home_protection": "水が来る前に、重要書類、薬、電子機器、貴重品を高い場所へ移してください。土のうやバリアを使う場合は避難経路をふさがないようにしてください。",
    "warning_signs": "水位の急上昇、排水口のあふれ、河川や小川の急な変化、低い道路への浸水、公式の大雨・洪水警報は重要な警告サインです。",
    "general": "洪水に関する状況をもう少し具体的に教えてください。質問に合わせてできるだけ直接答えます。",
}


@lru_cache(maxsize=1)
def _load_old_intent_model():
    if not OLD_INTENT_MODEL_PATH.exists():
        return None
    try:
        import joblib
        return joblib.load(OLD_INTENT_MODEL_PATH)
    except Exception:
        return None


def _old_model_intent(text_en: str) -> str | None:
    model = _load_old_intent_model()
    if model is None:
        return None
    try:
        if hasattr(model, "predict"):
            raw = str(model.predict([text_en])[0])
            mapped = OLD_INTENT_MAP.get(raw, raw)
            return mapped if mapped in VALID_INTENTS else None
    except Exception:
        return None
    return None


def _intent_name(language: str, intent: str) -> str:
    return INTENT_LABELS.get(language, INTENT_LABELS["en"]).get(
        intent, INTENT_LABELS["en"].get(intent, intent.replace("_", " "))
    )


def _clarification_response(language: str, candidates: list[str]) -> str:
    return clarification_response(language, candidates)


def _best_retrieved_sentence(query: str, retrieved: list[dict[str, Any]]) -> str:
    if not retrieved:
        return ""
    query_tokens = set(re.findall(r"[a-z0-9]+", query.lower()))
    best_sentence = ""
    best_score = 0
    for item in retrieved[:3]:
        text = str(item.get("text", "") or "")
        for sentence in re.split(r"(?<=[.!?])\s+", text):
            sentence = " ".join(sentence.split())
            if not 35 <= len(sentence) <= 220:
                continue
            tokens = set(re.findall(r"[a-z0-9]+", sentence.lower()))
            overlap = len(query_tokens & tokens)
            if overlap > best_score:
                best_score = overlap
                best_sentence = sentence
    return best_sentence if best_score >= 2 else ""


def _english_answer(query: str, intent: str, retrieved: list[dict[str, Any]]) -> str:
    q = query.lower()

    answers = {
        "during_flood": (
            "If flooding is happening now, focus first on getting yourself to a safe place. "
            "Don’t walk, swim, or drive through floodwater or fast-moving water.\n\n"
            "Follow official warnings and move to higher ground or a designated shelter if evacuation is advised."
        ),
        "causes": (
            "Floods happen when more water arrives than the ground, drains, rivers, or local infrastructure can carry away. "
            "Common causes include heavy rainfall, river overflow, poor drainage, low-lying terrain, storm surge, and dam or levee problems."
        ),
        "road_safety": (
            "Don’t drive or walk through floodwater, even if it looks shallow. "
            "You can’t see washed-out road surfaces, open drains, or strong currents under the water.\n\n"
            "Turn around and use another route."
        ),
        "electricity_safety": (
            "If water is near electrical equipment, don’t touch it. "
            "Stay away from wet plugs, outlets, appliances, electrical panels, and fallen power lines.\n\n"
            "Don’t operate switches while standing in water."
        ),
        "safe_water": (
            "Don’t assume household water is safe after flooding. "
            "For drinking, cooking, baby formula, and brushing teeth, use bottled water or water that local authorities have confirmed is safe.\n\n"
            "Follow local boil-water or treatment instructions if contamination is possible."
        ),
        "evacuation": (
            "If authorities tell you to evacuate, water is rising quickly, or your safe route may soon close, leave early rather than waiting.\n\n"
            "Use official evacuation routes and avoid flooded roads, bridges, and underpasses."
        ),
        "emergency_kit": (
            "Keep the essentials ready before you need to leave: drinking water, ready-to-eat food, essential medicines, first-aid supplies, "
            "ID/documents, a flashlight, batteries or a power bank, and hygiene items.\n\n"
            "Store important items in waterproof bags if possible."
        ),
        "medical_help": (
            "For breathing problems after being underwater, electrical injury, severe bleeding, serious wounds, or possible drowning, get medical help promptly.\n\n"
            "If a wound touched dirty floodwater, clean it with safe water and watch for infection."
        ),
        "cleanup": (
            "Only return when the area is considered safe. Before reusing appliances or electrical systems, make sure they have been checked and are dry/safe.\n\n"
            "Use protective clothing when cleaning mud, sewage, contaminated water, or sharp debris."
        ),
        "home_protection": (
            "Before water arrives, move important documents, medicines, electronics, and valuables to a higher place. "
            "Clear drains/gutters if it is safe, and use barriers or sandbags without blocking your evacuation route."
        ),
        "warning_signs": (
            "Important warning signs include rapidly rising water, overflowing or backing-up drains, fast-changing river or creek levels, "
            "and water starting to enter low roads or buildings.\n\n"
            "Pay close attention to official heavy-rain, flash-flood, river-level, and evacuation alerts."
        ),
        "general": (
            "Tell me a little more about what is happening—for example whether you are asking about rising water, evacuation, a road, electricity, drinking water, or returning home—and I’ll answer that specific situation."
        ),
    }

    answer = answers.get(intent, answers["general"])

    if intent == "road_safety" and any(x in q for x in ["can i", "should i", "safe"]):
        answer = "No—if the road or path is covered by floodwater, I would not recommend crossing it.\n\n" + answer

    if intent == "electricity_safety" and any(x in q for x in ["touch", "unplug", "switch"]):
        answer = "No—don’t touch or unplug wet electrical equipment while water is present.\n\n" + answer

    if intent == "safe_water" and any(x in q for x in ["can i", "is it safe", "use"]):
        answer = "Not unless the water supply has been confirmed safe.\n\n" + answer

    extra = _best_retrieved_sentence(query, retrieved)
    if extra and extra.lower() not in answer.lower():
        answer += f"\n\nOne more useful point: {extra}"

    return answer


def _localize_answer(answer_en: str, language: str, intent: str) -> tuple[str, str]:
    if language == "en":
        return answer_en, "english"

    translated = translate_from_english(answer_en, language)
    if translated:
        return translated, "translated"

    generic = same_language_fallback(language)
    offline = offline_intent_response(language, intent, generic)
    if offline:
        return offline, "offline_same_language_fallback"

    return answer_en, "english_translation_unavailable"


def _fallback_intent(
    original_text: str,
    text_en: str,
    history: list[dict[str, Any]] | None,
) -> tuple[str, str]:
    routed = route_intent(original_text, history=history)
    if routed.get("intent") not in {None, "off_topic"}:
        return str(routed["intent"]), str(routed.get("source", "native_router"))

    old = _old_model_intent(text_en)
    if old:
        return old, "legacy_intent_model"

    return "general", "general_fallback"


def get_flood_assistant_response(
    user_message: str,
    history: list[dict[str, Any]] | None = None,
    **_: Any,
) -> dict[str, Any]:
    text = " ".join((user_message or "").strip().split())
    language = detect_language(text)

    guard = get_mekhala_guardrail_response(text, history=history)
    if guard is not None:
        return guard

    resolution = resolve_chatbot_intent(text, history=history)
    margin = float(resolution.get("margin", 0.0) or 0.0)

    if resolution.get("needs_clarification"):
        ranked = [
            str(x)
            for x in resolution.get("ranked_intents", [])
            if str(x) != "off_topic"
        ]
        response = _clarification_response(language, ranked[:2])
        return {
            "response": response,
            "language": language,
            "source": "mekhala_intent_clarification",
            "intent": None,
            "needs_clarification": True,
            "intent_margin": round(margin, 4),
            "intent_candidates": ranked[:3],
        }

    intent = str(resolution.get("intent") or "general")
    intent_source = str(resolution.get("source") or "intent_resolver")

    text_en = translate_to_english(text, language)
    retrieved = retrieve_flood_knowledge(text_en, top_k=3)
    answer_en = _english_answer(text_en, intent, retrieved)
    answer, localization = _localize_answer(answer_en, language, intent)

    return {
        "response": answer,
        "language": language,
        "source": "mekhala_rag_engine",
        "intent": intent,
        "intent_source": intent_source,
        "intent_margin": round(float(margin), 4),
        "needs_clarification": False,
        "localization": localization,
        "retrieved_count": len(retrieved),
        "retrieved_sources": [
            {"source": item.get("source", "knowledge"), "score": item.get("score", 0)}
            for item in retrieved
        ],
    }
