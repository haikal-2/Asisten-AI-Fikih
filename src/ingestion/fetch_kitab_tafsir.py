"""
Pengunduh sumber otentik (Al-Shidq) untuk:
1. Kitab Kuning terjemahan Indonesia:
   - Safinatun Najah / Syarah Kasyifah as-Saja (PDF teks digital, Internet Archive)
   - Fathul Qarib al-Mujib (HTML teks terjemahan lengkap per fasal dari terjemahankitab.com)
2. Ayat Al-Qur'an, Terjemahan, & Tafsir resmi Kementerian Agama RI via EQuran.id API v2.

Penggunaan:
    python -m src.ingestion.fetch_kitab_tafsir
"""
import json
import re
import time
from pathlib import Path
from typing import Dict, List, Tuple

import requests
from bs4 import BeautifulSoup

from src.config import RAW_DIR

HEADERS = {
    "User-Agent": "Asisten-AI-Fikih-UIN-SGD-Kelompok10/1.0 (Academic Research; Non-Commercial)"
}

FIQH_VERSES: List[Tuple[int, List[int], str]] = [
    (2, [43, 173, 183, 184, 185, 187, 196, 197, 228, 238, 267, 275, 276, 278, 279, 280, 282, 283], "muamalah"),
    (3, [97, 130], "muamalah"),
    (4, [3, 4, 11, 12, 29, 43, 58, 101, 103], "muamalah"),
    (5, [1, 3, 6, 88, 90, 91], "ibadah"),
    (9, [60, 103], "ibadah"),
    (16, [43, 90, 114], "etika"),
    (17, [26, 27, 34, 35, 36], "etika"),
    (49, [6, 11, 12], "etika"),
    (62, [9, 10], "ibadah"),
    (83, [1, 2, 3, 4, 5, 6], "muamalah"),
]

VERSE_TOPIC_OVERRIDE: Dict[Tuple[int, int], str] = {
    (2, 43): "ibadah",
    (2, 173): "etika",
    (2, 183): "ibadah",
    (2, 184): "ibadah",
    (2, 185): "ibadah",
    (2, 187): "ibadah",
    (2, 196): "ibadah",
    (2, 197): "ibadah",
    (2, 238): "ibadah",
    (2, 267): "ibadah",
    (3, 97): "ibadah",
    (4, 43): "ibadah",
    (4, 101): "ibadah",
    (4, 103): "ibadah",
    (5, 1): "muamalah",
    (5, 3): "etika",
    (5, 88): "etika",
    (5, 90): "etika",
    (5, 91): "etika",
}

MUAMALAH_HINTS = (
    "jual", "beli", "buyu", "riba", "khiyar", "salam", "rahn", "gadai", "hajr",
    "shulh", "damai", "hawalah", "dhaman", "kafalah", "syirkah", "wakalah",
    "iqrar", "ariyah", "pinjam", "ghashab", "syuf", "qiradh", "musaqah",
    "ijarah", "sewa", "ju'alah", "ihya", "waqaf", "wakaf", "hibah", "luqathah",
    "wadi", "titip", "faroidh", "waris", "wasiat", "hutang", "piutang", "muamalah",
)
ETIKA_HINTS = (
    "nikah", "talak", "thalaq", "khulu", "iddah", "nafkah", "hadhanah", "mahar",
    "walimah", "makanan", "sembelih", "qurban", "aqiqah", "sumpah", "nadzar",
    "peradilan", "saksi", "persaksian",
)


def infer_fathul_topic(title: str) -> str:
    low = title.lower()
    if any(k in low for k in MUAMALAH_HINTS):
        return "muamalah"
    if any(k in low for k in ETIKA_HINTS):
        return "etika"
    return "ibadah"


