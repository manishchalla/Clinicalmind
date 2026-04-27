# 07 — Architecture

How all the pieces connect. Three separate pipelines that work together.

---

## The big picture

```
┌─────────────────────────────────────────────────────────┐
│  TRAINING PIPELINE (runs once on Kaggle)                │
│                                                         │
│  PubMedQA → format prompts → QLoRA fine-tune           │
│  → save LoRA adapter → upload to HuggingFace           │
└─────────────────────────────────────────────────────────┘
                              ↓ adapter (~50MB)
┌─────────────────────────────────────────────────────────┐
│  INFERENCE PIPELINE (runs on your laptop, no GPU)       │
│                                                         │
│  User question + context → Groq API → parse response   │
│  → display in Streamlit                                 │
└─────────────────────────────────────────────────────────┘
                              ↓ answers
┌─────────────────────────────────────────────────────────┐
│  EVALUATION PIPELINE (runs on CPU, no GPU)              │
│                                                         │
│  PubMedQA eval split → generate answers → score each   │
│  → aggregate metrics → save JSON → render charts       │
└─────────────────────────────────────────────────────────┘
```

---

## Training Pipeline (Kaggle)

```
PubMedQA dataset
(1000 expert-labeled Q&A pairs, free on HuggingFace)
         |
         ▼
Format as Mistral [INST] prompt template
Each example becomes:
  <s>[INST] Clinical system instructions
  CONTEXT: {abstract}
  QUESTION: {question} [/INST]
  Based on the context: {answer}
  DECISION: YES/NO/MAYBE
  CONFIDENCE BASIS: grounded in context.</s>
         |
         ▼
90/10 train/eval split
Train: 900 examples
Eval:  100 examples
         |
         ▼
Mistral-7B-Instruct-v0.3 (4-bit quantized via Unsloth)
- Load model in 4-bit: ~7GB of 16GB VRAM used
- Add LoRA adapters to q/k/v/o/gate/up/down projections
- Trainable parameters: 83M (1.04% of 7B total)
         |
         ▼
SFTTrainer (3 epochs, ~90 minutes)
- Batch size: 2 | Gradient accumulation: 4 → effective batch: 8
- Learning rate: 2e-4 with cosine schedule
- 8-bit Adam optimizer (saves VRAM vs standard Adam)
- Save checkpoint after every epoch (crash recovery)
         |
         ▼
Final LoRA adapter (~50MB)
adapter_config.json + adapter_model.bin + tokenizer files
         |
         ▼
Upload to HuggingFace Hub
https://huggingface.co/your-username/clinicalmind-pubmedqa
```

**Why save checkpoints after every epoch:**
Kaggle free sessions can disconnect unexpectedly after a few hours.
With `save_strategy="epoch"`, if the session dies during epoch 3,
you have epoch 2's checkpoint. Re-run with `resume_from_checkpoint=True`
and training continues from there — you don't lose the work.

---

## Inference Pipeline (Local, CPU)

```
User opens Streamlit app (localhost:8501)
         |
         ▼
User enters question + context
(or clicks a demo button)
         |
         ▼
app.py calls: pipeline.answer(question, context)
         |
         ▼
ClinicalPipeline.answer():
  1. Check self.available (Groq key set?)
     → if False: return error dict immediately
  2. Build prompt:
     system = CLINICAL_SYSTEM constant
     user   = "CONTEXT:\n{context}\n\nQUESTION: {question}\n\nAnswer..."
  3. Call Groq API:
     POST https://api.groq.com/openai/v1/chat/completions
     model: llama-3.3-70b-versatile
     temperature: 0.1 (low = more deterministic)
     max_tokens: 600
  4. Receive raw text response
         |
         ▼
_parse_response(raw, context):
  - Extract DECISION via regex: r"DECISION:\s*(YES|NO|MAYBE)"
  - Extract CONFIDENCE via regex: r"CONFIDENCE:\s*(\d+)%?"
  - Clean answer text (remove DECISION/CONFIDENCE lines)
  - Find relevant context sentences (word overlap detection)
  - Return structured dict
         |
         ▼
app.py renders:
  - Decision badge with emoji + color
  - Confidence percentage
  - Answer in st.info() box
  - Source citations in expander
  - Add to st.session_state.history
```

**Why temperature 0.1:**
Medical answers should be consistent. Low temperature (near 0) makes
the model's output more deterministic — asking the same question twice
should give the same answer. Temperature 0.7+ would introduce more
variation, which is bad for reproducibility in an eval context.

