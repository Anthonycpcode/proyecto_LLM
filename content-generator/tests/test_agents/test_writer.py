# tests/test_agents/test_writer.py
"""
Tests para ContentWriter Agent
==============================

Verifica:
- Generación de posts basados en estrategia
- Uso correcto de ejemplos RAG
- Limpieza de output del LLM (DeepSeek)
- Posts de fallback ante errores
"""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch


class TestContentWriterCreation:
    """Tests de inicialización del agente."""

    def test_create_with_default_model(self):
        """Crear ContentWriter con modelo por defecto."""
        with patch("src.agents.content_writer.ChatOllama"):
            from src.agents.content_writer import ContentWriter

            writer = ContentWriter()

            assert hasattr(writer, "llm")

    def test_create_with_custom_parameters(self):
        """Crear ContentWriter con parámetros personalizados."""
        with patch("src.agents.content_writer.ChatOllama") as MockLLM:
            from src.agents.content_writer import ContentWriter

            writer = ContentWriter(
                model="deepseek-r1:7b", temperature=0.9, num_ctx=8192
            )

            MockLLM.assert_called_once()
            call_kwargs = MockLLM.call_args[1]
            assert call_kwargs["model"] == "deepseek-r1:7b"
            assert call_kwargs["temperature"] == 0.9


class TestContentWriterWritePost:
    """Tests del método write_post."""

    @pytest.fixture
    def writer(self):
        """ContentWriter con LLM mockeado."""
        with patch("src.agents.content_writer.ChatOllama") as MockLLM:
            mock_llm = MagicMock()
            MockLLM.return_value = mock_llm

            from src.agents.content_writer import ContentWriter

            return ContentWriter(model="test-model")

    @pytest.mark.asyncio
    async def test_write_post_returns_string(self, writer, sample_strategy):
        """write_post debe retornar un string."""
        mock_response = MagicMock()
        mock_response.content = "Post de prueba generado correctamente."

        mock_chain = AsyncMock(return_value=mock_response)
        writer.llm.__or__ = MagicMock(return_value=mock_chain)

        result = await writer.write_post(strategy=sample_strategy, language="es")

        assert isinstance(result, str)
        assert len(result) > 0

    @pytest.mark.asyncio
    async def test_write_post_uses_examples(self, writer, sample_strategy):
        """write_post debe aceptar ejemplos RAG."""
        mock_response = MagicMock()
        mock_response.content = "Post inspirado en ejemplos."

        mock_chain = AsyncMock(return_value=mock_response)
        writer.llm.__or__ = MagicMock(return_value=mock_chain)

        examples = [
            {"content": "Ejemplo 1", "platform": "linkedin"},
            {"content": "Ejemplo 2", "platform": "linkedin"},
        ]

        result = await writer.write_post(
            strategy=sample_strategy, language="es", examples=examples
        )

        assert isinstance(result, str)


class TestContentWriterHelpers:
    """Tests de métodos auxiliares."""

    @pytest.fixture
    def writer(self):
        """ContentWriter con LLM mockeado."""
        with patch("src.agents.content_writer.ChatOllama"):
            from src.agents.content_writer import ContentWriter

            return ContentWriter(model="test-model")

    def test_clean_deepseek_output_removes_think_tags(self, writer):
        """_clean_deepseek_output debe remover etiquetas <think>."""
        dirty_content = "<think>Razonando...</think>Post limpio"

        clean = writer._clean_deepseek_output(dirty_content)

        assert "<think>" not in clean
        assert "Post limpio" in clean

    def test_get_language_name_spanish(self, writer):
        """_get_language_name debe convertir códigos correctamente."""
        assert writer._get_language_name("es") == "español"
        assert writer._get_language_name("en") == "inglés"
        assert writer._get_language_name("it") == "italiano"
        assert writer._get_language_name("fr") == "francés"

    def test_get_language_name_unknown_returns_spanish(self, writer):
        """Idioma desconocido retorna español por defecto."""
        assert writer._get_language_name("xx") == "español"

    def test_create_fallback_post_returns_content(self, writer, sample_strategy):
        """_create_fallback_post debe generar contenido de respaldo."""
        fallback = writer._create_fallback_post(sample_strategy, "es")

        assert isinstance(fallback, str)
        assert len(fallback) > 0


class TestWrittenPostModel:
    """Tests para el modelo WrittenPost."""

    def test_create_written_post(self):
        """Crear WrittenPost con campos básicos."""
        from src.agents.content_writer import WrittenPost

        post = WrittenPost(content="Contenido del post")

        assert post.content == "Contenido del post"
        assert post.word_count == 0  # default
        assert post.emoji_usage == []  # default
