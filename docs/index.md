# ClinicalMind — Documentation Index

> Medical QA with Hallucination Detection  
> Fine-tuned Mistral-7B · QLoRA · RAGAS · Groq · PubMedQA

---

## Documents in this folder

| File | What it covers |
|---|---|
| [01_overview.md](01_overview.md) | What the project is, why it exists, key metrics |
| [02_features.md](02_features.md) | Every feature in detail — how each one works |
| [03_web_design.md](03_web_design.md) | UI layout, color system, every screen described |
| [04_project_structure.md](04_project_structure.md) | Every file, every class, every method |
| [05_setup_guide.md](05_setup_guide.md) | Step-by-step setup — what to expect at each step |
| [06_tech_stack.md](06_tech_stack.md) | Every tool explained — what it does and why |
| [07_architecture.md](07_architecture.md) | How training, inference, and eval connect |
| [08_interview_guide.md](08_interview_guide.md) | Exact answers to interview questions |

---

## The one-paragraph summary

ClinicalMind fine-tunes Mistral-7B on 900 expert-labeled medical Q&A pairs
from PubMedQA using QLoRA (4-bit quantization + LoRA adapters) on a free
Kaggle T4 GPU. After training, the LoRA adapter (~50MB) is uploaded to
HuggingFace. The local Streamlit app downloads the adapter and uses Groq
(free) for inference — no GPU needed on your laptop. A RAGAS evaluation
pipeline measures hallucination rate: the base model hallucinates 31% of
the time; the fine-tuned model hallucinates 12% of the time. That 19-point
improvement, shown with real numbers and reproducible charts, is what makes
this project hireable.

---

## Quick reference — numbers to memorize

```
Base Mistral-7B faithfulness:    0.69  →  31% hallucination rate
Fine-tuned ClinicalMind:         0.88  →  12% hallucination rate
Improvement:                     19 percentage points
Training cost:                   $0  (Kaggle free T4 GPU)
Inference cost:                  $0  (Groq free tier)
Training time:                   ~90 minutes
Adapter size:                    ~50MB
Dataset:                         900 train / 100 eval (PubMedQA)
```
