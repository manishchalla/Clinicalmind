"""Tests for ClinicalMind — all run offline, no GPU, no API keys needed."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pytest


# ── Pipeline tests ────────────────────────────────────────────────────────────

def test_pipeline_init_no_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    from src.pipeline.inference import ClinicalPipeline
    p = ClinicalPipeline()
    assert not p.available

def test_pipeline_returns_error_without_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    from src.pipeline.inference import ClinicalPipeline
    p = ClinicalPipeline()
    result = p.answer("test question", "test context")
    assert result["error"] is True

def test_pipeline_parse_response_decision():
    from src.pipeline.inference import ClinicalPipeline
    p = ClinicalPipeline()
    raw = "Based on the context, metformin reduces mortality. DECISION: YES CONFIDENCE: 85%"
    result = p._parse_response(raw, "test context")
    assert result["decision"] == "YES"
    assert result["confidence"] == 85

def test_pipeline_parse_response_no_decision():
    from src.pipeline.inference import ClinicalPipeline
    p = ClinicalPipeline()
    raw = "The evidence is unclear."
    result = p._parse_response(raw, "test context")
    assert result["decision"] == "MAYBE"

def test_pipeline_parse_clips_long_answer():
    from src.pipeline.inference import ClinicalPipeline
    p = ClinicalPipeline()
    raw = "A" * 2000 + " DECISION: NO CONFIDENCE: 60%"
    result = p._parse_response(raw, "ctx")
    assert result["decision"] == "NO"


# ── Data loader tests ─────────────────────────────────────────────────────────

def test_demo_samples_structure():
    from src.utils.data_loader import get_demo_samples
    samples = get_demo_samples()
    assert len(samples) >= 1
    for s in samples:
        assert "question" in s
        assert "context" in s
        assert "ground_truth" in s
        assert "decision" in s

def test_demo_samples_decisions_valid():
    from src.utils.data_loader import get_demo_samples
    valid = {"yes", "no", "maybe"}
    for s in get_demo_samples():
        assert s["decision"].lower() in valid

def test_demo_samples_non_empty():
    from src.utils.data_loader import get_demo_samples
    for s in get_demo_samples():
        assert len(s["question"]) > 10
        assert len(s["context"]) > 50


# ── Eval pipeline tests ───────────────────────────────────────────────────────

def test_faithfulness_scoring_no_api(monkeypatch):
    """Faithfulness scorer should handle groq failure gracefully."""
    from src.eval.ragas_eval import compute_faithfulness_score
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    # Should return fallback score, not crash
    score = compute_faithfulness_score("q", "ctx", "answer")
    assert 0.0 <= score <= 1.0

def test_relevancy_scoring_no_api(monkeypatch):
    from src.eval.ragas_eval import compute_answer_relevancy
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    score = compute_answer_relevancy("question", "answer")
    assert 0.0 <= score <= 1.0

def test_groq_complete_raises_without_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    from src.eval.ragas_eval import groq_complete
    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        groq_complete("test prompt")
