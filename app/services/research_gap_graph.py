import json
import re
from sqlalchemy import text
from groq import Groq
from app.config import settings
from app.services.context_builder import build_llm_context

client = Groq(api_key=settings.GROQ_API_KEY)

_EXPECTED_KEYS = ["themes", "methods", "topic_intersections", "research_gaps", "suggested_projects"]
_EMPTY = {k: [] for k in _EXPECTED_KEYS}


def _parse_json(raw: str) -> dict:
    """Strip markdown fences and parse JSON; fall back to empty lists."""
    cleaned = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
    try:
        data = json.loads(cleaned)
        for key in _EXPECTED_KEYS:
            if key not in data or not isinstance(data[key], list):
                data[key] = []
        return data
    except (json.JSONDecodeError, ValueError):
        return {"raw": raw, **_EMPTY}


async def discover_research_gaps(db, project_id: int, user_id: int) -> dict:
    """
    Fetch paper chunks for the project and use an LLM to discover
    underexplored intersections and potential research directions.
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
        return {"message": "No papers found in this project. Upload papers first.", **_EMPTY}

    context = await build_llm_context(rows)

    prompt = f"""You are an expert research strategist.

Analyze the provided research papers and identify:

1. Main research themes
2. Methods used across papers
3. Topic intersections
4. Underexplored combinations
5. Potential research gaps
6. Suggested research directions

Return ONLY a valid JSON object with no markdown, no prose, and no extra text:

{{
  "themes": ["..."],
  "methods": ["..."],
  "topic_intersections": ["..."],
  "research_gaps": ["..."],
  "suggested_projects": ["..."]
}}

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
                        "You are an expert research strategist who identifies knowledge gaps "
                        "and emerging research directions. Always respond with a single valid "
                        "JSON object only — no markdown, no prose, no code fences."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.15,
        )
    except Exception as e:
        print(f"Token limit error, retrying smaller prompt: {e}")
        prompt = prompt[:2000]
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are a research strategist. JSON only.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.15,
        )

    raw = completion.choices[0].message.content
    return _parse_json(raw)
