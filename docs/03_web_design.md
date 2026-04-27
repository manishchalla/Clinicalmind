# 03 — Web Design & UI Layout

---

## Design principles

**Medical aesthetic, not tech startup aesthetic.**
Clinical interfaces use high contrast, clear hierarchy, and meaningful
color coding. Users are stressed when dealing with medical information.
The UI should reduce cognitive load, not add to it.

**Information density on the left.**
Humans read left-to-right, top-to-bottom. Primary content (Q&A,
findings) goes in the left column. Supporting information (charts,
history) goes on the right.

**Graceful degradation.**
Every UI element checks whether its dependency is available before
rendering. No API key? Show a helpful message, not an error. No eval
results? Show instructions to generate them, not an empty chart.

---

## Color system

| Name | Hex | Used for |
|---|---|---|
| Decision YES | `#22c55e` | Green — positive finding |
| Decision NO | `#ef4444` | Red — negative finding |
| Decision MAYBE | `#eab308` | Amber — uncertain finding |
| Primary text | default Streamlit | Body copy |
| Metric cards | `#0f0f1a` border | Metric containers |
| Chart critical | `#ef4444` | Hallucinated samples in scatter |
| Chart safe | `#22c55e` | Faithful samples in scatter |

---

## Full page layout

```
┌──────────────────────────────────────────────────────────────────┐
│ SIDEBAR (300px)              │ MAIN AREA                         │
│                              │                                   │
│ 🏥 ClinicalMind              │ 🏥 ClinicalMind — Medical QA      │
│ Medical QA with...           │ Fine-tuned on PubMedQA · RAGAS   │
│                              │                                   │
│ ── Status ──                 │ [Tab 1: Ask] [Tab 2: Eval]        │
│ ✅ Groq: llama-3.3...        │ [Tab 3: How It Works]             │
│ ℹ️  No adapter               │                                   │
│                              │ ── TAB 1 ──────────────────────── │
│ ── Eval Results ──           │                                   │
│ Faithfulness: 88.2%          │ [Demo Q1] [Demo Q2] [Demo Q3]     │
│ Hallucination: 11.7%         │                                   │
│ Samples: 30                  │ Question:  [text area]            │
│                              │ Context:   [text area]            │
│ [Run Quick Eval]             │                                   │
│                              │ [Get Answer ▶]                    │
│                              │                                   │
│                              │ ┌────────────────┬──────────────┐ │
│                              │ │ 🟢 YES (87%)   │ History      │ │
│                              │ │ Answer text... │ Q1: YES      │ │
│                              │ │ [Sources ▼]    │ Q2: NO       │ │
│                              │ └────────────────┴──────────────┘ │
└──────────────────────────────────────────────────────────────────┘
```

---

## Tab 1 — Ask a Question

### Layout breakdown

```
col_l (width 3), col_r (width 2)

col_l:
├── Subheader: "Ask a medical question"
├── Caption: "Try a demo question:"
├── 3 demo buttons side by side (st.columns(3))
├── Divider
├── question = st.text_area(...)    ← 80px height
├── context  = st.text_area(...)    ← 150px height
└── ask_btn  = st.button(...)       ← primary type

col_r:
├── Subheader: "Session history"
└── For each of last 5 entries:
    └── st.expander with decision emoji + truncated question
        └── Inside: decision, confidence, truncated answer
```

### Decision display

When the answer comes back, this block renders:

```python
dec_color = {"YES": "🟢", "NO": "🔴", "MAYBE": "🟡"}.get(result["decision"], "⚪")
conf = result["confidence"]

st.markdown(f"### {dec_color} Decision: **{result['decision']}** ({conf}% confidence)")
st.markdown("**Answer:**")
st.info(result["answer"])  # blue info box — distinct from regular text

if result.get("sources"):
    with st.expander("📄 Context sources used"):
        for s in result["sources"]:
            st.caption(f"• {s}")
```

---

## Tab 2 — RAGAS Eval Dashboard

### Top row — 4 metric cards

```python
c1, c2, c3, c4 = st.columns(4)
c1.metric("Avg Faithfulness",   f"{avg_faithfulness*100:.1f}%")
c2.metric("Avg Relevancy",      f"{avg_relevancy*100:.1f}%")
c3.metric("Hallucination Rate", f"{hallucination_rate*100:.1f}%",
          delta=..., delta_color="inverse")  # ← lower is better
c4.metric("Samples", n_samples)
```

