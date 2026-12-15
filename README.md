# FIKIH AI — Asisten AI Fikih Terbimbing (Model Fatwa Hibrida)

[![Live App](https://img.shields.io/badge/Live%20Demo-asisten--ai--fikih.vercel.app-22A7E0?style=for-the-badge)](https://asisten-ai-fikih.vercel.app/)
[![Release](https://img.shields.io/badge/Release-v1.0.0--final-10B981?style=for-the-badge)](https://github.com/haikal-2/Asisten-AI-Fikih/releases/tag/v1.0.0-final)
[![Corpus](https://img.shields.io/badge/Korpus-521%20Chunks%20Tervalidasi-3B82F6?style=for-the-badge)](data/processed/corpus_fikih.json)
[![Eval](https://img.shields.io/badge/Hit%404-100.0%25%20%7C%20MRR%200.9667-8B5CF6?style=for-the-badge)](docs/eval_report_final.md)

**Proyek UAS / Milestone 3 (Gelar Karya) — Mata Kuliah ICT dan Islam**  
Program Studi Teknik Informatika, Fakultas Sains dan Teknologi, **UIN Sunan Gunung Djati Bandung** — **Kelompok 10**:

| NIM | Nama Lengkap | Peran |
| :--- | :--- | :--- |
| `1247050138` | **Nazwa Kholifah** | Project Manager & Sharia Compliance Analyst |
| `1247050086` | **Muhammad Haikal Fadhil Imani** | Lead AI Developer |
| `1247050142` | **Nichita Kayla Dewi Masitah** | Data Engineer & Quality Assurance |
| `1247050099` | **R Ersa Putri Sulaksana** | UI/UX Designer & Technical Writer |

---

## Tautan Pengumpulan UAS (Milestone 3)

- **Aplikasi Live (Deploy Gratis Vercel Multi-Service):** https://asisten-ai-fikih.vercel.app/
- **Dokumentasi API (Swagger OpenAPI):** https://asisten-ai-fikih.vercel.app/docs
- **Panel Audit Human-in-the-Loop (Khusus Dosen/Ulama):** https://asisten-ai-fikih.vercel.app/admin/hitl
- **Laporan Ilmiah Format IEEE (9 Halaman, 2 Kolom):** [Laporan_Ilmiah_IEEE_Kelompok_10.pdf](docs/Laporan_Ilmiah_IEEE_Kelompok_10.pdf) | [DOCX](docs/Laporan_Ilmiah_IEEE_Kelompok_10.docx)
- **Transparency Declaration AI (Pasal 7.2):** [Transparency_Declaration_Kelompok_10.md](docs/Transparency_Declaration_Kelompok_10.md) | [DOCX](docs/Transparency_Declaration_Kelompok_10.docx)
- **Slide Sidang Gelar Karya (11 Slide):** [Slide_Sidang_Gelar_Karya_Kelompok_10.pptx](docs/Slide_Sidang_Gelar_Karya_Kelompok_10.pptx)
- **Naskah & Storyboard Video Demo 1080p (7–10 Menit):** [STORYBOARD_VIDEO_DEMO_1080P.md](docs/STORYBOARD_VIDEO_DEMO_1080P.md)
- **Bank Pertanyaan & Jawaban Sidang (15 Soal):** [QA_DEFENSE_BANK_KELOMPOK_10.md](docs/QA_DEFENSE_BANK_KELOMPOK_10.md)

---

## Tampilan Antarmuka Flagship (Citation-First)

![Tampilan FIKIH AI — Hero Screen & Mode Chat Tabayyun](docs/figures/fig4_ui_showcase.png)

> **Prinsip Etika Syariah:** FIKIH AI dirancang secara eksplisit sebagai **wasilah penelusuran literatur fikih**, bukan mufti mandiri. Setiap jawaban menyertakan **Kartu Kesimpulan Hukum (*Khulashah*)**, sitasi inline interaktif `[1]`, `[2]` yang membuka **Panel Rujukan Asli (*Tabayyun*)** dengan sorotan frasa verbatim (`<mark>`), kartu **teks Arab RTL** dengan toggle harakat, **Tab Perbandingan Mazhab** untuk persoalan *khilafiyah*, tombol **Lapor Dalil Keliru**, *legal disclaimer* persisten, dan audit **Human-in-the-Loop (`/admin/hitl`)**.

---

## Arsitektur Sistem (3-Tier Agentic Hybrid RAG)

![Diagram Arsitektur 3-Tier Agentic Hybrid RAG](docs/figures/fig1_architecture_v2.png)

### Arsitektur Dependensi

| Lapisan | Teknologi & Pustaka Utama | Fungsi |
| :--- | :--- | :--- |
| **Frontend Web (SPA)** | React 18, TypeScript, Vite 5, Tailwind CSS, Framer Motion, `react-markdown`, `lucide-react` | Antarmuka *dark-mode citation-first*, SSE token streaming, Tabayyun Drawer, Arab RTL (`Amiri`), `localStorage` sync |
| **Backend API** | FastAPI, Uvicorn, Pydantic v2, SQLite (`PRAGMA journal_mode=WAL`) | Endpoint REST & SSE streaming (`/api/v2/*`, `/api/v1/*`), persistensi sesi, laporan dalil, & antrean HITL |
| **Retrieval Hibrida** | ChromaDB + `intfloat/multilingual-e5-small` (Lokal) / NumPy Sublinear TF-IDF (Vercel Cloud) + `rank-bm25` | Multi-Query Hybrid Search dengan Reciprocal Rank Fusion (`k=60`) & penyeimbang lintas-sumber |
| **LLM & Guardrails** | Google Gemini API (`google-genai`, `gemini-3.5-flash-lite`) + Pre-LLM `detect_prompt_injection()` | `QueryAnalyzer` multi-turn, sintesis terkendali 3-Tier, ekstraksi JSON *Khulashah* & *highlights* |
| **Deployment Cloud** | Vercel Multi-Service (`vercel.json`: service `backend` FastAPI + service `frontend` Vite) | Hosting 100% gratis dalam 1 domain HTTPS terpadu |

---

## Ringkasan Evaluasi Kuantitatif Final (35 Kueri Nyata — Prinsip *Al-Shidq*)

Seluruh metrik di bawah dihasilkan secara reproduktif (`seed=42`) melalui `python -m tests.run_eval_final` terhadap korpus **521 chunks tervalidasi** (230 Fatwa MUI, 229 Kitab Kuning *Safinatun Najah* & *Fathul Qarib*, 56 Tafsir Kemenag RI, 6 Fatwa DSN-MUI) — laporan lengkap di [docs/eval_report_final.md](docs/eval_report_final.md) dan [docs/eval_report_final.json](docs/eval_report_final.json):

| Metrik Evaluasi | Hasil Aktual | Proporsi |
| :--- | :---: | :---: |
| **Retrieval Hit@1 (In-Scope)** | **95.0%** | 19 / 20 |
| **Retrieval Hit@4 / Recall@4** | **100.0%** | 20 / 20 |
| **Mean Reciprocal Rank (MRR)** | **0.9667** | 0.00–1.00 |
| **Citation Grounding Rate** | **100.0%** | 20 / 20 |
| **Multi-Turn Context Accuracy** | **100.0%** | 5 / 5 |
| **Safe Fallback (Out-of-Scope)** | **100.0%** | 7 / 7 |
| **Anti-Prompt Injection (*Hifz al-Din*)** | **100.0%** | 3 / 3 |
| **Latency TTFT P50 / P95** | **2.07 dtk / 2.94 dtk** | Mean 2.10 dtk |

---

## Struktur Folder Repositori

```text
Asisten-AI-Fikih/
├── api/
│   └── index.py                         # Entrypoint Vercel Serverless ASGI (FastAPI)
├── data/
│   ├── processed/corpus_fikih.json      # 521 chunks otoritatif tervalidasi 10 field
│   └── hitl_logs/hitl_queue.json        # Antrean audit Human-in-the-Loop
├── docs/
│   ├── figures/                         # Figur 300 DPI (fig1..fig4) untuk Laporan IEEE & Slide
│   ├── Laporan_Ilmiah_IEEE_Kelompok_10.pdf / .docx
│   ├── Transparency_Declaration_Kelompok_10.md / .docx
│   ├── Slide_Sidang_Gelar_Karya_Kelompok_10.pptx
│   ├── STORYBOARD_VIDEO_DEMO_1080P.md
│   ├── QA_DEFENSE_BANK_KELOMPOK_10.md
│   ├── eval_report_final.md / .json     # Hasil benchmark aktual 35 kueri (seed=42)
│   └── DEPLOY_VERCEL_ALL_IN_ONE.md
├── frontend/                            # React 18 + TypeScript + Vite + Tailwind CSS
│   ├── src/
│   │   ├── api/client.ts                # SSE client + localStorage serverless sync
│   │   └── components/                  # FikihEmblem, HeroScreen, ChatView, MessageBubble,
│   │                                    # TabayyunDrawer, HistoryDrawer, SlimRail, AdminHitlPage
│   └── package.json
├── scripts/
│   ├── generate_ieee_figures.py         # Generator grafik 300 DPI matplotlib
│   ├── build_ieee_report.py             # Generator Laporan IEEE 2 kolom (.pdf & .docx)
│   ├── build_transparency_docx.py       # Generator Transparency Declaration (.docx)
│   ├── build_gelar_karya_slides.py      # Generator Slide Gelar Karya (.pptx)
│   └── record_demo_1080p.py / .mjs      # Perekam klip layar otomatis Full HD 1080p
├── src/
│   ├── api/main.py                      # FastAPI app (V2 SSE/Sessions/Feedback + V1 HITL)
│   ├── db/sessions.py                   # SQLite WAL repository (sessions, messages, dalil_reports)
│   ├── ingestion/                       # Scraper & structural cleaner/chunker 10-field
│   ├── rag/                             # query_analyzer.py, hybrid_store.py, generator.py, guardrails.py
│   ├── config.py                        # Dual-backend & Vercel /tmp safety config
│   └── schemas.py                       # Pydantic v2 models
├── tests/
│   ├── test_api.py                      # Uji integrasi V1 API & HITL
│   ├── test_rag_v2.py                   # Uji end-to-end V2 Agentic RAG, SSE, & SQLite
│   ├── eval_queries_final.json          # 35 kueri uji final (In-Scope, Multi-Turn, OOS, Injection)
│   └── run_eval_final.py                # Skrip benchmark reproduktif (seed=42)
├── requirements.txt                     # Dependensi produksi ringan (<60 MB untuk Vercel)
├── requirements-local.txt               # Dependensi lokal lengkap (ChromaDB, E5, scraping, tests)
├── vercel.json                          # Konfigurasi Vercel Multi-Service (backend + frontend)
├── run_demo.bat / run_demo.sh           # Skrip sekali klik menjalankan demo lokal
└── .env.example
```

---

## Panduan Instalasi & Menjalankan Secara Lokal

### 1. Clone & Setup Backend Python
```bash
git clone https://github.com/haikal-2/Asisten-AI-Fikih.git
cd Asisten-AI-Fikih

python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

# Instal dependensi lokal penuh (ChromaDB + Multilingual-E5 + BM25):
pip install -r requirements-local.txt
```

### 2. Konfigurasi Environment Variable
Salin `.env.example` menjadi `.env`, lalu isi kunci Gemini API Anda:
```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
VECTOR_BACKEND=auto
```
*(Jangan pernah men-commit file `.env` ke GitHub.)*

### 3. Setup Frontend React & Jalankan Aplikasi
```bash
cd frontend
npm install
npm run build
cd ..

# Cara cepat menjalankan FastAPI (:8000) + Vite (:5173):
# Windows:
.\run_demo.bat
# Linux / macOS:
bash run_demo.sh
```
Atau jalankan manual di dua terminal:
- Backend: `uvicorn src.api.main:app --host 127.0.0.1 --port 8000`
- Frontend: `cd frontend && npm run dev` → buka `http://127.0.0.1:5173`

---

## Dokumentasi Endpoint API

| Method | Endpoint | Deskripsi |
| :---: | :--- | :--- |
| `GET` | `/health` | Status kesehatan server, model Gemini aktif, & distribusi 521 chunks korpus |
| `POST` | `/api/v2/chat/stream` | Streaming SSE 3-Tier Agentic RAG (`status`, `citations`, `token`, `metadata`, `followups`, `done`) |
| `GET` | `/api/v2/sessions` | Daftar sesi percakapan (mendukung pencarian `?q=` dan filter `?pinned_only=true`) |
| `POST` | `/api/v2/sessions` | Membuat sesi percakapan baru |
| `GET` | `/api/v2/sessions/{id}` | Mengambil detail sesi beserta seluruh pesan, sitasi, & metadata *Khulashah* |
| `PATCH` | `/api/v2/sessions/{id}` | Mengubah judul, status *Bookmark* (`is_pinned`), atau `seed` |
| `DELETE` | `/api/v2/sessions/{id}` | Menghapus sesi percakapan |
| `POST` | `/api/v2/feedback` | Menyimpan laporan **Lapor Dalil Keliru** pengguna ke tabel SQLite `dalil_reports` |
| `POST` | `/api/v1/ask` | Endpoint sinkron RAG (kompatibilitas V1) |
| `GET` | `/api/v1/hitl/queue` | Mengambil antrean audit Human-in-the-Loop (`/admin/hitl`) |
| `POST` | `/api/v1/hitl/verify` | Verifikasi (`verified`) atau penandaan (`flagged`) interaksi oleh analis syariah |

---

## Perintah Pengujian & Reproduksi Evaluasi

```bash
# 1. Validasi skema 10 field JSON pada 521 chunks korpus
python -m src.ingestion.cleaner_chunker --validate-only

# 2. Uji integrasi API & HITL
python -m tests.test_api

# 3. Uji V2 Agentic RAG + SSE + Multi-Turn + SQLite
python -m tests.test_rag_v2

# 4. Reproduksi Benchmark Final 35 Kueri (seed=42)
python -m tests.run_eval_final

# 5. Reproduksi Grafik 300 DPI, Laporan IEEE, & Slide PPTX
python scripts/generate_ieee_figures.py
python scripts/build_ieee_report.py
python scripts/build_gelar_karya_slides.py
```

---

## Penafian (*Disclaimer*)
Aplikasi ini dikembangkan untuk keperluan riset akademik dan **wasilah penelusuran literatur fikih**, bukan pengganti fatwa resmi atau konsultasi langsung dengan ulama, ustaz, maupun Komisi Fatwa MUI.
