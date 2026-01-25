# tests/test_services/test_content_service.py
"""
Tests para ContentService
=========================

Verifica:
- Creación del servicio
- Validación de entrada
- Pipeline de generación (con mocks)
- Manejo de errores
- Métodos de utilidad
"""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from datetime import datetime


class TestContentServiceCreation:
    """Tests para la creación de ContentService."""

    def test_create_service_with_defaults(self):
        """Crear ContentService sin argumentos."""
        with patch("src.services.content_service.get_settings") as mock_settings:
            mock_settings.return_value = MagicMock()
            mock_settings.return_value.llm.strategist_model = "test-model"
            mock_settings.return_value.llm.writer_model = "test-model"
            mock_settings.return_value.llm.translator_model = "test-model"

            from src.services import ContentService

            service = ContentService()

            assert service is not None
            assert service._strategist is None  # Lazy loading
            assert service._writer is None

    def test_create_service_with_injected_agents(self):
        """Crear ContentService con agentes inyectados (para testing)."""
        with patch("src.services.content_service.get_settings") as mock_settings:
            mock_settings.return_value = MagicMock()

            from src.services import ContentService

            mock_strategist = MagicMock()
            mock_writer = MagicMock()

            service = ContentService(
                strategist=mock_strategist,
                writer=mock_writer,
            )

            assert service._strategist is mock_strategist
            assert service._writer is mock_writer


class TestContentServiceValidation:
    """Tests para validación de entrada."""

    @pytest.fixture
    def service(self):
        """ContentService con mocks."""
        with patch("src.services.content_service.get_settings") as mock_settings:
            mock_settings.return_value = MagicMock()
            mock_settings.return_value.llm.strategist_model = "test-model"

            from src.services import ContentService

            return ContentService()

    def test_validate_empty_topic_raises_error(self, service):
        """Tema vacío debe lanzar InvalidTopicError."""
        from src.core.exceptions import InvalidTopicError

        with pytest.raises(InvalidTopicError):
            service._validate_input("", "linkedin", ["es"])

    def test_validate_short_topic_raises_error(self, service):
        """Tema muy corto debe lanzar InvalidTopicError."""
        from src.core.exceptions import InvalidTopicError

        with pytest.raises(InvalidTopicError):
            service._validate_input("ab", "linkedin", ["es"])

    def test_validate_invalid_platform_raises_error(self, service):
        """Plataforma inválida debe lanzar InvalidPlatformError."""
        from src.core.exceptions import InvalidPlatformError

        with pytest.raises(InvalidPlatformError):
            service._validate_input("Tema válido", "tiktok", ["es"])

    def test_validate_unsupported_language_raises_error(self, service):
        """Idioma no soportado debe lanzar UnsupportedLanguageError."""
        from src.core.exceptions import UnsupportedLanguageError

        with pytest.raises(UnsupportedLanguageError):
            service._validate_input("Tema válido", "linkedin", ["es", "klingon"])

    def test_validate_valid_input_passes(self, service):
        """Entrada válida no debe lanzar excepciones."""
        service._validate_input("Tema válido de prueba", "linkedin", ["es", "en"])
        service._validate_input("Otro tema", "twitter", ["es"])
        service._validate_input("Instagram post", "instagram", ["es", "fr"])


class TestContentServiceGenerate:
    """Tests para el método generate."""

    @pytest.fixture
    def mock_agents(self):
        """Mocks para todos los agentes."""
        strategist = MagicMock()
        strategist.plan_content = AsyncMock(
            return_value={
                "angle": "Test angle",
                "hooks": ["Hook 1", "Hook 2"],
                "hashtags": ["#test"],
                "cta": "Test CTA",
                "tone": "profesional",
            }
        )

        writer = MagicMock()
        writer.write_post = AsyncMock(
            return_value="Este es un post de prueba generado correctamente."
        )

        translator = MagicMock()
        translator.translate = AsyncMock(
            return_value="This is a test post generated correctly."
        )

        quality_checker = MagicMock()
        from src.agents.quality_checker import QualityReport

        quality_checker.check_quality = AsyncMock(
            return_value=QualityReport(
                score=8.5,
                passed=True,
                issues=[],
                suggestions=["Añadir más emojis"],
                readability_score=8.0,
                engagement_potential="high",
            )
        )

        memory = MagicMock()
        memory.find_similar_posts = AsyncMock(
            return_value=[
                {"content": "Ejemplo 1", "platform": "linkedin", "engagement": 100}
            ]
        )

        return {
            "strategist": strategist,
            "writer": writer,
            "translator": translator,
            "quality_checker": quality_checker,
            "memory": memory,
        }

    @pytest.fixture
    def service(self, mock_agents):
        """ContentService con agentes mock."""
        with patch("src.services.content_service.get_settings") as mock_settings:
            mock_settings.return_value = MagicMock()

            from src.services import ContentService

            return ContentService(
                strategist=mock_agents["strategist"],
                writer=mock_agents["writer"],
                translator=mock_agents["translator"],
                quality_checker=mock_agents["quality_checker"],
                memory=mock_agents["memory"],
            )

    @pytest.mark.asyncio
    async def test_generate_returns_result(self, service):
        """generate debe retornar GenerationResult."""
        from src.services.content_service import GenerationResult

        result = await service.generate(
            topic="Test topic para generación",
            platform="linkedin",
            languages=["es", "en"],
        )

        assert isinstance(result, GenerationResult)
        assert result.success is True

    @pytest.mark.asyncio
    async def test_generate_includes_posts(self, service):
        """generate debe incluir posts en todos los idiomas."""
        result = await service.generate(
            topic="Test topic",
            platform="linkedin",
            languages=["es", "en"],
        )

        assert "es" in result.posts
        assert "en" in result.posts
        assert len(result.posts["es"]) > 0

    @pytest.mark.asyncio
    async def test_generate_includes_strategy(self, service):
        """generate debe incluir la estrategia usada."""
        result = await service.generate(
            topic="Test topic",
            platform="linkedin",
        )

        assert "angle" in result.strategy
        assert "hooks" in result.strategy

    @pytest.mark.asyncio
    async def test_generate_includes_quality(self, service):
        """generate debe incluir reporte de calidad."""
        result = await service.generate(
            topic="Test topic",
            platform="linkedin",
            check_quality=True,
        )

        assert result.quality is not None
        assert result.quality.score > 0

    @pytest.mark.asyncio
    async def test_generate_calls_strategist(self, service, mock_agents):
        """generate debe llamar al strategist."""
        await service.generate(topic="Test", platform="linkedin")

        mock_agents["strategist"].plan_content.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_calls_writer(self, service, mock_agents):
        """generate debe llamar al writer."""
        await service.generate(topic="Test", platform="linkedin")

        mock_agents["writer"].write_post.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_calls_rag_when_enabled(self, service, mock_agents):
        """generate debe llamar a RAG cuando está habilitado."""
        await service.generate(topic="Test", platform="linkedin", use_rag=True)

        mock_agents["memory"].find_similar_posts.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_skips_rag_when_disabled(self, service, mock_agents):
        """generate no debe llamar a RAG cuando está deshabilitado."""
        await service.generate(topic="Test", platform="linkedin", use_rag=False)

        mock_agents["memory"].find_similar_posts.assert_not_called()

    @pytest.mark.asyncio
    async def test_generate_skips_quality_when_disabled(self, service, mock_agents):
        """generate no debe llamar a quality checker cuando está deshabilitado."""
        await service.generate(topic="Test", platform="linkedin", check_quality=False)

        mock_agents["quality_checker"].check_quality.assert_not_called()

    @pytest.mark.asyncio
    async def test_generate_includes_timing(self, service):
        """generate debe incluir tiempo de generación."""
        result = await service.generate(topic="Test", platform="linkedin")

        # Con mocks puede ser 0ms, verificamos que el campo existe y es >= 0
        assert result.generation_time_ms >= 0
        assert isinstance(result.generation_time_ms, int)


