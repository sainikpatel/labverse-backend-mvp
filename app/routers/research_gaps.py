from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Project, User
from app.security import get_current_user
from app.services.research_gaps import generate_research_gaps

router = APIRouter(prefix="/api/projects", tags=["Research Gaps"])


@router.get("/{project_id}/research-gaps")
async def get_research_gaps(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Discover underexplored research directions from papers in the project.

    Returns:
    {
        "themes": [...],
        "methods": [...],
        "topic_intersections": [...],
        "research_gaps": [...],
        "suggested_projects": [...]
    }
    """

    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    analysis = await generate_research_gaps(
        db=db,
        project_id=project_id,
        user_id=current_user.id,
    )

    return {
        "research_gaps": analysis.get("research_gaps", [])
    }
