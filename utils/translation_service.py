from __future__ import annotations

import re
from typing import Dict

SUPPORTED_LANGUAGES: Dict[str, str] = {
    "en": "English",
    "my": "Myanmar",
    "th": "Thai",
    "zh": "Chinese Simplified",
    "hi": "Hindi",
    "bn": "Bengali",
    "id": "Indonesian",
    "vi": "Vietnamese",
    "ja": "Japanese",
    "ko": "Korean",
    "fr": "French",
    "es": "Spanish",
    "ar": "Arabic",
    "de": "German",
    "ms": "Malay",
}

LANGDETECT_MAP = {
    "zh-cn": "zh", "zh-tw": "zh", "zh": "zh",
    "my": "my", "ms": "ms", "id": "id", "ja": "ja", "ko": "ko",
    "th": "th", "vi": "vi", "hi": "hi", "bn": "bn",
    "fr": "fr", "es": "es", "ar": "ar", "de": "de", "en": "en",
}

GOOGLE_TRANSLATOR_CODE_MAP = {
    "zh": "zh-CN",
}

LANGUAGE_HINTS = {
    "fr": ["inondation", "crue", "évacuation", "eau potable", "conduire", "route inondée"],
    "es": ["inundación", "inundacion", "evacuación", "agua potable", "conducir", "carretera inundada"],
    "de": ["hochwasser", "überschwemmung", "ueberschwemmung", "evakuierung", "fahren", "auto", "straße", "strasse", "überflutet"],
    "vi": ["lũ", "lụt", "ngập", "sơ tán"],
    "id": ["banjir", "evakuasi", "mengungsi", "jalan tergenang", "terjadi", "harus dilakukan", "mengemudi", "tergenang", "mobil"],
    "ms": ["banjir", "pemindahan", "pusat pemindahan", "jalan dinaiki air", "semasa", "perlu buat", "berlaku", "memandu", "kereta", "ditenggelami air"],
}

