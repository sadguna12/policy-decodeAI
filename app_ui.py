"""
app_ui.py — Policy-Decode AI: Anti-Gravity Redesign
4 Tabs: Upload | Ask | Summary | Citations
Run: streamlit run app_ui.py
"""

import os
import json
import time
import tempfile
from pathlib import Path

import streamlit as st
if "policy_ready" not in st.session_state:
    st.session_state.policy_ready = False
if "filename" not in st.session_state:
    st.session_state.filename = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "all_citations" not in st.session_state:
    st.session_state.all_citations = []
if "summary" not in st.session_state:
    st.session_state.summary = {}
if "clarity_score" not in st.session_state:
    st.session_state.clarity_score = 0
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "📄 Upload"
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

# ── Global CSS — Anti-Gravity Aesthetic ───────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=Inter:wght@300;400;500&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
  --bg: #080B14;
  --surface: rgba(255,255,255,0.04);
  --border: rgba(255,255,255,0.08);
  --teal: #00D4AA;
  --gold: #F0B429;
  --indigo: #6366F1;
  --red: #F87171;
  --green: #34D399;
  --amber: #FBBF24;
  --text: #E2E8F0;
  --muted: #64748B;
  --font-head: 'Space Grotesk', sans-serif;
  --font-body: 'Inter', sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
}

/* Hide Streamlit default UI chrome */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* Dark background */
.stApp { background: var(--bg) !important; color: var(--text) !important; }
.block-container { padding: 1.5rem 2.2rem 2rem; max-width: 1300px; }

/* Background Orbs */
.stApp::before {
  content: "";
  position: fixed; top: -200px; left: -200px;
  width: 600px; height: 600px; border-radius: 50%;
  background: radial-gradient(circle, rgba(0,212,170,0.06) 0%, transparent 70%);
  pointer-events: none; z-index: 0;
}
.stApp::after {
  content: "";
  position: fixed; bottom: -200px; right: -200px;
  width: 500px; height: 500px; border-radius: 50%;
  background: radial-gradient(circle, rgba(99,102,241,0.06) 0%, transparent 70%);
  pointer-events: none; z-index: 0;
}

/* Glass card mixin */
.glass-card {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: 16px !important;
  backdrop-filter: blur(20px) !important;
  box-shadow: 0 8px 40px rgba(0,0,0,0.4) !important;
  padding: 24px;
  margin-bottom: 20px;
}

/* Floating animation */
@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-8px); }
}
.float-icon { animation: float 4s ease-in-out infinite; }

/* Custom Headings */
.hero-head {
  font-family: var(--font-head);
  font-size: 36px; font-weight: 700; color: #FFFFFF;
  text-align: center; margin-bottom: 8px;
}
.hero-head span { color: var(--teal); }
.hero-sub {
  font-family: var(--font-body);
  font-size: 16px; color: var(--muted);
  text-align: center; margin-bottom: 32px;
}

/* Tab styling */
.stTabs [data-baseweb="tab-list"] {
  background: rgba(255,255,255,0.03) !important;
  border-radius: 12px !important; padding: 6px !important;
  border: 1px solid var(--border) !important;
  gap: 8px !important;
  justify-content: center !important;
  margin-bottom: 24px !important;
}
.stTabs [data-baseweb="tab"] {
  color: var(--muted) !important; font-family: var(--font-head) !important;
  font-weight: 500 !important; border-radius: 8px !important;
  padding: 8px 20px !important;
  transition: all 0.2s !important;
  border-bottom: none !important;
  background: transparent !important;
}
.stTabs [data-baseweb="tab"]:hover {
  color: var(--teal) !important;
  background: rgba(255,255,255,0.02) !important;
}
.stTabs [aria-selected="true"] {
  color: var(--teal) !important;
  background: rgba(0,212,170,0.1) !important;
  box-shadow: 0 0 15px rgba(0,212,170,0.1) !important;
}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {
    display: none !important;
}

