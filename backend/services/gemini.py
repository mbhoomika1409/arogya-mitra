# backend/services/gemini.py
# Connects to Google Gemini and sends prompts.

import os
from dotenv import load_dotenv
from google import genai

# Read GEMINI_API_KEY from the .env file
load_dotenv()

# Create one client that the whole app can reuse
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Model to use. Change this if Google renames it.
MODEL_NAME = "gemini-3.5-flash-lite"

def ask_gemini(prompt: str) -> str:
    """Send a text prompt to Gemini and return the reply as plain text."""
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )
    return response.text
