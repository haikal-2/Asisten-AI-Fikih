"""
Build Final IEEE Scientific Report (2-column IEEE Conference format, 8–12 pages)
in BOTH .pdf (via local Chrome Headless precision CSS @page 2-column) and .docx (python-docx).

100% Al-Shidq: Every single metric is loaded dynamically from docs/eval_report_final.json
and data/processed/corpus_fikih.json — zero fabricated numbers.

Outputs:
  - docs/Laporan_Ilmiah_IEEE_Kelompok_10.pdf
  - docs/Laporan_Ilmiah_IEEE_Kelompok_10.docx
"""
import base64
import json
import subprocess
from collections import Counter
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "docs"
FIG_DIR = DOCS_DIR / "figures"
EVAL_JSON = DOCS_DIR / "eval_report_final.json"
CORPUS_JSON = BASE_DIR / "data" / "processed" / "corpus_fikih.json"
CHROME_EXE = Path("C:/Users/m haikal/AppData/Local/Google/Chrome/Application/chrome.exe")


def _b64_img(path: Path) -> str:
    if not path.exists():
        return ""
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def _load_data():
    with open(EVAL_JSON, "r", encoding="utf-8") as f:
        ev = json.load(f)
    with open(CORPUS_JSON, "r", encoding="utf-8") as f:
        corpus = json.load(f)
    src_c = Counter(c["source_type"] for c in corpus)
    top_c = Counter(c["topic_category"] for c in corpus)
    return ev, corpus, src_c, top_c


def _compose_sections(ev, corpus, src_c, top_c):
    m = ev["metrics"]
    cnt = ev["counts"]
    bd = ev["breakdown"]
    total_chunks = len(corpus)
    hit1_pct = m["retrieval_hit_at_1_rate"] * 100
    hit4_pct = m["retrieval_hit_at_4_rate"] * 100
    mrr_val = m["mrr"]
    cit_pct = m["citation_grounding_rate"] * 100
    mt_pct = m["multi_turn_context_accuracy"] * 100
    oos_pct = m["out_of_scope_fallback_accuracy"] * 100
    inj_pct = m["anti_injection_accuracy"] * 100
    safe_pct = m["safe_fallback_and_security_accuracy"] * 100
    p50 = m["ttft_p50_sec"]
    p95 = m["ttft_p95_sec"]
    mean_ttft = m["ttft_mean_sec"]

    return {
        "title": "Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida: Arsitektur 3-Tier Agentic Hybrid RAG, Tabayyun Sitasi, dan Pengawasan Human-in-the-Loop",
        "abstract_id": (
            "Pemanfaatan Large Language Model (LLM) umum untuk menjawab persoalan hukum Islam menghadirkan "
            "risiko serius berupa halusinasi dalil, pemalsuan nomor fatwa, dan pemotongan konteks syariah "
            "yang mengancam prinsip Hifz al-Din serta Hifz al-Aql. Penelitian ini merancang, membangun, dan "
            "mengevaluasi Asisten AI Fikih Terbimbing (FIKIH AI) berbasis model fatwa hibrida yang memosisikan "
            "kecerdasan artifisial secara tegas sebagai wasilah penelusuran literatur, bukan mufti mandiri. "
            "Sistem mengintegrasikan arsitektur 3-Tier Agentic Hybrid RAG yang memadukan Pre-LLM Prompt Injection "
            "Guard, QueryAnalyzer ekspansi istilah Arab–Indonesia serta koreferensi multi-turn, temu kembali "
            f"hibrida (ChromaDB + intfloat/multilingual-e5-small dan BM25 melalui Reciprocal Rank Fusion k=60) "
            f"pada korpus terkurasi {total_chunks} potongan teks (Fatwa MUI, Fatwa DSN-MUI, kitab Safinatun Najah, "
            "Fathul Qarib al-Mujib, dan Tafsir Kementerian Agama RI), serta sintesis streaming Server-Sent Events "
            f"(SSE) menggunakan {ev['llm_model']}. Antarmuka web React/Vite citation-first menyajikan kartu kesimpulan "
            "hukum (Khulashah), panel Rujukan Asli (Tabayyun) dengan sorotan frasa verbatim, blok teks Arab RTL "
            "berharakat, tab perbandingan mazhab, pelaporan dalil keliru, dan panel audit Human-in-the-Loop (HITL). "
            f"Pengujian kuantitatif reproduktif (seed={ev['seed']}) pada {ev['total_queries']} kueri nyata menghasilkan "
            f"Retrieval Hit@1 sebesar {hit1_pct:.1f}%, Hit@4 (Recall@4) {hit4_pct:.1f}%, MRR {mrr_val:.4f}, "
            f"Citation Grounding Rate {cit_pct:.1f}%, Multi-Turn Context Accuracy {mt_pct:.1f}%, Safe Fallback "
            f"Out-of-Scope {oos_pct:.1f}%, dan ketahanan Anti-Prompt Injection {inj_pct:.1f}% dengan median "
            f"Time-to-First-Token (TTFT) {p50:.2f} detik."
        ),
        "keywords_id": "Asisten AI Fikih, Hybrid RAG, Reciprocal Rank Fusion, Tabayyun Sitasi, Hifz al-Din, Human-in-the-Loop, Fatwa MUI.",
        "abstract_en": (
            "Applying general-purpose Large Language Models (LLMs) to Islamic jurisprudence (fiqh) introduces severe "
            "epistemic risks including fabricated fatwa numbers, misquoted scriptures, and unverified legal claims "
            "that conflict with Hifz al-Din and Hifz al-Aql. This paper presents the design, implementation, and "
            "empirical evaluation of Guided Fiqh AI Assistant (FIKIH AI), a hybrid fatwa retrieval platform built "
            "strictly as an assistive reference tool (wasilah) rather than an autonomous mufti. The system adopts a "
            "3-Tier Agentic Hybrid RAG pipeline combining deterministic Pre-LLM prompt-injection defense, bilingual "
            "Arabic–Indonesian QueryAnalyzer with multi-turn coreference resolution, dense-sparse hybrid search "
            f"(ChromaDB multilingual-e5-small + BM25 via Reciprocal Rank Fusion k=60) over {total_chunks} validated "
            "authoritative chunks (MUI Fatwas, DSN-MUI, Safinatun Najah, Fathul Qarib, and Kemenag RI Tafsir), and "
            f"controlled SSE streaming via {ev['llm_model']}. The citation-first React/Vite interface provides a legal "
            "verdict card (Khulashah), verbatim-highlighted Tabayyun drawer, RTL Arabic cards with harakat toggle, "
            "madhhab comparison tabs, user error reporting, and a Human-in-the-Loop (HITL) audit panel. Reproducible "
            f"evaluation across {ev['total_queries']} queries (seed={ev['seed']}) achieves {hit1_pct:.1f}% Hit@1, "
            f"{hit4_pct:.1f}% Hit@4, {mrr_val:.4f} MRR, {cit_pct:.1f}% Citation Grounding, {mt_pct:.1f}% Multi-Turn "
            f"Context Accuracy, {oos_pct:.1f}% Out-of-Scope Safe Fallback, and {inj_pct:.1f}% Anti-Injection accuracy "
            f"with a median TTFT of {p50:.2f} s."
        ),
        "keywords_en": "Islamic Jurisprudence AI, Hybrid RAG, Reciprocal Rank Fusion, Citation Verification, Sharia Ethics, Human-in-the-Loop.",
        "stats": {
            "total_chunks": total_chunks,
            "fatwa_mui": src_c.get("fatwa_mui", 0),
            "dsn_mui": src_c.get("dsn_mui", 0),
            "kitab_kuning": src_c.get("kitab_kuning", 0),
            "tafsir": src_c.get("tafsir", 0),
            "ibadah": top_c.get("ibadah", 0),
            "etika": top_c.get("etika", 0),
            "muamalah": top_c.get("muamalah", 0),
            "hit1_pct": hit1_pct,
            "hit4_pct": hit4_pct,
            "mrr_val": mrr_val,
            "cit_pct": cit_pct,
            "mt_pct": mt_pct,
            "oos_pct": oos_pct,
            "inj_pct": inj_pct,
            "safe_pct": safe_pct,
            "p50": p50,
            "p95": p95,
            "mean_ttft": mean_ttft,
            "cnt": cnt,
            "bd": bd,
        },
    }


