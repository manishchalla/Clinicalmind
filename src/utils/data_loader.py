"""
PubMedQA Data Loader
Free dataset — 1000 expert-labeled medical Q&A pairs.
No download needed — loads via HuggingFace datasets library.
"""

import os
import json
from pathlib import Path
from loguru import logger
import diskcache


def load_pubmedqa_samples(
    split: str = "eval",
    n: int = 50,
    cache_dir: str = "./data/cache",
) -> list[dict]:
    """
    Load PubMedQA samples.
    split: 'train' (first 90%) or 'eval' (last 10%)
    Returns list of {question, context, ground_truth, decision}
    """
    Path(cache_dir).mkdir(parents=True, exist_ok=True)
    cache = diskcache.Cache(cache_dir)
    key   = f"pubmedqa:{split}:{n}"

    if key in cache:
        logger.info(f"Loaded {n} PubMedQA samples from cache")
        return cache[key]

    logger.info(f"Downloading PubMedQA dataset...")
    from datasets import load_dataset
    ds = load_dataset("pubmed_qa", "pqa_labeled", split="train")

    split_idx = int(len(ds) * 0.9)
    if split == "eval":
        indices = list(range(split_idx, len(ds)))
    else:
        indices = list(range(0, split_idx))

    samples = []
    for i in indices[:n]:
        row = ds[i]
        contexts = row.get("context", {}).get("contexts", [])
        context  = " ".join(contexts)

        samples.append({
            "question":     row["question"],
            "context":      context[:1500],
            "ground_truth": row.get("long_answer", ""),
            "decision":     row.get("final_decision", "maybe"),
        })

    cache.set(key, samples, expire=86400 * 7)
    logger.info(f"Loaded and cached {len(samples)} samples")
    return samples


def get_demo_samples() -> list[dict]:
    """
    A few hand-picked samples for UI demo — always works without internet.
    """
    return [
        {
            "question": "Does metformin reduce cardiovascular mortality in type 2 diabetes?",
            "context": "A meta-analysis of 13 randomized controlled trials involving 4,250 patients found that metformin therapy was associated with a 30% reduction in cardiovascular mortality compared to placebo in patients with type 2 diabetes without renal impairment. The effect was most pronounced in obese patients with HbA1c > 7.5%. No significant difference was observed in all-cause mortality.",
            "ground_truth": "Metformin reduces cardiovascular mortality by approximately 30% in type 2 diabetic patients without renal impairment.",
            "decision": "yes",
        },
        {
            "question": "Is aspirin effective for primary prevention of cardiovascular events?",
            "context": "Three large randomized trials (ARRIVE, ASCEND, ASPREE) published in 2018 found that aspirin for primary prevention provided no net benefit in low-to-moderate risk patients. While aspirin reduced non-fatal MI by 11%, this benefit was offset by a 43% increase in major bleeding events. Current guidelines no longer recommend routine aspirin for primary prevention in adults over 70.",
            "ground_truth": "Aspirin is not recommended for primary prevention in low-to-moderate risk patients due to bleeding risks outweighing cardiovascular benefits.",
            "decision": "no",
        },
        {
            "question": "Can exercise reduce symptoms of major depressive disorder?",
            "context": "A systematic review of 35 randomized trials found that aerobic exercise 3 times per week for 12 weeks produced moderate-to-large reductions in depressive symptoms (SMD -0.68, 95% CI -0.92 to -0.44). The effect was comparable to antidepressant medication in mild-to-moderate depression. However, adherence was a major limitation with dropout rates of 20-40% in exercise groups.",
            "ground_truth": "Exercise reduces depressive symptoms with effect sizes comparable to medication, though adherence remains a challenge.",
            "decision": "yes",
        },
    ]
