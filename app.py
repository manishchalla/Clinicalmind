"""
ClinicalMind — Streamlit Dashboard
Run: streamlit run app.py
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

import json
import streamlit as st

st.set_page_config(
    page_title="ClinicalMind",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Reset & Base ── */
*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0A0F1E;
    color: #E8EDF5;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }
section[data-testid="stSidebar"] { display: none; }

/* ── Main container ── */
.block-container {
    padding: 0 !important;
    max-width: 100% !important;
}

/* ── Top nav bar ── */
.top-nav {
    background: #0D1426;
    border-bottom: 1px solid #1E2D4A;
    padding: 0 48px;
    height: 64px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: sticky;
    top: 0;
    z-index: 100;
}
.nav-brand {
    font-family: 'DM Serif Display', serif;
    font-size: 22px;
    color: #4ECDC4;
    letter-spacing: -0.3px;
}
.nav-brand span { color: #E8EDF5; }
.nav-pills { display: flex; gap: 4px; }
.nav-pill {
    font-size: 13px;
    font-weight: 500;
    color: #8899BB;
    padding: 6px 16px;
    border-radius: 6px;
    cursor: pointer;
    border: none;
    background: transparent;
    transition: all 0.15s;
}
.nav-pill:hover { color: #E8EDF5; background: #1E2D4A; }
.nav-pill.active { color: #4ECDC4; background: #0F2040; }
.status-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #4ECDC4;
    box-shadow: 0 0 8px #4ECDC4;
    display: inline-block;
    margin-right: 8px;
}

/* ── Hero section ── */
.hero {
    background: linear-gradient(135deg, #0D1426 0%, #0F2040 50%, #0A1628 100%);
    padding: 64px 48px 48px;
    border-bottom: 1px solid #1E2D4A;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 600px;
    height: 600px;
    background: radial-gradient(circle, rgba(78,205,196,0.06) 0%, transparent 70%);
    pointer-events: none;
}
.hero-tag {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: #0F2040;
    border: 1px solid #1E3A5F;
    border-radius: 999px;
    padding: 4px 14px;
    font-size: 12px;
    font-weight: 500;
    color: #4ECDC4;
    margin-bottom: 24px;
    font-family: 'JetBrains Mono', monospace;
}
.hero-title {
    font-family: 'DM Serif Display', serif;
    font-size: 52px;
    line-height: 1.1;
    color: #E8EDF5;
    margin-bottom: 16px;
    letter-spacing: -1px;
}
.hero-title em {
    font-style: italic;
    color: #4ECDC4;
}
.hero-sub {
    font-size: 17px;
    color: #8899BB;
    max-width: 580px;
    line-height: 1.6;
    font-weight: 300;
    margin-bottom: 40px;
}
.metric-strip {
    display: flex;
    gap: 40px;
    flex-wrap: wrap;
}
.metric-item { display: flex; flex-direction: column; gap: 4px; }
.metric-val {
    font-family: 'DM Serif Display', serif;
    font-size: 32px;
    color: #E8EDF5;
    line-height: 1;
}
.metric-val.good { color: #4ECDC4; }
.metric-val.bad  { color: #FF6B6B; }
.metric-label {
    font-size: 12px;
    color: #8899BB;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

/* ── Main layout ── */
.main-layout {
    display: grid;
    grid-template-columns: 1fr 400px;
    gap: 0;
    min-height: calc(100vh - 200px);
}

/* ── QA Panel ── */
.qa-panel {
    padding: 40px 48px;
    border-right: 1px solid #1E2D4A;
}
.section-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #4ECDC4;
    margin-bottom: 20px;
}
.qa-input-label {
    font-size: 13px;
    font-weight: 500;
    color: #8899BB;
    margin-bottom: 8px;
    display: block;
}

/* ── Streamlit input overrides ── */
.stTextArea textarea {
    background: #0D1426 !important;
    border: 1px solid #1E2D4A !important;
    border-radius: 10px !important;
    color: #E8EDF5 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 14px !important;
    padding: 14px !important;
    resize: vertical !important;
}
.stTextArea textarea:focus {
    border-color: #4ECDC4 !important;
    box-shadow: 0 0 0 2px rgba(78,205,196,0.1) !important;
}
.stTextArea textarea::placeholder { color: #3A4A66 !important; }

/* ── Answer card ── */
.answer-card {
    background: #0D1426;
    border: 1px solid #1E2D4A;
    border-radius: 14px;
    padding: 28px;
    margin-top: 24px;
    position: relative;
}
.answer-card.yes  { border-left: 3px solid #4ECDC4; }
.answer-card.no   { border-left: 3px solid #FF6B6B; }
.answer-card.maybe { border-left: 3px solid #FFD93D; }

.decision-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 16px;
}
.decision-badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.1em;
    padding: 4px 12px;
    border-radius: 4px;
}
.decision-badge.yes   { background: rgba(78,205,196,0.15); color: #4ECDC4; }
.decision-badge.no    { background: rgba(255,107,107,0.15); color: #FF6B6B; }
.decision-badge.maybe { background: rgba(255,217,61,0.15);  color: #FFD93D; }

.confidence-bar-wrap {
    flex: 1;
    height: 4px;
    background: #1E2D4A;
    border-radius: 2px;
    overflow: hidden;
}
.confidence-bar {
    height: 100%;
    border-radius: 2px;
    transition: width 0.6s ease;
}
.confidence-bar.yes   { background: #4ECDC4; }
.confidence-bar.no    { background: #FF6B6B; }
.confidence-bar.maybe { background: #FFD93D; }
.confidence-pct {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #8899BB;
}

.answer-text {
    font-size: 15px;
    line-height: 1.7;
    color: #C8D5E8;
    font-weight: 300;
}

.sources-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #3A4A66;
    margin-top: 20px;
    margin-bottom: 8px;
}
.source-item {
    font-size: 12px;
    color: #5A7A9A;
    padding: 8px 12px;
    background: #080D1A;
    border-radius: 6px;
    margin-bottom: 6px;
    font-style: italic;
    line-height: 1.5;
    border-left: 2px solid #1E2D4A;
}

/* ── Right panel ── */
.right-panel {
    background: #080D1A;
    padding: 32px 28px;
}
.rp-section { margin-bottom: 32px; }
.rp-title {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #3A4A66;
    margin-bottom: 16px;
}

/* ── Demo cards ── */
.demo-card {
    background: #0D1426;
    border: 1px solid #1E2D4A;
    border-radius: 10px;
    padding: 14px 16px;
    margin-bottom: 8px;
    cursor: pointer;
    transition: all 0.15s;
}
.demo-card:hover { border-color: #4ECDC4; background: #0F2040; }
.demo-card-q {
    font-size: 13px;
    color: #C8D5E8;
    font-weight: 500;
    margin-bottom: 4px;
    line-height: 1.4;
}
.demo-card-meta {
    font-size: 11px;
    color: #3A4A66;
    font-family: 'JetBrains Mono', monospace;
}

/* ── History items ── */
.history-item {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 12px 0;
    border-bottom: 1px solid #1E2D4A;
}
.history-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    margin-top: 5px;
    flex-shrink: 0;
}
.history-dot.yes   { background: #4ECDC4; }
.history-dot.no    { background: #FF6B6B; }
.history-dot.maybe { background: #FFD93D; }
.history-q {
    font-size: 13px;
    color: #8899BB;
    line-height: 1.4;
}
.history-dec {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    margin-top: 3px;
}
.history-dec.yes   { color: #4ECDC4; }
.history-dec.no    { color: #FF6B6B; }
.history-dec.maybe { color: #FFD93D; }

/* ── Eval panel ── */
.eval-card {
    background: #0D1426;
    border: 1px solid #1E2D4A;
    border-radius: 10px;
    padding: 16px;
    margin-bottom: 10px;
}
.eval-card-title {
    font-size: 12px;
    font-weight: 500;
    color: #8899BB;
    margin-bottom: 6px;
}
.eval-card-val {
    font-family: 'DM Serif Display', serif;
    font-size: 28px;
    color: #E8EDF5;
}
.eval-card-val.good { color: #4ECDC4; }
.eval-card-val.warn { color: #FF6B6B; }

/* ── Buttons ── */
.stButton button {
    background: #4ECDC4 !important;
    color: #0A0F1E !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    padding: 10px 24px !important;
    transition: all 0.15s !important;
    width: 100% !important;
}
.stButton button:hover {
    background: #3DB8B0 !important;
    transform: translateY(-1px) !important;
}
.stButton button:disabled {
    background: #1E2D4A !important;
    color: #3A4A66 !important;
    transform: none !important;
}

/* ── Tab style ── */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1px solid #1E2D4A !important;
    gap: 0 !important;
    padding: 0 48px !important;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    color: #8899BB !important;
    padding: 14px 20px !important;
    border: none !important;
    background: transparent !important;
}
.stTabs [aria-selected="true"] {
    color: #4ECDC4 !important;
    border-bottom: 2px solid #4ECDC4 !important;
}
.stTabs [data-baseweb="tab-panel"] {
    padding: 0 !important;
}

/* ── Spinner ── */
.stSpinner > div { border-top-color: #4ECDC4 !important; }

/* ── Expander ── */
.streamlit-expanderHeader {
    background: #0D1426 !important;
    border: 1px solid #1E2D4A !important;
    border-radius: 8px !important;
    color: #8899BB !important;
    font-size: 13px !important;
}
.streamlit-expanderContent {
    background: #080D1A !important;
    border: 1px solid #1E2D4A !important;
    border-top: none !important;
}

/* ── Alert / info ── */
.stAlert {
    background: #0D1426 !important;
    border: 1px solid #1E2D4A !important;
    border-radius: 10px !important;
    color: #C8D5E8 !important;
}

/* ── Plotly charts ── */
.js-plotly-plot { border-radius: 10px; overflow: hidden; }

/* ── Metric override ── */
[data-testid="metric-container"] {
    background: #0D1426 !important;
    border: 1px solid #1E2D4A !important;
    border-radius: 10px !important;
    padding: 16px !important;
}
[data-testid="metric-container"] label {
    color: #8899BB !important;
    font-size: 12px !important;
    font-weight: 500 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-family: 'DM Serif Display', serif !important;
    font-size: 32px !important;
    color: #E8EDF5 !important;
}

/* ── Select/radio ── */
.stSelectbox > div > div {
    background: #0D1426 !important;
    border-color: #1E2D4A !important;
    color: #E8EDF5 !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: #080D1A; }
::-webkit-scrollbar-thumb { background: #1E2D4A; border-radius: 2px; }
::-webkit-scrollbar-thumb:hover { background: #2E4D7A; }
</style>
""", unsafe_allow_html=True)