def download_safinatun_najah() -> None:
    kitab_dir = RAW_DIR / "kitab_kuning"
    kitab_dir.mkdir(parents=True, exist_ok=True)
    dest = kitab_dir / "KitabTerjemahSafinatunNaja1.txt"
    if dest.exists() and dest.stat().st_size > 100000:
        print(f"[SKIP] Sudah ada: {dest.name} ({dest.stat().st_size:,} bytes)")
        return
    url = "https://archive.org/download/kitab-terjemah-safinatun-naja-1/KitabTerjemahSafinatunNaja1_djvu.txt"
    print("Mengunduh teks Safinatun Najah (Kasyifah as-Saja) dari Internet Archive ...")
    resp = requests.get(url, headers=HEADERS, timeout=60, allow_redirects=True)
    resp.raise_for_status()
    dest.write_bytes(resp.content)
    print(f"-> Tersimpan: {dest.name} ({len(resp.content):,} bytes)")


def strip_fathul_boilerplate(text: str) -> str:
    # Potong bagian pengantar blog berulang hingga masuk ke isi bab/fasal kitab
    m = re.search(r"disertai\s+translate\s+arti\s+bahasa\s+indonesia\s*\n?", text, flags=re.IGNORECASE)
    if m:
        text = text[m.end():]
    else:
        m2 = re.search(r"\n((?:BAB|KITAB|\(Fasal\)|Fasal)\b)", text)
        if m2:
            text = text[m2.start():]
    # Buang baris iklan / navigasi footer blog jika ada
    stop_markers = [
        "Demikian terjemah kitab",
        "Baca juga:",
        "Daftar Isi Terjemah Kitab Fathul Qorib",
        "Share this post",
    ]
    for mk in stop_markers:
        idx = text.find(mk)
        if idx > 200:
            text = text[:idx]
    return text.strip()


