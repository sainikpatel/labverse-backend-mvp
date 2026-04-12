from sqlalchemy import text
from app.services.embedding import embed_text


async def semantic_vector_search(
    db,
    query: str,
    user_id: int,
    project_id: int,
    limit: int = 5,
):
    # 1. Embed query
    q_embedding = embed_text(query)
    q_embedding_str = "[" + ",".join(map(str, q_embedding)) + "]"

    # 2. Search nearest chunks scoped to user + project
    result = await db.execute(text("""
        SELECT c.id, c.chunk_text, c.chunk_index, p.title
        FROM paper_chunks c
        JOIN papers p ON p.id = c.paper_id
        WHERE p.user_id = :user_id
          AND p.project_id = :project_id
        ORDER BY c.embedding <-> :qvec
        LIMIT :limit
    """), {
        "qvec": q_embedding_str,
        "user_id": user_id,
        "project_id": project_id,
        "limit": limit,
    })

    rows = result.fetchall()

    return [
        {
            "chunk_id": r.id,
            "title": r.title,
            "chunk_index": r.chunk_index,
            "text": r.chunk_text[:500]
        }
        for r in rows
    ]

