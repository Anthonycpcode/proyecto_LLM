# tests/conftest.py
"""
Configuración Global de Pytest para Content Generator
=====================================================

Este archivo contiene:
1. Configuración del event loop para tests async
2. Fixtures compartidos para mocking
3. Datos de ejemplo reutilizables
4. Markers personalizados

Uso:
    Los fixtures definidos aquí están disponibles automáticamente
    en todos los tests sin necesidad de importarlos.

Markers disponibles:
    - @pytest.mark.slow: Tests que requieren LLM real (lentos)
    - @pytest.mark.integration: Tests de integración
    - @pytest.mark.mongodb: Tests que requieren MongoDB
    - @pytest.mark.unit: Tests unitarios rápidos
"""
import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Generator
from datetime import datetime, timezone


# ============================================================
# CONFIGURACIÓN DE PYTEST ASYNC
# ============================================================


@pytest.fixture(scope="session")
def event_loop():
    """
    Crear un event loop para toda la sesión de tests.

    Necesario para ejecutar tests async con pytest-asyncio.
    Scope 'session' significa que se reutiliza para todos los tests.
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# ============================================================
# FIXTURES DE CONFIGURACIÓN MOCK
# ============================================================


@pytest.fixture
def mock_settings():
    """
    Settings mock para tests unitarios.

    Retorna un objeto que simula la configuración del proyecto
    sin necesidad de leer archivos .env reales.

    Uso:
        def test_algo(mock_settings):
            # mock_settings ya está configurado
            assert mock_settings.llm.strategist_model == "test-model"
    """
    settings = MagicMock()

    # LLM Settings
    settings.llm = MagicMock()
    settings.llm.strategist_model = "test-model"
    settings.llm.writer_model = "test-model"
    settings.llm.translator_model = "test-model"
    settings.llm.temperature_strategist = 0.7
    settings.llm.temperature_writer = 0.8

    # MongoDB Settings
    settings.mongodb = MagicMock()
    settings.mongodb.uri = "mongodb://localhost:27017"
    settings.mongodb.database = "test_content_generator"
    settings.mongodb.collection_examples = "test_examples"
    settings.mongodb.collection_generated = "test_generated"
    settings.mongodb.collection_analytics = "test_analytics"
    settings.mongodb.min_pool_size = 1
    settings.mongodb.max_pool_size = 5
    settings.mongodb.timeout_ms = 5000

    # RAG Settings
    settings.rag = MagicMock()
    settings.rag.chroma_db_dir = ":memory:"
    settings.rag.chroma_collection_posts = "test_posts"

    # Content Settings
    settings.content = MagicMock()
    settings.content.default_platform = "linkedin"
    settings.content.base_language = "es"
    settings.content.supported_langs = ["es", "en", "it", "fr"]

    return settings


# ============================================================
# FIXTURES DE DATOS DE EJEMPLO
# ============================================================


@pytest.fixture
def sample_strategy() -> dict:
    """
    Estrategia de contenido de ejemplo.

    Representa el output esperado del ContentStrategist.
    Útil para tests de ContentWriter y QualityChecker.
    """
    return {
        "angle": "La perspectiva única sobre IA en el trabajo remoto",
        "hooks": [
            "¿Sabías que el 70% de las empresas ya usan IA?",
            "Despedí a mi mejor empleado por culpa de la IA",
            "La IA me ahorró 20 horas semanales",
        ],
        "hashtags": [
            "#IA",
            "#FuturoDelTrabajo",
            "#Productividad",
            "#Tech",
            "#LinkedIn",
        ],
        "cta": "¿Cómo usas la IA en tu trabajo? Cuéntame en los comentarios 👇",
        "tone": "profesional",
        "key_points": [
            "Beneficios de la IA en productividad",
            "Casos de uso reales",
            "Cómo empezar",
        ],
    }


@pytest.fixture
def sample_post_content() -> str:
    """
    Post de ejemplo completo.

    Representa un post generado correctamente.
    Útil para tests de QualityChecker y Translator.
    """
    return """¿Sabías que el 70% de las empresas ya usan IA?

Hace 6 meses, pensaba que la IA era solo para las grandes tech.
Hoy, no puedo imaginar mi día sin ella.

