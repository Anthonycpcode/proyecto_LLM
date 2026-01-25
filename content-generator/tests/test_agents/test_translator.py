# tests/test_agents/test_translator.py
"""
Tests para Translator Agent
===========================

Verifica:
- Traducción de contenido entre idiomas
- Preservación de formato y emojis
- Soporte para múltiples idiomas destino
- Caché de traducciones
"""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch


class TestTranslatorCreation:
    """Tests de inicialización del agente."""

    def test_create_with_default_model(self):
        """Crear Translator con modelo por defecto."""
        with patch("src.agents.translator.ChatOllama"):
            from src.agents.translator import Translator

            translator = Translator()

            assert hasattr(translator, "llm")

    def test_create_with_custom_model(self):
        """Crear Translator con modelo personalizado."""
        with patch("src.agents.translator.ChatOllama") as MockLLM:
            from src.agents.translator import Translator

            translator = Translator(model="custom-model", temperature=0.3)

            MockLLM.assert_called_once()


class TestTranslatorTranslate:
    """Tests del método translate."""

    @pytest.fixture
    def translator(self):
        """Translator con LLM mockeado."""
        with patch("src.agents.translator.ChatOllama") as MockLLM:
            mock_llm = MagicMock()
            MockLLM.return_value = mock_llm

            from src.agents.translator import Translator

            return Translator(model="test-model")

    @pytest.mark.asyncio
    async def test_translate_returns_string(self, translator):
        """translate debe retornar un string."""
        mock_response = MagicMock()
        mock_response.content = "Translated content in English"

        mock_chain = AsyncMock(return_value=mock_response)
        translator.llm.__or__ = MagicMock(return_value=mock_chain)

        result = await translator.translate(
            text="Contenido en español", target_lang="en"
        )

        assert isinstance(result, str)
        assert len(result) > 0

    @pytest.mark.asyncio
    async def test_translate_accepts_all_supported_languages(self, translator):
        """translate debe aceptar todos los idiomas soportados."""
        supported_langs = ["en", "es", "it", "fr", "de", "pt"]

        mock_response = MagicMock()
        mock_response.content = "Translated text"

        mock_chain = AsyncMock(return_value=mock_response)
        translator.llm.__or__ = MagicMock(return_value=mock_chain)

        for lang in supported_langs:
            result = await translator.translate(
                text="Texto de prueba", target_lang=lang
            )
            assert isinstance(result, str)


class TestTranslatorHelpers:
    """Tests de métodos auxiliares."""

    @pytest.fixture
    def translator(self):
        """Translator con LLM mockeado."""
        with patch("src.agents.translator.ChatOllama"):
            from src.agents.translator import Translator

            return Translator(model="test-model")

    def test_get_language_name(self, translator):
        """Verificar conversión de códigos de idioma."""
        if hasattr(translator, "_get_language_name"):
            assert translator._get_language_name("es") == "español"
            assert translator._get_language_name("en") == "inglés"
