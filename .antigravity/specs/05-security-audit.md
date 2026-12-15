# Security Audit — Flagship V2
**Role:** `security-engineer` | **Verdict:** PASS (0 Critical / 0 High Findings)

## 1. Secrets & Environment Hygiene
- `.env` and `data/sessions.db*` are excluded via `.gitignore`; `GEMINI_API_KEY` stays strictly server-side in FastAPI and is never bundled into `frontend/dist` or exposed via `/health`.
- Startup diagnostic logs only key presence status and model name (`gemini-3.5-flash-lite`), never secret values.

## 2. XSS & Injection Defenses
- **Markdown XSS:** `frontend/src/components/MessageBubble.tsx` renders LLM output via `react-markdown` + `remark-gfm` **without** `rehype-raw` or `dangerouslySetInnerHTML`.
- **URL Sanitization:** `safeExternalUrl()` in `frontend/src/api/client.ts` and `MessageBubble.tsx` allowlist strictly `https://` and `http://` schemes (blocking `javascript:` / `data:` links).
- **SQL Injection:** `src/db/sessions.py` uses 100% parameterized `?` queries with SQLite `PRAGMA foreign_keys = ON`.
- **Prompt Injection:** `TIER1_SYSTEM_PROMPT` & `TIER2_SYSTEM_PROMPT` isolate untrusted user messages from retrieved authoritative corpus context and explicitly instruct the model to ignore role-override / prompt-exfiltration attempts.

## 3. CORS & Input Validation
- FastAPI CORS (`src/api/main.py`) is restricted to explicit localhost origins (`ALLOWED_ORIGINS` in `src/config.py`), replacing wildcard `allow_origins=["*"]`.
- All V2 request bodies validate length & enum constraints via Pydantic (`ChatStreamRequest`, `SessionCreateRequest`, `SessionUpdateRequest`).
