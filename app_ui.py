"""
app_ui.py — Policy-Decode AI: Full Multi-Tab Streamlit UI (v3)
5 Tabs: Ask Policy | Claim Eligibility | Risk Alerts | Coverage Score | Multi-Policy
Run: streamlit run app_ui.py
"""

import os
import json
import time
import tempfile
from pathlib import Path

import streamlit as st
if "chain" not in st.session_state:
    st.session_state.chain = None
if "retriever" not in st.session_state:
    st.session_state.retriever = None
if "chain_A" not in st.session_state:
    st.session_state.chain_A = None
if "chain_B" not in st.session_state:
    st.session_state.chain_B = None
if "ingested" not in st.session_state:
    st.session_state.ingested = False
if "filename" not in st.session_state:
    st.session_state.filename = None
from dotenv import load_dotenv

load_dotenv()

# ── Guard: stop immediately if API key is missing ─────────────────────────────
if not os.getenv("GEMINI_API_KEY"):
    # st is already imported; set_page_config hasn't been called yet so a
    # minimal call is needed first to allow st.error to render.
    st.set_page_config(page_title="Policy-Decode AI — Setup Error", page_icon="🏥")
    st.error(
        "🔴 **Missing `GEMINI_API_KEY`**\n\n"
        "Add `GEMINI_API_KEY=your_key_here` to your `.env` file in the project "
        "root and restart the Streamlit server."
    )
    st.stop()

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Policy-Decode AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Global CSS — Light theme redesign ─────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

