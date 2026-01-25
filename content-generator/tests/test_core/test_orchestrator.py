# tests/test_core/test_orchestrator.py
"""
Tests para ContentOrchestrator
==============================

Verifica:
- Pipeline completo de generación
- Coordinación entre agentes
- Traducción paralela
- Integración con RAG
"""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch


class TestOrchestratorCreation:
    """Tests de inicialización del orquestador."""

    def test_create_orchestrator(self):
        """Crear ContentOrchestrator."""
        with patch("src.core.orchestrator.ContentStrategist"), patch(
            "src.core.orchestrator.ContentWriter"
        ), patch("src.core.orchestrator.Translator"), patch(
            "src.core.orchestrator.ContentMemory"
        ):

            from src.core.orchestrator import ContentOrchestrator

            orchestrator = ContentOrchestrator()

            assert hasattr(orchestrator, "strategist")
            assert hasattr(orchestrator, "writer")
            assert hasattr(orchestrator, "translator")
            assert hasattr(orchestrator, "memory")


class TestOrchestratorGeneratePost:
    """Tests del método generate_multi_language_post."""

    @pytest.fixture
    def orchestrator(self):
        """Orquestador con agentes mockeados."""
        with patch("src.core.orchestrator.ContentStrategist") as MockStrategist, patch(
            "src.core.orchestrator.ContentWriter"
        ) as MockWriter, patch(
            "src.core.orchestrator.Translator"
        ) as MockTranslator, patch(
            "src.core.orchestrator.ContentMemory"
        ) as MockMemory:

            # Mock strategist
            mock_strategist = MagicMock()
            mock_strategist.plan_content = AsyncMock(
                return_value={
                    "angle": "Test angle",
                    "hooks": ["Hook 1"],
                    "hashtags": ["#test"],
                    "cta": "CTA",
                    "tone": "profesional",
                    "key_points": [],
                }
            )
            MockStrategist.return_value = mock_strategist

            # Mock writer
            mock_writer = MagicMock()
            mock_writer.write_post = AsyncMock(return_value="Post en español")
            MockWriter.return_value = mock_writer

            # Mock translator
            mock_translator = MagicMock()
            mock_translator.translate = AsyncMock(return_value="Translated post")
            MockTranslator.return_value = mock_translator

            # Mock memory
            mock_memory = MagicMock()
            mock_memory.find_similar_posts = AsyncMock(return_value=[])
            MockMemory.return_value = mock_memory

            from src.core.orchestrator import ContentOrchestrator

            return ContentOrchestrator()

    @pytest.mark.asyncio
    async def test_generate_returns_dict(self, orchestrator):
        """generate_multi_language_post debe retornar diccionario."""
        result = await orchestrator.generate_multi_language_post(
            topic="Test Topic", platform="linkedin", languages=["es", "en"]
        )

        assert isinstance(result, dict)

    @pytest.mark.asyncio
    async def test_generate_includes_base_language(self, orchestrator):
        """Resultado debe incluir idioma base (español)."""
        result = await orchestrator.generate_multi_language_post(
            topic="Test", platform="linkedin", languages=["es", "en"]
        )

        assert "es" in result

    @pytest.mark.asyncio
    async def test_generate_includes_strategy(self, orchestrator):
        """Resultado debe incluir la estrategia usada."""
        result = await orchestrator.generate_multi_language_post(
            topic="Test", platform="linkedin"
        )

        assert "strategy" in result

    @pytest.mark.asyncio
    async def test_generate_calls_strategist(self, orchestrator):
        """Debe llamar al strategist para planificar."""
        await orchestrator.generate_multi_language_post(
            topic="IA en 2025", platform="linkedin"
        )

        orchestrator.strategist.plan_content.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_calls_writer(self, orchestrator):
        """Debe llamar al writer para escribir."""
        await orchestrator.generate_multi_language_post(
            topic="Test", platform="linkedin"
        )

        orchestrator.writer.write_post.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_calls_memory_for_rag(self, orchestrator):
        """Debe buscar posts similares en memoria."""
        await orchestrator.generate_multi_language_post(
            topic="Test Topic", platform="linkedin"
        )

        orchestrator.memory.find_similar_posts.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_translates_to_requested_languages(self, orchestrator):
        """Debe traducir a todos los idiomas solicitados (excepto base)."""
        result = await orchestrator.generate_multi_language_post(
            topic="Test", platform="linkedin", languages=["es", "en", "it", "fr"]
        )

        # Translator debe ser llamado para en, it, fr (no es)
        assert orchestrator.translator.translate.call_count == 3
