"""
RAG module — Chunking, Embeddings (OpenAI) and Vector Search (FAISS).
"""

import os
import json
import numpy as np
import faiss
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

VECTOR_STORE_FOLDER = os.path.join(os.path.dirname(__file__), 'vector_store')
EMBEDDING_MODEL = 'text-embedding-3-small'


def chunk_text(text, chunk_size=500, overlap=50):
    """Split text into overlapping chunks of approximately chunk_size characters."""
    chunks = []
    start = 0
    text = text.strip()

    while start < len(text):
        end = start + chunk_size

        # Try to break at a sentence boundary (., !, ?, \n)
        if end < len(text):
            # Look for a natural break point near the end
            break_point = -1
            for sep in ['\n\n', '\n', '. ', '! ', '? ']:
                pos = text.rfind(sep, start + chunk_size // 2, end + 50)
                if pos != -1:
                    break_point = pos + len(sep)
                    break

            if break_point > start:
                end = break_point

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        start = end - overlap
        if start < 0:
            start = 0
        # Prevent infinite loop
        if end >= len(text):
            break

    print(f"[RAG] Text chunked: {len(chunks)} chunks from {len(text)} chars")
    return chunks


def embed_chunks(chunks):
    """Generate embeddings for a list of text chunks using OpenAI API."""
    embeddings = []

    # Process in batches of 20 to avoid rate limits
    batch_size = 20
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=batch,
        )
        for item in response.data:
            embeddings.append(item.embedding)

    print(f"[RAG] Embedded {len(embeddings)} chunks (dim={len(embeddings[0])})")
    return embeddings


def build_index(chunks, embeddings):
    """Build a FAISS index from embeddings and save to disk."""
    # Convert to numpy array
    embeddings_array = np.array(embeddings, dtype='float32')

    # Create FAISS index (L2 distance)
    dimension = embeddings_array.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings_array)

    # Save index to disk
    os.makedirs(VECTOR_STORE_FOLDER, exist_ok=True)
    index_path = os.path.join(VECTOR_STORE_FOLDER, 'index.faiss')
    faiss.write_index(index, index_path)

    # Save chunks to disk (to retrieve text later)
    chunks_path = os.path.join(VECTOR_STORE_FOLDER, 'chunks.json')
    with open(chunks_path, 'w', encoding='utf-8') as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    print(f"[RAG] Index built and saved: {index.ntotal} vectors, dim={dimension}")
    return index


def load_index():
    """Load FAISS index and chunks from disk. Returns (index, chunks) or (None, None)."""
    index_path = os.path.join(VECTOR_STORE_FOLDER, 'index.faiss')
    chunks_path = os.path.join(VECTOR_STORE_FOLDER, 'chunks.json')

    if not os.path.exists(index_path) or not os.path.exists(chunks_path):
        return None, None

    index = faiss.read_index(index_path)

    with open(chunks_path, 'r', encoding='utf-8') as f:
        chunks = json.load(f)

    print(f"[RAG] Index loaded: {index.ntotal} vectors")
    return index, chunks


def search(query, top_k=4):
    """Search for the most relevant chunks given a query string."""
    index, chunks = load_index()

    if index is None or chunks is None:
        return []

    # Embed the query
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=[query],
    )
    query_embedding = np.array([response.data[0].embedding], dtype='float32')

    # Search FAISS index
    distances, indices = index.search(query_embedding, min(top_k, len(chunks)))

    results = []
    for i, idx in enumerate(indices[0]):
        if idx < len(chunks) and idx >= 0:
            results.append({
                'text': chunks[idx],
                'score': float(distances[0][i]),
            })

    print(f"[RAG] Search: {len(results)} chunks found for query: '{query[:60]}...'")
    return results


def index_document(text):
    """Full pipeline: chunk text → embed → build FAISS index."""
    chunks = chunk_text(text)

    if not chunks:
        print("[RAG] No chunks generated from text")
        return False

    embeddings = embed_chunks(chunks)
    build_index(chunks, embeddings)

    print(f"[RAG] Document indexed successfully: {len(chunks)} chunks")
    return True


def clear_index():
    """Remove FAISS index and chunks from disk."""
    index_path = os.path.join(VECTOR_STORE_FOLDER, 'index.faiss')
    chunks_path = os.path.join(VECTOR_STORE_FOLDER, 'chunks.json')

    for path in [index_path, chunks_path]:
        if os.path.exists(path):
            os.remove(path)

    print("[RAG] Index cleared")


def has_index():
    """Check if a FAISS index exists on disk."""
    index_path = os.path.join(VECTOR_STORE_FOLDER, 'index.faiss')
    chunks_path = os.path.join(VECTOR_STORE_FOLDER, 'chunks.json')
    return os.path.exists(index_path) and os.path.exists(chunks_path)
