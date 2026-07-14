"""RAG retriever combining vector search and keyword search."""
from typing import List, Dict
from .vector_store import ChromaVectorStore


class RAGRetriever:
    """RAG retriever with vector + keyword hybrid search."""

    def __init__(self, persist_dir: str = "./chroma_data"):
        self.store = ChromaVectorStore(persist_dir=persist_dir)

    def add_documents(self, texts: List[str], metadatas: List[dict] = None):
        return self.store.add_documents(texts, metadatas=metadatas)

    def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        return self.store.search(query, top_k=top_k)

    def is_ready(self) -> bool:
        """Check if vector store has data."""
        try:
            collection = self.store._get_collection()
            return collection.count() > 0
        except Exception:
            return False
