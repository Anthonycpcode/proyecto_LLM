# tests/test_core/test_config.py
"""
Tests para Configuración (Settings)
===================================

Verifica:
- Carga correcta de settings desde .env
- Valores por defecto
- Validación de tipos
- Singleton pattern con lru_cache
"""
import pytest
from unittest.mock import patch, MagicMock


class TestAppSettings:
    """Tests para AppSettings."""

    def test_default_values(self):
        """Verificar valores por defecto de AppSettings."""
        from src.core.config import AppSettings

        settings = AppSettings()

        assert settings.app_env == "development"
        assert settings.app_debug is True
        assert settings.api_port == 8000

    def test_log_level_default(self):
        """Log level por defecto debe ser INFO."""
        from src.core.config import AppSettings

        settings = AppSettings()

        assert settings.log_level == "INFO"


class TestLLMSettings:
    """Tests para LLMSettings."""

    def test_default_models(self):
        """Verificar modelos LLM por defecto."""
        from src.core.config import LLMSettings

        settings = LLMSettings()

        assert (
            "llama" in settings.strategist_model
            or "test" in settings.strategist_model.lower()
        )

    def test_temperature_ranges(self):
        """Temperaturas deben estar en rangos válidos."""
        from src.core.config import LLMSettings

        settings = LLMSettings()

        assert 0.0 <= settings.temperature_strategist <= 1.0
        assert 0.0 <= settings.temperature_writer <= 1.0
        assert 0.0 <= settings.temperature_translator <= 1.0


class TestMongoDBSettings:
    """Tests para MongoDBSettings."""

    def test_default_database_name(self):
        """Verificar nombre de base de datos por defecto."""
        from src.core.config import MongoDBSettings

        settings = MongoDBSettings()

        assert settings.database == "content_generator"

    def test_default_collections(self):
        """Verificar nombres de colecciones por defecto."""
        from src.core.config import MongoDBSettings

        settings = MongoDBSettings()

        assert settings.collection_examples == "example_posts"
        assert settings.collection_generated == "generated_posts"
        assert settings.collection_analytics == "post_analytics"

    def test_pool_size_defaults(self):
        """Pool sizes deben ser valores razonables."""
        from src.core.config import MongoDBSettings

        settings = MongoDBSettings()

        assert settings.min_pool_size >= 1
        assert settings.max_pool_size >= settings.min_pool_size
        assert settings.max_pool_size <= 100  # Razonable para M3 16GB


class TestRAGSettings:
    """Tests para RAGSettings (ChromaDB)."""

    def test_default_chroma_dir(self):
        """Verificar directorio ChromaDB por defecto."""
        from src.core.config import RAGSettings

        settings = RAGSettings()

        assert "chroma" in settings.chroma_db_dir.lower()

    def test_default_collection_name(self):
        """Verificar nombre de colección ChromaDB."""
        from src.core.config import RAGSettings

        settings = RAGSettings()

        assert "posts" in settings.chroma_collection_posts.lower()


class TestContentSettings:
    """Tests para ContentSettings."""

    def test_default_platform(self):
        """Plataforma por defecto debe ser linkedin."""
        from src.core.config import ContentSettings

        settings = ContentSettings()

        assert settings.default_platform == "linkedin"

    def test_base_language_is_spanish(self):
        """Idioma base debe ser español."""
        from src.core.config import ContentSettings

        settings = ContentSettings()

        assert settings.base_language == "es"

    def test_supported_langs_includes_basics(self):
        """Idiomas soportados deben incluir es, en."""
        from src.core.config import ContentSettings

        settings = ContentSettings()

        assert "es" in settings.supported_langs
        assert "en" in settings.supported_langs


class TestImageSettings:
    """Tests para ImageSettings."""

    def test_default_device_is_mps(self):
        """Dispositivo por defecto debe ser MPS para M3."""
        from src.core.config import ImageSettings

        settings = ImageSettings()

        assert settings.image_device == "mps"

    def test_sdxl_offload_enabled(self):
        """SDXL offload debe estar habilitado por defecto."""
        from src.core.config import ImageSettings

        settings = ImageSettings()

        assert settings.image_enable_sdxl_offload is True


class TestGetSettings:
    """Tests para la función get_settings()."""

    def test_returns_settings_object(self):
        """get_settings() debe retornar objeto Settings."""
        from src.core.config import get_settings, Settings

        settings = get_settings()

        assert isinstance(settings, Settings)

    def test_has_all_subsettings(self):
        """Settings debe tener todas las subsecciones."""
        from src.core.config import get_settings

        settings = get_settings()

        assert hasattr(settings, "app")
        assert hasattr(settings, "llm")
        assert hasattr(settings, "mongodb")
        assert hasattr(settings, "rag")
        assert hasattr(settings, "content")
        assert hasattr(settings, "image")

    def test_singleton_returns_same_instance(self):
        """get_settings() debe retornar siempre la misma instancia (cached)."""
        from src.core.config import get_settings

        settings1 = get_settings()
        settings2 = get_settings()

        assert settings1 is settings2
