# rag_engine.py
import os
import pickle
import numpy as np
from config import (
    GROQ_API_KEY, GROQ_MODEL, EMBEDDING_MODEL,
    VECTOR_STORE_PATH, TOP_K_RESULTS, SYSTEM_PROMPT, CHUNK_SIZE, CHUNK_OVERLAP
)

# ── Lazy imports (speeds up startup) ─────────────────────
_embedder = None
_index = None
_chunks = None


# ═══════════════════════════════════════════════════════════
#  EMBEDDING
# ═══════════════════════════════════════════════════════════

def get_embedder():
    global _embedder
    if _embedder is None:
        from sentence_transformers import SentenceTransformer
        print(f"🔄 Loading embedding model: {EMBEDDING_MODEL}")
        _embedder = SentenceTransformer(EMBEDDING_MODEL)
        print("✅ Embedding model loaded")
    return _embedder


def embed_texts(texts: list[str]) -> np.ndarray:
    embedder = get_embedder()
    return embedder.encode(texts, show_progress_bar=True, batch_size=64)


# ═══════════════════════════════════════════════════════════
#  VECTOR STORE (FAISS)
# ═══════════════════════════════════════════════════════════

def build_vector_store(documents: list[str]):
    """
    Embed all documents and store them in a FAISS index.
    Saves index + chunks to disk for reuse.
    """
    import faiss

    print(f"🔄 Embedding {len(documents)} product chunks...")
    embeddings = embed_texts(documents)

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings.astype("float32"))

    # Save to disk
    os.makedirs(os.path.dirname(VECTOR_STORE_PATH), exist_ok=True)
    faiss.write_index(index, VECTOR_STORE_PATH + ".index")
    with open(VECTOR_STORE_PATH + "_chunks.pkl", "wb") as f:
        pickle.dump(documents, f)

    print(f"✅ Vector store built and saved ({len(documents)} vectors, dim={dimension})")
    return index, documents


def load_vector_store():
    """Load FAISS index and chunks from disk."""
    import faiss
    index_path = VECTOR_STORE_PATH + ".index"
    chunks_path = VECTOR_STORE_PATH + "_chunks.pkl"

    if not os.path.exists(index_path) or not os.path.exists(chunks_path):
        return None, None

    index = faiss.read_index(index_path)
    with open(chunks_path, "rb") as f:
        chunks = pickle.load(f)

    print(f"✅ Vector store loaded ({len(chunks)} chunks)")
    return index, chunks


def vector_store_exists():
    return (
        os.path.exists(VECTOR_STORE_PATH + ".index") and
        os.path.exists(VECTOR_STORE_PATH + "_chunks.pkl")
    )


def get_or_build_vector_store(documents=None):
    """Load from disk if available, else build from documents."""
    global _index, _chunks

    if _index is not None:
        return _index, _chunks

    if vector_store_exists():
        _index, _chunks = load_vector_store()
        return _index, _chunks

    if documents is None:
        raise ValueError("No vector store found and no documents provided to build one.")

    _index, _chunks = build_vector_store(documents)
    return _index, _chunks


# ═══════════════════════════════════════════════════════════
#  RETRIEVAL
# ═══════════════════════════════════════════════════════════

def retrieve(query: str, k: int = TOP_K_RESULTS) -> list[str]:
    """Find top-k most relevant product chunks for a query."""
    index, chunks = get_or_build_vector_store()

    query_vec = embed_texts([query]).astype("float32")
    distances, indices = index.search(query_vec, k)

    results = []
    for i, idx in enumerate(indices[0]):
        if idx < len(chunks):
            results.append(chunks[idx])

    return results


# ═══════════════════════════════════════════════════════════
#  GENERATION (Groq LLM)
# ═══════════════════════════════════════════════════════════

def generate_response(query: str, chat_history: list[dict] = None) -> str:
    """
    Full RAG pipeline:
    1. Retrieve relevant product chunks
    2. Build prompt with context
    3. Call Groq LLM
    4. Return answer
    """
    if not GROQ_API_KEY:
        return "⚠️ GROQ_API_KEY is not set. Please add it to your .env file."

    # Step 1: Retrieve context
    context_chunks = retrieve(query)
    context = "\n\n---\n\n".join(context_chunks)

    # Step 2: Build messages
    messages = []

    # Add chat history for multi-turn conversation
    if chat_history:
        for msg in chat_history[-6:]:  # last 3 exchanges
            messages.append(msg)

    # Add current query with context
    user_message = f"""Based on the following product catalog information, answer the customer's question.

PRODUCT CONTEXT:
{context}

CUSTOMER QUESTION: {query}

Answer helpfully and concisely. If the answer isn't in the context, say so and offer to escalate."""

    messages.append({"role": "user", "content": user_message})

    # Step 3: Call Groq
    from groq import Groq
    client = Groq(api_key=GROQ_API_KEY)

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            *messages
        ],
        temperature=0.3,
        max_tokens=512,
    )

    return response.choices[0].message.content


def should_escalate(query: str) -> bool:
    """
    Simple rule-based check: should this query go to a human agent?
    """
    escalation_keywords = [
        "refund", "return", "complaint", "broken", "damaged",
        "lawsuit", "legal", "fraud", "scam", "angry", "furious",
        "speak to human", "talk to agent", "real person", "manager",
        "urgent", "emergency"
    ]
    query_lower = query.lower()
    return any(kw in query_lower for kw in escalation_keywords)