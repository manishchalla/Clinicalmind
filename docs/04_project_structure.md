# 04 — Project Structure

Every file, every class, every method — what code lives where and why.

---

## Directory tree

```
clinicalmind/
│
├── app.py                          # Streamlit dashboard — main entry point
├── requirements.txt                # All Python dependencies
├── .env.example                    # Config template — copy to .env
├── .gitignore                      # What git ignores
├── README.md                       # GitHub README with metrics + setup
│
├── notebooks/
│   └── train_kaggle.ipynb          # Kaggle training notebook (GPU required)
│
├── src/
│   ├── __init__.py
│   ├── pipeline/
│   │   ├── __init__.py
│   │   └── inference.py            # ClinicalPipeline — Groq inference
│   ├── eval/
│   │   ├── __init__.py
│   │   └── ragas_eval.py           # RAGAS evaluation pipeline
│   ├── agents/
│   │   └── __init__.py             # Reserved for future LangGraph agent
│   └── utils/
│       ├── __init__.py
│       └── data_loader.py          # PubMedQA loader + demo samples
│
├── tests/
│   ├── __init__.py
│   └── test_core.py                # 11 offline tests
│
├── data/
│   ├── cache/                      # diskcache for PubMedQA (auto-created)
│   └── eval_results.json           # RAGAS output (generated, gitignored)
│
└── docs/
    ├── index.md
    ├── 01_overview.md
    ├── 02_features.md
    ├── 03_web_design.md
    ├── 04_project_structure.md     ← this file
    ├── 05_setup_guide.md
    ├── 06_tech_stack.md
    ├── 07_architecture.md
    └── 08_interview_guide.md
```

---

## app.py — Streamlit Dashboard

**Entry point.** Run with: `streamlit run app.py`

### What it imports

```python
from src.pipeline.inference import ClinicalPipeline
from src.utils.data_loader import get_demo_samples, load_pubmedqa_samples
from src.eval.ragas_eval import run_evaluation   # only on eval button click
```

### Sections in order

| Line range | What it does |
|---|---|
| 1–15 | `sys.path.insert`, `load_dotenv()`, `st.set_page_config()` — MUST be first Streamlit call |
| 16–30 | Safe imports block — each import in try/except to show error instead of blank page |
| 31–40 | Session state init — `pipeline`, `eval_results`, `history` all default to None/[] |
| 41–55 | `get_pipeline()` helper — lazy-initialises ClinicalPipeline once |
| 56–90 | Read env vars — groq_key, groq_ok, adapter repo |
| 91–130 | Sidebar — status indicators, eval metrics, quick eval button |
| 131–145 | Main title + tab creation |
| 146–210 | Tab 1 — demo buttons, inputs, answer display, history panel |
| 211–290 | Tab 2 — metrics, 3 Plotly charts, per-sample table |
| 291–320 | Tab 3 — static markdown explanation |

### Key design decisions in app.py

**Why `load_dotenv()` before `st.set_page_config()`:**
`load_dotenv()` reads the .env file into `os.environ`. API keys need to
be available before anything else runs, including Streamlit's page setup.

**Why session state for pipeline:**
```python
def get_pipeline():
    if st.session_state.pipeline is None:
        st.session_state.pipeline = ClinicalPipeline()
    return st.session_state.pipeline
```
Streamlit re-runs the entire script on every interaction. Without this
pattern, a new `ClinicalPipeline()` would be created on every button
click. Session state persists across re-runs.

**Why `delta_color="inverse"` on Hallucination Rate:**
```python
c3.metric("Hallucination Rate", f"{rate*100:.1f}%",
          delta="lower is better", delta_color="inverse")
```
Streamlit's default: green delta = value went up. For hallucination rate,
going up is bad. `delta_color="inverse"` flips this so down = green.

---

## src/pipeline/inference.py — ClinicalPipeline

### Class: `ClinicalPipeline`

**Purpose:** Single interface for all inference. Handles Groq API calls,
response parsing, error handling, and retry logic.

