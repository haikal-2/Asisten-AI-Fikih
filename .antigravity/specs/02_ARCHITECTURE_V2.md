# System Architecture V2 — Asisten AI Fikih Terbimbing
**Author Role:** `architect`

## 1. High-Level Topology
```
[React 18 + Vite + TS + Tailwind + Framer Motion (:5173)]
        │  REST (/api/v2/sessions/*) + SSE (/api/v2/chat/stream)
        ▼
[FastAPI + Uvicorn (:8000)]
  ├── SessionRepository (SQLite: data/sessions.db)
  ├── QueryAnalyzer (Gemini JSON Structured Output + fallback normalizer)
  ├── MultiQueryHybridStore (ChromaDB multilingual-e5-small + BM25Okapi + RRF k=60 + Diversity)
  ├── GroundedGenerativeEngine (google-genai SSE streaming, 3-Tier Prompt, temp=0.3, optional seed)
  └── Legacy V1 endpoints (/health, /api/v1/ask, /api/v1/hitl/*) preserved
```

## 2. LLM Model Strategy (Verified Live on Local API Key)
- Primary live model tested & verified on `.env` key: **`gemini-3.5-flash-lite`** (fast, low-latency, supports JSON structured output & streaming; fallback chain checks `GEMINI_MODEL` env var -> `gemini-3.5-flash-lite` -> `gemini-3.5-flash`).
- Startup diagnostic in `src/api/main.py` logs clear LLM provider status (model name + key presence, never printing secret value) so misconfiguration is immediately visible rather than silently degrading.

## 3. SQLite Session Schema (`data/sessions.db`, WAL mode + Foreign Keys ON)
- `chat_sessions`:
  - `id TEXT PRIMARY KEY`
  - `title TEXT NOT NULL`
  - `created_at TEXT NOT NULL`
  - `updated_at TEXT NOT NULL`
  - `is_pinned INTEGER NOT NULL DEFAULT 0`
  - `seed INTEGER NULL`
- `chat_messages`:
  - `id TEXT PRIMARY KEY`
  - `session_id TEXT NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE`
  - `role TEXT NOT NULL CHECK (role IN ('user', 'assistant'))`
  - `content TEXT NOT NULL`
  - `citations_json TEXT NOT NULL DEFAULT '[]'`
  - `query_analysis_json TEXT NOT NULL DEFAULT '{}'`
  - `grounding_tier TEXT NOT NULL DEFAULT 'tier1_corpus'`
  - `created_at TEXT NOT NULL`

## 4. 3-Tier Agentic Hybrid RAG Pipeline
1. **Stage 1 (`src/rag/query_analyzer.py`):**
   - Loads last 6 messages from SQLite for coreference resolution.
   - Calls Gemini structured JSON output returning: `is_islamic_or_fiqh_related`, `standalone_question`, `intent_type` (`hukum_syariah | dalil_tafsir | muamalah_kontemporer | follow_up | greeting | off_topic`), `detected_topic`, `explicit_source_requested`, `expanded_search_queries` (3–5 queries), `fiqh_keywords_arabic_id`.
   - Deterministic fiqh dictionary fallback ensures reliability if a JSON parse retry fails.
2. **Stage 2 (`src/rag/hybrid_store.py`):**
   - `search_multi_query(queries, top_k=6, source_filter=None, prefer_multi_source=True)`:
     - Runs ChromaDB cosine dense search (`"query: " + q`) + `BM25Okapi` (with Arabic-Indonesian transliteration normalization: `babi/khinzir`, `sholat/shalat/salat`, `wudhu/wudu`, `kripto/cryptocurrency`, `pinjol/pinjaman online`) for every query in `queries`.
     - Fuses rankings via Reciprocal Rank Fusion (`k=60`, `w_dense=0.6`, `w_bm25=0.4`) and records best calibrated cosine similarity per candidate.
     - Selects Top-15 unique candidates, applies cross-source diversity balancing when `explicit_source_requested is None` and `source_filter == "semua"`, returning Top-6 grounded citations.
3. **Stage 3 (`src/rag/generator.py`):**
   - Streams SSE events (`status` -> `status` -> `citations` -> `token`... -> `followups` -> `done`):
     - `greeting`: warm natural greeting, no retrieval forced.
     - `off_topic`: Tier 3 polite boundary notice.
     - `tier1_corpus` (strong retrieved evidence, top dense cosine >= `0.835` or strong RRF match): natural synthesized prose with clickable inline `[1]`, `[2]` citations.
     - `tier2_hybrid_fiqh` (fiqh domain confirmed, partial/weak chunk coverage): uses available chunks `[1]` + settled foundational fiqh (*ma'lum minad-din bidh-dharurah*) with explicit transparency footnote; strictly forbids fabricating fatwa numbers.
   - Generates 2–3 contextual follow-up questions and auto-generates a 3–6 word title on Turn 1, persisting both user & assistant messages atomically to SQLite.

## 5. Security & CORS Boundaries
- FastAPI CORS restricted explicitly to localhost dev/preview origins (`http://localhost:5173`, `http://127.0.0.1:5173`, `http://localhost:8501`, `http://127.0.0.1:8501`).
- Frontend never accesses `.env` or API keys; calls FastAPI through Vite proxy (`/api` -> `http://127.0.0.1:8000`) or `VITE_API_BASE_URL`.
- Markdown rendering uses `react-markdown` without `rehype-raw` (XSS-safe by default), validating `source_url` protocols (`https://` / `http://` only).
- Prompt injection mitigation: system prompt strictly demarcates untrusted user message vs retrieved authoritative corpus context.

## 6. Folder Structure Additions
- `src/db/sessions.py`
- `src/rag/query_analyzer.py`
- `src/rag/generator.py`
- `frontend/` (React 18 + Vite + TS + Tailwind CSS + Framer Motion)
- `tests/test_rag_v2.py`
