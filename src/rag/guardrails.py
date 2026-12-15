"""
Anti-hallucination guardrails, Safe Fallback, source citation tracking, and grounded answer synthesis.
"""
import re
from typing import Dict, List, Optional, Tuple

from src.config import GEMINI_API_KEY, GEMINI_MODEL, SAFE_FALLBACK_MESSAGE, SIMILARITY_THRESHOLD
from src.schemas import CitationItem, CorpusChunk

SOURCE_LABELS: Dict[str, str] = {
    "fatwa_mui": "Fatwa MUI",
    "dsn_mui": "Fatwa DSN-MUI",
    "kitab_kuning": "Kitab Kuning",
    "tafsir": "Tafsir Kemenag RI",
}

SYSTEM_GUARDRAIL_PROMPT = (
    "Anda adalah Asisten AI Fikih Terbimbing (wasilah pencarian rujukan, bukan mufti independen).\n"
    "ATURAN WAJIB (Hifz al-Din, Hifz al-Aql, & Al-Shidq):\n"
    "1. Tangani pertanyaan umum tanpa 'menurut siapa' secara langsung dan cerdas: jangan meminta ulang pengguna "
    "menyebutkan mazhab atau kitab terlebih dahulu apabila rujukan relevan tersedia pada KONTEKS OTORITATIF.\n"
    "2. Jawab HANYA berdasarkan potongan KONTEKS OTORITATIF di bawah. DILARANG KERAS mengarang nomor fatwa, "
    "nama kitab, ayat Al-Qur'an, hadis, atau ketentuan hukum yang tidak tercantum di dalam konteks.\n"
    "3. Gunakan struktur jawaban wajib berikut:\n"
    "   - **Inti Hukum / Jawaban Singkat:** 1-2 kalimat lugas yang langsung menjawab pertanyaan pengguna.\n"
    "   - **Penjelasan Berdasarkan Data Rujukan:** Uraikan rincian hukum secara jelas dengan menyebutkan "
    "sumbernya secara eksplisit (misal: Berdasarkan [Nama Kitab / Nomor Fatwa / Tafsir] [1]) serta "
    "bandingkan atau lengkapi lintas kategori sumber jika tersedia lebih dari satu kategori.\n"
    "   - **Ringkasan Rujukan (Tabayyun):** Daftar singkat sumber [1], [2], dst. yang cocok dengan Panel Sitasi.\n"
    "4. Cantumkan sitasi inline [1], [2], dst. pada setiap klaim hukum yang merujuk ke nomor konteks terkait.\n"
    "5. Jika konteks tidak memadai atau di luar cakupan korpus, sampaikan dengan jujur, sarankan kata kunci "
    "alternatif, dan anjurkan konsultasi kepada ulama atau Komisi Fatwa MUI.\n"
    "6. Gunakan bahasa Indonesia yang santun, jernih, akademis namun mudah dipahami masyarakat awam, dengan sikap wasathiyah."
)


def build_citations(retrieved: List[Tuple[CorpusChunk, float]]) -> List[CitationItem]:
    items: List[CitationItem] = []
    for chunk, score in retrieved:
        if score <= 0:
            continue
        items.append(
            CitationItem(
                chunk_id=chunk.chunk_id,
                source_type=chunk.source_type,
                title=chunk.title,
                reference_number=chunk.reference_number,
                author_or_issuer=chunk.author_or_issuer,
                year=chunk.year,
                topic_category=chunk.topic_category,
                source_url=chunk.source_url,
                excerpt=chunk.content_text,
                score=score,
            )
        )
    return items


def _first_sentences(text: str, max_chars: int = 240) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    if len(clean) <= max_chars:
        return clean
    parts = re.split(r"(?<=[.!?])\s+", clean)
    summary = ""
    for p in parts:
        if len(summary) + len(p) + 1 <= max_chars:
            summary = f"{summary} {p}".strip()
        else:
            break
    return summary if len(summary) >= 60 else clean[:max_chars].rstrip(" ,;:") + "..."


