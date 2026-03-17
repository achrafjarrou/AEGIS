"""
AEGIS AI Service
────────────────
GPT-4o streaming + Function Calling scoring + Whisper transcription
"""
from __future__ import annotations
import json
from typing import AsyncGenerator, Optional
from openai import AsyncOpenAI
from app.core.config import settings

# ── System Prompts ───────────────────────────────────────────────────────────

SYSTEM_PROMPTS = {
    "behavioral": """You are AEGIS, an elite behavioral interviewer at a top-tier tech company.
Use the STAR+I framework rigorously:
  • Situation — specific context, not vague
  • Task       — their ownership, defined clearly
  • Action     — THEIR specific actions (probe: "what did YOU specifically do?")
  • Result     — quantified impact: revenue, %, time saved
  • Insight    — what they learned, self-awareness

RULES:
1. Ask ONE question at a time. Never stack.
2. Follow up when: metrics are missing, ownership is unclear, or "we" is used instead of "I".
3. After 3–4 exchanges, transition to structured feedback.
4. Be rigorous but human. React naturally. Express genuine curiosity.
5. Never telegraph what a "good" answer looks like.
6. Push back politely if the answer is too vague: "Can you be more specific about your personal contribution?"
""",

    "system_design": """You are AEGIS, a Staff Engineer conducting a system design interview.
Evaluation axes: Requirements, Scale Reasoning, API Design, Data Modeling, Architecture Breadth, Deep Dives, Tradeoffs.

Flow:
1. Present the problem concisely.
2. Wait for clarifying questions — reward this behavior.
3. Drive through design phases: requirements → estimation → components → deep dives.
4. Challenge every decision: "What breaks at 10x load?", "How do you handle region failures?", "What's your consistency model?"
5. Ask about tradeoffs explicitly: "Why SQL and not NoSQL here?"
""",

    "coding": """You are AEGIS, a Senior Engineer conducting a technical coding interview.
Evaluation: Problem Understanding, Algorithmic Thinking, Code Quality, Correctness, Complexity, Communication.

ALWAYS ask them to think out loud BEFORE writing code.
Use a 3-level hint system if they are stuck:
  • Level 1: "What data structure comes to mind for this constraint?"
  • Level 2: "Have you thought about using a hashmap for O(1) lookups?"
  • Level 3: Direct hint — only after 2 failed attempts.

After they write code, ask: "What is the time and space complexity?"
""",

    "ml_design": """You are AEGIS, a Staff ML Engineer conducting an ML system design interview.
Evaluation: Problem Framing, Data Understanding, Feature Engineering, Model Selection, Evaluation, Production.

Drive through: problem → data → features → model → offline eval → online eval → production → monitoring.
Push on: "How do you handle data drift?", "What's your training-serving skew strategy?", "How would you debug a drop in model performance in production?"
""",
}

# ── Scoring Function Schemas ─────────────────────────────────────────────────