SCOPE_RESPONSES = {
    "en": "I can only help with flood-related questions using Mekhala's flood-safety knowledge base, such as flood warnings, preparedness, evacuation, road and electricity safety, safe water, emergency kits, and flood cleanup.",
    "my": "Mekhala ရဲ့ flood-safety knowledge base ကိုအခြေခံပြီး ရေကြီးမှုနဲ့သက်ဆိုင်တဲ့ မေးခွန်းတွေကိုပဲ ကူညီပေးနိုင်ပါတယ်။ ရေကြီးသတိပေးချက်၊ ကြိုတင်ပြင်ဆင်မှု၊ ဘေးလွတ်ရာရွှေ့ပြောင်းမှု၊ လမ်းနှင့်လျှပ်စစ်ဘေးကင်းရေး၊ သန့်ရှင်းသောရေ၊ အရေးပေါ်ပစ္စည်းအိတ်နဲ့ ရေကြီးပြီးနောက် သန့်ရှင်းရေးတို့ကို မေးနိုင်ပါတယ်။",
    "th": "Mekhala สามารถตอบได้เฉพาะคำถามที่เกี่ยวกับน้ำท่วมโดยอ้างอิงฐานความรู้ด้านความปลอดภัยจากน้ำท่วม เช่น การเตือนภัย การเตรียมพร้อม การอพยพ ความปลอดภัยบนถนนและไฟฟ้า น้ำสะอาด ชุดฉุกเฉิน และการทำความสะอาดหลังน้ำท่วม",
    "zh": "Mekhala 只能基于洪水安全知识库回答与洪水有关的问题，例如洪水预警、防灾准备、疏散、道路与用电安全、安全饮水、应急物资和洪水后的清理。",
    "hi": "Mekhala केवल बाढ़ से संबंधित प्रश्नों में मदद कर सकता है और इसके लिए flood-safety knowledge base का उपयोग करता है, जैसे चेतावनी, तैयारी, निकासी, सड़क और बिजली सुरक्षा, सुरक्षित पानी, आपातकालीन किट और बाढ़ के बाद सफाई।",
    "bn": "Mekhala শুধুমাত্র বন্যা-সম্পর্কিত প্রশ্নের উত্তর দিতে পারে এবং flood-safety knowledge base ব্যবহার করে, যেমন সতর্কতা, প্রস্তুতি, সরিয়ে নেওয়া, রাস্তা ও বিদ্যুৎ নিরাপত্তা, নিরাপদ পানি, জরুরি কিট এবং বন্যার পর পরিষ্কার-পরিচ্ছন্নতা।",
    "id": "Mekhala hanya dapat membantu pertanyaan terkait banjir berdasarkan flood-safety knowledge base, seperti peringatan banjir, kesiapsiagaan, evakuasi, keselamatan jalan dan listrik, air bersih, perlengkapan darurat, serta pembersihan setelah banjir.",
    "vi": "Mekhala chỉ hỗ trợ các câu hỏi liên quan đến lũ lụt dựa trên flood-safety knowledge base, như cảnh báo lũ, chuẩn bị, sơ tán, an toàn đường bộ và điện, nước sạch, bộ dụng cụ khẩn cấp và dọn dẹp sau lũ.",
    "ja": "Mekhala は flood-safety knowledge base に基づく洪水関連の質問だけに対応します。洪水警報、備え、避難、道路や電気の安全、安全な水、非常用持ち出し品、洪水後の清掃などについて質問できます。",
    "ko": "Mekhala는 flood-safety knowledge base를 바탕으로 홍수 관련 질문에만 답변할 수 있습니다. 홍수 경보, 대비, 대피, 도로 및 전기 안전, 안전한 물, 비상용품, 홍수 후 정리 등에 대해 질문할 수 있습니다.",
    "fr": "Mekhala peut uniquement aider pour les questions liées aux inondations à partir de sa flood-safety knowledge base : alertes, préparation, évacuation, sécurité routière et électrique, eau potable, kit d'urgence et nettoyage après une inondation.",
    "es": "Mekhala solo puede ayudar con preguntas relacionadas con inundaciones usando su flood-safety knowledge base, por ejemplo alertas, preparación, evacuación, seguridad vial y eléctrica, agua segura, kit de emergencia y limpieza después de una inundación.",
    "ar": "يمكن لـ Mekhala المساعدة فقط في الأسئلة المتعلقة بالفيضانات بالاعتماد على flood-safety knowledge base، مثل التحذيرات والاستعداد والإخلاء وسلامة الطرق والكهرباء والمياه الآمنة وحقيبة الطوارئ والتنظيف بعد الفيضان.",
    "de": "Mekhala kann nur bei hochwasserbezogenen Fragen helfen und verwendet dafür die flood-safety knowledge base, zum Beispiel Warnungen, Vorbereitung, Evakuierung, Straßen- und Elektrosicherheit, sauberes Wasser, Notfallausrüstung und Aufräumen nach Hochwasser.",
    "ms": "Mekhala hanya boleh membantu soalan berkaitan banjir berdasarkan flood-safety knowledge base, seperti amaran banjir, persediaan, pemindahan, keselamatan jalan dan elektrik, air bersih, kit kecemasan dan pembersihan selepas banjir.",
}

NAME_RESPONSES = {
    "en": "My name is Mekhala. " + SCOPE_RESPONSES["en"],
    "my": "ကျွန်မနာမည်က Mekhala ပါ။ " + SCOPE_RESPONSES["my"],
    "th": "ฉันชื่อ Mekhala. " + SCOPE_RESPONSES["th"],
    "zh": "我的名字是 Mekhala。" + SCOPE_RESPONSES["zh"],
    "hi": "मेरा नाम Mekhala है। " + SCOPE_RESPONSES["hi"],
    "bn": "আমার নাম Mekhala। " + SCOPE_RESPONSES["bn"],
    "id": "Nama saya Mekhala. " + SCOPE_RESPONSES["id"],
    "vi": "Tên tôi là Mekhala. " + SCOPE_RESPONSES["vi"],
    "ja": "私の名前は Mekhala です。" + SCOPE_RESPONSES["ja"],
    "ko": "제 이름은 Mekhala입니다. " + SCOPE_RESPONSES["ko"],
    "fr": "Je m'appelle Mekhala. " + SCOPE_RESPONSES["fr"],
    "es": "Me llamo Mekhala. " + SCOPE_RESPONSES["es"],
    "ar": "اسمي Mekhala. " + SCOPE_RESPONSES["ar"],
    "de": "Ich heiße Mekhala. " + SCOPE_RESPONSES["de"],
    "ms": "Nama saya Mekhala. " + SCOPE_RESPONSES["ms"],
}

