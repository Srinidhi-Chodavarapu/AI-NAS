# app/utils/config.py
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
print(f"[DEBUG] Loaded GEMINI_API_KEY: {GEMINI_API_KEY is not None}")

# Define base directory (root of your backend)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))

# Directory for persistent Chroma vectorstore
CHROMA_PATH = os.path.join(BASE_DIR, "vectorstores")

# Directory for uploaded files
UPLOADS_PATH = os.path.join(BASE_DIR, "uploads")

# Optional: print paths to verify during startup
print(f"[CONFIG] CHROMA_PATH set to: {CHROMA_PATH}")
print(f"[CONFIG] UPLOADS_PATH set to: {UPLOADS_PATH}")
# MinIO Configuration
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "127.0.0.1:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "minioadmin")
MINIO_BUCKET_NAME = os.getenv("MINIO_BUCKET_NAME", "document-bucket")