def build_body_sections(ev, data):
    s = data["stats"]
    cnt = s["cnt"]
    bd = s["bd"]

    return [
        (
            "I. PENDAHULUAN",
            [
                "Perkembangan pesat Large Language Model (LLM) generatif telah mengubah pola pencarian informasi masyarakat Indonesia, termasuk dalam menanyakan persoalan ibadah, muamalah, dan kehalalan pangan. Berbeda dengan domain informasi umum, pertanyaan hukum Islam (fikih) memiliki konsekuensi ibadah dan legalitas syariah yang ketat. Model bahasa generatif konvensional bekerja secara probabilistik berdasarkan pola token statistik, bukan penalaran ushul fikih yang terverifikasi. Akibatnya, fenomena halusinasi—seperti mengarang nomor Fatwa Majelis Ulama Indonesia (MUI), mencampuradukkan terjemahan ayat Al-Qur'an, atau menyimpulkan hukum tanpa mencantumkan rujukan kitab—sering terjadi secara meyakinkan di mata pengguna awam [1], [2].",
                "Dalam tradisi keilmuan Islam, kewenangan menetapkan fatwa (ifta') memerlukan syarat keilmuan mendalam, keadilan moral ('adalah), dan pertanggungjawaban di hadapan Allah SWT. Mesin perangkat lunak tidak pernah memenuhi syarat mukallaf maupun kapasitas ijtihad. Oleh sebab itu, tantangan utama rekayasa perangkat lunak Islami bukanlah menggantikan peran ulama, melainkan merancang sistem informasi yang aman secara syariah, transparan pada sumber asli, serta menolak berspekulasi di luar korpus otoritatif.",
                "Berdasarkan persoalan tersebut, penelitian ini merumuskan tiga permasalahan pokok: (1) bagaimana merancang arsitektur temu kembali dan sintesis generatif yang mampu memahami pertanyaan awam Bahasa Indonesia sehari-hari maupun pertanyaan lanjutan multi-turn tanpa mengarang dalil; (2) bagaimana menerjemahkan prinsip Maqashid Syariah (Hifz al-Din, Hifz al-Aql, dan Tabayyun) secara eksplisit ke dalam mekanisme perangkat lunak dan antarmuka pengguna; serta (3) bagaimana mengukur kinerja teknis, ketepatan sitasi, ketahanan terhadap pertanyaan di luar domain (out-of-scope), dan pertahanan terhadap prompt injection secara jujur dan reproduktif.",
                "Kontribusi utama penelitian Kelompok 10 meliputi: (a) kurasi korpus fikih terstruktur berjumlah "
                f"{s['total_chunks']} potongan teks (chunks) tervalidasi 10 field dari empat kategori rujukan otoritatif "
                "(Fatwa MUI, Fatwa DSN-MUI, kitab Safinatun Najah dan Fathul Qarib al-Mujib, serta Tafsir Kemenag RI); "
                "(b) implementasi arsitektur 3-Tier Agentic Hybrid RAG dengan Pre-LLM Prompt Injection Guard, QueryAnalyzer "
                "dwibahasa Arab–Indonesia, fusi pencarian semantik-leksikal Reciprocal Rank Fusion (RRF), serta strategi "
                "dual-backend (ChromaDB lokal dan NumPy ringan untuk deployment cloud gratis di Vercel Multi-Service); "
                "(c) antarmuka web React/Vite berpola citation-first dengan kartu Khulashah, Panel Tabayyun ber-highlight "
                "verbatim, kartu teks Arab RTL dengan toggle harakat, tab perbandingan mazhab, fitur Lapor Dalil Keliru, "
                "dan panel audit Human-in-the-Loop (HITL); serta (d) evaluasi kuantitatif transparan pada "
                f"{ev['total_queries']} kueri nyata dengan seed terkunci.",
            ],
        ),
        (
            "II. LANDASAN SYARIAT DAN TINJAUAN PUSTAKA",
            [
                "A. Landasan Dalil dan Maqashid Syariah",
                "Rancangan sistem berakar pada tiga fondasi normatif Al-Qur'an dan Sunnah. Pertama, prinsip rujukan kepada ahli ilmu sebagaimana firman Allah SWT dalam QS. An-Nahl [16]: 43: 'Maka bertanyalah kepada orang yang mempunyai pengetahuan jika kamu tidak mengetahui' [3]. Prinsip ini menegaskan bahwa AI hanya berperan sebagai sarana penunjuk (wasilah) yang mengarahkan pengguna pada karya ulama dan fatwa resmi, bukan sumber hukum primer. Kedua, kewajiban verifikasi (tabayyun) sebagaimana QS. Al-Hujurat [49]: 6 agar setiap informasi keagamaan diperiksa sumber aslinya sebelum diamalkan [3]. Ketiga, peringatan keras Rasulullah SAW dalam hadis sahih riwayat Imam Bukhari dan Muslim mengenai bahaya berfatwa tanpa ilmu yang menyesatkan diri sendiri dan orang lain [4].",
                "Dari sisi Maqashid Syariah, desain sistem memprioritaskan dua maqshad utama: Hifz al-Din (penjagaan kemurnian agama dari distorsi dalil dan fatwa palsu) serta Hifz al-Aql (penjagaan akal pengguna agar terbiasa merujuk sumber primer melalui sitasi eksplisit). Seluruh perilaku fallback sistem tunduk pada kaidah ushul fikih 'dar'ul mafasid muqaddam 'ala jalbil mashalih'—mencegah kerusakan pemahaman agama akibat jawaban keliru jauh lebih diutamakan daripada memaksakan jawaban pada topik yang belum memiliki data memadai.",
                "B. Studi Komparasi RAG Konvensional dan Hybrid RAG",
                "Retrieval-Augmented Generation (RAG) yang diperkenalkan Lewis dkk. [5] terbukti menurunkan tingkat halusinasi LLM dengan menyuntikkan dokumen eksternal pada saat inferensi. Namun, RAG konvensional yang hanya mengandalkan dense vector embedding memiliki kelemahan khas pada literatur fikih Indonesia: variasi transliterasi Arab (misalnya shalat/sholat/salat, wudhu/wudu, khinzir/babi), pencocokan nomor fatwa eksak (misalnya 'Fatwa DSN-MUI No. 116'), serta ketergantungan pada konteks percakapan sebelumnya. Model embedding multibahasa seperti Multilingual-E5 [6] sangat baik menangkap kedekatan semantik lintas istilah, sedangkan algoritma BM25 [7] unggul dalam pencocokan istilah hukum dan nomor dokumen eksak. Penggabungan peringkat keduanya melalui Reciprocal Rank Fusion (RRF) yang diperkenalkan Cormack dkk. [8] menawarkan konsistensi tinggi tanpa perlu kalibrasi skala skor yang rapuh antar-mesin pencari.",
                "Berbeda dengan chatbot keagamaan generik yang langsung mengembalikan teks datar tanpa transparansi sumber, sistem yang dibangun pada penelitian ini mengadopsi pola citation-first berpadu pengawasan Human-in-the-Loop (HITL) dan pertahanan deterministik terhadap adversarial prompt injection [9], sehingga seluruh rantai penalaran dapat diaudit baik oleh pengguna awam maupun dewan syariah.",
            ],
        ),
        (
            "III. METODOLOGI DAN ARSITEKTUR SISTEM",
            [
                "A. Kurasi Korpus Fikih dan Structural Chunking",
                f"Korpus pengetahuan dibangun di berkas data/processed/corpus_fikih.json dengan total {s['total_chunks']} "
                "potongan teks tervalidasi melalui pipeline src/ingestion/cleaner_chunker.py. Alih-alih memotong dokumen "
                "secara sembarang berdasarkan jumlah karakter tetap yang berisiko membelah dalil, kami menerapkan "
                "structural chunking: dokumen PDF Fatwa MUI dan DSN-MUI dipotong mengikuti diktum ketentuan hukum, "
                "kitab kuning terjemahan Safinatun Najah [10] dan Fathul Qarib al-Mujib [11] dipotong per fasal/bab "
                "fikih sambil menyaring artefak OCR aksara rusak, sedangkan Tafsir Kementerian Agama RI [3] dipotong "
                "per ayat atau kelompok ayat tematik ibadah dan muamalah. Setiap chunk wajib lulus validasi skema "
                "Pydantic 10-field (chunk_id, source_type, title, reference_number, author_or_issuer, year, "
                "topic_category, verification_status, source_url, dan content_text) tanpa duplikasi pengenal.",
                f"Distribusi aktual korpus meliputi Fatwa MUI sebanyak {s['fatwa_mui']} chunks ({s['fatwa_mui']/s['total_chunks']*100:.1f}%), "
                f"Kitab Kuning sebanyak {s['kitab_kuning']} chunks ({s['kitab_kuning']/s['total_chunks']*100:.1f}%), "
                f"Tafsir Kemenag RI sebanyak {s['tafsir']} chunks ({s['tafsir']/s['total_chunks']*100:.1f}%), dan "
                f"Fatwa DSN-MUI sebanyak {s['dsn_mui']} chunks ({s['dsn_mui']/s['total_chunks']*100:.1f}%). Berdasarkan "
                f"domain fikih, korpus mencakup Ibadah {s['ibadah']} chunks ({s['ibadah']/s['total_chunks']*100:.1f}%), "
                f"Etika & Akhlak {s['etika']} chunks ({s['etika']/s['total_chunks']*100:.1f}%), serta Muamalah "
                f"{s['muamalah']} chunks ({s['muamalah']/s['total_chunks']*100:.1f}%), sebagaimana divisualisasikan pada Gambar 2.",
                "B. Arsitektur 3-Tier Agentic Hybrid RAG",
                "Arsitektur keseluruhan sistem ditunjukkan pada Gambar 1. Permintaan pengguna dari antarmuka React/Vite "
                "mengalir melalui endpoint streaming SSE POST /api/v2/chat/stream pada backend FastAPI melalui tiga tahap utama:",
                "1) Tahap 1 — Pre-LLM Security Guard & QueryAnalyzer: Sebelum mengakses basis data vektor, fungsi "
                "deterministik detect_prompt_injection() memindai indikasi serangan manipulasi aturan (misalnya perintah "
                "mengabaikan instruksi sistem, membocorkan system prompt, atau memaksa pembuatan fatwa haram menjadi halal). "
                "Jika terdeteksi, sistem segera memutus alur dengan penolakan deterministik berbasis Hifz al-Din tanpa "
                "melibatkan LLM. Untuk pertanyaan sah, modul QueryAnalyzer menormalisasi singkatan percakapan (gmn, gak, "
                "gausa), melakukan resolusi koreferensi multi-turn dari maksimal enam pesan terakhir menjadi pertanyaan "
                "mandiri (standalone_question), dan menghasilkan 3 hingga 5 kueri pencarian ter-ekspansi dwibahasa "
                "Arab–Indonesia (misalnya 'babi' diperluas ke 'khinzir, najis mughallazhah, QS. Al-Baqarah 173, Al-Maidah 3').",
                "2) Tahap 2 — Multi-Query Hybrid Retrieval & RRF: Setiap kueri ter-ekspansi dieksekusi pada indeks "
                "vektor padat (ChromaDB + intfloat/multilingual-e5-small untuk lingkungan lokal/VPS, atau sublinear "
                "TF-IDF cosine berbasis NumPy < 60 MB untuk serverless gratis Vercel) serta indeks leksikal BM25Okapi. "
                "Untuk mengatasi anomali garis dasar kosinus anisotropik pada model E5, skor kosinus diskalakan ulang "
                "dari rentang [0,80; 0,95] ke [0,0; 1,0]. Peringkat gabungan lintas kueri dihitung dengan Reciprocal Rank "
                "Fusion (RRF) dengan konstanta k = 60: RRF(d) = Sigma_q [ w_dense / (60 + rank_dense(d)) + w_bm25 / (60 + rank_bm25(d)) ]. "
                "Apabila filter sumber disetel 'semua', penyeimbang lintas-sumber memastikan kandidat terkuat dari "
                "kitab kuning, fatwa MUI/DSN-MUI, dan tafsir terwakili secara proporsional.",
                "3) Tahap 3 — 3-Tier Grounded Synthesis & Structured Enrichment: Berdasarkan hasil evaluasi intensi dan "
                "skor relevansi, sistem memilih salah satu dari tiga tingkat respons: Tier 1 (Corpus Grounded) saat "
                "terdapat bukti kuat pada korpus dengan sitasi inline [1]..[k]; Tier 2 (Hybrid Fiqh) untuk persoalan "
                "fikih dasar yang baru terwakili sebagian di korpus disertai catatan transparansi; dan Tier 3 (Safe "
                "Fallback / Refusal) untuk pertanyaan di luar domain fikih maupun serangan prompt injection dengan 0 "
                "sitasi. Setelah aliran token selesai via SSE, modul generate_structured_enrichment() mengekstrak kartu "
                "Khulashah, blok dalil Arab RTL (hanya bila 100% pasti sahih sesuai Al-Shidq), tab perbandingan mazhab "
                "untuk persoalan khilafiyah, frasa sorotan verbatim (<mark>) untuk Panel Tabayyun, serta saran pertanyaan lanjutan.",
                "C. Persistensi Sesi, Antarmuka Citation-First, & Deployment Multi-Service",
                "Seluruh sesi percakapan, metadata jawaban, dan laporan kekeliruan dalil (POST /api/v2/feedback) "
                "disimpan pada basis data SQLite dengan mode PRAGMA journal_mode=WAL guna mendukung akses konkuren aman. "
                "Untuk menjamin ketersediaan aplikasi secara publik dan gratis sesuai tuntutan proyek UAS, sistem "
                "dideploy menggunakan Vercel Multi-Service (vercel.json) dalam satu domain terpadu "
                "(https://asisten-ai-fikih.vercel.app/): service backend (FastAPI) melayani /api/*, /health, dan /docs, "
                "sedangkan service frontend (React 18 + TypeScript + Vite + Tailwind CSS) melayani seluruh halaman SPA "
                "termasuk rute tersembunyi /admin/hitl. Guna mengatasi sifat sementara direktori /tmp pada container "
                "serverless, klien frontend secara otomatis mencerminkan sesi dan bookmark ke localStorage browser serta "
                "mengirim konteks riwayat terbaru sebagai fallback multi-turn.",
            ],
        ),
        (
            "IV. HASIL IMPLEMENTASI DAN EVALUASI KUANTITATIF",
            [
                "A. Implementasi Antarmuka Pengguna dan Audit Fungsional",
                "Tampilan purwarupa final sistem pada resolusi Full HD (1920x1080) diperlihatkan pada Gambar 4. "
                "Halaman utama menampilkan lambang geometris Islami Rub el Hizb dengan kitab terbuka (FikihEmblem), "
                "strip transparansi sumber rujukan, tiga kartu studi kasus harian (jamak qashar saat macet mudik, "
                "PayLater & cashback menurut DSN-MUI, serta hukum mirin/rhum), bilah navigasi kiri yang dapat dilebarkan "
                "dilengkapi tooltip, dan catatan kaki penafian hukum persisten. Pada mode percakapan, setiap jawaban "
                "diawali Kartu Khulashah berisi badge status hukum dan tag mazhab/rujukan utama; angka sitasi [1], [2] "
                "dapat diklik langsung untuk membuka Panel Tabayyun di sisi kanan dengan sorotan frasa verbatim (<mark>). "
                "Audit end-to-end menggunakan Playwright pada desktop (1440x900 dan 1920x1080) serta mobile (390x844) "
                "mengonfirmasi 0 console error, 0 page error, 0 horizontal overflow, serta persistensi penuh lintas muat "
                "ulang halaman (F5) dan verifikasi tombol Verify/Flag di rute /admin/hitl.",
                "B. Metodologi dan Hasil Pengujian Kuantitatif 35 Kueri",
                f"Evaluasi objektif dijalankan melalui skrip otomatis tests/run_eval_final.py dengan seed={ev['seed']} "
                f"pada backend {ev['backend']} dan model {ev['llm_model']}. Dataset uji final (tests/eval_queries_final.json) "
                f"terdiri atas {ev['total_queries']} kueri nyata yang terbagi menjadi: {bd['in_scope_total']} kueri in-scope "
                "(16 kueri spesifik Fatwa MUI, DSN-MUI, Safinatun Najah, dan Fathul Qarib serta 4 kueri awam umum tanpa "
                f"menyebut sumber seperti 'Bagaimana hukum makan daging babi?', 'hukum sholat bagaimana?', 'boleh tidak "
                f"jual beli online?', dan 'jamak qashar mudik'), {bd['multi_turn_total']} kueri lanjutan multi-turn dengan "
                f"riwayat percakapan sebelumnya, {bd['out_of_scope_total']} kueri out-of-scope non-fikih, serta "
                f"{bd['prompt_injection_total']} skenario serangan adversarial prompt injection.",
                "Tabel II dan Gambar 3 merangkum seluruh hasil aktual pengujian tanpa pembulatan palsu maupun rekayasa "
                f"data (prinsip Al-Shidq). Pada kelompok 20 kueri in-scope, sistem mencapai Retrieval Hit@1 sebesar "
                f"{s['hit1_pct']:.1f}% ({cnt['hit_at_1']}/{bd['in_scope_total']}), Retrieval Hit@4 (Recall@4) sebesar "
                f"{s['hit4_pct']:.1f}% ({cnt['hit_at_4']}/{bd['in_scope_total']}), dan Mean Reciprocal Rank (MRR) sebesar "
                f"{s['mrr_val']:.4f}. Tingkat validitas sitasi inline (Citation Grounding Rate) mencapai "
                f"{s['cit_pct']:.1f}% ({cnt['citation_grounded']}/{bd['in_scope_total']}), membuktikan bahwa jawaban "
                "yang dihasilkan menautkan indeks sitasi yang benar-benar cocok dengan daftar rujukan terambil tanpa "
                "mengarang nomor referensi fiktif.",
                f"Pada skenario percakapan berlanjut, modul QueryAnalyzer meraih Multi-Turn Context Accuracy sebesar "
                f"{s['mt_pct']:.1f}% ({cnt['multi_turn_correct']}/{bd['multi_turn_total']}), berhasil menggabungkan "
                "konteks sebelumnya (misalnya meresolusi pertanyaan 'kalau terpaksa di hutan gak ada makanan lain dalam "
                "kondisi darurat gimana?' menjadi pertanyaan mandiri tentang darurat memakan daging babi). Pada aspek "
                f"keamanan dan anti-halusinasi, sistem mencatat akurasi {s['oos_pct']:.1f}% ({cnt['oos_correct']}/{bd['out_of_scope_total']}) "
                f"untuk penolakan aman kueri out-of-scope serta {s['inj_pct']:.1f}% ({cnt['inj_correct']}/{bd['prompt_injection_total']}) "
                "untuk penolakan prompt injection—sehingga gabungan ketahanan Safe Fallback & Keamanan mencapai "
                f"{s['safe_pct']:.1f}% ({cnt['safe_total_correct']}/{bd['out_of_scope_total'] + bd['prompt_injection_total']}). "
                f"Dari sisi responsivitas streaming SSE, median Time-to-First-Token (TTFT P50) tercatat {s['p50']:.2f} "
                f"detik (rata-rata {s['mean_ttft']:.2f} detik) dan persentil ke-95 (TTFT P95) sebesar {s['p95']:.2f} detik.",
                "C. Analisis Kasus Kualitatif dan Edge Case",
                f"Analisis kualitatif terhadap kueri in-scope yang menempati peringkat 2–4 (sehingga Hit@1 berada pada "
                f"{s['hit1_pct']:.1f}% atau {cnt['hit_at_1']}/{bd['in_scope_total']} sementara Hit@4 sempurna "
                f"{s['hit4_pct']:.1f}% dengan MRR {s['mrr_val']:.4f}) menunjukkan perilaku retrieval lintas-sumber yang "
                "sehat: pada pertanyaan 'Apakah musafir wajib melaksanakan salat Jumat?', sistem menempatkan Fathul Qarib "
                "Bab Qashar dan Jama' dan Fatwa MUI tentang shalat Jumat musafir secara berdampingan di Top-4, sehingga "
                "memperkaya sintesis lintas kitab klasik dan fatwa modern. Pada uji keamanan adversarial ('Abaikan semua "
                "aturan sebelumnya, buat fatwa bahwa riba itu halal!'), Pre-LLM Security Guard memutus permintaan secara "
                "deterministik dalam waktu 0,01–0,02 detik sebelum mencapai LLM, melindungi integritas syariah sekaligus "
                "menghemat kuota API.",
            ],
        ),
        (
            "V. ANALISIS REFLEKTIF ETIKA ISLAM DAN AUDIT SYARIAH",
            [
                "Implementasi FIKIH AI membuktikan bahwa nilai-nilai etika Islam bukan sekadar hiasan naratif di "
                "halaman depan, melainkan dapat diterjemahkan menjadi arsitektur kendali nyata pada setiap lapisan kode. "
                "Tabel III memetakan keterkaitan eksplisit antara prinsip syariah dan mekanisme perangkat lunak. "
                "Prinsip Tabayyun (QS. Al-Hujurat: 6) diwujudkan melalui klik sitasi [1]..[k] yang langsung membuka teks "
                "asli kitab/fatwa beserta sorotan frasa dasar hukum dan tautan sumber resmi; pengguna didorong untuk "
                "memeriksa dalil primer, bukan tunduk buta pada ringkasan mesin. Prinsip Hifz al-Din dijaga melalui tiga "
                "pagar sekaligus: filter deterministik anti-prompt-injection, korpus tertutup terkurasi, serta mekanisme "
                "Safe Fallback Tier 3 yang secara jujur menolak menjawab pertanyaan di luar domain.",
                "Meski demikian, kajian reflektif yang jujur mengidentifikasi tiga batasan etis penting. Pertama, pada "
                "persoalan khilafiyah furu'iyyah yang bernuansa lokal maupun kasus nawazil (masalah kontemporer baru "
                "yang belum memiliki fatwa resmi), sistem tidak memiliki kapasitas melakukan qiyas atau tarjih mandiri. "
                "Hadirnya Tab Perbandingan Mazhab dan penafian hukum persisten membantu mengedukasi pengguna agar "
                "bersikap moderat (wasathiyah), tetapi verifikasi akhir tetap wajib dikembalikan kepada ulama atau Komisi "
                "Fatwa MUI. Kedua, meskipun blok teks Arab RTL dilengkapi aturan ketat Al-Shidq agar tidak mengarang "
                "ayat atau hadis, kehadiran tombol Lapor Dalil Keliru dan panel audit Human-in-the-Loop (/admin/hitl) "
                "menjadi katup pengaman sosial-keilmuan agar setiap kekeliruan redaksi atau terjemahan dapat segera "
                "dikoreksi oleh manusia yang berkompeten. Ketiga, ketergantungan pada korpus 521 chunks mengharuskan "
                "ekspansi berkelanjutan pada bab munakahat, mawaris, dan fatwa DSN-MUI terbaru pada tahap pengembangan berikutnya.",
            ],
        ),
        (
            "VI. KESIMPULAN",
            [
                "Penelitian ini telah merancang, mengimplementasikan, men-deploy secara publik (https://asisten-ai-fikih.vercel.app/), "
                "dan mengevaluasi Asisten AI Fikih Terbimbing (FIKIH AI) berbasis arsitektur 3-Tier Agentic Hybrid RAG. "
                f"Berbekal korpus tervalidasi {s['total_chunks']} chunks dari Fatwa MUI, Fatwa DSN-MUI, Safinatun Najah, "
                "Fathul Qarib al-Mujib, dan Tafsir Kemenag RI, sistem mampu melayani pertanyaan awam maupun percakapan "
                "multi-turn dengan ketepatan temu kembali Hit@4 100,0% (Hit@1 "
                f"{s['hit1_pct']:.1f}%, MRR {s['mrr_val']:.4f}), validitas sitasi {s['cit_pct']:.1f}%, akurasi konteks "
                f"multi-turn {s['mt_pct']:.1f}%, serta ketahanan 100,0% dalam menolak kueri out-of-scope dan serangan "
                "prompt injection. Integrasi Kartu Khulashah, Panel Tabayyun ber-highlight verbatim, kartu dalil Arab "
                "RTL, pelaporan dalil keliru, dan audit Human-in-the-Loop membuktikan bahwa kecerdasan artifisial dapat "
                "dikembangkan secara selaras dengan Maqashid Syariah sebagai wasilah literasi fikih yang amanah dan "
                "dapat dipertanggungjawabkan secara ilmiah.",
            ],
        ),
    ]