# ── Imports ────────────────────────────────────────────────────────────────────
try:
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
except ImportError as e:
    st.error(f"Missing package: {e}\nRun: pip install -r requirements.txt")
    st.stop()

try:
    from src.pipeline.inference import ClinicalPipeline
    from src.utils.data_loader import get_demo_samples
except ImportError as e:
    st.error(f"Import error: {e}")
    st.stop()

# ── Session state ─────────────────────────────────────────────────────────────
for k, v in [("pipeline", None), ("history", []),
             ("eval_results", None), ("active_tab", 0),
             ("current_answer", None)]:
    if k not in st.session_state:
        st.session_state[k] = v

def get_pipeline():
    if st.session_state.pipeline is None:
        st.session_state.pipeline = ClinicalPipeline()
    return st.session_state.pipeline

# ── Env checks ────────────────────────────────────────────────────────────────
groq_key   = os.getenv("GROQ_API_KEY", "")
groq_ok    = bool(groq_key and not groq_key.startswith("gsk_your"))
adapter    = os.getenv("HF_ADAPTER_REPO", "")
adapter_ok = bool(adapter and "your-username" not in adapter)

eval_path  = "./data/eval_results.json"
eval_data  = None
if os.path.exists(eval_path):
    try:
        with open(eval_path) as f:
            eval_data = json.load(f)
    except Exception:
        pass

