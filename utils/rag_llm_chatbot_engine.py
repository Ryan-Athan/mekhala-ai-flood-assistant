from __future__ import annotations
from functools import lru_cache
from pathlib import Path
from typing import Any

from utils.flood_knowledge_base import get_answer
from utils.flood_rag_retriever import retrieve_flood_knowledge
from utils.mekhala_guardrails import get_mekhala_guardrail_response
from utils.translation_service import detect_language, same_language_fallback, translate_from_english, translate_to_english

PROJECT_ROOT=Path(__file__).resolve().parents[1]
MODELS_DIR=PROJECT_ROOT/"models"
INTENT_MODEL_PATH=MODELS_DIR/"flood_disaster_intent_classifier.pkl"

INTENT_MAP={"flood_event":"during_flood","storm_weather":"warning_signs","weather_warning":"warning_signs","water_supply":"safe_water","food_supply":"emergency_kit","shelter_evacuation":"evacuation","medical_help":"medical_help","search_and_rescue":"during_flood","road_transport":"road_safety","infrastructure_damage":"electricity_safety","security_services":"general","general_aid_request":"during_flood"}

HEURISTICS=[
("emergency_kit",["emergency kit","go bag","pack","supplies"]),
("evacuation",["evacuate","evacuation","shelter","higher ground"]),
("road_safety",["road","drive","car","vehicle","bridge","route"]),
("electricity_safety",["electric","electricity","power line","socket","switch","wire"]),
("safe_water",["safe water","drinking water","boil water","contaminated water"]),
("medical_help",["medical","injury","wound","infection","first aid","drowning"]),
("cleanup",["cleanup","clean up","after flood","return home","mold","sewage"]),
("home_protection",["protect my home","protect house","sandbag","door barrier","drain"]),
("warning_signs",["warning","sign","water level","heavy rain","forecast","alert"]),
("causes",["cause","why flood","causes flood","reason for flood"]),
("during_flood",["during flood","what should i do","flood now","flooding now","rising water"]),
]

def _clean(text): return " ".join((text or "").strip().split())

@lru_cache(maxsize=1)
def _load_intent_model():
    if not INTENT_MODEL_PATH.exists(): return None
    try:
        import joblib
        return joblib.load(INTENT_MODEL_PATH)
    except Exception:
        return None

def _predict_saved_intent(text):
    model=_load_intent_model()
    if model is None: return None
    try:
        if hasattr(model,"predict"):
            out=model.predict([text])
            if len(out): return str(out[0])
        if isinstance(model,dict):
            pipeline=model.get("pipeline")
            if hasattr(pipeline,"predict"): return str(pipeline.predict([text])[0])
            vectorizer=model.get("vectorizer"); classifier=model.get("classifier") or model.get("model")
            if vectorizer is not None and classifier is not None:
                return str(classifier.predict(vectorizer.transform([text]))[0])
    except Exception:
        return None
    return None

def _heuristic_intent(text):
    lowered=_clean(text).lower()
    for intent,terms in HEURISTICS:
        if any(term in lowered for term in terms): return intent
    return "general"

def _resolve_intent(text_en):
    raw=_predict_saved_intent(text_en)
    allowed={"during_flood","warning_signs","home_protection","evacuation","emergency_kit","road_safety","electricity_safety","safe_water","cleanup","medical_help","causes","general"}
    if raw:
        normalized=INTENT_MAP.get(raw,raw)
        if normalized in allowed: return normalized,f"saved_intent_model:{raw}"
    return _heuristic_intent(text_en),"heuristic_intent"

def _build_english_answer(intent,query_en):
    base=get_answer(intent)
    retrieved=retrieve_flood_knowledge(query_en,top_k=3)
    if retrieved and retrieved[0].get("score",0)>=0.08:
        snippet=_clean(str(retrieved[0].get("text","")))
        answer=f"{base}\n\nRelevant knowledge-base note: {snippet}" if 40<=len(snippet)<=420 else base
    else:
        answer=base
    answer += "\n\nUse current local authority warnings for real-time decisions."
    return answer,retrieved

def _localize_answer(answer_en,language):
    if language=="en": return answer_en,"english"
    translated=translate_from_english(answer_en,language)
    if translated: return translated,"translated"
    offline=same_language_fallback(language)
    if offline: return offline,"offline_same_language_fallback"
    return answer_en,"english_translation_unavailable"

def get_flood_assistant_response(user_message: str, history: list[dict[str,Any]]|None=None, **_:Any):
    text=_clean(user_message)
    language=detect_language(text)
    guard=get_mekhala_guardrail_response(text)
    if guard is not None: return guard
    text_en=translate_to_english(text,language)
    intent,intent_source=_resolve_intent(text_en)
    answer_en,retrieved=_build_english_answer(intent,text_en)
    answer,localization=_localize_answer(answer_en,language)
    return {"response":answer,"language":language,"source":"mekhala_rag_engine","intent":intent,"intent_source":intent_source,"localization":localization,"retrieved_count":len(retrieved),"retrieved_sources":[{"source":x.get("source","knowledge"),"score":x.get("score",0)} for x in retrieved]}
