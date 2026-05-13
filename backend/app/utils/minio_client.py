from minio import Minio
import os
from datetime import timedelta
from app.utils.config import (
    MINIO_ENDPOINT, MINIO_ACCESS_KEY, MINIO_SECRET_KEY, MINIO_BUCKET_NAME
)

# Toggle to disable MinIO quickly if needed
USE_MINIO = True

minio_client = None
if USE_MINIO:
    try:
        minio_client = Minio(
            MINIO_ENDPOINT,
            access_key=MINIO_ACCESS_KEY,
            secret_key=MINIO_SECRET_KEY,
            secure=False,  # set True if using HTTPS
        )
        try:
            if not minio_client.bucket_exists(MINIO_BUCKET_NAME):
                minio_client.make_bucket(MINIO_BUCKET_NAME)
                print(f"[INFO] Created bucket: {MINIO_BUCKET_NAME}")
            else:
                print(f"[INFO] Bucket exists: {MINIO_BUCKET_NAME}")
        except Exception as e:
            print(f"[WARN] Could not verify bucket: {e}")
    except Exception as e:
        print(f"[WARN] MinIO unavailable: {e}")
        minio_client = None
else:
    print("[INFO] MinIO disabled; using local storage paths only.")

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def upload_to_minio(local_file_path: str, object_name: str):
    if not minio_client:
        return False
    if not os.path.exists(local_file_path):
        print(f"[ERROR] File not found: {local_file_path}")
        return False
    try:
        minio_client.fput_object(MINIO_BUCKET_NAME, object_name, local_file_path)
        print(f"[MINIO] Uploaded: {object_name}")
        return True
    except Exception as e:
        print(f"[ERROR] MinIO upload failed: {e}")
        return False

def download_file_from_minio(bucket_name: str, object_key: str) -> str:
    """Download an object to local downloads/ and return local path."""
    if not minio_client:
        raise RuntimeError("MinIO client not initialized.")
    local_path = os.path.join(DOWNLOAD_DIR, os.path.basename(object_key))
    minio_client.fget_object(bucket_name, object_key, local_path)
    print(f"[MINIO] Downloaded: {object_key} -> {local_path}")
    return local_path

def get_minio_url(object_name: str) -> str | None:
    """Return a temporary presigned URL if MinIO is active."""
    if not minio_client:
        return None
    try:
        url = minio_client.presigned_get_object(
            MINIO_BUCKET_NAME,
            object_name,
            expires=timedelta(hours=1)
        )
        print(f"[MINIO] Generated presigned URL for {object_name}: {url.split('?')[0]}")
        return url
    except Exception as e:
        print(f"[ERROR] Presign failed: {e}")
        return None
