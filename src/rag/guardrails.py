"""
Modul Guardrails Anti-Halusinasi, Safe Fallback, Source Citation Tracking, dan Generator LLM.
"""
from typing import List, Tuple

from src.config import GEMINI_API_KEY, GEMINI_MODEL, SAFE_FALLBACK_MESSAGE, SIMILARITY_THRESHOLD
from src.schemas import CitationItem, CorpusChunk


SYSTEM_GUARDRAIL_PROMPT = (
    "Anda adalah Asisten AI Fikih Terbimbing (bukan mufti independen). "
    "ATURAN WAJIB (Hifz al-Din & Hifz al-Aql):\n"
    "1. Jawab HANYA berdasarkan potongan KONTEKS OTORITATIF yang diberikan di bawah.\n"
    "2. DILARANG mengarang ayat Al-Qur'an, hadis, nomor fatwa, atau pendapat di luar konteks.\n"
    "3. Sertakan sitasi eksplisit [Nama Sumber, Nomor Rujukan] pada setiap poin hukum.\n"
    "4. Jika konteks tidak menjawab pertanyaan secara langsung, keluarkan pesan penolakan aman.\n"
    "5. Gunakan bahasa Indonesia akademis yang ringkas, jelas, dan sopan."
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


def generate_controlled_answer(
    question: str,
    retrieved: List[Tuple[CorpusChunk, float]],
    threshold: float = SIMILARITY_THRESHOLD,
) -> Tuple[str, bool, float, List[CitationItem]]:
    """
    Mengembalikan: (answer_text, is_fallback, top_score, citations)
    """
    if not retrieved:
        return SAFE_FALLBACK_MESSAGE, True, 0.0, []

    top_score = retrieved[0][1]
    if top_score < threshold:
        return SAFE_FALLBACK_MESSAGE, True, top_score, []

    # Ambil hanya chunk yang melewati minimal 55% dari skor terbaik & di atas 0.14
    relevant = [
        (c, s) for c, s in retrieved
        if s >= max(0.14, top_score * 0.55)
    ]
    citations = build_citations(relevant)

    # Jika GEMINI_API_KEY tersedia, panggil Gemini dengan strict prompt guardrails
    if GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here":
        try:
            from google import genai  # type: ignore

            context_blocks = []
            for idx, (c, s) in enumerate(relevant, start=1):
                context_blocks.append(
                    f"[{idx}] Sumber: {c.title} | Rujukan: {c.reference_number} | "
                    f"Penerbit/Pengarang: {c.author_or_issuer} ({c.year})\n"
                    f"Isi: {c.content_text}"
                )
            prompt = (
                f"{SYSTEM_GUARDRAIL_PROMPT}\n\n"
                f"KONTEKS OTORITATIF:\n" + "\n\n".join(context_blocks) + "\n\n"
                f"PERTANYAAN PENGGUNA: {question}\n"
                f"JAWABAN TERBIMBING (dengan sitasi):"
            )
            client = genai.Client(api_key=GEMINI_API_KEY)
            resp = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
            if resp and resp.text:
                return resp.text.strip(), False, top_score, citations
        except Exception:
            pass  # Jatuh dengan aman ke mode ekstraktif bebas halusinasi

    # Mode Ekstraktif Terkendali (100% grounded pada korpus, nol halusinasi)
    primary = relevant[0][0]
    lines = [
        f"Berdasarkan rujukan otoritatif yang ditemukan dalam korpus ({primary.reference_number} — {primary.title}):",
        f'"{primary.content_text}" [{primary.reference_number}]',
    ]
    if len(relevant) > 1:
        sec = relevant[1][0]
        lines.append(
            f"Rujukan pendukung terkait ({sec.reference_number} — {sec.title}): "
            f'"{sec.content_text}" [{sec.reference_number}]'
        )
    lines.append(
        "Catatan: Jawaban ini merupakan ringkasan pencarian korpus (wasilah), bukan fatwa mandiri. "
        "Silakan periksa panel sitasi untuk verifikasi teks asli (tabayyun)."
    )
    return "\n\n".join(lines), False, top_score, citations
