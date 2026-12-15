# Project Map — Asisten AI Fikih Terbimbing (Flagship V2)

## Detected Tech Stack
- **Backend:** Python 3.12 (`.venv`), FastAPI + Uvicorn (`:8000`), Pydantic v2, ChromaDB (`data/chroma_db/`), `sentence-transformers` (`intfloat/multilingual-e5-small`), `rank-bm25`, `google-genai` (`gemini-3.5-flash-lite` / `gemini-3.5-flash`), SQLite (`data/sessions.db`).
- **Frontend V2 (Target):** React 18 + TypeScript + Vite (`:5173`) + Tailwind CSS + Framer Motion + Lucide React + `react-markdown` + `remark-gfm` (Node `v22.15.1`, npm `10.9.2`).
- **Legacy UI (Retained for reference, replaced as primary UI):** `src/ui/app.py` (Streamlit).
- **Corpus:** `data/processed/corpus_fikih.json` (521 verified chunks: 230 `fatwa_mui`, 6 `dsn_mui`, 229 `kitab_kuning`, 56 `tafsir`).

## Active Roles & Writable Scopes
- `pm`: `.antigravity/specs/01_PRD_FIKIH_AI_V2.md`
- `architect`: `.antigravity/specs/02_ARCHITECTURE_V2.md`, `.antigravity/specs/api-contract.yaml`
- `designer`: `.antigravity/specs/03_DESIGN_SYSTEM_V2.md`
- `backend-engineer` (`BACKEND_SCOPE`): `src/**`, `data/processed/corpus_fikih.json`, `.env.example`, `.env` (model name update only)
- `web-engineer` (`WEB_SCOPE`): `frontend/**`
- `mobile-engineer`: `SKIP` (Web + API repository only)
- `qa-engineer` (`TEST_SCOPE`): `tests/**`, `.antigravity/specs/04-qa-report.md`
- `security-engineer`: `.antigravity/specs/05-security-audit.md`
- `devops-engineer` (`INFRA_SCOPE`): `run_demo.bat`, `run_demo.sh`, `.gitignore`, `README.md`
- `tech-lead`: `.antigravity/specs/06-review-verdict.md`
