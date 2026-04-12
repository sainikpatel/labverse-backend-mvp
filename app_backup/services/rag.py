from groq import Groq
from sqlalchemy import text

from app.config import settings
from app.services.embedding import embed_text
from app.services.llm_extractor import ask_llm_with_context

client = Groq(api_key=settings.GROQ_API_KEY)


async def answer_question(db, question: str):
    q_embedding = embed_text(question)
    q_embedding_str = "[" + ",".join(map(str, q_embedding)) + "]"

    result = await db.execute(text("""
        SELECT c.chunk_text, c.chunk_index, p.title
        FROM paper_chunks c
        JOIN papers p ON p.id = c.paper_id
        ORDER BY c.embedding <-> :qvec
        LIMIT 5
    """), {"qvec": q_embedding_str})


    rows = result.fetchall()

    if not rows:
        return {"answer": "No relevant context found.", "sources": []}

    context = "\n\n".join([r.chunk_text for r in rows])

    answer = await ask_llm_with_context(question, context)

    return {
        "answer": answer,
        "sources": [
            {"title": r.title, "chunk_index": r.chunk_index}
            for r in rows
        ]
    }
