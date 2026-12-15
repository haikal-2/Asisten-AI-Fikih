import html
import os
from typing import Any, Dict, List, Optional

import requests
import streamlit as st

API_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

# Bypass system HTTP proxy for local loopback calls to FastAPI.
_http = requests.Session()
if API_URL.startswith(("http://127.0.0.1", "http://localhost")):
    _http.trust_env = False

SOURCE_FILTER_OPTIONS = {
    "Semua Sumber": "semua",
    "Fatwa MUI": "fatwa_mui",
    "Fatwa DSN-MUI": "dsn_mui",
    "Kitab Kuning": "kitab_kuning",
    "Tafsir Kemenag": "tafsir",
}

SOURCE_DISPLAY_LABELS = {
    "fatwa_mui": "Fatwa MUI",
    "dsn_mui": "Fatwa DSN-MUI",
    "kitab_kuning": "Kitab Kuning",
    "tafsir": "Tafsir Kemenag RI",
}

STARTER_PROMPTS = [
    {
        "key": "starter_sholat",
        "label": "Hukum & syarat sah shalat",
        "prompt": "Bagaimana hukum sholat dan apa saja syarat sahnya?",
    },
    {
        "key": "starter_wudhu",
        "label": "Fardhu wudhu kitab klasik",
        "prompt": "Apa saja fardhu wudhu dalam kitab fikih klasik?",
    },
    {
        "key": "starter_digital",
        "label": "Transaksi digital DSN-MUI",
        "prompt": "Bagaimana hukum transaksi digital menurut Fatwa DSN-MUI?",
    },
    {
        "key": "starter_bunga",
        "label": "Hukum bunga bank (MUI)",
        "prompt": "Bagaimana hukum bunga bank konvensional menurut Fatwa MUI?",
    },
]

st.set_page_config(
    page_title="Asisten AI Fikih Terbimbing",
    layout="wide",
    initial_sidebar_state="expanded",
)


