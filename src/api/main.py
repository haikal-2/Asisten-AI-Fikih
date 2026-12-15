import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from src.config import ALLOWED_ORIGINS, FRONTEND_DIST_DIR, IS_VERCEL
from src.db.sessions import SessionRepository
from src.rag.generator import GroundedGenerativeEngine, verify_llm_health
from src.rag.pipeline import FiqhRAGPipeline
from src.schemas import (
    AskRequest,
    AskResponse,
    ChatStreamRequest,
    CitationItem,
    DalilReportRequest,
    HITLRecord,
    HITLVerifyRequest,
    SessionCreateRequest,
    SessionUpdateRequest,
)

app = FastAPI(
    title="Asisten AI Fikih Terbimbing API (Flagship V2 — Kelompok 10)",
    description=(
        "Backend FastAPI 3-Tier Agentic Hybrid RAG (ChromaDB + Multilingual-E5 + BM25 RRF), "
        "Gemini SSE Streaming, SQLite Session Persistence, dan Human-in-the-Loop (HITL) Verification."
    ),
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

pipeline = FiqhRAGPipeline()
session_repo = SessionRepository()
generative_engine = GroundedGenerativeEngine(store=pipeline.store, sessions=session_repo)

llm_diag = verify_llm_health()
print(f"[STARTUP] LLM Status: {llm_diag['status']} | {llm_diag['message']}")


def _record_v2_hitl(
    question: str,
    answer: str,
    is_fallback: bool,
    confidence_score: float,
    citations: List[CitationItem],
) -> None:
    interaction_id = f"fikih_{uuid.uuid4().hex[:10]}"
    status = "verified" if (is_fallback or confidence_score >= 0.55) else "pending_hitl"
    record = HITLRecord(
        interaction_id=interaction_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        question=question,
        answer=answer,
        is_fallback=is_fallback,
        confidence_score=confidence_score,
        verification_status=status,
        citations=citations,
    )
    logs = pipeline._load_hitl_logs()
    logs.insert(0, record.model_dump())
    pipeline._save_hitl_logs(logs[:200])


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "Asisten AI Fikih Terbimbing V2 - Kelompok 10",
        "llm": verify_llm_health(),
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
        source_filter=payload.source_filter,
        top_k=payload.top_k,
        chat_history=payload.chat_history,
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


@app.get("/api/v2/sessions")
def list_sessions(q: Optional[str] = None, pinned_only: bool = False):
    return session_repo.list_sessions(query=q, pinned_only=pinned_only)


@app.post("/api/v2/sessions")
def create_session(payload: Optional[SessionCreateRequest] = None):
    req = payload or SessionCreateRequest()
    return session_repo.create_session(title=req.title or "Percakapan Baru", seed=req.seed)


@app.get("/api/v2/sessions/{session_id}")
def get_session(session_id: str):
    sess = session_repo.get_session(session_id)
    if not sess:
        raise HTTPException(status_code=404, detail="Sesi percakapan tidak ditemukan")
    return sess


@app.patch("/api/v2/sessions/{session_id}")
def update_session(session_id: str, payload: SessionUpdateRequest):
    update_seed = "seed" in payload.model_fields_set
    updated = session_repo.update_session(
        session_id=session_id,
        title=payload.title,
        is_pinned=payload.is_pinned,
        seed=payload.seed,
        update_seed=update_seed,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Sesi percakapan tidak ditemukan")
    return updated


@app.delete("/api/v2/sessions/{session_id}")
def delete_session(session_id: str):
    ok = session_repo.delete_session(session_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Sesi percakapan tidak ditemukan")
    return {"deleted": True, "session_id": session_id}


@app.post("/api/v2/chat/stream")
def chat_stream(payload: ChatStreamRequest):
    event_gen = generative_engine.stream_chat(
        message=payload.message,
        session_id=payload.session_id,
        source_filter=payload.source_filter,
        seed=payload.seed,
        regenerate=payload.regenerate,
        client_history=payload.history,
        hitl_callback=_record_v2_hitl,
    )
    return StreamingResponse(
        event_gen,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/api/v2/feedback")
def report_dalil_error(payload: DalilReportRequest):
    saved = session_repo.add_dalil_report(
        reason=payload.reason,
        details=payload.details or "",
        session_id=payload.session_id,
        message_id=payload.message_id,
    )
    return {"recorded": True, "report": saved}


# Serve built React SPA directly in single-container local/Docker mode;
# on Vercel Services, the dedicated `frontend` service serves static assets and SPA routes.
if not IS_VERCEL and FRONTEND_DIST_DIR.is_dir():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="frontend-assets")

    _dist_root = FRONTEND_DIST_DIR.resolve()
    _index_html = _dist_root / "index.html"

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith(("api/", "docs", "redoc", "openapi.json", "health")):
            raise HTTPException(status_code=404, detail="Endpoint tidak ditemukan")
        if full_path:
            candidate = (_dist_root / full_path).resolve()
            if str(candidate).startswith(str(_dist_root)) and candidate.is_file():
                return FileResponse(str(candidate))
        return FileResponse(str(_index_html))
