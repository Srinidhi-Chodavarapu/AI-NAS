# app/routes/file_routes.py
from fastapi import APIRouter, UploadFile, File, HTTPException, Request
from fastapi.responses import JSONResponse
import os
import threading
import json

router = APIRouter(prefix="/api", tags=["File Operations"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

from app.services import rag_handler
from app.utils.minio_client import upload_to_minio, download_file_from_minio


# ---------------------- LOCAL FILE UPLOAD ----------------------
@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Uploads file locally and starts background embedding creation.
       Also uploads file to MinIO for persistence and uniform access."""
    if not file.filename.endswith((".pdf", ".docx", ".txt")):
        raise HTTPException(status_code=400, detail="Unsupported file format.")

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    rag_handler.CURRENT_FILE = file.filename  # track active file

    def process_file():
        from app.services.file_handler import extract_text_from_file
        from app.services.embeddings_handler import create_vectorstore

        text = extract_text_from_file(file_path)

        # Upload to MinIO (optional but recommended)
        upload_to_minio(file_path, file.filename)

        # Build MinIO URL (if applicable)
        minio_url = f"http://127.0.0.1:9000/ai-nas-bucket/{file.filename}"

        # Create embeddings
        create_vectorstore(text, file.filename, minio_url=minio_url)

    threading.Thread(target=process_file, daemon=True).start()
    return JSONResponse(content={"message": "File uploaded successfully.", "filename": file.filename})


# ---------------------- ASK QUERY ----------------------
@router.post("/ask")
async def ask_question(payload: dict):
    """Handles user queries using RAG."""
    question = payload.get("query")
    if not question:
        raise HTTPException(status_code=400, detail="Query is required.")

    answer = rag_handler.rag_chain(question)
    return {"answer": answer}


# ---------------------- MINIO EVENT WEBHOOK ----------------------
@router.post("/minio-event")
async def minio_event_listener(request: Request):
    """Triggered automatically by MinIO on new uploads.
       Downloads file, extracts text, and creates embeddings."""
    try:
        payload = await request.json()
        print(f"[EVENT] MinIO webhook triggered:\n{json.dumps(payload, indent=2)}")

        for record in payload.get("Records", []):
            bucket = record["s3"]["bucket"]["name"]
            object_key = record["s3"]["object"]["key"]

            def process_event():
                from app.services.file_handler import extract_text_from_file
                from app.services.embeddings_handler import create_vectorstore

                # 1️⃣ Download file locally
                local_path = download_file_from_minio(bucket, object_key)
                # 2️⃣ Extract text
                text = extract_text_from_file(local_path)
                # 3️⃣ Build clean filename (without extension)
                filename = os.path.splitext(os.path.basename(object_key))[0]
                # 4️⃣ Create embeddings with direct MinIO link
                minio_url = f"http://127.0.0.1:9000/{bucket}/{object_key}"
                create_vectorstore(text, filename, minio_url=minio_url)
                print(f"[INFO] Auto-embedded MinIO file: {filename}")

            threading.Thread(target=process_event, daemon=True).start()

        return {"message": "Webhook received successfully."}

    except Exception as e:
        print(f"[ERROR] MinIO event handling failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
    # app/routes/file_routes.py
@router.get("/files")
async def list_uploaded_files():
    files = []
    upload_dir = "uploads"
    for fname in os.listdir(upload_dir):
        path = os.path.join(upload_dir, fname)
        if os.path.isfile(path):
            files.append({
                "name": fname,
                "size": f"{os.path.getsize(path) // 1024} KB",
                "url": f"http://127.0.0.1:9000/document-bucket/{fname}"  # MinIO URL
            })
    return {"files": files}