**Why not load the fine-tuned model locally:**
The fine-tuned adapter requires the base model to be loaded locally.
Mistral-7B in 4-bit needs ~8GB of RAM minimum, plus the compute to
run inference. A laptop with 8GB RAM would have no memory left for
the operating system. Groq handles all of this in the cloud — we
just make HTTP requests.

---

## Evaluation Pipeline (CPU)

```
python src/eval/ragas_eval.py --n 30
         |
         ▼
load_eval_samples(n=30):
  - Load PubMedQA from HuggingFace datasets (or cache)
  - Take last 10% (eval split — never seen during training)
  - Return 30 samples as list of dicts
         |
         ▼
For each of 30 samples:
         |
         ▼
  generate_answer(question, context):
    - Call Groq with CLINICAL_SYSTEM prompt
    - Return the model's answer string
         |
         ▼
  compute_faithfulness_score(question, context, answer):
    LLM-as-judge (separate Groq call):
    - Prompt: "Decompose the answer into atomic claims.
               For each: SUPPORTED or UNSUPPORTED.
               Return JSON with faithfulness_score."
    - Parse JSON response
    - Return float 0.0-1.0
         |
         ▼
  compute_answer_relevancy(question, answer):
    LLM-as-judge (another Groq call):
    - Prompt: "Rate how relevant this answer is. Return JSON."
    - Return float 0.0-1.0
         |
         ▼
  Store result: {question, answer, faithfulness, relevancy, hallucinated}
  hallucinated = faithfulness < 0.70
         |
         ▼
Aggregate across 30 samples:
  avg_faithfulness   = mean(all faithfulness scores)
  avg_relevancy      = mean(all relevancy scores)
  hallucination_rate = count(hallucinated=True) / 30
         |
         ▼
Save to data/eval_results.json
         |
         ▼
Streamlit dashboard reads JSON
Renders 4 metric cards + 3 charts
```

**The LLM-as-judge pattern explained:**

We use Groq (llama-3.3-70b-versatile) to evaluate the outputs of
the same model we're serving. This might seem circular, but it's
actually evaluating a different capability:

- **Model being evaluated:** Does it answer faithfully from context?
- **Model doing the evaluation:** Can it read an answer and context
  and identify which claims are supported?

These are different tasks. A model can be good at answering but not
great at judging (or vice versa). Using a large 70B model as the judge
is appropriate because judging requires understanding nuance — spotting
subtle hallucinations that aren't obviously wrong.

**Groq call count per eval run:**

Each sample makes 2 Groq calls:
- 1 for generating the answer
- 1 for the LLM-as-judge faithfulness score
- (relevancy shares the judge call)

30 samples × 2 calls = 60 Groq API calls
Groq free tier: thousands of calls per day → no limit hit

---

## Data flow diagram

```
HuggingFace Hub
    │
    │  PubMedQA (training)
    ▼
Kaggle Notebook ──── Mistral-7B ──── LoRA adapter ──── HuggingFace Hub
                                          │                    │
                                          │                    │ download (50MB)
                                          │                    ▼
                                          │         Local app (app.py)
                                          │                    │
                                          └────────────────────┘
                                          (adapter guides system prompt design)

                     PubMedQA (eval)
HuggingFace Hub ─────────────────────► ragas_eval.py ──► eval_results.json
                                              │                    │
                                         Groq API              Streamlit
                                      (LLM-as-judge)           Dashboard
```

---

## Why these three pipelines are separate

**Training:** Happens once, needs GPU, produces an artifact (adapter).
**Inference:** Happens continuously, needs network, needs no GPU.
**Evaluation:** Happens on demand, needs CPU + network, produces metrics.

Separating them means:
- You can run inference without ever doing training
- You can run evaluation without the fine-tuned adapter
- Each pipeline can be tested, debugged, and modified independently
- The boundaries between them are clear files/interfaces, not tangled code

This separation is what "production-grade architecture" means. It's the
same pattern used in real ML systems — a training pipeline that produces
artifacts, a serving pipeline that consumes them, and an evaluation
pipeline that monitors quality.

---

## What happens when Groq is unavailable

```
ClinicalPipeline.answer() is called
         |
         ▼
self.available = False (no key)
         |
         ▼
Return immediately:
{
    "answer": "No API key configured...",
    "decision": "UNKNOWN",
    "confidence": 0,
    "error": True
}
         |
         ▼
app.py receives error dict
         |
         ▼
st.error("Coach error: No API key...")
No crash. No blank page. Helpful message.
```

The app never raises an unhandled exception from an API failure.
Every external call is wrapped in try/except with a fallback.
This is what "graceful degradation" means in practice.