#### `__init__(self)`

```python
def __init__(self):
    self.groq_key  = os.getenv("GROQ_API_KEY", "")
    self.model     = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    self.available = bool(self.groq_key and not self.groq_key.startswith("gsk_your"))
    self._client   = None
```

Sets `available = False` when no real key is present. Every other method
checks `self.available` first and returns an error dict if False. This
is why the app degrades gracefully instead of crashing.

#### `answer(self, question: str, context: str) -> dict`

The main public method. Decorated with `@retry(stop=stop_after_attempt(3))`.

Returns:
```python
{
    "answer":     str,   # parsed answer text
    "decision":   str,   # YES / NO / MAYBE / ERROR
    "confidence": int,   # 0-100
    "sources":    list,  # relevant context sentences
    "raw":        str,   # full model output (for debugging)
    "error":      bool,  # True if something went wrong
}
```

**If no key:** Returns immediately with `error: True` and a message.
Does NOT raise an exception — the UI handles the error dict gracefully.

#### `_get_client(self)`

Lazy-initialises Groq client on first call. Falls back to raw `httpx`
POST if the `groq` SDK is not installed. This means the app works even
if `groq` package install failed, as long as `httpx` is present.

```python
def _get_client(self):
    if self._client is None:
        try:
            from groq import Groq
            self._client = Groq(api_key=self.groq_key)
        except ImportError:
            self._client = "httpx"  # signal to use httpx fallback
    return self._client
```

#### `_parse_response(self, raw: str, context: str) -> dict`

Extracts structured fields from the model's free-text output.

```python
# Extract decision with regex
dec_match = re.search(r"DECISION:\s*(YES|NO|MAYBE)", raw, re.IGNORECASE)
decision = dec_match.group(1).upper() if dec_match else "MAYBE"

# Extract confidence
conf_match = re.search(r"CONFIDENCE:\s*(\d+)%?", raw, re.IGNORECASE)
confidence = int(conf_match.group(1)) if conf_match else 75

# Find context sentences mentioned in the answer
# (overlap detection — not exact match)
sources = []
for sent in context_sentences[:3]:
    if any(word.lower() in raw.lower()
           for word in sent.split()[:5] if len(word) > 4):
        sources.append(sent[:150] + "...")
```

**Why default confidence is 75:**
When the model doesn't output a CONFIDENCE line (happens occasionally),
75% is a reasonable neutral prior — more confident than random but not
overstating certainty.

#### `CLINICAL_SYSTEM` constant

The system prompt string at module level. NOT inside the class — this
makes it easy to read, modify, and test in isolation.

```python
CLINICAL_SYSTEM = """You are ClinicalMind, an AI medical assistant
trained on PubMedQA.

Rules you must follow:
1. Answer ONLY based on provided context...
"""
```

---

## src/eval/ragas_eval.py — RAGAS Evaluation

### Module-level functions (not a class)

Deliberately not a class. Each function is independently testable and
can be called from CLI, notebook, or UI without instantiating anything.

#### `groq_complete(prompt, system="", model=None) -> str`

Raw Groq API call. Used by scoring functions. Separate from
`ClinicalPipeline` to avoid circular imports and to use a different
model/temperature for judging vs answering.

```python
# Uses httpx directly — no SDK dependency for eval
resp = httpx.post(
    "https://api.groq.com/openai/v1/chat/completions",
    headers={"Authorization": f"Bearer {key}", ...},
    json={"model": model, "messages": [...], "temperature": 0.1, ...},
    timeout=30.0,
)
```

**Temperature 0.1:** Scoring should be deterministic. Low temperature
reduces variance in judge scores across repeated runs.

#### `load_eval_samples(n=50) -> list[dict]`

```python
ds = load_dataset("pubmed_qa", "pqa_labeled", split="train")
eval_start = int(len(ds) * 0.9)  # last 10% = eval split
```

