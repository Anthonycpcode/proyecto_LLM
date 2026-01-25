# tests/test_agents/test_quality_checker.py
"""
Tests para QualityChecker Agent
===============================

Verifica:
- Evaluación de calidad de contenido
- Verificaciones básicas (longitud, hashtags, emojis)
- Parsing de respuestas del LLM
- Generación de reportes de calidad
"""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch


class TestQualityCheckerCreation:
    """Tests de inicialización del agente."""

    def test_create_with_defaults(self):
        """Crear QualityChecker con valores por defecto."""
        with patch("src.agents.quality_checker.ChatOllama"):
            from src.agents.quality_checker import QualityChecker

            checker = QualityChecker()

            assert hasattr(checker, "llm")
            assert checker.min_quality_score == 7.0

    def test_create_with_custom_min_score(self):
        """Crear QualityChecker con score mínimo personalizado."""
        with patch("src.agents.quality_checker.ChatOllama"):
            from src.agents.quality_checker import QualityChecker

            checker = QualityChecker(min_quality_score=8.0)

            assert checker.min_quality_score == 8.0


class TestQualityCheckerBasicChecks:
    """Tests de verificaciones básicas (sin LLM)."""

    @pytest.fixture
    def checker(self):
        """QualityChecker con LLM mockeado."""
        with patch("src.agents.quality_checker.ChatOllama"):
            from src.agents.quality_checker import QualityChecker

            return QualityChecker()

    def test_detect_content_too_long_linkedin(self, checker):
        """Detectar contenido que excede límite de LinkedIn."""
        long_content = "A" * 3500  # Más de 3000 chars

        issues = checker._basic_checks(long_content, "linkedin")

        assert any("Excede límite" in issue for issue in issues)

    def test_detect_content_too_long_twitter(self, checker):
        """Detectar contenido que excede límite de Twitter."""
        long_content = "A" * 300  # Más de 280 chars

        issues = checker._basic_checks(long_content, "twitter")

        assert any("Excede límite" in issue for issue in issues)

    def test_detect_content_too_short(self, checker):
        """Detectar contenido muy corto."""
        short_content = "Hola"  # Menos de 50 chars

        issues = checker._basic_checks(short_content, "linkedin")

        assert any("muy corto" in issue for issue in issues)

    def test_detect_too_many_hashtags_linkedin(self, checker):
        """Detectar exceso de hashtags para LinkedIn."""
        content = "#a #b #c #d #e #f #g #h contenido"  # 8 hashtags

        issues = checker._basic_checks(content, "linkedin")

        assert any("Demasiados hashtags" in issue for issue in issues)

    def test_detect_missing_emojis(self, checker):
        """Detectar falta de emojis."""
        content = "Contenido sin emojis para engagement" + " " * 50

        issues = checker._basic_checks(content, "linkedin")

        assert any("Sin emojis" in issue for issue in issues)

    def test_valid_content_no_issues(self, checker):
        """Contenido válido no debe tener issues básicos."""
        content = """¿Sabías que la IA está transformando todo? 🚀

        Este es un post con contenido suficiente y emojis.
        Tiene hashtags moderados.
        
        #IA #Tech #Innovation"""

        issues = checker._basic_checks(content, "linkedin")

        # No debe haber issues de longitud o emojis
        assert not any("muy corto" in issue for issue in issues)
        assert not any("Sin emojis" in issue for issue in issues)


class TestQualityCheckerCheckQuality:
    """Tests del método check_quality."""

    @pytest.fixture
    def checker(self):
        """QualityChecker con LLM mockeado."""
        with patch("src.agents.quality_checker.ChatOllama") as MockLLM:
            mock_llm = MagicMock()
            MockLLM.return_value = mock_llm

            from src.agents.quality_checker import QualityChecker

            return QualityChecker()

    @pytest.mark.asyncio
    async def test_check_quality_returns_report(self, checker, sample_post_content):
        """check_quality debe retornar QualityReport."""
        mock_response = MagicMock()
        mock_response.content = """
        SCORE: 8
        ENGAGEMENT: alto
        ISSUES: 
        SUGGESTIONS: Agregar más datos
        """

        mock_chain = AsyncMock(return_value=mock_response)
        checker.llm.__or__ = MagicMock(return_value=mock_chain)

        result = await checker.check_quality(
            content=sample_post_content, platform="linkedin"
        )

        from src.agents.quality_checker import QualityReport

        assert isinstance(result, QualityReport)
        assert hasattr(result, "score")
        assert hasattr(result, "passed")


class TestQualityReportDataclass:
    """Tests para QualityReport dataclass."""

    def test_create_quality_report(self):
        """Crear QualityReport con todos los campos."""
        from src.agents.quality_checker import QualityReport

        report = QualityReport(
            score=8.5,
            passed=True,
            issues=[],
            suggestions=["Mejorar CTA"],
            readability_score=8.0,
            engagement_potential="high",
        )

        assert report.score == 8.5
        assert report.passed is True
        assert report.engagement_potential == "high"

    def test_quality_report_with_issues(self):
        """QualityReport puede tener issues."""
        from src.agents.quality_checker import QualityReport

        report = QualityReport(
            score=5.0,
            passed=False,
            issues=["Muy largo", "Sin CTA"],
            suggestions=["Acortar", "Añadir CTA"],
            readability_score=6.0,
            engagement_potential="low",
        )

        assert len(report.issues) == 2
        assert not report.passed
