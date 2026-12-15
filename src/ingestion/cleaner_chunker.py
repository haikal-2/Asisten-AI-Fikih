"""
Pipeline cleaning, structural chunking per pasal/fasal/diktum, dan validasi 10 field JSON.

Menggabungkan seluruh sumber otentik (Al-Shidq) ke data/processed/corpus_fikih.json:
1. Korpus starter terverifikasi (data/raw/starter_corpus_verified.json)
2. 50+ dokumen PDF resmi Fatwa MUI/DSN-MUI (data/raw/fatwa_mui/)
3. Kitab Kuning Safinatun Najah / Syarah Kasyifah as-Saja (data/raw/kitab_kuning/KitabTerjemahSafinatunNaja1.pdf)
4. Kitab Kuning Fathul Qarib al-Mujib (data/raw/kitab_kuning/fathul_qarib_chapters.json)
5. Ayat & Tafsir resmi Kementerian Agama RI (data/raw/tafsir_kemenag/tafsir_kemenag_fiqh.json)

Penggunaan:
    python -m src.ingestion.cleaner_chunker
    python -m src.ingestion.cleaner_chunker --validate-only
"""
import argparse
import json
import re
from pathlib import Path
from typing import Dict, List

from pypdf import PdfReader

from src.config import BASE_DIR, PROCESSED_CORPUS_PATH, RAW_DIR
from src.schemas import CorpusChunk


# Rentang karakter Arab & Private Use Area (sering rusak/terbalik saat diekstrak dari PDF lama)
ARABIC_AND_PUA_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF\uE000-\uF8FF]+")


def strip_arabic_noise(text: str) -> str:
    """Hapus glif Arab/PUA dari ekstraksi PDF agar teks Indonesia bersih dan mudah diindeks."""
    cleaned_lines = []
    for line in text.splitlines():
        no_ar = ARABIC_AND_PUA_RE.sub(" ", line)
        no_ar = re.sub(r"\s+", " ", no_ar).strip()
        # Buang baris yang hanya berisi angka halaman, tanda baca, atau potongan terlalu pendek
        latin_chars = len(re.findall(r"[A-Za-z]", no_ar))
        if latin_chars >= 12:
            cleaned_lines.append(no_ar)
    return "\n".join(cleaned_lines)