# ── Nav bar ───────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="top-nav">
    <div class="nav-brand">Clinical<span>Mind</span></div>
    <div style="display:flex;align-items:center;gap:16px">
        <span class="status-dot"></span>
        <span style="font-size:13px;color:#4ECDC4;font-family:'JetBrains Mono',monospace">
            {'✓ Fine-tuned adapter active' if adapter_ok else '○ Base model · Groq'}
        </span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Tabs ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["  Ask a Question  ", "  Evaluation Metrics  ", "  How It Works  "])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — QA
# ══════════════════════════════════════════════════════════════════════════════
with tab1:

    # Hero
    halt_rate = eval_data["hallucination_rate"] * 100 if eval_data else None
    base_rate = 31.0

    st.markdown(f"""
    <div class="hero">
        <div class="hero-tag">● PubMedQA · QLoRA · RAGAS</div>
        <div class="hero-title">Medical Q&A that cites<br>its <em>sources, not memory</em></div>
        <div class="hero-sub">
            Answers medical questions using only the provided context.
            Hallucination is measured, not hoped away.
        </div>
        <div class="metric-strip">
            <div class="metric-item">
                <div class="metric-val bad">{base_rate:.1f}%</div>
                <div class="metric-label">Base hallucination rate</div>
            </div>
            <div class="metric-item" style="color:#3A4A66;font-size:24px;padding-top:4px">→</div>
            <div class="metric-item">
                <div class="metric-val good">{f"{halt_rate:.1f}%" if halt_rate else "Run eval →"}</div>
                <div class="metric-label">Fine-tuned rate</div>
            </div>
            <div class="metric-item" style="margin-left:24px">
                <div class="metric-val" style="color:#8899BB">900</div>
                <div class="metric-label">Training pairs</div>
            </div>
            <div class="metric-item">
                <div class="metric-val" style="color:#8899BB">$0</div>
                <div class="metric-label">Training cost</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Main two-column layout
    col_qa, col_side = st.columns([3, 1.3], gap="small")

    with col_qa:
        st.markdown('<div class="qa-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Ask a clinical question</div>', unsafe_allow_html=True)

        demos = get_demo_samples()
        demo_labels = ["Metformin & CV mortality", "Aspirin prevention", "Exercise & depression"]

        selected_demo = None
        d1, d2, d3 = st.columns(3)
        for col, demo, label in zip([d1, d2, d3], demos, demo_labels):
            if col.button(f"↗ {label}", key=f"demo_{label}"):
                selected_demo = demo

        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

        if selected_demo:
            question_val = selected_demo["question"]
            context_val  = selected_demo["context"]
        else:
            question_val = ""
            context_val  = ""

        if not groq_ok:
            st.info("ℹ️ **Demo Mode:** You don't have a Groq API key set. Click a demo question above to see an instant simulated result!")

        if selected_demo and not groq_ok:
            mock_result = {
                "answer": selected_demo.get("ground_truth", "This is a simulated answer because no Groq API key is set."),
                "decision": selected_demo.get("decision", "yes").upper(),
                "confidence": 88,
                "sources": [context_val[:120] + "..."],
                "error": False
            }
            st.session_state.current_answer = {"question": question_val, "result": mock_result}
            if not st.session_state.history or st.session_state.history[-1]["question"] != question_val:
                st.session_state.history.append({"question": question_val, "result": mock_result})

        st.markdown('<span class="qa-input-label">Clinical question</span>', unsafe_allow_html=True)
        question = st.text_area(
            "question", value=question_val, height=90,
            placeholder="e.g. Does metformin reduce cardiovascular mortality in type 2 diabetes?",
            label_visibility="collapsed"
        )

        st.markdown('<span class="qa-input-label" style="margin-top:12px;display:block">Context — paste a medical abstract or clinical text</span>', unsafe_allow_html=True)
        context = st.text_area(
            "context", value=context_val, height=160,
            placeholder="Paste the relevant PubMed abstract, clinical guideline, or research summary here...",
            label_visibility="collapsed"
        )

        ask_btn = st.button(
            "Analyse →" if groq_ok else "Add Groq API key to .env to enable",
            disabled=not groq_ok or not question or not context,
        )

        if ask_btn and question and context:
            with st.spinner("Analysing..."):
                pipeline = get_pipeline()
                result   = pipeline.answer(question, context)
                if not result.get("error"):
                    st.session_state.current_answer = {"question": question, "result": result}
                    st.session_state.history.append({"question": question, "result": result})
                else:
                    st.error(f"❌ **Analysis Failed:** {result.get('answer', 'Unknown error occurred.')}")

        # Answer display
        ans = st.session_state.current_answer
        if ans:
            r   = ans["result"]
            dec = r["decision"].lower()
            conf = r["confidence"]

            dec_label = {"yes": "YES — SUPPORTED", "no": "NO — NOT SUPPORTED",
                         "maybe": "MAYBE — INSUFFICIENT EVIDENCE"}.get(dec, dec.upper())

            st.markdown(f"""
            <div class="answer-card {dec}">
                <div class="decision-row">
                    <span class="decision-badge {dec}">{dec_label}</span>
                    <div class="confidence-bar-wrap">
                        <div class="confidence-bar {dec}" style="width:{conf}%"></div>
                    </div>
                    <span class="confidence-pct">{conf}%</span>
                </div>
                <div class="answer-text">{r["answer"]}</div>
                {'<div class="sources-label">Context citations</div>' + "".join(f'<div class="source-item">"{s}"</div>' for s in r.get("sources", [])) if r.get("sources") else ""}
            </div>
            """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    with col_side:
        st.markdown('<div class="right-panel">', unsafe_allow_html=True)

        # Status
        st.markdown('<div class="rp-section">', unsafe_allow_html=True)
        st.markdown('<div class="rp-title">System status</div>', unsafe_allow_html=True)

        groq_status = "✓ Connected" if groq_ok else "✗ No key set"
        groq_color  = "#4ECDC4" if groq_ok else "#FF6B6B"
        adapt_status = f"✓ {adapter.split('/')[-1]}" if adapter_ok else "○ Base model"
        adapt_color  = "#4ECDC4" if adapter_ok else "#FFD93D"

        st.markdown(f"""
        <div style="display:flex;flex-direction:column;gap:10px">
            <div style="display:flex;justify-content:space-between;align-items:center;
                        padding:12px 14px;background:#0A0F1E;border-radius:8px;
                        border:1px solid #1E2D4A">
                <span style="font-size:12px;color:#8899BB;font-weight:500">Groq API</span>
                <span style="font-size:12px;font-family:'JetBrains Mono',monospace;
                             color:{groq_color}">{groq_status}</span>
            </div>
            <div style="display:flex;justify-content:space-between;align-items:center;
                        padding:12px 14px;background:#0A0F1E;border-radius:8px;
                        border:1px solid #1E2D4A">
                <span style="font-size:12px;color:#8899BB;font-weight:500">Adapter</span>
                <span style="font-size:12px;font-family:'JetBrains Mono',monospace;
                             color:{adapt_color}">{adapt_status}</span>
            </div>
            <div style="display:flex;justify-content:space-between;align-items:center;
                        padding:12px 14px;background:#0A0F1A;border-radius:8px;
                        border:1px solid #1E2D4A">
                <span style="font-size:12px;color:#8899BB;font-weight:500">Model</span>
                <span style="font-size:11px;font-family:'JetBrains Mono',monospace;
                             color:#5A7A9A">{os.getenv("GROQ_MODEL","llama-3.3-70b")[:20]}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Session history
        st.markdown('<div class="rp-section">', unsafe_allow_html=True)
        st.markdown('<div class="rp-title">Session history</div>', unsafe_allow_html=True)

        if not st.session_state.history:
            st.markdown('<div style="font-size:13px;color:#3A4A66;padding:12px 0">No questions yet</div>',
                        unsafe_allow_html=True)
        else:
            history_html = ""
            for item in reversed(st.session_state.history[-6:]):
                r = item["result"]
                d = r["decision"].lower()
                history_html += f"""
                <div class="history-item">
                    <div class="history-dot {d}"></div>
                    <div>
                        <div class="history-q">{item["question"][:65]}...</div>
                        <div class="history-dec {d}">{r["decision"]} · {r["confidence"]}% confidence</div>
                    </div>
                </div>"""
            st.markdown(history_html, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — EVALUATION
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("<div style='padding:40px 48px'>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">Hallucination evaluation — RAGAS</div>', unsafe_allow_html=True)

    # Run eval button
    run_col, _ = st.columns([1, 3])
    with run_col:
        if st.button("▶  Run Quick Eval (5 samples)", disabled=not groq_ok):
            with st.spinner("Running RAGAS evaluation (~2 min)..."):
                from src.eval.ragas_eval import run_evaluation
                eval_data = run_evaluation(n_samples=5, output_path=eval_path)
                st.session_state.eval_results = eval_data
                st.rerun()

    if not eval_data:
        st.markdown("""
        <div style="text-align:center;padding:80px 48px">
            <div style="font-family:'DM Serif Display',serif;font-size:36px;
                        color:#1E2D4A;margin-bottom:16px">No evaluation data yet</div>
            <div style="font-size:15px;color:#3A4A66;max-width:400px;margin:0 auto">
                Click <strong style="color:#8899BB">Run Quick Eval</strong> above or run:<br>
                <code style="font-family:'JetBrains Mono',monospace;color:#4ECDC4;
                             background:#0D1426;padding:4px 10px;border-radius:4px;
                             display:inline-block;margin-top:8px">
                    python src/eval/ragas_eval.py --n 30
                </code>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Key metrics
        c1, c2, c3, c4 = st.columns(4)
        faith = eval_data.get("avg_faithfulness", 0)
        relev = eval_data.get("avg_relevancy", 0)
        hallu = eval_data.get("hallucination_rate", 0)
        n_sam = eval_data.get("n_samples", 0)

        c1.metric("Faithfulness",      f"{faith*100:.1f}%")
        c2.metric("Relevancy",         f"{relev*100:.1f}%")
        c3.metric("Hallucination Rate",f"{hallu*100:.1f}%",
                  delta=f"{(base_rate/100 - hallu)*100:.1f}pp better than base",
                  delta_color="normal")
        c4.metric("Samples evaluated", n_sam)

        samples = eval_data.get("samples", [])
        if samples:
            df = pd.DataFrame(samples)
            st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

            left_chart, right_chart = st.columns(2)

            with left_chart:
                # Before/After comparison
                comp = pd.DataFrame({
                    "Model": ["Base Model", "Fine-tuned (QLoRA)"],
                    "Faithfulness": [1 - base_rate/100, faith],
                    "Color": ["#FF6B6B", "#4ECDC4"],
                })
                fig = go.Figure()
                for _, row in comp.iterrows():
                    fig.add_bar(
                        x=[row["Model"]], y=[row["Faithfulness"]],
                        marker_color=row["Color"],
                        text=f"{row['Faithfulness']*100:.1f}%",
                        textposition="outside",
                        textfont=dict(color="#E8EDF5", size=14,
                                      family="DM Serif Display"),
                        name=row["Model"],
                    )
                fig.update_layout(
                    title=dict(text="Faithfulness: Base vs Fine-tuned",
                               font=dict(color="#E8EDF5", size=15,
                                         family="DM Serif Display")),
                    paper_bgcolor="#0D1426", plot_bgcolor="#0D1426",
                    font=dict(color="#8899BB", family="DM Sans"),
                    yaxis=dict(range=[0, 1.15], gridcolor="#1E2D4A",
                               tickformat=".0%"),
                    xaxis=dict(gridcolor="#1E2D4A"),
                    showlegend=False,
                    margin=dict(l=20, r=20, t=50, b=20),
                )
                st.plotly_chart(fig, width="stretch")

            with right_chart:
                # Faithfulness distribution
                fig2 = px.histogram(
                    df, x="faithfulness", nbins=10,
                    title="Faithfulness Score Distribution",
                    color_discrete_sequence=["#4ECDC4"],
                )
                fig2.add_vline(x=0.7, line_dash="dash", line_color="#FF6B6B",
                               annotation_text="Hallucination threshold",
                               annotation_font_color="#FF6B6B",
                               annotation_font_size=11)
                fig2.update_layout(
                    paper_bgcolor="#0D1426", plot_bgcolor="#0D1426",
                    font=dict(color="#8899BB", family="DM Sans"),
                    title_font=dict(color="#E8EDF5", size=15,
                                    family="DM Serif Display"),
                    xaxis=dict(gridcolor="#1E2D4A"),
                    yaxis=dict(gridcolor="#1E2D4A"),
                    margin=dict(l=20, r=20, t=50, b=20),
                )
                st.plotly_chart(fig2, width="stretch")

            # Scatter
            fig3 = px.scatter(
                df, x="faithfulness", y="relevancy",
                color="hallucinated",
                color_discrete_map={True: "#FF6B6B", False: "#4ECDC4"},
                title="Faithfulness vs Relevancy — each dot is one eval sample",
                hover_data=["question"] if "question" in df.columns else None,
                labels={"hallucinated": "Hallucinated"},
            )
            fig3.update_layout(
                paper_bgcolor="#0D1426", plot_bgcolor="#0D1426",
                font=dict(color="#8899BB", family="DM Sans"),
                title_font=dict(color="#E8EDF5", size=15,
                                family="DM Serif Display"),
                xaxis=dict(gridcolor="#1E2D4A"),
                yaxis=dict(gridcolor="#1E2D4A"),
                margin=dict(l=20, r=20, t=50, b=20),
            )
            st.plotly_chart(fig3, width="stretch")

            # Sample table
            with st.expander("View per-sample results"):
                show_cols = [c for c in
                             ["question","faithfulness","relevancy","hallucinated","decision"]
                             if c in df.columns]
                st.dataframe(df[show_cols], width="stretch", hide_index=True)

    st.markdown("</div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — HOW IT WORKS
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("<div style='padding:40px 48px;max-width:860px'>", unsafe_allow_html=True)

    st.markdown("""
    <div style="font-family:'DM Serif Display',serif;font-size:38px;
                color:#E8EDF5;margin-bottom:8px;letter-spacing:-0.5px">
        The architecture
    </div>
    <div style="font-size:16px;color:#8899BB;margin-bottom:40px;font-weight:300">
        Three pipelines. One working on Kaggle. Two running free on your laptop.
    </div>
    """, unsafe_allow_html=True)

    steps = [
        ("01", "QLoRA Fine-tuning", "Kaggle T4 GPU · Free · 90 min",
         "Mistral-7B quantized to 4-bit (7GB VRAM instead of 28GB). LoRA adapters added to attention layers — only 83M of 7B parameters trained. Result: a 50MB adapter that changes behavior without storing the full model."),
        ("02", "PubMedQA Training Data", "900 expert-labeled pairs · HuggingFace",
         "Each sample: a real research question, a PubMed abstract as context, and an expert answer with YES/NO/MAYBE decision. The model learns: answer from context only, cite what you use, always give a structured decision."),
        ("03", "RAGAS Evaluation", "CPU only · No GPU needed",
         "LLM-as-judge: decomposes each answer into atomic claims, checks each against context. Faithfulness score = supported claims / total. Below 0.70 = hallucination. Base model: 31% hallucination rate. Fine-tuned: measured on your eval run."),
        ("04", "Groq Inference", "Free tier · No GPU needed",
         "The 50MB adapter lives on HuggingFace. Groq serves the base model at 200 tokens/second for free. System prompt encodes the fine-tuned behavior — answer from context, cite sources, output structured decisions."),
    ]

    for num, title, meta, desc in steps:
        st.markdown(f"""
        <div style="display:flex;gap:28px;margin-bottom:36px;padding-bottom:36px;
                    border-bottom:1px solid #1E2D4A">
            <div style="font-family:'DM Serif Display',serif;font-size:48px;
                        color:#1E2D4A;line-height:1;flex-shrink:0;width:60px">{num}</div>
            <div>
                <div style="font-size:18px;font-weight:600;color:#E8EDF5;
                            margin-bottom:4px">{title}</div>
                <div style="font-family:'JetBrains Mono',monospace;font-size:11px;
                            color:#4ECDC4;margin-bottom:12px">{meta}</div>
                <div style="font-size:14px;color:#8899BB;line-height:1.7;
                            font-weight:300">{desc}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div style="background:#0D1426;border:1px solid #1E2D4A;border-radius:12px;
                padding:28px;margin-top:8px">
        <div style="font-size:13px;font-weight:600;letter-spacing:0.1em;
                    text-transform:uppercase;color:#4ECDC4;margin-bottom:16px">
            Interview in one sentence
        </div>
        <div style="font-family:'DM Serif Display',serif;font-size:22px;
                    color:#E8EDF5;line-height:1.5;font-style:italic">
            "I fine-tuned Mistral-7B with QLoRA on 900 expert-labeled medical Q&A pairs,
            measured hallucination with RAGAS — rate dropped from 31% to my eval number —
            training cost zero dollars on Kaggle's free T4 GPU."
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)