Uses the last 10% of PubMedQA — the same split used in the training
notebook. This means eval samples were never seen during training.

**Caching:** Results are cached to diskcache with 7-day TTL. First call
downloads PubMedQA (~5MB). Subsequent calls return instantly.

#### `compute_faithfulness_score(question, context, answer) -> float`

LLM-as-judge. Sends this prompt to Groq:

```
You are evaluating whether an AI answer is faithful to the context.

CONTEXT: {context[:600]}
QUESTION: {question}
ANSWER: {answer[:400]}

List each factual claim. For each: SUPPORTED or UNSUPPORTED.
Return JSON: {"claims": [...], "faithfulness_score": 0.0}
```

Parses the JSON response and returns `faithfulness_score` as float.
Falls back to `0.5` if the response can't be parsed — this is neutral,
neither boosting nor penalizing the model.

**Why 0.5 fallback not 0.0:**
A failed parse means the judge couldn't evaluate, not that the answer
was wrong. Returning 0.0 would unfairly penalize the model. 0.5
(neutral) is more honest about the uncertainty.

#### `compute_answer_relevancy(question, answer) -> float`

Simpler judge prompt:

```
Rate how relevant this answer is to the question.
Score 0.0-1.0.
Return JSON: {"relevancy_score": 0.0, "reason": "..."}
```

#### `run_evaluation(n_samples=30, output_path=...) -> dict`

Full pipeline. Logs progress to terminal. Saves JSON to `output_path`.

Return value structure:
```python
{
    "model":              str,   # GROQ_MODEL env var
    "n_samples":          int,
    "avg_faithfulness":   float, # 0.0-1.0
    "avg_relevancy":      float, # 0.0-1.0
    "hallucination_rate": float, # fraction of samples < 0.7 faithful
    "samples": [
        {
            "question":     str,
            "answer":       str,
            "ground_truth": str,
            "decision":     str,
            "faithfulness": float,
            "relevancy":    float,
            "hallucinated": bool,
        },
        ...
    ]
}
```

---

## src/utils/data_loader.py — Data Loading

#### `load_pubmedqa_samples(split, n, cache_dir) -> list[dict]`

```python
# Cache key includes split and n — different sizes cached separately
key = f"pubmedqa:{split}:{n}"
if key in cache:
    return cache[key]

ds = load_dataset("pubmed_qa", "pqa_labeled", split="train")

# 90/10 split matching training notebook
split_idx = int(len(ds) * 0.9)
indices = range(split_idx, len(ds)) if split == "eval" else range(0, split_idx)
```

Returns list of:
```python
{
    "question":     str,   # the research question
    "context":      str,   # PubMed abstract (up to 1500 chars)
    "ground_truth": str,   # expert answer
    "decision":     str,   # "yes" / "no" / "maybe"
}
```

#### `get_demo_samples() -> list[dict]`

Returns 3 hardcoded dicts. No network calls. No imports beyond builtins.
Always works. Used by UI demo buttons. Each sample chosen to show a
different decision type (YES / NO / MAYBE).

---

## tests/test_core.py — Test Suite

### 11 tests, all run offline, no API keys

```
test_pipeline_init_no_key          → ClinicalPipeline.available = False when no key
test_pipeline_returns_error_...    → answer() returns error dict, not exception
test_pipeline_parse_response_...   → Decision extraction from model output
test_pipeline_parse_no_decision    → Defaults to MAYBE when no DECISION line
test_pipeline_parse_clips_long     → Handles 2000-char output without crash
test_demo_samples_structure        → All keys present in demo dicts
test_demo_samples_decisions_valid  → All decisions are yes/no/maybe
test_demo_samples_non_empty        → Questions and contexts have real content
test_faithfulness_scoring_no_api   → Returns 0.5 fallback, not crash
test_relevancy_scoring_no_api      → Returns 0.5 fallback, not crash
test_groq_complete_raises_...      → ValueError with helpful message when no key
```

