from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from src.rag.pipeline import FiqhRAGPipeline
from src.schemas import AskRequest, AskResponse, HITLRecord, HITLVerifyRequest

app = FastAPI(
    title="Asisten AI Fikih Terbimbing API (Kelompok 10)",
    description=(
        "Backend FastAPI Hybrid RAG (ChromaDB + BM25) dengan Source Citation Tracking, "
        "Anti-Hallucination Safe Fallback, dan Human-in-the-Loop (HITL) Verification."
    ),
    version="0.2.0-milestone2",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = FiqhRAGPipeline()


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "Asisten AI Fikih Terbimbing - Kelompok 10",
        "corpus": pipeline.store.stats(),
    }


@app.get("/api/v1/corpus/stats")
def corpus_stats():
    return pipeline.store.stats()


@app.post("/api/v1/ask", response_model=AskResponse)
def ask_fikih(payload: AskRequest):
    return pipeline.ask(
        question=payload.question,
        topic_filter=payload.topic_filter,
        top_k=payload.top_k,
    )


@app.get("/api/v1/hitl/queue", response_model=List[HITLRecord])
def get_hitl_queue(status: Optional[str] = None):
    return pipeline.list_hitl_queue(status_filter=status)


@app.post("/api/v1/hitl/verify", response_model=HITLRecord)
def verify_hitl_item(payload: HITLVerifyRequest):
    updated = pipeline.verify_hitl(payload)
    if updated is None:
        raise HTTPException(status_code=404, detail="interaction_id tidak ditemukan")
    return updated
