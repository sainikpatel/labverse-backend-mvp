from groq import Groq
from sqlalchemy import text
from app.config import settings
from app.services.embedding import embed_text
from app.services.context_builder import build_llm_context

client = Groq(api_key=settings.GROQ_API_KEY)


async def ask_llm_with_context(question: str, context: str) -> str:
    prompt = f"""
You are a scientific research assistant.

Use ONLY the context below to answer.

Context:
{context}

Question:
{question}

Give a concise, factual answer. Cite paper titles when relevant.
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a precise scientific assistant."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
    except Exception as e:
        print(f"Token limit error, retrying smaller prompt: {e}")
        prompt = prompt[:2000]
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a precise scientific assistant."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )

    return completion.choices[0].message.content


async def answer_question(db, question: str, user_id: int, project_id: int):
    # 1. Embed query
    q_embedding = embed_text(question)
    q_embedding_str = "[" + ",".join(map(str, q_embedding)) + "]"

    # 2. Retrieve top chunks scoped to user + project
    result = await db.execute(text("""
        SELECT c.chunk_text, c.chunk_index, p.title
        FROM paper_chunks c
        JOIN papers p ON p.id = c.paper_id
        WHERE p.user_id = :user_id
          AND p.project_id = :project_id
        ORDER BY c.embedding <-> :qvec
        LIMIT 5
    """), {
        "qvec": q_embedding_str,
        "user_id": user_id,
        "project_id": project_id,
    })

    rows = result.fetchall()

    if not rows:
        return {"answer": "No relevant context found.", "sources": []}

    context = await build_llm_context(rows)

    # 3. Ask LLM
    answer = await ask_llm_with_context(question, context)

    return {
        "answer": answer,
        "sources": [
            {"title": r.title, "chunk_index": r.chunk_index}
            for r in rows
        ]
    }

