# Hybrid RAG API

A modular Retrieval-Augmented Generation (RAG) backend built with **Python**, **FastAPI**, **LlamaIndex**, and **Qdrant**. It supports document ingestion and chunking, dense vector retrieval with relevance reranking, multi-turn per-session memory (`chat_id`), externalized prompt templates, source citations, related query suggestions, and structured request telemetry.

## System Architecture

```text
Documents ──► SentenceSplitter ──► Qdrant Vector Store ──► Reranker
                                                              │
User Query ──► Guardrail / Router ──► ChatSessionStore ──► Prompt Engine ──► FastAPI Response
```

## Key Features

- **Document Ingestion Pipeline (`src/ingest.py`):** Loads source documents, splits text into overlapping chunks with source metadata, and indexes embeddings into Qdrant collections.
- **Retrieval & Reranking (`src/retriever.py`, `src/reranker.py`):** Retrieves top-$k$ candidate passages from Qdrant and ranks the highest-relevance context blocks for answer synthesis.
- **Session Memory (`src/memory.py`):** Tracks per-`chat_id` conversation history and compresses older turns to preserve context within token budgets.
- **Externalized Prompt Registry (`prompts/`):** Separates QA grounding, citation formatting, history summarization, intent routing, and safety checks into `.prompt` templates.
- **API & Telemetry (`src/api.py`, `src/telemetry.py`):** Exposes `/health`, `/ingest`, and `/chat` endpoints with Pydantic schemas, source citations, follow-up queries, and latency logging.

## Project Structure

```text
├── .github/workflows/ci.yml
├── config/
│   └── config.yaml.example
├── prompts/
│   ├── qa_template.prompt
│   ├── citation_template.prompt
│   ├── history_summarizer.prompt
│   ├── greeting_classifier.prompt
│   └── profanity_filter.prompt
├── src/
│   ├── __init__.py
│   ├── api.py
│   ├── generator.py
│   ├── ingest.py
│   ├── memory.py
│   ├── reranker.py
│   ├── retriever.py
│   └── telemetry.py
├── tests/
│   └── test_api.py
├── .env.example
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

## API Reference

### `GET /health`
Returns service health status.

```json
{
  "status": "ok",
  "service": "hybrid-rag-api"
}
```

### `POST /ingest`
Indexes documents from a directory into Qdrant.

**Request:**
```json
{
  "data_dir": "./data/docs"
}
```

**Response:**
```json
{
  "status": "indexed",
  "chunks_indexed": 128
}
```

### `POST /chat`
Generates a context-grounded response with citations and suggested follow-up questions.

**Request:**
```json
{
  "chat_id": "conv-001",
  "query": "What are the main chunking parameters?",
  "top_k": 5
}
```

**Response:**
```json
{
  "chat_id": "conv-001",
  "answer": "Chunks are split with configurable size and overlap in config/config.yaml.example.",
  "citations": [],
  "related_queries": [
    "What background concepts relate to What are the main chunking parameters?"
  ]
}
```

## Configuration & Deployment

Copy `.env.example` to `.env` and configure `QDRANT_HOST`, `QDRANT_PORT`, `QDRANT_COLLECTION`, and `LLM_API_KEY`. The service includes a multi-stage-ready `Dockerfile` exposing port `8000` via `uvicorn`.