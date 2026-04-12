from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database import get_db
from app.models import Project, User
from app.services.rag import answer_question
from app.security import get_current_user

router = APIRouter(prefix="/api", tags=["RAG"])


class QuestionRequest(BaseModel):
    question: str
    project_id: int


@router.post("/ask")
async def ask(
    payload: QuestionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # ── Validate project ownership ──────────────────────────────────────────
    result = await db.execute(
        select(Project).where(
            Project.id == payload.project_id,
            Project.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    return await answer_question(
        db,
        payload.question,
        user_id=current_user.id,
        project_id=payload.project_id,
    )
