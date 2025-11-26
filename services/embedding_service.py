# services/embedding_service.py
"""
Wrapper to produce embeddings. Uses sentence-transformers if available.
"""

try:
    from sentence_transformers import SentenceTransformer
except Exception:
    SentenceTransformer = None

class EmbeddingService:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        if SentenceTransformer:
            self.model = SentenceTransformer(model_name)
        else:
            self.model = None

    def embed(self, texts):
        if self.model:
            return self.model.encode(texts, show_progress_bar=False)
        # fallback: simple char-level fallback vector (not useful for production)
        return [[float(len(t))] for t in texts]
