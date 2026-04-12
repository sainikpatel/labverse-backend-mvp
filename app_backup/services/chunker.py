from transformers import AutoTokenizer

# Tokenizer compatible with your embedding model
tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")

def chunk_text(text: str, chunk_size: int = 600, overlap: int = 100):
    """
    Split text into overlapping token chunks.
    Returns list of chunk strings.
    """
    tokens = tokenizer.encode(text)
    chunks = []

    start = 0
    chunk_index = 0

    while start < len(tokens):
        end = start + chunk_size
        chunk_tokens = tokens[start:end]
        chunk = tokenizer.decode(chunk_tokens, skip_special_tokens=True)

        chunks.append({
            "index": chunk_index,
            "text": chunk
        })

        chunk_index += 1
        start += chunk_size - overlap

    return chunks
