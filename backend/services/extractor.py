# backend/services/extractor.py
# Reads a medical report (PDF or image) with Gemini and returns test values as a list.

import json
from google.genai import types
from services.gemini import client, MODEL_NAME

EXTRACT_PROMPT = """
Read this medical lab report and extract every numeric test result.
Return ONLY a JSON list. No explanation, no markdown, no code fences.
Each item must have these keys:
"test": the test name in English
"value": the result as a number only
"unit": the unit as written (or "" if none)
"printed_range": the normal range printed on the report (or "" if none)
Skip any line that is not a numeric test result.
"""


def get_mime_type(file_path: str) -> str:
    """Pick the file type Gemini needs based on the file extension."""
    lower = file_path.lower()
    if lower.endswith(".pdf"):
        return "application/pdf"
    if lower.endswith(".png"):
        return "image/png"
    return "image/jpeg"


def extract_report(file_path: str) -> list[dict]:
    """Send the report to Gemini and return a clean list of test results."""
    with open(file_path, "rb") as f:
        file_bytes = f.read()

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[
            types.Part.from_bytes(data=file_bytes, mime_type=get_mime_type(file_path)),
            EXTRACT_PROMPT,
        ],
    )

    # Remove code fences if Gemini adds them anyway
    text = response.text.replace("```json", "").replace("```", "").strip()
    raw_items = json.loads(text)

    results = []
    for item in raw_items:
        try:
            value = float(item["value"])
        except (KeyError, TypeError, ValueError):
            continue  # skip anything that is not a number
        results.append({
            "test": str(item.get("test", "")).strip(),
            "value": value,
            "unit": str(item.get("unit", "")).strip(),
            "printed_range": str(item.get("printed_range", "")).strip(),
        })
    return results