class TestContentServiceUtilities:
    """Tests para métodos de utilidad."""

    @pytest.fixture
    def service(self):
        """ContentService con mocks."""
        with patch("src.services.content_service.get_settings") as mock_settings:
            mock_settings.return_value = MagicMock()

            from src.services import ContentService

            return ContentService()

    def test_get_supported_languages(self, service):
        """get_supported_languages debe retornar lista de idiomas."""
        languages = service.get_supported_languages()

        assert isinstance(languages, list)
        assert "es" in languages
        assert "en" in languages

    @pytest.mark.asyncio
    async def test_get_platform_info_valid(self, service):
        """get_platform_info debe retornar info para plataforma válida."""
        info = await service.get_platform_info("linkedin")

        assert info["platform"] == "linkedin"
        assert info["char_limit"] == 3000
        assert info["supported"] is True

    @pytest.mark.asyncio
    async def test_get_platform_info_invalid(self, service):
        """get_platform_info debe lanzar error para plataforma inválida."""
        from src.core.exceptions import InvalidPlatformError

        with pytest.raises(InvalidPlatformError):
            await service.get_platform_info("tiktok")


class TestGenerationOptions:
    """Tests para GenerationOptions."""

    def test_create_with_defaults(self):
        """Crear GenerationOptions con valores por defecto."""
        from src.services.content_service import GenerationOptions

        options = GenerationOptions(topic="Test topic válido")

        assert options.topic == "Test topic válido"
        assert options.platform == "linkedin"
        assert options.languages == ["es", "en"]
        assert options.use_rag is True
        assert options.check_quality is True

    def test_create_with_custom_values(self):
        """Crear GenerationOptions con valores personalizados."""
        from src.services.content_service import GenerationOptions

        options = GenerationOptions(
            topic="Mi tema",
            platform="twitter",
            languages=["es", "fr"],
            audience="marketers",
            use_rag=False,
            check_quality=False,
        )

        assert options.platform == "twitter"
        assert options.languages == ["es", "fr"]
        assert options.use_rag is False

    def test_invalid_topic_raises_validation_error(self):
        """Tema muy corto debe fallar validación Pydantic."""
        from src.services.content_service import GenerationOptions
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            GenerationOptions(topic="ab")

    def test_invalid_platform_raises_validation_error(self):
        """Plataforma inválida debe fallar validación Pydantic."""
        from src.services.content_service import GenerationOptions
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            GenerationOptions(topic="Tema válido", platform="tiktok")


class TestGenerationResult:
    """Tests para GenerationResult."""

    def test_create_with_defaults(self):
        """Crear GenerationResult con valores por defecto."""
        from src.services.content_service import GenerationResult

        result = GenerationResult()

        assert result.posts == {}
        assert result.success is True
        assert result.error is None
        assert isinstance(result.created_at, datetime)

    def test_to_dict_serialization(self):
        """to_dict debe serializar correctamente."""
        from src.services.content_service import GenerationResult

        result = GenerationResult(
            topic="Test",
            platform="linkedin",
            posts={"es": "Contenido en español"},
            success=True,
        )

        data = result.to_dict()

        assert isinstance(data, dict)
        assert data["topic"] == "Test"
        assert data["posts"]["es"] == "Contenido en español"
        assert "created_at" in data
