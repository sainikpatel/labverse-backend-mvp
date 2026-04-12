from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database import get_db
from app.models import Paper, Project, User
from app.security import get_current_user

router = APIRouter(prefix="/api")


@router.get("/papers")
async def list_papers(
    project_id: int = Query(..., description="Project to list papers from"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # ── Validate project ownership ──────────────────────────────────────────
    proj_result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
    )
    if not proj_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    stmt = select(Paper).where(
        Paper.user_id == current_user.id,
        Paper.project_id == project_id,
    )
    result = await db.execute(stmt)
    return result.scalars().all()

@router.delete("/papers/{paper_id}")
async def delete_paper(
    paper_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Paper).where(
            Paper.id == paper_id,
            Paper.user_id == current_user.id
        )
    )

    paper = result.scalar_one_or_none()

    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    await db.delete(paper)
    await db.commit()

    return {"message": "Paper deleted successfully"}