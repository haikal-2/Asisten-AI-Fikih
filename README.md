# Asisten AI Fikih Terbimbing (Model Fatwa Hibrida) — Kelompok 10

Repositori Tugas Besar Mata Kuliah **ICT dan Islam** — Program Studi Teknik Informatika, UIN Sunan Gunung Djati Bandung (TA 2026/2027).  
**GitHub:** `https://github.com/haikal-2/Asisten-AI-Fikih.git`

## Anggota Kelompok 10
| NIM | Nama | Peran |
| :--- | :--- | :--- |
| 1247050138 | Nazwa Kholifah | Project Manager & Sharia Compliance Analyst |
| 1247050086 | Muhammad Haikal Fadhil Imani | Lead AI Developer |
| 1247050142 | Nichita Kayla Dewi Masitah | Data Engineer & Quality Assurance |
| 1247050099 | R Ersa Putri Sulaksana | UI/UX & Technical Writer |

## Arsitektur Teknis (Hybrid RAG)
- **Hybrid Vector Store:** **ChromaDB** (embedded persistent vector store dengan `intfloat/multilingual-e5-small`) + **BM25Okapi** (sparse keyword matching untuk istilah fikih Arab-Indonesia).
- **Guardrails & Safe Fallback:** Penolakan otomatis jika skor kemiripan konteks berada di bawah `SIMILARITY_THRESHOLD` (*Hifz al-Din*).
- **Source Citation Tracking:** Setiap jawaban menautkan nomor fatwa/fasal kitab, kutipan teks asli, dan URL sumber resmi (*Tabayyun*).
- **Human-in-the-Loop (HITL):** Antrean dan tombol validasi (`verified` / `flagged`) bagi *Sharia Compliance Analyst*.

## Instalasi & Menjalankan Purwarupa
```bash
# 1. Buat virtual environment & instal dependensi
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Konfigurasi environment
cp .env.example .env
# (Opsional) Isi GEMINI_API_KEY di .env. Jika kosong, sistem memakai mode ekstraktif bebas halusinasi.

# 3. Jalankan Backend FastAPI (Terminal 1)
uvicorn src.api.main:app --reload --port 8000

# 4. Jalankan Frontend Streamlit (Terminal 2)
streamlit run src/ui/app.py --server.port 8501
```

## Pengujian & Evaluasi (30 Kueri Uji)
```bash
# Pengujian integrasi API
python -m tests.test_api

# Evaluasi 30 kueri (20 in-scope + 10 out-of-scope)
python -m tests.run_eval
```

## Dokumentasi Endpoint API
- `GET /health` — Cek status backend dan statistik korpus.
- `GET /api/v1/corpus/stats` — Ringkasan jumlah chunk per sumber dan kategori.
- `POST /api/v1/ask` — Tanya fikih (Hybrid RAG + Guardrails + Sitasi).
- `GET /api/v1/hitl/queue` — Lihat antrean log interaksi HITL.
- `POST /api/v1/hitl/verify` — Verifikasi atau tandai jawaban oleh analis syariah.
