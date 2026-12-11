from __future__ import annotations
from typing import Any

from utils.multilingual_intent_model_service import DEFAULT_MARGIN_THRESHOLD, predict_multilingual_intent
from utils.multilingual_intent_router import route_intent
from utils.translation_service import detect_language, translate_to_english

HIGH_PRECISION_RULE_INTENTS={
    "during_flood","causes","road_safety","electricity_safety","safe_water",
    "evacuation","emergency_kit","medical_help","cleanup","home_protection","warning_signs",
}

def _ranked(model_result: dict[str,Any]) -> list[str]:
    return [str(x.get("intent")) for x in model_result.get("ranked_intents",[]) if x.get("intent")]

def resolve_chatbot_intent(
    text: str,
    history: list[dict[str,Any]]|None=None,
    margin_threshold: float=DEFAULT_MARGIN_THRESHOLD,
) -> dict[str,Any]:
    history=history or []
    language=detect_language(text)

    # 1. Native router now understands all 15 supported languages.
    native=route_intent(text,history=history)
    ni=str(native.get("intent") or "")
    nc=float(native.get("confidence",0.0) or 0.0)

    if ni in HIGH_PRECISION_RULE_INTENTS and nc>=0.88:
        return {
            "intent":ni,"needs_clarification":False,
            "source":"native_15_language_router","margin":1.0,
            "ranked_intents":[ni],"model_result":{},"rule_result":native,
        }

    # 2. For model/rule fallback, pivot non-English questions to English.
    pivot=text
    if language!="en":
        translated=translate_to_english(text,language)
        if translated and translated.strip()!=text.strip():
            pivot=translated

    english_rule=route_intent(pivot,history=history)
    model_result=predict_multilingual_intent(pivot,margin_threshold=margin_threshold)

    if model_result.get("available"):
        ranked=_ranked(model_result)
        top=str(model_result.get("top_intent") or "")
        margin=float(model_result.get("margin",0.0) or 0.0)

        if top and top!="off_topic" and margin>=margin_threshold:
            return {
                "intent":top,"needs_clarification":False,
                "source":"english_pivot_tfidf_linearsvc","margin":margin,
                "ranked_intents":ranked,"model_result":model_result,"rule_result":native,
            }

        eri=str(english_rule.get("intent") or "")
        erc=float(english_rule.get("confidence",0.0) or 0.0)
        if eri in HIGH_PRECISION_RULE_INTENTS and erc>=0.88:
            return {
                "intent":eri,"needs_clarification":False,
                "source":"english_pivot_rule","margin":margin,
                "ranked_intents":ranked or [eri],"model_result":model_result,"rule_result":native,
            }

        if ni in HIGH_PRECISION_RULE_INTENTS and nc>=0.80:
            return {
                "intent":ni,"needs_clarification":False,
                "source":"native_rule_over_uncertain_model","margin":margin,
                "ranked_intents":ranked or [ni],"model_result":model_result,"rule_result":native,
            }

        candidates=[x for x in ranked if x!="off_topic"]
        if not candidates and eri not in {"","off_topic"}:
            candidates=[eri]
        if ni not in {"","off_topic"} and ni not in candidates:
            candidates.append(ni)
        return {
            "intent":None,"needs_clarification":True,
            "source":"intent_uncertain","margin":margin,
            "ranked_intents":candidates[:3],"model_result":model_result,"rule_result":native,
        }

    # 3. Model unavailable: use English pivot rule, then native rule.
    eri=str(english_rule.get("intent") or "")
    erc=float(english_rule.get("confidence",0.0) or 0.0)
    if eri in HIGH_PRECISION_RULE_INTENTS and erc>=0.80:
        return {
            "intent":eri,"needs_clarification":False,
            "source":"english_pivot_rule_no_model","margin":0.0,
            "ranked_intents":[eri],"model_result":model_result,"rule_result":native,
        }

    if ni and ni!="off_topic":
        return {
            "intent":ni,"needs_clarification":False,
            "source":"native_rule_no_model","margin":0.0,
            "ranked_intents":[ni],"model_result":model_result,"rule_result":native,
        }

    return {
        "intent":None,"needs_clarification":True,
        "source":"intent_unavailable","margin":0.0,
        "ranked_intents":[],"model_result":model_result,"rule_result":native,
    }
