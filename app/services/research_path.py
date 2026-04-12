import json
import re
from sqlalchemy import text
from groq import Groq
from app.config import settings
from app.services.context_builder import build_llm_context

client = Groq(api_key=settings.GROQ_API_KEY)

_EXPECTED_KEYS = ["themes", "research_gaps", "research_questions", "experiments", "proposal_summary"]
_EMPTY = {k: [] if k != "proposal_summary" else "" for k in _EXPECTED_KEYS}


def _parse_json(raw: str) -> dict:
    cleaned = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
    try:
        data = json.loads(cleaned)
        for key in _EXPECTED_KEYS:
            if key not in data:
                data[key] = [] if key != "proposal_summary" else ""
        return data
    except (json.JSONDecodeError, ValueError):
        return {"raw": raw, **_EMPTY}


async def generate_research_path(db, project_id: int, user_id: int) -> dict:
    """
    Fetch paper chunks and use LLM to generate a structured 5-part research roadmap.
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

From the following research paper excerpts generate:
1. Major research themes
2. Key research gaps
3. Suggested research questions
4. Possible experimental approaches
5. Structured research proposal idea

Return ONLY a valid JSON object with no markdown, no prose, and no extra text:

{{
 "themes": ["..."],
 "research_gaps": ["..."],
 "research_questions": ["..."],
 "experiments": ["..."],
 "proposal_summary": "..."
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
                        "You are an expert research strategist. "
                        "Always respond with a single valid JSON object only — no markdown, no prose, no code fences."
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
                    "content": "You are a research strategist. JSON only.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )

    raw = completion.choices[0].message.content
    return _parse_json(raw)