def init_state() -> None:
    defaults: Dict[str, Any] = {
        "active_view": "chat",
        "history": [],
        "active_citations": [],
        "active_turn_idx": 0,
        "source_label": "Semua Sumber",
        "topic_filter": "semua",
        "top_k": 4,
        "split_tabayyun": False,
        "last_error": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


@st.cache_data(ttl=12, show_spinner=False)
def fetch_health() -> Optional[Dict[str, Any]]:
    try:
        resp = _http.get(f"{API_URL}/health", timeout=4)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


def submit_question(question: str) -> None:
    cleaned = question.strip()
    if not cleaned:
        return
    st.session_state.last_error = None
    source_val = SOURCE_FILTER_OPTIONS.get(st.session_state.source_label, "semua")
    chat_history = [
        {"role": "user", "content": turn["question"]}
        for turn in st.session_state.history[-4:]
    ]

    try:
        resp = _http.post(
            f"{API_URL}/api/v1/ask",
            json={
                "question": cleaned,
                "topic_filter": st.session_state.topic_filter,
                "source_filter": source_val,
                "top_k": int(st.session_state.top_k),
                "chat_history": chat_history,
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        st.session_state.history.append(data)
        st.session_state.active_turn_idx = len(st.session_state.history) - 1
        st.session_state.active_citations = data.get("citations", [])
    except Exception as exc:
        st.session_state.last_error = f"Tidak dapat terhubung ke backend FastAPI: {exc}"


def inject_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

        :root {
            --bg-main: #131314;
            --bg-sidebar: #1B1C1D;
            --bg-surface: #1E1F20;
            --bg-hover: #282A2C;
            --bg-user-bubble: #282A2C;
            --border-hairline: #2E3033;
            --text-primary: #E3E3E3;
            --text-secondary: #9AA0A6;
            --accent: #8AB4F8;
            --accent-bg: #1F324D;
        }

        html, body, [class*="css"], .stApp {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            background-color: var(--bg-main) !important;
            color: var(--text-primary) !important;
        }

        /* Clean minimal chrome while keeping native sidebar collapse button working */
        #MainMenu, footer, [data-testid="stDecoration"], [data-testid="stStatusWidget"] {
            display: none !important;
        }
        [data-testid="stToolbarActions"], [data-testid="stAppDeployButton"] {
            display: none !important;
        }
        header[data-testid="stHeader"] {
            background: var(--bg-main) !important;
            border-bottom: none !important;
        }

        /* Keyboard focus ring (WCAG AA) */
        button:focus-visible, input:focus-visible, textarea:focus-visible, select:focus-visible, a:focus-visible {
            outline: 2px solid var(--accent) !important;
            outline-offset: 2px !important;
        }

        /* Main container centered like ChatGPT / Gemini */
        .main .block-container {
            max-width: 820px !important;
            padding-top: 1.5rem !important;
            padding-bottom: 5.5rem !important;
            padding-left: clamp(1rem, 3vw, 2rem) !important;
            padding-right: clamp(1rem, 3vw, 2rem) !important;
        }

        /* Wider container only when side-by-side Tabayyun or HITL view is active */
        .wide-layout-marker {
            display: none;
        }
        .main .block-container:has(.wide-layout-marker) {
            max-width: 1180px !important;
        }

        /* Sidebar styled like ChatGPT / Gemini */
        section[data-testid="stSidebar"] {
            background-color: var(--bg-sidebar) !important;
            border-right: 1px solid var(--border-hairline) !important;
            width: 268px !important;
        }
        section[data-testid="stSidebar"] > div:first-child {
            padding: 1rem 0.85rem 1.25rem 0.85rem !important;
        }

        .sb-brand {
            font-size: 0.98rem;
            font-weight: 600;
            color: #F1F3F4;
            letter-spacing: -0.01em;
            padding: 0.25rem 0.45rem 0.9rem 0.45rem;
        }
        .sb-brand-sub {
            font-size: 0.74rem;
            font-weight: 400;
            color: var(--text-secondary);
            margin-top: 2px;
        }
        .sb-section-label {
            font-size: 0.72rem;
            font-weight: 600;
            color: var(--text-secondary);
            padding: 0.9rem 0.45rem 0.35rem 0.45rem;
            letter-spacing: 0.02em;
        }

        /* Sidebar buttons: flat, left-aligned, clean hover */
        section[data-testid="stSidebar"] .stButton > button {
            width: 100% !important;
            min-height: 44px !important;
            justify-content: flex-start !important;
            text-align: left !important;
            border-radius: 10px !important;
            padding: 0.5rem 0.75rem !important;
            font-size: 0.88rem !important;
            font-weight: 500 !important;
            margin-bottom: 0.2rem !important;
            box-shadow: none !important;
            transition: background-color 0.15s ease !important;
        }
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
            background: transparent !important;
            border: 1px solid transparent !important;
            color: #C4C7C5 !important;
        }
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
            background: var(--bg-hover) !important;
            color: #F1F3F4 !important;
        }
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
            background: var(--bg-hover) !important;
            border: 1px solid #3C4043 !important;
            color: #F1F3F4 !important;
        }
        .st-key-sb_new_chat .stButton > button {
            background: #232527 !important;
            border: 1px solid #35373A !important;
            color: #F1F3F4 !important;
            border-radius: 999px !important;
            justify-content: center !important;
            margin-bottom: 0.75rem !important;
        }
        .st-key-sb_new_chat .stButton > button:hover {
            background: #2D2F32 !important;
        }

        .sb-footer {
            margin-top: 1.2rem;
            padding: 0.75rem 0.45rem 0 0.45rem;
            border-top: 1px solid var(--border-hairline);
            font-size: 0.75rem;
            color: var(--text-secondary);
            line-height: 1.5;
        }
        .sb-status-ok {
            color: #81C995;
            font-weight: 500;
        }
        .sb-status-off {
            color: #F28B82;
            font-weight: 500;
        }

        /* Empty state hero: calm, centered, zero visual noise */
        .empty-hero {
            text-align: center;
            padding: clamp(3rem, 11vh, 6.5rem) 0 2rem 0;
        }
        .empty-title {
            font-size: clamp(1.65rem, 3.2vw, 2.25rem);
            font-weight: 600;
            color: #F1F3F4;
            letter-spacing: -0.025em;
            margin: 0 0 0.55rem 0;
            line-height: 1.22;
        }
        .empty-sub {
            font-size: 0.94rem;
            color: var(--text-secondary);
            max-width: 520px;
            margin: 0 auto;
            line-height: 1.55;
        }

        /* Minimal starter suggestion buttons (like ChatGPT / Gemini chips) */
        [class*="st-key-chip_"] .stButton > button {
            background: var(--bg-surface) !important;
            border: 1px solid var(--border-hairline) !important;
            border-radius: 14px !important;
            padding: 0.85rem 1rem !important;
            min-height: 76px !important;
            text-align: left !important;
            justify-content: flex-start !important;
            align-items: flex-start !important;
            color: var(--text-primary) !important;
            font-size: 0.86rem !important;
            font-weight: 400 !important;
            line-height: 1.45 !important;
            white-space: pre-wrap !important;
            box-shadow: none !important;
        }
        [class*="st-key-chip_"] .stButton > button:hover {
            background: var(--bg-hover) !important;
            border-color: #44474A !important;
        }
        [class*="st-key-chip_"] .stButton > button p {
            text-align: left !important;
        }

        /* Chat messages: right-aligned subtle pill for user, clean editorial prose for assistant */
        .msg-user-wrap {
            display: flex;
            justify-content: flex-end;
            margin: 1.25rem 0 0.9rem 0;
        }
        .msg-user {
            background: var(--bg-user-bubble);
            color: #F1F3F4;
            padding: 0.78rem 1.15rem;
            border-radius: 20px;
            max-width: 78%;
            font-size: 0.95rem;
            line-height: 1.55;
        }
        .msg-assistant-wrap {
            margin: 0.25rem 0 0.35rem 0;
            font-size: 0.96rem;
            line-height: 1.72;
            color: var(--text-primary);
        }
        .msg-meta-line {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.6rem;
            margin-top: 0.65rem;
            margin-bottom: 0.45rem;
            font-size: 0.77rem;
            color: var(--text-secondary);
        }
        .pill-tag {
            background: var(--bg-surface);
            border: 1px solid var(--border-hairline);
            color: #C4C7C5;
            padding: 0.14rem 0.55rem;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 500;
        }
        .pill-tag.ok {
            color: #81C995;
            border-color: #2D4A36;
        }
        .pill-tag.warn {
            color: #FDD663;
            border-color: #524520;
        }
        .pill-tag.flag {
            color: #F28B82;
            border-color: #5C2B29;
        }

        /* Clean native st.chat_input styling matching ChatGPT / Gemini */
        [data-testid="stBottomBlockContainer"] {
            background: linear-gradient(180deg, rgba(19, 19, 20, 0) 0%, #131314 28%) !important;
            padding-top: 1.25rem !important;
            padding-bottom: 1rem !important;
        }
        [data-testid="stChatInput"] {
            max-width: 780px !important;
            margin: 0 auto !important;
        }
        [data-testid="stChatInput"] > div {
            background-color: var(--bg-surface) !important;
            border: 1px solid #35373A !important;
            border-radius: 26px !important;
            padding: 0.25rem 0.5rem !important;
        }
        [data-testid="stChatInput"] > div:focus-within {
            border-color: #5F6368 !important;
        }
        [data-testid="stChatInput"] textarea {
            color: #F1F3F4 !important;
            font-size: 0.95rem !important;
        }
        [data-testid="stChatInput"] textarea::placeholder {
            color: #8E9196 !important;
        }

        /* Citations (Tabayyun) */
        .cite-item {
            background: var(--bg-surface);
            border: 1px solid var(--border-hairline);
            border-radius: 12px;
            padding: 0.85rem 1rem;
            margin-bottom: 0.65rem;
        }
        .cite-head {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: 0.5rem;
            margin-bottom: 0.25rem;
        }
        .cite-src {
            font-size: 0.78rem;
            font-weight: 600;
            color: var(--accent);
        }
        .cite-score {
            font-size: 0.74rem;
            color: var(--text-secondary);
        }
        .cite-title {
            font-size: 0.89rem;
            font-weight: 600;
            color: #F1F3F4;
            margin-bottom: 0.15rem;
        }
        .cite-ref {
            font-size: 0.78rem;
            color: var(--text-secondary);
            margin-bottom: 0.5rem;
        }
        .cite-quote {
            font-size: 0.84rem;
            color: #D2D5D9;
            line-height: 1.58;
            padding-left: 0.75rem;
            border-left: 2px solid #3C4043;
            margin-bottom: 0.45rem;
        }
        .cite-link {
            font-size: 0.78rem;
            color: var(--accent) !important;
            text-decoration: none;
            font-weight: 500;
        }
        .cite-link:hover {
            text-decoration: underline;
        }

        /* Clean page headers and cards for HITL & Status */
        .page-title {
            font-size: clamp(1.35rem, 2.2vw, 1.65rem);
            font-weight: 600;
            color: #F1F3F4;
            letter-spacing: -0.02em;
            margin: 0 0 0.25rem 0;
        }
        .page-sub {
            font-size: 0.88rem;
            color: var(--text-secondary);
            margin: 0 0 1.25rem 0;
        }
        .metric-card {
            background: var(--bg-surface);
            border: 1px solid var(--border-hairline);
            border-radius: 12px;
            padding: 0.95rem 1.1rem;
            margin-bottom: 0.7rem;
        }
        .metric-label {
            font-size: 0.78rem;
            color: var(--text-secondary);
            margin-bottom: 0.25rem;
        }
        .metric-val {
            font-size: 1.35rem;
            font-weight: 600;
            color: #F1F3F4;
        }

        /* Subtle dark inputs & expanders */
        div[data-testid="stExpander"] {
            background: var(--bg-surface) !important;
            border: 1px solid var(--border-hairline) !important;
            border-radius: 12px !important;
        }
        .stTextInput input, .stSelectbox [data-baseweb="select"] > div {
            background: var(--bg-surface) !important;
            border-color: var(--border-hairline) !important;
            color: var(--text-primary) !important;
            border-radius: 10px !important;
        }

        /* Mobile refinements */
        @media (max-width: 640px) {
            .msg-user {
                max-width: 92%;
            }
            .empty-hero {
                padding: 2rem 0 1.25rem 0;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(health: Optional[Dict[str, Any]]) -> None:
    with st.sidebar:
        st.markdown(
            """
            <div class="sb-brand">
                Asisten AI Fikih
                <div class="sb-brand-sub">Model Fatwa Hibrida &bull; Kelompok 10</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.container(key="sb_new_chat"):
            if st.button("+ Percakapan baru", key="btn_new_chat", use_container_width=True):
                st.session_state.history = []
                st.session_state.active_citations = []
                st.session_state.active_turn_idx = 0
                st.session_state.last_error = None
                st.session_state.active_view = "chat"
                st.rerun()

        st.markdown('<div class="sb-section-label">Menu</div>', unsafe_allow_html=True)
        nav_items = [
            ("chat", "Tanya Jawab"),
            ("hitl", "Audit HITL"),
            ("status", "Status Korpus"),
        ]
        for view_id, label in nav_items:
            kind = "primary" if st.session_state.active_view == view_id else "secondary"
            if st.button(label, key=f"nav_{view_id}", type=kind, use_container_width=True):
                st.session_state.active_view = view_id
                st.rerun()

        st.markdown('<div class="sb-section-label">Pengaturan Pencarian</div>', unsafe_allow_html=True)

        src_keys = list(SOURCE_FILTER_OPTIONS.keys())
        cur_src_idx = src_keys.index(st.session_state.source_label) if st.session_state.source_label in src_keys else 0

        def _sync_source() -> None:
            st.session_state.source_label = st.session_state.sb_source_select

        st.selectbox(
            "Sumber Rujukan",
            src_keys,
            index=cur_src_idx,
            key="sb_source_select",
            on_change=_sync_source,
        )

        topic_opts = ["semua", "ibadah", "muamalah", "etika"]
        cur_topic_idx = topic_opts.index(st.session_state.topic_filter) if st.session_state.topic_filter in topic_opts else 0

        def _sync_topic() -> None:
            st.session_state.topic_filter = st.session_state.sb_topic_select

        st.selectbox(
            "Kategori Fikih",
            topic_opts,
            index=cur_topic_idx,
            format_func=lambda t: "Semua Kategori" if t == "semua" else t.title(),
            key="sb_topic_select",
            on_change=_sync_topic,
        )

        def _sync_topk() -> None:
            st.session_state.top_k = int(st.session_state.sb_topk_slider)

        st.slider(
            "Jumlah Rujukan (Top-K)",
            min_value=1,
            max_value=6,
            value=int(st.session_state.top_k),
            key="sb_topk_slider",
            on_change=_sync_topk,
        )

        def _sync_split() -> None:
            st.session_state.split_tabayyun = bool(st.session_state.sb_split_toggle)

        st.toggle(
            "Panel Tabayyun di samping",
            value=bool(st.session_state.split_tabayyun),
            key="sb_split_toggle",
            on_change=_sync_split,
        )

        if st.session_state.history:
            st.markdown('<div class="sb-section-label">Sesi Ini</div>', unsafe_allow_html=True)
            for idx, turn in enumerate(reversed(st.session_state.history[-5:])):
                real_idx = len(st.session_state.history) - 1 - idx
                q_short = turn["question"][:34] + ("..." if len(turn["question"]) > 34 else "")
                if st.button(q_short, key=f"hist_pick_{real_idx}", use_container_width=True):
                    st.session_state.active_view = "chat"
                    st.session_state.active_turn_idx = real_idx
                    st.session_state.active_citations = turn.get("citations", [])
                    st.rerun()

        if health and health.get("status") == "ok":
            total_chunks = health["corpus"]["total_chunks"]
            status_line = f'<span class="sb-status-ok">Korpus aktif</span> &bull; {total_chunks} rujukan'
        else:
            status_line = '<span class="sb-status-off">Backend belum aktif</span>'

        st.markdown(
            f"""
            <div class="sb-footer">
                {status_line}<br/>
                UIN Sunan Gunung Djati Bandung
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_citation_cards(citations: List[Dict[str, Any]]) -> None:
    if not citations:
        st.caption("Tidak ada sitasi pada respons ini.")
        return

    for idx, cit in enumerate(citations, start=1):
        src_label = SOURCE_DISPLAY_LABELS.get(cit["source_type"], cit["source_type"])
        title_esc = html.escape(str(cit["title"]))
        ref_esc = html.escape(str(cit["reference_number"]))
        issuer_esc = html.escape(str(cit["author_or_issuer"]))
        excerpt_esc = html.escape(str(cit["excerpt"]))
        url_esc = html.escape(str(cit["source_url"]))
        topic_esc = html.escape(str(cit["topic_category"]))
        st.markdown(
            f"""
            <div class="cite-item">
                <div class="cite-head">
                    <span class="cite-src">[{idx}] {src_label}</span>
                    <span class="cite-score">Skor {cit['score']:.3f}</span>
                </div>
                <div class="cite-title">{title_esc}</div>
                <div class="cite-ref">{ref_esc} &bull; {issuer_esc} ({cit['year']}) &bull; {topic_esc}</div>
                <div class="cite-quote">{excerpt_esc}</div>
                <a class="cite-link" href="{url_esc}" target="_blank" rel="noopener noreferrer">Buka sumber resmi</a>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_chat_view(health: Optional[Dict[str, Any]]) -> None:
    if st.session_state.split_tabayyun and st.session_state.history:
        st.markdown('<div class="wide-layout-marker"></div>', unsafe_allow_html=True)

    if st.session_state.last_error:
        st.error(st.session_state.last_error)

    if not health:
        st.warning(
            f"Backend FastAPI belum aktif di `{API_URL}`. Jalankan `uvicorn src.api.main:app --port 8000` untuk mulai bertanya."
        )

    # Empty state: calm, spacious, ChatGPT / Gemini style
    if not st.session_state.history:
        st.markdown(
            """
            <div class="empty-hero">
                <h1 class="empty-title">Assalamu'alaikum. Ada yang bisa dibantu?</h1>
                <p class="empty-sub">
                    Ajukan pertanyaan fikih ibadah atau muamalah. Jawaban disusun dari Fatwa MUI, DSN-MUI,
                    Kitab Kuning, dan Tafsir Kemenag RI disertai sitasi tabayyun.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        row1 = st.columns(2, gap="small")
        row2 = st.columns(2, gap="small")
        grid_slots = [row1[0], row1[1], row2[0], row2[1]]
        for col, item in zip(grid_slots, STARTER_PROMPTS):
            with col:
                with st.container(key=f"chip_{item['key']}"):
                    text = f"**{item['label']}**\n{item['prompt']}"
                    if st.button(text, key=item["key"], use_container_width=True):
                        with st.spinner("Mencari rujukan otoritatif..."):
                            submit_question(item["prompt"])
                        st.rerun()
    else:
        if st.session_state.split_tabayyun:
            col_chat, col_cite = st.columns([7, 4], gap="large")
        else:
            col_chat = st.container()
            col_cite = None

        with col_chat:
            for idx, turn in enumerate(st.session_state.history):
                q_esc = html.escape(str(turn["question"]))
                st.markdown(
                    f'<div class="msg-user-wrap"><div class="msg-user">{q_esc}</div></div>',
                    unsafe_allow_html=True,
                )

                st.markdown('<div class="msg-assistant-wrap">', unsafe_allow_html=True)
                if turn["is_fallback"]:
                    st.warning(turn["answer"])
                else:
                    st.markdown(turn["answer"])
                st.markdown("</div>", unsafe_allow_html=True)

                status_val = turn["verification_status"]
                tag_cls = "ok" if status_val == "verified" else ("flag" if status_val == "flagged" else "warn")
                st.markdown(
                    f"""
                    <div class="msg-meta-line">
                        <span class="pill-tag {tag_cls}">HITL: {html.escape(status_val)}</span>
                        <span class="pill-tag">Skor {turn['confidence_score']:.3f}</span>
                        <span>{html.escape(turn['syariah_notice'])}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                cits = turn.get("citations", [])
                if cits and not st.session_state.split_tabayyun:
                    with st.expander(f"Sumber Rujukan ({len(cits)} sitasi) - Tabayyun", expanded=False):
                        render_citation_cards(cits)
                elif cits and st.session_state.split_tabayyun and idx != st.session_state.active_turn_idx:
                    if st.button("Tampilkan sitasi ini di panel samping", key=f"inspect_cite_{idx}"):
                        st.session_state.active_turn_idx = idx
                        st.session_state.active_citations = cits
                        st.rerun()

                st.markdown('<hr style="border:none;border-top:1px solid #222426;margin:1rem 0 0.25rem 0;"/>', unsafe_allow_html=True)

        if col_cite is not None:
            with col_cite:
                active_idx = min(st.session_state.active_turn_idx, len(st.session_state.history) - 1)
                active_turn = st.session_state.history[active_idx]
                st.markdown("**Sumber Rujukan (Tabayyun)**")
                st.caption(active_turn["question"])
                render_citation_cards(active_turn.get("citations", []))

    # Native bottom-pinned chat composer (Enter submits immediately)
    prompt = st.chat_input("Tanyakan hukum ibadah atau muamalah...")
    if prompt:
        with st.spinner("Mencari rujukan otoritatif..."):
            submit_question(prompt)
        st.rerun()


def render_hitl_view() -> None:
    st.markdown('<div class="wide-layout-marker"></div>', unsafe_allow_html=True)
    st.markdown('<h1 class="page-title">Audit Human-in-the-Loop (HITL)</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="page-sub">Verifikasi jawaban sistem oleh Sharia Compliance Analyst atau peninjau '
        '(landasan QS. An-Nahl: 43 dan Hifz al-Din).</p>',
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([2, 1], gap="medium")
    with c1:
        reviewer = st.text_input("Nama Peninjau", value="Nazwa Kholifah", key="hitl_reviewer")
    with c2:
        status_opt = st.selectbox(
            "Filter Status",
            ["semua", "pending_hitl", "verified", "flagged"],
            key="hitl_status_filter",
        )

    try:
        params = {} if status_opt == "semua" else {"status": status_opt}
        resp = _http.get(f"{API_URL}/api/v1/hitl/queue", params=params, timeout=6)
        resp.raise_for_status()
        queue = resp.json()
    except Exception as exc:
        st.error(f"Gagal memuat antrean HITL dari backend FastAPI: {exc}")
        return

    if not queue:
        st.info("Belum ada riwayat interaksi pada filter status ini. Ajukan pertanyaan di menu Tanya Jawab terlebih dahulu.")
        return

    for rec in queue[:20]:
        st_val = rec["verification_status"]
        tag_cls = "ok" if st_val == "verified" else ("flag" if st_val == "flagged" else "warn")
        reviewer_txt = f" &bull; Peninjau: {html.escape(rec['reviewer_name'])}" if rec.get("reviewer_name") else ""

        with st.container(border=True):
            st.markdown(
                f"""
                <div class="msg-meta-line" style="margin-top:0;">
                    <span class="pill-tag {tag_cls}">{st_val.upper()}</span>
                    <span class="pill-tag">{html.escape(rec['interaction_id'])}</span>
                    <span class="pill-tag">Skor {rec['confidence_score']:.3f}</span>
                    <span>{reviewer_txt}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(f"**Pertanyaan:** {rec['question']}")
            st.markdown(rec["answer"])

            if rec.get("citations"):
                with st.expander(f"Lihat {len(rec['citations'])} rujukan sitasi"):
                    render_citation_cards(rec["citations"])

            notes = st.text_input(
                "Catatan Audit",
                value=rec.get("reviewer_notes", ""),
                key=f"note_{rec['interaction_id']}",
                placeholder="Tambahkan catatan koreksi atau verifikasi (opsional)",
            )
            b1, b2, _ = st.columns([1.4, 1.6, 3.0])
            if b1.button("Verifikasi (Approve)", key=f"ok_{rec['interaction_id']}", type="primary", use_container_width=True):
                _http.post(
                    f"{API_URL}/api/v1/hitl/verify",
                    json={
                        "interaction_id": rec["interaction_id"],
                        "reviewer_name": reviewer.strip() or "Sharia Analyst",
                        "decision": "verified",
                        "notes": notes,
                    },
                    timeout=6,
                )
                st.success("Status diperbarui menjadi verified.")
                st.rerun()
            if b2.button("Tandai Bermasalah (Flag)", key=f"fl_{rec['interaction_id']}", use_container_width=True):
                _http.post(
                    f"{API_URL}/api/v1/hitl/verify",
                    json={
                        "interaction_id": rec["interaction_id"],
                        "reviewer_name": reviewer.strip() or "Sharia Analyst",
                        "decision": "flagged",
                        "notes": notes,
                    },
                    timeout=6,
                )
                st.warning("Status diperbarui menjadi flagged.")
                st.rerun()


def render_status_view(health: Optional[Dict[str, Any]]) -> None:
    st.markdown('<div class="wide-layout-marker"></div>', unsafe_allow_html=True)
    st.markdown('<h1 class="page-title">Status Korpus &amp; Backend</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="page-sub">Data indeks aktual dari backend FastAPI (ChromaDB + Multilingual-E5 + BM25).</p>',
        unsafe_allow_html=True,
    )

    if not health:
        st.error(f"Backend FastAPI tidak dapat dijangkau di `{API_URL}`.")
        return

    corpus = health["corpus"]
    m1, m2, m3 = st.columns(3, gap="medium")
    with m1:
        st.markdown(
            '<div class="metric-card"><div class="metric-label">Status Layanan</div><div class="metric-val">Aktif</div></div>',
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">Total Chunks Terindeks</div><div class="metric-val">{corpus["total_chunks"]}</div></div>',
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">Backend Retrieval</div>'
            f'<div class="metric-val" style="font-size:0.95rem;padding-top:0.35rem;">{html.escape(corpus["backend"])}</div></div>',
            unsafe_allow_html=True,
        )

    c_left, c_right = st.columns(2, gap="large")
    with c_left:
        st.subheader("Distribusi Jenis Sumber")
        for src_key, count in corpus.get("by_source_type", {}).items():
            lbl = SOURCE_DISPLAY_LABELS.get(src_key, src_key)
            st.markdown(
                f'<div class="metric-card"><div class="metric-label">{html.escape(lbl)} (<code>{html.escape(src_key)}</code>)</div>'
                f'<div class="metric-val">{count} chunks</div></div>',
                unsafe_allow_html=True,
            )
    with c_right:
        st.subheader("Distribusi Kategori Fikih")
        for topic_key, count in corpus.get("by_topic_category", {}).items():
            st.markdown(
                f'<div class="metric-card"><div class="metric-label">{html.escape(topic_key.title())}</div>'
                f'<div class="metric-val">{count} chunks</div></div>',
                unsafe_allow_html=True,
            )

    st.caption(
        "Kelompok 10 - Teknik Informatika UIN Sunan Gunung Djati Bandung: "
        "Nazwa Kholifah, Muhammad Haikal Fadhil Imani, Nichita Kayla Dewi Masitah, R Ersa Putri Sulaksana."
    )


def main() -> None:
    init_state()
    inject_css()
    health = fetch_health()
    render_sidebar(health)

    if st.session_state.active_view == "chat":
        render_chat_view(health)
    elif st.session_state.active_view == "hitl":
        render_hitl_view()
    else:
        render_status_view(health)


if __name__ == "__main__":
    main()
