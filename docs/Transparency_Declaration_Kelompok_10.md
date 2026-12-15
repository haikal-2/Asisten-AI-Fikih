# LEMBAR PERNYATAAN KONTRIBUSI & *TRANSPARENCY DECLARATION* PENGGUNAAN AI

**Mata Kuliah:** ICT dan Islam (Proyek UAS / Milestone 3 — Gelar Karya)  
**Program Studi:** Teknik Informatika, Fakultas Sains dan Teknologi  
**Institusi:** Universitas Islam Negeri (UIN) Sunan Gunung Djati Bandung  
**Judul Proyek:** Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida (*3-Tier Agentic Hybrid RAG & Tabayyun Sitasi*)  
**Kelompok:** Kelompok 10  
**URL Aplikasi Live:** https://asisten-ai-fikih.vercel.app/  
**Repositori GitHub Publik:** https://github.com/haikal-2/Asisten-AI-Fikih  
**Tanggal:** 15 Desember 2026  

---

## 1. Pernyataan Kontribusi Anggota Kelompok

Kami yang bertanda tangan di bawah ini menyatakan bahwa proyek ini dikerjakan secara kolaboratif oleh seluruh anggota Kelompok 10 dengan pembagian tanggung jawab dan porsi kontribusi aktual sebagai berikut:

| No | NIM | Nama Lengkap | Peran Utama | Modul & Kontribusi Spesifik | Kontribusi | Tanda Tangan |
| :---: | :--- | :--- | :--- | :--- | :---: | :---: |
| 1 | `1247050138` | **Nazwa Kholifah** | Project Manager & Sharia Compliance Analyst | Manajemen milestone, penyusunan landasan syariah (*Hifz al-Din*, *Hifz al-Aql*, *Tabayyun*), audit kepatuhan fikih & *disclaimer* hukum, perancangan skenario uji *khilafiyah* & HITL, penyusunan bagian etika laporan IEEE. | **25%** | __________________ |
| 2 | `1247050086` | **Muhammad Haikal Fadhil Imani** | Lead AI Developer | Arsitektur 3-Tier Agentic Hybrid RAG (`QueryAnalyzer`, ChromaDB + `multilingual-e5-small` + BM25 RRF, Gemini SSE Streaming), FastAPI backend, persistensi SQLite + `localStorage` sync, guardrails *prompt injection*, deployment Vercel Multi-Service & rilis GitHub. | **25%** | __________________ |
| 3 | `1247050142` | **Nichita Kayla Dewi Masitah** | Data Engineer & Quality Assurance | Ekstraksi, *cleaning*, *structural chunking* 521 potongan teks otoritatif (Fatwa MUI, DSN-MUI, *Safinatun Najah*, *Fathul Qarib*, Tafsir Kemenag), validasi skema 10 field JSON, eksekusi benchmark 35 kueri final, serta verifikasi metrik aktual. | **25%** | __________________ |
| 4 | `1247050099` | **R Ersa Putri Sulaksana** | UI/UX Designer & Technical Writer | Perancangan antarmuka *dark-mode citation-first* React/Vite (`FikihEmblem`, *Khulashah*, kartu dalil Arab RTL + toggle harakat, tab Mazhab, *Tabayyun Drawer*), penulisan Laporan Ilmiah IEEE, slide Gelar Karya, dan naskah demo 1080p. | **25%** | __________________ |

---

## 2. *Transparency Declaration* Penggunaan AI Generatif (Pasal 7.2 Panduan Tugas Besar)

Sesuai komitmen kejujuran ilmiah (*Al-Shidq*) dan ketentuan Pasal 7.2 Panduan Tugas Besar ICT dan Islam, Kelompok 10 mengungkapkan secara terbuka seluruh penggunaan alat berbasis AI generatif dalam pengembangan proyek dan penulisan laporan ini:

