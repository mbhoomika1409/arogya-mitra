# backend/main.py
# Main entry point for the Arogya Mitra backend.

import os
import traceback
import uuid

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from services.extractor import extract_report
from services.explainer import classify_and_explain

DISCLAIMER = "This is guidance only, not a diagnosis. Please consult a qualified doctor."
ALLOWED_EXTENSIONS = (".pdf", ".png", ".jpg", ".jpeg")
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
UPLOAD_DIR = "uploads"

app = FastAPI(title="Arogya Mitra API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/report/upload")
async def upload_report(
    file: UploadFile = File(...),
    language: str = Form("en"),
):
    if language not in ("en", "kn", "both"):
        raise HTTPException(status_code=400, detail="Language must be en, kn, or both.")

    filename = file.filename or ""
    if not filename.lower().endswith(ALLOWED_EXTENSIONS):
        raise HTTPException(status_code=400, detail="Only PDF, PNG, or JPG files are allowed.")

    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File is too large. Maximum size is 10 MB.")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    report_id = uuid.uuid4().hex[:8]
    file_path = os.path.join(UPLOAD_DIR, f"{report_id}_{os.path.basename(filename)}")
    with open(file_path, "wb") as f:
        f.write(contents)

    try:
        extracted = extract_report(file_path)
        if not extracted:
            raise HTTPException(
                status_code=422,
                detail="No test values could be read from this file.",
            )
        results = classify_and_explain(extracted, language)

    except HTTPException:
        raise
    except Exception as e:
        # Print the real error in the terminal so we can see what went wrong
        print("\n===== REPORT PROCESSING ERROR =====")
        traceback.print_exc()
        print("===================================\n")
        raise HTTPException(
            status_code=500,
            detail=f"Could not process the report: {type(e).__name__}: {e}",
        )
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

    return {
        "report_id": report_id,
        "language": language,
        "results": results,
        "disclaimer": DISCLAIMER,
    }


# ---- Symptom checker ----
from pydantic import BaseModel
from services.symptoms import symptom_reply


class SymptomMessage(BaseModel):
    message: str
    language: str = "en"
    history: list[dict] = []


@app.post("/api/symptoms/chat")
def symptom_chat(body: SymptomMessage):
    if not body.message.strip():
        raise HTTPException(status_code=400, detail="Please describe your symptoms.")
    try:
        return symptom_reply(body.message, body.history, body.language)
    except Exception as e:
        print("SYMPTOM ERROR:", e)
        raise HTTPException(status_code=500, detail=f"Could not get a reply: {e}")
