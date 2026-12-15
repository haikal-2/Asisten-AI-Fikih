# Panduan Deploy 100% Gratis di Vercel All-in-One (Frontend React + Backend FastAPI + Korpus 521 Chunks)

Tidak perlu Render, tidak perlu Railway, tidak perlu Docker, dan tidak perlu kartu kredit.
Frontend React (`frontend/`), Backend FastAPI (`api/index.py` -> `src/api/main.py`), dan korpus 521 rujukan (`data/processed/corpus_fikih.json`) semuanya ter-deploy dalam **1 project Vercel** dan **1 URL**.

---

## Cara Deploy (3 Langkah, ±3 Menit)

1. Buka [vercel.com/new](https://vercel.com/new) dan login menggunakan akun **GitHub**.
2. Klik **Import** pada repositori **`haikal-2/Asisten-AI-Fikih`**.
   - **PENTING:** Biarkan **Root Directory** di `./` (root repo — **jangan** diubah ke `frontend/`!).
   - Vercel otomatis membaca [vercel.json](../vercel.json) di root repo:
     - Frontend dibuild dari `frontend/` ke `frontend/dist`.
     - Backend Python FastAPI otomatis aktif di `/api/*` dan `/health` melalui `api/index.py` + `requirements.txt` ringan (< 60 MB).
     - Mode `VECTOR_BACKEND=numpy` dan folder tulis `/tmp` otomatis aktif di lingkungan Vercel.
3. Buka bagian **Environment Variables** dan tambahkan **1 variabel wajib saja**:
   - Name: `GEMINI_API_KEY`
   - Value: *(API Key Gemini kamu dari Google AI Studio)*
4. Klik **Deploy** dan tunggu ~1–2 menit.

---

## Verifikasi Setelah Live
- Buka `https://<nama-project-kamu>.vercel.app/health` -> pastikan muncul `"status": "ok"` dan `"total_chunks": 521`.
- Buka `https://<nama-project-kamu>.vercel.app/` -> coba klik salah satu kartu studi kasus (*Ibadah & Perjalanan*, *Muamalah & E-Commerce*, *Kehalalan Pangan*).
- Riwayat percakapan & Bookmark disinkronkan otomatis ke `localStorage` browser + SQLite `/tmp`, sehingga tetap tersimpan meski serverless *cold start*.
- Halaman Audit HITL dosen tetap tersedia di `https://<nama-project-kamu>.vercel.app/admin/hitl`.
