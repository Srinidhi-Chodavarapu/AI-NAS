from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import os
import pickle

MODEL = SentenceTransformer("all-MiniLM-L6-v2")
VECTOR_DIR = "vectorstores"
os.makedirs(VECTOR_DIR, exist_ok=True)

def chunk_text(text, chunk_size=500):
    words = text.split()
    return [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]

def create_vectorstore(text, filename, minio_url=None):
    """Create FAISS index + metadata (chunks, source, minio_url)."""
    chunks = chunk_text(text)
    if not chunks:
        print(f"[WARN] No text chunks for {filename}")
        return

    embeddings = MODEL.encode(chunks)
    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(np.array(embeddings, dtype=np.float32))

    faiss.write_index(index, os.path.join(VECTOR_DIR, f"{filename}.index"))

    metadata = {"chunks": chunks, "source": filename, "minio_url": minio_url}
    with open(os.path.join(VECTOR_DIR, f"{filename}_meta.pkl"), "wb") as f:
        pickle.dump(metadata, f)

    print(f"[INFO] Vectorstore created for: {filename}")
    if minio_url:
        print(f"[INFO] Linked MinIO URL: {minio_url}")

def retrieve_similar_chunks(question, top_k=8):
    """Global search across all indexes; returns top_k globally with metadata."""
    files = [f[:-6] for f in os.listdir(VECTOR_DIR) if f.endswith(".index")]
    if not files:
        return []

    q_emb = MODEL.encode([question])
    results = []

    for base in files:
        try:
            idx = faiss.read_index(os.path.join(VECTOR_DIR, f"{base}.index"))
            with open(os.path.join(VECTOR_DIR, f"{base}_meta.pkl"), "rb") as f:
                meta = pickle.load(f)
            chunks = meta["chunks"]
            minio_url = meta.get("minio_url")

            dists, inds = idx.search(np.array(q_emb, dtype=np.float32), top_k)
            for i, dist in zip(inds[0], dists[0]):
                if 0 <= i < len(chunks):
                    results.append({
                        "chunk": chunks[i],
                        "score": float(dist),
                        "source": meta["source"],
                        "minio_url": minio_url
                    })
        except Exception as e:
            print(f"[WARN] Skipping {base}: {e}")

    results.sort(key=lambda x: x["score"])
    return results[:top_k]
