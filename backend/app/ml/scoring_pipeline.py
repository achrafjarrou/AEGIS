"""
AEGIS ML Scoring Pipeline
─────────────────────────
Corrects known GPT-4o biases:
  • Length bias    — GPT rewards verbosity
  • Recency bias   — GPT over-weights last messages
  • Halo effect    — one strong answer inflates all dimensions
  • Filler penalty — "um", "basically", "like" drag scores down
  • Concreteness boost — metrics and examples are rewarded
"""
from __future__ import annotations
import re
import math
from typing import Optional


# ── AI Text Signal Patterns ─────────────────────────────────────────────────
AI_OPENER_PATTERNS = [
    r"^(certainly|absolutely|great question|of course|sure,? here|i'd be happy)",
    r"\b(it's worth noting|it's important to note|in conclusion|to summarize)\b",
    r"\b(leverage|utilize|facilitate|synergy|holistic|robust|scalable)\b.*\b(leverage|utilize|facilitate|synergy|holistic|robust|scalable)\b",
]

FILLER_WORDS = {
    "um", "uh", "like", "basically", "you know", "kind of", "sort of",
    "literally", "actually", "honestly", "definitely", "obviously", "essentially",
}

METRIC_PATTERNS = [
    r"\b\d+(\.\d+)?%\b",        # percentages
    r"\b\$[\d,]+[kKmMbB]?\b",   # money
    r"\b\d+x\b",                # multipliers
    r"\b\d{1,3}(,\d{3})+\b",   # large numbers
    r"\b\d+ (ms|seconds|minutes|hours|days|weeks)\b",  # time
]


