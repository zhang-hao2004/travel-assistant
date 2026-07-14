"""Round 4: Edge-case tests for RAG module."""
import os
import shutil
import tempfile
import pytest

from app.rag.embeddings import BGEEmbedding
from app.rag.vector_store import ChromaVectorStore
from app.rag.retriever import RAGRetriever


class TestEmbeddingsEdge:
    def test_empty_list(self):
        """空列表应返回空列表"""
        emb = BGEEmbedding()
        result = emb.embed_documents([])
        assert result == []

    def test_long_text(self):
        """长文本不应报错"""
        emb = BGEEmbedding()
        long_text = "旅游" * 1000
        result = emb.embed_query(long_text)
        assert isinstance(result, list)
        assert len(result) > 0

    def test_special_chars(self):
        """特殊字符文本不应报错"""
        emb = BGEEmbedding()
        result = emb.embed_query("杭州！？@#$%^&*()_+{}|:<>?~`")
        assert isinstance(result, list)


class TestVectorStoreEdge:
    @pytest.fixture
    def temp_store(self):
        tmpdir = tempfile.mkdtemp()
        store = ChromaVectorStore(persist_dir=tmpdir, collection_name="edge_test")
        yield store
        store._client = None
        store._collection = None
        shutil.rmtree(tmpdir, ignore_errors=True)

    def test_add_without_metadatas(self, temp_store):
        """不传 metadatas 也能正常添加"""
        ids = temp_store.add_documents(texts=["纯文本测试", "无metadata"])
        assert len(ids) == 2
        results = temp_store.search("纯文本", top_k=1)
        assert len(results) == 1

    def test_add_empty_metadatas_list(self, temp_store):
        """空 metadatas 列表也能正常添加"""
        ids = temp_store.add_documents(texts=["测试1", "测试2"], metadatas=[])
        assert len(ids) == 2

    def test_search_top_k_larger_than_data(self, temp_store):
        """top_k 大于数据量时不报错"""
        temp_store.add_documents(texts=["唯一文档"])
        results = temp_store.search("文档", top_k=10)
        assert len(results) == 1

    def test_persist_and_reload(self):
        """持久化后重新加载应能查到数据"""
        tmpdir = tempfile.mkdtemp()
        try:
            store1 = ChromaVectorStore(persist_dir=tmpdir, collection_name="persist")
            store1.add_documents(texts=["持久化测试"], metadatas=[{"tag": "persist"}])

            store2 = ChromaVectorStore(persist_dir=tmpdir, collection_name="persist")
            results = store2.search("持久化", top_k=1)
            assert len(results) == 1
            assert results[0]["content"] == "持久化测试"
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


class TestRetrieverEdge:
    @pytest.fixture
    def temp_retriever(self):
        tmpdir = tempfile.mkdtemp()
        retriever = RAGRetriever(persist_dir=tmpdir)
        yield retriever
        retriever.store._client = None
        retriever.store._collection = None
        shutil.rmtree(tmpdir, ignore_errors=True)

    def test_add_single_document(self, temp_retriever):
        """单文档添加和检索"""
        temp_retriever.add_documents(texts=["单独一条"])
        assert temp_retriever.is_ready() is True
        results = temp_retriever.retrieve("单独", top_k=1)
        assert len(results) == 1

    def test_add_many_documents(self, temp_retriever):
        """批量文档添加"""
        texts = [f"文档编号{i}" for i in range(20)]
        temp_retriever.add_documents(texts=texts)
        results = temp_retriever.retrieve("文档", top_k=5)
        assert len(results) == 5