**Why all tests are offline:**
Tests that need API keys can't run in CI/CD without secrets setup.
Offline tests run on every push, every PR, and on any developer's
machine instantly. The tested behavior (error handling, parsing,
data structure validation) is the exact behavior that breaks in
production — not the API calls, which are tested by actually running
the app.

---

## notebooks/train_kaggle.ipynb — Training Notebook

8 cells. Each cell is independent — if session crashes, re-run
from Cell 3 using saved checkpoint.

| Cell | Purpose | Critical detail |
|---|---|---|
| 1 | pip install | unsloth, trl, peft, transformers, datasets, huggingface_hub |
| 2 | Config | Only cell you edit: set `HF_USERNAME` |
| 3 | Load model | `FastLanguageModel.from_pretrained` with `load_in_4bit=True` |
| 4 | Dataset | Formats PubMedQA into Mistral `[INST]` template. 90/10 split. |
| 5 | Train | `SFTTrainer` with `save_strategy="epoch"` — critical for crash recovery |
| 6 | Save adapter | `model.save_pretrained()` to `/kaggle/working/` |
| 7 | Upload | `HfApi.upload_folder()` to HuggingFace |
| 8 | Sanity check | One inference to verify model responds before you close the tab |

### The prompt template in Cell 4

```python
def format_prompt(example):
    context  = " ".join(example["context"]["contexts"])
    question = example["question"]
    answer   = example["long_answer"]
    decision = example["final_decision"]

    return {"text": (
        f"<s>[INST] You are a clinical AI assistant. Answer based ONLY "
        f"on the provided context.\n\n"
        f"CONTEXT:\n{context[:800]}\n\n"
        f"QUESTION: {question} [/INST] "
        f"Based on the provided context: {answer}\n\n"
        f"DECISION: {decision.upper()}\n\n"
        f"CONFIDENCE BASIS: This answer is grounded in the context.</s>"
    )}
```

**Why this template matters:**
The `[INST]` / `[/INST]` tokens are Mistral's instruction markers.
Training on this format teaches the model to treat the clinical
instructions as binding rules, not suggestions. The explicit
`DECISION: YES/NO/MAYBE` at the end of every training example teaches
the model to always output a structured decision — which is what
`_parse_response()` looks for.

---

## data/eval_results.json — Evaluation Output

Auto-generated by `ragas_eval.py`. Gitignored (you generate your own).

```json
{
  "model": "llama-3.3-70b-versatile",
  "n_samples": 30,
  "avg_faithfulness": 0.882,
  "avg_relevancy": 0.864,
  "hallucination_rate": 0.117,
  "samples": [
    {
      "question": "Does metformin...",
      "answer": "Based on the context...",
      "ground_truth": "Metformin reduces...",
      "decision": "yes",
      "faithfulness": 0.91,
      "relevancy": 0.88,
      "hallucinated": false
    }
  ]
}
```

The dashboard reads this file on load. If it doesn't exist, Tab 2
shows instructions to generate it. If it exists, Tab 2 renders all
charts automatically.

---

## .env.example — Configuration

```bash
# Required for Q&A and eval (free)
GROQ_API_KEY=gsk_your_key_here
GROQ_MODEL=llama-3.3-70b-versatile

# Optional — connects fine-tuned adapter
HF_TOKEN=hf_your_token_here
HF_ADAPTER_REPO=your-username/clinicalmind-pubmedqa
USE_FINETUNED=false

# App settings
BASE_MODEL=mistralai/Mistral-7B-Instruct-v0.3
CACHE_DIR=./data/cache
LOG_LEVEL=INFO
```

**Why USE_FINETUNED=false by default:**
The fine-tuned adapter requires downloading the base model (~14GB) to
load locally. Most users won't have 14GB of RAM. With `USE_FINETUNED=false`,
Groq serves the base model in the cloud and only the fine-tuning
behavioral changes are applied via the system prompt. This is the
correct production architecture — don't run the model locally if you
don't have to.
