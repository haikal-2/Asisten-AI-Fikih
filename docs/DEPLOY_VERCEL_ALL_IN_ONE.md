# Panduan Deploy 100% Gratis di Vercel Services (Multi-Service: Frontend Vite + Backend FastAPI)

Repositori ini dikonfigurasi menggunakan **Vercel Services** (`vercel.json` di root repo) sehingga **Frontend React (`frontend/`)** dan **Backend FastAPI (`api/index.py` -> `src/api/main.py`)** + korpus 521 rujukan (`data/processed/corpus_fikih.json`) ter-deploy bersama dalam **1 project Vercel** dan **1 domain**.

---

## Arsitektur Routing (`vercel.json`)
- Service **`backend`** (`root: "."`, `framework: "fastapi"`): melayani `/api/(.*)` dan `/health`.
- Service **`frontend`** (`root: "frontend"`, `framework: "vite"`): melayani `/(.*)` (termasuk `/admin/hitl` via `frontend/vercel.json`).
- Tidak diperlukan *server-side service binding* karena `frontend` adalah static Vite SPA yang memanggil `backend` secara *same-origin* dari browser ke `/api/*`.

---

## Cara Deploy (3 Langkah)

1. Buka [vercel.com/new](https://vercel.com/new) -> login GitHub -> **Import** repo **`haikal-2/Asisten-AI-Fikih`**.
2. Biarkan **Root Directory** pada `./` (root repo). Vercel otomatis mendeteksi konfigurasi multi-service di `vercel.json`.
3. Di **Environment Variables**, tambahkan **1 variabel wajib**:
   - Name: `GEMINI_API_KEY`
   - Value: *(API Key Gemini kamu dari Google AI Studio)*
4. Klik **Deploy**.

### Uji Lokal dengan Vercel CLI
```bash
vercel dev
```

### Verifikasi Setelah Live
- `https://<domain-kamu>.vercel.app/health` -> pastikan `"status": "ok"` dan `"total_chunks": 521`.
- `https://<domain-kamu>.vercel.app/` -> halaman utama **FIKIH AI** siap digunakan.
- `https://<domain-kamu>.vercel.app/admin/hitl` -> halaman Audit HITL untuk dosen/penguji.