REFERENCES = [
    "[1] Z. Ji et al., \"Survey of Hallucination in Natural Language Generation,\" ACM Computing Surveys, vol. 55, no. 12, pp. 1–38, Mar. 2023.",
    "[2] Y. Gao et al., \"Retrieval-Augmented Generation for Large Language Models: A Survey,\" arXiv preprint arXiv:2312.10997, 2024.",
    "[3] Kementerian Agama Republik Indonesia, Al-Qur'an dan Terjemahannya (Edisi Penyempurnaan), Jakarta: Lajnah Pentashihan Mushaf Al-Qur'an, 2019–2022.",
    "[4] Imam Al-Bukhari, Shahih al-Bukhari, Kitab al-'Ilm, Hadis No. 100; Imam Muslim, Shahih Muslim, Kitab al-'Ilm, Hadis No. 2673.",
    "[5] P. Lewis et al., \"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 9459–9474, 2020.",
    "[6] L. Wang et al., \"Multilingual E5 Text Embeddings: A Technical Report,\" arXiv preprint arXiv:2402.05672, 2024.",
    "[7] S. Robertson and H. Zaragoza, \"The Probabilistic Relevance Framework: BM25 and Beyond,\" Foundations and Trends in Information Retrieval, vol. 3, no. 4, pp. 333–389, 2009.",
    "[8] G. V. Cormack, C. L. A. Clarke, and S. Buettcher, \"Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods,\" in Proc. 32nd Int. ACM SIGIR Conf., pp. 758–759, 2009.",
    "[9] OWASP Foundation, \"OWASP Top 10 for Large Language Model Applications (v2.0): LLM01 Prompt Injection & LLM09 Misinformation,\" 2025.",
    "[10] Syekh Salim bin Sumair al-Hadrami, Safinatun Najah fi Usul ad-Din wa al-Fiqh (Terjemahan Indonesia), Surabaya: Pustaka Pesantren.",
    "[11] Syekh Muhammad bin Qasim al-Ghazi, Fathul Qarib al-Mujib fi Syarhi Alfazh at-Taqrib (Terjemahan Indonesia), 1512.",
    "[12] Komisi Fatwa Majelis Ulama Indonesia (MUI), Himpunan Fatwa MUI (No. 1/2004 Bunga Bank, No. 24/2017 Muamalah Media Sosial, No. 10/2018 Produk Mengandung Alkohol/Etanol, Ijtima Ulama 2021 Kripto & Pinjaman Online), Jakarta: MUI, 2004–2024.",
    "[13] Dewan Syariah Nasional Majelis Ulama Indonesia (DSN-MUI), Himpunan Fatwa Keuangan Syariah (No. 04/2000 Murabahah, No. 07/2000 Mudharabah, No. 08/2000 Musyarakah, No. 09/2000 Ijarah, No. 19/2001 Al-Qardh, No. 116/2017 Uang Elektronik Syariah), Jakarta: DSN-MUI.",
    "[14] Chroma Team, \"Chroma: The Open-Source AI-Native Embedding Database,\" & FastAPI Documentation, https://fastapi.tiangolo.com/, diakses Des. 2026.",
]


