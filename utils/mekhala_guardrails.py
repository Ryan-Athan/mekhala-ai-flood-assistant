from __future__ import annotations
from typing import Any

from utils.multilingual_intent_model_service import predict_multilingual_intent
from utils.multilingual_intent_router import route_intent
from utils.translation_service import NAME_RESPONSES, SCOPE_RESPONSES, detect_language

NAME_TERMS={
    "en":["what is your name","what's your name","who are you","your name"],
    "my":["နာမည်","မင်းကဘယ်သူ","သင်ကဘယ်သူ"],
    "th":["ชื่ออะไร","คุณคือใคร"],
    "zh":["你叫什么","你的名字","你是谁"],
    "hi":["तुम्हारा नाम","आपका नाम","आप कौन हैं"],
    "bn":["তোমার নাম","আপনার নাম","আপনি কে"],
    "id":["siapa namamu","nama kamu","siapa kamu"],
    "vi":["tên bạn là gì","bạn là ai"],
    "ja":["名前","お名前","あなたは誰"],
    "ko":["이름이 뭐","이름은","누구세요","너는 누구"],
    "fr":["comment tu t'appelles","quel est ton nom","qui es-tu","qui êtes-vous"],
    "es":["cómo te llamas","como te llamas","cuál es tu nombre","quién eres","quien eres"],
    "ar":["ما اسمك","من أنت"],
    "de":["wie heißt du","wie heisst du","wie ist dein name","wer bist du"],
    "ms":["siapa nama anda","nama awak","siapa anda"],
}

def _norm(text:str)->str:
    return " ".join((text or "").casefold().split())

def is_name_question(text:str)->bool:
    language=detect_language(text)
    value=_norm(text)
    return any(term.casefold() in value for term in NAME_TERMS.get(language,NAME_TERMS["en"]))

def _history_has_flood_context(history:list[dict[str,Any]]|None)->bool:
    if not history:
        return False
    for item in history[-8:]:
        routed=route_intent(str(item.get("content","") or ""),history=[])
        if routed.get("intent") not in {None,"","off_topic"}:
            return True
    return False

def is_in_scope(user_message:str,history:list[dict[str,Any]]|None=None)->bool:
    routed=route_intent(user_message,history=history)
    if routed.get("intent") not in {None,"","off_topic"}:
        return True
    if _history_has_flood_context(history):
        return True
    model_result=predict_multilingual_intent(user_message)
    if model_result.get("available"):
        top=str(model_result.get("top_intent") or "")
        margin=float(model_result.get("margin",0.0) or 0.0)
        if top=="off_topic" and margin>=0.15:
            return False
        if top and top!="off_topic":
            return True
    return False

def get_mekhala_guardrail_response(
    user_message:str,
    history:list[dict[str,Any]]|None=None,
)->dict[str,Any]|None:
    text=(user_message or "").strip()
    language=detect_language(text)

    if not text:
        return {"response":SCOPE_RESPONSES.get(language,SCOPE_RESPONSES["en"]),"language":language,"source":"mekhala_guardrail_empty"}

    if is_name_question(text):
        return {"response":NAME_RESPONSES.get(language,NAME_RESPONSES["en"]),"language":language,"source":"mekhala_guardrail_name"}

    if not is_in_scope(text,history):
        return {"response":SCOPE_RESPONSES.get(language,SCOPE_RESPONSES["en"]),"language":language,"source":"mekhala_guardrail_scope"}

    return None
