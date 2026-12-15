"""
Scraper resmi untuk mengumpulkan katalog dan dokumen PDF Fatwa MUI (mui.or.id/info-fatwa)
serta Fatwa DSN-MUI (dsnmui.or.id/kategori/fatwa/) ke data/raw/fatwa_mui/.

Penggunaan:
    python -m src.ingestion.scraper_mui --limit 60
"""
import argparse
import html as html_lib
import json
import re
import time
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from src.config import RAW_DIR

HEADERS = {
    "User-Agent": "Asisten-AI-Fikih-UIN-SGD-Kelompok10/1.0 (Academic Research; Non-Commercial)"
}

IBADAH_KEYWORDS = (
    "shalat", "salat", "sholat", "wudhu", "zakat", "puasa", "ramadhan", "haji",
    "umrah", "qurban", "kurban", "jenazah", "masjid", "khatib", "jumat", "idul",
    "mushaf", "alquran", "al-quran", "thaharah", "haid", "imam", "wakaf", "doa",
)
ETIKA_KEYWORDS = (
    "medsos", "media sosial", "etika", "akhlak", "keluarga", "nikah", "pernikahan",
    "vaksin", "obat", "halal", "haram", "lingkungan", "bencana", "wanita", "ham",
    "budaya", "kesehatan", "makanan", "minuman", "produk",
)


def infer_topic(text: str, default: str = "muamalah") -> str:
    low = text.lower()
    if any(k in low for k in IBADAH_KEYWORDS):
        return "ibadah"
    if any(k in low for k in ETIKA_KEYWORDS):
        return "etika"
    return default


def extract_year(text: str, fallback_year: int = 2024) -> int:
    m = re.search(r"TAHUN\s+(19\d{2}|20\d{2})", text, flags=re.IGNORECASE)
    if m:
        return int(m.group(1))
    m2 = re.search(r"\b(199\d|20[0-2]\d)\b", text)
    if m2:
        return int(m2.group(1))
    return fallback_year


def slugify(text: str, max_len: int = 64) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return s[:max_len] or "fatwa"


def download_pdf(url: str, dest_path: Path, session: requests.Session) -> bool:
    if dest_path.exists() and dest_path.stat().st_size > 2048:
        with open(dest_path, "rb") as f:
            if f.read(4) == b"%PDF":
                return True
    try:
        # Konversi tautan Google Drive viewer menjadi tautan unduh langsung
        gd = re.search(r"drive\.google\.com/file/d/([a-zA-Z0-9_-]+)", url)
        dl_url = f"https://drive.google.com/uc?export=download&id={gd.group(1)}" if gd else url
        resp = session.get(dl_url, headers=HEADERS, timeout=30, allow_redirects=True)
        if resp.status_code != 200:
            return False
        content = resp.content
        if not content.startswith(b"%PDF"):
            # Coba tangani halaman konfirmasi Google Drive bila ada token confirm
            m_confirm = re.search(rb'name="confirm"\s+value="([^"]+)"', content)
            m_uuid = re.search(rb'name="uuid"\s+value="([^"]+)"', content)
            if gd and m_confirm:
                params = {"id": gd.group(1), "export": "download", "confirm": m_confirm.group(1).decode()}
                if m_uuid:
                    params["uuid"] = m_uuid.group(1).decode()
                resp = session.get("https://drive.usercontent.google.com/download", params=params, headers=HEADERS, timeout=30)
                content = resp.content
        if content.startswith(b"%PDF") and len(content) > 2048:
            dest_path.write_bytes(content)
            return True
    except Exception as exc:
        print(f"[WARN] Gagal mengunduh PDF {url}: {exc}")
    return False


def scrape_mui_info(limit: int = 35, pdf_dir: Optional[Path] = None, download: bool = True) -> List[Dict]:
    results: List[Dict] = []
    seen_urls = set()
    session = requests.Session()
    page = 1

    while len(results) < limit and page <= 8:
        url = f"https://mui.or.id/info-fatwa?page={page}"
        try:
            resp = session.get(url, headers=HEADERS, timeout=20)
            if resp.status_code != 200:
                break
            soup = BeautifulSoup(resp.text, "html.parser")
            articles = soup.select("article")
            if not articles:
                break
            found_on_page = 0
            for art in articles:
                a = art.select_one("h3 a")
                btn = art.select_one("button[data-pdf-url]")
                if not a or not btn:
                    continue
                title = re.sub(r"\s+", " ", a.get_text(strip=True))
                href = urljoin(url, a.get("href", ""))
                pdf_url = btn.get("data-pdf-url", "").strip()
                if not pdf_url or href in seen_urls:
                    continue
                seen_urls.add(href)
                found_on_page += 1

                desc_el = art.select_one("div.mb-4")
                desc = re.sub(r"\s+", " ", desc_el.get_text(strip=True)) if desc_el else title
                ref_match = re.search(
                    r"(FATWA\s+(?:MUI|MAJELIS\s+ULAMA\s+INDONESIA)\s+NOMOR\s+[^\n]+?TAHUN\s+\d{4})",
                    desc,
                    flags=re.IGNORECASE,
                )
                ref_num = ref_match.group(1).title() if ref_match else desc[:110]
                ref_num = ref_num.replace("Mui", "MUI")
                year = extract_year(desc, fallback_year=2023)

                local_pdf = ""
                if download and pdf_dir is not None:
                    fname = f"mui_{year}_{slugify(title, 48)}.pdf"
                    dest = pdf_dir / fname
                    if download_pdf(pdf_url, dest, session):
                        local_pdf = str(dest.relative_to(RAW_DIR.parent.parent)).replace("\\", "/")
                    else:
                        continue

                results.append({
                    "source_type": "fatwa_mui",
                    "title": title.title() if title.isupper() else title,
                    "reference_number": ref_num,
                    "source_url": href,
                    "pdf_url": pdf_url,
                    "local_pdf": local_pdf,
                    "author_or_issuer": "Komisi Fatwa Majelis Ulama Indonesia",
                    "year": year,
                    "topic_category": infer_topic(f"{title} {desc}", default="ibadah"),
                })
                if len(results) >= limit:
                    break
            if found_on_page == 0:
                break
            page += 1
            time.sleep(0.4)
        except Exception as exc:
            print(f"[WARN] Gagal mengambil {url}: {exc}")
            break
    return results