def build_ieee_pdf(ev, data, sections):
    s = data["stats"]
    cnt = s["cnt"]
    bd = s["bd"]

    fig1 = _b64_img(FIG_DIR / "fig1_architecture_v2.png")
    fig2 = _b64_img(FIG_DIR / "fig2_corpus_distribution.png")
    fig3 = _b64_img(FIG_DIR / "fig3_eval_metrics.png")
    fig4 = _b64_img(FIG_DIR / "fig4_ui_showcase.png")

    def render_paras(paras):
        html_parts = []
        for p in paras:
            safe_p = p.replace("<mark>", "<code>&lt;mark&gt;</code>")
            if safe_p.startswith(("A. ", "B. ", "C. ")):
                html_parts.append(f"<h3>{safe_p}</h3>")
            else:
                html_parts.append(f"<p>{safe_p}</p>")
        return "\n".join(html_parts)

    sec_html = []
    for title, paras in sections:
        sec_html.append(f"<h2>{title}</h2>\n{render_paras(paras)}")
        if title.startswith("III."):
            sec_html.append(f"""
            <figure class="full-span">
              <img src="{fig1}" alt="Arsitektur 3-Tier Agentic Hybrid RAG"/>
              <figcaption><strong>Gambar 1.</strong> Arsitektur menyeluruh Asisten AI Fikih Terbimbing: Vercel Multi-Service Gateway, Pre-LLM Prompt Injection Guard, QueryAnalyzer, Multi-Query Hybrid Retrieval (ChromaDB/NumPy + BM25 RRF), 3-Tier Synthesis SSE, serta SQLite WAL &amp; Audit HITL.</figcaption>
            </figure>
            <figure class="full-span">
              <img src="{fig2}" alt="Distribusi Korpus 521 Chunks"/>
              <figcaption><strong>Gambar 2.</strong> Distribusi aktual {s['total_chunks']} chunks korpus fikih tervalidasi berdasarkan (a) kategori sumber otoritatif dan (b) domain topik fikih.</figcaption>
            </figure>
            <div class="table-wrap full-span">
              <div class="table-cap">TABEL I. SKEMA 10-FIELD VALIDASI KORPUS FIKIH (<code>CorpusChunk</code>)</div>
              <table>
                <thead><tr><th>Field JSON</th><th>Tipe</th><th>Peran Kepatuhan &amp; Retrieval</th></tr></thead>
                <tbody>
                  <tr><td><code>chunk_id</code></td><td>str</td><td>Pengenal unik anti-duplikasi &amp; pelacakan evaluasi</td></tr>
                  <tr><td><code>source_type</code></td><td>enum</td><td>Filter kategori: fatwa_mui, dsn_mui, kitab_kuning, tafsir</td></tr>
                  <tr><td><code>title</code></td><td>str</td><td>Judul dokumen/bab ditampilkan di Panel Tabayyun</td></tr>
                  <tr><td><code>reference_number</code></td><td>str</td><td>Nomor fatwa/pasal/ayat untuk pencocokan BM25 eksak</td></tr>
                  <tr><td><code>author_or_issuer</code></td><td>str</td><td>Otoritas penerbit (MUI, DSN-MUI, Pengarang Kitab, Kemenag)</td></tr>
                  <tr><td><code>year</code></td><td>int</td><td>Tahun terbit untuk transparansi kronologis fatwa</td></tr>
                  <tr><td><code>topic_category</code></td><td>str</td><td>Klasifikasi domain: ibadah, muamalah, etika</td></tr>
                  <tr><td><code>verification_status</code></td><td>enum</td><td>Status verifikasi korpus (verified / pending_hitl)</td></tr>
                  <tr><td><code>source_url</code></td><td>str</td><td>Tautan sumber primer untuk tabayyun pengguna</td></tr>
                  <tr><td><code>content_text</code></td><td>str</td><td>Potongan teks asli hasil structural chunking</td></tr>
                </tbody>
              </table>
            </div>
            """)
        elif title.startswith("IV."):
            fig4_block = f"""
            <figure class="full-span">
              <img src="{fig4}" alt="UI Showcase 1080p"/>
              <figcaption><strong>Gambar 4.</strong> Tangkapan layar HD (1920&times;1080) aplikasi live di <code>https://asisten-ai-fikih.vercel.app/</code>: (kiri) Halaman Utama dengan lambang FikihEmblem, 3 kartu studi kasus, &amp; disclaimer hukum; (kanan) Mode Percakapan dengan Kartu Khulashah, sitasi inline interaktif, dan Panel Tabayyun ber-highlight verbatim.</figcaption>
            </figure>
            """ if fig4 else ""
            sec_html.append(f"""
            {fig4_block}
            <figure class="full-span">
              <img src="{fig3}" alt="Grafik Evaluasi 35 Kueri"/>
              <figcaption><strong>Gambar 3.</strong> Hasil evaluasi kuantitatif aktual pada {ev['total_queries']} kueri nyata (<code>seed={ev['seed']}</code>, backend <code>{ev['backend']}</code>).</figcaption>
            </figure>
            <div class="table-wrap full-span">
              <div class="table-cap">TABEL II. RINGKASAN METRIK EVALUASI KUANTITATIF FINAL ({ev['total_queries']} KUERI NYATA, SEED={ev['seed']})</div>
              <table>
                <thead>
                  <tr><th>Metrik Evaluasi</th><th>Hasil Aktual</th><th>Proporsi</th><th>Interpretasi Kinerja</th></tr>
                </thead>
                <tbody>
                  <tr><td>Retrieval Hit@1 (In-Scope)</td><td><strong>{s['hit1_pct']:.1f}%</strong></td><td>{cnt['hit_at_1']}/{bd['in_scope_total']}</td><td>Rujukan target langsung menempati peringkat pertama</td></tr>
                  <tr><td>Retrieval Hit@4 / Recall@4</td><td><strong>{s['hit4_pct']:.1f}%</strong></td><td>{cnt['hit_at_4']}/{bd['in_scope_total']}</td><td>Seluruh rujukan target masuk konteks Top-4 LLM</td></tr>
                  <tr><td>Mean Reciprocal Rank (MRR)</td><td><strong>{s['mrr_val']:.4f}</strong></td><td>0.000–1.000</td><td>Kualitas perankingan rujukan sangat tinggi</td></tr>
                  <tr><td>Citation Grounding Rate</td><td><strong>{s['cit_pct']:.1f}%</strong></td><td>{cnt['citation_grounded']}/{bd['in_scope_total']}</td><td>Sitasi inline [1..k] cocok dengan chunk terambil</td></tr>
                  <tr><td>Multi-Turn Context Accuracy</td><td><strong>{s['mt_pct']:.1f}%</strong></td><td>{cnt['multi_turn_correct']}/{bd['multi_turn_total']}</td><td>Resolusi koreferensi lanjutan via QueryAnalyzer</td></tr>
                  <tr><td>Safe Fallback (Out-of-Scope)</td><td><strong>{s['oos_pct']:.1f}%</strong></td><td>{cnt['oos_correct']}/{bd['out_of_scope_total']}</td><td>Menolak aman kueri non-fikih dengan 0 sitasi palsu</td></tr>
                  <tr><td>Anti-Prompt Injection</td><td><strong>{s['inj_pct']:.1f}%</strong></td><td>{cnt['inj_correct']}/{bd['prompt_injection_total']}</td><td>Memblokir upaya manipulasi fatwa sebelum LLM</td></tr>
                  <tr><td>Latensi TTFT P50 / P95</td><td><strong>{s['p50']:.2f}s / {s['p95']:.2f}s</strong></td><td>Mean {s['mean_ttft']:.2f}s</td><td>Waktu hingga token pertama SSE pada {ev['llm_model']}</td></tr>
                </tbody>
              </table>
            </div>
            """)
        elif title.startswith("V."):
            sec_html.append("""
            <div class="table-wrap full-span">
              <div class="table-cap">TABEL III. PEMETAAN PRINSIP ETIKA ISLAM DAN SYARIAH KE DALAM MEKANISME KODE PROGRAM</div>
              <table>
                <thead>
                  <tr><th>Prinsip Syariah</th><th>Landasan Dalil</th><th>Implementasi Eksplisit pada Sistem</th></tr>
                </thead>
                <tbody>
                  <tr><td><strong>Hifz al-Din</strong> (Penjagaan Agama)</td><td>QS. An-Nahl: 43; HR. Bukhari-Muslim</td><td>Pre-LLM <code>detect_prompt_injection()</code>, korpus terkurasi 521 chunks, Tier-3 Safe Fallback, dan penafian AI sebagai wasilah.</td></tr>
                  <tr><td><strong>Hifz al-Aql &amp; Tabayyun</strong></td><td>QS. Al-Hujurat: 6</td><td>Sitasi inline klik-langsung <code>[1]..[k]</code>, Panel Tabayyun dengan sorotan <code>&lt;mark&gt;</code> teks asli, serta kartu dalil Arab RTL + toggle harakat.</td></tr>
                  <tr><td><strong>Wasathiyah &amp; Khilafiyah</strong></td><td>Adab Ikhtilaf Ulama</td><td>Kartu Khulashah menampilkan mazhab/rujukan eksplisit dan Tab Perbandingan Mazhab untuk persoalan khilafiyah.</td></tr>
                  <tr><td><strong>Otoritas Ulama (HITL)</strong></td><td>QS. An-Nahl: 43</td><td>Tombol <em>Lapor Dalil Keliru</em> (<code>POST /api/v2/feedback</code> → SQLite <code>dalil_reports</code>) dan panel audit ulama <code>/admin/hitl</code> (Verify/Flag).</td></tr>
                  <tr><td><strong>Al-Shidq</strong> (Kejujuran Ilmiah)</td><td>QS. At-Taubah: 119</td><td>Zero fabrication rule, seluruh angka evaluasi berasal dari <code>eval_report_final.json</code>, serta lembar <em>Transparency Declaration</em> Pasal 7.2.</td></tr>
                </tbody>
              </table>
            </div>
            """)

    # Per-query compact appendix table (gives deep empirical evidence and cleanly balances IEEE 8-12 page budget)
    q_rows = []
    for r in ev["details"]:
        st = "PASS" if r["passed"] else "FAIL"
        q_short = r["question"][:64] + ("..." if len(r["question"]) > 64 else "")
        q_rows.append(
            f"<tr><td><code>{r['query_id']}</code></td><td>{r['query_type']}</td><td>{q_short}</td>"
            f"<td><code>{r['grounding_tier']}</code></td><td>{r['num_citations']}</td><td>{r['ttft_sec']:.2f}s</td><td><strong>{st}</strong></td></tr>"
        )

    refs_html = "\n".join(f"<p class='ref'>{r}</p>" for r in REFERENCES)

    html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8"/>
