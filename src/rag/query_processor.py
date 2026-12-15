"""
Query understanding, automatic fiqh query expansion, and conversational context resolution.
"""
import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from src.config import GEMINI_API_KEY, GEMINI_MODEL

SPECIFIC_SOURCE_PATTERNS = (
    "safinatun najah",
    "safinah",
    "kasyifah",
    "fathul qarib",
    "fathul qorib",
    "fatwa mui",
    "dsn-mui",
    "dsn mui",
    "ijtima ulama",
    "tafsir kemenag",
    "qs.",
    "surah",
    "no.",
    "nomor",
)

# Guard against expanding obviously non-fiqh/fictional queries that happen to share one word.
OUT_OF_DOMAIN_MARKERS = (
    "avatar",
    "metaverse",
    "mars",
    "planet",
    "astronot",
    "bionik",
    "kloning",
    "virtual",
    "di bulan",
    "nvidia",
    "ubuntu",
    "linux",
    "fifa",
    "piala dunia",
    "rendang",
    "asam sulfat",
    "catur",
    "sicilian",
    "whoosh",
    "kereta cepat",
    "pajak kendaraan",
)

FOLLOWUP_TRIGGERS = (
    "kalau",
    "jika",
    "bagaimana jika",
    "gimana kalau",
    "lalu",
    "terus",
    "nah",
    "sedangkan",
    "apakah itu",
    "apakah hal itu",
    "bagaimana dengannya",
    "syaratnya",
    "rukunnya",
    "dalilnya",
    "hukumnya bagaimana",
    "ditinggalkan",
    "batalnya",
    "pembatalnya",
    "contohnya",
)

# Maps everyday Indonesian/transliterated terms to canonical fiqh vocabulary present in the corpus.
FIQH_EXPANSION_MAP: List[Tuple[Tuple[str, ...], str]] = [
    (
        ("sholat", "shalat", "salat", "sembahyang"),
        "shalat sholat salat fardhu wajib mendirikan shalat rukun syarat sah kewajiban",
    ),
    (
        ("wudhu", "wudu", "berwudhu", "berwudu"),
        "wudhu fardhu rukun syarat batal wudhu thaharah bersuci",
    ),
    (
        ("tayamum", "tayammum", "bertayamum"),
        "tayamum debu suci syarat sebab fardhu tayamum",
    ),
    (
        ("mandi wajib", "junub", "janabat", "hadas besar", "hadats besar"),
        "mandi wajib janabat fardhu mandi hadas besar haid nifas",
    ),
    (
        ("najis", "thaharah", "bersuci", "istinja", "istinjak"),
        "najis mugholadzoh mukhofafah mutawasitoh thaharah bersuci air suci",
    ),
    (
        ("puasa", "shaum", "ramadhan", "ramadan"),
        "puasa ramadhan wajib rukun syarat pembatal puasa imsak",
    ),
    (
        ("zakat", "infaq", "sedekah"),
        "zakat penghasilan fitrah mal nisab kadar asnaf mustahik",
    ),
    (
        ("haji", "umrah", "umroh"),
        "haji umrah wajib istitha'ah mampu rukun syarat pendaftaran haji",
    ),
    (
        ("jual beli online", "belanja online", "e-commerce", "marketplace", "transaksi digital", "pembayaran digital"),
        "jual beli akad salam pesanan spesifikasi barang gharar uang elektronik syariah wadi'ah qardh murabahah",
    ),
    (
        ("jual beli", "berdagang", "dagang", "bisnis", "transaksi"),
        "jual beli al-bai buyu syarat rukun khiyar akad salam gharar riba halal",
    ),
    (
        ("bunga bank", "bank konvensional", "riba", "rentenir"),
        "bunga bank konvensional riba nasi'ah haram fatwa mui",
    ),
    (
        ("pinjol", "pinjaman online", "utang", "hutang", "pinjaman"),
        "pinjaman online riba al-qardh utang piutang gadai rahn",
    ),
    (
        ("kripto", "crypto", "cryptocurrency", "bitcoin"),
        "cryptocurrency mata uang aset digital gharar dharar ijtima ulama mui",
    ),
    (
        ("gadai", "rahn", "pegadaian"),
        "rahn gadai barang jaminan hutang zakat barang digadaikan",
    ),
    (
        ("sewa", "kontrak", "ijarah", "upah"),
        "ijarah sewa menyewa hak guna manfaat ujrah upah",
    ),
    (
        ("bagi hasil", "mudharabah", "musyarakah", "investasi syariah", "kerjasama usaha"),
        "mudharabah qiradh musyarakah syirkah nisbah keuntungan modal kerjasama",
    ),
    (
        ("medsos", "media sosial", "hoaks", "hoax", "gosip", "ghibah", "fitnah"),
        "media sosial muamalah ghibah fitnah namimah hoaks tabayyun",
    ),
    (
        ("halal", "haram", "makanan", "minuman", "vaksin", "alkohol", "etanol"),
        "halal haram sertifikasi makanan minuman obat vaksin alkohol etanol",
    ),
    (
        ("kurban", "qurban", "sembelih"),
        "kurban qurban penyembelihan hewan idul adha",
    ),
    (
        ("jumat", "jum'at", "khatib"),
        "shalat jumat musafir khatib khutbah rukhshah",
    ),
]


