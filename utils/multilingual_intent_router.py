from __future__ import annotations

import re
from typing import Any
from utils.translation_service import detect_language

INTENTS = [
    "during_flood","causes","road_safety","electricity_safety","safe_water",
    "evacuation","emergency_kit","medical_help","cleanup","home_protection",
    "warning_signs","off_topic",
]

PRIORITY = [
    "medical_help","safe_water","electricity_safety","road_safety",
    "emergency_kit","cleanup","home_protection","evacuation",
    "causes","warning_signs","during_flood",
]

DOMAIN = {
    "en":["flood","flooding","floodwater","heavy rain","river overflow","rising water","evacuation"],
    "my":["ရေကြီး","ရေမြုပ်","ရေလွှမ်း","ရေတက်","မိုးကြီး","ဘေးလွတ်ရာ"],
    "th":["น้ำท่วม","ฝนตกหนัก","อพยพ","ระดับน้ำ"],
    "zh":["洪水","水灾","内涝","积水","暴雨","疏散","水位"],
    "hi":["बाढ़","जलभराव","भारी बारिश","निकासी"],
    "bn":["বন্যা","জলাবদ্ধ","ভারী বৃষ্টি","সরিয়ে"],
    "id":["banjir","hujan lebat","evakuasi","genangan"],
    "vi":["lũ","lụt","ngập","mưa lớn","sơ tán"],
    "ja":["洪水","浸水","氾濫","大雨","避難","水位"],
    "ko":["홍수","침수","폭우","대피","수위"],
    "fr":["inondation","inondations","crue","évacuation","evacuation"],
    "es":["inundación","inundacion","inundaciones","evacuación","evacuacion"],
    "ar":["فيضان","فيضانات","أمطار غزيرة","إخلاء"],
    "de":["hochwasser","überschwemmung","ueberschwemmung","starkregen","evakuierung"],
    "ms":["banjir","hujan lebat","pemindahan","ditenggelami air"],
}

