"""TDD-style tests for RAG module."""
import os
import shutil
import tempfile
import pytest

from app.rag.embeddings import BGEEmbedding
from app.rag.vector_store import ChromaVectorStore
from app.rag.retriever import RAGRetriever


# ===== Round 1: Embeddings =====
class TestEmbeddings:
    def test_embed_documents_returns_list(self):
        emb = BGEEmbedding()
        texts = ["杭州西湖", "成都火锅"]
        result = emb.embed_documents(texts)
        assert isinstance(result, list)
        assert len(result) == 2
        assert isinstance(result[0], list)
        assert len(result[0]) > 0

    def test_embed_query_returns_list(self):
        emb = BGEEmbedding()
        result = emb.embed_query("旅游攻略")
        assert isinstance(result, list)
        assert len(result) > 0

    def test_embedding_consistency(self):
        """相同文本应产生相同向量（fallback模式下）"""
        emb = BGEEmbedding()
        v1 = emb.embed_query("相同文本")
        v2 = emb.embed_query("相同文本")
        assert v1 == v2

    def test_different_texts_different_vectors(self):
        emb = BGEEmbedding()
        v1 = emb.embed_query("杭州")
        v2 = emb.embed_query("成都")
        assert v1 != v2


# ===== Round 2: Vector Store =====
class TestVectorStore:
    @pytest.fixture
    def temp_store(self):
        tmpdir = tempfile.mkdtemp()
        store = ChromaVectorStore(persist_dir=tmpdir, collection_name="test")
        yield store
        # teardown: release handle then remove dir
        store._client = None
        store._collection = None
        shutil.rmtree(tmpdir, ignore_errors=True)

    def test_add_documents(self, temp_store):
        ids = temp_store.add_documents(
            texts=["西湖美景", "灵隐寺游记"],
            metadatas=[{"city": "杭州"}, {"city": "杭州"}],
        )
        assert len(ids) == 2
        assert all(isinstance(i, str) for i in ids)

    def test_search_returns_results(self, temp_store):
        temp_store.add_documents(
            texts=["西湖美景", "灵隐寺游记", "成都火锅推荐"],
            metadatas=[{"city": "杭州"}, {"city": "杭州"}, {"city": "成都"}],
        )
        results = temp_store.search("杭州景点", top_k=2)
        assert len(results) == 2
        assert "content" in results[0]
        assert "metadata" in results[0]
        assert "distance" in results[0]

    def test_search_relevance(self, temp_store):
        """搜索'杭州'应优先返回杭州相关文档"""
        temp_store.add_documents(
            texts=["西湖美景", "灵隐寺游记", "成都火锅推荐"],
            metadatas=[{"city": "杭州"}, {"city": "杭州"}, {"city": "成都"}],
        )
        results = temp_store.search("杭州", top_k=2)
        cities = [r["metadata"].get("city", "") for r in results]
        assert "杭州" in cities

    def test_empty_search(self, temp_store):
        results = temp_store.search(" anything ", top_k=5)
        assert results == []


# ===== Round 3: RAG Retriever =====
class TestRAGRetriever:
    @pytest.fixture
    def temp_retriever(self):
        tmpdir = tempfile.mkdtemp()
        retriever = RAGRetriever(persist_dir=tmpdir)
        yield retriever
        # teardown
        retriever.store._client = None
        retriever.store._collection = None
        shutil.rmtree(tmpdir, ignore_errors=True)

    def test_retrieve_with_data(self, temp_retriever):
        temp_retriever.add_documents(
            texts=["西湖十景包括断桥残雪", "雷峰塔夜景很美"],
            metadatas=[{"source": "hangzhou"}, {"source": "hangzhou"}],
        )
        results = temp_retriever.retrieve("西湖景点", top_k=2)
        assert len(results) == 2
        assert "content" in results[0]

    def test_is_ready_true_after_add(self, temp_retriever):
        assert temp_retriever.is_ready() is False
        temp_retriever.add_documents(texts=["测试数据"])
        assert temp_retriever.is_ready() is True

    def test_is_ready_false_when_empty(self, temp_retriever):
        assert temp_retriever.is_ready() is False

    def test_retrieve_empty_store(self, temp_retriever):
        results = temp_retriever.retrieve("anything", top_k=3)
        assert results == []
