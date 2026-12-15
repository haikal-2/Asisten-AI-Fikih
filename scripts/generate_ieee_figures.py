"""
Generate publication-grade 300 DPI figures for the IEEE Scientific Report (docs/figures/):
1. fig1_architecture_v2.png      — 3-Tier Agentic Hybrid RAG & Vercel Multi-Service Architecture
2. fig2_corpus_distribution.png  — Actual corpus distribution by source_type & topic_category (521 chunks)
3. fig3_eval_metrics.png         — Actual 35-query Milestone 3 evaluation metrics (from docs/eval_report_final.json)

Usage:
    python scripts/generate_ieee_figures.py
"""
import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BASE_DIR = Path(__file__).resolve().parent.parent
FIG_DIR = BASE_DIR / "docs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "axes.edgecolor": "#334155",
    "axes.linewidth": 0.9,
    "figure.dpi": 300,
    "savefig.dpi": 300,
})


def generate_fig1_architecture():
    fig, ax = plt.subplots(figsize=(11.2, 5.8))
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 5.8)
    ax.axis("off")

    ax.text(
        5.60, 5.52,
        "Arsitektur Sistem Asisten AI Fikih Terbimbing (3-Tier Agentic Hybrid RAG & Tabayyun)",
        ha="center", va="center", fontsize=12.5, fontweight="bold", color="#0F172A",
    )

    def box(x, y, w, h, title, body, fc, ec, title_color="#0F172A", body_color="#334155", fs_t=8.8, fs_b=7.4):
        rect = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.06,rounding_size=0.14",
            facecolor=fc, edgecolor=ec, linewidth=1.4, zorder=3,
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.18, title, ha="center", va="top", fontsize=fs_t, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w / 2, y + h - 0.45, body, ha="center", va="top", fontsize=fs_b, color=body_color, linespacing=1.32, zorder=4)

    def arrow(x1, y1, x2, y2, label="", lx=None, ly=None, color="#1E3A5F"):
        arr = FancyArrowPatch(
            (x1, y1), (x2, y2),
            arrowstyle="-|>,head_length=6.5,head_width=4.0",
            linewidth=1.4, color=color, zorder=5,
        )
        ax.add_patch(arr)
        if label:
            tx = lx if lx is not None else (x1 + x2) / 2
            ty = ly if ly is not None else (y1 + y2) / 2
            ax.text(
                tx, ty, label, ha="center", va="center", fontsize=7.2,
                color="#0F172A", fontweight="bold", zorder=6,
                bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="#CBD5E1", linewidth=0.6),
            )

    # Row 1 (Main Pipeline: y=3.35..5.10)
    box(
        0.25, 3.15, 2.20, 1.95,
        "1. Client UI (React + Vite)",
        "• FikihEmblem & Disclaimer\n"
        "• SSE Token Streaming\n"
        "• Kartu Khulashah & Arab RTL\n"
        "• Tab Mazhab (Khilafiyah)\n"
        "• Tabayyun Drawer (<mark>)\n"
        "• localStorage Session Sync",
        fc="#EFF6FF", ec="#1D4ED8", title_color="#1E3A8A",
    )
    box(
        3.05, 3.35, 2.25, 1.75,
        "2. Security & Query Analyzer",
        "• Pre-LLM Prompt Injection Guard\n"
        "  (Hifz al-Din Deterministic Filter)\n"
        "• Multi-Turn Coreference Rewrite\n"
        "• Ekspansi Istilah Arab–Indonesia",
        fc="#FEF3C7", ec="#B45309", title_color="#78350F",
    )
    box(
        5.90, 3.35, 2.25, 1.75,
        "3. Multi-Query Hybrid RAG",
        "• Dense: ChromaDB + E5-Small\n"
        "  (Cloud: NumPy TF-IDF Vector)\n"
        "• Sparse: BM25 Lexical Index\n"
        "• Reciprocal Rank Fusion (k=60)",
        fc="#ECFDF5", ec="#047857", title_color="#065F46",
    )
    box(
        8.75, 3.35, 2.20, 1.75,
        "4. 3-Tier Synthesis (LLM)",
        "• Tier 1: Corpus Grounded [1..k]\n"
        "• Tier 2: Hybrid + Kaidah Dasar\n"
        "• Tier 3: Safe Fallback / Refusal\n"
        "• Gemini 3.5 Flash-Lite (SSE)",
        fc="#F3E8FF", ec="#7E22CE", title_color="#581C87",
    )

    # Row 2 (Infrastructure, Data, & Governance: y=0.70..2.45)
    box(
        0.25, 0.75, 2.20, 1.65,
        "Vercel Multi-Service Gateway",
        "• /api/*, /health, /docs -> backend\n"
        "• /(.*) -> frontend (Vite SPA)\n"
        "• 1 Domain Terpadu HTTPS\n"
        "  asisten-ai-fikih.vercel.app",
        fc="#F8FAFC", ec="#334155", title_color="#0F172A",
    )
    box(
        3.05, 0.75, 2.25, 1.75,
        "Persistensi & Audit HITL",
        "• SQLite WAL (sessions.db)\n"
        "  chat_sessions & chat_messages\n"
        "• Lapor Dalil (dalil_reports)\n"
        "• Panel Ulama (/admin/hitl)\n"
        "  Verify / Flag + Catatan Audit",
        fc="#FFF1F2", ec="#BE123C", title_color="#881337",
    )
    box(
        5.90, 0.75, 2.25, 1.75,
        "Korpus Fikih Terkurasi (521)",
        "• Fatwa MUI (230 chunks)\n"
        "• Kitab Kuning: Safinatun Najah\n"
        "  & Fathul Qarib (229 chunks)\n"
        "• Tafsir Kemenag RI (56 chunks)\n"
        "• Fatwa DSN-MUI (6 chunks)",
        fc="#F1F5F9", ec="#475569", title_color="#0F172A",
    )
    box(
        8.75, 0.75, 2.20, 1.75,
        "Structured Metadata & QA",
        "• Khulashah Verdict Card\n"
        "• Dalil Arab RTL (Al-Shidq)\n"
        "• Tab Perbandingan Mazhab\n"
        "• Citation Highlights (<mark>)\n"
        "• Follow-up Suggestions",
        fc="#ECFEFF", ec="#0E7490", title_color="#155E75",
    )

    # Clean Horizontal Arrows (Row 1)
    arrow(2.51, 4.22, 2.99, 4.22, "POST SSE", lx=2.75, ly=4.50)
    arrow(5.36, 4.22, 5.84, 4.22, "Queries", lx=5.60, ly=4.50)
    arrow(8.21, 4.22, 8.69, 4.22, "Top-K", lx=8.45, ly=4.50)

    # Clean Vertical Arrows (Row 1 <-> Row 2)
    arrow(1.35, 2.46, 1.35, 3.09, "Rewrite", lx=1.35, ly=2.78)
    arrow(4.18, 2.56, 4.18, 3.29, "History", lx=4.18, ly=2.92)
    arrow(7.02, 2.56, 7.02, 3.29, "Index", lx=7.02, ly=2.92)
    arrow(9.85, 3.29, 9.85, 2.56, "JSON", lx=9.85, ly=2.92)

    # Clean bottom elbow bus: Structured Metadata -> Persistensi & Audit HITL (runs below boxes at y=0.30)
    ax.plot([9.85, 9.85, 4.18], [0.69, 0.28, 0.28], color="#1E3A5F", linewidth=1.4, zorder=4)
    arrow(4.18, 0.28, 4.18, 0.69, "", color="#1E3A5F")
    ax.text(
        7.02, 0.28, "Persist Jawaban, Sitasi, & Metadata ke SQLite + HITL Queue",
        ha="center", va="center", fontsize=7.2, color="#0F172A", fontweight="bold", zorder=6,
        bbox=dict(boxstyle="round,pad=0.20", facecolor="white", edgecolor="#CBD5E1", linewidth=0.6),
    )

    out_path = FIG_DIR / "fig1_architecture_v2.png"
    plt.tight_layout(pad=0.3)
    plt.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[OK] Generated {out_path}")


