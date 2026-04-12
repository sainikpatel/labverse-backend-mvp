from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Paper
from app.security import get_current_user

router = APIRouter(prefix="/api")

@router.get("/papers")
async def list_papers(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    stmt = select(Paper).where(Paper.user_id == current_user["id"])
    result = await db.execute(stmt)
    return result.scalars().all()
