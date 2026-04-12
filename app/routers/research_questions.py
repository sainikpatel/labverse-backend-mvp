from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select
import json
import re

from groq import Groq
from app.config import settings
from app.database import get_db
from app.models import Project, User
from app.security import get_current_user
from app.services.context_builder import build_llm_context

router = APIRouter(prefix="/api/projects", tags=["Research Questions"])
client = Groq(api_key=settings.GROQ_API_KEY)


def _parse_json(raw: str) -> dict:
    cleaned = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
    try:
        data = json.loads(cleaned)
        if "questions" not in data or not isinstance(data["questions"], list):
            data["questions"] = []
        return data
    except (json.JSONDecodeError, ValueError):
        return {"questions": []}


@router.get("/{project_id}/suggested-questions")
async def generate_suggested_questions(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == current_user.id
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Fetch paper chunks
    result = await db.execute(text("""
        SELECT c.chunk_text, p.title
        FROM paper_chunks c
        JOIN papers p ON p.id = c.paper_id
        WHERE p.project_id = :project_id
          AND p.user_id    = :user_id
        LIMIT 10
    """), {"project_id": project_id, "user_id": current_user.id})

    rows = result.fetchall()

    if not rows:
        return {"questions": []}

    context = await build_llm_context(rows)

    prompt = f"""You are a scientific research assistant.

Based on the research paper excerpts below, generate 5 short research questions a scientist might explore next.

Return only a JSON list.

Example:

{{
 "questions": [
  "How can mRNA vaccines improve cross-variant immunity?",
  "What factors influence long-term vaccine efficacy?"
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
                    "content": "You are a scientific research assistant. JSON only."
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
        )
    except Exception as e:
        print(f"Token limit error, retrying smaller prompt: {e}")
        prompt = prompt[:2000]
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are a scientific research assistant. JSON only."
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
        )

    raw = completion.choices[0].message.content
    return _parse_json(raw)
