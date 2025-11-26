# memory/semantic_memory.py
"""
Simple semantic memory wrapper that stores text + optional embedding.
If embeddings are available it stores vectors; otherwise stores plain text.
"""

from services.vector_store import SimpleMemoryIndex
from services.embedding_service import EmbeddingService

class SemanticMemory:
    def __init__(self):
        self.index = SimpleMemoryIndex()
        self.emb = EmbeddingService()

    def add(self, doc_id: str, text: str):
        self.index.add(doc_id, text)

    def query(self, text: str, topk: int = 5):
        return self.index.query(text, topk=topk)
