import json
import re
from sqlalchemy import text
from groq import Groq
from app.config import settings
from app.services.context_builder import build_llm_context

client = Groq(api_key=settings.GROQ_API_KEY)

# Keys expected in the structured response
_EXPECTED_KEYS = [
    "themes",
    "research_gaps",
    "methodological_limitations",
    "future_directions",
    "project_ideas",
]

_EMPTY_STRUCTURED = {k: [] for k in _EXPECTED_KEYS}

def _parse_structured(raw: str) -> dict:
    """
    Try to extract a JSON object from the LLM response.
    Falls back to a plain-text 'analysis' key if parsing fails.
    """
    cleaned = raw.strip()
    
    # Strip markdown code fences if present
    cleaned = re.sub(r"```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```", "", cleaned)
    
    # Extract the outermost JSON object
    start = cleaned.find('{')
    end = cleaned.rfind('}')
    
    if start != -1 and end != -1:
        cleaned = cleaned[start:end+1]
        
    try:
        data = json.loads(cleaned)
        # Ensure all expected keys exist (fill missing with empty lists)
        for key in _EXPECTED_KEYS:
            if key not in data or not isinstance(data[key], list):
                data[key] = []
            else:
                # Force arrays to contain strings to prevent React crash if object
                data[key] = [
                    v.get("gap_title", str(v)) if isinstance(v, dict) else str(v) 
                    for v in data[key]
                ]
        return data
    except (json.JSONDecodeError, ValueError):
        # Fallback: surface as plain text
        return {"analysis": raw, **_EMPTY_STRUCTURED}

async def generate_insights(db, project_id: int, user_id: int):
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

    prompt = f"""You are an expert scientific research analyst.

Analyze the following research paper excerpts and return ONLY a valid JSON object — no markdown, no explanation, no extra text.

The JSON must have exactly these keys with array values (all items must be strings):
{{
  "themes": ["..."],
  "research_gaps": ["..."],
  "methodological_limitations": ["..."],
  "future_directions": ["..."],
  "project_ideas": ["..."]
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
                        "You are a scientific literature analyst. "
                        "Always respond with a single valid JSON object only. "
                        "No markdown, no prose, no code fences."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
        )
    except Exception as e:
        print(f"Token limit error, retrying smaller prompt: {e}")
        prompt = prompt[:2000]
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are a scientific literature analyst. JSON only.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
        )

    raw = completion.choices[0].message.content
    return _parse_structured(raw)