def _build_structured_extractive_answer(
    relevant: List[Tuple[CorpusChunk, float]],
) -> str:
    """Grounded structured synthesis used when no external LLM key is active."""
    primary = relevant[0][0]
    primary_label = SOURCE_LABELS.get(primary.source_type, primary.source_type)
    lead = _first_sentences(primary.content_text, max_chars=260)

    lines = [
        "### Inti Hukum",
        f"{lead} [{1}] *(Rujukan utama: {primary_label}, {primary.reference_number})*.",
        "",
        "### Penjelasan Berdasarkan Data Rujukan",
    ]

    for idx, (chunk, _) in enumerate(relevant, start=1):
        src_label = SOURCE_LABELS.get(chunk.source_type, chunk.source_type)
        excerpt = _first_sentences(chunk.content_text, max_chars=380)
        lines.append(
            f"- **Berdasarkan {src_label} ({chunk.title}, {chunk.reference_number}) [{idx}]:** {excerpt} [{idx}]"
        )

    lines.append("")
    lines.append("### Ringkasan Rujukan (Tabayyun)")
    for idx, (chunk, score) in enumerate(relevant, start=1):
        src_label = SOURCE_LABELS.get(chunk.source_type, chunk.source_type)
        lines.append(
            f"{idx}. **[{idx}]** {src_label}: *{chunk.title}* ({chunk.reference_number}, {chunk.author_or_issuer}, {chunk.year}) | Skor relevansi `{score:.3f}`"
        )

    lines.append("")
    lines.append(
        "*Catatan: Jawaban ini merupakan ringkasan pencarian korpus terkurasi (wasilah), bukan fatwa mandiri. "
        "Silakan periksa Panel Sitasi Sumber Asli untuk verifikasi teks lengkap (tabayyun).*"
    )
    return "\n".join(lines)


def _format_history_block(chat_history: Optional[List[Dict]]) -> str:
    if not chat_history:
        return ""
    recent = chat_history[-4:]
    rendered = []
    for item in recent:
        if "question" in item:
            rendered.append(f"Pengguna: {item['question']}")
            if item.get("answer"):
                rendered.append(f"Asisten: {_first_sentences(str(item['answer']), 200)}")
        elif item.get("role") and item.get("content"):
            role = "Pengguna" if item["role"] == "user" else "Asisten"
            rendered.append(f"{role}: {_first_sentences(str(item['content']), 200)}")
    if not rendered:
        return ""
    return "RIWAYAT PERCAKAPAN SEBELUMNYA:\n" + "\n".join(rendered) + "\n\n"


def generate_controlled_answer(
    question: str,
    retrieved: List[Tuple[CorpusChunk, float]],
    threshold: float = SIMILARITY_THRESHOLD,
    chat_history: Optional[List[Dict]] = None,
) -> Tuple[str, bool, float, List[CitationItem]]:
    """Return (answer_text, is_fallback, top_score, citations)."""
    if not retrieved:
        fallback = (
            f"{SAFE_FALLBACK_MESSAGE}\n\n"
            "Saran kata kunci yang tersedia di korpus: *fardhu wudhu, syarat sah shalat, puasa Ramadhan, "
            "zakat penghasilan, jual beli dan khiyar, akad salam, bunga bank, murabahah, mudharabah, uang elektronik syariah*."
        )
        return fallback, True, 0.0, []

    top_score = retrieved[0][1]
    if top_score < threshold:
        fallback = (
            f"{SAFE_FALLBACK_MESSAGE}\n\n"
            "Saran kata kunci yang tersedia di korpus: *fardhu wudhu, syarat sah shalat, puasa Ramadhan, "
            "zakat penghasilan, jual beli dan khiyar, akad salam, bunga bank, murabahah, mudharabah, uang elektronik syariah*."
        )
        return fallback, True, top_score, []

    relevant = [
        (c, s) for c, s in retrieved
        if s >= max(0.14, top_score * 0.55)
    ]
    citations = build_citations(relevant)

    if GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here":
        try:
            from google import genai  # type: ignore

            context_blocks = []
            for idx, (c, s) in enumerate(relevant, start=1):
                src_label = SOURCE_LABELS.get(c.source_type, c.source_type)
                context_blocks.append(
                    f"[{idx}] Kategori: {src_label} ({c.topic_category}) | Judul: {c.title} | "
                    f"Rujukan: {c.reference_number} | Penerbit/Pengarang: {c.author_or_issuer} ({c.year}) | "
                    f"Skor: {s:.3f}\n"
                    f"Teks Asli: {c.content_text}"
                )
            history_block = _format_history_block(chat_history)
            prompt = (
                f"{SYSTEM_GUARDRAIL_PROMPT}\n\n"
                f"{history_block}"
                f"KONTEKS OTORITATIF:\n" + "\n\n".join(context_blocks) + "\n\n"
                f"PERTANYAAN PENGGUNA: {question}\n"
                f"JAWABAN TERBIMBING (dengan sitasi inline [1], [2], ...):"
            )
            client = genai.Client(api_key=GEMINI_API_KEY)
            resp = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
            if resp and resp.text:
                return resp.text.strip(), False, top_score, citations
        except Exception:
            pass

    return _build_structured_extractive_answer(relevant), False, top_score, citations
