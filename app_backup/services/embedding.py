from sentence_transformers import SentenceTransformer   

#load once and reuse
model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_text(text: str ) -> list[float]:
    """
    Converts text into a 384-deminsional vector embedding
    """
    embedding = model.encode(text)
    return embedding.tolist()