`delta_color="inverse"` makes the delta arrow green when the value
goes DOWN. This is correct for hallucination rate — lower is better.

### Chart 1 — Faithfulness histogram

```python
fig = px.histogram(df, x="faithfulness", nbins=10,
                   title="Faithfulness Score Distribution",
                   color_discrete_sequence=["#3b82f6"])

# Red dashed line at hallucination threshold
fig.add_vline(x=0.7, line_dash="dash", line_color="red",
              annotation_text="Hallucination threshold")

fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                  plot_bgcolor="rgba(0,0,0,0.03)")
```

What to look for: a well-trained model has most samples clustered to
the right (high faithfulness). A poorly calibrated model has a wide
spread or a peak to the left of 0.70.

### Chart 2 — Faithfulness vs Relevancy scatter

```python
fig2 = px.scatter(df, x="faithfulness", y="relevancy",
                  color="hallucinated",
                  color_discrete_map={True: "#ef4444", False: "#22c55e"},
                  title="Faithfulness vs Relevancy",
                  hover_data=["question"])
```

Each dot is one eval sample. Red = hallucinated (faithfulness < 0.70).
Hover over any dot to see the question. Reveals patterns:
- Are hallucinated samples also low relevancy (double failure)?
- Or are some high-confidence but wrong (overconfident hallucination)?

### Chart 3 — Before/After comparison (the money shot)

```python
comp_df = pd.DataFrame({
    "Model":        ["Base Mistral-7B", "Fine-tuned (QLoRA)"],
    "Faithfulness": [0.69, eval_data["avg_faithfulness"]],
})

fig3 = px.bar(comp_df, x="Model", y="Faithfulness",
              color="Model",
              color_discrete_sequence=["#ef4444", "#22c55e"],
              title="Faithfulness Score: Base vs Fine-tuned",
              text="Faithfulness")
fig3.update_traces(texttemplate='%{text:.0%}', textposition='outside')
fig3.update_layout(yaxis_range=[0, 1.1])
```

This is the chart you screenshot for your README. Two bars: red for
base model (0.69), green for your fine-tuned model (your actual score).
Text labels show the exact percentages.

---

## Tab 3 — How It Works

Pure static markdown. No API calls. Renders instantly.

```
├── "The problem it solves"
│   └── Why hallucination is dangerous in healthcare
│
├── "The tech stack" table
│   └── Tool | What it does | Why it matters
│
├── "QLoRA — why it matters"
│   └── Standard vs QLoRA VRAM comparison
│
├── "RAGAS — the interview story"
│   └── Faithfulness explained simply
│   └── Before/after numbers
│
└── "Why this is hireable"
    └── Finance, insurance, pharma angle
```

---

## Sidebar detail

```
Sidebar
├── Title: "🏥 ClinicalMind"
├── Caption: "Medical QA with hallucination detection"
├── Divider
│
├── Section: "🔑 Status"
│   ├── Groq status (green ✅ or warning ⚠️)
│   └── HuggingFace adapter status (green ✅ or info ℹ️)
│
├── Divider
│
├── Section: "📊 Eval Results"
│   ├── Reads data/eval_results.json if exists
│   ├── Shows: Faithfulness %, Hallucination Rate %, Samples
│   └── If no file: "Run eval to see results"
│
├── Divider
│
└── Button: "🔄 Run Quick Eval (5 samples)"
    └── Disabled if no Groq key
    └── Shows spinner while running
    └── Calls st.rerun() when done to refresh metrics
```

---

## Responsive behavior

Streamlit handles responsiveness automatically. On narrow screens:
- `st.columns([3, 2])` collapses to vertical stack
- `st.columns(3)` (demo buttons) collapses to vertical stack
- `st.columns(4)` (metrics) collapses to 2x2 grid

No custom CSS is needed. Streamlit's default breakpoints handle this.

---

## What each color means to a user

| Color | Meaning | When they see it |
|---|---|---|
| 🟢 Green badge | Context supports a YES answer | Strong positive evidence |
| 🔴 Red badge | Context does not support or contradicts | Negative evidence |
| 🟡 Yellow badge | Evidence mixed or insufficient | Nuanced or unclear case |
| ⚪ Gray badge | Error or unknown | API failure |
| Blue `st.info()` box | Answer text | Always — draws eye to the answer |
| Green metric delta | Value going down = good | Hallucination rate improvement |
| Red scatter dots | Hallucinated samples | Below 0.70 faithfulness |
| Green scatter dots | Faithful samples | Above 0.70 faithfulness |
