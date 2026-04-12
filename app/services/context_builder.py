async def build_llm_context(rows, max_chars=6000):
    """
    Safely construct context from paper chunks.
    Rules:
    - Limit number of chunks to max 8
    - Truncate each chunk to max 700 characters
    - Always include paper title
    - Stop once context reaches max_chars
    - Return combined context string
    """
    context_parts = []
    current_size = 0

    # Ensure we only process at most 8 chunks
    for r in rows[:8]:
        # Handle dict or object attributes
        chunk_text = getattr(r, 'chunk_text', '') if not isinstance(r, dict) else r.get('chunk_text', '')
        title = getattr(r, 'title', 'Unknown Paper') if not isinstance(r, dict) else r.get('title', 'Unknown Paper')
        
        chunk = chunk_text[:700]
        section = f"Paper: {title}\n{chunk}\n"

        if current_size + len(section) > max_chars:
            break

        context_parts.append(section)
        current_size += len(section)

    return "\n".join(context_parts)
