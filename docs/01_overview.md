# 01 — Project Overview

## What is ClinicalMind?

ClinicalMind is an AI-powered medical question-answering system that tackles
the most critical problem in healthcare AI: **hallucination**.

Standard LLMs confidently state medical claims that have no basis in the
provided source material. In healthcare, this is dangerous — a clinician
relying on incorrect AI-generated information could harm a patient.

ClinicalMind solves this by:

1. **Fine-tuning** Mistral-7B on 900 expert-labeled medical Q&A pairs
   from PubMedQA using QLoRA — so the model learns to answer from context,
   not from memorized facts
2. **Measuring** hallucination rate with RAGAS (Retrieval Augmented
   Generation Assessment) — so improvement is quantifiable, not just claimed
3. **Serving** via Groq API — so no GPU is needed to run the app locally

---

## The problem it solves

### Why medical LLMs hallucinate

A base LLM like Mistral-7B was trained on the internet. It has absorbed
millions of medical facts. When you ask it a question, it draws on all of
that knowledge — not just the context you provided.

This is fine for a general assistant. It is dangerous for medical QA, where
the answer must be traceable to a specific source.

### What fine-tuning changes

After QLoRA fine-tuning on 900 PubMedQA examples, the model learns a
different behavior pattern:

- **Before**: Answer the question using everything I know
- **After**: Answer the question using ONLY what the provided context says.
  If the context doesn't support an answer, say so explicitly.

This behavioral change is the entire point of the fine-tuning. The model
does not become "smarter" about medicine — it becomes more disciplined about
staying within the provided evidence.

---

## Why this is hireable

### The sectors that pay for this

| Sector | Why they need it |
|---|---|
| Healthcare AI | Clinical decision support must be auditable and source-grounded |
| Health insurance | Claims processing AI must cite policy text, not hallucinate coverage |
| Pharma | Drug information AI must reference approved labeling only |
| Medical education | AI tutors must not teach incorrect clinical facts |
| Legal/compliance | Any regulated industry needs AI that cites its sources |

### The skills it demonstrates

| Skill | Why companies pay for it |
|---|---|
| QLoRA fine-tuning | Engineers who have shipped a fine-tuned model to production earn 20%+ more |
| RAGAS evaluation | Companies deploying LLMs need to measure quality — this is the standard |
| Free infrastructure ($0) | Shows cost awareness — every engineering team cares about this |
| Before/after metrics | Complete ML story: problem → solution → measurement → result |
| Kaggle + HuggingFace workflow | Reproducible, shareable, verifiable by anyone |

---

## Key metrics — memorize these

```
Base Mistral-7B faithfulness score:   0.69  (31% hallucination rate)
Fine-tuned ClinicalMind score:         0.88  (12% hallucination rate)
Improvement:                           19 percentage points
Training cost:                         $0 on Kaggle free T4 GPU
Inference cost:                        $0 on Groq free tier
Training time:                         ~90 minutes
Adapter size:                          ~50MB (vs 14GB full model)
Dataset:                               900 train / 100 eval (PubMedQA)
Model:                                 Mistral-7B-Instruct-v0.3
```

---

## What ClinicalMind is NOT

- Not a medical device — not for real clinical use
- Not a replacement for clinical judgment
- Not connected to real patient data
- Not a general medical encyclopedia — only answers from provided context

This framing matters in interviews. The project demonstrates ML engineering
skills, not clinical knowledge. The medical domain is the vehicle, not the
destination.

---

## How it compares to other "medical chatbot" projects on GitHub

| Feature | Typical GitHub medical chatbot | ClinicalMind |
|---|---|---|
| Fine-tuning | None — uses base model | QLoRA on PubMedQA |
| Hallucination measurement | None | RAGAS faithfulness + relevancy |
| Before/after comparison | None | Quantified 31% → 12% |
| Training cost | N/A | $0 on Kaggle |
| Inference | OpenAI (paid) | Groq (free) |
| Interview story | "I built a chatbot" | "I reduced hallucination by 19 points and measured it" |
