---
title: Asisten AI Fikih Terbimbing
emoji: 🕌
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
---

# Asisten AI Fikih Terbimbing (Flagship V2 — Model Fatwa Hibrida)

**Kelompok 10 — Tugas Besar ICT dan Islam**  
Program Studi Teknik Informatika, UIN Sunan Gunung Djati Bandung  
Anggota: Nazwa Kholifah, Muhammad Haikal Fadhil Imani, Nichita Kayla Dewi Masitah, R Ersa Putri Sulaksana

---

## Arsitektur Utama (V2)
- **Flagship Frontend (`frontend/`, port `5173`):** React 18 + TypeScript + Vite + Tailwind CSS + Framer Motion + Lucide Icons + `react-markdown`.
  - Deep midnight canvas dengan ambient bottom teal glow, 3D iridescent animated orb, slim left icon rail (`68px`), unified glass command box, streaming chat ala Google Gemini, slide-over **Riwayat Percakapan**, dan slide-over **Panel Rujukan Asli (Tabayyun)**.
  - Route internal `/admin/hitl` tersedia via URL langsung untuk kebutuhan audit syariah & demonstrasi dosen tanpa mengganggu layar utama pengguna.
- **Backend FastAPI (`src/`, port `8000`):**
  - **3-Tier Agentic Hybrid RAG:**
    1. `QueryAnalyzer` (`src/rag/query_analyzer.py`): analisis niat, coreference resolution multi-turn, dan ekspansi istilah fikih Arab-Indonesia.
    2. `Multi-Query Hybrid Retrieval` (`src/rag/hybrid_store.py`): ChromaDB (`intfloat/multilingual-e5-small`) + `BM25Okapi` (normalisasi transliterasi) + Reciprocal Rank Fusion (`k=60`) + Multi-Source Diversity Balancing pada **521 chunks terkurasi** (Fatwa MUI, DSN-MUI, *Safinatun Najah*, *Fathul Qarib al-Mujib*, Tafsir Kemenag RI).
    3. `GroundedGenerativeEngine` (`src/rag/generator.py`): sintesis generatif streaming SSE (`google-genai`, `gemini-3.5-flash-lite`) dengan dukungan *temperature* & *seed* opsional, 3-Tier grounding (*Al-Shidq* & *Hifz al-Din*), auto-title, dan saran pertanyaan lanjutan dinamis.
  - **Persistent Chat History (`src/db/sessions.py`):** SQLite (`data/sessions.db`) menyimpan sesi, pesan, sitasi, pin, pencarian, rename, dan hapus percakapan.

---

## Cara Menjalankan (Satu Perintah)

### Prasyarat
1. Python 3.12 (`.venv`) + dependensi: `pip install -r requirements.txt`
2. Node.js 20+ + dependensi frontend: `cd frontend && npm install`
3. Salin `.env.example` menjadi `.env` dan isi `GEMINI_API_KEY` Anda (`GEMINI_MODEL=gemini-3.5-flash-lite`).

### Peluncuran Cepat
- **Windows:** jalankan `run_demo.bat`
- **Linux / macOS:** jalankan `./run_demo.sh`

Akses aplikasi di:
- **Flagship Web UI:** `http://127.0.0.1:5173`
- **FastAPI Swagger Docs:** `http://127.0.0.1:8000/docs`
- **Audit HITL (Internal / Dosen):** `http://127.0.0.1:5173/admin/hitl`

---

## Pengujian Otomatis
```bash
# Pengujian API V1 & HITL
python -m tests.test_api

# Pengujian 3-Tier Agentic RAG V2, SSE Streaming, Multi-Turn, & SQLite Persistence
python -m tests.test_rag_v2

# Evaluasi Kuantitatif 30 Kueri (Milestone 2)
python -m tests.run_eval
```
