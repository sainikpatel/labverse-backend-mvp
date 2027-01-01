MAX_SECTIONS = 20
MAX_CHUNK_CHARS = 700
MAX_TITLE_CHARS = 150


async def build_llm_context(rows, max_chars=6000):
    """
    Safely construct context from paper chunks.
    Rules:
    - Limit number of chunks to max 20
    - Truncate each chunk to max 700 characters, or less when there are many
      chunks, so that every chunk fits
    - Always include paper title (max 150 characters)
    - Keep the whole context within max_chars
    - Return combined context string
    """
    rows = rows[:MAX_SECTIONS]
    if not rows:
        return ""

    section_chars = max_chars // len(rows)
    context_parts = []

    for r in rows:
        # Handle dict or object attributes
        chunk_text = getattr(r, 'chunk_text', '') if not isinstance(r, dict) else r.get('chunk_text', '')
        title = getattr(r, 'title', 'Unknown Paper') if not isinstance(r, dict) else r.get('title', 'Unknown Paper')

        header = f"Paper: {(title or 'Unknown Paper')[:MAX_TITLE_CHARS]}\n"
        chunk = chunk_text[:min(MAX_CHUNK_CHARS, section_chars - len(header) - 2)]
        context_parts.append(f"{header}{chunk}\n")

    return "\n".join(context_parts)
