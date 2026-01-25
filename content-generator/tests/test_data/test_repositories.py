# tests/test_data/test_repositories.py
"""
Tests para Repositorios de MongoDB
==================================

Verifica:
- Operaciones CRUD
- Consultas específicas
- Manejo de errores
- Conversión de tipos (ObjectId, datetime)
"""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from bson import ObjectId
from datetime import datetime, timezone


class TestExampleRepository:
    """Tests para ExampleRepository."""

    @pytest.fixture
    def mock_collection(self):
        """Colección MongoDB mock."""
        collection = MagicMock()

        # Insert
        collection.insert_one = AsyncMock(
            return_value=MagicMock(inserted_id=ObjectId())
        )

        # Find one
        collection.find_one = AsyncMock(return_value=None)

        # Find many con cursor
        mock_cursor = MagicMock()
        mock_cursor.to_list = AsyncMock(return_value=[])
        mock_cursor.sort = MagicMock(return_value=mock_cursor)
        mock_cursor.limit = MagicMock(return_value=mock_cursor)
        collection.find = MagicMock(return_value=mock_cursor)

        # Count
        collection.count_documents = AsyncMock(return_value=0)

        # Update/Delete
        collection.update_one = AsyncMock(return_value=MagicMock(modified_count=1))
        collection.delete_one = AsyncMock(return_value=MagicMock(deleted_count=1))

        # Aggregation
        collection.aggregate = MagicMock(return_value=mock_cursor)

        return collection

    @pytest.fixture
    def mock_database(self, mock_collection):
        """Database MongoDB mock."""
        db = MagicMock()
        db.__getitem__ = MagicMock(return_value=mock_collection)
        return db

    @pytest.fixture
    def repository(self, mock_database):
        """ExampleRepository con mocks."""
        with patch(
            "src.data.repositories.example_repository.get_settings"
        ) as mock_settings:
            mock_settings.return_value.mongodb.collection_examples = "test_examples"

            from src.data.repositories.example_repository import ExampleRepository

            return ExampleRepository(mock_database)

    # ========== Tests de existencia de métodos ==========

    def test_has_add_method(self, repository):
        """Repository debe tener método add."""
        assert hasattr(repository, "add")
        assert callable(repository.add)

    def test_has_get_by_id_method(self, repository):
        """Repository debe tener método get_by_id."""
        assert hasattr(repository, "get_by_id")
        assert callable(repository.get_by_id)

    def test_has_update_metrics_method(self, repository):
        """Repository debe tener método update_metrics."""
        assert hasattr(repository, "update_metrics")
        assert callable(repository.update_metrics)

    def test_has_delete_method(self, repository):
        """Repository debe tener método delete."""
        assert hasattr(repository, "delete")
        assert callable(repository.delete)

    def test_has_find_by_platform_method(self, repository):
        """Repository debe tener método find_by_platform."""
        assert hasattr(repository, "find_by_platform")
        assert callable(repository.find_by_platform)

    def test_has_find_by_hook_type_method(self, repository):
        """Repository debe tener método find_by_hook_type."""
        assert hasattr(repository, "find_by_hook_type")
        assert callable(repository.find_by_hook_type)

    def test_has_get_top_performers_method(self, repository):
        """Repository debe tener método get_top_performers."""
        assert hasattr(repository, "get_top_performers")
        assert callable(repository.get_top_performers)

    # ========== Tests de funcionalidad ==========

    @pytest.mark.asyncio
    async def test_count_returns_integer(self, repository, mock_collection):
        """count() debe retornar un entero."""
        mock_collection.count_documents = AsyncMock(return_value=10)

        count = await repository.count()

        assert isinstance(count, int)
        assert count == 10

    @pytest.mark.asyncio
    async def test_find_by_platform_calls_collection(self, repository, mock_collection):
        """find_by_platform debe llamar a collection.find."""
        mock_cursor = MagicMock()
        mock_cursor.to_list = AsyncMock(return_value=[])
        mock_cursor.sort = MagicMock(return_value=mock_cursor)
        mock_cursor.limit = MagicMock(return_value=mock_cursor)
        mock_collection.find = MagicMock(return_value=mock_cursor)

        await repository.find_by_platform("linkedin", limit=5)

        mock_collection.find.assert_called()


class TestGeneratedRepository:
    """Tests para GeneratedRepository."""

    @pytest.fixture
    def mock_collection(self):
        """Colección MongoDB mock."""
        collection = MagicMock()

        collection.insert_one = AsyncMock(
            return_value=MagicMock(inserted_id=ObjectId())
        )

        mock_cursor = MagicMock()
        mock_cursor.to_list = AsyncMock(return_value=[])
        mock_cursor.sort = MagicMock(return_value=mock_cursor)
        mock_cursor.limit = MagicMock(return_value=mock_cursor)
        collection.find = MagicMock(return_value=mock_cursor)

        collection.count_documents = AsyncMock(return_value=0)

        return collection

    @pytest.fixture
    def mock_database(self, mock_collection):
        """Database MongoDB mock."""
        db = MagicMock()
        db.__getitem__ = MagicMock(return_value=mock_collection)
        return db

    @pytest.fixture
    def repository(self, mock_database):
        """GeneratedRepository con mocks."""
        with patch(
            "src.data.repositories.generated_repository.get_settings"
        ) as mock_settings:
            mock_settings.return_value.mongodb.collection_generated = "test_generated"

            from src.data.repositories.generated_repository import GeneratedRepository

            return GeneratedRepository(mock_database)

    def test_has_save_method(self, repository):
        """Repository debe tener método save."""
        assert hasattr(repository, "save")
        assert callable(repository.save)

    def test_has_find_recent_method(self, repository):
        """Repository debe tener método find_recent."""
        assert hasattr(repository, "find_recent")
        assert callable(repository.find_recent)

    def test_has_find_by_status_method(self, repository):
        """Repository debe tener método find_by_status."""
        assert hasattr(repository, "find_by_status")
        assert callable(repository.find_by_status)
