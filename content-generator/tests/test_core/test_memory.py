# tests/test_core/test_memory.py
"""
Tests para ContentMemory (Sistema RAG con ChromaDB)
===================================================

Verifica:
- Inicialización de ChromaDB
- Búsqueda de posts similares
- Añadir posts individuales y en batch
- Manejo de embeddings
"""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
import numpy as np


class TestContentMemoryCreation:
    """Tests de inicialización de ContentMemory."""

    def test_create_with_defaults(self):
        """Crear ContentMemory con valores por defecto."""
        with patch("src.core.memory.chromadb") as mock_chromadb, patch(
            "src.core.memory.SentenceTransformer"
        ) as mock_st:

            mock_client = MagicMock()
            mock_chromadb.PersistentClient.return_value = mock_client

            mock_embedder = MagicMock()
            mock_st.return_value = mock_embedder

            from src.core.memory import ContentMemory

            memory = ContentMemory()

            assert hasattr(memory, "client")
            assert hasattr(memory, "embedder")
            assert hasattr(memory, "collection")

    def test_create_with_custom_path(self):
        """Crear ContentMemory con path personalizado."""
        with patch("src.core.memory.chromadb") as mock_chromadb, patch(
            "src.core.memory.SentenceTransformer"
        ):

            mock_client = MagicMock()
            mock_chromadb.PersistentClient.return_value = mock_client

            from src.core.memory import ContentMemory

            memory = ContentMemory(db_path="/custom/path")

            mock_chromadb.PersistentClient.assert_called_with(path="/custom/path")


class TestContentMemoryFindSimilar:
    """Tests del método find_similar_posts."""

    @pytest.fixture
    def memory(self):
        """ContentMemory con mocks."""
        with patch("src.core.memory.chromadb") as mock_chromadb, patch(
            "src.core.memory.SentenceTransformer"
        ) as mock_st:

            # Mock ChromaDB
            mock_collection = MagicMock()
            mock_collection.query.return_value = {
                "ids": [["id1", "id2"]],
                "documents": [["Doc 1", "Doc 2"]],
                "metadatas": [
                    [
                        {"platform": "linkedin", "engagement": 100},
                        {"platform": "linkedin", "engagement": 80},
                    ]
                ],
                "distances": [[0.1, 0.2]],
            }

            mock_client = MagicMock()
            mock_client.get_or_create_collection.return_value = mock_collection
            mock_chromadb.PersistentClient.return_value = mock_client

            # Mock embedder
            mock_embedder = MagicMock()
            mock_embedder.encode.return_value = np.random.rand(384)
            mock_st.return_value = mock_embedder

            from src.core.memory import ContentMemory

            return ContentMemory()

    @pytest.mark.asyncio
    async def test_find_similar_returns_list(self, memory):
        """find_similar_posts debe retornar lista."""
        results = await memory.find_similar_posts(
            topic="inteligencia artificial", n_results=3
        )

        assert isinstance(results, list)

    @pytest.mark.asyncio
    async def test_find_similar_with_platform_filter(self, memory):
        """find_similar_posts debe aceptar filtro de plataforma."""
        results = await memory.find_similar_posts(
            topic="IA", platform="linkedin", n_results=2
        )

        assert isinstance(results, list)

    @pytest.mark.asyncio
    async def test_find_similar_returns_formatted_posts(self, memory):
        """Resultados deben tener formato correcto."""
        results = await memory.find_similar_posts(topic="test", n_results=2)

        if results:  # Si hay resultados
            for post in results:
                assert "content" in post
                assert "platform" in post


class TestContentMemoryAddPost:
    """Tests del método add_post."""

    @pytest.fixture
    def memory(self):
        """ContentMemory con mocks."""
        with patch("src.core.memory.chromadb") as mock_chromadb, patch(
            "src.core.memory.SentenceTransformer"
        ) as mock_st:

            mock_collection = MagicMock()
            mock_collection.add = MagicMock()

            mock_client = MagicMock()
            mock_client.get_or_create_collection.return_value = mock_collection
            mock_chromadb.PersistentClient.return_value = mock_client

            mock_embedder = MagicMock()
            mock_embedder.encode.return_value = np.random.rand(384)
            mock_st.return_value = mock_embedder

            from src.core.memory import ContentMemory

            return ContentMemory()

    @pytest.mark.asyncio
    async def test_add_post_returns_id(self, memory):
        """add_post debe retornar un ID."""
        result = await memory.add_post(content="Post de prueba", platform="linkedin")

        assert isinstance(result, str)
        assert len(result) > 0

    @pytest.mark.asyncio
    async def test_add_post_calls_collection_add(self, memory):
        """add_post debe llamar a collection.add."""
        await memory.add_post(
            content="Test content", platform="twitter", language="en", engagement=100
        )

        memory.collection.add.assert_called_once()


class TestContentMemoryAddBatch:
    """Tests del método add_posts_batch."""

    @pytest.fixture
    def memory(self):
        """ContentMemory con mocks."""
        with patch("src.core.memory.chromadb") as mock_chromadb, patch(
            "src.core.memory.SentenceTransformer"
        ) as mock_st:

            mock_collection = MagicMock()
            mock_collection.add = MagicMock()

            mock_client = MagicMock()
            mock_client.get_or_create_collection.return_value = mock_collection
            mock_chromadb.PersistentClient.return_value = mock_client

            mock_embedder = MagicMock()
            mock_embedder.encode.return_value = np.random.rand(3, 384)
            mock_st.return_value = mock_embedder

            from src.core.memory import ContentMemory

            return ContentMemory()

    @pytest.mark.asyncio
    async def test_add_batch_returns_ids(self, memory):
        """add_posts_batch debe retornar lista de IDs."""
        posts = [
            {"content": "Post 1", "platform": "linkedin"},
            {"content": "Post 2", "platform": "twitter"},
            {"content": "Post 3", "platform": "instagram"},
        ]

        result = await memory.add_posts_batch(posts)

        assert isinstance(result, list)
        assert len(result) == 3

    @pytest.mark.asyncio
    async def test_add_batch_empty_returns_empty(self, memory):
        """add_posts_batch con lista vacía retorna lista vacía."""
        result = await memory.add_posts_batch([])

        assert result == []
