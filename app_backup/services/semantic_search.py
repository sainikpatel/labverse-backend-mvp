from sqlalchemy import text
from app.services.embedding import embed_text

async def semantic_vector_search(db, query: str, user_id: int):
    qvec = embed_text(query)
    qvec_str = "[" + ",".join(map(str, qvec)) + "]"

    result = await db.execute(text("""
        SELECT p.id, p.title
        FROM paper_chunks c
        JOIN papers p ON p.id = c.paper_id
        WHERE p.user_id = :uid
        ORDER BY c.embedding <-> :qvec
        LIMIT 5
    """), {"qvec": qvec_str, "uid": user_id})

    return result.fetchall()