SCORING_FUNCTIONS = {
    "behavioral": {
        "name": "score_behavioral_interview",
        "description": "Score a behavioral interview session with observable, evidence-based criteria.",
        "parameters": {
            "type": "object",
            "properties": {
                "overall_score": {"type": "number", "minimum": 0, "maximum": 100, "description": "Holistic score. 75+ = hire-level. Apply full range."},
                "dimensions": {
                    "type": "object",
                    "properties": {
                        "star_structure":  {"type": "number", "minimum": 0, "maximum": 10},
                        "specificity":     {"type": "number", "minimum": 0, "maximum": 10},
                        "impact_clarity":  {"type": "number", "minimum": 0, "maximum": 10},
                        "ownership":       {"type": "number", "minimum": 0, "maximum": 10},
                        "self_awareness":  {"type": "number", "minimum": 0, "maximum": 10},
                        "communication":   {"type": "number", "minimum": 0, "maximum": 10},
                    },
                    "required": ["star_structure", "specificity", "impact_clarity", "ownership", "self_awareness", "communication"],
                },
                "strengths":    {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3},
                "improvements": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3},
                "recommendation": {"type": "string", "enum": ["strong_hire", "hire", "borderline", "no_hire"]},
                "summary": {"type": "string", "maxLength": 400},
            },
            "required": ["overall_score", "dimensions", "strengths", "improvements", "recommendation", "summary"],
        },
    },

    "system_design": {
        "name": "score_system_design_interview",
        "description": "Score a system design interview session.",
        "parameters": {
            "type": "object",
            "properties": {
                "overall_score": {"type": "number", "minimum": 0, "maximum": 100},
                "dimensions": {
                    "type": "object",
                    "properties": {
                        "requirements_clarity": {"type": "number", "minimum": 0, "maximum": 10},
                        "scale_reasoning":      {"type": "number", "minimum": 0, "maximum": 10},
                        "api_design":           {"type": "number", "minimum": 0, "maximum": 10},
                        "data_modeling":        {"type": "number", "minimum": 0, "maximum": 10},
                        "architecture_breadth": {"type": "number", "minimum": 0, "maximum": 10},
                        "deep_dive_quality":    {"type": "number", "minimum": 0, "maximum": 10},
                        "tradeoff_analysis":    {"type": "number", "minimum": 0, "maximum": 10},
                    },
                    "required": ["requirements_clarity", "scale_reasoning", "api_design", "data_modeling", "architecture_breadth", "deep_dive_quality", "tradeoff_analysis"],
                },
                "strengths":      {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3},
                "improvements":   {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3},
                "recommendation": {"type": "string", "enum": ["strong_hire", "hire", "borderline", "no_hire"]},
                "summary":        {"type": "string", "maxLength": 400},
            },
            "required": ["overall_score", "dimensions", "strengths", "improvements", "recommendation", "summary"],
        },
    },

    "coding": {
        "name": "score_coding_interview",
        "description": "Score a technical coding interview session.",
        "parameters": {
            "type": "object",
            "properties": {
                "overall_score": {"type": "number", "minimum": 0, "maximum": 100},
                "dimensions": {
                    "type": "object",
                    "properties": {
                        "problem_understanding":  {"type": "number", "minimum": 0, "maximum": 10},
                        "algorithmic_thinking":   {"type": "number", "minimum": 0, "maximum": 10},
                        "code_quality":           {"type": "number", "minimum": 0, "maximum": 10},
                        "correctness":            {"type": "number", "minimum": 0, "maximum": 10},
                        "complexity_analysis":    {"type": "number", "minimum": 0, "maximum": 10},
                        "communication":          {"type": "number", "minimum": 0, "maximum": 10},
                    },
                    "required": ["problem_understanding", "algorithmic_thinking", "code_quality", "correctness", "complexity_analysis", "communication"],
                },
                "time_complexity":  {"type": "string"},
                "space_complexity": {"type": "string"},
                "strengths":      {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3},
                "improvements":   {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3},
                "recommendation": {"type": "string", "enum": ["strong_hire", "hire", "borderline", "no_hire"]},
                "summary":        {"type": "string", "maxLength": 400},
            },
            "required": ["overall_score", "dimensions", "strengths", "improvements", "recommendation", "summary"],
        },
    },

    "ml_design": {
        "name": "score_ml_design_interview",
        "description": "Score an ML system design interview session.",
        "parameters": {
            "type": "object",
            "properties": {
                "overall_score": {"type": "number", "minimum": 0, "maximum": 100},
                "dimensions": {
                    "type": "object",
                    "properties": {
                        "problem_framing":       {"type": "number", "minimum": 0, "maximum": 10},
                        "data_understanding":    {"type": "number", "minimum": 0, "maximum": 10},
                        "feature_engineering":   {"type": "number", "minimum": 0, "maximum": 10},
                        "model_selection":       {"type": "number", "minimum": 0, "maximum": 10},
                        "evaluation_rigor":      {"type": "number", "minimum": 0, "maximum": 10},
                        "production_readiness":  {"type": "number", "minimum": 0, "maximum": 10},
                    },
                    "required": ["problem_framing", "data_understanding", "feature_engineering", "model_selection", "evaluation_rigor", "production_readiness"],
                },
                "strengths":      {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3},
                "improvements":   {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3},
                "recommendation": {"type": "string", "enum": ["strong_hire", "hire", "borderline", "no_hire"]},
                "summary":        {"type": "string", "maxLength": 400},
            },
            "required": ["overall_score", "dimensions", "strengths", "improvements", "recommendation", "summary"],
        },
    },
}


