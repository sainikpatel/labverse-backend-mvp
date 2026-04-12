from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Project, User
from app.security import get_current_user
from app.services.literature_review import generate_literature_review

router = APIRouter(prefix="/api/projects", tags=["Literature Review"])


@router.get("/{project_id}/literature-review")
async def get_literature_review(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate an AI literature review from all papers in the given project.
    Returns: { "review": "<structured text>" }
    """

    # Verify the project exists and belongs to the current user
    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return await generate_literature_review(
        db=db,
        project_id=project_id,
        user_id=current_user.id,
    )
