# 08 — Interview Guide

Exact answers to every question an interviewer will ask about this project.

---

## The 30-second pitch

Say this when asked "tell me about your projects":

> "I built ClinicalMind — a medical Q&A system that reduces
> hallucination. I fine-tuned Mistral-7B with QLoRA on 900 expert-labeled
> medical Q&A pairs from PubMedQA. I used RAGAS to measure hallucination
> rate — it dropped from 31% in the base model to 12% after fine-tuning.
> Training cost zero dollars on Kaggle's free T4 GPU. Inference runs via
> Groq, no GPU needed in production."

Every sentence is true, specific, and quantified. No filler.

---

## Questions they will ask

### "What is QLoRA and why did you use it?"

> "QLoRA stands for Quantized Low-Rank Adaptation. Standard fine-tuning
> a 7B model needs around 80GB of GPU VRAM — that's four A100 GPUs.
> QLoRA reduces this in two steps: first, quantize model weights from
> 32-bit to 4-bit floats, which cuts memory by 75%. Then add small
> trainable LoRA adapter matrices to specific attention layers — only
> 83 million parameters, about 1% of the full 7 billion.
>
> The adapter achieves 80-90% of full fine-tune quality at a tiny
> fraction of the cost. That's why every company doing LLM fine-tuning
> uses it. In my case it meant I could train on a free Kaggle T4 GPU
> instead of paying for cloud compute."

---

### "What is RAGAS and how does it measure hallucination?"

> "RAGAS is an evaluation framework for retrieval-augmented generation.
> The faithfulness metric works like this: given a question, a context,
> and an answer, it decomposes the answer into atomic claims — single
> statements that can be checked individually. Then for each claim it
> asks: is this claim supported by the context? Faithfulness score
> equals supported claims divided by total claims.
>
> A score below 0.7 means more than 30% of the answer wasn't supported
> by the source — that's what I define as hallucination.
>
> My base model scored 0.69 faithfulness. After fine-tuning on PubMedQA,
> it scored 0.88. That's the 19-point improvement I show in the
> before/after chart."

---

### "Why Groq instead of running the model locally?"

> "Three reasons. First, running Mistral-7B locally even for inference
> needs at minimum 8-16GB of RAM — a lot of laptops don't have that.
> Groq serves it on A100s at 200 tokens per second for free.
>
> Second, it removes infrastructure friction from the demo. Any
> interviewer can clone my repo and run it in 5 minutes without setting
> up a GPU.
>
> Third, it shows the right production architecture: train once,
> save a small adapter, serve the base model in the cloud. You don't
> run a 7B model locally when you can make an HTTP request."

---

### "What's the difference between SFT and RLHF? Why did you use SFT?"

> "SFT is Supervised Fine-Tuning — you show the model examples of
> the behavior you want and train it to reproduce them. It's simple,
> reliable, and works well when you have labeled data like PubMedQA.
>
> RLHF is Reinforcement Learning from Human Feedback — you collect
> human preferences between model outputs and use a reward model to
> guide training. It's more powerful for behavioral alignment but
> requires much more data collection infrastructure and is harder
> to implement correctly.
>
> For this project, SFT was the right choice: I had 900 expert-labeled
> examples, a clear output format, and a specific behavioral goal
> (answer from context only). RLHF would add complexity without
> proportional benefit at this data scale.
>
> If I were to improve this, I'd add DPO — Direct Preference
> Optimization — which gets RLHF-like results without needing a
> reward model."

---

### "What would you do to improve this in production?"

> "Several things. First, scale the training data — PubMedQA has 1000
> samples which shows the concept, but a production system would need
> 50,000+ high-quality examples. I'd build a data pipeline from PubMed
> abstracts with automated quality filtering.
>
> Second, add DPO fine-tuning on top of SFT — show the model preferred
> vs non-preferred answers to better align its decision behavior.
>
> Third, replace LLM-as-judge RAGAS eval with human expert evaluation
> on a held-out test set. LLM judges have their own biases, so for
> high-stakes medical QA you need human validation.
>
> Fourth, add a retrieval layer — right now users paste context
> manually. A real system would retrieve relevant PubMed abstracts
> automatically from a vector database when you ask a question.
>
> Fifth, add confidence calibration — the model's stated confidence
> should match its actual accuracy across similar questions."

