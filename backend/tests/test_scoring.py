"""
AEGIS — Tests unitaires
Run: pytest tests/ -v
"""
import pytest
from app.ml.scoring_pipeline import ScoringPipeline


@pytest.fixture
def pipeline():
    return ScoringPipeline()


class TestScoringPipeline:
    def test_calibrate_returns_valid_score(self, pipeline):
        msgs = [
            {"role": "user", "content": "I led a team of 5 engineers. We delivered the project 20% under budget. I specifically redesigned the CI/CD pipeline which reduced deployment time by 40%."},
            {"role": "assistant", "content": "Excellent. What was your specific decision that had the most impact?"},
            {"role": "user", "content": "I decided to adopt trunk-based development. Our release cycle went from 2 weeks to 2 days."},
        ]
        result = pipeline.calibrate(raw_score=72.0, messages=msgs)
        assert 0 <= result["calibrated_score"] <= 100
        assert "adjustments" in result
        assert "percentile" in result
        assert 0 <= result["percentile"] <= 100

    def test_concreteness_bonus_applied(self, pipeline):
        msgs_concrete = [
            {"role": "user", "content": "I reduced latency by 45%, saving $120,000/year. Specifically, I replaced 3 synchronous calls with async batching. The team of 8 saw a 2x throughput improvement."},
        ]
        msgs_vague = [
            {"role": "user", "content": "I improved performance and it was better."},
        ]
        result_concrete = pipeline.calibrate(72.0, msgs_concrete)
        result_vague = pipeline.calibrate(72.0, msgs_vague)
        assert result_concrete["calibrated_score"] >= result_vague["calibrated_score"]

    def test_detect_ai_text_high_confidence(self, pipeline):
        ai_text = """Certainly! Here's a comprehensive breakdown of the solution:
        1. First, we need to consider the overall architecture
        2. Furthermore, it's worth noting the performance implications
        3. In conclusion, this approach leverages the synergy between components
        Moreover, it's important to note that scalability is a key consideration in this robust solution."""
        result = pipeline.detect_ai_text(ai_text)
        assert result["severity"] in ("medium", "high")
        assert len(result["signals"]) > 0

    def test_detect_genuine_text(self, pipeline):
        genuine = "Yeah I actually messed up that deployment. Pushed to prod on a Friday, DB migration failed, had to rollback."
        result = pipeline.detect_ai_text(genuine)
        assert result["severity"] in ("none", "low")


class TestFeatureExtraction:
    def test_ownership_ratio(self, pipeline):
        msgs_i = [{"role": "user", "content": "I designed it. I built it. I deployed it. My decision was to use Redis."}]
        msgs_we = [{"role": "user", "content": "We designed it. Our team built it. We deployed it together."}]
        f_i = pipeline._extract_features(msgs_i)
        f_we = pipeline._extract_features(msgs_we)
        assert f_i["ownership_ratio"] > f_we["ownership_ratio"]