/* Buttons */
.stButton > button {
  background: linear-gradient(135deg, #00D4AA, #00A88A) !important;
  border: none !important; border-radius: 12px !important;
  color: #080B14 !important; font-weight: 700 !important;
  font-family: var(--font-head) !important;
  height: 48px !important; width: 100% !important;
  transition: all 0.2s ease !important;
}
.stButton > button:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 25px rgba(0,212,170,0.35) !important;
  color: #080B14 !important;
}
.stButton > button:disabled {
  background: rgba(255,255,255,0.05) !important;
  color: var(--muted) !important;
  transform: none !important;
}

/* Chat Bubbles */
.chat-row { display: flex; margin-bottom: 20px; gap: 12px; }
.chat-row.user { justify-content: flex-end; }
.chat-bubble {
  max-width: 80%; padding: 16px 20px; border-radius: 16px;
  font-family: var(--font-body); font-size: 15px; line-height: 1.5;
}
.chat-bubble.user {
  background: rgba(0,212,170,0.1) !important;
  border: 1px solid rgba(0,212,170,0.2) !important;
  color: #FFFFFF !important; border-bottom-right-radius: 4px;
}
.chat-bubble.ai {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  color: var(--text) !important; border-bottom-left-radius: 4px;
  backdrop-filter: blur(10px);
}

/* Citation Chips */
.citation-chip {
  display: inline-flex; align-items: center; gap: 6px;
  background: rgba(255,255,255,0.05); border: 1px solid var(--border);
  padding: 4px 10px; border-radius: 8px; font-size: 12px;
  color: var(--gold); font-family: var(--font-mono); margin: 4px;
  cursor: pointer; transition: all 0.2s;
}
.citation-chip:hover { background: rgba(240,180,41,0.1); border-color: var(--gold); }

/* Sticky Input */
.stChatInput {
  position: fixed; bottom: 30px; left: 50%; transform: translateX(-50%);
  width: 100%; max-width: 800px; z-index: 100;
}

