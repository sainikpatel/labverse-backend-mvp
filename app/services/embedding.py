from sentence_transformers import SentenceTransformer

# Load once at startup (fast + memory efficient)
_model = SentenceTransformer("all-MiniLM-L6-v2")

EMBEDDING_DIM = 384  # matches pgvector Vector(384)

def embed_text(text: str) -> list[float]:
    """
    Convert text into a 384-dim vector for semantic search.
    """
    vector = _model.encode(text, normalize_embeddings=True)
    return vector.tolist()
