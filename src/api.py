import os
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from src.memory import ChatSessionStore
from src.generator import ResponseGenerator
from src.ingest import ingest_directory

app = FastAPI(title="Hybrid RAG API", version="1.0.0")
memory_store = ChatSessionStore(max_turns=10)
generator = ResponseGenerator(prompts_dir="prompts")


class IngestRequest(BaseModel):
    data_dir: str = Field(..., description="Directory containing documents to index")


class ChatRequest(BaseModel):
    chat_id: str = Field(..., description="Unique conversation session identifier")
    query: str = Field(..., min_length=1, description="User question")
    top_k: int = Field(default=5, ge=1, le=20)


class ChatResponse(BaseModel):
    chat_id: str
    answer: str
    citations: List[Dict[str, Any]]
    related_queries: List[str]


@app.get("/health")
def health_check() -> Dict[str, str]:
    return {"status": "ok", "service": "hybrid-rag-api"}


@app.post("/ingest")
def ingest_docs(payload: IngestRequest) -> Dict[str, Any]:
    try:
        chunks_indexed = ingest_directory(payload.data_dir)
        return {"status": "indexed", "chunks_indexed": chunks_indexed}
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    history = memory_store.format_history(payload.chat_id)
    retrieved_chunks: List[Dict[str, Any]] = []

    if os.getenv("QDRANT_HOST"):
        from src.retriever import HybridRetriever

        retriever = HybridRetriever(
            host=os.getenv("QDRANT_HOST", "localhost"),
            port=int(os.getenv("QDRANT_PORT", "6333")),
            collection_name=os.getenv("QDRANT_COLLECTION", "domain_docs"),
            top_k=payload.top_k,
        )
        retrieved_chunks = retriever.retrieve(payload.query)

    prompt = generator.build_prompt(payload.query, retrieved_chunks, history)
    answer = f"Grounded response generated from {len(retrieved_chunks)} retrieved chunks."

    memory_store.add_message(payload.chat_id, "user", payload.query)
    memory_store.add_message(payload.chat_id, "assistant", answer)

    return ChatResponse(
        chat_id=payload.chat_id,
        answer=answer,
        citations=retrieved_chunks,
        related_queries=generator.suggest_related_queries(payload.query, retrieved_chunks),
    )