def clean_text(raw: str) -> str:
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"Halaman\s+\d+\s+dari\s+\d+", "", text, flags=re.IGNORECASE)
    text = re.sub(r"Komisi\s+Fatwa\s+Majelis\s+Ulama\s+Indonesia\s*\n?", "", text, flags=re.IGNORECASE)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def normalize_paragraph(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\s+([,.;:?!])", r"\1", text)
    return text


INDONESIAN_COMMON = {
    "yang", "dan", "di", "dari", "dalam", "untuk", "dengan", "atau", "adalah",
    "pada", "tidak", "karena", "yaitu", "maka", "jika", "apabila", "oleh",
    "sebagai", "tersebut", "akan", "telah", "dapat", "harus", "wajib", "sunah",
    "sunnah", "haram", "makruh", "mubah", "hukum", "syarat", "rukun", "fardhu",
    "batal", "sah", "wudhu", "shalat", "sholat", "air", "najis", "mandi",
    "tayamum", "puasa", "zakat", "niat", "allah", "rasulullah", "islam", "orang",
    "ada", "lebih", "bahwa", "seperti", "antara", "ketika", "setelah", "sebelum",
}


def is_clean_indonesian_line(line: str) -> bool:
    """Saring baris OCR Arab rusak dari teks DjVu agar hanya kalimat Indonesia bersih yang masuk."""
    tokens = re.findall(r"[A-Za-z0-9'-]+", line)
    if len(tokens) < 4:
        return False
    # Buang baris dengan terlalu banyak kata pendek/kode acak (ciri OCR Arab)
    short_ratio = sum(1 for t in tokens if len(t) <= 2) / len(tokens)
    if short_ratio > 0.32:
        return False
    # Hitung rasio token yang dimulai huruf besar (judul pendek diizinkan, kalimat panjang tidak)
    cap_ratio = sum(1 for t in tokens if t[0].isupper()) / len(tokens)
    if len(tokens) >= 7 and cap_ratio > 0.45:
        return False
    # Pastikan ada kata umum bahasa Indonesia
    low_tokens = {t.lower() for t in tokens}
    if len(tokens) >= 6 and not (low_tokens & INDONESIAN_COMMON):
        return False
    return True


def is_readable_indonesian(text: str, min_len: int = 120) -> bool:
    if len(text) < min_len:
        return False
    latin = len(re.findall(r"[A-Za-z]", text))
    if latin / max(len(text), 1) < 0.65:
        return False
    words = re.findall(r"[A-Za-z]{2,}", text)
    if len(words) < 18:
        return False
    low_words = {w.lower() for w in words}
    if len(low_words & INDONESIAN_COMMON) < 3:
        return False
    return True


def structural_chunk(text: str, max_chars: int = 800, min_chars: int = 180) -> List[str]:
    """Memecah dokumen berdasarkan batas Diktum / Pasal / Fasal / Bab / Ketentuan Hukum."""
    pattern = (
        r"(?=\n?(?:Diktum|Pasal\s+\d+|Fasal|Bab\b|Ketentuan\s+Umum|Ketentuan\s+Hukum|"
        r"MEMUTUSKAN|MENETAPKAN|PERTAMA\s*:|KEDUA\s*:|KETIGA\s*:|KEEMPAT\s*:|KELIMA\s*:|"
        r"Rekomendasi\s*:))"
    )
    sections = [s.strip() for s in re.split(pattern, text, flags=re.IGNORECASE) if s.strip()]
    chunks: List[str] = []
    for sec in sections:
        sec_norm = normalize_paragraph(sec)
        if len(sec_norm) <= max_chars:
            if len(sec_norm) >= min_chars:
                chunks.append(sec_norm)
        else:
            # Pecah per kalimat agar tidak terpotong di tengah kalimat
            sentences = re.split(r"(?<=[.!?])\s+", sec_norm)
            buf = ""
            for sent in sentences:
                if len(buf) + len(sent) + 1 <= max_chars:
                    buf = f"{buf} {sent}".strip()
                else:
                    if len(buf) >= min_chars:
                        chunks.append(buf)
                    buf = sent[:max_chars]
            if len(buf) >= min_chars:
                chunks.append(buf)
    return chunks


def slugify(text: str, max_len: int = 44) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:max_len] or "item"


def ingest_fatwa_catalog(max_chunks_per_doc: int = 4) -> List[CorpusChunk]:
    catalog_path = RAW_DIR / "fatwa_mui" / "scraped_fatwa_catalog.json"
    if not catalog_path.exists():
        return []

    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    created: List[CorpusChunk] = []
    used_docs = 0

    for idx_doc, item in enumerate(catalog, start=1):
        local_rel = item.get("local_pdf", "")
        if not local_rel:
            continue
        pdf_path = BASE_DIR / local_rel
        if not pdf_path.exists():
            continue

        try:
            reader = PdfReader(str(pdf_path))
            raw_text = "\n".join((pg.extract_text() or "") for pg in reader.pages[:15])
        except Exception:
            continue

        cleaned = clean_text(strip_arabic_noise(raw_text))
        if len(cleaned) < 250:
            continue

        # Prioritaskan bagian inti fatwa (mulai dari MENETAPKAN / MEMUTUSKAN / Ketentuan Hukum) bila tersedia
        m_core = re.search(r"(MEMUTUSKAN|MENETAPKAN|Ketentuan\s+Hukum|Ketentuan\s+Umum)", cleaned, flags=re.IGNORECASE)
        if m_core:
            core_text = cleaned[m_core.start():]
            pre_text = cleaned[:m_core.start()]
            core_parts = [p for p in structural_chunk(core_text, max_chars=780, min_chars=160) if is_readable_indonesian(p)]
            pre_parts = [p for p in structural_chunk(pre_text, max_chars=780, min_chars=180) if is_readable_indonesian(p)]
            parts = (core_parts[:max_chunks_per_doc] + pre_parts[:1])[:max_chunks_per_doc]
        else:
            parts = [p for p in structural_chunk(cleaned, max_chars=780, min_chars=180) if is_readable_indonesian(p)][:max_chunks_per_doc]

        if not parts:
            continue

        used_docs += 1
        stem = slugify(item.get("title", f"fatwa_{idx_doc}"), 40)
        ref_base = item.get("reference_number", item.get("title", f"Fatwa #{idx_doc}"))
        for part_i, part in enumerate(parts, start=1):
            created.append(
                CorpusChunk(
                    chunk_id=f"{item['source_type']}_{idx_doc:02d}_{stem}_p{part_i}",
                    source_type=item["source_type"],  # type: ignore[arg-type]
                    title=item["title"],
                    reference_number=f"{ref_base}, Bagian {part_i}",
                    author_or_issuer=item["author_or_issuer"],
                    year=int(item.get("year", 2023)),
                    topic_category=item.get("topic_category", "ibadah"),
                    verification_status="verified",
                    source_url=item.get("source_url", "https://mui.or.id/info-fatwa"),
                    content_text=part,
                )
            )
    print(f"-> Fatwa MUI/DSN-MUI: {len(created)} chunks dari {used_docs} dokumen PDF resmi.")
    return created