/* ── Base ─────────────────────────────────────────── */
html { font-size: 112.5% !important; }
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
    background-color: #FFF8DE !important;
    color: #2B2B2B !important;
}
.stApp { background-color: #FFF8DE; }
.block-container { padding: 1rem 2.2rem 1.5rem; max-width: 1500px; }

/* ── Header ───────────────────────────────────────── */
.pd-logo { text-align: center; padding: 0.6rem 0 0.8rem; }
.pd-logo h1 {
    font-size: 2.12rem; font-weight: 700; color: #1F3A5F;
    margin: 0 0 0.15rem; letter-spacing: -0.02em;
}
.pd-logo p { color: #5C5A4F; font-size: 1.04rem; margin: 0; }
.pd-hr { border: none; border-top: 1px solid #E0DBC5; margin: 0 0 0.8rem; }

/* ── Cards ────────────────────────────────────────── */
.pd-card {
    background: #FFFFFF; border: 1px solid #E0DBC5;
    border-radius: 14px; padding: 1.1rem 1.2rem; margin-bottom: 0.7rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
.pd-label {
    font-size: 0.84rem; font-weight: 600; letter-spacing: 0.09em;
    text-transform: uppercase; color: #7A7760; margin-bottom: 0.4rem;
}

/* ── Decision badges ──────────────────────────────── */
.badge {
    display: flex; align-items: center; justify-content: center;
    gap: 0.5rem; border-radius: 12px; padding: 1rem;
    font-size: 1.47rem; font-weight: 700; letter-spacing: 0.03em; margin-bottom: 0.35rem;
}
.badge-yes  { background: #E6FAF5; border: 2px solid #2C7A7B; color: #1A6B5C; }
.badge-no   { background: #FEE2E2; border: 2px solid #DC2626; color: #B91C1C; }
.badge-unc  { background: #FEF9C3; border: 2px solid #CA8A04; color: #92400E; }

/* ── Risk cards ───────────────────────────────────── */
.risk-card {
    border-radius: 12px; padding: 0.8rem 1rem; margin-bottom: 0.5rem;
    display: flex; align-items: flex-start; gap: 0.8rem;
}
.risk-high   { background: #FEF2F2; border: 1.5px solid #FECACA; }
.risk-medium { background: #FFFBEB; border: 1.5px solid #FDE68A; }
.risk-low    { background: #ECFDF5; border: 1.5px solid #A7F3D0; }
.risk-icon   { font-size: 1.42rem; flex-shrink: 0; margin-top: 0.05rem; }
.risk-title  { font-weight: 600; font-size: 1.04rem; color: #2B2B2B; margin-bottom: 0.15rem; }
.risk-detail { font-size: 0.94rem; color: #5C5A4F; line-height: 1.5; }
.risk-tag {
    display: inline-block; border-radius: 99px; font-size: 0.8rem; font-weight: 700;
    padding: 0.13rem 0.5rem; margin-bottom: 0.2rem;
}
.tag-high   { background: #FEE2E2; color: #DC2626; }
.tag-medium { background: #FEF3C7; color: #B45309; }
.tag-low    { background: #D1FAE5; color: #047857; }

/* ── Score display ────────────────────────────────── */
.score-display {
    text-align: center; padding: 1.2rem 1rem;
    background: #FFFFFF; border-radius: 14px; border: 1px solid #E0DBC5;
    margin-bottom: 0.7rem; box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
.score-number { font-size: 3.32rem; font-weight: 700; color: #2C7A7B; line-height: 1; }
.score-label  { color: #7A7760; font-size: 0.94rem; margin-top: 0.25rem; }
.score-level  { font-size: 1.12rem; font-weight: 600; margin-top: 0.35rem; color: #2B2B2B; }

/* ── Explanation box ──────────────────────────────── */
.explain-box {
    background: #FEFDF5; border-left: 3px solid #2C7A7B;
    border-radius: 0 10px 10px 0; padding: 0.75rem 1rem;
    font-size: 1.02rem; line-height: 1.6; color: #3D3D3D;
}

/* ── Citations ────────────────────────────────────── */
.cite-row {
    background: #FEFDF5; border: 1px solid #E0DBC5; border-radius: 10px;
    padding: 0.6rem 0.85rem; margin-bottom: 0.4rem; display: flex;
    gap: 0.8rem; align-items: flex-start;
}
.cite-pg {
    background: #1F3A5F; color: #FFFFFF; border-radius: 6px; font-size: 0.8rem;
    font-weight: 700; padding: 0.18rem 0.4rem; min-width: 2rem; text-align: center;
    flex-shrink: 0; margin-top: 0.1rem;
}
.cite-sec {
    font-size: 0.84rem; font-weight: 600; color: #1F3A5F;
    text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.15rem;
}
.cite-txt { font-size: 0.95rem; color: #5C5A4F; line-height: 1.5; font-style: italic; }

/* ── Comparison ───────────────────────────────────── */
.cmp-header {
    background: linear-gradient(135deg, #E6FAF510, #E0E7FF20);
    border: 1px solid #E0DBC5; border-radius: 12px; padding: 0.55rem 0.9rem;
    font-weight: 600; font-size: 1rem; color: #1F3A5F;
    text-align: center; margin-bottom: 0.4rem;
}
.cmp-cell {
    background: #FFFFFF; border: 1px solid #E0DBC5; border-radius: 10px;
    padding: 0.7rem 0.9rem; font-size: 0.97rem; color: #3D3D3D;
    line-height: 1.5; margin-bottom: 0.4rem; min-height: 62px;
}

/* ── Buttons — defaults ───────────────────────────── */
.stButton > button {
    color: #FFFFFF !important; border: none !important; border-radius: 10px !important;
    font-weight: 600 !important; font-size: 1.02rem !important;
    padding: 0.5rem 1rem !important; width: 100% !important;
    transition: all 0.2s ease !important; cursor: pointer !important;
    background: #1F3A5F !important;
}
.stButton > button:hover { opacity: 0.88 !important; transform: translateY(-1px) !important; }
.stButton > button:disabled { opacity: 0.35 !important; transform: none !important; }

/* ── Ingest buttons — teal via wrapper ────────────── */
.ingest-btn + div .stButton > button,
.ingest-btn .stButton > button {
    background: #2C7A7B !important;
}

/* ── Inputs ───────────────────────────────────────── */
.stTextInput > div > div > input,
.stTextArea textarea, .stNumberInput input,
div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important; color: #2B2B2B !important;
    border: 1.5px solid #E0DBC5 !important; border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
}
.stTextInput > div > div > input::placeholder,
.stTextArea textarea::placeholder { color: #9E9B8A !important; }
.stTextInput > div > div > input:focus,
.stTextArea textarea:focus {
    border-color: #2C7A7B !important;
    box-shadow: 0 0 0 2px rgba(44,122,123,0.12) !important;
}

/* ── File uploader ────────────────────────────────── */
div[data-testid="stFileUploaderDropzone"] {
    background: #FFFFFF !important; border: 2px dashed #D4CEB8 !important;
    border-radius: 14px !important; padding: 1.6rem !important;
    min-height: 120px !important;
}
div[data-testid="stFileUploaderDropzone"]:hover {
    border-color: #2C7A7B !important; background: #FEFDF5 !important;
}
div[data-testid="stFileUploaderDropzone"] p,
div[data-testid="stFileUploaderDropzone"] small { color: #5C5A4F !important; }

/* ── Progress bar ─────────────────────────────────── */
div[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #2C7A7B, #1F3A5F) !important;
}

/* ── Labels ───────────────────────────────────────── */
.stSelectbox label, .stTextInput label, .stTextArea label,
.stNumberInput label, .stFileUploader label { color: #5C5A4F !important; }

/* ── Tabs — subtle colored underline ──────────────── */
.stTabs [data-baseweb="tab-list"] {
    gap: 0px; background: transparent !important;
    border-bottom: 2px solid #E0DBC5; padding: 0;
    border-radius: 0;
}
/* Hide Streamlit's default sliding red underline and border */
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none !important;
}

.stTabs button[role="tab"] {
    border-radius: 0 !important; padding: 0.45rem 1.1rem !important;
    color: #7A7760 !important; font-weight: 500 !important;
    background: transparent !important;
    border-bottom: 3px solid transparent !important;
    margin-bottom: -2px;
    transition: all 0.2s ease !important;
    font-size: 1.05rem !important;
}

/* Ask Policy (Navy) */
.stTabs button[role="tab"]:nth-of-type(1)[aria-selected="true"] { color: #1F3A5F !important; font-weight: 600 !important; border-bottom: 3px solid #1F3A5F !important; background: transparent !important; }
.stTabs button[role="tab"]:nth-of-type(1):hover { color: #1F3A5F !important; border-bottom-color: #D4CEB8 !important; }

/* Claim Eligibility (Green) */
.stTabs button[role="tab"]:nth-of-type(2)[aria-selected="true"] { color: #2E7D32 !important; font-weight: 600 !important; border-bottom: 3px solid #2E7D32 !important; background: transparent !important; }
.stTabs button[role="tab"]:nth-of-type(2):hover { color: #2E7D32 !important; border-bottom-color: #D4CEB8 !important; }

/* Risk Alerts (Red) */
.stTabs button[role="tab"]:nth-of-type(3)[aria-selected="true"] { color: #C0392B !important; font-weight: 600 !important; border-bottom: 3px solid #C0392B !important; background: transparent !important; }
.stTabs button[role="tab"]:nth-of-type(3):hover { color: #C0392B !important; border-bottom-color: #D4CEB8 !important; }

/* Coverage Score (Teal) */
.stTabs button[role="tab"]:nth-of-type(4)[aria-selected="true"] { color: #2C7A7B !important; font-weight: 600 !important; border-bottom: 3px solid #2C7A7B !important; background: transparent !important; }
.stTabs button[role="tab"]:nth-of-type(4):hover { color: #2C7A7B !important; border-bottom-color: #D4CEB8 !important; }

/* Multi-Policy (Navy) */
.stTabs button[role="tab"]:nth-of-type(5)[aria-selected="true"] { color: #1F3A5F !important; font-weight: 600 !important; border-bottom: 3px solid #1F3A5F !important; background: transparent !important; }
.stTabs button[role="tab"]:nth-of-type(5):hover { color: #1F3A5F !important; border-bottom-color: #D4CEB8 !important; }

.stTabs [data-baseweb="tab-panel"]   { padding-top: 0.9rem !important; }
.streamlit-expanderHeader { color: #5C5A4F !important; }

/* ── Expandable sections ──────────────────────────── */
details[data-testid="stExpander"] {
    background: #FFFFFF !important; border: 1px solid #E0DBC5 !important;
    border-radius: 10px !important;
}

/* ── Warning / Success / Error boxes ──────────────── */
div[data-testid="stAlert"] {
    border-radius: 10px !important;
}

/* ── Hide menu/footer ─────────────────────────────── */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
for _k, _v in [
    ("chain",           None),
    ("retriever",       None),   # ← added: released on each ingest
    ("ingested",        False),
    ("filename",        ""),
    ("result",          None),
    ("question",        ""),
    ("risk_data",       None),
    ("chain_A",         None),
    ("chain_B",         None),
    ("file_A",          ""),
    ("file_B",          ""),
    ("cmp_results",     None),
    ("last_query_time", 0.0),
    ("_cache_cleared",  False),
]:
    if _k not in st.session_state:
        st.session_state[_k] = _v

# ── One-time cache reset (clears stale chains from previous server runs) ─────
if not st.session_state["_cache_cleared"]:
    st.cache_data.clear()
    st.cache_resource.clear()
    st.session_state["_cache_cleared"] = True


# ══════════════════════════════════════════════════════════════════════════════
# SHARED HELPERS
# ══════════════════════════════════════════════════════════════════════════════

# -- Task 3: cached chain (built once per server process) ----------------------
@st.cache_resource
def _get_chain():
    from app.chain import build_chain
    return build_chain()


# -- Task 4: cached answers (identical questions return instantly) -------------
@st.cache_data(show_spinner=False)
def _cached_ask(question: str):
    from app.chain import ask
    return ask(question, _get_chain())


def _ingest_to_chain(pdf_bytes, filename, chain_key, flag_key, name_key):
    from app.ingest import ingest_pdf
    from app.chain import build_chain
    try:
        # 1 — Ingest the PDF into a fresh vector store
        ingest_pdf(pdf_bytes, filename)

        # 2 — Clear ALL cached resources so the new store is picked up.
        #     This must happen BEFORE building the new chain, otherwise the
        #     cached retriever still holds a reference to the old (renamed)
        #     chroma_store and raises "Could not connect to tenant default_tenant".
        st.cache_resource.clear()   # clears _get_chain and any other @cache_resource
        st.cache_data.clear()       # clears _cached_ask and any @cache_data

        # 3 — Purge stale chain references from session state
        for _key in ("chain", "chain_A", "chain_B"):
            st.session_state.pop(_key, None)
        st.session_state.pop("retriever", None)

        # 4 — Build a fresh chain pointing at the new vector store
        st.session_state[chain_key] = build_chain()
        if flag_key:
            st.session_state[flag_key] = True
        st.session_state[name_key] = filename
        return True
    except Exception as exc:
        st.error(f"Ingestion failed: {exc}")
        return False


def _ask(question, chain):
    from app.chain import ask
    return ask(question, chain)


def _badge(decision):
    cfg = {
        "YES":       ("badge-yes", "✅", "COVERED"),
        "NO":        ("badge-no",  "❌", "NOT COVERED"),
        "UNCERTAIN": ("badge-unc", "⚠️", "UNCERTAIN"),
    }
    cls, icon, label = cfg.get(decision.upper(), ("badge-unc", "⚠️", decision.upper()))
    return f'<div class="badge {cls}">{icon}&nbsp;{label}</div>'


def _citations_html(citations):
    if not citations:
        return '<p style="color:#7A7760;font-size: 0.98rem">No citations extracted.</p>'
    rows = []
    for c in citations:
        rows.append(
            f'<div class="cite-row">'
            f'<div class="cite-pg">p{c.get("page","?")}</div>'
            f'<div>'
            f'<div class="cite-sec">{c.get("section","—")[:55]}</div>'
            f'<div class="cite-txt">"{c.get("excerpt","—")[:210]}"</div>'
            f'</div></div>'
        )
    return "".join(rows)


def _show_result(result):
    decision    = result.get("decision", "UNCERTAIN").upper()
    explanation = result.get("explanation", "—")
    citations   = result.get("citations", [])

    st.markdown('<div class="pd-card">', unsafe_allow_html=True)
    st.markdown('<div class="pd-label">⚖️ Decision</div>', unsafe_allow_html=True)
    st.markdown(_badge(decision), unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="pd-card">', unsafe_allow_html=True)
    st.markdown('<div class="pd-label">📋 Explanation</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="explain-box">{explanation}</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="pd-card">', unsafe_allow_html=True)
    st.markdown(
        f'<div class="pd-label">📄 Citations <span style="color:#1F3A5F">({len(citations)})</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(_citations_html(citations), unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


def _not_ready_msg():
    st.warning("⬆ Upload and ingest a PDF in the **Ask Policy** tab first.")


RISK_QUESTIONS = [
    ("waiting_period", "What is the waiting period for this policy?"),
    ("exclusions",     "What are the major exclusions in this policy?"),
    ("caps",           "Are there any coverage limits, sublimits, or capped benefits?"),
    ("copay",          "Is there a co-payment or co-pay clause in this policy?"),
    ("disease_caps",   "Are there disease-specific or condition-specific coverage caps?"),
]


def _run_risk_scan(chain):
    data = {}
    prog = st.progress(0, text="Analyzing policy…")
    for i, (key, q) in enumerate(RISK_QUESTIONS):
        prog.progress((i + 1) / len(RISK_QUESTIONS), text=f"Checking: {q[:55]}…")
        data[key] = _ask(q, chain)
    prog.empty()
    return data


def _risk_level(key, answer):
    dec = (answer.get("decision") or "UNCERTAIN").upper()
    exp = (answer.get("explanation") or "").lower()
    if key == "waiting_period":
        for phrase in ["24 month", "36 month", "48 month", "2 year", "3 year", "4 year"]:
            if phrase in exp:
                return "high"
        return "medium" if dec in ("YES", "UNCERTAIN") else "low"
    if key in ("exclusions", "caps", "disease_caps", "copay"):
        return "medium" if dec == "YES" else "low"
    return "low"


def _compute_score(risk_data):
    score, deductions = 100, []

    def dec(k):
        return (risk_data[k].get("decision") or "UNCERTAIN").upper()
    def exp(k):
        return (risk_data[k].get("explanation") or "").lower()

    wp_exp = exp("waiting_period")
    if any(p in wp_exp for p in ["24 month", "36 month", "48 month", "2 year", "3 year", "4 year"]):
        score -= 20; deductions.append(("⏳", "Long waiting period (>12 months)", -20))
    elif dec("waiting_period") in ("YES", "UNCERTAIN"):
        score -= 10; deductions.append(("⏳", "Waiting period present", -10))

    if dec("exclusions") == "YES":
        score -= 20; deductions.append(("🚫", "Major exclusions present", -20))
    if dec("caps") == "YES":
        score -= 20; deductions.append(("📉", "Coverage caps / sublimits", -20))
    if dec("copay") == "YES":
        score -= 15; deductions.append(("💸", "Co-payment clause", -15))
    if dec("disease_caps") == "YES":
        score -= 15; deductions.append(("🏥", "Disease-specific caps", -15))

    return max(0, min(100, score)), deductions


# ══════════════════════════════════════════════════════════════════════════════
# HEADER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="pd-logo">
  <h1>🏥 Policy-Decode AI</h1>
  <p>Health Insurance Intelligence — answers, alerts, and scores powered by your policy document</p>
</div>
<hr class="pd-hr">
""", unsafe_allow_html=True)

if st.session_state.ingested:
    st.markdown(
        f'<p style="text-align:center;color:#2C7A7B;font-size: 0.95rem;'
        f'margin-top:-.4rem;margin-bottom:.6rem">'
        f'✓ Active policy: <strong>{st.session_state.filename}</strong></p>',
        unsafe_allow_html=True,
    )

# ══════════════════════════════════════════════════════════════════════════════
# TABS
# ══════════════════════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🔍 Ask Policy",
    "🩺 Claim Eligibility",
    "⚠️ Risk Alerts",
    "📊 Coverage Score",
    "⚖️ Multi-Policy",
])


# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Ask Policy
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    left, right = st.columns([1, 1.55], gap="large")

    with left:
        st.markdown('<p class="pd-label">📄 Step 1 — Upload Policy PDF</p>', unsafe_allow_html=True)
        uploaded = st.file_uploader("PDF", type=["pdf"], label_visibility="collapsed", key="t1_upload")

        # ── Teal Ingest button via inline style wrapper ──
        st.markdown('<div class="ingest-btn">', unsafe_allow_html=True)
        ingest_btn = st.button("⚡  Ingest Policy", disabled=(uploaded is None), key="t1_ingest")
        st.markdown('</div>', unsafe_allow_html=True)

        if ingest_btn and uploaded is not None:
            with st.spinner(f"Indexing **{uploaded.name}**…"):
                ok = _ingest_to_chain(uploaded.read(), uploaded.name, "chain", "ingested", "filename")
            if ok:
                st.session_state.risk_data = None
                st.session_state.result    = None
                st.success(f"✓ Ingested: *{uploaded.name}*")

        if st.session_state.ingested and not ingest_btn:
            st.success(f"✓ Active: *{st.session_state.filename}*")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<p class="pd-label">💬 Step 2 — Ask a Coverage Question</p>', unsafe_allow_html=True)

        question = st.text_area(
            "Q",
            placeholder='e.g. "Is heart surgery covered?"\n"What is the waiting period?"\n"Are there coverage caps?"',
            height=105,
            label_visibility="collapsed",
            key="t1_question",
        )

        # ── Navy Analyze button (default button color) ──
        analyze_btn = st.button(
            "🔍  Analyze Coverage",
            disabled=(not st.session_state.ingested or not (question or "").strip()),
            key="t1_analyze",
        )
        if not st.session_state.ingested:
            st.caption("⬆ Ingest a PDF first.")

        if analyze_btn and question.strip():
            # Task 5: 2-second cooldown to prevent quota spam
            now = time.time()
            if now - st.session_state.last_query_time < 2:
                st.warning("⏳ Please wait a moment before sending another query.")
            else:
                st.session_state.last_query_time = now
                # Task 6: immediate spinner + Task 4: cached ask
                with st.spinner("🔍 Analyzing policy…"):
                    st.session_state.result   = _cached_ask(question.strip())
                    st.session_state.question = question.strip()
                st.rerun()

        with st.expander("💡 Example questions"):
            for ex in [
                "Is heart surgery covered?",
                "What is the waiting period for cardiac surgery?",
                "Is knee replacement surgery covered?",
                "Is cosmetic surgery covered?",
                "What are the room rent limits?",
                "Is there a co-payment clause?",
            ]:
                st.markdown(f"▸ {ex}")

    with right:
        if st.session_state.result is None:
            st.markdown("""
<div class="pd-card" style="min-height:350px;display:flex;flex-direction:column;
     align-items:center;justify-content:center;text-align:center;gap:.8rem">
  <div style="font-size: 2.72rem">🏥</div>
  <div style="font-size: 1.17rem;font-weight:600;color:#2B2B2B">Waiting for your question</div>
  <div style="color:#5C5A4F;font-size: 0.98rem;max-width:280px;line-height:1.55">
    Upload a PDF, ingest it, then ask a coverage question.
  </div>
</div>""", unsafe_allow_html=True)
        else:
            if st.session_state.question:
                st.markdown(
                    f'<p style="color:#5C5A4F;font-size: 1rem;margin-bottom:.4rem">'
                    f'<em>"{st.session_state.question}"</em></p>',
                    unsafe_allow_html=True,
                )
            _show_result(st.session_state.result)
            with st.expander("🔧 Raw JSON"):
                safe = {k: v for k, v in st.session_state.result.items() if k != "raw_docs"}
                st.code(json.dumps(safe, indent=2), language="json")


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Claim Eligibility
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    if not (st.session_state.ingested and st.session_state.chain is not None):
        _not_ready_msg()
    else:
        st.markdown('<div class="pd-card">', unsafe_allow_html=True)
        st.markdown('<div class="pd-label">🩺 Claim Eligibility Checker</div>', unsafe_allow_html=True)
        st.markdown(
            '<p style="color:#5C5A4F;font-size: 0.98rem;margin-bottom:.8rem">'
            'Enter procedure details to check eligibility based on the ingested policy.</p>',
            unsafe_allow_html=True,
        )

        c1, c2, c3 = st.columns([2, 1, 1.2])
        with c1:
            condition = st.text_input(
                "Condition / Procedure",
                placeholder="e.g. knee replacement, angioplasty, cataract surgery",
                key="elig_condition",
            )
        with c2:
            months = st.number_input(
                "Months since policy start",
                min_value=0, max_value=240, value=12, step=1,
                key="elig_months",
            )
        with c3:
            hospital = st.selectbox(
                "Hospital type",
                ["Network hospital", "Non-network hospital"],
                key="elig_hospital",
            )

        elig_btn = st.button(
            "🩺  Check Eligibility",
            disabled=(not (condition or "").strip()),
            key="elig_btn",
        )
        st.markdown("</div>", unsafe_allow_html=True)

        if elig_btn and (condition or "").strip():
            q = (
                f"Is {condition} covered if the policy has been active for {months} months "
                f"and the treatment is at a {hospital}? "
                f"Mention any waiting periods, exclusions, or conditions that apply."
            )
            with st.spinner("Checking eligibility…"):
                elig_result = _ask(q, st.session_state.chain)
            st.markdown(
                f'<p style="color:#5C5A4F;font-size: 0.98rem;margin-bottom:.3rem">'
                f'<em>Checking: {condition} | {months} months | {hospital}</em></p>',
                unsafe_allow_html=True,
            )
            _show_result(elig_result)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Risk Alerts
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    if not (st.session_state.ingested and st.session_state.chain is not None):
        _not_ready_msg()
    else:
        RISK_META = {
            "waiting_period": ("⏳", "Waiting Period"),
            "exclusions":     ("🚫", "Policy Exclusions"),
            "caps":           ("📉", "Coverage Caps / Sublimits"),
            "copay":          ("💸", "Co-payment Clause"),
            "disease_caps":   ("🏥", "Disease-Specific Caps"),
        }
        TAG_ICONS  = {"high": "🔴 HIGH RISK", "medium": "🟡 MEDIUM RISK", "low": "🟢 LOW RISK"}
        TAG_STYLES = {"high": "tag-high", "medium": "tag-medium", "low": "tag-low"}
        CARD_CLS   = {"high": "risk-high",  "medium": "risk-medium",  "low": "risk-low"}

        col_ctrl, col_res = st.columns([0.28, 0.72], gap="large")

        with col_ctrl:
            st.markdown('<div class="pd-card">', unsafe_allow_html=True)
            st.markdown('<div class="pd-label">⚠️ Risk Analysis</div>', unsafe_allow_html=True)
            st.markdown(
                '<p style="color:#5C5A4F;font-size: 0.95rem;margin-bottom:.8rem">'
                'Auto-scan for waiting periods, exclusions, caps, co-pay, and disease caps.</p>',
                unsafe_allow_html=True,
            )
            scan_btn = st.button("🔍  Scan for Risks", key="risk_scan_btn")
            if st.session_state.risk_data:
                st.caption("✓ Scan complete — see results on the right.")
            st.markdown("</div>", unsafe_allow_html=True)

        if scan_btn:
            with col_res:
                st.session_state.risk_data = _run_risk_scan(st.session_state.chain)
            st.rerun()

        with col_res:
            if st.session_state.risk_data is None:
                st.markdown("""
<div class="pd-card" style="min-height:260px;display:flex;flex-direction:column;
     align-items:center;justify-content:center;text-align:center;gap:.7rem">
  <div style="font-size: 2.42rem">⚠️</div>
  <div style="font-size: 1.1rem;font-weight:600;color:#2B2B2B">No scan yet</div>
  <div style="color:#5C5A4F;font-size: 0.95rem">Click "Scan for Risks" to analyse the policy.</div>
</div>""", unsafe_allow_html=True)
            else:
                data   = st.session_state.risk_data
                levels = {k: _risk_level(k, data[k]) for k, _ in RISK_QUESTIONS}
                counts = {"high": 0, "medium": 0, "low": 0}
                for lv in levels.values():
                    counts[lv] += 1

                s1, s2, s3 = st.columns(3)
                for col_s, lvl, label, color in [
                    (s1, "high",   "High Risk",   "#DC2626"),
                    (s2, "medium", "Medium Risk", "#B45309"),
                    (s3, "low",    "Low Risk",    "#047857"),
                ]:
                    with col_s:
                        st.markdown(
                            f'<div style="background:#FFFFFF;border:1px solid #E0DBC5;'
                            f'border-radius:10px;padding:.65rem;text-align:center;'
                            f'box-shadow:0 1px 3px rgba(0,0,0,0.04)">'
                            f'<div style="font-size: 1.92rem;font-weight:700;color:{color}">'
                            f'{counts[lvl]}</div>'
                            f'<div style="font-size: 0.88rem;color:#7A7760">{label}</div></div>',
                            unsafe_allow_html=True,
                        )

                st.markdown("<br>", unsafe_allow_html=True)

                for key, _ in RISK_QUESTIONS:
                    icon, title = RISK_META[key]
                    lvl   = levels[key]
                    ans   = data[key]
                    exp   = (ans.get("explanation") or "").strip()
                    short = exp[:200] + "…" if len(exp) > 200 else exp
                    st.markdown(
                        f'<div class="risk-card {CARD_CLS[lvl]}">'
                        f'<div class="risk-icon">{icon}</div>'
                        f'<div style="flex:1">'
                        f'<span class="risk-tag {TAG_STYLES[lvl]}">{TAG_ICONS[lvl]}</span>'
                        f'<div class="risk-title">{title}</div>'
                        f'<div class="risk-detail">{short}</div>'
                        f'</div></div>',
                        unsafe_allow_html=True,
                    )


# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — Coverage Score
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    if not (st.session_state.ingested and st.session_state.chain is not None):
        _not_ready_msg()
    else:
        col_l, col_r = st.columns([0.3, 0.7], gap="large")

        with col_l:
            st.markdown('<div class="pd-card">', unsafe_allow_html=True)
            st.markdown('<div class="pd-label">📊 Coverage Score</div>', unsafe_allow_html=True)
            st.markdown(
                '<p style="color:#5C5A4F;font-size: 0.95rem;margin-bottom:.8rem">'
                'Compute a 0–100 score based on key policy risk factors.</p>',
                unsafe_allow_html=True,
            )
            score_btn = st.button("📊  Compute Score", key="score_btn")
            st.markdown(
                '<p style="color:#7A7760;font-size: 0.88rem;margin-top:.4rem">'
                'Reuses Risk Alerts data if already scanned.</p>',
                unsafe_allow_html=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

        with col_r:
            if score_btn:
                if st.session_state.risk_data is None:
                    with st.spinner("Running risk scan…"):
                        st.session_state.risk_data = _run_risk_scan(st.session_state.chain)

                score, deductions = _compute_score(st.session_state.risk_data)

                if score >= 80:
                    s_color, s_level, s_bar = "#047857", "🟢 Low Risk",    score / 100
                elif score >= 50:
                    s_color, s_level, s_bar = "#B45309", "🟡 Medium Risk", score / 100
                else:
                    s_color, s_level, s_bar = "#DC2626", "🔴 High Risk",   score / 100

                st.markdown(
                    f'<div class="score-display">'
                    f'<div class="score-number" style="color:{s_color}">{score}</div>'
                    f'<div class="score-label">/ 100 — Coverage Score</div>'
                    f'<div class="score-level">{s_level}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                st.progress(s_bar)

                if deductions:
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="pd-label">⬇ Point Deductions</div>', unsafe_allow_html=True)
                    for icon, reason, pts in deductions:
                        st.markdown(
                            f'<div style="display:flex;align-items:center;gap:.7rem;'
                            f'background:#FFFFFF;border:1px solid #E0DBC5;border-radius:10px;'
                            f'padding:.6rem .9rem;margin-bottom:.4rem;'
                            f'box-shadow:0 1px 3px rgba(0,0,0,0.04)">'
                            f'<span style="font-size: 1.22rem">{icon}</span>'
                            f'<span style="flex:1;font-size: 0.98rem;color:#2B2B2B">{reason}</span>'
                            f'<span style="font-weight:700;color:#DC2626;font-size: 1rem">{pts}</span>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                else:
                    st.success("No deductions — excellent coverage!")
            else:
                st.markdown("""
<div class="pd-card" style="min-height:230px;display:flex;flex-direction:column;
     align-items:center;justify-content:center;text-align:center;gap:.7rem">
  <div style="font-size: 2.92rem;color:#7A7760">📊</div>
  <div style="font-size: 1.1rem;font-weight:600;color:#2B2B2B">Score not computed yet</div>
  <div style="color:#5C5A4F;font-size: 0.95rem">Click "Compute Score" to start.</div>
</div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 — Multi-Policy Comparison
# ══════════════════════════════════════════════════════════════════════════════
with tab5:
    CMP_QUESTIONS = [
        ("waiting", "What is the waiting period for this policy?"),
        ("cardiac", "Is cardiac surgery (bypass, angioplasty, valve replacement) covered?"),
        ("excl",    "What are the main exclusions in this policy?"),
        ("room",    "What is the room rent limit or sub-limit in this policy?"),
    ]
    CMP_LABELS = {
        "waiting": "⏳ Waiting Period",
        "cardiac": "❤️ Cardiac Surgery",
        "excl":    "🚫 Exclusions",
        "room":    "🛏 Room Rent Limit",
    }

    ua, ub = st.columns(2, gap="large")

    with ua:
        st.markdown('<div class="pd-card">', unsafe_allow_html=True)
        st.markdown('<div class="pd-label">Policy A</div>', unsafe_allow_html=True)
        file_a = st.file_uploader("Policy A PDF", type=["pdf"],
                                  label_visibility="collapsed", key="cmp_a_upload")
        st.markdown('<div class="ingest-btn">', unsafe_allow_html=True)
        btn_a  = st.button("⚡  Ingest Policy A", disabled=(file_a is None), key="cmp_a_ingest")
        st.markdown('</div>', unsafe_allow_html=True)
        if btn_a and file_a:
            with st.spinner(f"Indexing {file_a.name}…"):
                ok = _ingest_to_chain(file_a.read(), file_a.name, "chain_A", "", "file_A")
            if ok:
                st.session_state.cmp_results = None
                st.success(f"✓ A: *{file_a.name}*")
        elif st.session_state.file_A and not btn_a:
            st.success(f"✓ A: *{st.session_state.file_A}*")
        st.markdown("</div>", unsafe_allow_html=True)

    with ub:
        st.markdown('<div class="pd-card">', unsafe_allow_html=True)
        st.markdown('<div class="pd-label">Policy B</div>', unsafe_allow_html=True)
        file_b = st.file_uploader("Policy B PDF", type=["pdf"],
                                  label_visibility="collapsed", key="cmp_b_upload")
        st.markdown('<div class="ingest-btn">', unsafe_allow_html=True)
        btn_b  = st.button("⚡  Ingest Policy B", disabled=(file_b is None), key="cmp_b_ingest")
        st.markdown('</div>', unsafe_allow_html=True)
        if btn_b and file_b:
            with st.spinner(f"Indexing {file_b.name}…"):
                ok = _ingest_to_chain(file_b.read(), file_b.name, "chain_B", "", "file_B")
            if ok:
                st.session_state.cmp_results = None
                st.success(f"✓ B: *{file_b.name}*")
        elif st.session_state.file_B and not btn_b:
            st.success(f"✓ B: *{st.session_state.file_B}*")
        st.markdown("</div>", unsafe_allow_html=True)

    both_ready = (st.session_state.chain_A is not None and
                  st.session_state.chain_B is not None)

    cmp_btn = st.button("⚖️  Compare Policies", disabled=not both_ready, key="cmp_run")
    if not both_ready:
        st.caption("Ingest both policies to enable comparison.")

    if cmp_btn and both_ready:
        results = []
        total   = len(CMP_QUESTIONS) * 2
        prog    = st.progress(0, text="Comparing policies…")
        for idx, (key, q) in enumerate(CMP_QUESTIONS):
            prog.progress((idx * 2 + 1) / total, text=f"Policy A — {q[:47]}…")
            ans_a = _ask(q, st.session_state.chain_A)
            prog.progress((idx * 2 + 2) / total, text=f"Policy B — {q[:47]}…")
            ans_b = _ask(q, st.session_state.chain_B)
            results.append({"key": key, "question": q, "a": ans_a, "b": ans_b})
        prog.empty()
        st.session_state.cmp_results = results
        st.rerun()

    if st.session_state.cmp_results:
        results = st.session_state.cmp_results

        _h, ha, hb = st.columns([0.22, 1, 1], gap="medium")
        with ha:
            st.markdown(
                f'<div class="cmp-header">📄 {st.session_state.file_A or "Policy A"}</div>',
                unsafe_allow_html=True,
            )
        with hb:
            st.markdown(
                f'<div class="cmp-header">📄 {st.session_state.file_B or "Policy B"}</div>',
                unsafe_allow_html=True,
            )

        for row in results:
            rl, ra, rb = st.columns([0.22, 1, 1], gap="medium")
            key = row["key"]
            with rl:
                st.markdown(
                    f'<div style="padding:.65rem 0;color:#7A7760;font-size: 0.88rem;'
                    f'font-weight:600;text-align:right;text-transform:uppercase;'
                    f'letter-spacing:.07em">{CMP_LABELS[key]}</div>',
                    unsafe_allow_html=True,
                )
            dec_colors = {"YES": ("#047857", "✅"), "NO": ("#DC2626", "❌"), "UNCERTAIN": ("#B45309", "⚠️")}
            for col_c, side in [(ra, "a"), (rb, "b")]:
                ans   = row[side]
                dec   = (ans.get("decision") or "UNCERTAIN").upper()
                expl  = (ans.get("explanation") or "—").strip()
                short = expl[:230] + "…" if len(expl) > 230 else expl
                color, icon = dec_colors.get(dec, ("#7A7760", "❓"))
                with col_c:
                    st.markdown(
                        f'<div class="cmp-cell">'
                        f'<div style="font-weight:700;color:{color};font-size: 0.98rem;margin-bottom:.3rem">'
                        f'{icon} {dec}</div>'
                        f'<div style="font-size: 0.94rem;color:#5C5A4F;line-height:1.5">{short}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

    elif not cmp_btn:
        st.markdown("""
<div class="pd-card" style="min-height:190px;display:flex;flex-direction:column;
     align-items:center;justify-content:center;text-align:center;gap:.7rem">
  <div style="font-size: 2.42rem">⚖️</div>
  <div style="font-size: 1.1rem;font-weight:600;color:#2B2B2B">No comparison yet</div>
  <div style="color:#5C5A4F;font-size: 0.95rem;max-width:320px">
    Ingest two policy PDFs above, then click Compare Policies.
  </div>
</div>""", unsafe_allow_html=True)