| No | Area Penggunaan | Alat / Model AI | Lingkup Bantuan yang Diberikan | Verifikasi & Kendali Manusia (Tim Kelompok 10) |
| :---: | :--- | :--- | :--- | :--- |
| 1 | **Pengembangan Kode, Refactoring & Pengujian** | Google Antigravity (berbasis model Google Gemini) | Membantu *scaffolding* antarmuka React/Vite/Tailwind, penyusunan endpoint FastAPI SSE, perbaikan *bug* kompatibilitas serverless Vercel, dan penulisan skrip pengujian otomatis (`pytest` & Playwright). | Seluruh kode ditinjau, dijalankan secara lokal dan di produksi (`asisten-ai-fikih.vercel.app`), serta diuji melalui `npm run build`, `test_api`, `test_rag_v2`, dan audit visual Playwright oleh tim. |
| 2 | **Penyuntingan Bahasa & Pemformatan Dokumen** | Google Antigravity (Google Gemini) | Membantu perbaikan struktur kalimat akademis Bahasa Indonesia, tata letak format IEEE 2 kolom, dan pembuatan skrip visualisasi grafik `matplotlib` dari berkas JSON aktual. | Seluruh klaim hukum fikih, nomor fatwa, ayat Al-Qur'an, dan angka metrik evaluasi **tidak dikarang oleh AI**, melainkan diverifikasi silang dari dokumen resmi MUI/DSN-MUI, Kemenag RI, kitab klasik, serta keluaran mentah `docs/eval_report_final.json`. |
| 3 | **Komponen Runtime Aplikasi (Sistem RAG)** | Google Gemini API (`gemini-3.5-flash-lite`) & `intfloat/multilingual-e5-small` | Bertindak sebagai *Query Analyzer* dan mesin sintesis bahasa alami yang **terikat ketat** pada konteks hasil temu kembali korpus (*Retrieval-Augmented Generation*) serta menghasilkan metadata terstruktur (*Khulashah*, sorotan sitasi). | Sistem dilengkapi *guardrails* anti-halusinasi, larangan membuat nomor fatwa palsu, penolakan *prompt injection*, tombol **Lapor Dalil Keliru**, *Panel Tabayyun* sumber asli, serta antrean verifikasi **Human-in-the-Loop (`/admin/hitl`)**. |

---

## 3. Sumpah Kejujuran Akademik (*Al-Shidq*)

Kami menyatakan dengan sesungguhnya bahwa:
1. **Tidak ada plagiarisme kode maupun naskah** dari karya pihak lain tanpa sitasi yang sah.
2. **Tidak ada fabrikasi atau manipulasi angka evaluasi:** seluruh persentase *Hit@1*, *Hit@4*, *MRR*, *Citation Grounding*, *Multi-Turn*, *Safe Fallback*, dan latensi pada Laporan Ilmiah IEEE berasal 100% dari eksekusi nyata `python -m tests.run_eval_final` (`seed=42`).
3. **Tidak ada pemalsuan dalil agama:** seluruh 521 potongan teks di `data/processed/corpus_fikih.json` berasal dari sumber otoritatif (MUI, DSN-MUI, terjemahan *Safinatun Najah* & *Fathul Qarib*, dan Tafsir Kemenag RI).
4. Kami memahami bahwa aplikasi ini berfungsi sebagai **wasilah pencarian literatur fikih**, bukan pengganti mufti atau otoritas fatwa resmi.

Bandung, 15 Desember 2026  
Mengetahui dan menyetujui seluruh anggota Kelompok 10:

1. **Nazwa Kholifah** (`1247050138`) — *(tanda tangan)*
2. **Muhammad Haikal Fadhil Imani** (`1247050086`) — *(tanda tangan)*
3. **Nichita Kayla Dewi Masitah** (`1247050142`) — *(tanda tangan)*
4. **R Ersa Putri Sulaksana** (`1247050099`) — *(tanda tangan)*
