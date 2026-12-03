# backend/services/symptoms.py
# Symptom checker: asks one follow-up question at a time and flags emergency signs.

from services.gemini import client, MODEL_NAME

# Emergency words are checked in code first, so the AI cannot miss them
WARNING_KEYWORDS = [
    "chest pain", "difficulty breathing", "can't breathe", "cannot breathe",
    "short of breath", "unconscious", "fainted", "seizure", "severe bleeding",
    "blood in vomit", "stroke", "face drooping", "slurred speech",
    "severe headache", "want to die", "suicide", "self harm",
    "talk clearly", "can't talk", "cannot talk", "can't speak", "cannot speak",
    "numbness", "weakness on one side", "confusion",
]

SYMPTOM_RULES = """
You are a health information assistant for ordinary people.
Rules:
- Give general information only. Never diagnose and never name a disease.
- Never recommend medicines, doses, or treatments.
- Ask only ONE short follow-up question at a time, to understand the symptoms better.
- Keep the reply to 3 short sentences.
- If the symptoms could be serious, advise seeing a doctor soon.
"""

LANGUAGE_RULES = {
    "en": "Reply in English.",
    "kn": "Reply in Kannada script. Keep medical terms in English in brackets.",
    "both": "Reply first in English, then give the same meaning in Kannada script.",
}


def has_warning_sign(text: str) -> bool:
    """Return True if the message contains an emergency word."""
    lowered = text.lower()
    return any(word in lowered for word in WARNING_KEYWORDS)


def symptom_reply(message: str, history: list[dict], language: str = "en") -> dict:
    """Get the next reply and one follow-up question from Gemini."""
    warning = has_warning_sign(message)
    lang_rule = LANGUAGE_RULES.get(language, LANGUAGE_RULES["en"])

    conversation = "\n".join(f"{m.get('role', 'user')}: {m.get('content', '')}" for m in history)
    prompt = (
        f"{SYMPTOM_RULES}\n{lang_rule}\n\n"
        f"Conversation so far:\n{conversation}\n"
        f"user: {message}\n\n"
        "Write your reply first. Then on a new line write FOLLOW_UP: followed by one question."
    )
    text = client.models.generate_content(model=MODEL_NAME, contents=prompt).text.strip()

    reply, _, follow_up = text.partition("FOLLOW_UP:")
    reply = reply.strip()

    if warning:
        reply = (
            "This could be an emergency. Please call 108 (ambulance) or 112 now, "
            "or go to the nearest hospital.\n" + reply
        )

    return {"reply": reply, "follow_up": follow_up.strip(), "warning": warning}