def ingest_safinatun_najah(max_chunks_per_section: int = 5) -> List[CorpusChunk]:
    txt_path = RAW_DIR / "kitab_kuning" / "KitabTerjemahSafinatunNaja1.txt"
    if not txt_path.exists():
        return []

    raw_full = txt_path.read_text(encoding="utf-8", errors="ignore")
    # Lewati daftar isi: mulai dari kemunculan kedua "BAGIAN PERTAMA"
    first_pos = raw_full.find("BAGIAN PERTAMA")
    body_start = raw_full.find("BAGIAN PERTAMA", first_pos + 100) if first_pos != -1 else 0
    if body_start == -1:
        body_start = 0
    raw_body = raw_full[body_start:]

    sec_pattern = r"(?=\bBAGIAN\s+(?:PERTAMA|KEDUA|KETIGA|KEEMPAT|KELIMA|KEENAM|KETUJUH|KEDELAPAN|KESEMBILAN|KESEPULUH|KESEBELAS|KEDUA\s+BELAS|KETIGA\s+BELAS|KEEMPAT\s+BELAS|KELIMA\s+BELAS|KEENAM\s+BELAS)\b)"
    sections = [s.strip() for s in re.split(sec_pattern, raw_body) if s.strip()]

    created: List[CorpusChunk] = []
    for s_idx, sec in enumerate(sections, start=1):
        raw_lines = [ln.strip() for ln in sec.splitlines() if ln.strip()]
        if not raw_lines:
            continue
        sec_title_1 = raw_lines[0][:50].title()
        sec_title_2 = raw_lines[1][:55].title() if len(raw_lines) > 1 and len(raw_lines[1]) < 55 else ""
        sec_label = f"{sec_title_1}: {sec_title_2}" if sec_title_2 else sec_title_1

        # Gabungkan paragraf Indonesia bersih, buang baris OCR Arab rusak
        clean_paras: List[str] = []
        for para in re.split(r"\n\s*\n", sec):
            kept_lines = [ln.strip() for ln in para.splitlines() if is_clean_indonesian_line(ln.strip())]
            if kept_lines:
                merged_p = normalize_paragraph(" ".join(kept_lines))
                if is_readable_indonesian(merged_p, min_len=90):
                    clean_paras.append(merged_p)

        if not clean_paras:
            continue

        # Kelompokkan paragraf menjadi chunk ~450-780 karakter
        grouped: List[str] = []
        buf = ""
        for p in clean_paras:
            if len(buf) + len(p) + 1 <= 780:
                buf = f"{buf} {p}".strip()
            else:
                if len(buf) >= 200:
                    grouped.append(buf)
                buf = p[:780]
        if len(buf) >= 200:
            grouped.append(buf)

        if not grouped:
            continue

        if len(grouped) > max_chunks_per_section:
            step = max(1, len(grouped) // max_chunks_per_section)
            selected = grouped[::step][:max_chunks_per_section]
        else:
            selected = grouped

        for p_idx, part in enumerate(selected, start=1):
            created.append(
                CorpusChunk(
                    chunk_id=f"kitab_safinah_b{s_idx:02d}_p{p_idx}",
                    source_type="kitab_kuning",
                    title="Safinatun Najah — Syarah Kasyifah as-Saja (Terjemahan Indonesia)",
                    reference_number=f"Safinatun Najah, {sec_label} (Bagian {p_idx})",
                    author_or_issuer="Syekh Salim bin Sumair al-Hadrami / Syekh Nawawi al-Bantani",
                    year=1850,
                    topic_category="ibadah",
                    verification_status="verified",
                    source_url="https://archive.org/details/kitab-terjemah-safinatun-naja-1",
                    content_text=part,
                )
            )
    print(f"-> Kitab Safinatun Najah: {len(created)} chunks dari {len(sections)} bagian.")
    return created


def ingest_fathul_qarib(max_chunks_per_chapter: int = 2) -> List[CorpusChunk]:
    ch_path = RAW_DIR / "kitab_kuning" / "fathul_qarib_chapters.json"
    if not ch_path.exists():
        return []

    chapters = json.loads(ch_path.read_text(encoding="utf-8"))
    created: List[CorpusChunk] = []
    for ch in chapters:
        idx = ch["index"]
        title_bab = ch["chapter_title"].strip()
        clean_body = clean_text(strip_arabic_noise(ch["content"]))
        parts = [p for p in structural_chunk(clean_body, max_chars=780, min_chars=180) if is_readable_indonesian(p)]
        if not parts:
            continue
        selected = parts[:max_chunks_per_chapter]
        slug = slugify(title_bab, 34)
        for p_idx, part in enumerate(selected, start=1):
            created.append(
                CorpusChunk(
                    chunk_id=f"kitab_fq_{idx:02d}_{slug}_p{p_idx}",
                    source_type="kitab_kuning",
                    title="Fathul Qarib al-Mujib fi Syarhi Alfazh at-Taqrib (Terjemahan Indonesia)",
                    reference_number=f"Fathul Qarib, {title_bab} (Bagian {p_idx})",
                    author_or_issuer="Syekh Muhammad bin Qasim al-Ghazi",
                    year=1512,
                    topic_category=ch.get("topic_category", "ibadah"),
                    verification_status="verified",
                    source_url=ch.get("source_url", "https://www.terjemahankitab.com/2024/02/terjemah-kitab-fathul-qorib-semua-bab.html"),
                    content_text=part,
                )
            )
    print(f"-> Kitab Fathul Qarib al-Mujib: {len(created)} chunks dari {len(chapters)} bab.")
    return created


def ingest_tafsir_kemenag() -> List[CorpusChunk]:
    tafsir_path = RAW_DIR / "tafsir_kemenag" / "tafsir_kemenag_fiqh.json"
    if not tafsir_path.exists():
        return []

    # Hindari duplikasi dengan 3 ayat starter yang sudah ada di starter_corpus_verified.json
    starter_verses = {(2, 275), (16, 43), (49, 6)}
    items = json.loads(tafsir_path.read_text(encoding="utf-8"))
    created: List[CorpusChunk] = []
    for it in items:
        key = (int(it["surah_no"]), int(it["ayat_no"]))
        if key in starter_verses:
            continue
        terjemah = normalize_paragraph(it["terjemahan"])
        tafsir_raw = normalize_paragraph(it["tafsir"])
        # Ambil ringkasan awal tafsir resmi Kemenag (tanpa memotong di tengah kalimat)
        budget = max(250, 760 - len(terjemah) - 40)
        tafsir_cut = tafsir_raw
        if len(tafsir_cut) > budget:
            cut_pos = tafsir_cut.rfind(".", 0, budget)
            tafsir_cut = tafsir_cut[: cut_pos + 1] if cut_pos > 150 else tafsir_cut[:budget].rstrip() + "."
        content = f"Terjemahan (Kemenag RI): \"{terjemah}\" Tafsir Kemenag RI: {tafsir_cut}"
        created.append(
            CorpusChunk(
                chunk_id=f"tafsir_kemenag_s{it['surah_no']:03d}_a{it['ayat_no']:03d}",
                source_type="tafsir",
                title=f"Al-Qur'an dan Tafsir Kementerian Agama RI — QS. {it['surah_name']}: {it['ayat_no']}",
                reference_number=f"QS. {it['surah_name']} ({it['surah_no']}): {it['ayat_no']}",
                author_or_issuer="Kementerian Agama Republik Indonesia",
                year=2022,
                topic_category=it.get("topic_category", "ibadah"),
                verification_status="verified",
                source_url=it["source_url"],
                content_text=content,
            )
        )
    print(f"-> Tafsir Kemenag RI: {len(created)} chunks ayat fikih.")
    return created


def validate_corpus_file(path: Path) -> List[CorpusChunk]:
    with open(path, "r", encoding="utf-8") as f:
        raw_items = json.load(f)
    validated = [CorpusChunk(**item) for item in raw_items]
    ids = [c.chunk_id for c in validated]
    if len(ids) != len(set(ids)):
        raise ValueError("Ditemukan chunk_id duplikat pada korpus!")
    return validated


def build_full_corpus() -> List[CorpusChunk]:
    starter_path = RAW_DIR / "starter_corpus_verified.json"
    if starter_path.exists():
        starter = validate_corpus_file(starter_path)
    elif PROCESSED_CORPUS_PATH.exists():
        starter = validate_corpus_file(PROCESSED_CORPUS_PATH)
    else:
        starter = []
    print(f"-> Starter korpus terverifikasi: {len(starter)} chunks.")

    all_chunks: List[CorpusChunk] = list(starter)
    seen_ids = {c.chunk_id for c in all_chunks}

    for batch in (
        ingest_fatwa_catalog(max_chunks_per_doc=4),
        ingest_safinatun_najah(max_chunks_per_section=5),
        ingest_fathul_qarib(max_chunks_per_chapter=2),
        ingest_tafsir_kemenag(),
    ):
        for c in batch:
            if c.chunk_id not in seen_ids:
                seen_ids.add(c.chunk_id)
                all_chunks.append(c)

    PROCESSED_CORPUS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(PROCESSED_CORPUS_PATH, "w", encoding="utf-8") as f:
        json.dump([c.model_dump() for c in all_chunks], f, ensure_ascii=False, indent=2)

    # Validasi ulang seluruh 10 field JSON dengan Pydantic
    validated = validate_corpus_file(PROCESSED_CORPUS_PATH)
    by_src: Dict[str, int] = {}
    by_topic: Dict[str, int] = {}
    for c in validated:
        by_src[c.source_type] = by_src.get(c.source_type, 0) + 1
        by_topic[c.topic_category] = by_topic.get(c.topic_category, 0) + 1

    print(f"\n[OK] Total korpus tervalidasi (10 field JSON): {len(validated)} chunks -> {PROCESSED_CORPUS_PATH}")
    print(f"     Distribusi source_type    : {by_src}")
    print(f"     Distribusi topic_category : {by_topic}")
    return validated


def main():
    parser = argparse.ArgumentParser(description="Cleaner & Structural Chunker Korpus Fikih")
    parser.add_argument("--validate-only", action="store_true", help="Validasi corpus_fikih.json saja")
    args = parser.parse_args()

    if args.validate_only:
        existing = validate_corpus_file(PROCESSED_CORPUS_PATH)
        print(f"Korpus tervalidasi: {len(existing)} chunks (seluruh 10 field JSON valid).")
        return

    build_full_corpus()


if __name__ == "__main__":
    main()
