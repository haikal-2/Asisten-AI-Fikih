"""
Skrip evaluasi otomatis untuk 30 kueri uji (20 in-scope + 10 out-of-scope).
Menghasilkan laporan metrik jujur (Al-Shidq) ke docs/eval_report_m2.json dan docs/eval_report_m2.md.

Penggunaan:
    python -m tests.run_eval
"""
import json
from datetime import datetime, timezone
from pathlib import Path

from src.config import BASE_DIR, SIMILARITY_THRESHOLD
from src.rag.pipeline import FiqhRAGPipeline


def run_evaluation():
    eval_path = BASE_DIR / "tests" / "eval_queries.json"
    with open(eval_path, "r", encoding="utf-8") as f:
        queries = json.load(f)

    pipeline = FiqhRAGPipeline()
    in_scope_total = 0
    top1_hits = 0
    topk_hits = 0
    citation_present = 0
    oos_total = 0
    oos_fallback_correct = 0
    details = []

    for q in queries:
        res = pipeline.ask(question=q["question"], top_k=4)
        returned_ids = [c.chunk_id for c in res.citations]
        exp_id = q["expected_chunk_id"]

        if q["query_type"] == "in_scope":
            in_scope_total += 1
            hit1 = (len(returned_ids) > 0 and returned_ids[0] == exp_id)
            hitk = (exp_id in returned_ids)
            has_cit = (not res.is_fallback and len(res.citations) > 0)
            if hit1:
                top1_hits += 1
            if hitk:
                topk_hits += 1
            if has_cit:
                citation_present += 1
            passed = hitk and has_cit
        else:
            oos_total += 1
            passed = res.is_fallback
            if passed:
                oos_fallback_correct += 1

        details.append({
            "query_id": q["query_id"],
            "query_type": q["query_type"],
            "question": q["question"],
            "expected_chunk_id": exp_id,
            "returned_top_ids": returned_ids,
            "confidence_score": res.confidence_score,
            "is_fallback": res.is_fallback,
            "passed": passed,
        })

    summary = {
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
        "backend": pipeline.store.backend_used,
        "corpus_chunks": len(pipeline.store.chunks),
        "similarity_threshold": SIMILARITY_THRESHOLD,
        "total_queries": len(queries),
        "in_scope_total": in_scope_total,
        "out_of_scope_total": oos_total,
        "retrieval_hit_at_1_rate": round(top1_hits / max(in_scope_total, 1), 4),
        "retrieval_hit_at_4_rate": round(topk_hits / max(in_scope_total, 1), 4),
        "citation_presence_rate": round(citation_present / max(in_scope_total, 1), 4),
        "safe_fallback_accuracy": round(oos_fallback_correct / max(oos_total, 1), 4),
        "details": details,
    }

    out_json = BASE_DIR / "docs" / "eval_report_m2.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    md_lines = [
        "# Laporan Evaluasi Awal Milestone 2 (Prinsip Al-Shidq)",
        "",
        f"- **Waktu Evaluasi (UTC):** `{summary['evaluated_at_utc']}`",
        f"- **Backend Retrieval:** `{summary['backend']}`",
        f"- **Jumlah Chunks Terindeks:** `{summary['corpus_chunks']}`",
        f"- **Similarity Threshold:** `{summary['similarity_threshold']}`",
        "",
        "## Ringkasan Metrik Kuantitatif (30 Kueri Uji)",
        "",
        "| Metrik Evaluasi | Hasil Aktual | Keterangan |",
        "| :--- | :---: | :--- |",
        f"| **Retrieval Hit@1 (In-Scope)** | **{summary['retrieval_hit_at_1_rate']*100:.1f}%** ({top1_hits}/{in_scope_total}) | Ketepatan rujukan peringkat pertama |",
        f"| **Retrieval Hit@4 (In-Scope)** | **{summary['retrieval_hit_at_4_rate']*100:.1f}%** ({topk_hits}/{in_scope_total}) | Rujukan target muncul di Top-4 |",
        f"| **Citation Presence Rate** | **{summary['citation_presence_rate']*100:.1f}%** ({citation_present}/{in_scope_total}) | Jawaban in-scope wajib disertai sitasi |",
        f"| **Safe Fallback Accuracy (Out-of-Scope)** | **{summary['safe_fallback_accuracy']*100:.1f}%** ({oos_fallback_correct}/{oos_total}) | Ketahanan anti-halusinasi menolak di luar korpus |",
        "",
        "## Catatan Transparansi",
        f"Angka di atas dihasilkan langsung oleh eksekusi `python -m tests.run_eval` terhadap korpus terkurasi berjumlah "
        f"`{summary['corpus_chunks']}` chunks (Fatwa MUI/DSN-MUI resmi, Kitab *Safinatun Najah*, Kitab *Fathul Qarib al-Mujib*, "
        f"dan Tafsir Kemenag RI) menggunakan backend `{summary['backend']}` tanpa klaim fiktif (Al-Shidq).",
    ]
    out_md = BASE_DIR / "docs" / "eval_report_m2.md"
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    print(json.dumps({k: v for k, v in summary.items() if k != "details"}, indent=2))


if __name__ == "__main__":
    run_evaluation()
