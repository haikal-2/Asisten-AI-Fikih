import os
import requests
import streamlit as st

API_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

# Gunakan session tanpa proxy sistem untuk koneksi lokal loopback ke backend FastAPI
_http = requests.Session()
if API_URL.startswith(("http://127.0.0.1", "http://localhost")):
    _http.trust_env = False

st.set_page_config(
    page_title="Asisten AI Fikih Terbimbing — Kelompok 10",
    page_icon="🕌",
    layout="wide",
)

st.title("🕌 Asisten AI Fikih Terbimbing (Model Fatwa Hibrida)")
st.caption(
    "Kelompok 10 — Teknik Informatika UIN Sunan Gunung Djati Bandung | "
    "Wasilah Pencarian Rujukan Berbasis RAG Hibrida, Tabayyun Sitasi, & Human-in-the-Loop"
)

# Sidebar
with st.sidebar:
    st.header("Pengaturan Pencarian")
    topic = st.selectbox("Filter Kategori Fikih", ["semua", "ibadah", "muamalah", "etika"])
    top_k = st.slider("Jumlah Rujukan (Top-K)", min_value=1, max_value=6, value=4)
    st.divider()
    st.subheader("Status Backend & Korpus")
    try:
        h = _http.get(f"{API_URL}/health", timeout=4).json()
        st.success(f"Backend Aktif ({h['corpus']['backend']})")
        st.metric("Total Chunks Terindeks", h["corpus"]["total_chunks"])
        st.json(h["corpus"]["by_source_type"])
    except Exception:
        st.error("Backend FastAPI belum aktif. Jalankan: uvicorn src.api.main:app --reload")

tab_chat, tab_hitl = st.tabs(["💬 Tanya Jawab & Panel Sitasi", "🛡️ Panel Audit Human-in-the-Loop (HITL)"])

with tab_chat:
    col_chat, col_cite = st.columns([3, 2], gap="large")

    if "history" not in st.session_state:
        st.session_state.history = []
    if "active_citations" not in st.session_state:
        st.session_state.active_citations = []

    with col_chat:
        st.subheader("Ruang Tanya Jawab Fikih")
        question = st.text_input(
            "Masukkan pertanyaan fikih (ibadah / muamalah):",
            placeholder="Contoh: Apa saja fardhu wudhu menurut Safinatun Najah?",
        )
        if st.button("Cari Rujukan", type="primary") and question.strip():
            try:
                res = _http.post(
                    f"{API_URL}/api/v1/ask",
                    json={"question": question.strip(), "topic_filter": topic, "top_k": top_k},
                    timeout=20,
                )
                res.raise_for_status()
                data = res.json()
                st.session_state.history.insert(0, data)
                st.session_state.active_citations = data.get("citations", [])
            except Exception as exc:
                st.error(f"Gagal memproses pertanyaan: {exc}")

        for item in st.session_state.history:
            with st.container(border=True):
                st.markdown(f"**Pertanyaan:** {item['question']}")
                if item["is_fallback"]:
                    st.warning(item["answer"])
                else:
                    st.markdown(item["answer"])
                c1, c2, c3 = st.columns(3)
                c1.caption(f"ID: `{item['interaction_id']}`")
                c2.caption(f"Skor Kemiripan: `{item['confidence_score']:.3f}`")
                c3.caption(f"Status HITL: `{item['verification_status']}`")
                st.info(item["syariah_notice"])

    with col_cite:
        st.subheader("📚 Panel Sitasi Sumber Asli (Tabayyun)")
        if not st.session_state.active_citations:
            st.caption("Belum ada sitasi yang ditampilkan. Ajukan pertanyaan untuk melihat teks sumber asli.")
        else:
            for idx, cit in enumerate(st.session_state.active_citations, start=1):
                with st.expander(f"[{idx}] {cit['title']} — {cit['reference_number']}", expanded=(idx == 1)):
                    st.markdown(f"**Jenis Sumber:** `{cit['source_type']}` | **Kategori:** `{cit['topic_category']}`")
                    st.markdown(f"**Penerbit / Pengarang:** {cit['author_or_issuer']} ({cit['year']})")
                    st.markdown(f"**Skor Hibrida:** `{cit['score']:.3f}`")
                    st.markdown(f"> {cit['excerpt']}")
                    st.markdown(f"[Buka Sumber Resmi]({cit['source_url']})")

with tab_hitl:
    st.subheader("Validasi Jawaban oleh Sharia Compliance Analyst / Ustaz Peninjau")
    reviewer = st.text_input("Nama Peninjau (Sharia Analyst)", value="Nazwa Kholifah")
    status_opt = st.selectbox("Filter Status Antrean", ["semua", "pending_hitl", "verified", "flagged"])

    try:
        params = {} if status_opt == "semua" else {"status": status_opt}
        queue = _http.get(f"{API_URL}/api/v1/hitl/queue", params=params, timeout=5).json()
        if not queue:
            st.info("Belum ada log interaksi pada filter ini.")
        for rec in queue[:20]:
            with st.container(border=True):
                st.markdown(f"**[{rec['verification_status'].upper()}]** `{rec['interaction_id']}` — Skor: `{rec['confidence_score']:.3f}`")
                st.markdown(f"**Q:** {rec['question']}")
                st.markdown(f"**A:** {rec['answer']}")
                notes = st.text_input("Catatan Koreksi / Audit", value=rec.get("reviewer_notes", ""), key=f"note_{rec['interaction_id']}")
                b1, b2 = st.columns(2)
                if b1.button("✅ Verifikasi (Approve)", key=f"ok_{rec['interaction_id']}"):
                    _http.post(
                        f"{API_URL}/api/v1/hitl/verify",
                        json={
                            "interaction_id": rec["interaction_id"],
                            "reviewer_name": reviewer,
                            "decision": "verified",
                            "notes": notes,
                        },
                        timeout=5,
                    )
                    st.success("Status diperbarui menjadi verified!")
                    st.rerun()
                if b2.button("🚩 Tandai Bermasalah (Flag)", key=f"fl_{rec['interaction_id']}"):
                    _http.post(
                        f"{API_URL}/api/v1/hitl/verify",
                        json={
                            "interaction_id": rec["interaction_id"],
                            "reviewer_name": reviewer,
                            "decision": "flagged",
                            "notes": notes,
                        },
                        timeout=5,
                    )
                    st.warning("Status diperbarui menjadi flagged untuk ditinjau ulang.")
                    st.rerun()
    except Exception as exc:
        st.error(f"Gagal memuat antrean HITL: {exc}")
