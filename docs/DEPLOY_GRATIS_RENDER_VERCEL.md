# Panduan Deploy 100% Gratis (Tanpa Kartu Kredit & Tanpa Docker)

Aplikasi **Asisten AI Fikih Terbimbing V2** sudah dilengkapi mode ringan `VECTOR_BACKEND=numpy` (TF-IDF Cosine + `BM25Okapi` + Multi-Query RRF + Gemini LLM `gemini-3.5-flash-lite`) yang hanya memakan **~65 MB RAM**, sehingga berjalan mulus di **Render Free (512 MB RAM)** tanpa PyTorch dan tanpa Docker.

---

## Cara A — Paling Gampang: 1 Tempat Saja di Render Free (0 Kartu Kredit)

1. Buka https://dashboard.render.com dan login menggunakan akun **GitHub** Anda.
2. Klik **New +** -> pilih **Web Service**.
3. Pilih repositori **`haikal-2/Asisten-AI-Fikih`**.
4. Isi konfigurasi berikut (pilih **Runtime: Python 3**, **Instance Type: Free $0/month**):
   - **Build Command:**
     ```bash
     pip install --upgrade pip && pip install -r requirements-cloud.txt && cd frontend && npm ci --no-audit --no-fund && npm run build
     ```
   - **Start Command:**
     ```bash
     uvicorn src.api.main:app --host 0.0.0.0 --port $PORT
     ```
5. Di bagian **Environment Variables**, tambahkan 3 variabel:
   - `GEMINI_API_KEY` = *(isi API Key Google Gemini Anda)*
   - `GEMINI_MODEL` = `gemini-3.5-flash-lite`
   - `VECTOR_BACKEND` = `numpy`
6. Klik **Deploy Web Service** (tunggu ~1–2 menit).
7. Selesai! Frontend React Flagship + Backend FastAPI langsung online dalam **1 URL gratis**:
   - Web UI: `https://asisten-ai-fikih.onrender.com`
   - Audit HITL (Dosen): `https://asisten-ai-fikih.onrender.com/admin/hitl`
   - Swagger Docs: `https://asisten-ai-fikih.onrender.com/docs`

> **Catatan Render Free:** Jika tidak diakses selama 15 menit, server otomatis tidur (*spin down*) dan butuh ~30 detik untuk bangun saat dibuka kembali.

---

## Cara B — Opsional Split (Vercel Free untuk Frontend + Render Free untuk Backend)

Jika ingin tampilan UI terbuka instan tanpa menunggu Render bangun:
1. Deploy Backend di **Render Free** dengan Build Command cukup: `pip install -r requirements-cloud.txt` dan Start Command `uvicorn src.api.main:app --host 0.0.0.0 --port $PORT`.
2. Buka https://vercel.com/new -> import repo `haikal-2/Asisten-AI-Fikih`:
   - **Root Directory:** `frontend`
   - **Framework Preset:** `Vite`
   - **Environment Variable:** `VITE_API_BASE_URL` = `https://<url-render-anda>.onrender.com`
   - Klik **Deploy**.
3. Kembali ke Render -> Environment Variables -> isi `EXTRA_ALLOWED_ORIGINS` = `https://<url-vercel-anda>.vercel.app`.
