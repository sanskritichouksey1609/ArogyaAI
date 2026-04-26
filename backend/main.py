import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import symptoms, reports, medicines
from .rag.vector_store import collection_count, ingest_documents
from .utils.pdf_loader import load_pdf

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

PDF_MAP = {
    "symptoms": "symptoms.pdf",
    "reports":  "reports.pdf",
}


def _auto_ingest():
    """Load PDFs from data/ into in-memory Qdrant on every startup."""
    for collection, filename in PDF_MAP.items():
        pdf_path = os.path.join(DATA_DIR, filename)

        if not os.path.exists(pdf_path):
            print(f"[ArogyaAI] WARNING: '{filename}' not found in data/ — skipping '{collection}'.")
            continue

        print(f"[ArogyaAI] Loading '{filename}' into '{collection}' ...")
        docs = load_pdf(pdf_path, source_tag=collection)
        count = ingest_documents(docs, collection)
        print(f"[ArogyaAI] Ready — {count} chunks in '{collection}'.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    _auto_ingest()
    yield


app = FastAPI(title="ArogyaAI API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(symptoms.router)
app.include_router(reports.router)
app.include_router(medicines.router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "ArogyaAI"}