3 formas en que la IA transformó mi productividad:

1️⃣ Automatización de emails repetitivos
2️⃣ Análisis de datos en segundos
3️⃣ Generación de contenido (como este post)

El resultado: 20 horas semanales ahorradas.

¿Cómo usas la IA en tu trabajo? Cuéntame en los comentarios 👇

#IA #FuturoDelTrabajo #Productividad #Tech #LinkedIn"""


@pytest.fixture
def sample_example_post_data() -> dict:
    """
    Datos para crear un ExamplePost en MongoDB.

    Incluye todos los campos necesarios para tests
    de repositorios y modelos.
    """
    return {
        "content": "Post de ejemplo para tests - La IA está transformando todo",
        "platform": "linkedin",
        "language": "es",
        "hook_type": "question",
        "topic_tags": ["inteligencia-artificial", "productividad", "tech"],
        "author": "Test Author",
        "tone": "profesional",
        "source_url": "https://example.com/post",
        "metrics": {
            "likes": 150,
            "comments": 25,
            "shares": 12,
            "impressions": 5000,
            "engagement_rate": 3.74,
        },
        "embedding_synced": False,
        "added_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    }


@pytest.fixture
def sample_generated_post_data() -> dict:
    """
    Datos para crear un GeneratedPost en MongoDB.
    """
    return {
        "content": "Este es un contenido de ejemplo generado para pruebas del sistema",
        "platform": "linkedin",
        "base_language": "es",
        "translations": {
            "es": "Este es un contenido de ejemplo generado para pruebas del sistema",
            "en": "This is sample generated content for system testing",
        },
        "strategy": {
            "angle": "Test angle",
            "hooks": ["Hook 1"],
            "tone": "profesional",
        },
        "quality_score": 8.5,
    }


@pytest.fixture
def sample_quality_report() -> dict:
    """
    Reporte de calidad de ejemplo.

    Representa el output esperado del QualityChecker.
    """
    return {
        "score": 8.0,
        "passed": True,
        "issues": [],
        "suggestions": ["Considerar añadir más emojis"],
        "readability_score": 7.5,
        "engagement_potential": "high",
    }


# ============================================================
# FIXTURES DE MOCKS PARA SERVICIOS EXTERNOS
# ============================================================


@pytest.fixture
def mock_llm_response():
    """
    Mock de respuesta de Ollama/LangChain.

    Simula la respuesta del LLM para evitar llamadas reales
    en tests unitarios.
    """
    mock = MagicMock()
    mock.content = '{"angle": "Test", "hooks": ["h1"], "hashtags": ["#test"], "cta": "Test CTA", "tone": "profesional", "key_points": []}'
    return mock


@pytest.fixture
def mock_mongodb_client():
    """
    Cliente MongoDB completamente mockeado.

    Útil para tests que necesitan simular operaciones
    de base de datos sin conexión real.
    """
    client = MagicMock()
    client.connect = AsyncMock()
    client.disconnect = AsyncMock()

    # Mock database
    mock_db = MagicMock()
    client.get_database = MagicMock(return_value=mock_db)

    # Health check
    client.health_check = AsyncMock(
        return_value={"status": "healthy", "latency_ms": 10}
    )

    return client


@pytest.fixture
def mock_mongodb_collection():
    """
    Colección MongoDB mock con operaciones CRUD.
    """
    collection = MagicMock()

    # Operaciones de escritura
    collection.insert_one = AsyncMock(return_value=MagicMock(inserted_id="test_id_123"))
    collection.insert_many = AsyncMock(
        return_value=MagicMock(inserted_ids=["id1", "id2", "id3"])
    )
    collection.update_one = AsyncMock(return_value=MagicMock(modified_count=1))
    collection.delete_one = AsyncMock(return_value=MagicMock(deleted_count=1))

    # Operaciones de lectura
    collection.find_one = AsyncMock(return_value=None)
    collection.count_documents = AsyncMock(return_value=0)

    # Find con cursor
    mock_cursor = MagicMock()
    mock_cursor.to_list = AsyncMock(return_value=[])
    mock_cursor.sort = MagicMock(return_value=mock_cursor)
    mock_cursor.limit = MagicMock(return_value=mock_cursor)
    mock_cursor.skip = MagicMock(return_value=mock_cursor)
    collection.find = MagicMock(return_value=mock_cursor)

    # Agregación
    collection.aggregate = MagicMock(return_value=mock_cursor)

    return collection


@pytest.fixture
def mock_chromadb_collection():
    """
    Colección ChromaDB mock para tests de RAG.
    """
    collection = MagicMock()

    # Operaciones
    collection.add = MagicMock()
    collection.upsert = MagicMock()
    collection.delete = MagicMock()
    collection.count = MagicMock(return_value=5)
    collection.get = MagicMock(
        return_value={
            "ids": ["id1", "id2"],
            "documents": ["doc1", "doc2"],
            "metadatas": [{"platform": "linkedin"}, {"platform": "twitter"}],
        }
    )

    # Query
    collection.query = MagicMock(
        return_value={
            "ids": [["id1", "id2"]],
            "documents": [["Doc similar 1", "Doc similar 2"]],
            "metadatas": [
                [
                    {"platform": "linkedin", "engagement_rate": 5.0},
                    {"platform": "linkedin", "engagement_rate": 3.5},
                ]
            ],
            "distances": [[0.15, 0.25]],
        }
    )

    return collection


@pytest.fixture
def mock_sentence_transformer():
    """
    Mock de SentenceTransformer para embeddings.
    """
    import numpy as np

    mock = MagicMock()
    # Retorna un embedding de 384 dimensiones (como all-MiniLM-L6-v2)
    mock.encode = MagicMock(return_value=np.random.rand(384).astype(np.float32))

    return mock


# ============================================================
# FIXTURES FACTORY
# ============================================================


@pytest.fixture
def create_async_mock():
    """
    Factory para crear AsyncMocks con valor de retorno.

    Uso:
        def test_algo(create_async_mock):
            my_mock = create_async_mock(return_value={"key": "value"})
            result = await my_mock()
            assert result == {"key": "value"}
    """

    def _create(return_value=None, side_effect=None):
        mock = AsyncMock()
        if return_value is not None:
            mock.return_value = return_value
        if side_effect is not None:
            mock.side_effect = side_effect
        return mock

    return _create


@pytest.fixture
def create_example_post():
    """
    Factory para crear ExamplePost con datos personalizados.

    Uso:
        def test_algo(create_example_post):
            post = create_example_post(platform="twitter", language="en")
    """

    def _create(**kwargs):
        from src.data.models import ExamplePost, PostMetrics, HookType

        defaults = {
            "content": "Test content for unit tests",
            "platform": "linkedin",
            "language": "es",
            "hook_type": HookType.QUESTION,
            "topic_tags": ["test"],
            "author": "Test Author",
            "tone": "profesional",
            "metrics": PostMetrics(
                likes=100, comments=20, shares=10, impressions=5000, engagement_rate=2.6
            ),
        }
        defaults.update(kwargs)
        return ExamplePost(**defaults)

    return _create


# ============================================================
# MARKERS PERSONALIZADOS
# ============================================================


def pytest_configure(config):
    """Registrar markers personalizados para pytest."""
    config.addinivalue_line(
        "markers", "slow: tests lentos que requieren LLM real o conexiones externas"
    )
    config.addinivalue_line(
        "markers", "integration: tests de integración entre componentes"
    )
    config.addinivalue_line(
        "markers", "mongodb: tests que requieren conexión a MongoDB"
    )
    config.addinivalue_line("markers", "unit: tests unitarios rápidos (default)")
    config.addinivalue_line("markers", "llm: tests que hacen llamadas reales al LLM")


# ============================================================
# HOOKS DE PYTEST
# ============================================================


def pytest_collection_modifyitems(config, items):
    """
    Modificar items de test antes de ejecutar.

    - Añade marker 'unit' a tests sin markers especiales
    - Permite filtrar tests fácilmente con -m "unit" o -m "not slow"
    """
    for item in items:
        # Si no tiene markers especiales, es un test unitario
        if not any(
            item.iter_markers(name=m) for m in ["slow", "integration", "mongodb", "llm"]
        ):
            item.add_marker(pytest.mark.unit)
