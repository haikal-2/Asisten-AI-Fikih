"""
Build Flagship Dark-Mode Gelar Karya Presentation Deck (11 slides, 16:9 Widescreen)
matching the FIKIH AI visual identity, embedding 300 DPI figures and actual benchmark numbers.

Output: docs/Slide_Sidang_Gelar_Karya_Kelompok_10.pptx
"""
import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "docs"
FIG_DIR = DOCS_DIR / "figures"
EVAL_JSON = DOCS_DIR / "eval_report_final.json"
OUT_PPTX = DOCS_DIR / "Slide_Sidang_Gelar_Karya_Kelompok_10.pptx"

# Brand Palette (Dark Midnight + Sky Cyan Accent — matches FIKIH AI UI)
BG_DARK = RGBColor(0x08, 0x0B, 0x10)
CARD_BG = RGBColor(0x11, 0x18, 0x24)
CARD_ALT = RGBColor(0x0E, 0x15, 0x21)
BORDER_CLR = RGBColor(0x23, 0x34, 0x4C)
CYAN = RGBColor(0x38, 0xBD, 0xF8)
CYAN_DARK = RGBColor(0x22, 0xA7, 0xE0)
EMERALD = RGBColor(0x34, 0xD3, 0x99)
AMBER = RGBColor(0xFB, 0xBF, 0x24)
ROSE = RGBColor(0xFB, 0x71, 0x85)
WHITE = RGBColor(0xF8, 0xFA, 0xFC)
MUTED = RGBColor(0x94, 0xA3, 0xB8)
BODY = RGBColor(0xCB, 0xD5, 0xE1)

FONT_HEAD = "Calibri"
FONT_BODY = "Calibri"


def set_bg(slide, color=BG_DARK):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_card(slide, x, y, w, h, fill_rgb=CARD_BG, border_rgb=BORDER_CLR):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.06
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_rgb
    sh.line.color.rgb = border_rgb
    sh.line.width = Pt(1.0)
    return sh


def add_text(slide, x, y, w, h, text, size=16, bold=False, color=WHITE, align=PP_ALIGN.LEFT, italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Pt(2)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT_HEAD if bold else FONT_BODY
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=14.5, color=BODY, space_after=8):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Pt(2)
    for idx, (lead, rest) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        r0 = p.add_run()
        r0.text = "▸ "
        r0.font.name = FONT_BODY
        r0.font.size = Pt(size)
        r0.font.bold = True
        r0.font.color.rgb = CYAN
        if lead:
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name = FONT_BODY
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = WHITE
        r2 = p.add_run()
        r2.text = rest
        r2.font.name = FONT_BODY
        r2.font.size = Pt(size)
        r2.font.color.rgb = color
    return tb


def add_header(slide, kicker, title, slide_num):
    add_text(slide, 0.65, 0.38, 9.0, 0.35, kicker.upper(), size=11, bold=True, color=CYAN)
    add_text(slide, 0.65, 0.68, 11.5, 0.65, title, size=28, bold=True, color=WHITE)
    add_text(slide, 11.8, 0.42, 0.9, 0.35, f"{slide_num:02d} / 11", size=11, bold=True, color=MUTED, align=PP_ALIGN.RIGHT)
    # Subtle footer
    add_text(
        slide, 0.65, 7.05, 12.0, 0.30,
        "FIKIH AI — Kelompok 10 Teknik Informatika UIN Sunan Gunung Djati Bandung  |  asisten-ai-fikih.vercel.app",
        size=9.5, color=MUTED,
    )


def add_notes(slide, note: str):
    slide.notes_slide.notes_text_frame.text = note


