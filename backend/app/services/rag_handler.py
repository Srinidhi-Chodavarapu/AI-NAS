# app/services/rag_handler.py
import os
import numpy as np
import faiss
import pickle
from sentence_transformers import SentenceTransformer
from app.services.gemini_handler import generate_response

VECTOR_DIR = "vectorstores"
MODEL = SentenceTransformer("all-MiniLM-L6-v2")


def load_all_vectorstores():
    """Loads all FAISS indexes and metadata (chunks + MinIO URLs) from vectorstores folder."""
    vectorstores = []
    for file in os.listdir(VECTOR_DIR):
        if file.endswith(".index"):
            base_name = file[:-6]
            index_path = os.path.join(VECTOR_DIR, file)
            meta_path = os.path.join(VECTOR_DIR, f"{base_name}_meta.pkl")

            if not os.path.exists(meta_path):
                continue

            try:
                index = faiss.read_index(index_path)
                with open(meta_path, "rb") as f:
                    metadata = pickle.load(f)

                chunks = metadata.get("chunks", [])
                minio_url = metadata.get("minio_url")
                vectorstores.append({
                    "file": base_name,
                    "index": index,
                    "chunks": chunks,
                    "minio_url": minio_url
                })
            except Exception as e:
                print(f"[WARN] Failed to load vectorstore for {base_name}: {e}")
    return vectorstores


def rag_chain(question: str, top_n: int = 8):
    """
    Enhanced RAG pipeline:
    - Searches all FAISS vectorstores.
    - Finds globally top-N most similar chunks.
    - Sends combined context to Gemini for reasoning.
    """
    try:
        vectorstores = load_all_vectorstores()
        if not vectorstores:
            print("[WARN] No vectorstores found.")
            return {"answer": "No document embeddings available.", "sources": []}

        print(f"[INFO] Loaded {len(vectorstores)} vectorstores for global search.")

        query_embedding = MODEL.encode([question])
        all_results = []

        # 🔍 Search across all vectorstores
        for vs in vectorstores:
            if len(vs["chunks"]) == 0:
                continue

            distances, indices = vs["index"].search(np.array(query_embedding, dtype=np.float32), top_n)
            for i, score in zip(indices[0], distances[0]):
                if 0 <= i < len(vs["chunks"]):
                    all_results.append({
                        "chunk": vs["chunks"][i],
                        "score": float(score),
                        "file": vs["file"],
                        "minio_url": vs["minio_url"]
                    })

        if not all_results:
            print("[WARN] No relevant chunks found.")
            return {"answer": "No relevant information found in any document.", "sources": []}

        # 🧠 Sort globally by similarity (lower distance = more similar)
        all_results = sorted(all_results, key=lambda x: x["score"])[:top_n]

        # 🧩 Combine context
        context = "\n\n".join([r["chunk"] for r in all_results])

        # 📂 Track unique file sources with MinIO URLs
        unique_files = []
        seen = set()
        for r in all_results:
            if r["file"] not in seen:
                seen.add(r["file"])
                unique_files.append({
                    "file": r["file"],
                    "url": r["minio_url"]
                })

        # 🧾 Build Gemini prompt
        prompt = f"""
        You are an intelligent assistant.
        Use the context below, aggregated from multiple documents, to answer the user's question concisely.

        Context:
        {context}

        Question:
        {question}

        Provide a helpful, accurate, and well-structured answer with references to documents when relevant.
        """

        print(f"[INFO] Sending globally aggregated prompt to Gemini model...")
        answer = generate_response(prompt)

        print("[INFO] Gemini generated response successfully.")
        return {"answer": answer, "sources": unique_files}

    except Exception as e:
        print(f"[ERROR] Global RAG failed: {e}")
        return {"error": f"RAG process failed: {e}"}
