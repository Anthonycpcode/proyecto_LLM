# tests/test_api/conftest.py
"""
Fixtures para tests de API.
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient

from api.main import app
from api.v1.dependencies import (
    get_content_service,
    get_content_memory,
    get_example_repository,
    get_generated_repository,
)
from src.services.content_service import ContentService, GenerationResult
from src.agents.quality_checker import QualityReport


# ============================================================
# MOCKS
# ============================================================


@pytest.fixture
def mock_quality_report():
    """QualityReport de ejemplo."""
    return QualityReport(
        score=8.5,
        passed=True,
        issues=[],
        suggestions=["Considera agregar más emojis"],
        analysis="Contenido de alta calidad",
    )


@pytest.fixture
def mock_generation_result(mock_quality_report):
    """Resultado de generación mock."""
    return GenerationResult(
        posts={"es": "Post en español generado", "en": "Post in English generated"},
        topic="Tema de prueba",
        platform="linkedin",
        base_language="es",
        strategy={"hook": "question", "cta": "comment"},
        quality=mock_quality_report,
        rag_examples_count=3,
        generation_time_ms=1500,
        success=True,
    )


@pytest.fixture
def mock_content_service(mock_quality_report):
    """Mock del ContentService."""
    service = MagicMock(spec=ContentService)

    async def mock_generate(
        topic: str,
        platform: str = "linkedin",
        languages: list = None,
        audience: str = "profesionales tech",
        use_rag: bool = True,
        check_quality: bool = True,
        auto_improve: bool = True,
        **kwargs,
    ):
        """Genera resultado usando los parámetros individuales."""
        if languages is None:
            languages = ["es", "en"]
        posts = {lang: f"Post en {lang} generado" for lang in languages}
        return GenerationResult(
            posts=posts,
            topic=topic,
            platform=platform,
            base_language="es",
            strategy={"hook": "question", "cta": "comment"},
            quality=mock_quality_report,
            rag_examples_count=3,
            generation_time_ms=1500,
            success=True,
        )

    service.generate = AsyncMock(side_effect=mock_generate)
    return service


@pytest.fixture
def mock_content_memory():
    """Mock del ContentMemory (RAG)."""
    memory = MagicMock()
    memory.find_similar_posts = AsyncMock(
        return_value=[
            {
                "content": "Post de ejemplo 1",
                "platform": "linkedin",
                "similarity": 0.85,
                "topic_tags": ["tech", "ia"],
            },
            {
                "content": "Post de ejemplo 2",
                "platform": "linkedin",
                "similarity": 0.72,
                "topic_tags": ["startup"],
            },
        ]
    )
    memory.add_post = AsyncMock(return_value="new-post-id")
    memory.collection = MagicMock()
    memory.collection.count.return_value = 100
    memory.collection.name = "successful_posts"
    return memory


@pytest.fixture
def mock_example_repository():
    """Mock del ExampleRepository."""
    repo = MagicMock()
    repo.add = AsyncMock(return_value="example-123")
    repo.count = AsyncMock(return_value=100)
    return repo


@pytest.fixture
def mock_generated_repository():
    """Mock del GeneratedRepository."""
    from src.data.models import GeneratedPost
    from datetime import datetime

    mock_post = GeneratedPost(
        content="Contenido generado de prueba",
        platform="linkedin",
        base_language="es",
        translations={"en": "Generated test content"},
        strategy={"hook": "question"},
        quality_score=8.5,
        status="draft",
        created_at=datetime.utcnow(),
    )
    mock_post.id = "post-123"

    repo = MagicMock()
    repo.get_by_id = AsyncMock(return_value=mock_post)
    repo.find_by_status = AsyncMock(return_value=[mock_post])
    return repo


# ============================================================
# TEST CLIENT
# ============================================================


@pytest.fixture
def client(
    mock_content_service,
    mock_content_memory,
    mock_example_repository,
    mock_generated_repository,
):
    """Cliente de prueba con dependencias mockeadas."""

    # Override dependencies
    app.dependency_overrides[get_content_service] = lambda: mock_content_service
    app.dependency_overrides[get_content_memory] = lambda: mock_content_memory
    app.dependency_overrides[get_example_repository] = lambda: mock_example_repository
    app.dependency_overrides[get_generated_repository] = (
        lambda: mock_generated_repository
    )

    with TestClient(app) as test_client:
        yield test_client

    # Clear overrides
    app.dependency_overrides.clear()


@pytest.fixture
def client_no_mocks():
    """Cliente de prueba sin mocks (para tests de integración)."""
    with TestClient(app) as test_client:
        yield test_client
