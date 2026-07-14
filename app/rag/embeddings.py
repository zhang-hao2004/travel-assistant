"""Embedding model wrapper using sentence-transformers."""
import os
from typing import List


class BGEEmbedding:
    """BGE embedding model wrapper."""

    def __init__(self, model_name: str = "BAAI/bge-small-zh"):
        self.model_name = model_name
        self._model = None
        self._dim = 512

    def _load_model(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(self.model_name)
                self._dim = self._model.get_sentence_embedding_dimension()
            except Exception:
                # Fallback: use simple hash-based embedding for demo
                self._model = "fallback"
        return self._model

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        model = self._load_model()
        if model == "fallback":
            import hashlib
            return [
                [float(int(hashlib.md5(t.encode()).hexdigest(), 16) % 10000) / 10000.0
                 for _ in range(self._dim)]
                for t in texts
            ]
        return model.encode(texts, normalize_embeddings=True).tolist()

    def embed_query(self, text: str) -> List[float]:
        return self.embed_documents([text])[0]