TERMS = {
    "en":{
        "causes":["why flood","why do floods","what causes","reason for flood","how do floods happen"],
        "road_safety":["drive","driving","car","vehicle","road","bridge"],
        "electricity_safety":["electric","electricity","power line","socket","outlet","switch","breaker","wire"],
        "safe_water":["drinking water","tap water","safe water","boil water","drink"],
        "evacuation":["evacuate","evacuation","shelter","higher ground","leave home"],
        "emergency_kit":["emergency kit","go bag","what should i pack","what should i bring","supplies"],
        "medical_help":["injury","injured","wound","bleeding","drowning","medical","hospital","first aid"],
        "cleanup":["after flood","return home","go back home","cleanup","clean up","mold","sewage"],
        "home_protection":["protect my home","protect house","sandbag","barrier","keep water out"],
        "warning_signs":["warning","warning signs","water level","river rising","how do i know"],
        "during_flood":["what should i do","what do i do","flooding now","during a flood","water is rising"],
    },
    "my":{
        "causes":["ဘာကြောင့်","ဘာကြောင့်","ဘာလို့","အကြောင်းရင်း"],
        "road_safety":["ကား","ကားမောင်း","လမ်း","တံတား","ဖြတ်လို့"],
        "electricity_safety":["လျှပ်စစ်","မီးကြိုး","မီးပလပ်","မီတာဘောက်စ်","switch","socket"],
        "safe_water":["သောက်ရေ","ရေသန့်","ရေသန့်","ရေသောက်","သောက်လို့"],
        "evacuation":["ဘေးလွတ်ရာ","ရွှေ့ပြောင်း","အိမ်ကနေထွက်","ထွက်သင့်","ထွက်သင့်"],
        "emergency_kit":["အရေးပေါ်အိတ်","အရေးပေါ်ပစ္စည်း","ဘာတွေထည့်","ဘာယူသွား"],
        "medical_help":["ဒဏ်ရာ","အနာ","သွေးထွက်","ရေနစ်","ဆေးရုံ","first aid"],
        "cleanup":["ရေကျပြီး","ရေကြီးပြီး","အိမ်ပြန်","ပြန်ဝင်","သန့်ရှင်း","သန့်ရှင်း","မှို"],
        "home_protection":["အိမ်ကာကွယ်","သဲအိတ်","sandbag","barrier","အိမ်ပြင်ဆင်"],
        "warning_signs":["သတိပေး","လက္ခဏာ","ဘယ်လိုသိ","မြစ်ရေတက်"],
        "during_flood":["ဘာလုပ်သင့်","ဘာလုပ်သင့်","ဘာလုပ်ရ","ရေကြီးချိန်","ရေကြီးနေ"],
    },
    "th":{
        "causes":["ทำไมน้ำท่วม","สาเหตุน้ำท่วม"],
        "road_safety":["ขับรถ","รถ","ถนน","สะพาน"],
        "electricity_safety":["ไฟฟ้า","ปลั๊ก","สวิตช์","สายไฟ"],
        "safe_water":["น้ำดื่ม","น้ำประปา","ดื่มได้","ต้มน้ำ"],
        "evacuation":["อพยพ","ศูนย์อพยพ","ออกจากบ้าน","ที่สูง"],
        "emergency_kit":["ชุดฉุกเฉิน","กระเป๋าฉุกเฉิน","เตรียมอะไร"],
        "medical_help":["บาดเจ็บ","แผล","เลือดออก","จมน้ำ","โรงพยาบาล"],
        "cleanup":["หลังน้ำท่วม","กลับบ้าน","ทำความสะอาด","เชื้อรา"],
        "home_protection":["ป้องกันบ้าน","กระสอบทราย","กั้นน้ำ"],
        "warning_signs":["สัญญาณเตือน","คำเตือน","ระดับน้ำ"],
        "during_flood":["ควรทำอย่างไร","ต้องทำอย่างไร","น้ำท่วมแล้ว"],
    },
    "zh":{
        "causes":["为什么会洪水","为什么洪水","洪水原因","为什么会发生洪水","洪水为什么"],
        "road_safety":["开车","驾车","汽车","道路","积水路","桥"],
        "electricity_safety":["电器","插座","开关","电线","配电","触电"],
        "safe_water":["饮用水","自来水","喝水","能喝","煮水"],
        "evacuation":["疏散","撤离","避难","离开家","高处"],
        "emergency_kit":["应急包","应急物资","准备什么","带什么"],
        "medical_help":["受伤","伤口","出血","溺水","医院","急救"],
        "cleanup":["洪水后","回家","清理","清洁","霉菌","污水"],
        "home_protection":["保护房屋","保护家","沙袋","挡水","防止进水"],
        "warning_signs":["预警","警报","征兆","水位","怎么知道"],
        "during_flood":["怎么办","该怎么办","怎么做","洪水时","遇到洪水"],
    },
    "hi":{
        "causes":["बाढ़ क्यों","बाढ़ का कारण","बाढ़ कैसे आती"],
        "road_safety":["गाड़ी","कार","सड़क","ड्राइव","पुल"],
        "electricity_safety":["बिजली","तार","स्विच","सॉकेट","प्लग"],
        "safe_water":["पीने का पानी","नल का पानी","पानी पी","उबाल"],
        "evacuation":["निकासी","घर छोड़","ऊंची जगह","आश्रय"],
        "emergency_kit":["आपातकालीन किट","क्या पैक","सामान"],
        "medical_help":["चोट","घाव","खून","डूब","अस्पताल"],
        "cleanup":["बाढ़ के बाद","घर वापस","सफाई","फफूंद"],
        "home_protection":["घर बच","रेत की बोरी","घर की सुरक्षा"],
        "warning_signs":["चेतावनी","संकेत","जल स्तर","कैसे पता"],
        "during_flood":["क्या करना चाहिए","क्या करूं","बाढ़ के दौरान"],
    },
    "bn":{
        "causes":["বন্যা কেন","বন্যার কারণ","কেন বন্যা হয়"],
        "road_safety":["গাড়ি","রাস্তা","ড্রাইভ","সেতু"],
        "electricity_safety":["বিদ্যুৎ","তার","সুইচ","সকেট"],
        "safe_water":["পানীয় জল","কলের পানি","পানি পান"],
        "evacuation":["সরিয়ে","আশ্রয়","বাড়ি ছাড়","উঁচু স্থান"],
        "emergency_kit":["জরুরি কিট","জরুরি ব্যাগ","কী নেব"],
        "medical_help":["আঘাত","ক্ষত","রক্তপাত","ডুবে","হাসপাতাল"],
        "cleanup":["বন্যার পর","বাড়ি ফির","পরিষ্কার","ছত্রাক"],
        "home_protection":["বাড়ি রক্ষা","বালির বস্তা"],
        "warning_signs":["সতর্ক","সংকেত","পানির স্তর"],
        "during_flood":["কী করব","কী করা উচিত","বন্যার সময়"],
    },
    "id":{
        "causes":["mengapa banjir","kenapa banjir","penyebab banjir"],
        "road_safety":["mengemudi","mobil","jalan","kendaraan","jembatan"],
        "electricity_safety":["listrik","kabel","stopkontak","saklar"],
        "safe_water":["air minum","air keran","minum air","rebus air"],
        "evacuation":["evakuasi","mengungsi","tempat pengungsian"],
        "emergency_kit":["kit darurat","tas darurat","apa yang dibawa"],
        "medical_help":["cedera","luka","berdarah","tenggelam","rumah sakit"],
        "cleanup":["setelah banjir","kembali ke rumah","membersihkan","jamur"],
        "home_protection":["melindungi rumah","karung pasir","cegah air masuk"],
        "warning_signs":["peringatan","tanda banjir","permukaan air"],
        "during_flood":["apa yang harus dilakukan","harus bagaimana","saat banjir"],
    },
    "vi":{
        "causes":["tại sao có lũ","vì sao lũ","nguyên nhân lũ"],
        "road_safety":["lái xe","ô tô","đường ngập","cầu"],
        "electricity_safety":["điện","dây điện","ổ cắm","công tắc"],
        "safe_water":["nước uống","nước máy","uống nước","đun sôi"],
        "evacuation":["sơ tán","nơi trú ẩn","rời nhà","nơi cao"],
        "emergency_kit":["bộ khẩn cấp","túi khẩn cấp","mang gì"],
        "medical_help":["bị thương","vết thương","chảy máu","đuối nước","bệnh viện"],
        "cleanup":["sau lũ","trở về nhà","dọn dẹp","nấm mốc"],
        "home_protection":["bảo vệ nhà","bao cát","ngăn nước vào"],
        "warning_signs":["cảnh báo","dấu hiệu","mực nước"],
        "during_flood":["phải làm gì","nên làm gì","khi có lũ"],
    },
    "ja":{
        "causes":["なぜ","どうして","原因","理由"],
        "road_safety":["車","運転","道路","橋","冠水"],
        "electricity_safety":["電気","電線","コンセント","スイッチ"],
        "safe_water":["水道水","飲料水","飲み水","飲んでも","煮沸"],
        "evacuation":["避難","避難所","高い場所","家を出"],
        "emergency_kit":["非常用","防災バッグ","持ち出し","何を持"],
        "medical_help":["けが","怪我","傷","出血","溺","病院"],
        "cleanup":["洪水後","洪水のあと","家に戻","掃除","片付け"],
        "home_protection":["家を守","土のう","浸水を防"],
        "warning_signs":["警報","警告","兆候","水位"],
        "during_flood":["どうすれば","何をすれば","何をする","洪水時"],
    },
    "ko":{
        "causes":["왜 홍수","홍수 원인","홍수가 왜","홍수는 왜","왜 발생"],
        "road_safety":["운전","자동차","차","도로","다리"],
        "electricity_safety":["전기","전선","콘센트","스위치"],
        "safe_water":["식수","수돗물","물 마셔","끓여"],
        "evacuation":["대피","대피소","집을 떠","높은 곳"],
        "emergency_kit":["비상용품","비상 가방","무엇을 챙"],
        "medical_help":["부상","상처","출혈","익수","병원"],
        "cleanup":["홍수 후","집에 돌아","청소","곰팡이"],
        "home_protection":["집을 보호","모래주머니"],
        "warning_signs":["경보","경고","징후","수위"],
        "during_flood":["어떻게 해야","무엇을 해야","홍수 때"],
    },
    "fr":{
        "causes":["pourquoi","cause de l'inondation","causes des inondations"],
        "road_safety":["conduire","voiture","route","pont"],
        "electricity_safety":["électricité","electricite","prise","interrupteur","câble","cable"],
        "safe_water":["eau potable","eau du robinet","boire"],
        "evacuation":["évacuation","evacuation","abri","quitter la maison"],
        "emergency_kit":["kit d'urgence","sac d'urgence","quoi emporter"],
        "medical_help":["blessure","plaie","saignement","noyade","hôpital","hopital"],
        "cleanup":["après l'inondation","apres l'inondation","rentrer chez moi","nettoyer"],
        "home_protection":["protéger la maison","proteger la maison","sacs de sable"],
        "warning_signs":["alerte","signes","niveau de l'eau"],
        "during_flood":["que faire","dois-je faire","pendant une inondation"],
    },
    "es":{
        "causes":["por qué","por que","causa de la inundación","causas de las inundaciones"],
        "road_safety":["conducir","coche","carro","carretera","puente"],
        "electricity_safety":["electricidad","enchufe","interruptor","cable eléctrico"],
        "safe_water":["agua potable","agua del grifo","beber"],
        "evacuation":["evacuación","evacuacion","refugio","salir de casa"],
        "emergency_kit":["kit de emergencia","bolsa de emergencia","qué llevar","que llevar"],
        "medical_help":["lesión","lesion","herida","sangrado","ahogamiento","hospital"],
        "cleanup":["después de la inundación","despues de la inundacion","volver a casa","limpiar"],
        "home_protection":["proteger mi casa","sacos de arena"],
        "warning_signs":["alerta","señales","senales","nivel del agua"],
        "during_flood":["qué hacer","que hacer","qué debo hacer","durante una inundación"],
    },
    "ar":{
        "causes":["لماذا يحدث الفيضان","سبب الفيضان","أسباب الفيضانات","لماذا","تحدث الفيضانات"],
        "road_safety":["القيادة","سيارة","الطريق","جسر"],
        "electricity_safety":["الكهرباء","سلك","مقبس","مفتاح"],
        "safe_water":["مياه الشرب","ماء الصنبور","شرب الماء"],
        "evacuation":["إخلاء","الإخلاء","مأوى","مغادرة المنزل"],
        "emergency_kit":["حقيبة الطوارئ","مستلزمات الطوارئ","ماذا أحمل"],
        "medical_help":["إصابة","جرح","نزيف","غرق","مستشفى"],
        "cleanup":["بعد الفيضان","العودة للمنزل","تنظيف","عفن"],
        "home_protection":["حماية المنزل","أكياس الرمل"],
        "warning_signs":["تحذير","علامات","مستوى المياه"],
        "during_flood":["ماذا أفعل","ما الذي يجب","أثناء الفيضان"],
    },
    "de":{
        "causes":["warum hochwasser","warum","entsteht hochwasser","ursache","ursachen von hochwasser"],
        "road_safety":["fahren","auto","straße","strasse","brücke","bruecke"],
        "electricity_safety":["strom","elektrisch","steckdose","schalter","leitung"],
        "safe_water":["trinkwasser","leitungswasser","trinken"],
        "evacuation":["evakuierung","unterkunft","haus verlassen"],
        "emergency_kit":["notfallset","notfallausrüstung","notfallausruestung","was mitnehmen"],
        "medical_help":["verletzung","wunde","blutung","ertrinken","krankenhaus"],
        "cleanup":["nach dem hochwasser","nach der überschwemmung","zurück nach hause","aufräumen"],
        "home_protection":["haus schützen","haus schuetzen","sandsäcke","sandsaecke"],
        "warning_signs":["warnung","warnzeichen","wasserstand"],
        "during_flood":["was soll ich tun","was tun","bei hochwasser"],
    },
    "ms":{
        "causes":["mengapa banjir","kenapa banjir","punca banjir"],
        "road_safety":["memandu","kereta","jalan","kenderaan","jambatan"],
        "electricity_safety":["elektrik","kabel","soket","suis"],
        "safe_water":["air minuman","air paip","minum air"],
        "evacuation":["pemindahan","pusat pemindahan","keluar rumah"],
        "emergency_kit":["kit kecemasan","beg kecemasan","apa perlu bawa"],
        "medical_help":["kecederaan","luka","pendarahan","lemas","hospital"],
        "cleanup":["selepas banjir","kembali ke rumah","pembersihan","kulat"],
        "home_protection":["lindungi rumah","beg pasir"],
        "warning_signs":["amaran","tanda banjir","paras air"],
        "during_flood":["apa perlu buat","apa patut buat","semasa banjir"],
    },
}