def fetch_fathul_qarib_chapters(max_chapters: int = 80) -> None:
    kitab_dir = RAW_DIR / "kitab_kuning"
    kitab_dir.mkdir(parents=True, exist_ok=True)
    out_file = kitab_dir / "fathul_qarib_chapters.json"
    if out_file.exists() and out_file.stat().st_size > 50000:
        existing = json.loads(out_file.read_text(encoding="utf-8"))
        if len(existing) >= 50:
            print(f"[SKIP] Sudah ada {len(existing)} bab Fathul Qarib di {out_file.name}")
            return

    session = requests.Session()
    index_url = "https://www.terjemahankitab.com/2024/02/terjemah-kitab-fathul-qorib-semua-bab.html"
    print(f"Mengambil daftar bab Fathul Qarib dari {index_url} ...")
    resp = session.get(index_url, headers=HEADERS, timeout=25)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    body = soup.select_one(".post-body") or soup

    chapter_links: List[Tuple[str, str]] = []
    seen = set()
    for a in body.select("a[href]"):
        href = (a.get("href") or "").strip()
        label = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if (
            href.startswith("https://www.terjemahankitab.com/")
            and "fathul-qorib" in href.lower()
            and "semua-bab" not in href.lower()
            and "#comments" not in href.lower()
            and href not in seen
            and len(label) >= 4
        ):
            seen.add(href)
            chapter_links.append((label, href))

    print(f"Ditemukan {len(chapter_links)} tautan bab/fasal Fathul Qarib. Mengunduh maksimal {max_chapters} bab inti ...")
    # Ambil seimbang: 45 bab awal (Ibadah: Thaharah, Shalat, Zakat, Puasa, Haji) + bab Muamalah/Buyu'/Nikah
    selected: List[Tuple[str, str]] = []
    ibadah_links = [x for x in chapter_links if infer_fathul_topic(x[0]) == "ibadah"]
    muamalah_links = [x for x in chapter_links if infer_fathul_topic(x[0]) == "muamalah"]
    etika_links = [x for x in chapter_links if infer_fathul_topic(x[0]) == "etika"]

    for item in ibadah_links[:40] + muamalah_links[:30] + etika_links[:10]:
        if item not in selected:
            selected.append(item)
    for item in chapter_links:
        if len(selected) >= max_chapters:
            break
        if item not in selected:
            selected.append(item)

    chapters = []
    for idx, (label, url) in enumerate(selected[:max_chapters], start=1):
        try:
            r = session.get(url, headers=HEADERS, timeout=20)
            if r.status_code != 200:
                continue
            csoup = BeautifulSoup(r.text, "html.parser")
            cbody = csoup.select_one(".post-body")
            if not cbody:
                continue
            for tag in cbody.select("script, style, ins, .adsbygoogle, iframe, table.tr-caption-container"):
                tag.decompose()
            raw_lines = [line.strip() for line in cbody.get_text("\n").splitlines() if line.strip()]
            raw_text = "\n".join(raw_lines)
            clean_body = strip_fathul_boilerplate(raw_text)
            if len(clean_body) < 150:
                continue
            chapters.append({
                "index": idx,
                "chapter_title": label,
                "topic_category": infer_fathul_topic(f"{label} {url}"),
                "source_url": url,
                "content": clean_body,
            })
            if idx % 15 == 0:
                print(f"  -> {len(chapters)} bab Fathul Qarib berhasil diekstrak ...")
            time.sleep(0.15)
        except Exception as exc:
            print(f"[WARN] Gagal mengambil bab {label}: {exc}")

    out_file.write_text(json.dumps(chapters, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Berhasil menyimpan {len(chapters)} bab bersih Fathul Qarib ke {out_file}")


def fetch_tafsir_kemenag() -> None:
    tafsir_dir = RAW_DIR / "tafsir_kemenag"
    tafsir_dir.mkdir(parents=True, exist_ok=True)
    out_file = tafsir_dir / "tafsir_kemenag_fiqh.json"
    if out_file.exists() and out_file.stat().st_size > 20000:
        existing = json.loads(out_file.read_text(encoding="utf-8"))
        print(f"[SKIP] Sudah ada {len(existing)} ayat Tafsir Kemenag RI di {out_file.name}")
        return

    session = requests.Session()
    records = []
    for surah_no, ayat_list, default_topic in FIQH_VERSES:
        print(f"Mengambil Surah {surah_no} (terjemahan & tafsir Kemenag RI) ...")
        r_surat = session.get(f"https://equran.id/api/v2/surat/{surah_no}", headers=HEADERS, timeout=20)
        r_surat.raise_for_status()
        d_surat = r_surat.json()["data"]

        r_tafsir = session.get(f"https://equran.id/api/v2/tafsir/{surah_no}", headers=HEADERS, timeout=20)
        r_tafsir.raise_for_status()
        d_tafsir = r_tafsir.json()["data"]

        nama_latin = d_surat["namaLatin"]
        ayat_map = {a["nomorAyat"]: a for a in d_surat["ayat"]}
        tafsir_map = {t["ayat"]: t["teks"] for t in d_tafsir["tafsir"]}

        for no_ayat in ayat_list:
            if no_ayat not in ayat_map or no_ayat not in tafsir_map:
                continue
            terjemah = ayat_map[no_ayat]["teksIndonesia"].strip()
            tafsir_txt = tafsir_map[no_ayat].strip()
            topic = VERSE_TOPIC_OVERRIDE.get((surah_no, no_ayat), default_topic)
            records.append({
                "surah_no": surah_no,
                "surah_name": nama_latin,
                "ayat_no": no_ayat,
                "topic_category": topic,
                "terjemahan": terjemah,
                "tafsir": tafsir_txt,
                "source_url": f"https://quran.kemenag.go.id/quran/per-ayat/surah/{surah_no}?from={no_ayat}&to={no_ayat}",
            })
        time.sleep(0.3)

    out_file.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Berhasil menyimpan {len(records)} ayat Tafsir Kemenag RI ke {out_file}")


def main():
    download_safinatun_najah()
    fetch_fathul_qarib_chapters(max_chapters=75)
    fetch_tafsir_kemenag()


if __name__ == "__main__":
    main()
