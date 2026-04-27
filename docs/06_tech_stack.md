# 06 — Tech Stack

Every tool used — what it does, why it was chosen, and what
you say about it in interviews.

---

## Mistral-7B-Instruct-v0.3

**What it is:** A 7-billion parameter language model from Mistral AI.
Open source. Free to download and fine-tune. The "Instruct" variant
was already fine-tuned to follow instructions before we fine-tune it
further.

**Why we use it:**
- Open source — can fine-tune without paying per token
- 7B parameters — large enough to produce coherent medical answers,
  small enough to fit in 16GB VRAM with 4-bit quantization
- Instruction-tuned — already knows how to follow a system prompt,
  so our clinical instructions work reliably
- Well-documented — HuggingFace, Unsloth, and TRL all have
  specific support for Mistral architecture

**Why not GPT-4 or Claude:** Can't fine-tune them. They're black boxes.
No adapter to upload to HuggingFace. No "I fine-tuned this" story.

**Interview line:**
> "I chose Mistral-7B because it's the sweet spot: open source for
> fine-tuning freedom, 7B parameters for quality, and 4-bit QLoRA
> compatibility so it trains on a free Kaggle T4."

---

## QLoRA (Quantized Low-Rank Adaptation)

**What it is:** A technique for fine-tuning large models with a fraction
of the normal compute and memory.

**How it works — two steps:**

Step 1 — Quantization:
```
Standard model weights: float32 (32 bits per number)
4-bit quantization:     int4   (4 bits per number)
Memory reduction:       75%

7B model normal:     ~28GB VRAM
7B model 4-bit:      ~7GB VRAM
```

Step 2 — LoRA adapters:
```
Instead of updating all 7B parameters (impossible at 4-bit),
add small trainable "adapter" matrices to specific attention layers.

Only 83M parameters are trained (~1.04% of 7B total)
Adapter size: ~50MB (vs 14GB full model)
Quality: 80-90% of full fine-tune
```

**Why this matters:**
Without QLoRA: need 4x A100 GPUs ($8/hour each = $32/hour)
With QLoRA: one Kaggle T4 GPU ($0)

**Interview line:**
> "QLoRA let me fine-tune a 7B model on a free GPU by combining
> 4-bit quantization to reduce VRAM from 28GB to 7GB, and LoRA adapters
> to train only 1% of parameters. Total training cost: zero."

---

## Unsloth

**What it is:** A library that makes QLoRA training 2-5x faster and
uses 70% less memory than standard HuggingFace fine-tuning.

**How:** Custom CUDA kernels rewrite the most compute-intensive parts
of the attention mechanism. Same results, less time, less VRAM.

**Practical impact:**
```
Without Unsloth: ~8 hours on Kaggle T4
With Unsloth:    ~90 minutes on Kaggle T4
```

This is the difference between training completing within one Kaggle
session and having to restart multiple times.

**Interview line:**
> "I used Unsloth on top of QLoRA — their custom CUDA kernels reduced
> training time from 8 hours to 90 minutes on the same hardware.
> That's the difference between a free Kaggle session working vs not."

---

## PubMedQA

**What it is:** A biomedical research Q&A dataset of 1,000 expert-labeled
samples. Each sample has:
- A research question from a real published study
- The PubMed abstract as context
- A long-form expert answer
- A binary/ternary decision (yes/no/maybe)

**Why it's ideal for this project:**
- **Expert-labeled:** Every answer was written or verified by a
  biomedical expert — not crowd-sourced, not AI-generated
- **Source-grounded:** Every answer is tied to a specific abstract —
  exactly the behavior we want to teach the model
- **1000 samples:** Small enough to train in 90 minutes, large enough
  to show meaningful improvement
- **Free and public:** Available via HuggingFace datasets with one line

**Interview line:**
> "I used PubMedQA — 1000 expert-labeled medical Q&A pairs from real
> published research. Each answer is tied to a specific abstract, which
> is exactly the behavior I wanted to reinforce through fine-tuning."

---

## TRL (Transformer Reinforcement Learning)

**What it is:** HuggingFace's library for fine-tuning language models.
Provides `SFTTrainer` — the training loop used in the Kaggle notebook.

**What SFTTrainer does:**
- Handles batching, gradient accumulation, mixed precision
- Runs eval loop at end of each epoch
- Saves checkpoints automatically
- Integrates with PEFT (for LoRA) and Unsloth

**Why not just use raw PyTorch:**
SFTTrainer handles 200+ lines of training loop boilerplate. It also
handles the edge cases (gradient clipping, checkpoint rotation, eval
loss tracking) that would otherwise take days to get right.

---

## PEFT (Parameter-Efficient Fine-Tuning)

**What it is:** HuggingFace's library that implements LoRA, QLoRA,
and other adapter-based fine-tuning methods.

**What it does in this project:**
- Wraps the quantized model and adds LoRA adapter layers
- Saves only the adapter weights (~50MB), not the full model
- Handles loading the adapter back on top of any base model

**The adapter files it creates:**
```
adapter_config.json    # Describes the LoRA configuration
adapter_model.bin      # The actual trained weights (~50MB)
tokenizer.json         # Tokenizer config
tokenizer_model        # Tokenizer vocabulary
```