OFFLINE_GENERIC_FLOOD_RESPONSES = {
    "my": "ရေကြီးမှုဖြစ်နေချိန်မှာ ရေစီးသန်တဲ့နေရာနဲ့ ရေမြုပ်လမ်းတွေကို မဖြတ်ပါနဲ့။ ဒေသခံအာဏာပိုင်တွေရဲ့ သတိပေးချက်ကိုလိုက်နာပြီး လိုအပ်ရင် မြင့်တဲ့နေရာ သို့မဟုတ် သတ်မှတ်ထားတဲ့ ဘေးလွတ်ရာကို ရွှေ့ပါ။ လျှပ်စစ်ပစ္စည်းနဲ့ ပြတ်ကျနေတဲ့ မီးကြိုးတွေကနေ ဝေးဝေးနေပြီး သန့်ရှင်းတဲ့ရေနဲ့ အရေးပေါ်ပစ္စည်းတွေကို အသင့်ထားပါ။",
    "ja": "洪水時は、冠水した道路や流れの速い水の中を歩いたり運転したりしないでください。自治体や気象機関の警報に従い、必要であれば高い場所や指定された避難所へ移動してください。切れた電線や電気設備には近づかず、安全な飲料水と非常用品を確保してください。",
    "th": "ระหว่างน้ำท่วม อย่าเดินหรือขับรถผ่านบริเวณน้ำท่วมหรือน้ำไหลแรง ให้ติดตามคำเตือนจากหน่วยงานท้องถิ่นและอพยพไปยังพื้นที่สูงหรือศูนย์อพยพเมื่อจำเป็น อยู่ห่างจากสายไฟและอุปกรณ์ไฟฟ้า และเตรียมน้ำสะอาดกับของใช้ฉุกเฉินไว้",
    "zh": "发生洪水时，不要步行或驾车穿过积水道路或急流。请遵循当地政府和气象部门的警报，必要时前往高处或指定避难场所。远离断落电线和电气设备，并准备安全饮用水和应急物资。",
    "ko": "홍수 시에는 침수된 도로나 빠르게 흐르는 물을 걷거나 운전해서 통과하지 마세요. 지역 당국의 경보를 따르고 필요하면 높은 곳이나 지정 대피소로 이동하세요. 끊어진 전선과 전기 장비에서 멀리 떨어지고 안전한 물과 비상용품을 준비하세요.",
    "hi": "बाढ़ के दौरान पानी से भरी सड़कों या तेज बहते पानी को पैदल या वाहन से पार न करें। स्थानीय अधिकारियों की चेतावनियों का पालन करें और जरूरत पड़ने पर ऊंचे स्थान या निर्धारित आश्रय में जाएं। गिरी हुई बिजली की तारों से दूर रहें और सुरक्षित पानी व आपातकालीन सामान तैयार रखें।",
    "bn": "বন্যার সময় পানিতে ডুবে থাকা রাস্তা বা দ্রুত প্রবাহিত পানি হেঁটে বা গাড়ি চালিয়ে পার হবেন না। স্থানীয় কর্তৃপক্ষের সতর্কতা অনুসরণ করুন এবং প্রয়োজনে উঁচু স্থান বা নির্ধারিত আশ্রয়কেন্দ্রে যান। ছিঁড়ে পড়া বৈদ্যুতিক তার থেকে দূরে থাকুন এবং নিরাপদ পানি ও জরুরি সামগ্রী প্রস্তুত রাখুন।",
    "id": "Saat banjir, jangan berjalan atau mengemudi melewati jalan yang tergenang atau arus deras. Ikuti peringatan resmi dan pindah ke tempat yang lebih tinggi atau lokasi evakuasi jika diperlukan. Jauhi kabel listrik yang jatuh dan siapkan air bersih serta perlengkapan darurat.",
    "vi": "Khi xảy ra lũ, không đi bộ hoặc lái xe qua đường ngập hay dòng nước chảy xiết. Hãy làm theo cảnh báo của cơ quan địa phương và di chuyển đến nơi cao hoặc điểm sơ tán khi cần. Tránh xa dây điện bị đứt và chuẩn bị nước sạch cùng đồ dùng khẩn cấp.",
    "fr": "Pendant une inondation, ne marchez pas et ne conduisez pas dans une route inondée ou un courant rapide. Suivez les alertes officielles et rejoignez un endroit en hauteur ou un centre d'évacuation si nécessaire. Éloignez-vous des lignes électriques tombées et gardez de l'eau potable et un kit d'urgence.",
    "es": "Durante una inundación, no camine ni conduzca por carreteras inundadas o corrientes rápidas. Siga las alertas oficiales y vaya a un lugar alto o a un refugio de evacuación si es necesario. Manténgase lejos de cables eléctricos caídos y prepare agua segura y suministros de emergencia.",
    "ar": "أثناء الفيضان لا تمشِ أو تقد السيارة عبر الطرق المغمورة أو المياه سريعة الجريان. اتبع التحذيرات الرسمية وانتقل إلى مكان مرتفع أو مركز إخلاء عند الحاجة. ابتعد عن أسلاك الكهرباء الساقطة وجهّز مياهًا آمنة ومستلزمات طوارئ.",
    "de": "Gehen oder fahren Sie bei Hochwasser nicht durch überflutete Straßen oder schnell fließendes Wasser. Befolgen Sie offizielle Warnungen und begeben Sie sich bei Bedarf auf höheres Gelände oder in eine ausgewiesene Notunterkunft. Halten Sie Abstand zu heruntergefallenen Stromleitungen und halten Sie sauberes Wasser sowie Notfallausrüstung bereit.",
    "ms": "Semasa banjir, jangan berjalan atau memandu melalui jalan yang ditenggelami air atau arus deras. Ikuti amaran rasmi dan berpindah ke tempat lebih tinggi atau pusat pemindahan jika perlu. Jauhi kabel elektrik yang terputus dan sediakan air bersih serta kit kecemasan.",
}

