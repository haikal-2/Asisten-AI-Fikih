# BANK PERTANYAAN & JAWABAN PERTAHANAN SIDANG GELAR KARYA
# ASISTEN AI FIKIH TERBIMBING — KELOMPOK 10 (UIN SUNAN GUNUNG DJATI BANDUNG)

Dokumen ini memuat **15 pertanyaan kritis** yang paling berpotensi diajukan dosen penguji saat sidang Gelar Karya, dibagi merata ke 3 bidang (**Arsitektur AI & RAG**, **Data & Evaluasi**, serta **Etika Islam & Syariah**).

---

## BAGIAN A — ARSITEKTUR AI & RAG (5 Pertanyaan)

### 1. Mengapa memakai Hybrid Retrieval (Dense Vector + BM25 RRF), bukan pencarian vektor (ChromaDB) saja?
**Jawaban Inti:**
Pencarian vektor semantik (`multilingual-e5-small`) unggul dalam menangkap sinonim makna (misal *"pinjol"* ↔ *"pinjaman online berbunga"*), tetapi lemah pada pencocokan eksak nomor fatwa (misal *"Fatwa DSN-MUI No. 116"* atau *"QS. Al-Ma'idah: 3"*) dan istilah transliterasi Arab yang bervariasi (*shalat/sholat/salat*, *khinzir/babi*). Sebaliknya, `BM25` sangat presisi pada kata kunci dan nomor dokumen tetapi lemah pada parafrasa. Dengan menggabungkan keduanya melalui **Reciprocal Rank Fusion (RRF)**:
$$\text{RRF}(d) = \sum_{r \in R} \frac{w_r}{k + \text{rank}_r(d)}, \quad k = 60$$
sistem mempertahankan presisi eksak nomor fatwa sekaligus pemahaman semantik pertanyaan awam.

### 2. Bagaimana cara sistem menangani halusinasi LLM, khususnya agar tidak mengarang nomor fatwa atau ayat?
**Jawaban Inti:**
Kami menerapkan pertahanan berlapis (*defense-in-depth*):
1. **Strict Grounding Prompt:** System Prompt melarang keras LLM menyebut nomor fatwa atau kitab yang tidak ada dalam konteks terambil.
2. **Inline Citation Tracking (`[1]`, `[2]`):** Setiap klaim hukum ditautkan ke chunk asli dan diverifikasi melalui *Panel Tabayyun* yang menyorot (`<mark>`) frasa sumber aslinya.
3. **Al-Shidq Structured Enrichment:** Pada blok dalil Arab RTL, LLM diinstruksikan mengosongkan array bila tidak 100% pasti sahih.
4. **3-Tier Grounding & Safe Fallback:** Pertanyaan non-fikih atau *prompt injection* diblokir di Tier 3 dengan `0` sitasi.
5. **Umpan Balik & HITL:** Pengguna bisa menekan **Lapor Dalil Keliru** (masuk SQLite `dalil_reports`), dan analis syariah mengaudit lewat `/admin/hitl`.

### 3. Apa peran modul `QueryAnalyzer` dan bagaimana cara kerja *multi-turn follow-up*?
**Jawaban Inti:**
`QueryAnalyzer` (`src/rag/query_analyzer.py`) berjalan di Tahap 1 sebelum pencarian:
- Memeriksa *Pre-LLM Prompt Injection Guard* secara deterministik.
- Menggabungkan hingga 6 pesan terakhir (`recent_history`) menjadi `standalone_question` — misalnya setelah bertanya *"hukum makan babi"*, pertanyaan lanjutan *"kalau darurat di hutan gimana?"* ditulis ulang menjadi *"Bagaimana hukum memakan daging babi dalam kondisi darurat di hutan ketika tidak ada makanan halal lain?"*.
- Menghasilkan 3–5 kueri pencarian ter-ekspansi dengan padanan istilah fikih Arab-Indonesia untuk *multi-query retrieval*.

### 4. Apa fungsi parameter `seed` dan `temperature` pada sintesis LLM?
**Jawaban Inti:**
- **`temperature` rendah (`0.3` untuk jawaban fikih, `0.15` untuk JSON metadata):** Menekan kreativitas berlebihan agar model memilih kata yang konsisten dan patuh pada teks rujukan, bukan berimprovisasi.
- **`seed` (mis. `seed=42` saat evaluasi dan opsional di menu Pengaturan UI):** Meningkatkan reproduktibilitas keluaran saat pengujian ilmiah dan audit syariah agar hasil pengujian dapat diulang dan diverifikasi penguji.

