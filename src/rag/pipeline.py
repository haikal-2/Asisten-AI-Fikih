import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from src.config import HITL_LOG_PATH, SIMILARITY_THRESHOLD
from src.rag.guardrails import generate_controlled_answer
from src.rag.hybrid_store import HybridVectorStore
from src.rag.query_processor import process_query
from src.schemas import AskResponse, HITLRecord, HITLVerifyRequest


class FiqhRAGPipeline:
    def __init__(self):
        self.store = HybridVectorStore()
        self.hitl_path: Path = HITL_LOG_PATH
        self.hitl_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.hitl_path.exists():
            self._save_hitl_logs([])

    def _load_hitl_logs(self) -> List[dict]:
        try:
            with open(self.hitl_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def _save_hitl_logs(self, logs: List[dict]) -> None:
        with open(self.hitl_path, "w", encoding="utf-8") as f:
            json.dump(logs, f, ensure_ascii=False, indent=2)

    def ask(
        self,
        question: str,
        topic_filter: Optional[str] = None,
        source_filter: Optional[str] = None,
        top_k: int = 4,
        chat_history: Optional[List[dict]] = None,
    ) -> AskResponse:
        pq = process_query(question=question, chat_history=chat_history)
        retrieved = self.store.search(
            query=pq.contextual_query,
            top_k=top_k,
            topic_filter=topic_filter,
            source_filter=source_filter,
            expanded_query=pq.expanded_query if pq.has_fiqh_expansion else None,
            prefer_multi_source=not pq.is_specific_source,
        )
        answer, is_fallback, top_score, citations = generate_controlled_answer(
            question=pq.original_query,
            retrieved=retrieved,
            threshold=SIMILARITY_THRESHOLD,
            chat_history=chat_history,
        )

        interaction_id = f"fikih_{uuid.uuid4().hex[:10]}"
        if is_fallback:
            status = "verified"
            notice = "Safe Fallback aktif (Hifz al-Din): sistem menolak menjawab di luar korpus otoritatif."
        elif top_score >= 0.55:
            status = "verified"
            notice = "Rujukan ditemukan dengan kepercayaan tinggi. Tetap lakukan tabayyun pada panel sitasi."
        else:
            status = "pending_hitl"
            notice = "Antrean Human-in-the-Loop (HITL): jawaban menunggu validasi Sharia Compliance Analyst."

        record = HITLRecord(
            interaction_id=interaction_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
            question=pq.original_query,
            answer=answer,
            is_fallback=is_fallback,
            confidence_score=top_score,
            verification_status=status,
            citations=citations,
        )
        logs = self._load_hitl_logs()
        logs.insert(0, record.model_dump())
        self._save_hitl_logs(logs[:200])

        return AskResponse(
            interaction_id=interaction_id,
            question=pq.original_query,
            answer=answer,
            is_fallback=is_fallback,
            confidence_score=top_score,
            verification_status=status,
            citations=citations,
            syariah_notice=notice,
            expanded_query=pq.expanded_query if pq.has_fiqh_expansion else None,
        )

    def list_hitl_queue(self, status_filter: Optional[str] = None) -> List[HITLRecord]:
        logs = self._load_hitl_logs()
        records = [HITLRecord(**item) for item in logs]
        if status_filter:
            records = [r for r in records if r.verification_status == status_filter]
        return records

    def verify_hitl(self, req: HITLVerifyRequest) -> Optional[HITLRecord]:
        logs = self._load_hitl_logs()
        for item in logs:
            if item["interaction_id"] == req.interaction_id:
                item["verification_status"] = req.decision
                item["reviewer_name"] = req.reviewer_name
                item["reviewer_notes"] = req.notes or ""
                self._save_hitl_logs(logs)
                return HITLRecord(**item)
        return None
