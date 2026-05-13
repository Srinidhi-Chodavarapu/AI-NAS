# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import file_routes

app = FastAPI(
    title="AI-NAS: Intelligent Storage and Retrieval System",
    description="A RAG-based system integrating MinIO, FastAPI, and Gemini for intelligent document retrieval.",
    version="1.0"
)
# --- MinIO webhook router ---
#from minio_integration.router import router as minio_router
#app.include_router(minio_router)

# Allow CORS (important for MERN frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(file_routes.router)

@app.get("/")
def root():
    return {"message": "AI-NAS backend is running 🚀"}
