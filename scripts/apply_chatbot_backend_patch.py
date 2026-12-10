from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "tabs" / "ai_assistant.py"

if not TARGET.exists():
    raise SystemExit(f"Missing file: {TARGET}")

text = TARGET.read_text(encoding="utf-8-sig")
text = text.replace("\r\n", "\n").replace("\r", "\n")

FUTURE_LINE = "from __future__ import annotations"
GUARD_IMPORT = "from utils.mekhala_guardrails import get_mekhala_guardrail_response"
TRANSLATION_IMPORT = "from utils.translation_service import detect_language, translate_text, is_mostly_english"

# Remove duplicate helper imports.
cleaned = []
seen_guard = False
seen_translation = False
for line in text.split("\n"):
    stripped = line.strip()
    if stripped == GUARD_IMPORT:
        if seen_guard:
            continue
        seen_guard = True
    if stripped == TRANSLATION_IMPORT:
        if seen_translation:
            continue
        seen_translation = True
    cleaned.append(line)
text = "\n".join(cleaned)

# Locate future import and insert backend imports immediately after it.
future_match = re.search(r"(?m)^from __future__ import annotations\s*$", text)
if not future_match:
    raise RuntimeError("Could not find from __future__ import annotations")

imports_to_add = []
if GUARD_IMPORT not in text:
    imports_to_add.append(GUARD_IMPORT)
if TRANSLATION_IMPORT not in text:
    imports_to_add.append(TRANSLATION_IMPORT)
if imports_to_add:
    pos = future_match.end()
    text = text[:pos] + "\n\n" + "\n".join(imports_to_add) + text[pos:]

def replace_function(source: str, start_name: str, next_name: str, replacement: str) -> str:
    pattern = re.compile(rf"(?ms)^def {re.escape(start_name)}\(.*?(?=^def {re.escape(next_name)}\()", re.DOTALL)
    match = pattern.search(source)
    if not match:
        raise RuntimeError(f"Could not locate function: {start_name}")
    return source[:match.start()] + replacement.rstrip() + "\n\n" + source[match.end():]

detect_replacement = (
    "def _detect_language_simple(text: str) -> str:\n"
    "    return detect_language(text)\n"
)
text = replace_function(text, "_detect_language_simple", "_translate_text", detect_replacement)

translate_replacement = (
    "def _translate_text(text: str, target_lang: str) -> str:\n"
    "    if not text or target_lang == \"en\":\n"
    "        return text\n"
    "    translated = translate_text(text, target_lang, \"auto\")\n"
    "    return translated or text\n"
)
text = replace_function(text, "_translate_text", "_looks_mostly_english", translate_replacement)

english_replacement = (
    "def _looks_mostly_english(text: str) -> bool:\n"
    "    return is_mostly_english(text)\n"
)
text = replace_function(text, "_looks_mostly_english", "_is_name_question", english_replacement)

guard_pattern = re.compile(r"(?ms)^def _guardrail_response\(user_message: str\).*?(?=^def _get_mekhala_response\()")
guard_match = guard_pattern.search(text)
if not guard_match:
    raise RuntimeError("Could not locate _guardrail_response")

guard_replacement = (
    "def _guardrail_response(user_message: str) -> Optional[Dict[str, str]]:\n"
    "    result = get_mekhala_guardrail_response(user_message)\n"
    "    return result if isinstance(result, dict) else None\n\n"
)
text = text[:guard_match.start()] + guard_replacement + text[guard_match.end():]

text = re.sub(
    r'CHAT_ENGINE_VERSION\s*=\s*"[^"]+"',
    'CHAT_ENGINE_VERSION = "mekhala_guarded_rag_multilingual_v6"',
    text,
    count=1,
)

# Safety: future import must be first executable line.
first_real = None
for line in text.splitlines():
    stripped = line.strip()
    if stripped and not stripped.startswith("#"):
        first_real = stripped
        break
if first_real != FUTURE_LINE:
    raise RuntimeError("Safety check failed: future import is not first.")

# Syntax-check before writing.
compile(text, str(TARGET), "exec")
TARGET.write_text(text, encoding="utf-8", newline="\n")

print("Patched successfully:", TARGET)
print("Syntax check: PASS")
print("UI/CSS/layout/rendering code was not redesigned.")
print("Backend helpers updated successfully.")
