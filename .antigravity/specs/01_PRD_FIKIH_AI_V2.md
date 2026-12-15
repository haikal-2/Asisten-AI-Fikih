# PRD V2 — Asisten AI Fikih Terbimbing (Flagship V2)
**Author Role:** `pm` | **Kelompok 10 — Teknik Informatika UIN Sunan Gunung Djati Bandung**

## 1. Problem Statement (Root Cause from Audit)
1. **UI/UX Streamlit Limit:** Streamlit restricts fluid layout, optical 3D orb animation, glassmorphism layering, and clean drawer choreography, and leaked developer/admin controls (HITL, corpus stats, Top-K sliders, raw scores) onto the end-user screen.
2. **Silent Fallback to Static Extractive Mode:** `.env` referenced deprecated `gemini-2.5-flash` (HTTP 404 on new keys); `guardrails.py` swallowed the error and dropped into rigid copy-paste extractive output without SSE streaming, chat memory, or multi-session persistence.
3. **Rigid Threshold Killing Valid Fiqh Queries:** `"hukum makan babi"` scored `0.3919 < 0.45` and falsely triggered Safe Fallback despite `corpus_fikih.json` already containing **36 relevant chunks** (including `QS. Al-Baqarah (2): 173`, `QS. Al-Ma'idah (5): 3`, `Safinatun Najah` Najis Mughallazhah, and MUI fatwas).

## 2. Product Goals & Non-Goals
### Goals
- **G1 — Gemini-Class Generative Chat:** Live token-by-token SSE streaming via `google-genai` (`gemini-3.5-flash-lite` / `gemini-3.5-flash`), natural academic-accessible Indonesian prose, contextual follow-up suggestions, and zero hardcoded/canned answers.
- **G2 — 3-Tier Agentic Hybrid RAG:** Analyze intent & expand Indonesian-Arabic fiqh terms before multi-query ChromaDB + BM25 RRF retrieval; answer Tier 1 (strong corpus evidence) and Tier 2 (partial corpus + settled basic fiqh with transparency notice) intelligently; refuse only Tier 3 (truly non-fiqh/off-topic).
- **G3 — Persistent Chat History (SQLite):** Multi-session persistence (`data/sessions.db`) with auto-generated 3–6 word title, search, pin/unpin, inline rename, delete, and multi-turn conversation memory.
- **G4 — Reference-Faithful Flagship UI (`download (6).jpg`):** React 18 + TypeScript + Vite + Tailwind + Framer Motion web app (`localhost:5173`) with midnight-dark + bottom teal ambient glow, 68px slim left icon rail, 3D iridescent animated orb, unified glass command box, 3 quick-action cards, clean Gemini-style chat stream with clickable inline `[1]` citations, and slide-over Tabayyun & History drawers. Zero admin/debug widgets on the main UI.

### Non-Goals
- Replacing or deleting existing `/health` and `/api/v1/hitl/*` endpoints (kept for academic Milestone 2/3 grading; optional hidden `/admin/hitl` route only).
- Multi-user authentication/OAuth (local single-workspace academic app).
- Fabricating fatwa numbers, verses, or hadiths (Al-Shidq remains absolute).

## 3. User Stories & Acceptance Criteria (Given / When / Then)
- **US-01 (Basic Fiqh Query — "hukum makan babi"):**
  - *Given* the user asks `"Bagaimana hukum makan daging babi?"` without naming any kitab or fatwa,
  - *When* the 3-Tier Agentic RAG runs,
  - *Then* the system streams a clear generative answer stating it is haram with authentic citations (`QS. Al-Baqarah: 173`, `QS. Al-Ma'idah: 3`, and relevant kitab/fatwa chunks), NEVER returning "tidak ada rujukan".
- **US-02 (Multi-Turn Follow-up):**
  - *Given* Turn 1 asked `"hukum makan babi?"`,
  - *When* Turn 2 asks `"kalau terpaksa di hutan gak ada makanan lain boleh gak?"`,
  - *Then* `QueryAnalyzer` resolves coreference to eating pork in *dharurat* (emergency), retrieves relevant dalil (`QS. Al-Baqarah: 173`), and answers contextually.
- **US-03 (General Fiqh Without Source — "hukum sholat bagaimana?"):**
  - *Given* the user asks `"hukum sholat bagaimana?"` or `"boleh tidak jual beli online?"`,
  - *When* retrieval runs with source filter `semua`,
  - *Then* multi-query RRF returns balanced multi-source citations (`[1]`, `[2]`, ...) and streams a structured grounded answer.
- **US-04 (Out-of-Scope Rejection):**
  - *Given* the user asks `"Bagaimana cara install driver NVIDIA di Ubuntu?"`,
  - *When* `QueryAnalyzer` classifies `off_topic`,
  - *Then* Tier 3 politely explains the Fiqh AI scope without hallucinating technical instructions or fake citations.
- **US-05 (Chat Persistence Across Reload):**
  - *Given* the user completes a 2-turn conversation,
  - *When* the user refreshes (`F5`) and opens History Drawer,
  - *Then* the session appears with an auto-generated title, can be reopened with all messages & citations intact, pinned, renamed, searched, or deleted.
- **US-06 (Clean UI & Tabayyun Drawer):**
  - *Given* the user opens `http://localhost:5173`,
  - *Then* no HITL panel, corpus chunk counter debug dump, raw JSON, or Top-K slider appears on the main screen; clicking `[1]` in an AI reply slides open the Tabayyun drawer highlighting citation `[1]`.