# High-precision generic action questions.
# These prevent natural "What should one do in a flood?" questions from
# falling through to unrelated uncertain ML candidates.
GENERIC_ACTION_PATTERNS = {
    "en": [r"\\bwhat (?:should|do) (?:i|we|you|someone|a person) do\\b", r"\\bwhat to do\\b", r"\\bwhat should be done\\b"],
    "my": [r"ဘာလုပ်(?:သင့်|သင့်|ရမလဲ|ရမှာလဲ)", r"ဘယ်လိုလုပ်(?:ရ|သင့်|သင့်)"],
    "th": [r"ควรทำอย่างไร", r"ต้องทำอย่างไร", r"ควรทำอะไร"],
    "zh": [r"该怎么办", r"怎么办", r"应该怎么办", r"应该做什么", r"需要做什么"],
    "hi": [r"क्या करना चाहिए", r"क्या करें", r"क्या करूं", r"क्या करना है"],
    "bn": [r"কী করা উচিত", r"কি করা উচিত", r"কী করব", r"কি করব"],
    "id": [r"apa yang harus dilakukan", r"apa yang harus saya lakukan", r"harus bagaimana"],
    "vi": [r"phải làm gì", r"nên làm gì", r"cần làm gì"],
    "ja": [r"どうすれば", r"何をすれば", r"何をするべき", r"どうしたら"],
    "ko": [r"어떻게 해야", r"무엇을 해야", r"뭘 해야", r"어떻게 하면"],
    "fr": [r"que faire", r"que doit-on faire", r"que faut-il faire", r"qu['’]est-ce qu['’]il faut faire"],
    "es": [r"qué (?:debe|debería|hay que|se debe) hacer", r"que (?:debe|deberia|hay que|se debe) hacer", r"qué hacer", r"que hacer"],
    "ar": [r"ماذا أفعل", r"ماذا يجب أن أفعل", r"ما الذي يجب فعله", r"ما العمل"],
    "de": [r"was (?:soll|sollte|muss)(?:.{0,80})?\btun\b", r"was ist zu tun", r"was tun"],
    "ms": [r"apa perlu buat", r"apa patut buat", r"apa yang perlu dilakukan", r"apa yang patut dilakukan"],
}

