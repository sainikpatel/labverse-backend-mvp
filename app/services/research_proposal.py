import json
import re
from sqlalchemy import text
from groq import Groq
from app.config import settings
from app.services.context_builder import build_llm_context

client = Groq(api_key=settings.GROQ_API_KEY)

_KEYS = [
    "title",
    "background",
    "research_problem",
    "methodology",
    "expected_contributions",
    "evaluation_plan",
]
_EMPTY = {k: "" for k in _KEYS}


def _parse_json(raw: str) -> dict:
    """Strip markdown fences, parse JSON; fall back gracefully."""
    cleaned = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
    try:
        data = json.loads(cleaned)
        for key in _KEYS:
            if key not in data or not isinstance(data[key], str):
                data[key] = ""
        return data
    except (json.JSONDecodeError, ValueError):
        return {"raw": raw, **_EMPTY}


async def generate_research_proposal(db, project_id: int, user_id: int) -> dict:
    """
    Fetch paper chunks, then ask an LLM to generate a structured
    research proposal as JSON.
    """

    result = await db.execute(text("""
        SELECT c.chunk_text, p.title
        FROM paper_chunks c
        JOIN papers p ON p.id = c.paper_id
        WHERE p.project_id = :project_id
          AND p.user_id    = :user_id
        LIMIT 12
    """), {"project_id": project_id, "user_id": user_id})

    rows = result.fetchall()

    if not rows:
        return {
            "message": "No papers found in this project. Upload papers first.",
            **_EMPTY,
        }

    context = await build_llm_context(rows)

    prompt = f"""You are an academic research advisor.

Using the provided research papers, generate a research proposal.

Return ONLY a valid JSON object with no markdown, no prose, and no extra text:

{{
  "title": "...",
  "background": "...",
  "research_problem": "...",
  "methodology": "...",
  "expected_contributions": "...",
  "evaluation_plan": "..."
}}

Guidelines:
- "title": A concise, compelling research title (one sentence).
- "background": 2-4 sentences on the research domain and existing work.
- "research_problem": The specific gap or problem being addressed (2-3 sentences).
- "methodology": Proposed approach and techniques (3-5 sentences).
- "expected_contributions": What new knowledge or tools will be produced (2-3 sentences).
- "evaluation_plan": How success will be measured (2-3 sentences).

Papers:
{context}
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert academic research advisor who writes structured, "
                        "realistic research proposals. Always respond with a single valid JSON "
                        "object only — no markdown, no prose, no code fences."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
    except Exception as e:
        print(f"Token limit error, retrying smaller prompt: {e}")
        prompt = prompt[:2000]
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are a research advisor. JSON only.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )

    raw = completion.choices[0].message.content
    return _parse_json(raw)