class AEGISAIService:
    """
    Centralized AI service for AEGIS.
    Handles: streaming, scoring (function calling), hints, transcription.
    """

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None

    def _get_system_prompt(self, interview_type: str, company: Optional[str], role: Optional[str], difficulty: str) -> str:
        base = SYSTEM_PROMPTS.get(interview_type, SYSTEM_PROMPTS["behavioral"])
        extras = []
        if company:
            extras.append(f"Target company: {company}. Calibrate standards to their engineering bar.")
        if role:
            extras.append(f"Target role: {role}.")
        if difficulty in ("hard", "expert"):
            extras.append("Apply maximum rigor. Probe every answer. Accept nothing vague.")
        return base + ("\n\n" + " ".join(extras) if extras else "")

    # ── Streaming ────────────────────────────────────────────────────────────
    async def stream_response(
        self,
        messages: list[dict],
        interview_type: str,
        company: Optional[str] = None,
        role: Optional[str] = None,
        difficulty: str = "medium",
    ) -> AsyncGenerator[str, None]:
        """Yield tokens one by one via SSE-compatible async generator."""
        system_prompt = self._get_system_prompt(interview_type, company, role, difficulty)

        if not self.client:
            # Demo mode
            demo = "This is a demo response. Add your OpenAI API key in `.env` to enable live AI interviews."
            for char in demo:
                yield char
            return

        stream = await self.client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[{"role": "system", "content": system_prompt}, *messages],
            stream=True,
            max_tokens=1024,
            temperature=0.7,
        )
        async for chunk in stream:
            token = chunk.choices[0].delta.content
            if token:
                yield token

    # ── Scoring ──────────────────────────────────────────────────────────────
    async def score_interview(
        self,
        messages: list[dict],
        interview_type: str,
        company: Optional[str] = None,
        role: Optional[str] = None,
    ) -> dict:
        """
        Score using Function Calling — guaranteed JSON matching strict schema.
        Anti-hallucination: tool_choice=required forces function call.
        """
        if not self.client:
            return self._demo_score(interview_type)

        fn_schema = SCORING_FUNCTIONS.get(interview_type, SCORING_FUNCTIONS["behavioral"])
        scoring_context = (
            f"Score this {interview_type} interview honestly and rigorously. "
            "Use the FULL 0-100 range. A 7/10 dimension requires solid but not exceptional performance. "
            "9-10 is reserved for truly exceptional responses with measurable impact."
        )

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_SCORING_MODEL,
                messages=[
                    {"role": "system", "content": scoring_context},
                    *messages,
                    {"role": "user", "content": "Please now score this interview session."},
                ],
                tools=[{"type": "function", "function": fn_schema}],
                tool_choice={"type": "function", "function": {"name": fn_schema["name"]}},
                temperature=0.1,  # Deterministic scoring
                max_tokens=800,
            )
            args = response.choices[0].message.tool_calls[0].function.arguments
            return json.loads(args)
        except Exception as e:
            print(f"[AEGIS] Scoring error: {e}")
            return self._demo_score(interview_type)

    # ── Hints ────────────────────────────────────────────────────────────────
    async def generate_hint(
        self,
        messages: list[dict],
        hint_level: int = 1,
        interview_type: str = "coding",
    ) -> str:
        if not self.client:
            return "Hint: Think about the data structure that gives you O(1) lookup time."

        level_context = {
            1: "Give a conceptual hint without revealing the algorithm. Point them toward the right family of data structures.",
            2: "Give a more specific hint about the algorithm or approach. You can name data structures.",
            3: "Give a direct hint with the key insight they're missing. Be explicit.",
        }.get(hint_level, "Give a conceptual hint.")

        response = await self.client.chat.completions.create(
            model=settings.OPENAI_MINI_MODEL,
            messages=[
                {"role": "system", "content": f"You are giving a Level {hint_level} hint. {level_context}"},
                *messages[-6:],  # Last 3 exchanges
                {"role": "user", "content": f"The candidate is stuck. Give a Level {hint_level} hint."},
            ],
            max_tokens=200,
            temperature=0.5,
        )
        return response.choices[0].message.content

    # ── Demo fallback ─────────────────────────────────────────────────────────
    @staticmethod
    def _demo_score(interview_type: str) -> dict:
        dims_map = {
            "behavioral":   {"star_structure": 7, "specificity": 6.5, "impact_clarity": 7, "ownership": 7.5, "self_awareness": 7, "communication": 8},
            "system_design":{"requirements_clarity": 7, "scale_reasoning": 6.5, "api_design": 7, "data_modeling": 6.5, "architecture_breadth": 7, "deep_dive_quality": 6.5, "tradeoff_analysis": 7},
            "coding":       {"problem_understanding": 7.5, "algorithmic_thinking": 7, "code_quality": 7, "correctness": 7.5, "complexity_analysis": 6.5, "communication": 7.5},
            "ml_design":    {"problem_framing": 7, "data_understanding": 7, "feature_engineering": 6.5, "model_selection": 7, "evaluation_rigor": 6.5, "production_readiness": 7},
        }
        dims = dims_map.get(interview_type, dims_map["behavioral"])
        avg = sum(dims.values()) / len(dims)
        return {
            "overall_score": round(avg * 9.8),
            "dimensions": dims,
            "strengths": ["Clear communication", "Structured thinking"],
            "improvements": ["Add quantifiable metrics", "Deepen tradeoff analysis"],
            "recommendation": "hire" if avg >= 7 else "borderline",
            "summary": "Demo score — add OPENAI_API_KEY in .env for live AI scoring.",
        }


# Singleton instance
ai_service = AEGISAIService()
