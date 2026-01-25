# tests/test_api/test_schemas.py
"""
Tests para los schemas Pydantic de la API.
"""
import pytest
from datetime import datetime
from pydantic import ValidationError

from api.v1.schemas import (
    ContentGenerateRequest,
    ContentGenerateResponse,
    QualityReportResponse,
    RAGSearchRequest,
    RAGAddExampleRequest,
    HealthResponse,
    ServiceStatus,
    ErrorResponse,
)


class TestContentGenerateRequest:
    """Tests para ContentGenerateRequest"""

    def test_valid_minimal_request(self):
        """Crea request con datos mínimos."""
        request = ContentGenerateRequest(topic="Tema de prueba válido")

        assert request.topic == "Tema de prueba válido"
        assert request.platform == "linkedin"  # default
        assert request.languages == ["es", "en"]  # default

    def test_valid_full_request(self):
        """Crea request con todos los campos."""
        request = ContentGenerateRequest(
            topic="Liderazgo en startups tech",
            platform="twitter",
            languages=["es", "en", "it"],
            audience="founders y CTOs",
            use_rag=False,
            check_quality=True,
            auto_improve=False,
        )

        assert request.platform == "twitter"
        assert "it" in request.languages
        assert request.use_rag is False

    def test_invalid_topic_too_short(self):
        """Rechaza topic menor a 3 caracteres."""
        with pytest.raises(ValidationError) as exc_info:
            ContentGenerateRequest(topic="ab")

        assert "topic" in str(exc_info.value)

    def test_invalid_platform(self):
        """Rechaza plataforma no soportada."""
        with pytest.raises(ValidationError):
            ContentGenerateRequest(
                topic="Tema válido",
                platform="tiktok",
            )


class TestContentGenerateResponse:
    """Tests para ContentGenerateResponse"""

    def test_valid_response(self):
        """Crea response válida."""
        response = ContentGenerateResponse(
            posts={"es": "Contenido en español", "en": "Content in English"},
            topic="Tema de prueba",
            platform="linkedin",
            generation_time_ms=1500,
        )

        assert response.success is True  # default
        assert len(response.posts) == 2

    def test_response_with_quality(self):
        """Crea response con reporte de calidad."""
        quality = QualityReportResponse(
            score=8.5,
            passed=True,
            issues=[],
            suggestions=["Agrega más emojis"],
        )

        response = ContentGenerateResponse(
            posts={"es": "Contenido"},
            topic="Tema",
            platform="linkedin",
            generation_time_ms=1000,
            quality=quality,
        )

        assert response.quality is not None
        assert response.quality.score == 8.5


class TestRAGSchemas:
    """Tests para schemas de RAG"""

    def test_search_request_valid(self):
        """Crea request de búsqueda válida."""
        request = RAGSearchRequest(
            query="Liderazgo tech",
            platform="linkedin",
            limit=10,
        )

        assert request.limit == 10

    def test_search_request_defaults(self):
        """Usa defaults correctos."""
        request = RAGSearchRequest(query="Query de prueba")

        assert request.platform is None
        assert request.limit == 5

    def test_add_example_valid(self):
        """Crea request para agregar ejemplo."""
        request = RAGAddExampleRequest(
            content="Post de ejemplo exitoso con buen engagement.",
            platform="linkedin",
            topic_tags=["tech", "startup"],
            hook_type="question",
        )

        assert len(request.topic_tags) == 2

    def test_add_example_content_too_short(self):
        """Rechaza contenido muy corto."""
        with pytest.raises(ValidationError):
            RAGAddExampleRequest(content="Corto")


class TestHealthSchemas:
    """Tests para schemas de health"""

    def test_service_status_healthy(self):
        """Crea status de servicio healthy."""
        status = ServiceStatus(
            name="ollama",
            status="healthy",
            latency_ms=45.2,
        )

        assert status.status == "healthy"

    def test_service_status_unhealthy(self):
        """Crea status de servicio unhealthy."""
        status = ServiceStatus(
            name="mongodb",
            status="unhealthy",
            message="Connection refused",
        )

        assert status.message is not None

    def test_health_response_complete(self):
        """Crea response de health completa."""
        services = [
            ServiceStatus(name="ollama", status="healthy", latency_ms=45.0),
            ServiceStatus(name="chromadb", status="healthy", latency_ms=12.0),
            ServiceStatus(name="mongodb", status="degraded", message="Slow"),
        ]

        response = HealthResponse(
            status="degraded",
            version="1.0.0",
            services=services,
        )

        assert len(response.services) == 3
        assert response.status == "degraded"


class TestErrorSchemas:
    """Tests para schemas de error"""

    def test_error_response_basic(self):
        """Crea response de error básica."""
        error = ErrorResponse(
            error="ValidationError",
            message="Datos inválidos",
        )

        assert error.details == []  # default

    def test_error_response_with_details(self):
        """Crea response de error con detalles."""
        from api.v1.schemas import ErrorDetail

        error = ErrorResponse(
            error="ValidationError",
            message="Múltiples errores de validación",
            details=[
                ErrorDetail(field="topic", message="Muy corto"),
                ErrorDetail(field="platform", message="No soportada"),
            ],
        )

        assert len(error.details) == 2
