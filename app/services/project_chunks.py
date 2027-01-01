from sqlalchemy import text

# Small projects get several chunks per paper, up to this many in total.
MIN_CHUNKS = 8
# Larger projects get one chunk per paper, up to this many papers (oldest first).
MAX_PAPERS = 20


async def fetch_project_chunks(db, project_id: int, user_id: int):
    """
    Return chunks shared fairly between the papers of a project: the first
    chunk of every paper, then the second chunk of every paper, and so on.

    A plain LIMIT would return the chunks of one or two papers only, because
    a single paper often has more chunks than the limit.
    """
    result = await db.execute(text("""
        WITH ranked AS (
            SELECT c.chunk_text,
                   p.title,
                   p.id AS paper_id,
                   ROW_NUMBER() OVER (PARTITION BY p.id ORDER BY c.chunk_index) AS part
            FROM paper_chunks c
            JOIN papers p ON p.id = c.paper_id
            WHERE p.project_id = :project_id
              AND p.user_id = :user_id
        )
        SELECT chunk_text, title
        FROM ranked
        ORDER BY part, paper_id
        LIMIT GREATEST(
            :min_chunks,
            LEAST(:max_papers, (SELECT COUNT(*) FROM ranked WHERE part = 1))
        )
    """), {
        "project_id": project_id,
        "user_id": user_id,
        "min_chunks": MIN_CHUNKS,
        "max_papers": MAX_PAPERS,
    })

    return result.fetchall()
