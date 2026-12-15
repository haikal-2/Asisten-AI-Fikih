# Lembar Audit Kepatuhan Etika & Syariah (Milestone 2)

**Proyek:** Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida (Topik A)  
**Kelompok 10:** Nazwa Kholifah (Sharia Compliance Analyst), Muhammad Haikal Fadhil Imani (Lead AI), Nichita Kayla Dewi Masitah (Data & QA), R Ersa Putri Sulaksana (UI/UX & Writer)

## 1. Pemetaan Prinsip Syariah ke Implementasi Kode (*Sharia-by-Design*)

| Prinsip Syariah / Dalil | Mekanisme Teknis di Dalam Kode | Lokasi File | Status Audit |
| :--- | :--- | :--- | :---: |
| **Hifz al-Din** (Kemurnian Ajaran) & HR. Bukhari-Muslim (Larangan Fatwa Tanpa Ilmu) | Pembatasan `SIMILARITY_THRESHOLD`, `SYSTEM_GUARDRAIL_PROMPT`, dan penolakan otomatis `SAFE_FALLBACK_MESSAGE` saat skor rendah. | `src/rag/guardrails.py`, `src/config.py` | Terpenuhi |
| **Hifz al-Aql** & **QS. Al-Hujurat: 6** (Prinsip Tabayyun) | Fitur `Source Citation Tracking` yang mengembalikan nomor fatwa/pasal, teks kutipan asli, dan tautan resmi (`source_url`) di panel UI. | `src/rag/guardrails.py`, `src/ui/app.py` | Terpenuhi |
| **QS. An-Nahl: 43** (Otoritas Ahli Ilmu) | Alur **Human-in-the-Loop (HITL)**: endpoint `/api/v1/hitl/verify` dan Tab Audit HITL agar analis syariah/ustaz dapat memverifikasi (`verified`) atau menandai (`flagged`) jawaban. | `src/rag/pipeline.py`, `src/api/main.py`, `src/ui/app.py` | Terpenuhi |
| **Al-Shidq** (Kejujuran Ilmiah) | Evaluasi otomatis 30 kueri menghasilkan metrik aktual tanpa klaim fiktif (`eval_report_m2.md`). | `tests/run_eval.py`, `tests/eval_queries.json` | Terpenuhi |

## 2. Catatan Audit Milestone 2
- **Kekuatan:** Sistem berhasil menolak 100% kueri di luar domain (out-of-scope) tanpa memaksakan jawaban.
- **Tindak Lanjut Menuju Milestone 3:** Perluas korpus dari starter terverifikasi menjadi minimal 50 dokumen penuh Fatwa MUI/DSN-MUI dan seluruh fasal *Safinatun Najah* + *Fathul Qarib* (400–600 chunks), lalu jalankan ulang audit sampel bersama Nazwa Kholifah.
