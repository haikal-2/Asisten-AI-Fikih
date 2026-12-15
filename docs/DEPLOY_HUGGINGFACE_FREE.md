# Panduan Deploy 100% Gratis — Hugging Face Spaces (Docker)

Arsitektur Flagship V2 (**React + Vite + FastAPI + ChromaDB + `intfloat/multilingual-e5-small`**) sudah dikonfigurasi agar dapat di-deploy **100% gratis tanpa kartu kredit** dalam **1 container** di **Hugging Face Spaces** (16 GB RAM, 2 vCPU).

## Langkah Deploy (5 Menit)

1. **Buat Space Baru:**
   - Buka https://huggingface.co/new-space
   - Isi **Space name** (mis. `asisten-ai-fikih`).
   - Pilih **Space SDK**: `Docker` -> Template: `Blank`.
   - Pilih **Hardware**: `CPU basic · 2 vCPU · 16 GB · FREE`.
   - Klik **Create Space**.

2. **Tambahkan API Key di Space Secrets (Aman, Tidak Masuk Git):**
   - Buka tab **Settings** pada Space Anda -> bagian **Variables and secrets**.
   - Klik **New secret**:
     - Name: `GEMINI_API_KEY`
     - Value: *(isi API Key Google Gemini Anda)*
   - *(Opsional)* Klik **New variable**:
     - Name: `GEMINI_MODEL`
     - Value: `gemini-3.5-flash-lite`

3. **Push Kode ke Hugging Face Space:**
   Jalankan perintah berikut dari dalam folder `Asisten-AI-Fikih`:
   ```bash
   git remote add hf https://huggingface.co/spaces/<USERNAME_HF>/asisten-ai-fikih
   git push hf main
   ```
   *(Jika Space baru sudah berisi `README.md` bawaan dari Hugging Face, jalankan `git push hf main --force` atau tambahkan blok YAML di bawah ke bagian paling atas `README.md` di Space Anda).*

4. **Header YAML yang Dibutuhkan Hugging Face Spaces (di baris paling atas `README.md` pada Space):**
   ```yaml
   ---
   title: Asisten AI Fikih Terbimbing
   emoji: 🕌
   colorFrom: blue
   colorTo: indigo
   sdk: docker
   app_port: 7860
   ---
   ```

5. **Selesai!**
   - Tunggu proses build Docker selesai (~3–5 menit pada build pertama).
   - Aplikasi langsung online gratis di:
     - **Web UI Utama:** `https://<USERNAME_HF>-asisten-ai-fikih.hf.space`
     - **Swagger API:** `https://<USERNAME_HF>-asisten-ai-fikih.hf.space/docs`
     - **Audit HITL (Internal / Dosen):** `https://<USERNAME_HF>-asisten-ai-fikih.hf.space/admin/hitl`
