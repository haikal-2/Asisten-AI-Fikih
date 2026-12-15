"""
SQLite repository for persistent multi-session chat history (data/sessions.db).
"""
import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.config import SESSIONS_DB_PATH


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SessionRepository:
    def __init__(self, db_path: Path = SESSIONS_DB_PATH):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS chat_sessions (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    is_pinned INTEGER NOT NULL DEFAULT 0,
                    seed INTEGER NULL
                );

                CREATE TABLE IF NOT EXISTS chat_messages (
                    id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    citations_json TEXT NOT NULL DEFAULT '[]',
                    query_analysis_json TEXT NOT NULL DEFAULT '{}',
                    metadata_json TEXT NOT NULL DEFAULT '{}',
                    grounding_tier TEXT NOT NULL DEFAULT 'tier1_corpus',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS dalil_reports (
                    id TEXT PRIMARY KEY,
                    session_id TEXT NULL,
                    message_id TEXT NULL,
                    reason TEXT NOT NULL,
                    details TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_messages_session_created
                    ON chat_messages(session_id, created_at);
                CREATE INDEX IF NOT EXISTS idx_sessions_pinned_updated
                    ON chat_sessions(is_pinned DESC, updated_at DESC);
                """
            )
            # Safe schema migration for existing data/sessions.db files.
            cols = {r["name"] for r in conn.execute("PRAGMA table_info(chat_messages)").fetchall()}
            if "metadata_json" not in cols:
                conn.execute("ALTER TABLE chat_messages ADD COLUMN metadata_json TEXT NOT NULL DEFAULT '{}'")

    def create_session(self, title: str = "Percakapan Baru", seed: Optional[int] = None) -> Dict[str, Any]:
        sid = f"sess_{uuid.uuid4().hex[:12]}"
        now = _utc_now()
        clean_title = (title or "Percakapan Baru").strip()[:120]
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO chat_sessions (id, title, created_at, updated_at, is_pinned, seed)
                VALUES (?, ?, ?, ?, 0, ?)
                """,
                (sid, clean_title, now, now, seed),
            )
        return {
            "id": sid,
            "title": clean_title,
            "created_at": now,
            "updated_at": now,
            "is_pinned": False,
            "seed": seed,
            "message_count": 0,
        }

    def list_sessions(self, query: Optional[str] = None, pinned_only: bool = False) -> List[Dict[str, Any]]:
        clauses = []
        params: List[Any] = []
        if pinned_only:
            clauses.append("s.is_pinned = 1")
        if query and query.strip():
            like = f"%{query.strip()}%"
            clauses.append(
                "(s.title LIKE ? OR EXISTS ("
                "SELECT 1 FROM chat_messages m WHERE m.session_id = s.id AND m.content LIKE ?"
                "))"
            )
            params.extend([like, like])

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"""
            SELECT s.id, s.title, s.created_at, s.updated_at, s.is_pinned, s.seed,
                   COUNT(m.id) AS message_count
            FROM chat_sessions s
            LEFT JOIN chat_messages m ON m.session_id = s.id
            {where_sql}
            GROUP BY s.id
            ORDER BY s.is_pinned DESC, s.updated_at DESC
            LIMIT 100
        """
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [
            {
                "id": r["id"],
                "title": r["title"],
                "created_at": r["created_at"],
                "updated_at": r["updated_at"],
                "is_pinned": bool(r["is_pinned"]),
                "seed": r["seed"],
                "message_count": int(r["message_count"]),
            }
            for r in rows
        ]

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, title, created_at, updated_at, is_pinned, seed FROM chat_sessions WHERE id = ?",
                (session_id,),
            ).fetchone()
            if not row:
                return None
            msgs = conn.execute(
                """
                SELECT id, session_id, role, content, citations_json, query_analysis_json,
                       metadata_json, grounding_tier, created_at
                FROM chat_messages
                WHERE session_id = ?
                ORDER BY created_at ASC, rowid ASC
                """,
                (session_id,),
            ).fetchall()

        return {
            "id": row["id"],
            "title": row["title"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "is_pinned": bool(row["is_pinned"]),
            "seed": row["seed"],
            "messages": [
                {
                    "id": m["id"],
                    "session_id": m["session_id"],
                    "role": m["role"],
                    "content": m["content"],
                    "citations": json.loads(m["citations_json"] or "[]"),
                    "query_analysis": json.loads(m["query_analysis_json"] or "{}"),
                    "metadata": json.loads(m["metadata_json"] or "{}"),
                    "grounding_tier": m["grounding_tier"],
                    "created_at": m["created_at"],
                }
                for m in msgs
            ],
        }

    def update_session(
        self,
        session_id: str,
        title: Optional[str] = None,
        is_pinned: Optional[bool] = None,
        seed: Optional[int] = None,
        update_seed: bool = False,
    ) -> Optional[Dict[str, Any]]:
        updates = []
        params: List[Any] = []
        if title is not None:
            updates.append("title = ?")
            params.append(title.strip()[:120] or "Percakapan Baru")
        if is_pinned is not None:
            updates.append("is_pinned = ?")
            params.append(1 if is_pinned else 0)
        if update_seed:
            updates.append("seed = ?")
            params.append(seed)
        if not updates:
            sess = self.get_session(session_id)
            return sess

        updates.append("updated_at = ?")
        params.append(_utc_now())
        params.append(session_id)

        with self._connect() as conn:
            cur = conn.execute(
                f"UPDATE chat_sessions SET {', '.join(updates)} WHERE id = ?",
                params,
            )
            if cur.rowcount == 0:
                return None
            row = conn.execute(
                """
                SELECT s.id, s.title, s.created_at, s.updated_at, s.is_pinned, s.seed,
                       COUNT(m.id) AS message_count
                FROM chat_sessions s
                LEFT JOIN chat_messages m ON m.session_id = s.id
                WHERE s.id = ?
                GROUP BY s.id
                """,
                (session_id,),
            ).fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "title": row["title"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "is_pinned": bool(row["is_pinned"]),
            "seed": row["seed"],
            "message_count": int(row["message_count"]),
        }

    def delete_session(self, session_id: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM chat_sessions WHERE id = ?", (session_id,))
            return cur.rowcount > 0

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        citations: Optional[List[Dict[str, Any]]] = None,
        query_analysis: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        grounding_tier: str = "tier1_corpus",
    ) -> Dict[str, Any]:
        mid = f"msg_{uuid.uuid4().hex[:12]}"
        now = _utc_now()
        cits_json = json.dumps(citations or [], ensure_ascii=False)
        qa_json = json.dumps(query_analysis or {}, ensure_ascii=False)
        meta_json = json.dumps(metadata or {}, ensure_ascii=False)
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO chat_messages
                    (id, session_id, role, content, citations_json, query_analysis_json, metadata_json, grounding_tier, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (mid, session_id, role, content, cits_json, qa_json, meta_json, grounding_tier, now),
            )
            conn.execute(
                "UPDATE chat_sessions SET updated_at = ? WHERE id = ?",
                (now, session_id),
            )
        return {
            "id": mid,
            "session_id": session_id,
            "role": role,
            "content": content,
            "citations": citations or [],
            "query_analysis": query_analysis or {},
            "metadata": metadata or {},
            "grounding_tier": grounding_tier,
            "created_at": now,
        }

    def add_dalil_report(
        self,
        reason: str,
        details: str = "",
        session_id: Optional[str] = None,
        message_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        rid = f"rep_{uuid.uuid4().hex[:10]}"
        now = _utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO dalil_reports (id, session_id, message_id, reason, details, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (rid, session_id, message_id, reason.strip()[:120], details.strip()[:800], now),
            )
        return {
            "id": rid,
            "session_id": session_id,
            "message_id": message_id,
            "reason": reason.strip()[:120],
            "details": details.strip()[:800],
            "created_at": now,
        }

    def delete_last_assistant_message(self, session_id: str) -> None:
        """Used on regenerate so the previous assistant reply is cleanly replaced."""
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT id FROM chat_messages
                WHERE session_id = ? AND role = 'assistant'
                ORDER BY created_at DESC, rowid DESC
                LIMIT 1
                """,
                (session_id,),
            ).fetchone()
            if row:
                conn.execute("DELETE FROM chat_messages WHERE id = ?", (row["id"],))

    def get_recent_messages(self, session_id: str, limit: int = 6) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT role, content, created_at
                FROM chat_messages
                WHERE session_id = ?
                ORDER BY created_at DESC, rowid DESC
                LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
        return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]
