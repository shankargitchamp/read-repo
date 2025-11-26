# services/vector_store.py
"""
Optional vector store wrapper (FAISS or simple in-memory) for semantic retrieval.
If sentence-transformers + faiss are installed, you can enable the heavier path.
"""

import os
from typing import List

try:
    from sentence_transformers import SentenceTransformer
    import faiss
    TF_AVAILABLE = True
except Exception:
    TF_AVAILABLE = False

class SimpleMemoryIndex:
    def __init__(self):
        self.docs = []
        self.ids = []

    def add(self, doc_id: str, text: str):
        self.ids.append(doc_id)
        self.docs.append(text)

    def query(self, text: str, topk: int = 5):
        # naive substring scoring
        scored = []
        for i, d in enumerate(self.docs):
            score = d.count(text.split()[0]) if text.split() else 0
            scored.append((self.ids[i], score, d))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:topk]