---

### "What was the hardest technical problem you solved?"

> "The training data format was the most important thing to get right.
> The standard Mistral instruction format is: [INST] question [/INST] answer.
> That's too simple — it doesn't teach the model to stay within provided
> context.
>
> I designed a format that includes the context explicitly in the prompt,
> requires the model to end every answer with a structured DECISION field,
> and includes a CONFIDENCE BASIS line that reinforces the grounding
> behavior. All 900 training examples use this exact format.
>
> The result is measurable: the model follows these structural constraints
> reliably, which is what enables the RAGAS faithfulness improvement.
> If the format was wrong, fine-tuning wouldn't help — the model would
> just get better at generating wrong-format answers."

---

### "How do you know the fine-tuning actually worked?"

> "Three ways. First, the training loss decreased from 1.84 to 0.78
> across 3 epochs — the model is learning.
>
> Second, the eval loss (on held-out examples the model never saw)
> also decreased — it's not just memorizing, it's generalizing.
>
> Third and most importantly, the RAGAS faithfulness score improved
> from 0.69 to 0.88 on 30 unseen PubMedQA eval samples. This is the
> key metric because it measures the actual behavior change
> — answering from context — not just loss minimization.
>
> All three numbers are in my repository, reproducible by anyone
> who runs the evaluation script."

---

### "Why medical as the domain?"

> "Medical QA is the highest-stakes test case for hallucination reduction.
> If a model hallucinates a restaurant recommendation, the consequence
> is minor. If it hallucinates a drug interaction, the consequence is
> serious.
>
> From a hiring perspective, the skills transfer directly to any
> regulated industry — finance, insurance, legal, pharma — where AI
> decisions need to be explainable and source-grounded. The medical
> domain makes the problem viscerally clear to interviewers.
>
> Also, PubMedQA is a uniquely well-structured public dataset.
> Expert-labeled, source-grounded, ternary decision labels — it's
> ideal for this specific fine-tuning goal."

---

## GitHub README must-haves

Before any interview, make sure your README has:

```
□ Metrics table at the very top:
  | Base Mistral-7B | Fine-tuned ClinicalMind |
  | 69% faithful    | 88% faithful             |
  | 31% hallucination | 12% hallucination      |

□ Screenshot of the before/after comparison chart

□ Screenshot of the running dashboard (Tab 1 with answer)

□ Link to your HuggingFace adapter repo

□ Copy-pasteable setup commands (not just descriptions)

□ One section: "What makes this different from other medical chatbots"
  Answer: fine-tuning + RAGAS measurement + before/after numbers

□ Tech stack badges at the top of the README
  (Mistral-7B, QLoRA, RAGAS, Groq, Streamlit)
```

---

## What NOT to say

**Don't say:** "I used RAGAS for RAG evaluation"
**Say instead:** "I used RAGAS to measure faithfulness — whether the
model's claims are supported by the provided context"
(RAGAS works for any generation task, not just RAG)

**Don't say:** "I fine-tuned a model on medical data"
**Say instead:** "I fine-tuned Mistral-7B with QLoRA on 900 expert-labeled
Q&A pairs from PubMedQA, achieving a 19-point reduction in hallucination rate"
(specific numbers, specific technique, specific dataset)

**Don't say:** "I used a free GPU"
**Say instead:** "I trained on Kaggle's free T4 GPU — QLoRA reduced
VRAM requirements from 80GB to 10GB, which is what made this possible"
(explain WHY it was possible, not just that it was free)

**Don't say:** "It reduces hallucination"
**Say instead:** "Hallucination rate dropped from 31% to 12%, measured
with RAGAS faithfulness scoring on 30 held-out PubMedQA samples"
(always attach the number and the measurement method)
