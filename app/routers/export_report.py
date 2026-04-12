from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Project, User
from app.security import get_current_user
from app.services.report_generator import generate_research_report
import os

router = APIRouter(prefix="/api/projects", tags=["Export Report"])


@router.get("/{project_id}/export-report")
async def export_project_report(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate and download a comprehensive Research Report PDF for the project.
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

    # Generate the PDF
    pdf_path = await generate_research_report(
        db=db,
        project_id=project_id,
        user_id=current_user.id,
    )

    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=500, detail="Failed to generate PDF report.")

    filename = f"LabVerse_Research_Report_{project_id}.pdf"
    
    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=filename,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