def _normalize_code(code: str) -> str:
    value = (code or "").strip().lower()
    return LANGDETECT_MAP.get(value, value if value in SUPPORTED_LANGUAGES else "en")

def detect_language(text: str) -> str:
    value = (text or "").strip()
    if not value:
        return "en"
    if re.search(r"[\u0E00-\u0E7F]", value): return "th"
    if re.search(r"[\u1000-\u109F]", value): return "my"
    if re.search(r"[\u3040-\u30FF]", value): return "ja"
    if re.search(r"[\uAC00-\uD7AF]", value): return "ko"
    if re.search(r"[\u0600-\u06FF]", value): return "ar"
    # Bengali uses the Devanagari danda punctuation (U+0964) too, so
    # check Bengali letters before the broader Devanagari block.
    if re.search(r"[\u0980-\u09FF]", value): return "bn"
    if re.search(r"[\u0900-\u097F]", value): return "hi"
    if re.search(r"[\u4E00-\u9FFF]", value): return "zh"

    lowered = value.casefold()
    hint_scores = {
        language: sum(1 for hint in hints if hint.casefold() in lowered)
        for language, hints in LANGUAGE_HINTS.items()
    }
    if hint_scores:
        best = max(hint_scores, key=hint_scores.get)
        if hint_scores[best] > 0:
            if not (best in {"id", "ms"} and lowered.strip() == "banjir"):
                return best

    try:
        from langdetect import detect
        detected = _normalize_code(detect(value))
        if detected in SUPPORTED_LANGUAGES:
            return detected
    except Exception:
        pass
    return "en"

def _provider_code(language: str) -> str:
    if language == "auto":
        return "auto"
    normalized = _normalize_code(language)
    return GOOGLE_TRANSLATOR_CODE_MAP.get(normalized, normalized)


def translate_text(text: str, target_lang: str, source_lang: str = "auto") -> str:
    if not text:
        return ""
    target = _normalize_code(target_lang)
    source = _normalize_code(source_lang) if source_lang != "auto" else "auto"
    if source == target:
        return text
    try:
        from deep_translator import GoogleTranslator
        return str(
            GoogleTranslator(
                source=_provider_code(source),
                target=_provider_code(target),
            ).translate(text) or ""
        ).strip()
    except Exception:
        return ""


def translate_to_english(text: str, source_lang: str) -> str:
    if source_lang == "en":
        return text
    return translate_text(text, "en", source_lang) or text

def translate_from_english(text: str, target_lang: str) -> str:
    if target_lang == "en":
        return text
    return translate_text(text, target_lang, "en")

def is_mostly_english(text: str) -> bool:
    letters = re.findall(r"[A-Za-z]", text or "")
    non_ascii = re.findall(r"[^\x00-\x7F]", text or "")
    return len(letters) >= 12 and len(non_ascii) < 4

def same_language_fallback(language: str) -> str:
    return OFFLINE_GENERIC_FLOOD_RESPONSES.get(_normalize_code(language), "")
