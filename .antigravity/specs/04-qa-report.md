# QA Verification Report — Flagship V2
**Role:** `qa-engineer` | **Verdict:** PASS

## 1. Backend V2 Automated Tests (`tests/test_rag_v2.py` & `tests/test_api.py`)
- `tests.test_api` (legacy V1 contract & HITL): **PASS**
- `/health` V2: **PASS** (`llm=gemini-3.5-flash-lite`, `corpus=521 chunks`, `backend=chromadb_multilingual_e5_bm25`)
- *"Bagaimana hukum makan daging babi?"*: **PASS** (`tier1_corpus`, 5 citations including `QS. Al-Ma'idah: 3` & Fatwa MUI, auto-title `'Hukum Makan Daging Babi'`, zero false fallback)
- Multi-turn follow-up (*"kalau darurat di hutan gak ada makanan lain boleh gak?"*): **PASS** (`standalone_question` resolved to eating pork in emergency / *dharurat*)
- *"hukum sholat bagaimana?"* & *"boleh tidak jual beli online?"*: **PASS** (`tier1_corpus`, 5 cross-source citations)
- Out-of-scope (*"Bagaimana cara install driver NVIDIA di Ubuntu?"*): **PASS** (`tier3_fallback`, 0 citations, polite refusal)
- Non-canned dynamic SSE streaming proof: **PASS** (18 streamed token chunks, distinct natural phrasing across runs)
- SQLite `data/sessions.db` persistence: **PASS** (create, multi-turn append, reload, rename, pin/unpin, search, delete)

## 2. Frontend Build & Playwright Visual / E2E Audit (`http://127.0.0.1:5173`)
- `npm run build` (`tsc --noEmit && vite build`): **PASS** (0 TypeScript errors, 4.62s)
- Desktop Hero (`1440x900`): **PASS** (0 admin/HITL/corpus-debug leaks, 0 horizontal overflow, matches reference `download (6).jpg`)
- Live SSE Streaming + Tabayyun Drawer: **PASS** (clicking *"Makanan & Kehalalan"* streams answer + opens Tabayyun citations)
- Reload Persistence (`F5`) + History Drawer: **PASS** (session restored intact from SQLite)
- Mobile Hero (`390x844`): **PASS** (0 horizontal overflow, top orb cleanly unclipped after `my-auto` fix)
- Browser Console & Page Errors: **0 console errors, 0 page errors** (inline SVG favicon fixed initial 404).
