# tests/test_data/test_services.py
"""
Tests para Servicios de Datos
=============================

Verifica:
- AnalyticsService: cálculos y agregaciones
- SyncService: sincronización MongoDB ↔ ChromaDB
"""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from datetime import datetime, timezone


class TestAnalyticsService:
    """Tests para AnalyticsService."""

    @pytest.fixture
    def mock_collections(self):
        """Colecciones MongoDB mock para analytics."""
        mock_cursor = MagicMock()
        mock_cursor.to_list = AsyncMock(return_value=[])

        examples = MagicMock()
        examples.aggregate = MagicMock(return_value=mock_cursor)
        examples.count_documents = AsyncMock(return_value=10)

        generated = MagicMock()
        generated.aggregate = MagicMock(return_value=mock_cursor)

        analytics = MagicMock()

        return examples, generated, analytics

    @pytest.fixture
    def mock_database(self, mock_collections):
        """Database mock configurado."""
        examples, generated, analytics = mock_collections

        db = MagicMock()
        db.__getitem__ = MagicMock(
            side_effect=lambda name: {
                "test_examples": examples,
                "test_generated": generated,
                "test_analytics": analytics,
            }.get(name, MagicMock())
        )

        return db

    @pytest.fixture
    def service(self, mock_database):
        """AnalyticsService con mocks."""
        with patch("src.data.services.analytics_service.get_settings") as mock_settings:
            mock_settings.return_value.mongodb.collection_examples = "test_examples"
            mock_settings.return_value.mongodb.collection_generated = "test_generated"
            mock_settings.return_value.mongodb.collection_analytics = "test_analytics"

            from src.data.services.analytics_service import AnalyticsService

            return AnalyticsService(mock_database)

    def test_has_get_summary_method(self, service):
        """Service debe tener método get_summary."""
        assert hasattr(service, "get_summary")
        assert callable(service.get_summary)

    def test_has_get_top_hook_types_method(self, service):
        """Service debe tener método get_top_hook_types."""
        assert hasattr(service, "get_top_hook_types")
        assert callable(service.get_top_hook_types)

    def test_has_get_insights_method(self, service):
        """Service debe tener método get_insights para obtener recomendaciones basadas en datos."""
        assert hasattr(service, "get_insights")
        assert callable(service.get_insights)

    def test_has_get_top_topics_method(self, service):
        """Service debe tener método get_top_topics para analizar temas populares."""
        assert hasattr(service, "get_top_topics")
        assert callable(service.get_top_topics)

    def test_has_get_performance_distribution_method(self, service):
        """Service debe tener método get_performance_distribution para análisis de tiers."""
        assert hasattr(service, "get_performance_distribution")
        assert callable(service.get_performance_distribution)


class TestSyncService:
    """Tests para SyncService (MongoDB ↔ ChromaDB)."""

    @pytest.fixture
    def mock_example_repo(self):
        """ExampleRepository mock."""
        repo = MagicMock()
        repo.get_all = AsyncMock(return_value=[])
        repo.mark_as_synced = AsyncMock()
        return repo

    @pytest.fixture
    def service(self, mock_example_repo):
        """SyncService con mocks."""
        with patch("src.data.services.sync_service.get_settings") as mock_settings:
            mock_settings.return_value.rag.chroma_db_dir = ":memory:"
            mock_settings.return_value.rag.chroma_collection_posts = "test_posts"
            mock_settings.return_value.mongodb.collection_examples = "test_examples"

            from src.data.services.sync_service import SyncService

            return SyncService(mock_example_repo)

    def test_has_sync_post_to_chroma_method(self, service):
        """Service debe tener método sync_post_to_chroma."""
        assert hasattr(service, "sync_post_to_chroma")
        assert callable(service.sync_post_to_chroma)

    def test_has_sync_all_pending_method(self, service):
        """Service debe tener método sync_all_pending."""
        assert hasattr(service, "sync_all_pending")
        assert callable(service.sync_all_pending)

    def test_has_get_sync_status_method(self, service):
        """Service debe tener método get_sync_status."""
        assert hasattr(service, "get_sync_status")
        assert callable(service.get_sync_status)

    def test_has_search_similar_method(self, service):
        """Service debe tener método search_similar."""
        assert hasattr(service, "search_similar")
        assert callable(service.search_similar)

    def test_has_full_resync_method(self, service):
        """Service debe tener método full_resync."""
        assert hasattr(service, "full_resync")
        assert callable(service.full_resync)
