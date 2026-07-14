"""ChromaDB vector store wrapper."""
import os
from typing import List, Dict, Optional
import chromadb

from .embeddings import BGEEmbedding


class ChromaVectorStore:
    """ChromaDB vector store for travel documents."""

    def __init__(self, persist_dir: str = "./chroma_data", collection_name: str = "travel"):
        self.persist_dir = persist_dir
        self.collection_name = collection_name
        self.embedding = BGEEmbedding()
        self._client = None
        self._collection = None

    def _get_client(self):
        if self._client is None:
            os.makedirs(self.persist_dir, exist_ok=True)
            self._client = chromadb.PersistentClient(
                path=self.persist_dir,
                settings=chromadb.config.Settings(anonymized_telemetry=False),
            )
        return self._client

    def _get_collection(self):
        if self._collection is None:
            client = self._get_client()
            self._collection = client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def add_documents(self, texts: List[str], metadatas: Optional[List[dict]] = None, ids: Optional[List[str]] = None):
        collection = self._get_collection()
        embeddings = self.embedding.embed_documents(texts)
        if ids is None:
            import uuid
            ids = [str(uuid.uuid4()) for _ in texts]
        # ChromaDB rejects empty dict metadata; replace with None if all empty
        if metadatas is not None and all(len(m) == 0 for m in metadatas):
            metadatas = None
        kwargs = {"documents": texts, "embeddings": embeddings, "ids": ids}
        if metadatas is not None:
            kwargs["metadatas"] = metadatas
        collection.add(**kwargs)
        return ids

    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        collection = self._get_collection()
        embedding = self.embedding.embed_query(query)
        results = collection.query(
            query_embeddings=[embedding],
            n_results=top_k,
        )
        hits = []
        for i in range(len(results["ids"][0])):
            hits.append({
                "id": results["ids"][0][i],
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                "distance": results["distances"][0][i] if results["distances"] else 0,
            })
        return hits