def generate_fig2_corpus_distribution():
    corpus_path = BASE_DIR / "data" / "processed" / "corpus_fikih.json"
    with open(corpus_path, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    src_counts = Counter(c["source_type"] for c in chunks)
    topic_counts = Counter(c["topic_category"] for c in chunks)

    src_map = [
        ("fatwa_mui", "Fatwa MUI"),
        ("kitab_kuning", "Kitab Kuning\n(Safinah & Fathul Qarib)"),
        ("tafsir", "Tafsir\nKemenag RI"),
        ("dsn_mui", "Fatwa\nDSN-MUI"),
    ]
    src_labels = [lbl for _, lbl in src_map]
    src_vals = [src_counts.get(k, 0) for k, _ in src_map]

    topic_map = [
        ("ibadah", "Ibadah"),
        ("etika", "Etika & Akhlak"),
        ("muamalah", "Muamalah"),
    ]
    topic_labels = [lbl for _, lbl in topic_map]
    topic_vals = [topic_counts.get(k, 0) for k, _ in topic_map]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.2))
    fig.suptitle(f"Distribusi Korpus Fikih Terkurasi (Total: {len(chunks)} Chunks Tervalidasi)", fontsize=12, fontweight="bold", y=0.98)

    colors1 = ["#1D4ED8", "#047857", "#0E7490", "#B45309"]
    bars1 = ax1.bar(src_labels, src_vals, color=colors1, width=0.58, edgecolor="#0F172A", linewidth=0.7)
    ax1.set_title("(a) Berdasarkan Kategori Sumber Otoritatif", fontsize=10, fontweight="bold", pad=10)
    ax1.set_ylabel("Jumlah Chunks", fontsize=9.5)
    ax1.set_ylim(0, max(src_vals) * 1.18)
    ax1.grid(axis="y", linestyle="--", alpha=0.45)
    ax1.set_axisbelow(True)
    ax1.tick_params(axis="x", labelsize=8.5)
    for b, v in zip(bars1, src_vals):
        pct = v / len(chunks) * 100
        ax1.text(b.get_x() + b.get_width() / 2, v + 5, f"{v}\n({pct:.1f}%)", ha="center", va="bottom", fontsize=8.3, fontweight="bold")

    colors2 = ["#2563EB", "#7C3AED", "#D97706"]
    bars2 = ax2.bar(topic_labels, topic_vals, color=colors2, width=0.50, edgecolor="#0F172A", linewidth=0.7)
    ax2.set_title("(b) Berdasarkan Domain Topik Fikih", fontsize=10, fontweight="bold", pad=10)
    ax2.set_ylabel("Jumlah Chunks", fontsize=9.5)
    ax2.set_ylim(0, max(topic_vals) * 1.18)
    ax2.grid(axis="y", linestyle="--", alpha=0.45)
    ax2.set_axisbelow(True)
    ax2.tick_params(axis="x", labelsize=9.0)
    for b, v in zip(bars2, topic_vals):
        pct = v / len(chunks) * 100
        ax2.text(b.get_x() + b.get_width() / 2, v + 7, f"{v}\n({pct:.1f}%)", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    out_path = FIG_DIR / "fig2_corpus_distribution.png"
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[OK] Generated {out_path}")


def generate_fig3_eval_metrics():
    report_path = BASE_DIR / "docs" / "eval_report_final.json"
    if not report_path.exists():
        print(f"[SKIP] {report_path} not yet created.")
        return

    with open(report_path, "r", encoding="utf-8") as f:
        rep = json.load(f)

    m = rep["metrics"]
    labels = [
        "Retrieval\nHit@1",
        "Retrieval\nHit@4",
        "MRR\n(x100)",
        "Citation\nGrounding",
        "Multi-Turn\nContext",
        "Safe Fallback\n(OOS)",
        "Anti-Prompt\nInjection",
    ]
    values = [
        m["retrieval_hit_at_1_rate"] * 100,
        m["retrieval_hit_at_4_rate"] * 100,
        m["mrr"] * 100,
        m["citation_grounding_rate"] * 100,
        m["multi_turn_context_accuracy"] * 100,
        m["out_of_scope_fallback_accuracy"] * 100,
        m["anti_injection_accuracy"] * 100,
    ]
    palette = ["#1D4ED8", "#2563EB", "#0284C7", "#047857", "#7C3AED", "#D97706", "#BE123C"]

    fig, ax = plt.subplots(figsize=(10.2, 4.5))
    bars = ax.bar(labels, values, color=palette, width=0.56, edgecolor="#0F172A", linewidth=0.75)
    ax.set_title(
        f"Hasil Evaluasi Kuantitatif Final — {rep['total_queries']} Kueri Nyata (Seed={rep['seed']}, {rep['backend']})",
        fontsize=11.5, fontweight="bold", pad=14,
    )
    ax.set_ylabel("Skor Aktual (%)", fontsize=10)
    ax.set_ylim(0, 115)
    ax.axhline(90, color="#64748B", linestyle=":", linewidth=1.0, label="Target Sangat Memuaskan (90%)")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=8.8)

    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v + 2.2, f"{v:.1f}%", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="#0F172A")

    ax.text(
        0.99, 0.04,
        f"TTFT Latency — P50: {m['ttft_p50_sec']:.2f}s | P95: {m['ttft_p95_sec']:.2f}s | Model: {rep['llm_model']}",
        transform=ax.transAxes, ha="right", va="bottom",
        fontsize=8.2, color="#334155",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F8FAFC", edgecolor="#CBD5E1"),
    )
    ax.legend(loc="lower left", fontsize=8.5, frameon=True)

    out_path = FIG_DIR / "fig3_eval_metrics.png"
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[OK] Generated {out_path}")


if __name__ == "__main__":
    generate_fig1_architecture()
    generate_fig2_corpus_distribution()
    generate_fig3_eval_metrics()
