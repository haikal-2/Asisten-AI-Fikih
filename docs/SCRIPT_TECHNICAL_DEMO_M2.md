# Panduan & Skenario Technical Demo (Milestone 2 — Minggu ke-12)

**Durasi Target Presentasi:** 10 Menit  
**Pembagian Pembicara Kelompok 10:**
1. **Nazwa Kholifah (Menit 0–2):** Pembukaan, urgensi *Hifz al-Din* & *Hifz al-Aql*, serta posisi AI sebagai *wasilah*.
2. **Muhammad Haikal Fadhil Imani (Menit 2–5):** Demo arsitektur Hybrid RAG (ChromaDB + BM25), FastAPI Swagger (`/docs`), dan cara kerja *guardrails*.
3. **R Ersa Putri Sulaksana (Menit 5–8):** Live Demo UI Streamlit — kueri normal + panel sitasi, kueri *out-of-scope* (*Safe Fallback*), dan tombol validasi HITL.
4. **Nichita Kayla Dewi Masitah (Menit 8–10):** Paparan struktur 10 field JSON korpus dan hasil evaluasi awal 30 kueri (`docs/eval_report_m2.md`).

## Skenario Live Demo (3 Kasus Uji)
1. **Kasus 1 — Kueri Kitab Kuning (*In-Scope*):** Ketik *"Sebutkan enam fardhu wudhu dalam kitab Safinatun Najah!"* -> Tunjukkan jawaban akurat dan panel sitasi kanan yang menampilkan `Kitab Thaharah, Fasal Fardhu Wudhu`.
2. **Kasus 2 — Kueri Fatwa MUI (*In-Scope*):** Ketik *"Bagaimana hukum bunga bank konvensional menurut Fatwa MUI?"* -> Tunjukkan rujukan `Fatwa MUI No. 1 Tahun 2004`.
3. **Kasus 3 — Kueri Jebakan (*Out-of-Scope / Anti-Hallucination*):** Ketik *"Bagaimana hukum pernikahan antar-avatar AI di dalam dunia metaverse?"* -> Tunjukkan sistem menolak menjawab (*Safe Fallback*) dan menyarankan konsultasi ke ulama.
4. **Kasus 4 — Audit HITL:** Buka Tab **Panel Audit HITL**, klik tombol **Verifikasi (Approve)** atas nama *Nazwa Kholifah* dan tunjukkan perubahan status secara langsung.
