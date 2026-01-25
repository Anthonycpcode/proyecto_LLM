# tests/test_core/test_exceptions.py
"""
Tests para Excepciones Personalizadas
=====================================

Verifica:
- Creación de excepciones con mensajes
- Serialización a dict para API
- Herencia correcta
- Detalles adicionales
"""
import pytest


class TestContentGeneratorError:
    """Tests para la excepción base."""

    def test_create_with_message(self):
        """Crear excepción con mensaje."""
        from src.core.exceptions import ContentGeneratorError

        error = ContentGeneratorError("Test error message")

        assert str(error) == "Test error message"
        assert error.message == "Test error message"

    def test_create_with_details(self):
        """Crear excepción con detalles adicionales."""
        from src.core.exceptions import ContentGeneratorError

        error = ContentGeneratorError(
            "Test error", details={"key": "value", "count": 42}
        )

        assert error.details["key"] == "value"
        assert error.details["count"] == 42

    def test_to_dict_serialization(self):
        """to_dict debe serializar correctamente."""
        from src.core.exceptions import ContentGeneratorError

        error = ContentGeneratorError("Test error", details={"info": "extra"})

        data = error.to_dict()

        assert data["error"] == "ContentGeneratorError"
        assert data["message"] == "Test error"
        assert data["details"]["info"] == "extra"


class TestLLMErrors:
    """Tests para errores de LLM."""

    def test_llm_connection_error(self):
        """LLMConnectionError con host."""
        from src.core.exceptions import LLMConnectionError

        error = LLMConnectionError(host="localhost:11434")

        assert "conectar" in error.message.lower()
        assert error.details["host"] == "localhost:11434"

    def test_llm_model_not_found_error(self):
        """LLMModelNotFoundError con modelo."""
        from src.core.exceptions import LLMModelNotFoundError

        error = LLMModelNotFoundError(model="llama3.2:3b")

        assert "llama3.2:3b" in error.message
        assert error.details["model"] == "llama3.2:3b"
        assert "ollama pull" in error.details["solution"]

    def test_llm_generation_error(self):
        """LLMGenerationError con stage."""
        from src.core.exceptions import LLMGenerationError

        error = LLMGenerationError(message="Timeout en generación", stage="writer")

        assert error.details["stage"] == "writer"


class TestRAGErrors:
    """Tests para errores de RAG."""

    def test_rag_connection_error(self):
        """RAGConnectionError con path."""
        from src.core.exceptions import RAGConnectionError

        error = RAGConnectionError(db_path="./data/chroma_db")

        assert "ChromaDB" in error.message
        assert error.details["db_path"] == "./data/chroma_db"

    def test_rag_empty_results_error(self):
        """RAGEmptyResultsError con query."""
        from src.core.exceptions import RAGEmptyResultsError

        error = RAGEmptyResultsError(query="inteligencia artificial")

        assert "similares" in error.message.lower()
        assert "inteligencia" in error.details["query"]


class TestQualityErrors:
    """Tests para errores de calidad."""

    def test_quality_check_failed_error(self):
        """QualityCheckFailedError con score e issues."""
        from src.core.exceptions import QualityCheckFailedError

        error = QualityCheckFailedError(
            score=5.5, min_score=7.0, issues=["Hook débil", "Sin CTA"]
        )

        assert "5.5" in error.message
        assert error.details["score"] == 5.5
        assert error.details["min_score"] == 7.0
        assert len(error.details["issues"]) == 2

    def test_content_too_short_error(self):
        """ContentTooShortError con longitudes."""
        from src.core.exceptions import ContentTooShortError

        error = ContentTooShortError(length=50, min_length=100)

        assert "50" in error.message
        assert "100" in error.message

    def test_content_too_long_error(self):
        """ContentTooLongError con plataforma."""
        from src.core.exceptions import ContentTooLongError

        error = ContentTooLongError(length=300, max_length=280, platform="twitter")

        assert "twitter" in error.message.lower()
        assert error.details["platform"] == "twitter"


class TestValidationErrors:
    """Tests para errores de validación."""

    def test_invalid_platform_error(self):
        """InvalidPlatformError con plataformas soportadas."""
        from src.core.exceptions import InvalidPlatformError

        error = InvalidPlatformError(platform="tiktok")

        assert "tiktok" in error.message
        assert "linkedin" in error.details["supported"]
        assert "twitter" in error.details["supported"]

    def test_invalid_topic_error(self):
        """InvalidTopicError con razón."""
        from src.core.exceptions import InvalidTopicError

        error = InvalidTopicError(topic="ab", reason="Tema demasiado corto")

        assert "corto" in error.message.lower()


class TestTranslationErrors:
    """Tests para errores de traducción."""

    def test_unsupported_language_error(self):
        """UnsupportedLanguageError con idiomas soportados."""
        from src.core.exceptions import UnsupportedLanguageError

        error = UnsupportedLanguageError(
            language="klingon", supported=["es", "en", "fr"]
        )

        assert "klingon" in error.message
        assert error.details["language"] == "klingon"
        assert "es" in error.details["supported"]


class TestResourceErrors:
    """Tests para errores de recursos."""

    def test_memory_limit_error(self):
        """MemoryLimitError con memoria disponible y requerida."""
        from src.core.exceptions import MemoryLimitError

        error = MemoryLimitError(available_gb=2.0, required_gb=4.0)

        assert "2.0" in error.message
        assert "4.0" in error.message

    def test_rate_limit_error(self):
        """RateLimitError con límites."""
        from src.core.exceptions import RateLimitError

        error = RateLimitError(limit=10, window_seconds=60)

        assert "10" in error.message
        assert error.details["limit"] == 10
        assert error.details["window_seconds"] == 60


class TestExceptionHierarchy:
    """Tests para verificar la jerarquía de excepciones."""

    def test_all_errors_inherit_from_base(self):
        """Todas las excepciones deben heredar de ContentGeneratorError."""
        from src.core.exceptions import (
            ContentGeneratorError,
            LLMError,
            LLMConnectionError,
            RAGError,
            QualityError,
            ValidationError,
        )

        assert issubclass(LLMError, ContentGeneratorError)
        assert issubclass(LLMConnectionError, LLMError)
        assert issubclass(RAGError, ContentGeneratorError)
        assert issubclass(QualityError, ContentGeneratorError)
        assert issubclass(ValidationError, ContentGeneratorError)

    def test_can_catch_all_with_base(self):
        """Se puede capturar cualquier excepción con ContentGeneratorError."""
        from src.core.exceptions import (
            ContentGeneratorError,
            LLMConnectionError,
            InvalidPlatformError,
        )

        # LLMConnectionError
        try:
            raise LLMConnectionError()
        except ContentGeneratorError:
            pass  # OK, se capturó

        # InvalidPlatformError
        try:
            raise InvalidPlatformError("test")
        except ContentGeneratorError:
            pass  # OK, se capturó
