# backend/services/explainer.py
# Classifies each result and asks Gemini to explain it in simple language.

from services.gemini import ask_gemini
from services.classifier import classify_result

# Safety rules sent with every request
SAFETY_RULES = """
You explain lab test results to ordinary patients in very simple language.
Rules:
- Explain only what the value means compared with the normal range.
- Never diagnose. Never name a disease or condition.
- Never recommend medicines, doses, or treatments.
- For any HIGH or LOW value, say a doctor should review it.
- Keep the explanation to 2 short sentences.
"""

# Language instruction for each option the user can pick
LANGUAGE_RULES = {
    "en": "Reply in English.",
    "kn": "Reply in Kannada script. Keep medical terms in English in brackets.",
    "both": "Reply first in English, then give the same meaning in Kannada script.",
}


def explain_result(item: dict, language: str = "en") -> str:
    """Ask Gemini to explain one classified result."""
    lang_rule = LANGUAGE_RULES.get(language, LANGUAGE_RULES["en"])
    prompt = (
        f"{SAFETY_RULES}\n"
        f"{lang_rule}\n\n"
        f"Test: {item['test']}\n"
        f"Value: {item['value']} {item.get('unit', '')}\n"
        f"Normal range: {item.get('normal_range', 'unknown')}\n"
        f"Status: {item.get('status', 'unknown')}\n\n"
        "Write the explanation now."
    )
    return ask_gemini(prompt).strip()


def classify_and_explain(results: list[dict], language: str = "en") -> list[dict]:
    """Classify every result, then add a Gemini explanation to each one."""
    output = []
    for item in results:
        classified = classify_result(item)
        classified["explanation"] = explain_result(classified, language)
        output.append(classified)
    return output
