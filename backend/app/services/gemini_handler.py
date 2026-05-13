# app/services/gemini_handler.py
import os
import google.generativeai as genai
from app.utils.config import GEMINI_API_KEY

# 🔥 Force disable GCP ADC lookups
os.environ.pop("GOOGLE_APPLICATION_CREDENTIALS", None)
os.environ["GOOGLE_API_KEY"] = GEMINI_API_KEY  # ensure the SDK sees this explicitly
os.environ["GENAI_API_KEY"] = GEMINI_API_KEY   # backup for newer SDK versions

def initialize_gemini(model_name: str = "gemini-2.5-flash"):
    """Initialize Gemini model client using explicit API key."""
    if not GEMINI_API_KEY:
        raise ValueError("❌ GEMINI_API_KEY not found in environment variables.")
    
    # 🔒 Explicitly configure Gemini using the key — prevents fallback to ADC
    genai.configure(api_key=GEMINI_API_KEY)

    try:
        model = genai.GenerativeModel(model_name)
        print("[INFO] Gemini initialized successfully with API key ✅")
        return model
    except Exception as e:
        print(f"[ERROR] Failed to initialize Gemini: {e}")
        raise

def generate_response(prompt: str, model_name: str = "gemini-2.5-flash") -> str:
    """Generates a response using Gemini."""
    try:
        model = initialize_gemini(model_name)
        response = model.generate_content(prompt)
        return getattr(response, "text", "No text response.")
    except Exception as e:
        print(f"[ERROR] Gemini API call failed: {e}")
        return "Sorry, I couldn’t process that right now."