</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
for _k, _v in [
    ("chain",           None),
    ("retriever",       None),
    ("policy_ready",    False),
    ("filename",        None),
    ("messages",        []),
    ("all_citations",   []),
    ("summary",         {}),
    ("clarity_score",   0),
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


def _ingest_to_chain(pdf_bytes, filename):
    from app.ingest import ingest_pdf
    from app.chain import build_chain
    try:
        # 1 — Ingest
        ingest_pdf(pdf_bytes, filename)

        # 2 — Clear caches
        st.cache_resource.clear()
        st.cache_data.clear()

        # 3 — Reset session state for new policy
        st.session_state.messages = []
        st.session_state.all_citations = []
        st.session_state.summary = {}
        st.session_state.clarity_score = 0
        
        # 4 — Build fresh chain
        st.session_state.chain = build_chain()
        st.session_state.policy_ready = True
        st.session_state.filename = filename
        return True
    except Exception as exc:
        st.error(f"Ingestion failed: {exc}")
        return False


def _ask(question, chain):
    from app.chain import ask
    return ask(question, chain)


def _badge(decision):
    icon_map = {
        "YES": "✅",
        "NO": "❌",
        "UNCERTAIN": "⚠️"
    }
    label_map = {
        "YES": "COVERED",
        "NO": "NOT COVERED",
        "UNCERTAIN": "UNCERTAIN"
    }
    icon = icon_map.get(decision.upper(), "⚠️")
    label = label_map.get(decision.upper(), decision.upper())
    # For the redesign, we'll use a glass pill style
    return f'<div class="citation-chip" style="font-size:14px; padding:6px 12px; border-radius:30px">{icon} {label}</div>'


def _not_ready_msg():
    st.warning("⬆ Upload and ingest a PDF in the **📄 Upload** tab first.")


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


# ── Background Orbs (CSS injected above) ───────────────────────────────────

# ── Hero Section ─────────────────────────────────────────────────────────────
st.markdown('<div class="hero-head">Policy-Decode <span>AI</span></div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">Deep behavioral analysis & coverage intelligence for your health insurance</div>', unsafe_allow_html=True)

# ── Tabs Navigation ──────────────────────────────────────────────────────────
tabs = st.tabs(["📄 Upload", "💬 Ask", "📊 Summary", "🔍 Citations"])
tab_upload, tab_ask, tab_summary, tab_citations = tabs

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — UPLOAD
# ══════════════════════════════════════════════════════════════════════════════
with tab_upload:
    st.markdown('<div style="max-width:800px; margin: 0 auto;">', unsafe_allow_html=True)
    
    st.markdown('<div class="glass-card" style="text-align:center; padding: 40px;">', unsafe_allow_html=True)
    st.markdown('<div class="float-icon" style="font-size: 64px; margin-bottom: 20px;">📄</div>', unsafe_allow_html=True)
    st.markdown('<h2 style="font-family:var(--font-head); margin-bottom: 12px;">Decode Your Policy in Seconds</h2>', unsafe_allow_html=True)
    st.markdown('<p style="color:var(--muted); margin-bottom: 32px;">Securely upload your health insurance PDF for instant analysis</p>', unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader("Upload Policy PDF", type=["pdf"], label_visibility="collapsed")
    
    st.markdown('<div style="margin-top: 24px;">', unsafe_allow_html=True)
    if st.button("🚀 Analyze Policy", disabled=uploaded_file is None):
        with st.status("🛸 Initializing Neural Engine...", expanded=True) as status:
            st.write("Reading policy structure...")
            time.sleep(1)
            st.write("Extracting clinical requirements...")
            # Real ingestion
            ok = _ingest_to_chain(uploaded_file.read(), uploaded_file.name)
            if ok:
                st.write("Indexing vector manifold...")
                time.sleep(1)
                status.update(label="✅ Policy Decoded Successfully!", state="complete", expanded=False)
                st.balloons()
                st.rerun() # Refresh to update ready state
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Sample Policies
    st.markdown('<div style="margin-top: 40px; border-top: 1px solid var(--border); padding-top: 24px;">', unsafe_allow_html=True)
    st.markdown('<p style="font-size: 13px; color: var(--muted); text-transform: uppercase; letter-spacing: 1px; margin-bottom: 16px;">Try a Sample Policy</p>', unsafe_allow_html=True)
    col_s1, col_s2, _ = st.columns([1,1,2])
    with col_s1:
        if st.button("📄 Sample Policy 1", key="sample_1"):
             with open("data/raw/sample_policy.pdf", "rb") as f:
                 _ingest_to_chain(f.read(), "sample_policy.pdf")
             st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True) # close glass-card
    st.markdown('</div>', unsafe_allow_html=True) # close max-width


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — ASK
# ══════════════════════════════════════════════════════════════════════════════
with tab_ask:
    if not st.session_state.policy_ready:
        st.markdown('<div class="glass-card" style="text-align:center; padding: 60px;">', unsafe_allow_html=True)
        st.markdown('<div style="font-size: 48px; margin-bottom: 20px;">🔒</div>', unsafe_allow_html=True)
        st.markdown('<h3>Knowledge Base Not Initialized</h3>', unsafe_allow_html=True)
        st.markdown('<p style="color:var(--muted);">Please upload and analyze a policy in the 📄 Upload tab first.</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        # Sticky status bar
        st.markdown(f'''
            <div style="background: rgba(255,255,255,0.02); border: 1px solid var(--border); 
                        padding: 10px 20px; border-radius: 12px; display: flex; 
                        align-items: center; justify-content: space-between; margin-bottom: 20px;">
                <div style="display: flex; align-items: center; gap: 10px;">
                    <div style="width: 8px; height: 8px; border-radius: 50%; background: var(--teal); box-shadow: 0 0 10px var(--teal);"></div>
                    <span style="font-family: var(--font-head); font-weight: 600; color: #FFFFFF;">{st.session_state.filename}</span>
                </div>
                <span style="font-size: 12px; color: var(--muted); font-family: var(--font-mono);">ACTIVE SESSION</span>
            </div>
        ''', unsafe_allow_html=True)

        # Chat display
        chat_container = st.container()
        with chat_container:
            if not st.session_state.messages:
                # Suggestion chips
                st.markdown('<div style="margin-top: 40px; text-align: center;">', unsafe_allow_html=True)
                st.markdown('<p style="color:var(--muted); margin-bottom: 20px;">Common Inquiries</p>', unsafe_allow_html=True)
                cols = st.columns(2)
                suggestions = ["Is cardiac surgery covered?", "What is the waiting period?", "Does it cover pre-existing diseases?", "What are the room rent sublimits?"]
                for i, sugg in enumerate(suggestions):
                    with cols[i % 2]:
                        if st.button(f"🔍 {sugg}", key=f"sugg_{i}"):
                            # Trigger search logic (simplified for implementation)
                            with st.spinner("Decoding Policy..."):
                                res = _cached_ask(sugg)
                                st.session_state.messages.append({"role": "user", "content": sugg})
                                st.session_state.messages.append({"role": "ai", "content": res})
                                # Collect citations
                                for cite in res.get("citations", []):
                                    if cite not in st.session_state.all_citations:
                                        st.session_state.all_citations.append(cite)
                                st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

            for msg in st.session_state.messages:
                if msg["role"] == "user":
                    st.markdown(f'''
                        <div class="chat-row user">
                            <div class="chat-bubble user">{msg["content"]}</div>
                        </div>
                    ''', unsafe_allow_html=True)
                else:
                    res = msg["content"]
                    decision = res.get("decision", "UNCERTAIN").upper()
                    explanation = res.get("explanation", "No explanation available.")
                    citations = res.get("citations", [])
                    
                    st.markdown(f'''
                        <div class="chat-row ai">
                            <div class="chat-bubble ai">
                                <div style="font-family: var(--font-head); font-weight: 700; color: var(--teal); margin-bottom: 8px;">BEHAVIORAL ANALYSIS </div>
                                <div style="margin-bottom: 12px;">{explanation}</div>
                                <div style="display:flex; flex-wrap: wrap; gap: 8px;">
                                    {_badge(decision)}
                                    <span style="font-size: 12px; color:var(--muted); font-family: var(--font-mono); margin-left: auto;">{len(citations)} citations</span>
                                </div>
                            </div>
                        </div>
                    ''', unsafe_allow_html=True)

        # Chat Input (Simulated via st.text_input for fixed positioning custom CSS)
        prompt = st.chat_input("Query the policy manifold...")
        if prompt:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.spinner("Accessing knowledge manifold..."):
                res = _cached_ask(prompt)
                st.session_state.messages.append({"role": "ai", "content": res})
                for cite in res.get("citations", []):
                    if cite not in st.session_state.all_citations:
                        st.session_state.all_citations.append(cite)
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — SUMMARY
# ══════════════════════════════════════════════════════════════════════════════
with tab_summary:
    if not st.session_state.policy_ready:
        st.markdown('<div class="glass-card" style="text-align:center; padding: 60px;">🔒 Knowledge base not active.</div>', unsafe_allow_html=True)
    else:
        # Automated Risk Scan for Summary
        if not st.session_state.summary:
            with st.spinner("Synthesizing policy summary..."):
                # Run the standard risk questions to populate cards
                risk_data = _run_risk_scan(st.session_state.chain)
                st.session_state.summary = risk_data
                score, _ = _compute_score(risk_data)
                st.session_state.clarity_score = score

        s_col1, s_col2 = st.columns([1, 1], gap="large")
        
        with s_col1:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown('<h3 style="font-family:var(--font-head); margin-bottom:20px;">Policy Clarity Score</h3>', unsafe_allow_html=True)
            
            # Simple SVG Circle
            score = st.session_state.clarity_score
            color = "#34D399" if score > 70 else "#FBBF24" if score > 40 else "#F87171"
            st.markdown(f'''
                <div style="display: flex; justify-content: center; align-items: center; position: relative; margin-bottom: 20px;">
                    <svg width="200" height="200" viewBox="0 0 200 200">
                        <circle cx="100" cy="100" r="90" fill="none" stroke="rgba(255,255,255,0.05)" stroke-width="12" />
                        <circle cx="100" cy="100" r="90" fill="none" stroke="{color}" stroke-width="12" 
                                stroke-dasharray="{score * 5.65}, 565" stroke-linecap="round" transform="rotate(-90 100 100)" />
                    </svg>
                    <div style="position: absolute; font-size: 48px; font-weight: 700; font-family: var(--font-head);">{score}</div>
                </div>
                <p style="text-align:center; color: var(--muted); font-size: 14px;">The score reflects the transparency and customer-friendliness of the policy text.</p>
            ''', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with s_col2:
            st.markdown('<div class="glass-card" style="border-left: 4px solid var(--teal);">', unsafe_allow_html=True)
            st.markdown('<h4 style="color:var(--teal);">✅ Key Coverage</h4>', unsafe_allow_html=True)
            st.write(st.session_state.summary.get("caps", {}).get("explanation", "Extracting..."))
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="glass-card" style="border-left: 4px solid var(--red);">', unsafe_allow_html=True)
            st.markdown('<h4 style="color:var(--red);">🚫 Critical Exclusions</h4>', unsafe_allow_html=True)
            st.write(st.session_state.summary.get("exclusions", {}).get("explanation", "Extracting..."))
            st.markdown('</div>', unsafe_allow_html=True)

        col_b1, col_b2 = st.columns(2)
        with col_b1:
            st.markdown('<div class="glass-card" style="border-left: 4px solid var(--amber);">', unsafe_allow_html=True)
            st.markdown('<h4 style="color:var(--amber);">⏳ Waiting Periods</h4>', unsafe_allow_html=True)
            st.write(st.session_state.summary.get("waiting_period", {}).get("explanation", "Extracting..."))
            st.markdown('</div>', unsafe_allow_html=True)
        with col_b2:
            st.markdown('<div class="glass-card" style="border-left: 4px solid var(--indigo);">', unsafe_allow_html=True)
            st.markdown('<h4 style="color:var(--indigo);">💸 Co-payments</h4>', unsafe_allow_html=True)
            st.write(st.session_state.summary.get("copay", {}).get("explanation", "Extracting..."))
            st.markdown('</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — CITATIONS
# ══════════════════════════════════════════════════════════════════════════════
with tab_citations:
    if not st.session_state.all_citations:
        st.markdown('<div class="glass-card" style="text-align:center; padding: 60px;">No source references extracted in this session.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<h3 style="font-family:var(--font-head); margin-bottom: 24px;">Source Verifications</h3>', unsafe_allow_html=True)
        for i, cite in enumerate(st.session_state.all_citations):
            with st.container():
                st.markdown(f'''
                    <div class="glass-card" style="padding: 20px; border-left: 2px solid var(--gold);">
                        <div style="display:flex; justify-content: space-between; margin-bottom: 12px;">
                            <span style="font-family: var(--font-mono); color: var(--gold); font-size: 13px;">SOURCE REF #{i+1}</span>
                            <span style="background: rgba(240,180,41,0.1); color: var(--gold); padding: 2px 8px; border-radius: 4px; font-size: 11px;">PAGE {cite.get("page", "?")}</span>
                        </div>
                        <div style="color: var(--muted); font-size: 14px; font-weight: 600; text-transform: uppercase; margin-bottom: 8px;">{cite.get("section", "General Provisions")}</div>
                        <div style="font-style: italic; color: var(--text); font-size: 15px; line-height: 1.6;">"{cite.get("excerpt", "")}"</div>
                    </div>
                ''', unsafe_allow_html=True)
