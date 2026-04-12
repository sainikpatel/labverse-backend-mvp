from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Project, User
from app.security import get_current_user
from app.services.research_proposal import generate_research_proposal

router = APIRouter(prefix="/api/projects", tags=["Research Proposal"])


@router.get("/{project_id}/research-proposal")
async def get_research_proposal(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate a structured AI research proposal from papers in the project.

    Returns:
    {
        "title": "...",
        "background": "...",
        "research_problem": "...",
        "methodology": "...",
        "expected_contributions": "...",
        "evaluation_plan": "..."
    }
    """

    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return await generate_research_proposal(
        db=db,
        project_id=project_id,
        user_id=current_user.id,
    )