def build_deck():
    with open(EVAL_JSON, "r", encoding="utf-8") as f:
        ev = json.load(f)
    m = ev["metrics"]
    cnt = ev["counts"]
    bd = ev["breakdown"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # --- SLIDE 1: COVER ---
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)
    add_card(s1, 0.65, 0.55, 12.03, 6.40, fill_rgb=CARD_ALT, border_rgb=BORDER_CLR)
    add_text(s1, 1.05, 1.05, 10.5, 0.4, "PROYEK UAS ICT & ISLAM — MILESTONE 3 (GELAR KARYA)", size=12, bold=True, color=CYAN)
    add_text(s1, 1.05, 1.55, 11.0, 1.4, "Asisten AI Fikih Terbimbing\nBerbasis Model Fatwa Hibrida", size=42, bold=True, color=WHITE)
    add_text(
        s1, 1.05, 3.10, 10.6, 0.75,
        "3-Tier Agentic Hybrid RAG, Tabayyun Sitasi Verbatim, Kartu Khulashah, & Pengawasan Human-in-the-Loop",
        size=18, color=BODY,
    )
    # 4 Member Cards
    members = [
        ("Nazwa Kholifah", "1247050138", "PM & Sharia Analyst"),
        ("Muhammad Haikal F. I.", "1247050086", "Lead AI Developer"),
        ("Nichita Kayla D. M.", "1247050142", "Data Engineer & QA"),
        ("R Ersa Putri Sulaksana", "1247050099", "UI/UX & Tech Writer"),
    ]
    for i, (nm, nim, role) in enumerate(members):
        cx = 1.05 + i * 2.86
        add_card(s1, cx, 4.25, 2.68, 1.40, fill_rgb=CARD_BG, border_rgb=BORDER_CLR)
        add_text(s1, cx + 0.16, 4.42, 2.36, 0.38, nm, size=13.5, bold=True, color=WHITE)
        add_text(s1, cx + 0.16, 4.82, 2.36, 0.30, nim, size=11.5, bold=True, color=CYAN)
        add_text(s1, cx + 0.16, 5.14, 2.36, 0.35, role, size=11, color=MUTED)
    add_text(
        s1, 1.05, 6.08, 11.2, 0.45,
        "Program Studi Teknik Informatika • UIN Sunan Gunung Djati Bandung  |  Live: https://asisten-ai-fikih.vercel.app/",
        size=12, bold=True, color=CYAN,
    )
    add_notes(s1, "Narator: Nazwa Kholifah (00:00–00:35). Perkenalan Kelompok 10 dan judul proyek FIKIH AI.")

    # --- SLIDE 2: MASALAH & URGENSI ---
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_header(s2, "01 • Latar Belakang", "Mengapa Chatbot AI Umum Berisiko pada Hukum Fikih?", 2)
    cards2 = [
        ("Halusinasi Dalil & Fatwa", "LLM generik bersifat probabilistik sehingga kerap mengarang nomor fatwa MUI, mencampur ayat, atau memotong syarat sah ibadah.", ROSE),
        ("Hilangnya Tabayyun Sumber", "Jawaban teks datar tanpa sitasi teks asli menyulitkan masyarakat awam memverifikasi asal kitab atau mazhab yang digunakan.", AMBER),
        ("Rentan Manipulasi (Injection)", "Tanpa pagar Hifz al-Din, pengguna dapat memaksa chatbot umum membuat 'fatwa palsu' yang menghalalkan hal yang jelas haram.", CYAN),
    ]
    for i, (ct, cb, acc) in enumerate(cards2):
        cx = 0.65 + i * 4.10
        add_card(s2, cx, 1.65, 3.85, 3.25)
        add_text(s2, cx + 0.25, 1.90, 3.35, 0.45, ct, size=18, bold=True, color=acc)
        add_text(s2, cx + 0.25, 2.50, 3.35, 2.15, cb, size=14.5, color=BODY)
    add_card(s2, 0.65, 5.20, 12.03, 1.50, fill_rgb=CARD_ALT, border_rgb=CYAN_DARK)
    add_text(s2, 0.95, 5.40, 11.4, 0.40, "PRINSIP SOLUSI KELOMPOK 10", size=12, bold=True, color=CYAN)
    add_text(
        s2, 0.95, 5.80, 11.4, 0.70,
        "FIKIH AI dirancang bukan sebagai mufti mandiri, melainkan sebagai WASILAH penelusuran literatur fikih terkurasi dengan sitasi verbatim dan pengawasan ulama (Human-in-the-Loop).",
        size=16, bold=True, color=WHITE,
    )
    add_notes(s2, "Narator: Nazwa Kholifah (00:35–01:10). Paparkan risiko halusinasi LLM pada hukum Islam.")

    # --- SLIDE 3: LANDASAN SYARIAH ---
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_header(s3, "02 • Fondasi Etika Islam", "Integrasi Maqashid Syariah & Dalil ke dalam Kode Program", 3)
    pillars = [
        ("Hifz al-Din (Penjagaan Agama)", "QS. An-Nahl: 43 & HR. Bukhari-Muslim",
         "Pre-LLM Prompt Injection Guard, korpus tertutup terkurasi (521 chunks), dan Safe Fallback Tier-3 mencegah spekulasi hukum tanpa ilmu.", EMERALD),
        ("Hifz al-Aql & Tabayyun", "QS. Al-Hujurat: 6",
         "Setiap klaim disertai sitasi inline [1..k] yang membuka Panel Tabayyun ber-highlight verbatim (<mark>) serta kartu teks Arab RTL.", CYAN),
        ("Dar'ul Mafasid & Otoritas Ulama", "Kaidah Ushul Fikih & HITL",
         "Legal disclaimer persisten, tombol Lapor Dalil Keliru (SQLite dalil_reports), dan panel audit ulama /admin/hitl (Verify / Flag).", AMBER),
    ]
    for i, (pt, ref, desc, acc) in enumerate(pillars):
        cy = 1.60 + i * 1.75
        add_card(s3, 0.65, cy, 12.03, 1.52)
        add_text(s3, 0.95, cy + 0.18, 5.0, 0.40, pt, size=17.5, bold=True, color=acc)
        add_text(s3, 0.95, cy + 0.60, 4.2, 0.35, ref, size=12.5, italic=True, color=MUTED)
        add_text(s3, 5.20, cy + 0.24, 7.2, 1.08, desc, size=14.5, color=BODY)
    add_notes(s3, "Narator: Nazwa Kholifah (01:10–01:40). Hubungkan dalil syariah langsung dengan fitur kode.")

    # --- SLIDE 4: ARSITEKTUR SISTEM ---
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_header(s4, "03 • Arsitektur Teknis", "3-Tier Agentic Hybrid RAG & Vercel Multi-Service", 4)
    fig1 = FIG_DIR / "fig1_architecture_v2.png"
    if fig1.exists():
        add_card(s4, 0.65, 1.50, 12.03, 5.25, fill_rgb=WHITE, border_rgb=BORDER_CLR)
        s4.shapes.add_picture(str(fig1), Inches(0.82), Inches(1.62), width=Inches(11.68))
    add_notes(s4, "Narator: Muhammad Haikal Fadhil Imani (01:40–02:45). Jelaskan 4 tahap arsitektur dari diagram.")

    # --- SLIDE 5: INOVASI RETRIEVAL & DEPLOY ---
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_header(s5, "04 • Rekayasa RAG & Cloud", "Mengapa Hybrid Retrieval + Dual-Backend Deployment?", 5)
    add_card(s5, 0.65, 1.55, 5.85, 5.15)
    add_text(s5, 0.95, 1.80, 5.2, 0.40, "3-Tier Grounded Pipeline", size=18, bold=True, color=CYAN)
    add_bullets(s5, 0.95, 2.35, 5.25, 4.10, [
        ("QueryAnalyzer:", "Ekspansi istilah awam ke fikih Arab–Indonesia & resolusi koreferensi multi-turn (6 pesan terakhir)."),
        ("Hybrid RRF (k=60):", "Gabungkan dense semantic (Multilingual-E5 / TF-IDF) + BM25 lexical untuk presisi nomor fatwa & makna."),
        ("Tier 1 / 2 / 3:", "Otomatis membedakan bukti korpus kuat, kaidah dasar transparan, hingga Safe Fallback / Refusal."),
        ("SSE Streaming:", "Token mengalir real-time + metadata Khulashah, Arab RTL, Mazhab Tabs, & highlight <mark>."),
    ], size=13.5, space_after=10)

    add_card(s5, 6.80, 1.55, 5.88, 5.15)
    add_text(s5, 7.10, 1.80, 5.2, 0.40, "Production Deploy (100% Gratis)", size=18, bold=True, color=EMERALD)
    add_bullets(s5, 7.10, 2.35, 5.25, 4.10, [
        ("Vercel Multi-Service:", "Frontend React/Vite & Backend FastAPI berjalan pada 1 domain terpadu https://asisten-ai-fikih.vercel.app/."),
        ("Dual-Backend Vector:", "ChromaDB + E5-Small di lokal/VPS; NumPy TF-IDF + BM25 (<60 MB RAM) otomatis aktif di serverless cloud."),
        ("Persistensi Tahan Cold Start:", "SQLite mode WAL + sinkronisasi localStorage browser menjaga riwayat & bookmark tetap utuh."),
        ("Keamanan Berlapis:", "Pre-LLM Prompt Injection Guard (<0.05 dtk), zero leaked secrets di seluruh histori Git, CORS aman."),
    ], size=13.5, space_after=10)
    add_notes(s5, "Narator: Muhammad Haikal Fadhil Imani (02:45–03:40). Soroti RRF, 3-Tier, dan Vercel Multi-Service.")

    # --- SLIDE 6: LIVE UI SHOWCASE ---
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_header(s6, "05 • Live Demo & UX Citation-First", "Antarmuka FIKIH AI (Hero Screen + Mode Chat & Tabayyun)", 6)
    fig4 = FIG_DIR / "fig4_ui_showcase.png"
    if fig4.exists():
        add_card(s6, 0.65, 1.50, 12.03, 5.25, fill_rgb=CARD_ALT, border_rgb=CYAN_DARK)
        s6.shapes.add_picture(str(fig4), Inches(0.80), Inches(1.65), width=Inches(11.73))
    add_notes(s6, "Narator: R Ersa Putri Sulaksana (03:40–06:40). Jalankan live demo 1080p: babi -> darurat -> Tabayyun -> injection -> /admin/hitl.")

    # --- SLIDE 7: KORPUS 521 CHUNKS ---
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_header(s7, "06 • Data Engineering (Al-Shidq)", "Korpus Otoritatif 521 Chunks Tervalidasi 10 Field JSON", 7)
    fig2 = FIG_DIR / "fig2_corpus_distribution.png"
    if fig2.exists():
        add_card(s7, 0.65, 1.50, 12.03, 4.25, fill_rgb=WHITE, border_rgb=BORDER_CLR)
        s7.shapes.add_picture(str(fig2), Inches(1.05), Inches(1.60), width=Inches(11.20))
    add_card(s7, 0.65, 5.92, 12.03, 0.90)
    add_text(
        s7, 0.95, 6.10, 11.4, 0.55,
        "Structural Chunking per diktum fatwa & fasal kitab (Safinatun Najah, Fathul Qarib al-Mujib, Fatwa MUI/DSN-MUI, Tafsir Kemenag RI) — 100% lolos cleaner_chunker --validate-only tanpa duplikat.",
        size=13.5, bold=True, color=BODY,
    )
    add_notes(s7, "Narator: Nichita Kayla Dewi Masitah (06:40–07:20). Jelaskan kurasi 521 chunks dan validasi 10 field.")

    # --- SLIDE 8: HASIL EVALUASI KUANTITATIF (GRAFIK) ---
    s8 = prs.slides.add_slide(blank)
    set_bg(s8)
    add_header(s8, "07 • Evaluasi Kuantitatif Final", f"Benchmark Jujur {ev['total_queries']} Kueri Nyata (Seed={ev['seed']})", 8)
    fig3 = FIG_DIR / "fig3_eval_metrics.png"
    if fig3.exists():
        add_card(s8, 0.65, 1.50, 12.03, 5.20, fill_rgb=WHITE, border_rgb=BORDER_CLR)
        s8.shapes.add_picture(str(fig3), Inches(0.95), Inches(1.60), width=Inches(11.40))
    add_notes(s8, "Narator: Nichita Kayla Dewi Masitah (07:20–07:50). Paparkan grafik metrik aktual dari eval_report_final.json.")

    # --- SLIDE 9: ANGKA KUNCI EVALUASI ---
    s9 = prs.slides.add_slide(blank)
    set_bg(s9)
    add_header(s9, "08 • Ringkasan Kinerja Sistem", "Metrik Kunci Aktual & Pengukuran Latensi SSE", 9)
    kpis = [
        (f"{m['retrieval_hit_at_4_rate']*100:.1f}%", "Retrieval Hit@4", f"{cnt['hit_at_4']}/{bd['in_scope_total']} kueri in-scope", CYAN),
        (f"{m['mrr']:.3f}", "Mean Reciprocal Rank", f"Hit@1 = {m['retrieval_hit_at_1_rate']*100:.1f}% ({cnt['hit_at_1']}/{bd['in_scope_total']})", EMERALD),
        (f"{m['citation_grounding_rate']*100:.1f}%", "Citation Grounding", f"{cnt['citation_grounded']}/{bd['in_scope_total']} sitasi valid", CYAN),
        (f"{m['multi_turn_context_accuracy']*100:.1f}%", "Multi-Turn Context", f"{cnt['multi_turn_correct']}/{bd['multi_turn_total']} follow-up", AMBER),
        (f"{m['safe_fallback_and_security_accuracy']*100:.1f}%", "Safe Fallback + Guard", f"OOS {cnt['oos_correct']}/{bd['out_of_scope_total']} & Inj {cnt['inj_correct']}/{bd['prompt_injection_total']}", EMERALD),
        (f"{m['ttft_p50_sec']:.2f}s", "Median TTFT (P50)", f"P95 = {m['ttft_p95_sec']:.2f}s ({ev['llm_model']})", ROSE),
    ]
    for i, (val, lbl, sub, acc) in enumerate(kpis):
        col = i % 3
        row = i // 3
        cx = 0.65 + col * 4.10
        cy = 1.65 + row * 2.55
        add_card(s9, cx, cy, 3.85, 2.25)
        add_text(s9, cx + 0.25, cy + 0.25, 3.35, 0.90, val, size=44, bold=True, color=acc)
        add_text(s9, cx + 0.25, cy + 1.25, 3.35, 0.38, lbl, size=16, bold=True, color=WHITE)
        add_text(s9, cx + 0.25, cy + 1.66, 3.35, 0.35, sub, size=12.5, color=MUTED)
    add_notes(s9, "Narator: Nichita Kayla Dewi Masitah (07:50–08:10). Tegaskan 100% angka berasal dari eksekusi nyata.")

    # --- SLIDE 10: ETIKA & TRANSPARENCY DECLARATION ---
    s10 = prs.slides.add_slide(blank)
    set_bg(s10)
    add_header(s10, "09 • Integritas Akademik (Pasal 7.2)", "Refleksi Etika Islam & Transparency Declaration AI", 10)
    add_card(s10, 0.65, 1.55, 5.85, 5.15)
    add_text(s10, 0.95, 1.80, 5.2, 0.40, "Batasan Etis & Sikap Wasathiyah", size=18, bold=True, color=AMBER)
    add_bullets(s10, 0.95, 2.35, 5.25, 4.10, [
        ("Bukan Pengganti Mufti:", "AI tidak berwenang melakukan ijtihad baru; kasus kompleks wajib dikonsultasikan ke ulama/MUI."),
        ("Transparansi Khilafiyah:", "Tab Perbandingan Mazhab menyajikan keragaman pendapat secara adil tanpa memaksa satu tafsir."),
        ("Kontrol Berkelanjutan:", "Laporan Dalil Keliru & Panel HITL (/admin/hitl) menjaga perbaikan korpus berbasis pakar."),
    ], size=14, space_after=12)

    add_card(s10, 6.80, 1.55, 5.88, 5.15)
    add_text(s10, 7.10, 1.80, 5.2, 0.40, "Transparency Declaration (Al-Shidq)", size=18, bold=True, color=CYAN)
    add_bullets(s10, 7.10, 2.35, 5.25, 4.10, [
        ("Bantuan Kode & Uji:", "Google Antigravity (Gemini) untuk scaffolding React/FastAPI & otomasi uji — seluruhnya diaudit tim."),
        ("Runtime Aplikasi:", "Google Gemini API (gemini-3.5-flash-lite) & Multilingual-E5 terikat ketat pada konteks korpus."),
        ("Nol Fabrikasi:", "Seluruh 521 chunks, dalil, dan angka evaluasi 35 kueri diverifikasi manual & terekam di GitHub."),
    ], size=14, space_after=12)
    add_notes(s10, "Narator: Nazwa Kholifah (08:10–08:40). Sampaikan refleksi etika dan Transparency Declaration.")

    # --- SLIDE 11: PENUTUP & TAUTAN ---
    s11 = prs.slides.add_slide(blank)
    set_bg(s11)
    add_card(s11, 0.65, 0.65, 12.03, 6.15, fill_rgb=CARD_ALT, border_rgb=CYAN_DARK)
    add_text(s11, 1.05, 1.15, 11.2, 0.45, "TERIMA KASIH • SIAP DISKUSI & TANYA JAWAB", size=13, bold=True, color=CYAN, align=PP_ALIGN.CENTER)
    add_text(s11, 1.05, 1.75, 11.2, 1.25, "FIKIH AI — Wasilah Literasi Fikih\nAmanah, Terverifikasi, & Transparan", size=36, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    links = [
        ("Aplikasi Live (Gratis)", "https://asisten-ai-fikih.vercel.app/"),
        ("Dokumentasi API (Swagger)", "https://asisten-ai-fikih.vercel.app/docs"),
        ("Panel Audit HITL (Dosen)", "https://asisten-ai-fikih.vercel.app/admin/hitl"),
        ("Repositori GitHub Publik", "https://github.com/haikal-2/Asisten-AI-Fikih"),
    ]
    for i, (lt, lu) in enumerate(links):
        col = i % 2
        row = i // 2
        lx = 1.25 + col * 5.55
        ly = 3.55 + row * 1.15
        add_card(s11, lx, ly, 5.25, 0.92, fill_rgb=CARD_BG, border_rgb=BORDER_CLR)
        add_text(s11, lx + 0.22, ly + 0.12, 4.8, 0.30, lt, size=11.5, bold=True, color=MUTED)
        add_text(s11, lx + 0.22, ly + 0.44, 4.8, 0.35, lu, size=13, bold=True, color=CYAN)
    add_text(
        s11, 1.05, 6.08, 11.2, 0.40,
        "Kelompok 10 • Teknik Informatika UIN Sunan Gunung Djati Bandung • Wassalamu'alaikum Warahmatullahi Wabarakatuh",
        size=12, color=BODY, align=PP_ALIGN.CENTER,
    )
    add_notes(s11, "Narator: Nazwa Kholifah (08:40–08:55). Penutup dan tampilan seluruh tautan pengumpulan UAS.")

    prs.save(str(OUT_PPTX))
    print(f"[OK] Generated {OUT_PPTX} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build_deck()