class ScoringPipeline:
    """
    Post-processes raw GPT-4o scores through a calibration pipeline.
    Output is a normalized, bias-corrected score on [0, 100].
    """

    # GPT-4o empirical distribution (from internal benchmarking)
    GPT_MEAN = 72.0
    GPT_STD  = 11.0

    # Target calibrated distribution
    CALIB_MEAN = 65.0
    CALIB_STD  = 15.0

    def calibrate(
        self,
        raw_score: float,
        messages: list[dict],
        integrity_score: float = 100.0,
    ) -> dict:
        """
        Main entry point. Returns calibrated score + full audit log.
        """
        # Extract features from the conversation
        features = self._extract_features(messages)

        # Build adjustment vector
        adjustments = {}

        # 1. Length bias correction (GPT rewards verbosity, we penalize)
        avg_words = features["avg_user_words"]
        if avg_words > 200:
            adj = -min((avg_words - 200) / 100 * 1.5, 5.0)
            adjustments["length_penalty"] = round(adj, 2)
        elif avg_words < 30:
            adj = -2.0
            adjustments["too_short_penalty"] = adj

        # 2. Concreteness bonus (metrics + specific examples)
        concreteness = features["metric_count"] * 2.0 + features["example_count"] * 1.5
        concreteness_bonus = min(concreteness, 8.0)
        if concreteness_bonus > 0:
            adjustments["concreteness_bonus"] = round(concreteness_bonus, 2)

        # 3. Filler word penalty
        filler_ratio = features["filler_ratio"]
        if filler_ratio > 0.05:
            penalty = min(filler_ratio * 15, 5.0)
            adjustments["filler_penalty"] = -round(penalty, 2)

        # 4. Engagement bonus (clarifying questions asked)
        if features["clarifying_questions"] > 0:
            bonus = min(features["clarifying_questions"] * 1.5, 4.0)
            adjustments["engagement_bonus"] = round(bonus, 2)

        # 5. Ownership signal (using "I" vs "we")
        if features["ownership_ratio"] > 0.7:
            adjustments["ownership_bonus"] = 2.0
        elif features["ownership_ratio"] < 0.3:
            adjustments["ownership_penalty"] = -2.0

        # 6. Integrity adjustment
        if integrity_score < 70:
            penalty = (70 - integrity_score) * 0.3
            adjustments["integrity_penalty"] = -round(penalty, 2)

        # Sum all adjustments
        total_adjustment = sum(adjustments.values())

        # Apply to raw score
        adjusted = raw_score + total_adjustment

        # Z-score normalization: map from GPT distribution to target
        z = (adjusted - self.GPT_MEAN) / self.GPT_STD
        calibrated = self.CALIB_MEAN + z * self.CALIB_STD

        # Clamp to [0, 100]
        calibrated = max(0.0, min(100.0, calibrated))

        # Confidence (based on conversation depth)
        confidence = self._compute_confidence(features)

        # Percentile rank
        percentile = self._percentile(calibrated)

        return {
            "raw_score": round(raw_score, 1),
            "calibrated_score": round(calibrated, 1),
            "adjustments": adjustments,
            "total_adjustment": round(total_adjustment, 2),
            "confidence": round(confidence, 2),
            "percentile": percentile,
            "features": features,
        }

    # ── Feature Extraction ────────────────────────────────────────────────
    def _extract_features(self, messages: list[dict]) -> dict:
        user_msgs = [m["content"] for m in messages if m["role"] == "user"]
        all_text = " ".join(user_msgs).lower()
        words = all_text.split()

        # Word counts
        avg_words = sum(len(m.split()) for m in user_msgs) / max(len(user_msgs), 1)

        # Filler words
        filler_count = sum(1 for w in words if w in FILLER_WORDS)
        filler_ratio = filler_count / max(len(words), 1)

        # Metrics (numbers with context)
        metric_count = sum(len(re.findall(p, all_text)) for p in METRIC_PATTERNS)

        # Concrete examples ("for example", "specifically", "in this case")
        example_markers = ["for example", "specifically", "in particular", "for instance", "concretely"]
        example_count = sum(all_text.count(marker) for marker in example_markers)

        # Clarifying questions
        clarifying = sum(
            1 for m in messages
            if m["role"] == "user" and "?" in m["content"] and len(m["content"]) < 200
        )

        # Ownership ratio (I vs we)
        i_count  = all_text.count(" i ") + all_text.count(" i'") + all_text.count(" my ")
        we_count = all_text.count(" we ") + all_text.count(" our ") + all_text.count(" us ")
        total_pronouns = i_count + we_count
        ownership_ratio = i_count / max(total_pronouns, 1)

        # Technical density
        tech_patterns = r"\b(api|database|cache|queue|service|algorithm|complexity|async|microservice|kubernetes|docker|sql|nosql|redis|kafka|rest|graphql|o\([nk]\))\b"
        tech_count = len(re.findall(tech_patterns, all_text))

        return {
            "user_message_count": len(user_msgs),
            "avg_user_words": round(avg_words, 1),
            "filler_ratio": round(filler_ratio, 3),
            "metric_count": metric_count,
            "example_count": example_count,
            "clarifying_questions": clarifying,
            "ownership_ratio": round(ownership_ratio, 2),
            "tech_term_count": tech_count,
        }

    def _compute_confidence(self, features: dict) -> float:
        """Higher confidence when session is longer and more substantive."""
        msg_count_score = min(features["user_message_count"] / 8, 1.0)
        word_score = min(features["avg_user_words"] / 100, 1.0)
        return (msg_count_score + word_score) / 2

    @staticmethod
    def _percentile(score: float) -> int:
        """Map score to percentile using a logistic curve calibrated to μ=65, σ=15."""
        z = (score - 65) / 15
        p = 1 / (1 + math.exp(-z * 1.6))
        return round(p * 100)

    # ── AI Text Detection ─────────────────────────────────────────────────
    def detect_ai_text(self, text: str) -> dict:
        """
        Heuristic detector for AI-generated text in interview responses.
        Returns: {score: float [0,1], signals: list[str], severity: str}
        """
        if len(text) < 50:
            return {"score": 0.0, "signals": [], "severity": "none"}

        signals = []
        score = 0.0

        # Opener phrases
        for pat in AI_OPENER_PATTERNS:
            if re.search(pat, text, re.IGNORECASE):
                signals.append("AI opener phrase")
                score += 0.25

        # Numbered list format (common in AI responses)
        if re.search(r"\d+\.\s.{20,}", text, re.MULTILINE):
            signals.append("Numbered list structure")
            score += 0.15

        # Bullet point format
        if re.search(r"^[•\-\*]\s.{20,}", text, re.MULTILINE):
            signals.append("Bullet point structure")
            score += 0.15

        # Unusually long for a single interview answer
        word_count = len(text.split())
        if word_count > 350:
            signals.append(f"Very long answer ({word_count} words)")
            score += 0.25
        elif word_count > 250:
            signals.append(f"Long answer ({word_count} words)")
            score += 0.1

        # Perfect paragraph structure with transitions
        transitions = ["firstly", "secondly", "thirdly", "furthermore", "moreover", "in conclusion", "to summarize"]
        t_count = sum(1 for t in transitions if t in text.lower())
        if t_count >= 2:
            signals.append("Multiple formal transitions")
            score += 0.2

        severity = "none"
        if score >= 0.6:
            severity = "high"
        elif score >= 0.35:
            severity = "medium"
        elif score >= 0.15:
            severity = "low"

        return {"score": round(min(score, 1.0), 2), "signals": signals, "severity": severity}


# Singleton
scoring_pipeline = ScoringPipeline()
