from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
import os
import uuid
import pdfplumber

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.config import settings
from app.database import get_db
from app.models import Paper, ExtractedData, PaperChunk, Project, User
from app.services.llm_extractor import extract_structured_from_text
from app.services.embedding import embed_text
from app.services.chunker import chunk_text
from app.security import get_current_user

router = APIRouter(prefix="/api")

UPLOAD_DIR = settings.UPLOAD_DIR


@router.post("/upload_pdf")
async def upload_pdf(
    file: UploadFile = File(...),
    project_id: int = Form(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    # ── Validate project ownership ──────────────────────────────────────────
    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
    )
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    unique_name = f"{uuid.uuid4()}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)

    with open(file_path, "wb") as f:
        f.write(await file.read())

    try:
        with pdfplumber.open(file_path) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    except Exception:
        raise HTTPException(status_code=500, detail="PDF read error")

    extracted = await extract_structured_from_text(text)

    paper = Paper(
        title=extracted.get("title"),
        raw_text=text,
        user_id=current_user.id,
        project_id=project_id,       
    )
    db.add(paper)
    await db.flush()

    chunks = chunk_text(text)
    for i, chunk in enumerate(chunks):
        emb = embed_text(chunk)
        db.add(PaperChunk(
            paper_id=paper.id,
            chunk_index=i,
            chunk_text=chunk,
            embedding=emb
        ))

    db.add(ExtractedData(
        paper_id=paper.id,
        json_data=extracted
    ))

    await db.commit()

    return {"paper_id": paper.id, "project_id": project_id, "status": "stored"}