def scrape_dsnmui_catalog(limit: int = 30, pdf_dir: Optional[Path] = None, download: bool = True) -> List[Dict]:
    results: List[Dict] = []
    session = requests.Session()
    seen_urls = set()

    # Ambil daftar resmi dari WordPress REST API DSN-MUI (kategori 12 = Fatwa)
    page = 1
    while len(results) < limit and page <= 6:
        api_url = f"https://dsnmui.or.id/wp-json/wp/v2/posts?categories=12&per_page=25&page={page}"
        try:
            resp = session.get(api_url, headers=HEADERS, timeout=20)
            if resp.status_code != 200:
                break
            posts = resp.json()
            if not posts:
                break
            for p in posts:
                raw_title = html_lib.unescape(re.sub(r"<[^>]+>", "", p.get("title", {}).get("rendered", ""))).strip()
                link = p.get("link", "").strip()
                if not raw_title or not link or link in seen_urls:
                    continue
                seen_urls.add(link)

                # Cari tautan PDF hanya di dalam konten utama artikel (hindari sidebar/banner)
                pdf_url = ""
                ref_num = ""
                try:
                    detail_resp = session.get(link, headers=HEADERS, timeout=20)
                    if detail_resp.status_code == 200:
                        dsoup = BeautifulSoup(detail_resp.text, "html.parser")
                        content_el = dsoup.select_one("article .entry-content, main article")
                        if content_el:
                            for a_tag in content_el.select("a[href]"):
                                h = (a_tag.get("href") or "").strip()
                                if "drive.google.com/file/d/" in h or h.lower().endswith(".pdf"):
                                    pdf_url = h
                                    break
                            no_match = re.search(r"(\d+/DSN-MUI/[IVXLCDM]+/\d{4})", content_el.get_text(" "), flags=re.IGNORECASE)
                            if no_match:
                                ref_num = f"Fatwa DSN-MUI No. {no_match.group(1)}"
                except Exception:
                    pass

                date_str = p.get("date", "2024")
                year = extract_year(ref_num or date_str, fallback_year=int(date_str[:4]) if date_str[:4].isdigit() else 2024)
                if not ref_num:
                    ref_num = f"Fatwa DSN-MUI ({year}) — {raw_title[:80]}"

                local_pdf = ""
                if download and pdf_dir is not None and pdf_url:
                    fname = f"dsnmui_{year}_{slugify(raw_title, 48)}.pdf"
                    dest = pdf_dir / fname
                    if download_pdf(pdf_url, dest, session):
                        local_pdf = str(dest.relative_to(RAW_DIR.parent.parent)).replace("\\", "/")

                results.append({
                    "source_type": "dsn_mui",
                    "title": f"Fatwa DSN-MUI tentang {raw_title}",
                    "reference_number": ref_num,
                    "source_url": link,
                    "pdf_url": pdf_url,
                    "local_pdf": local_pdf,
                    "author_or_issuer": "Dewan Syariah Nasional MUI (DSN-MUI)",
                    "year": year,
                    "topic_category": "muamalah",
                })
                if len(results) >= limit:
                    break
                time.sleep(0.15)
            page += 1
        except Exception as exc:
            print(f"[WARN] Gagal mengambil API DSN-MUI halaman {page}: {exc}")
            break
    return results


def main():
    parser = argparse.ArgumentParser(description="Scraper katalog & PDF resmi Fatwa MUI & DSN-MUI")
    parser.add_argument("--limit", type=int, default=60, help="Target jumlah fatwa ber-PDF (MUI) + katalog DSN-MUI")
    parser.add_argument("--no-download", action="store_true", help="Hanya simpan katalog tanpa unduh PDF")
    args = parser.parse_args()

    out_dir = RAW_DIR / "fatwa_mui"
    out_dir.mkdir(parents=True, exist_ok=True)

    mui_target = args.limit
    dsn_target = min(30, max(15, args.limit // 2))
    download = not args.no_download

    print(f"Mengambil Fatwa MUI (target {mui_target} PDF resmi) dari mui.or.id/info-fatwa ...")
    mui_items = scrape_mui_info(limit=mui_target, pdf_dir=out_dir, download=download)
    print(f"-> Terkumpul {len(mui_items)} dokumen PDF Fatwa MUI.")

    print(f"Mengambil katalog Fatwa DSN-MUI (target {dsn_target}) dari dsnmui.or.id ...")
    dsn_items = scrape_dsnmui_catalog(limit=dsn_target, pdf_dir=out_dir, download=download)
    print(f"-> Terkumpul {len(dsn_items)} entri katalog Fatwa DSN-MUI.")

    combined = mui_items + dsn_items
    out_file = out_dir / "scraped_fatwa_catalog.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(combined, f, ensure_ascii=False, indent=2)

    print(f"Berhasil menyimpan {len(combined)} entri katalog resmi ke {out_file}")


if __name__ == "__main__":
    main()
