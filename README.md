# Hybrid RAG API

A modular Retrieval-Augmented Generation (RAG) backend built with **FastAPI**, **LlamaIndex**, and **Qdrant**, featuring per-session conversation memory, externalized prompt templates, source citations, and follow-up query generation.

## Architecture

```text
Documents ──► SentenceSplitter ──► Qdrant Vector Store
                                          │
User Query ──► ChatSessionStore ──► HybridRetriever ──► ResponseGenerator ──► FastAPI JSON