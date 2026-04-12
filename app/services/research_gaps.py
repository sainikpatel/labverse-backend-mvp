import json
import re
from sqlalchemy import text
from groq import Groq
from app.config import settings
from app.services.context_builder import build_llm_context

client = Groq(api_key=settings.GROQ_API_KEY)

# Keys expected in the structured response
_EXPECTED_KEYS = ["research_gaps"]

_EMPTY_STRUCTURED = {"research_gaps": []}


def _parse_structured(raw: str) -> dict:
    """
    Try to extract a JSON object from the LLM response.
    Applies fallbacks for missing fields in each gap.
    """
    cleaned = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()

    try:
        data = json.loads(cleaned)
        gaps = data.get("research_gaps", [])
        if not isinstance(gaps, list):
            gaps = []
            
        for gap in gaps:
            if not isinstance(gap, dict):
                continue
            gap["gap_title"] = gap.get("gap_title") or gap.get("title") or "Unknown Gap"
            gap["description"] = gap.get("description") or "Further investigation needed."
            gap["research_direction"] = gap.get("research_direction") or "Further experimental investigation required."
            gap["research_question"] = gap.get("research_question") or "What additional research could address this gap?"
            
        return {"research_gaps": gaps}
    except (json.JSONDecodeError, ValueError):
        return _EMPTY_STRUCTURED


async def generate_research_gaps(db, project_id: int, user_id: int):

    # Fetch chunks from all papers in the project
    result = await db.execute(text("""
        SELECT c.chunk_text, p.title
        FROM paper_chunks c
        JOIN papers p ON p.id = c.paper_id
        WHERE p.user_id = :user_id
        AND p.project_id = :project_id
        LIMIT 12
    """), {
        "user_id": user_id,
        "project_id": project_id,
    })

    rows = result.fetchall()

    if not rows:
        return {"analysis": "No papers available for analysis.", **_EMPTY_STRUCTURED}

    context = await build_llm_context(rows)

    prompt = f"""You are an expert research analyst.

Based on the research excerpts below identify 4 real research gaps in the literature.

A research gap is:
- an unanswered scientific question
- missing experimental evidence
- underexplored research direction

For each gap return:

1. gap_title (short title)
2. description (2–3 sentences explaining the gap)
3. research_direction (how future studies can address it)
4. research_question (a specific scientific question)

Return ONLY valid JSON.

Example format:

{{
 "research_gaps":[
  {{
   "gap_title":"Limited longitudinal studies on melanoma recurrence",
   "description":"Most current studies focus on short-term treatment outcomes. Long-term recurrence patterns remain poorly understood.",
   "research_direction":"Conduct multi-year cohort studies tracking melanoma patients after treatment.",
   "research_question":"How does melanoma recurrence vary across long-term treatment strategies?"
  }}
 ]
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
                        "You are an expert research analyst. "
                        "Always respond with a single valid JSON object only. "
                        "No markdown, no prose, no code fences."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
        )
    except Exception as e:
        # Safe fallback for 413 limit
        print(f"Token limit error, retrying smaller prompt: {e}")
        prompt = prompt[:2000]
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert research analyst. JSON only.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
        )

    raw = completion.choices[0].message.content
    return _parse_structured(raw)