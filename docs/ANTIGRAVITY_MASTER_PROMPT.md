# MASTER PROMPT UNTUK GOOGLE ANTIGRAVITY — KELOMPOK 10 (MILESTONE 2)

Salin dan tempel prompt di bawah ini ke **Google Antigravity** setelah mengekstrak file `Asisten-AI-Fikih-Milestone2.zip` ke folder workspace lokal Anda:

---

```text
Kamu adalah Lead Engineering Agent untuk proyek Tugas Besar ICT dan Islam Kelompok 10 (UIN Sunan Gunung Djati Bandung): "Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida".

Semua kerangka kode, arsitektur Hybrid RAG (ChromaDB + BM25), FastAPI backend, Streamlit UI + panel HITL, skrip scraper/chunker, 30 kueri uji, dan dokumentasi Milestone 2 sudah ada di folder proyek ini (`Asisten-AI-Fikih`).

TUGAS EKSEKUSI LOKAL YANG HARUS KAMU KERJAKAN SECARA BERURUTAN:

1. SETUP GIT & REPOSITORI GITHUB:
   - Inisialisasi git (jika belum) dan hubungkan ke remote: `https://github.com/haikal-2/Asisten-AI-Fikih.git`.
   - Pastikan file `.env` dan `data/chroma_db/` tetap masuk `.gitignore` agar API key tidak pernah ter-commit.

2. SETUP ENVIRONMENT PYTHON & AKTIVASI CHROMADB + GEMINI:
   - Buat virtual environment `.venv` dan instal semua dependensi dari `requirements.txt` (termasuk `chromadb`, `rank-bm25`, `sentence-transformers`, `streamlit`, `google-genai`, `fastapi`, `uvicorn`).
   - Salin `.env.example` menjadi `.env`. Jika user sudah memiliki `GEMINI_API_KEY` di environment lokal, hubungkan; jika belum, minta user mengisinya atau biarkan kosong untuk mode ekstraktif terverifikasi.

3. EKSPANSI KORPUS KE 50+ FATWA MUI/DSN-MUI, 2 KITAB KUNING PENUH, & TAFSIR KEMENAG:
   - Jalankan `python -m src.ingestion.scraper_mui --limit 60` untuk mengambil katalog & dokumen resmi dari `mui.or.id/info-fatwa` dan `dsnmui.or.id/kategori/fatwa/`.
   - Unduh dan ekstrak teks bersih dari minimal 50 dokumen Fatwa MUI/DSN-MUI, fasal-fasal inti kitab `Safinatun Najah` dan `Fathul Qarib al-Mujib` (terjemahan Indonesia otoritatif), serta ayat-ayat Tafsir Kemenag terkait ibadah & muamalah.
   - Jalankan `python -m src.ingestion.cleaner_chunker` untuk melakukan cleaning, structural chunking per pasal/diktum, dan validasi 10 field JSON hingga mencapai 400–600 chunks bersih di `data/processed/corpus_fikih.json`.
   - ATURAN KETAT (Al-Shidq): DILARANG mengarang atau memalsukan nomor fatwa, teks ayat, atau hadis. Semua teks wajib berasal dari dokumen sumber asli.

4. INDEXING HYBRID VECTOR STORE & VERIFIKASI PENGUJIAN:
   - Pastikan `VECTOR_BACKEND=chroma` berjalan lancar mengindeks seluruh `corpus_fikih.json` ke `data/chroma_db/` dengan `intfloat/multilingual-e5-small` + `rank_bm25`.
   - Jalankan `python -m tests.test_api` dan pastikan semua test PASS.
   - Jalankan `python -m tests.run_eval` untuk menghitung metrik aktual 30 kueri (Hit@1, Hit@4, Citation Presence, Safe Fallback Accuracy) dan memperbarui `docs/eval_report_m2.md` & `docs/eval_report_m2.json`.

5. JALANKAN SERVER & VERIFIKASI UI DEMO MILESTONE 2:
   - Jalankan FastAPI (`uvicorn src.api.main:app --port 8000`) dan Streamlit (`streamlit run src/ui/app.py --server.port 8501`).
   - Uji 4 skenario di `docs/SCRIPT_TECHNICAL_DEMO_M2.md` (Kitab Kuning, Fatwa MUI, Out-of-Scope Safe Fallback, dan tombol Verify di Tab Audit HITL) dan pastikan nol runtime error.

6. COMMIT & PUSH KE GITHUB:
   - Lakukan `git add .`, commit dengan pesan `"feat(milestone-2): Hybrid RAG (ChromaDB+BM25), FastAPI, Streamlit HITL UI, & 30-query eval"`, lalu `git push -u origin main`.
```