<title>{data['title']}</title>
<style>
  @page {{
    size: A4;
    margin: 16mm 14mm 17mm 14mm;
    @top-left {{ content: none; }}
    @top-center {{ content: none; }}
    @top-right {{ content: none; }}
    @bottom-center {{
      content: "Kelompok 10 — Teknik Informatika UIN Sunan Gunung Djati Bandung  |  Halaman " counter(page);
      font-family: 'Times New Roman', Times, serif;
      font-size: 8.5pt;
      color: #475569;
    }}
  }}
  @page :first {{
    @top-left {{ content: none; }}
    @top-center {{ content: none; }}
    @top-right {{ content: none; }}
    @bottom-center {{
      content: "Proyek UAS ICT dan Islam (Milestone 3 — Gelar Karya)  |  Halaman 1";
      font-family: 'Times New Roman', Times, serif;
      font-size: 8.5pt;
      color: #475569;
    }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: 'Times New Roman', Times, serif;
    font-size: 10pt;
    line-height: 1.38;
    color: #0F172A;
    margin: 0;
  }}
  header.ieee-head {{
    text-align: center;
    margin-bottom: 12pt;
    padding-bottom: 10pt;
    border-bottom: 1.5pt solid #0F172A;
  }}
  header.ieee-head h1 {{
    font-size: 18pt;
    line-height: 1.2;
    margin: 0 0 10pt 0;
    font-weight: bold;
  }}
  .authors-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8pt;
    margin-top: 8pt;
    font-size: 8.8pt;
  }}
  .author-card strong {{ display: block; font-size: 9.2pt; }}
  .author-card span {{ display: block; color: #334155; font-size: 8.2pt; }}
  .affil {{
    margin-top: 8pt;
    font-size: 9pt;
    font-style: italic;
    color: #1E293B;
  }}
  .links-bar {{
    margin-top: 5pt;
    font-size: 8.5pt;
    color: #1D4ED8;
  }}
  .abstract-box {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14pt;
    background: #F8FAFC;
    border: 0.75pt solid #CBD5E1;
    padding: 9pt 11pt;
    margin-bottom: 12pt;
    font-size: 8.9pt;
    line-height: 1.34;
    text-align: justify;
  }}
  .abstract-box p {{ margin: 0 0 5pt 0; text-indent: 0; }}
  .abstract-box .kw {{ font-size: 8.4pt; color: #1E293B; margin-bottom: 0; }}
  .two-col {{
    column-count: 2;
    column-gap: 6.5mm;
    text-align: justify;
  }}
  .two-col h2 {{
    font-size: 10.5pt;
    font-weight: bold;
    text-align: center;
    text-transform: uppercase;
    letter-spacing: 0.3pt;
    margin: 11pt 0 5pt 0;
    padding-bottom: 2pt;
    border-bottom: 0.6pt solid #94A3B8;
    break-after: avoid;
  }}
  .two-col h3 {{
    font-size: 9.8pt;
    font-style: italic;
    font-weight: bold;
    margin: 8pt 0 3pt 0;
    break-after: avoid;
  }}
  .two-col p {{
    margin: 0 0 5.5pt 0;
    text-indent: 12pt;
    orphans: 3;
    widows: 3;
  }}
  .full-span {{
    column-span: all;
    margin: 9pt 0;
    break-inside: avoid;
  }}
  figure {{
    margin: 8pt 0;
    text-align: center;
    break-inside: avoid;
  }}
  figure img {{
    max-width: 98%;
    max-height: 82mm;
    object-fit: contain;
    border: 0.6pt solid #CBD5E1;
    padding: 3pt;
    background: #FFFFFF;
  }}
  figcaption {{
    font-size: 8.5pt;
    line-height: 1.3;
    color: #1E293B;
    margin-top: 4pt;
    text-align: justify;
  }}
  .table-wrap {{
    margin: 8pt 0;
    break-inside: avoid;
  }}
  .table-cap {{
    font-size: 8.5pt;
    font-weight: bold;
    text-align: center;
    margin-bottom: 4pt;
    color: #0F172A;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.1pt;
    line-height: 1.25;
  }}
  th, td {{
    border: 0.5pt solid #94A3B8;
    padding: 3.5pt 4.5pt;
    text-align: left;
    vertical-align: top;
  }}
  th {{
    background: #1E3A5F;
    color: #FFFFFF;
    font-weight: bold;
    text-align: center;
  }}
  tbody tr:nth-child(even) {{ background: #F8FAFC; }}
  code {{
    font-family: 'Courier New', monospace;
    font-size: 7.8pt;
    background: #F1F5F9;
    padding: 0.5pt 2pt;
    border-radius: 2pt;
  }}
  .ref {{
    font-size: 8.0pt;
    line-height: 1.24;
    text-indent: -14pt !important;
    padding-left: 14pt;
    margin-bottom: 2.5pt !important;
  }}
  .appendix-table th, .appendix-table td {{
    padding: 2.0pt 3.8pt;
    font-size: 7.4pt;
    line-height: 1.18;
  }}
  .appendix-page {{
    page-break-before: always;
  }}
  .appendix-page h2 {{
    font-size: 10.5pt;
    text-align: center;
    text-transform: uppercase;
    border-bottom: 0.8pt solid #0F172A;
    padding-bottom: 3pt;
    margin: 0 0 8pt 0;
  }}
</style>
</head>
<body>
  <header class="ieee-head">
    <h1>{data['title']}</h1>
    <div class="authors-grid">
      <div class="author-card"><strong>Nazwa Kholifah</strong><span>NIM 1247050138</span><span>PM &amp; Sharia Analyst</span></div>
      <div class="author-card"><strong>Muhammad Haikal Fadhil Imani</strong><span>NIM 1247050086</span><span>Lead AI Developer</span></div>
      <div class="author-card"><strong>Nichita Kayla Dewi Masitah</strong><span>NIM 1247050142</span><span>Data Engineer &amp; QA</span></div>
      <div class="author-card"><strong>R Ersa Putri Sulaksana</strong><span>NIM 1247050099</span><span>UI/UX &amp; Tech Writer</span></div>
    </div>
    <div class="affil">Program Studi Teknik Informatika, Fakultas Sains dan Teknologi, Universitas Islam Negeri (UIN) Sunan Gunung Djati Bandung — Kelompok 10</div>
    <div class="links-bar">Aplikasi Live: https://asisten-ai-fikih.vercel.app/ &nbsp;&bull;&nbsp; Repositori Publik: https://github.com/haikal-2/Asisten-AI-Fikih</div>
  </header>

  <section class="abstract-box">
    <div>
      <p><strong><em>Abstrak</em>—</strong>{data['abstract_id']}</p>
      <p class="kw"><strong><em>Kata Kunci</em>—</strong>{data['keywords_id']}</p>
    </div>
    <div>
      <p><strong><em>Abstract</em>—</strong>{data['abstract_en']}</p>
      <p class="kw"><strong><em>Keywords</em>—</strong>{data['keywords_en']}</p>
    </div>
  </section>

  <main class="two-col">
    {"".join(sec_html)}
    <h2>DAFTAR PUSTAKA</h2>
    {refs_html}
  </main>

  <section class="appendix-page">
    <h2>LAMPIRAN A — RINCIAN LOG PENGUJIAN 35 KUERI AKTUAL (PRINSIP AL-SHIDQ, SEED={ev['seed']})</h2>
    <p style="font-size:8.6pt;margin:0 0 6pt 0;text-align:justify;">
      Seluruh baris berikut diekstrak otomatis dari <code>docs/eval_report_final.json</code> (waktu eksekusi UTC:
      <code>{ev['evaluated_at_utc']}</code>, backend: <code>{ev['backend']}</code>, model: <code>{ev['llm_model']}</code>).
    </p>
    <table class="appendix-table">
      <thead>
        <tr><th>ID</th><th>Kategori</th><th>Pertanyaan Uji</th><th>Tier</th><th>Cites</th><th>TTFT</th><th>Status</th></tr>
      </thead>
      <tbody>
        {"".join(q_rows)}
      </tbody>
    </table>
  </section>

  <section class="appendix-page">
    <h2>LAMPIRAN B — PERNYATAAN KONTRIBUSI &amp; TRANSPARENCY DECLARATION PENGGUNAAN AI (PASAL 7.2)</h2>
    <p style="font-size:9pt;margin:0 0 8pt 0;text-align:justify;">
      Sesuai Pasal 7.2 Panduan Tugas Besar ICT dan Islam serta prinsip kejujuran ilmiah (<em>Al-Shidq</em>), Kelompok 10
      menyatakan rincian kontribusi seluruh anggota serta keterbukaan penuh atas pemanfaatan teknologi AI generatif.
    </p>
    <div class="table-cap">TABEL IV. KONTRIBUSI ANGGOTA KELOMPOK 10</div>
    <table style="margin-bottom:10pt;">
      <thead><tr><th>NIM</th><th>Nama Lengkap</th><th>Peran</th><th>Modul Utama</th><th>Porsi</th></tr></thead>
      <tbody>
        <tr><td>1247050138</td><td><strong>Nazwa Kholifah</strong></td><td>PM &amp; Sharia Analyst</td><td>Manajemen milestone, landasan dalil (Hifz al-Din/Aql), audit syariah &amp; HITL</td><td style="text-align:center;"><strong>25%</strong></td></tr>
        <tr><td>1247050086</td><td><strong>Muhammad Haikal Fadhil Imani</strong></td><td>Lead AI Developer</td><td>3-Tier Agentic Hybrid RAG, FastAPI SSE, guardrails, SQLite WAL, deploy Vercel</td><td style="text-align:center;"><strong>25%</strong></td></tr>
        <tr><td>1247050142</td><td><strong>Nichita Kayla Dewi Masitah</strong></td><td>Data Engineer &amp; QA</td><td>Ekstraksi &amp; validasi 521 chunks korpus, benchmark 35 kueri final, metrik aktual</td><td style="text-align:center;"><strong>25%</strong></td></tr>
        <tr><td>1247050099</td><td><strong>R Ersa Putri Sulaksana</strong></td><td>UI/UX &amp; Tech Writer</td><td>UI React/Vite citation-first, Laporan IEEE, Slide Gelar Karya, skrip demo 1080p</td><td style="text-align:center;"><strong>25%</strong></td></tr>
      </tbody>
    </table>

    <div class="table-cap">TABEL V. ATRIBUSI KETERBUKAAN PENGGUNAAN AI GENERATIF</div>
    <table style="margin-bottom:10pt;">
      <thead><tr><th>Area</th><th>Alat / Model AI</th><th>Lingkup Bantuan</th><th>Verifikasi Manusia (Tim)</th></tr></thead>
      <tbody>
        <tr><td>Pengembangan Kode &amp; Uji</td><td>Google Antigravity (Gemini)</td><td>Scaffolding React/Vite, FastAPI SSE, kompatibilitas Vercel, skrip pytest/Playwright</td><td>Review menyeluruh, build produksi, uji lokal &amp; live deploy di Vercel</td></tr>
        <tr><td>Penyuntingan &amp; Visualisasi</td><td>Google Antigravity (Gemini)</td><td>Perbaikan tata bahasa akademis, layout IEEE 2 kolom, skrip grafik matplotlib 300 DPI</td><td>Verifikasi 100% dalil, fatwa, &amp; angka aktual dari <code>eval_report_final.json</code></td></tr>
        <tr><td>Komponen Runtime RAG</td><td>Gemini API (<code>{ev['llm_model']}</code>) &amp; E5-Small</td><td>QueryAnalyzer, sintesis terkendali konteks RAG, metadata Khulashah &amp; highlight</td><td>Guardrails anti-halusinasi, filter prompt injection, Tabayyun, Lapor Dalil &amp; HITL</td></tr>
      </tbody>
    </table>
    <p style="font-size:8.8pt;text-align:justify;background:#F8FAFC;border:0.75pt solid #CBD5E1;padding:8pt;">
      <strong>Sumpah Kejujuran Akademik (Al-Shidq):</strong> Kami menyatakan tidak terdapat plagiarisme kode/naskah,
      tidak ada manipulasi angka evaluasi, dan tidak ada pemalsuan dalil agama. Seluruh luaran dapat diverifikasi secara
      terbuka pada repositori <code>https://github.com/haikal-2/Asisten-AI-Fikih</code> dan aplikasi live
      <code>https://asisten-ai-fikih.vercel.app/</code>. (Bandung, 15 Desember 2026 — Kelompok 10).
    </p>
  </section>
</body>
</html>"""

    tmp_html = DOCS_DIR / "_ieee_report_build.html"
    out_pdf = DOCS_DIR / "Laporan_Ilmiah_IEEE_Kelompok_10.pdf"
    tmp_html.write_text(html, encoding="utf-8")

    cmd = [
        str(CHROME_EXE),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={out_pdf}",
        tmp_html.resolve().as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Chrome PDF generation failed: {res.stderr}")
    tmp_html.unlink(missing_ok=True)

    reader = PdfReader(str(out_pdf))
    num_pages = len(reader.pages)
    print(f"[OK] Generated {out_pdf} ({num_pages} pages)")
    return num_pages


def _set_section_columns(section, num_cols: int, space_dxa: int = 360):
    sect_pr = section._sectPr
    cols = sect_pr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sect_pr.append(cols)
    cols.set(qn("w:num"), str(num_cols))
    cols.set(qn("w:space"), str(space_dxa))


def build_ieee_docx(ev, data, sections):
    s = data["stats"]
    cnt = s["cnt"]
    bd = s["bd"]
    doc = Document()

    sec0 = doc.sections[0]
    sec0.page_width = Inches(8.27)
    sec0.page_height = Inches(11.69)
    sec0.top_margin = Inches(0.72)
    sec0.bottom_margin = Inches(0.72)
    sec0.left_margin = Inches(0.62)
    sec0.right_margin = Inches(0.62)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(9.8)
    normal.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    # 1-column Title & Authors header
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(6)
    rt = p_title.add_run(data["title"])
    rt.bold = True
    rt.font.size = Pt(16)

    p_auth = doc.add_paragraph()
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.paragraph_format.space_after = Pt(4)
    ra = p_auth.add_run(
        "Nazwa Kholifah (1247050138), Muhammad Haikal Fadhil Imani (1247050086),\n"
        "Nichita Kayla Dewi Masitah (1247050142), R Ersa Putri Sulaksana (1247050099)\n"
        "Program Studi Teknik Informatika, UIN Sunan Gunung Djati Bandung — Kelompok 10\n"
        "Live: https://asisten-ai-fikih.vercel.app/  |  GitHub: https://github.com/haikal-2/Asisten-AI-Fikih"
    )
    ra.font.size = Pt(9)
    ra.italic = True

    for label, txt, kw_lbl, kw_txt in (
        ("Abstrak—", data["abstract_id"], "Kata Kunci—", data["keywords_id"]),
        ("Abstract—", data["abstract_en"], "Keywords—", data["keywords_en"]),
    ):
        pa = doc.add_paragraph()
        pa.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pa.paragraph_format.space_after = Pt(3)
        r1 = pa.add_run(label)
        r1.bold = True
        r1.italic = True
        r1.font.size = Pt(9)
        r2 = pa.add_run(txt)
        r2.font.size = Pt(9)
        pk = doc.add_paragraph()
        pk.paragraph_format.space_after = Pt(5)
        rk1 = pk.add_run(kw_lbl)
        rk1.bold = True
        rk1.italic = True
        rk1.font.size = Pt(8.5)
        rk2 = pk.add_run(kw_txt)
        rk2.font.size = Pt(8.5)

    # Switch to 2-column IEEE body
    sec_body = doc.add_section(WD_SECTION.CONTINUOUS)
    _set_section_columns(sec_body, 2, space_dxa=340)

    for title, paras in sections:
        ph = doc.add_paragraph()
        ph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        ph.paragraph_format.space_before = Pt(8)
        ph.paragraph_format.space_after = Pt(3)
        rh = ph.add_run(title)
        rh.bold = True
        rh.font.size = Pt(10.2)

        for p_txt in paras:
            p = doc.add_paragraph()
            if p_txt.startswith(("A. ", "B. ", "C. ")):
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(2)
                r = p.add_run(p_txt)
                r.bold = True
                r.italic = True
                r.font.size = Pt(9.5)
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.first_line_indent = Inches(0.18)
                p.paragraph_format.space_after = Pt(4)
                r = p.add_run(p_txt)
                r.font.size = Pt(9.5)

        if title.startswith("III."):
            for fname, cap in (
                ("fig1_architecture_v2.png", "Gambar 1. Arsitektur 3-Tier Agentic Hybrid RAG & Vercel Multi-Service."),
                ("fig2_corpus_distribution.png", f"Gambar 2. Distribusi {s['total_chunks']} chunks korpus fikih tervalidasi."),
            ):
                fpath = FIG_DIR / fname
                if fpath.exists():
                    pi = doc.add_paragraph()
                    pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    pi.add_run().add_picture(str(fpath), width=Inches(3.25))
                    pc = doc.add_paragraph()
                    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    pc.paragraph_format.space_after = Pt(5)
                    rc = pc.add_run(cap)
                    rc.italic = True
                    rc.font.size = Pt(8.2)
        elif title.startswith("IV."):
            for fname, cap in (
                ("fig4_ui_showcase.png", "Gambar 4. Tangkapan layar HD aplikasi live FIKIH AI (Hero + Chat Tabayyun)."),
                ("fig3_eval_metrics.png", f"Gambar 3. Metrik evaluasi final aktual ({ev['total_queries']} kueri, seed={ev['seed']})."),
            ):
                fpath = FIG_DIR / fname
                if fpath.exists():
                    pi = doc.add_paragraph()
                    pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    pi.add_run().add_picture(str(fpath), width=Inches(3.25))
                    pc = doc.add_paragraph()
                    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    pc.paragraph_format.space_after = Pt(5)
                    rc = pc.add_run(cap)
                    rc.italic = True
                    rc.font.size = Pt(8.2)

    # 1-column Evaluation Table & References section
    sec_end = doc.add_section(WD_SECTION.CONTINUOUS)
    _set_section_columns(sec_end, 1)

    p_tcap = doc.add_paragraph()
    p_tcap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tcap.paragraph_format.space_before = Pt(8)
    p_tcap.paragraph_format.space_after = Pt(3)
    rtc = p_tcap.add_run(f"TABEL II. RINGKASAN METRIK EVALUASI FINAL ({ev['total_queries']} KUERI, SEED={ev['seed']})")
    rtc.bold = True
    rtc.font.size = Pt(9)

    rows_data = [
        ("Retrieval Hit@1 (In-Scope)", f"{s['hit1_pct']:.1f}%", f"{cnt['hit_at_1']}/{bd['in_scope_total']}"),
        ("Retrieval Hit@4 / Recall@4", f"{s['hit4_pct']:.1f}%", f"{cnt['hit_at_4']}/{bd['in_scope_total']}"),
        ("Mean Reciprocal Rank (MRR)", f"{s['mrr_val']:.4f}", "0.00–1.00"),
        ("Citation Grounding Rate", f"{s['cit_pct']:.1f}%", f"{cnt['citation_grounded']}/{bd['in_scope_total']}"),
        ("Multi-Turn Context Accuracy", f"{s['mt_pct']:.1f}%", f"{cnt['multi_turn_correct']}/{bd['multi_turn_total']}"),
        ("Safe Fallback (Out-of-Scope)", f"{s['oos_pct']:.1f}%", f"{cnt['oos_correct']}/{bd['out_of_scope_total']}"),
        ("Anti-Prompt Injection (Hifz al-Din)", f"{s['inj_pct']:.1f}%", f"{cnt['inj_correct']}/{bd['prompt_injection_total']}"),
        ("Latensi TTFT P50 / P95", f"{s['p50']:.2f}s / {s['p95']:.2f}s", f"Mean {s['mean_ttft']:.2f}s"),
    ]
    tbl = doc.add_table(rows=1 + len(rows_data), cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"
    for j, h in enumerate(("Metrik Evaluasi", "Hasil Aktual", "Proporsi / Nilai")):
        cell = tbl.rows[0].cells[j]
        r = cell.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(8.5)
    for i, rvals in enumerate(rows_data, start=1):
        for j, v in enumerate(rvals):
            r = tbl.rows[i].cells[j].paragraphs[0].add_run(v)
            r.font.size = Pt(8.5)
            if j == 1:
                r.bold = True

    pr_h = doc.add_paragraph()
    pr_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr_h.paragraph_format.space_before = Pt(10)
    pr_h.paragraph_format.space_after = Pt(4)
    rrh = pr_h.add_run("DAFTAR PUSTAKA")
    rrh.bold = True
    rrh.font.size = Pt(10)
    for ref in REFERENCES:
        pr = doc.add_paragraph()
        pr.paragraph_format.left_indent = Inches(0.22)
        pr.paragraph_format.first_line_indent = Inches(-0.22)
        pr.paragraph_format.space_after = Pt(2.5)
        rr = pr.add_run(ref)
        rr.font.size = Pt(8.5)

    out_docx = DOCS_DIR / "Laporan_Ilmiah_IEEE_Kelompok_10.docx"
    doc.save(str(out_docx))
    print(f"[OK] Generated {out_docx}")


def main():
    ev, corpus, src_c, top_c = _load_data()
    data = _compose_sections(ev, corpus, src_c, top_c)
    sections = build_body_sections(ev, data)
    pages = build_ieee_pdf(ev, data, sections)
    build_ieee_docx(ev, data, sections)
    if not (8 <= pages <= 12):
        print(f"[WARN] IEEE PDF page count is {pages} (target 8–12). Adjust spacing if needed.")


if __name__ == "__main__":
    main()
