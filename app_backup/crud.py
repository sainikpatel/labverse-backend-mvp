from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Optional

from app import models
from app.models import Paper
from app.services.embedding import embed_text

async def semantic_search(
        db: AsyncSession ,
        query:str,
        limit: int = 5
):
    query_vector = embed_text(query)

    stmt = (
        select(Paper)
        .order_by(Paper.embedding.cosine_distance(query_vector))
        .limit(limit)
    )

    result =await db.execute(stmt)
    return result.scalars().all()


async def create_paper(
    db,
    title: str,
    authors: Optional[str],
    year: Optional[int],
    raw_text: str,
    uploaded_by: Optional[str] = None,
):

    # Generate semantic embedding (384-dim vector)
    vector = embed_text(raw_text)

    paper = models.Paper(
        title=title,
        authors=authors,
        year=year,
        raw_text=raw_text,
        embedding=vector,          # stored in pgvector column
        uploaded_by=uploaded_by,
    )

    db.add(paper)
    await db.flush()   # get paper.id without commit
    return paper


async def create_extracted(
    db: AsyncSession,
    paper_id: int,
    payload: dict,
):
    extraction = models.ExtractedData(
        paper_id=paper_id,
        hypothesis=payload.get("hypothesis"),
        method_technique=payload.get("method_technique"),
        method_model=payload.get("method_model"),
        sample_size=payload.get("sample_size"),
        finding=payload.get("findings"),
        conclusion=payload.get("conclusion"),
        json_data=payload,
    )

    db.add(extraction)
    await db.flush()
    return extraction

async def get_papers(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 50,
):
    stmt = (
        select(models.Paper)
        .options(selectinload(models.Paper.extractions))
        .offset(skip)
        .limit(limit)
    )

    result = await db.execute(stmt)
    return result.scalars().all()

async def get_paper_by_id(
    db: AsyncSession,
    paper_id: int,
):
    stmt = (
        select(models.Paper)
        .where(models.Paper.id == paper_id)
        .options(selectinload(models.Paper.extractions))
    )

    result = await db.execute(stmt)
    return result.scalar_one_or_none()
