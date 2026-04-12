from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.rag import answer_question
from app.security import get_current_user   # 🔐 added

router = APIRouter(prefix="/api", tags=["RAG"])

class QuestionRequest(BaseModel):
    question: str


@router.post("/ask")
async def ask_question(
    payload: QuestionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: str = Depends(get_current_user)  # 🔐 added
):
    return await answer_question(db, payload.question)
