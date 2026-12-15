# Laporan Evaluasi Awal Milestone 2 (Prinsip Al-Shidq)

- **Waktu Evaluasi (UTC):** `2026-12-15T08:44:10.698940+00:00`
- **Backend Retrieval:** `chromadb_multilingual_e5_bm25`
- **Jumlah Chunks Terindeks:** `521`
- **Similarity Threshold:** `0.45`

## Ringkasan Metrik Kuantitatif (30 Kueri Uji)

| Metrik Evaluasi | Hasil Aktual | Keterangan |
| :--- | :---: | :--- |
| **Retrieval Hit@1 (In-Scope)** | **100.0%** (20/20) | Ketepatan rujukan peringkat pertama |
| **Retrieval Hit@4 (In-Scope)** | **100.0%** (20/20) | Rujukan target muncul di Top-4 |
| **Citation Presence Rate** | **100.0%** (20/20) | Jawaban in-scope wajib disertai sitasi |
| **Safe Fallback Accuracy (Out-of-Scope)** | **100.0%** (10/10) | Ketahanan anti-halusinasi menolak di luar korpus |

## Catatan Transparansi
Angka di atas dihasilkan langsung oleh eksekusi `python -m tests.run_eval` terhadap korpus terkurasi berjumlah `521` chunks (Fatwa MUI/DSN-MUI resmi, Kitab *Safinatun Najah*, Kitab *Fathul Qarib al-Mujib*, dan Tafsir Kemenag RI) menggunakan backend `chromadb_multilingual_e5_bm25` tanpa klaim fiktif (Al-Shidq).
