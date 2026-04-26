import os
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from langchain_qdrant import QdrantVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document

VECTOR_SIZE = 3072  # gemini-embedding-001

# ── Single in-memory client — no file locking, no Docker needed ───────────────
_client: QdrantClient | None = None
_ingested: set[str] = set()   # track which collections already have data


def get_client() -> QdrantClient:
    global _client
    if _client is None:
        _client = QdrantClient(":memory:")
    return _client


def _ensure_collection(name: str):
    client = get_client()
    existing = [c.name for c in client.get_collections().collections]
    if name not in existing:
        client.create_collection(
            collection_name=name,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )


def get_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=os.getenv("GEMINI_API_KEY"),
    )


def ingest_documents(docs: list[Document], collection: str) -> int:
    _ensure_collection(collection)
    store = QdrantVectorStore(
        client=get_client(),
        collection_name=collection,
        embedding=get_embeddings(),
    )
    store.add_documents(docs)
    _ingested.add(collection)
    return len(docs)


def collection_count(collection: str) -> int:
    try:
        _ensure_collection(collection)
        return get_client().count(collection_name=collection).count
    except Exception:
        return 0


def get_retriever(collection: str, k: int = 4):
    _ensure_collection(collection)
    store = QdrantVectorStore(
        client=get_client(),
        collection_name=collection,
        embedding=get_embeddings(),
    )
    return store.as_retriever(search_kwargs={"k": k})
