"""
vector_store.py — FAISS index over hotel KB.
Embeddings: Gemini models/text-embedding-004 (multilingual, 768-dim).
Search: FAISS IndexFlatIP (cosine similarity via inner product on normalised vecs).
Real vector search — the full KB is NEVER dumped into the generation prompt.
"""

import os
import sys
import pickle
import numpy as np
import faiss
import google.generativeai as genai
from knowledge_base import KB_DOCUMENTS

# Configure stdout to use UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

def load_dotenv():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    env_path = os.path.join(base_dir, ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    v = v.strip().strip('"').strip("'")
                    os.environ[k.strip()] = v

# Load environment variables
load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(BASE_DIR, "hotel_faiss.index")
META_PATH  = os.path.join(BASE_DIR, "hotel_faiss_meta.pkl")

# Gemini gemini-embedding-2 returns 3072-dimensional vectors
EMBEDDING_DIM = 3072

_index    = None
_meta     = None


def _normalise(mat: np.ndarray) -> np.ndarray:
    if len(mat.shape) == 1:
        norm = np.linalg.norm(mat)
        if norm == 0:
            return mat
        return mat / norm
    else:
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return mat / norms


def build_index(force: bool = False) -> None:
    if (
        not force
        and os.path.exists(INDEX_PATH)
        and os.path.exists(META_PATH)
    ):
        print("[VectorStore] Index already exists — skipping rebuild.")
        return

    key = os.getenv("GEMINI_API_KEY", "")
    if not key:
        print("[VectorStore] ERROR: Set GEMINI_API_KEY environment variable to build index.")
        raise ValueError("GEMINI_API_KEY environment variable is not set.")
    genai.configure(api_key=key)

    texts = [doc["text"] for doc in KB_DOCUMENTS]
    n_docs = len(texts)
    print(f"[VectorStore] Generating Gemini embeddings (dim={EMBEDDING_DIM}) for {n_docs} documents …")

    # Get embeddings for all texts in batch
    response = genai.embed_content(
        model="models/gemini-embedding-2",
        content=texts,
        task_type="retrieval_document",
    )
    embeddings = np.array(response['embedding'], dtype=np.float32)
    embeddings = _normalise(embeddings)

    index = faiss.IndexFlatIP(EMBEDDING_DIM)
    index.add(embeddings)

    # Ensure output directory exists
    os.makedirs(os.path.dirname(INDEX_PATH), exist_ok=True)

    faiss.write_index(index, INDEX_PATH)
    with open(META_PATH, "wb") as f:
        pickle.dump(KB_DOCUMENTS, f)

    print(f"[VectorStore] Built FAISS index: {index.ntotal} vectors, dim={EMBEDDING_DIM}.")

    global _index, _meta
    _index, _meta = index, list(KB_DOCUMENTS)


def load_index() -> None:
    global _index, _meta
    if _index is not None:
        return
    if not os.path.exists(INDEX_PATH) or not os.path.exists(META_PATH):
        build_index()
    _index = faiss.read_index(INDEX_PATH)
    with open(META_PATH, "rb") as f:
        _meta = pickle.load(f)
    print(f"[VectorStore] Loaded FAISS index ({_index.ntotal} vectors).")


def retrieve(query: str, top_k: int = 4) -> list:
    """Return top_k most relevant KB chunks for *query*."""
    load_index()

    key = os.getenv("GEMINI_API_KEY", "")
    if not key:
        print("[VectorStore] ERROR: Set GEMINI_API_KEY environment variable to search index.")
        raise ValueError("GEMINI_API_KEY environment variable is not set.")
    genai.configure(api_key=key)

    # Get query embedding
    response = genai.embed_content(
        model="models/gemini-embedding-2",
        content=query,
        task_type="retrieval_query",
    )
    q_emb = np.array(response['embedding'], dtype=np.float32)

    # Reshape 1D vector to 2D matrix (1, dim) for FAISS
    if len(q_emb.shape) == 1:
        q_emb = np.expand_dims(q_emb, axis=0)

    q_emb = _normalise(q_emb)

    scores, indices = _index.search(q_emb, top_k)
    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        doc = dict(_meta[idx])
        doc["score"] = float(score)
        results.append(doc)
    return results


if __name__ == "__main__":
    import sys
    # Make sure we have the api key if running directly
    if not os.getenv("GEMINI_API_KEY"):
        print("ERROR: Set GEMINI_API_KEY environment variable to run smoke tests.")
        sys.exit(1)

    build_index(force=True)
    print("\n--- Smoke tests ---")
    for q in [
        "What time is checkout?",
        "Is there a swimming pool?",
        "Can I bring my pet?",
        "What does a room cost per night?",
        "क्या यहाँ स्विमिंग पूल है?",
    ]:
        hits = retrieve(q, top_k=3)
        print(f"\nQ: {q}")
        for h in hits:
            print(f"  [{h['score']:.3f}] ({h['category']}) {h['text'][:90]}…")
