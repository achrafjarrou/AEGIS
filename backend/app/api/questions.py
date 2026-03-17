from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.core.database import get_db
from app.models.question import Question

router = APIRouter(prefix="/questions", tags=["Questions"])


@router.get("/")
async def list_questions(
    type: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    query = select(Question).where(Question.is_active == 1)
    if type:
        query = query.where(Question.type == type)
    if difficulty:
        query = query.where(Question.difficulty == difficulty)

    result = await db.execute(query.order_by(Question.id))
    questions = result.scalars().all()
    return [
        {
            "id": q.id,
            "type": q.type.value,
            "difficulty": q.difficulty.value,
            "category": q.category,
            "text": q.text,
            "companies": q.companies or [],
            "tags": q.tags or [],
        }
        for q in questions
    ]


async def seed_questions(db: AsyncSession):
    """Seed the question bank on first startup."""
    existing = await db.execute(select(Question).limit(1))
    if existing.scalar_one_or_none():
        return  # Already seeded

    QUESTIONS = [
        # Behavioral
        {"type": "behavioral", "difficulty": "medium", "category": "Leadership",
         "text": "Tell me about a time you led a team through a major challenge or crisis.",
         "companies": ["Google", "Amazon", "Meta"], "tags": ["leadership", "crisis"]},
        {"type": "behavioral", "difficulty": "hard", "category": "Conflict",
         "text": "Describe a situation where you strongly disagreed with your manager. How did you handle it?",
         "companies": ["Meta", "Apple", "Netflix"], "tags": ["conflict", "influence"]},
        {"type": "behavioral", "difficulty": "medium", "category": "Impact",
         "text": "What is the most impactful project you've worked on? How did you measure success?",
         "companies": ["Google", "Stripe", "Airbnb"], "tags": ["impact", "ownership"]},
        {"type": "behavioral", "difficulty": "easy", "category": "Growth",
         "text": "Tell me about a time you failed publicly and what you learned from it.",
         "companies": ["Amazon", "Microsoft"], "tags": ["growth", "self-awareness"]},
        {"type": "behavioral", "difficulty": "hard", "category": "Influence",
         "text": "Give an example of a time you influenced people without direct authority.",
         "companies": ["Google", "Stripe"], "tags": ["influence", "leadership"]},
        # System Design
        {"type": "system_design", "difficulty": "medium", "category": "Storage",
         "text": "Design a URL shortener like bit.ly — handle 1B URLs, 100M daily active users.",
         "companies": ["Twitter", "Uber"], "tags": ["storage", "hashing"]},
        {"type": "system_design", "difficulty": "hard", "category": "Distributed",
         "text": "Design a distributed message queue like Apache Kafka from scratch.",
         "companies": ["LinkedIn", "Netflix"], "tags": ["distributed", "messaging"]},
        {"type": "system_design", "difficulty": "hard", "category": "Feed",
         "text": "Design Instagram's news feed — ranking, real-time updates, personalization at scale.",
         "companies": ["Meta", "TikTok"], "tags": ["feed", "ranking"]},
        {"type": "system_design", "difficulty": "hard", "category": "Search",
         "text": "Design Google Search autocomplete — low latency, global scale, personalization.",
         "companies": ["Google"], "tags": ["search", "trie"]},
        # Coding
        {"type": "coding", "difficulty": "medium", "category": "Data Structures",
         "text": "Implement an LRU Cache with O(1) get and put operations.",
         "companies": ["Google", "Amazon", "Meta"], "tags": ["hashmap", "linked-list"]},
        {"type": "coding", "difficulty": "hard", "category": "Dynamic Programming",
         "text": "Given a string, find the length of the longest palindromic substring.",
         "companies": ["Meta", "Amazon"], "tags": ["dp", "strings"]},
        {"type": "coding", "difficulty": "medium", "category": "Trees",
         "text": "Serialize and deserialize a binary tree.",
         "companies": ["Microsoft", "Amazon"], "tags": ["trees", "bfs"]},
        {"type": "coding", "difficulty": "hard", "category": "Graphs",
         "text": "Find all strongly connected components in a directed graph (Tarjan's or Kosaraju's).",
         "companies": ["Google", "Palantir"], "tags": ["graphs", "dfs"]},
        # ML Design
        {"type": "ml_design", "difficulty": "hard", "category": "Recommendation",
         "text": "Design a real-time music recommendation system for Spotify (100M users).",
         "companies": ["Spotify", "Netflix"], "tags": ["recommendation", "collaborative-filtering"]},
        {"type": "ml_design", "difficulty": "medium", "category": "Classification",
         "text": "Design a fraud detection system that processes 10M transactions/day in real-time.",
         "companies": ["Stripe", "PayPal"], "tags": ["classification", "anomaly-detection"]},
    ]

    for q in QUESTIONS:
        from app.models.session import InterviewType, Difficulty
        db.add(Question(
            type=InterviewType(q["type"]),
            difficulty=Difficulty(q["difficulty"]),
            category=q["category"],
            text=q["text"],
            companies=q["companies"],
            tags=q["tags"],
        ))
    await db.flush()
    print("[AEGIS] Question bank seeded ✓")
