from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database import get_db
from app.models import Project, User
from app.services.semantic_search import semantic_vector_search
from app.security import get_current_user

router = APIRouter(prefix="/api")


@router.get("/semantic-search")
async def search(
    query: str,
    project_id: int = Query(..., description="Project to search within"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # ── Validate project ownership ──────────────────────────────────────────
    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    return await semantic_vector_search(
        db,
        query,
        user_id=current_user.id,
        project_id=project_id,
    )
