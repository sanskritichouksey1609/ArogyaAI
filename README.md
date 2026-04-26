<<<<<<< HEAD
# ArogyaAI

An AI-powered multimodal health assistant built with FastAPI, LangChain, Qdrant, and Streamlit. It helps users understand their symptoms, interpret medical reports, and get short OTC medicine course recommendations.

---

## Features

- **Symptom Checker** — Describe symptoms and get AI-powered insights backed by a medical knowledge base (RAG)
- **Report and Prescription Analyzer** — Ask questions about your medical reports in plain language, or upload an image of a prescription for vision-based analysis
- **Medicine Advisor** — Describe your condition and get a 2-3 day OTC medicine course enriched with real FDA drug data

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI + Uvicorn |
| LLM | Gemini 2.5 Flash (Google) |
| Embeddings | gemini-embedding-001 (3072-dim) |
| Vector DB | Qdrant (in-memory, no Docker) |
| RAG Framework | LangChain LCEL |
| PDF Parsing | pypdf |
| Medicine Data | OpenFDA API |

---

## Project Structure

```
arogyaai/
├── backend/
│   ├── main.py               # FastAPI entry point, startup PDF ingestion
│   ├── rag/
│   │   ├── chains.py         # LangChain LCEL RAG chains
│   │   └── vector_store.py   # Qdrant client, embeddings, retriever
│   ├── routers/
│   │   ├── symptoms.py       # /symptoms/chat endpoint
│   │   ├── reports.py        # /reports/chat and /reports/analyze-image endpoints
│   │   └── medicines.py      # /medicines/suggest and /medicines/search endpoints
│   └── utils/
│       └── pdf_loader.py     # PDF reading and chunking
├── data/
│   ├── symptoms.pdf          # Symptoms knowledge base
│   └── reports.pdf           # Medical reports knowledge base
├── frontend/
│   └── app.py                # Streamlit UI
├── .env                      # API keys (not committed)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd arogyaai
```

### 2. Create and activate virtual environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the `arogyaai/` folder:

```
GEMINI_API_KEY=your_gemini_api_key_here
```

Get your Gemini API key from: https://aistudio.google.com/app/apikey

> Make sure the key is from a **new Google Cloud project** to avoid free tier quota issues.

---

## Running the App

### Terminal 1 — Start the backend

```bash
cd arogyaai
venv\Scripts\activate
uvicorn backend.main:app --reload --port 8000
```

On startup you will see:

```
[ArogyaAI] Loading 'symptoms.pdf' into 'symptoms' ...
[ArogyaAI] Ready — 11 chunks in 'symptoms'.
[ArogyaAI] Loading 'reports.pdf' into 'reports' ...
[ArogyaAI] Ready — 4 chunks in 'reports'.
```

### Terminal 2 — Start the frontend

```bash
cd arogyaai
venv\Scripts\activate
streamlit run frontend/app.py
```

Open your browser at: http://localhost:8501

---

## How It Works

### RAG Pipeline (Symptoms and Reports)

```
PDF → chunking (800 chars, 100 overlap)
    → gemini-embedding-001 (3072-dim vectors)
    → stored in Qdrant in-memory

User query → embed query
           → cosine similarity search (top 4 chunks)
           → fill prompt template with context
           → gemini-2.5-flash generates answer
```

### Medicine Advisor

```
User describes symptoms
    → Gemini generates OTC medicine suggestions (JSON)
    → Each medicine enriched with OpenFDA label data
    → Returned with dosage, duration, warnings, disclaimer
```

### Image Analysis (Reports)

```
User uploads prescription/report image
    → base64 encoded and sent to backend
    → gemini-2.5-flash (multimodal) reads image + question
    → Returns plain language explanation
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/symptoms/chat` | Symptom RAG chat |
| POST | `/reports/chat` | Report RAG chat |
| POST | `/reports/analyze-image` | Vision-based image analysis |
| POST | `/medicines/suggest` | OTC medicine recommendations |
| GET | `/medicines/search?drug_name=` | OpenFDA drug search |

---

## Notes

- PDFs in `data/` are auto-ingested on every server startup — no manual upload needed
- Qdrant runs fully in-memory — no Docker or external server required
- The `.env` file is gitignored — never commit your API key
=======
# ArogyaAI
>>>>>>> eaf848937d7afbf4f7ff1d9c5883ca56c332709e