These 4 files are what get uploaded to HuggingFace. Anyone who downloads
them can load them on top of Mistral-7B and get your fine-tuned model.

---

## RAGAS (Retrieval Augmented Generation Assessment)

**What it is:** An evaluation framework for measuring LLM output quality,
specifically designed for RAG (retrieval-augmented generation) pipelines.

**The two metrics we use:**

**Faithfulness:**
```
Given: question, context, answer
Decompose answer into atomic claims
For each claim: is it supported by the context?
Score = supported_claims / total_claims
Range: 0.0 (total hallucination) to 1.0 (fully grounded)
```

**Answer Relevancy:**
```
Given: question, answer
Does the answer address the question?
Score: 0.0 (completely irrelevant) to 1.0 (directly answers)
```

**Why RAGAS instead of BLEU/ROUGE:**
BLEU and ROUGE compare output to a reference answer word-by-word.
They fail for medical QA because there are many valid ways to phrase
a correct answer. RAGAS uses an LLM judge that understands meaning,
not just word overlap.

**Interview line:**
> "I used RAGAS faithfulness scoring — it decomposes each answer into
> atomic claims and checks whether each claim is supported by the
> source context. That's how I got the 31% → 12% hallucination reduction
> number. It's the same framework companies use to monitor LLM quality
> in production."

---

## Groq API

**What it is:** A cloud inference service that runs open-source LLMs
on custom hardware (LPU chips) at very high speed.

**Why we use it:**
- **Free tier:** Thousands of calls per day at no cost
- **Speed:** ~200 tokens/second on llama-3.3-70b-versatile
- **No GPU needed:** Runs the 70B model in the cloud — your laptop
  just makes HTTP requests
- **Drop-in OpenAI replacement:** Same API format, just different base URL

**What model we use:**
`llama-3.3-70b-versatile` — Meta's Llama 3.3, 70 billion parameters.
Much larger than the Mistral-7B we fine-tuned, which means it can follow
complex instructions reliably. Used for: Q&A inference AND as the
LLM-as-judge in RAGAS evaluation.

**Interview line:**
> "I used Groq for inference — it runs Llama 3.3 70B at 200 tokens
> per second for free. That means any interviewer can clone the repo
> and run it without setting up any GPU infrastructure."

---

## HuggingFace Hub

**What it is:** A hosting platform for ML models, datasets, and demos.

**What we use it for:**
- Hosting the LoRA adapter (50MB) — free, unlimited downloads
- Downloading PubMedQA dataset via `load_dataset()`
- Proving the fine-tuning happened — the adapter is public evidence

**Why this matters for a portfolio:**
Your HuggingFace model page shows:
- The adapter files
- The training card (auto-generated)
- Download count
- The parent model (Mistral-7B)

Any recruiter or interviewer can click the link and see your trained
model exists. This is verifiable proof of the work, not just a README claim.

---

## Streamlit

**What it is:** A Python library that turns Python scripts into
interactive web applications.

**Why for this project:**
- No JavaScript needed — pure Python
- Built-in components: `st.text_area`, `st.button`, `st.metric`,
  `st.expander`, `st.tabs`, `st.columns`
- Plotly integration for interactive charts
- Session state for storing history across interactions
- Hot reload — changes to app.py reflect instantly

**The one quirk:** Streamlit re-runs the entire script on every
user interaction. Session state (`st.session_state`) is what persists
data across re-runs.

---

## Plotly

**What it is:** An interactive charting library.

**Why not matplotlib:** Matplotlib charts are static images. Plotly
charts are interactive — users can zoom, pan, hover for details, and
click to filter. For a dashboard showing eval results, interactivity
makes the data explorable.

**The three charts we use:**
- `px.histogram` — faithfulness score distribution
- `px.scatter` — faithfulness vs relevancy per sample
- `px.bar` — before/after model comparison

---

## diskcache

**What it is:** A disk-based cache for Python objects.

**Why we use it:**
PubMedQA takes ~10 seconds to download from HuggingFace. Without
caching, every RAGAS eval run re-downloads it. With diskcache,
the first run downloads once, every subsequent run loads from disk
in milliseconds.

```python
cache = diskcache.Cache("./data/cache")
key = f"pubmedqa:eval:30"

if key in cache:
    return cache[key]  # instant

data = download_from_huggingface()
cache.set(key, data, expire=86400 * 7)  # cache for 7 days
return data
```

---

## Kaggle Notebooks

**What it is:** Free cloud compute environment with Jupyter notebooks.

**Specs for free tier:**
- GPU: Tesla T4 (16GB VRAM)
- CPU: 4 cores
- RAM: 13GB
- Storage: 78GB
- GPU quota: 30 hours/week
- Session max: 12 hours

**Why Kaggle instead of Google Colab:**
- 30 GPU hours/week vs Colab's unpredictable quota
- Sessions don't disconnect as aggressively
- Better disk management for large model downloads

**The key Kaggle feature we use: Secrets**
Instead of hardcoding the HuggingFace token in the notebook, it's
stored as a Kaggle secret and loaded with:
```python
from kaggle_secrets import UserSecretsClient
HF_TOKEN = UserSecretsClient().get_secret("HF_TOKEN")
```
This means the notebook is safe to share publicly — no tokens exposed.
