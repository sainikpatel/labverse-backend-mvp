from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.semantic_search import semantic_vector_search
from app.security import get_current_user

router = APIRouter(prefix="/api")

@router.get("/semantic-search")
async def search(
    query: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return await semantic_vector_search(db, query, current_user["id"])
