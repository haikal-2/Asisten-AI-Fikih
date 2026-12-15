"""
Generate formal Word document (.docx) for Lembar Pernyataan Kontribusi &
Transparency Declaration Penggunaan AI (Pasal 7.2 Panduan Tugas Besar).

Output: docs/Transparency_Declaration_Kelompok_10.docx
"""
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_DOCX = BASE_DIR / "docs" / "Transparency_Declaration_Kelompok_10.docx"


def set_cell_shading(cell, fill_hex: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tc_pr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def build_transparency_docx():
    doc = Document()
    for sec in doc.sections:
        sec.page_width = Inches(8.27)
        sec.page_height = Inches(11.69)
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.85)
        sec.right_margin = Inches(0.85)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(10.5)
    style.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    def add_heading(text, size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=10, space_after=4, color=(0x0F, 0x17, 0x2A)):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.font.color.rgb = RGBColor(*color)
        return p

    add_heading(
        "LEMBAR PERNYATAAN KONTRIBUSI & TRANSPARENCY DECLARATION PENGGUNAAN AI",
        size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2,
    )
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(10)
    r_sub = p_sub.add_run(
        "Mata Kuliah ICT dan Islam — Proyek UAS / Milestone 3 (Gelar Karya)\n"
        "Program Studi Teknik Informatika, UIN Sunan Gunung Djati Bandung"
    )
    r_sub.font.name = "Times New Roman"
    r_sub.font.size = Pt(10)
    r_sub.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    meta_items = [
        ("Judul Proyek", "Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida (3-Tier Agentic Hybrid RAG & Tabayyun Sitasi)"),
        ("Kelompok", "Kelompok 10"),
        ("Aplikasi Live (Gratis)", "https://asisten-ai-fikih.vercel.app/"),
        ("Repositori GitHub Publik", "https://github.com/haikal-2/Asisten-AI-Fikih"),
        ("Tanggal Penyerahan", "15 Desember 2026"),
    ]
    t_meta = doc.add_table(rows=len(meta_items), cols=2)
    t_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_meta.style = "Table Grid"
    for i, (k, v) in enumerate(meta_items):
        c0, c1 = t_meta.rows[i].cells
        c0.width = Inches(1.85)
        c1.width = Inches(4.72)
        set_cell_shading(c0, "F1F5F9")
        set_cell_margins(c0, 60, 60, 90, 90)
        set_cell_margins(c1, 60, 60, 90, 90)
        p0 = c0.paragraphs[0]
        r0 = p0.add_run(k)
        r0.bold = True
        r0.font.size = Pt(9.5)
        p1 = c1.paragraphs[0]
        r1 = p1.add_run(v)
        r1.font.size = Pt(9.5)

    add_heading("1. Rincian Kontribusi Anggota Kelompok 10", size=11.5, space_before=12, space_after=4)
    members = [
        ("1", "1247050138", "Nazwa Kholifah", "Project Manager & Sharia Compliance Analyst",
         "Manajemen milestone, landasan syariah (Hifz al-Din, Hifz al-Aql, Tabayyun), audit kepatuhan fikih & disclaimer, skenario khilafiyah & HITL.", "25%", ""),
        ("2", "1247050086", "Muhammad Haikal Fadhil Imani", "Lead AI Developer",
         "Arsitektur 3-Tier Agentic Hybrid RAG (QueryAnalyzer, ChromaDB+E5+BM25 RRF, Gemini SSE), FastAPI, SQLite WAL + localStorage sync, guardrails prompt injection, deploy Vercel.", "25%", ""),
        ("3", "1247050142", "Nichita Kayla Dewi Masitah", "Data Engineer & Quality Assurance",
         "Ekstraksi, cleaning, structural chunking 521 chunks otoritatif (MUI, DSN-MUI, Safinatun Najah, Fathul Qarib, Tafsir Kemenag), validasi 10 field JSON, benchmark 35 kueri final.", "25%", ""),
        ("4", "1247050099", "R Ersa Putri Sulaksana", "UI/UX Designer & Technical Writer",
         "Desain UI dark-mode citation-first React/Vite (FikihEmblem, Khulashah, Arab RTL + harakat, Tab Mazhab, Tabayyun Drawer), Laporan IEEE, Slide Gelar Karya, & naskah demo 1080p.", "25%", ""),
    ]
    t_mem = doc.add_table(rows=1 + len(members), cols=7)
    t_mem.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_mem.style = "Table Grid"
    headers = ["No", "NIM", "Nama Lengkap", "Peran", "Kontribusi Spesifik", "Porsi", "TTD"]
    widths = [0.32, 0.92, 1.15, 0.98, 2.15, 0.45, 0.60]
    for j, (h, w) in enumerate(zip(headers, widths)):
        cell = t_mem.rows[0].cells[j]
        cell.width = Inches(w)
        set_cell_shading(cell, "1E3A5F")
        set_cell_margins(cell, 70, 70, 60, 60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for i, row_vals in enumerate(members, start=1):
        for j, (val, w) in enumerate(zip(row_vals, widths)):
            cell = t_mem.rows[i].cells[j]
            cell.width = Inches(w)
            if i % 2 == 0:
                set_cell_shading(cell, "F8FAFC")
            set_cell_margins(cell, 60, 60, 60, 60)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in (0, 1, 5, 6) else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.size = Pt(8.2)
            if j == 2 or j == 5:
                r.bold = True

    add_heading("2. Transparency Declaration Penggunaan AI Generatif (Pasal 7.2 Panduan Tugas Besar)", size=11.5, space_before=12, space_after=4)
    ai_rows = [
        ("Pengembangan Kode & Pengujian", "Google Antigravity (Google Gemini)",
         "Scaffolding React/Vite/Tailwind, endpoint FastAPI SSE, kompatibilitas serverless Vercel, dan skrip uji otomatis (pytest & Playwright).",
         "Seluruh kode ditinjau, dijalankan lokal & di produksi (asisten-ai-fikih.vercel.app), serta lulus npm run build, test_api, test_rag_v2, dan audit visual Playwright."),
        ("Penyuntingan Bahasa & Grafik", "Google Antigravity (Google Gemini)",
         "Perbaikan tata bahasa akademis Indonesia, pemformatan layout IEEE 2 kolom, dan skrip visualisasi matplotlib 300 DPI dari JSON aktual.",
         "Seluruh dalil, nomor fatwa, dan angka metrik tidak dikarang AI, melainkan diverifikasi langsung dari dokumen resmi MUI/Kemenag/Kitab dan docs/eval_report_final.json."),
        ("Komponen Runtime Aplikasi (RAG)", "Google Gemini API (gemini-3.5-flash-lite) & multilingual-e5-small",
         "Modul QueryAnalyzer dan sintesis jawaban berbasis konteks terambil (RAG) + metadata terstruktur (Khulashah, sorotan sitasi).",
         "Dikunci dengan guardrails anti-halusinasi, filter prompt injection (Hifz al-Din), tombol Lapor Dalil Keliru, Panel Tabayyun, serta antrean audit HITL (/admin/hitl)."),
    ]
    t_ai = doc.add_table(rows=1 + len(ai_rows), cols=4)
    t_ai.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_ai.style = "Table Grid"
    ai_headers = ["Area Penggunaan", "Alat / Model AI", "Lingkup Bantuan", "Verifikasi & Kendali Manusia"]
    ai_widths = [1.20, 1.30, 2.00, 2.07]
    for j, (h, w) in enumerate(zip(ai_headers, ai_widths)):
        cell = t_ai.rows[0].cells[j]
        cell.width = Inches(w)
        set_cell_shading(cell, "1E3A5F")
        set_cell_margins(cell, 70, 70, 65, 65)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for i, rvals in enumerate(ai_rows, start=1):
        for j, (val, w) in enumerate(zip(rvals, ai_widths)):
            cell = t_ai.rows[i].cells[j]
            cell.width = Inches(w)
            if i % 2 == 0:
                set_cell_shading(cell, "F8FAFC")
            set_cell_margins(cell, 60, 60, 65, 65)
            p = cell.paragraphs[0]
            r = p.add_run(val)
            r.font.size = Pt(8.2)
            if j == 0:
                r.bold = True

    add_heading("3. Pernyataan Sumpah Kejujuran Akademik (Prinsip Al-Shidq)", size=11.5, space_before=12, space_after=4)
    oath_points = [
        "1. Tidak terdapat plagiarisme kode sumber maupun naskah ilmiah dari karya pihak lain tanpa atribusi sah.",
        "2. Tidak terdapat fabrikasi atau manipulasi angka evaluasi: seluruh metrik Hit@1, Hit@4, MRR, Citation Grounding, Multi-Turn, Safe Fallback, Anti-Injection, dan latensi TTFT berasal 100% dari eksekusi nyata skrip tests/run_eval_final.py (seed=42).",
        "3. Tidak terdapat pemalsuan nomor fatwa MUI/DSN-MUI, teks ayat Al-Qur'an, hadis, maupun isi kitab fikih dalam 521 chunks korpus tervalidasi.",
        "4. Sistem diposisikan secara konsisten sebagai wasilah pencarian literatur fikih, bukan pengganti mufti atau lembaga fatwa resmi.",
    ]
    for pt_txt in oath_points:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.left_indent = Inches(0.15)
        r = p.add_run(pt_txt)
        r.font.size = Pt(9.5)

    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.space_before = Pt(14)
    r_sig = p_sig.add_run("Bandung, 15 Desember 2026 — Disetujui oleh seluruh anggota Kelompok 10 (Teknik Informatika UIN Sunan Gunung Djati Bandung).")
    r_sig.italic = True
    r_sig.font.size = Pt(9.5)

    doc.save(str(OUT_DOCX))
    print(f"[OK] Saved {OUT_DOCX}")


if __name__ == "__main__":
    build_transparency_docx()