@dataclass
class ProcessedQuery:
    original_query: str
    contextual_query: str
    expanded_query: str
    is_specific_source: bool
    is_followup: bool
    has_fiqh_expansion: bool


def _has_specific_source(text: str) -> bool:
    low = text.lower()
    return any(pat in low for pat in SPECIFIC_SOURCE_PATTERNS)


def _is_out_of_domain(text: str) -> bool:
    low = text.lower()
    return any(marker in low for marker in OUT_OF_DOMAIN_MARKERS)


def _is_followup_question(question: str, chat_history: Optional[List[Dict]]) -> bool:
    if not chat_history:
        return False
    low = question.lower().strip()
    words = re.findall(r"[a-zA-Z0-9']+", low)
    if len(words) <= 9 and any(trig in low for trig in FOLLOWUP_TRIGGERS):
        return True
    # Pronouns referencing previous topic without naming a new fiqh subject.
    pronoun_refs = ("itu", "tersebut", "hal ini", "hukumnya", "syaratnya", "rukunnya", "batalnya")
    if len(words) <= 8 and any(p in low for p in pronoun_refs):
        return True
    return False


def _extract_last_user_question(chat_history: Optional[List[Dict]]) -> str:
    if not chat_history:
        return ""
    for msg in reversed(chat_history):
        if isinstance(msg, dict) and msg.get("role") == "user" and msg.get("content"):
            return str(msg["content"]).strip()
        if isinstance(msg, dict) and msg.get("question"):
            return str(msg["question"]).strip()
    return ""


def _optional_llm_rewrite(question: str, prev_question: str) -> Optional[str]:
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
        return None
    try:
        from google import genai  # type: ignore

        prompt = (
            "Tulis ulang pertanyaan lanjutan fikih berikut menjadi satu pertanyaan mandiri yang singkat dan jelas "
            "dalam bahasa Indonesia berdasarkan pertanyaan sebelumnya. Jangan menjawab pertanyaannya.\n"
            f"Pertanyaan sebelumnya: {prev_question}\n"
            f"Pertanyaan lanjutan: {question}\n"
            "Pertanyaan mandiri:"
        )
        client = genai.Client(api_key=GEMINI_API_KEY)
        resp = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        if resp and resp.text:
            cleaned = resp.text.strip().splitlines()[0].strip(' "\'')
            if len(cleaned) >= 6:
                return cleaned
    except Exception:
        return None
    return None


def process_query(
    question: str,
    chat_history: Optional[List[Dict]] = None,
) -> ProcessedQuery:
    """Resolve follow-up context and expand general fiqh terms without distorting specific or OOS queries."""
    original = re.sub(r"\s+", " ", question).strip()
    is_followup = _is_followup_question(original, chat_history)
    contextual = original

    if is_followup:
        prev_q = _extract_last_user_question(chat_history)
        if prev_q:
            rewritten = _optional_llm_rewrite(original, prev_q)
            contextual = rewritten if rewritten else f"{prev_q} {original}"

    is_specific = _has_specific_source(contextual)
    if _is_out_of_domain(contextual):
        return ProcessedQuery(
            original_query=original,
            contextual_query=contextual,
            expanded_query=contextual,
            is_specific_source=is_specific,
            is_followup=is_followup,
            has_fiqh_expansion=False,
        )

    low = contextual.lower()
    extra_terms: List[str] = []
    for triggers, expansion in FIQH_EXPANSION_MAP:
        if any(t in low for t in triggers):
            extra_terms.append(expansion)
            if len(extra_terms) >= 2:
                break

    # Always bridge modern colloquial phrases even when a specific source (e.g. DSN-MUI) is named.
    modern_bridges = (
        (("transaksi digital", "uang digital", "pembayaran digital", "e-wallet", "dompet digital"), "uang elektronik syariah alat pembayaran akad wadi'ah qardh wakalah bil ujrah"),
        (("jual beli online", "belanja online", "e-commerce", "marketplace"), "jual beli akad salam pesanan spesifikasi barang gharar uang elektronik syariah"),
        (("pinjol",), "pinjaman online riba"),
        (("kripto", "crypto"), "cryptocurrency mata uang aset digital"),
    )
    bridge_terms: List[str] = []
    for triggers, expansion in modern_bridges:
        if any(t in low for t in triggers):
            bridge_terms.append(expansion)

    if extra_terms and not is_specific:
        expanded = f"{contextual} {' '.join(extra_terms)}"
        return ProcessedQuery(
            original_query=original,
            contextual_query=contextual,
            expanded_query=expanded,
            is_specific_source=False,
            is_followup=is_followup,
            has_fiqh_expansion=True,
        )

    # Even for specific queries, normalize spelling & modern colloquial phrases so BM25 finds all variants.
    spelling_bridge = list(bridge_terms)
    if any(w in low for w in ("sholat", "shalat", "salat")):
        spelling_bridge.append("shalat sholat salat")
    if "wudu" in low and "wudhu" not in low:
        spelling_bridge.append("wudhu")
    if "fathul qorib" in low:
        spelling_bridge.append("fathul qarib")

    expanded = f"{contextual} {' '.join(spelling_bridge)}".strip() if spelling_bridge else contextual
    return ProcessedQuery(
        original_query=original,
        contextual_query=contextual,
        expanded_query=expanded,
        is_specific_source=is_specific,
        is_followup=is_followup,
        has_fiqh_expansion=bool(spelling_bridge),
    )
