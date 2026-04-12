from sqlalchemy import text
from groq import Groq
from app.config import settings
from app.services.context_builder import build_llm_context

client = Groq(api_key=settings.GROQ_API_KEY)


async def generate_literature_review(db, project_id: int, user_id: int) -> dict:
    """
    Fetch paper chunks scoped to (user_id, project_id) and ask the LLM
    to produce a structured five-section literature review.
    """

    result = await db.execute(text("""
        SELECT c.chunk_text, p.title
        FROM paper_chunks c
        JOIN papers p ON p.id = c.paper_id
        WHERE p.user_id   = :user_id
          AND p.project_id = :project_id
        LIMIT 12
    """), {
        "user_id":    user_id,
        "project_id": project_id,
    })

    rows = result.fetchall()

    if not rows:
        return {"review": "No papers found in this project. Upload papers first."}

    context = await build_llm_context(rows)

    prompt = f"""You are an academic research assistant.

Using the provided research papers, generate a comprehensive literature review with the following clearly labelled sections:

1. Background
2. Related Work
3. Methodologies
4. Research Gap
5. Future Research Directions

Be concise but thorough. Use an academic tone. Each section should be 2-4 sentences minimum.

Papers:
{context}
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert academic writer who synthesises scientific literature "
                        "into well-structured literature reviews."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
        )
    except Exception as e:
        print(f"Token limit error, retrying smaller prompt: {e}")
        prompt = prompt[:2000]
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert academic writer.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
        )

    review_text = completion.choices[0].message.content
    return {"review": review_text}
