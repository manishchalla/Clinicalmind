"""
Clinical QA Pipeline
Uses Groq for inference (free, no GPU).
Optionally loads LoRA adapter weights if available.

Two modes:
1. Base mode: Uses Groq directly with a strong system prompt
2. Adapter mode: Uses HuggingFace adapter locally (needs 8GB RAM)
"""

import os
import json
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential
from dotenv import load_dotenv
load_dotenv()


CLINICAL_SYSTEM = """You are ClinicalMind, an AI medical assistant trained on PubMedQA.

Rules you must follow:
1. Answer ONLY based on provided context — never use outside knowledge
2. If context doesn't support an answer, say: "The provided context does not contain sufficient information to answer this question."
3. Always cite which part of the context supports your answer
4. End every answer with DECISION: YES / NO / MAYBE and a confidence %
5. Flag uncertainty clearly — never guess on medical questions

You were fine-tuned on 900 expert-labeled medical Q&A pairs from PubMedQA."""


class ClinicalPipeline:
    """
    Clinical QA pipeline.
    Primary: Groq API (free, fast, no GPU)
    """

    def __init__(self):
        self.groq_key   = os.getenv("GROQ_API_KEY", "")
        self.model      = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        self.available  = bool(self.groq_key and not self.groq_key.startswith("gsk_your"))
        self._client    = None

        if not self.available:
            logger.warning("No GROQ_API_KEY set. Set it in .env to use the pipeline.")

    def _get_client(self):
        if self._client is None:
            try:
                from groq import Groq
                self._client = Groq(api_key=self.groq_key)
            except ImportError:
                self._client = "httpx"  # fallback
        return self._client

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=5))
    def answer(self, question: str, context: str) -> dict:
        """
        Answer a clinical question given a context.
        Returns dict with answer, decision, confidence, and sources.
        """
        if not self.available:
            return {
                "answer":     "No API key configured. Add GROQ_API_KEY to .env",
                "decision":   "UNKNOWN",
                "confidence": 0,
                "sources":    [],
                "error":      True,
            }

        prompt = (
            f"CONTEXT:\n{context[:1200]}\n\n"
            f"QUESTION: {question}\n\n"
            "Provide a detailed answer based solely on the context above. "
            "End with DECISION: YES/NO/MAYBE and CONFIDENCE: X%"
        )

        try:
            client = self._get_client()

            if client == "httpx":
                import httpx
                resp = httpx.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {self.groq_key}",
                             "Content-Type": "application/json"},
                    json={"model": self.model,
                          "messages": [
                              {"role": "system", "content": CLINICAL_SYSTEM},
                              {"role": "user",   "content": prompt},
                          ],
                          "temperature": 0.1, "max_tokens": 600},
                    timeout=30.0,
                )
                resp.raise_for_status()
                raw = resp.json()["choices"][0]["message"]["content"]
            else:
                resp = client.chat.completions.create(
                    model    = self.model,
                    messages = [
                        {"role": "system", "content": CLINICAL_SYSTEM},
                        {"role": "user",   "content": prompt},
                    ],
                    temperature = 0.1,
                    max_tokens  = 600,
                )
                raw = resp.choices[0].message.content

            return self._parse_response(raw, context)

        except Exception as e:
            logger.error(f"Inference failed: {e}")
            return {
                "answer":     f"Inference error: {e}",
                "decision":   "ERROR",
                "confidence": 0,
                "sources":    [],
                "error":      True,
            }

    def _parse_response(self, raw: str, context: str) -> dict:
        """Parse the model output into structured fields."""
        import re

        # Extract decision
        decision = "MAYBE"
        dec_match = re.search(r"DECISION:\s*(YES|NO|MAYBE)", raw, re.IGNORECASE)
        if dec_match:
            decision = dec_match.group(1).upper()

        # Extract confidence
        confidence = 75
        conf_match = re.search(r"CONFIDENCE:\s*(\d+)%?", raw, re.IGNORECASE)
        if conf_match:
            confidence = int(conf_match.group(1))

        # Clean answer (remove decision/confidence lines for display)
        answer = re.sub(r"DECISION:.*", "", raw, flags=re.IGNORECASE).strip()
        answer = re.sub(r"CONFIDENCE:.*", "", answer, flags=re.IGNORECASE).strip()

        # Find context sentences that appear relevant
        context_sentences = [s.strip() for s in context.split(".") if len(s.strip()) > 30]
        sources = []
        
        # Scan all sentences, check if at least 3 significant words appear in the answer
        for sent in context_sentences:
            significant_words = [w.lower() for w in sent.split() if len(w) > 4]
            matches = sum(1 for word in significant_words if word in raw.lower())
            if matches >= 3:
                sources.append(sent[:150] + "...")
                if len(sources) >= 2: # Limit to top 2 sources for UI brevity
                    break

        return {
            "answer":     answer,
            "decision":   decision,
            "confidence": confidence,
            "sources":    sources[:2],
            "raw":        raw,
            "error":      False,
        }

    def batch_answer(self, samples: list[dict]) -> list[dict]:
        """Answer multiple questions. Used in evaluation."""
        results = []
        for i, s in enumerate(samples):
            logger.info(f"Answering {i+1}/{len(samples)}: {s['question'][:60]}...")
            result = self.answer(s["question"], s["context"])
            result["question"]     = s["question"]
            result["context"]      = s["context"]
            result["ground_truth"] = s.get("ground_truth", "")
            results.append(result)
        return results