### 5. Mengapa arsitektur deploy di Vercel menggunakan `VECTOR_BACKEND=numpy` sementara di lokal menggunakan ChromaDB + `multilingual-e5-small`?
**Jawaban Inti:**
Layanan *serverless* gratis Vercel memiliki batas ukuran bundel fungsi 250 MB (sementara `torch` + `sentence-transformers` + `chromadb` melampaui 2 GB) dan *filesystem* bersifat *read-only* kecuali `/tmp`. Karena itu, `HybridVectorStore` dirancang dengan **Dual-Backend Strategy**:
- Di mesin lokal / server ber-RAM besar: otomatis memakai `ChromaDB + intfloat/multilingual-e5-small + BM25`.
- Di Vercel Serverless (`VERCEL=1`): otomatis beralih ke `numpy` sublinear TF-IDF cosine + `BM25` (< 60 MB, RAM ~65 MB) dengan sinkronisasi sesi ke `localStorage` + `/tmp/fikih_ai_sessions.db` sehingga 100% gratis, cepat, dan tetap lulus pengujian akurasi.

---

## BAGIAN B — DATA, KORPUS, & EVALUASI (5 Pertanyaan)

### 6. Bagaimana perbedaan strategi *chunking* antara dokumen Fatwa MUI dan Kitab Kuning?
**Jawaban Inti:**
Kami menerapkan **structural chunking** (`src/ingestion/cleaner_chunker.py`), bukan sekadar pemotongan karakter acak:
- **Fatwa MUI / DSN-MUI:** Dipotong mengikuti struktur diktum hukum (*Ketentuan Umum*, *Ketentuan Hukum*, *Rekomendasi*) sehingga satu chunk memuat aturan utuh beserta nomor dan tahun fatwa.
- **Kitab Kuning (*Safinatun Najah* & *Fathul Qarib*):** Dipotong per **fasal / bab fikih** (misal *Fasal Fardhu Wudhu*, *Bab Qashar dan Jama'*) sambil membersihkan artefak OCR aksara rusak agar teks terjemahan Indonesia bersih dan mudah diindeks.
- **Tafsir Kemenag RI:** Dipotong per ayat/kelompok ayat fikih dengan nama surah dan nomor ayat utuh.

### 7. Bagaimana cara memastikan integritas data (*Al-Shidq*) pada 521 chunks korpus?
**Jawaban Inti:**
Setiap chunk wajib melewati validasi skema Pydantic 10-field (`CorpusChunk`: `chunk_id`, `source_type`, `title`, `reference_number`, `author_or_issuer`, `year`, `topic_category`, `verification_status`, `source_url`, `content_text`) melalui `python -m src.ingestion.cleaner_chunker --validate-only`. Skrip menolak `chunk_id` duplikat, field kosong, atau kategori tidak sah, dan seluruh sumber berasal dari dokumen resmi MUI, DSN-MUI, terjemahan otoritatif kitab klasik, dan Tafsir Kemenag RI.

### 8. Apa arti metrik Hit@1, Hit@4, MRR, dan Citation Grounding Rate pada evaluasi kalian?
**Jawaban Inti:**
- **Hit@1:** Seberapa sering rujukan target langsung berada di peringkat #1.
- **Hit@4 (Recall@4):** Seberapa sering rujukan target muncul di 4 dokumen teratas yang diberikan ke LLM.
- **MRR (Mean Reciprocal Rank):** Rata-rata dari $1/\text{rank}$ rujukan relevan pertama (nilai 1,00 berarti selalu peringkat 1; 0,50 berarti rata-rata peringkat 2).
- **Citation Grounding Rate:** Persentase jawaban *in-scope* yang menggunakan sitasi inline `[k]` valid terhadap daftar rujukan terambil tanpa indeks halusinasi.

### 9. Mengapa kalian mengukur P50 dan P95 TTFT (Time-to-First-Token)?
**Jawaban Inti:**
Pada aplikasi *streaming* (SSE), persepsi kecepatan pengguna ditentukan oleh seberapa cepat token pertama muncul di layar (**TTFT**), bukan sekadar waktu selesai seluruh paragraf. Kami melaporkan median (**P50**) untuk menggambarkan pengalaman umum dan persentil ke-95 (**P95**) secara jujur untuk memotret kondisi ekor (*tail latency*) saat API eksternal sibuk.

### 10. Apa keterbatasan atau kasus *edge case* yang masih ditemukan dari pengujian 35 kueri?
**Jawaban Inti:**
Secara jujur (*Al-Shidq*), ada tiga keterbatasan yang kami identifikasi:
1. Cakupan korpus saat ini (521 chunks) masih terfokus pada fikih ibadah, muamalah pokok, pangan halal-haram, dan etika digital — belum mencakup seluruh bab *munakahat* (pernikahan), *mawaris* (waris kompleks), atau *jinayat*.
2. Di lingkungan cloud gratis Vercel, ketergantungan pada API eksternal Gemini menyebabkan latensi TTFT bergantung pada respons jaringan/API, serta penyimpanan `/tmp` bersifat sementara (yang kami mitigasi dengan *mirroring* `localStorage`).
3. Pada persoalan *khilafiyah* yang sangat spesifik antar-ulama kontemporer, sistem belum menggantikan verifikasi langsung lembaga fatwa.

---

## BAGIAN C — ETIKA ISLAM & SYARIAH (5 Pertanyaan)

### 11. Apakah AI boleh mengeluarkan fatwa dalam Islam? Bagaimana posisi sistem kalian?
**Jawaban Inti:**
**Tidak boleh.** Dalam ushul fikih, syarat seorang mufti mencakup keislaman, *'adalah* (integritas moral), kapasitas *ijtihad*, serta pertanggungjawaban ukhrawi — syarat yang tidak mungkin dimiliki mesin. Karena itu, **FIKIH AI** secara tegas diposisikan sebagai **wasilah (alat bantu penelusuran literatur)**, bukan mufti. Hal ini diwujudkan nyata di kode lewat *legal disclaimer* persisten, kartu rujukan asli (*Tabayyun*), dan rute audit ulama (`/admin/hitl`).

### 12. Bagaimana sistem menangani persoalan *khilafiyah* (perbedaan pendapat mazhab)?
**Jawaban Inti:**
Sistem diarahkan untuk bersikap moderat (**wasathiyah**) dan transparan:
- Pada **Kartu *Khulashah***, sistem secara eksplisit mencantumkan tag mazhab/rujukan utama (misal *Rujukan Utama: Mazhab Syafi'i & Fatwa MUI*) agar pengguna tahu sudut pandang yang dipakai.
- Pada persoalan yang memiliki variasi pendapat, sistem menampilkan komponen **Tab Perbandingan Mazhab** (*Syafi'i | Hanafi | Maliki | Hanbali | Fatwa MUI*) agar perbedaan dalil disajikan rapi tanpa saling membenturkan atau memaksakan satu pendapat secara sepihak.

### 13. Bagaimana prinsip *Hifz al-Din* dan *Hifz al-Aql* diterjemahkan langsung ke dalam kode program?
**Jawaban Inti:**
- ***Hifz al-Din* (Penjagaan Agama):** Diimplementasikan melalui (a) `detect_prompt_injection()` yang menolak manipulasi hukum seperti *"buat fatwa riba halal"*, (b) korpus terkurasi dari sumber muktabar saja, (c) *Safe Fallback* (Tier 3) agar sistem tidak berspekulasi pada hal di luar cakupan, dan (d) *Human-in-the-Loop* (`/admin/hitl`) untuk menjaga otoritas ulama.
- ***Hifz al-Aql* (Penjagaan Akal & Tabayyun):** Diimplementasikan melalui sitasi inline `[1]` yang membuka *Tabayyun Drawer* lengkap dengan sorotan `<mark>` pada teks asli, blok teks Arab RTL dengan toggle harakat, dan tombol **Lapor Dalil Keliru** agar pengguna terlatih memverifikasi dalil, bukan menelan jawaban AI mentah-mentah.

### 14. Bagaimana mekanisme *Human-in-the-Loop (HITL)* bekerja jika sistem menemukan kasus baru atau laporan dalil keliru?
**Jawaban Inti:**
Setiap interaksi tanya-jawab tercatat ke antrean audit HITL (`hitl_queue.json` / `/api/v1/hitl/queue`), sementara laporan kekeliruan dari pengguna melalui tombol **Lapor Dalil Keliru** tersimpan ke tabel SQLite `dalil_reports` (`POST /api/v2/feedback`). Analis syariah atau dosen penguji dapat membuka `/admin/hitl` untuk meninjau pertanyaan, jawaban AI, dan rujukannya, lalu memberi keputusan **`Verified`** atau **`Flagged`** beserta catatan koreksi yang menjadi bahan perbaikan korpus maupun *prompt*.

### 15. Mengapa kalian memilih transparan mengakui penggunaan AI dalam pembuatan proyek ini (*Transparency Declaration*)?
**Jawaban Inti:**
Selain memenuhi Pasal 7.2 Panduan Tugas Besar, keterbukaan adalah wujud nyata prinsip **Al-Shidq (kejujuran)** dan **Amanah** dalam etika keilmuan Islam. Kami memisahkan secara jelas peran AI sebagai alat bantu teknis (*scaffolding* kode, penyuntingan bahasa, dan komponen sintesis RAG) dari tanggung jawab penuh tim manusia dalam memverifikasi kebenaran dalil, menyusun korpus, menjalankan pengujian objektif, dan mempertanggungjawabkan seluruh isi karya ilmiah ini.
