from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class CorpusChunk(BaseModel):
    chunk_id: str = Field(..., description="Pengenal unik potongan teks")
    source_type: Literal["fatwa_mui", "dsn_mui", "kitab_kuning", "tafsir"]
    title: str
    reference_number: str
    author_or_issuer: str
    year: int
    topic_category: str
    verification_status: Literal["verified", "pending_hitl"] = "verified"
    source_url: str
    content_text: str


class CitationItem(BaseModel):
    chunk_id: str
    source_type: str
    title: str
    reference_number: str
    author_or_issuer: str
    year: int
    topic_category: str
    source_url: str
    excerpt: str
    score: float


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=1000)
    topic_filter: Optional[str] = Field(default=None, description="Opsional: ibadah, muamalah, etika")
    top_k: int = Field(default=4, ge=1, le=10)


class AskResponse(BaseModel):
    interaction_id: str
    question: str
    answer: str
    is_fallback: bool
    confidence_score: float
    verification_status: Literal["verified", "pending_hitl", "flagged"]
    citations: List[CitationItem]
    syariah_notice: str


class HITLVerifyRequest(BaseModel):
    interaction_id: str
    reviewer_name: str = Field(..., min_length=2)
    decision: Literal["verified", "flagged"]
    notes: Optional[str] = ""


class HITLRecord(BaseModel):
    interaction_id: str
    timestamp: str
    question: str
    answer: str
    is_fallback: bool
    confidence_score: float
    verification_status: Literal["verified", "pending_hitl", "flagged"]
    reviewer_name: Optional[str] = None
    reviewer_notes: Optional[str] = ""
    citations: List[CitationItem]