def _norm(text: str) -> str:
    return " ".join((text or "").strip().casefold().replace("_"," ").replace("-"," ").split())

def _hits(text: str, terms: list[str]) -> list[str]:
    value=_norm(text)
    return [t for t in terms if t.casefold() in value]

def _history_context(history: list[dict[str,Any]]|None) -> bool:
    if not history:
        return False
    for item in history[-8:]:
        c=str(item.get("content","") or "")
        lang=detect_language(c)
        if _hits(c,DOMAIN.get(lang,DOMAIN["en"])):
            return True
    return False

def route_intent(text: str, history: list[dict[str,Any]]|None=None) -> dict[str,Any]:
    original=(text or "").strip()
    language=detect_language(original)
    terms=TERMS.get(language,TERMS["en"])
    scores={i:0.0 for i in PRIORITY}
    matched={i:[] for i in PRIORITY}
    for intent in PRIORITY:
        h=_hits(original,terms.get(intent,[]))
        matched[intent]=h
        scores[intent]=4.0*len(h)

    domain_hits=_hits(original,DOMAIN.get(language,DOMAIN["en"]))
    history_domain=_history_context(history)

    # Generic action wording + flood-domain wording is a strong during_flood
    # signal. Handle this before the statistical model uncertainty path.
    normalized=_norm(original)
    action_patterns=GENERIC_ACTION_PATTERNS.get(language,GENERIC_ACTION_PATTERNS["en"])
    action_hits=[p for p in action_patterns if re.search(p,normalized,flags=re.IGNORECASE)]
    if action_hits and (domain_hits or history_domain):
        scores["during_flood"] += 12.0
        matched["during_flood"].extend(action_hits)

    best=max(PRIORITY,key=lambda i:(scores[i],-PRIORITY.index(i)))
    best_score=scores[best]
    if not domain_hits and not history_domain and best_score<=0:
        return {"intent":"off_topic","confidence":0.99,"source":"no_flood_context","language":language,"matched_rules":[],"scores":scores}

    specific=[i for i in PRIORITY if i not in {"during_flood","warning_signs"}]
    specific_best=max((scores[i] for i in specific),default=0.0)
    if specific_best>0 and scores["during_flood"]>=specific_best:
        scores["during_flood"]=max(0.0,specific_best-0.25)

    best=max(PRIORITY,key=lambda i:(scores[i],-PRIORITY.index(i)))
    best_score=scores[best]
    if best_score>0:
        ordered=sorted(scores.values(),reverse=True)
        second=ordered[1] if len(ordered)>1 else 0.0
        margin=best_score-second
        conf=min(0.99,0.84+min(best_score,12)*0.01+max(0,margin)*0.01)
        return {"intent":best,"confidence":round(conf,3),"source":"native_15_language_router","language":language,"matched_rules":matched[best],"scores":scores}

    return {"intent":"during_flood","confidence":0.64,"source":"generic_flood_context","language":language,"matched_rules":domain_hits,"scores":scores}
