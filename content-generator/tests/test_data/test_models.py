# tests/test_data/test_models.py
"""
Tests para Modelos de Datos (Pydantic)
======================================

Verifica:
- Creación correcta de modelos con validación
- Valores por defecto
- Enums y tipos especiales
- Serialización/Deserialización
"""
import pytest
from datetime import datetime, timezone


class TestExamplePostModel:
    """Tests para el modelo ExamplePost."""

    def test_create_with_minimal_fields(self):
        """Crear ExamplePost solo con campos requeridos."""
        from src.data.models.post_models import ExamplePost

        post = ExamplePost(content="Contenido mínimo de prueba", platform="linkedin")

        assert post.content == "Contenido mínimo de prueba"
        assert post.platform == "linkedin"

    def test_default_language_is_spanish(self):
        """El idioma por defecto debe ser español."""
        from src.data.models.post_models import ExamplePost

        post = ExamplePost(content="Contenido de prueba válido", platform="linkedin")

        assert post.language == "es"

    def test_default_tone_is_profesional(self):
        """El tono por defecto debe ser profesional."""
        from src.data.models.post_models import ExamplePost

        post = ExamplePost(content="Contenido de prueba válido", platform="linkedin")

        assert post.tone == "profesional"

    def test_default_embedding_synced_is_false(self):
        """embedding_synced debe ser False por defecto."""
        from src.data.models.post_models import ExamplePost

        post = ExamplePost(content="Contenido de prueba válido", platform="linkedin")

        assert post.embedding_synced is False

    def test_default_topic_tags_is_empty(self):
        """topic_tags debe ser lista vacía por defecto."""
        from src.data.models import ExamplePost

        post = ExamplePost(content="Contenido de prueba válido", platform="linkedin")

        assert post.topic_tags == []

    def test_create_with_all_fields(self, sample_example_post_data):
        """Crear ExamplePost con todos los campos."""
        from src.data.models import ExamplePost, PostMetrics, HookType

        post = ExamplePost(
            content=sample_example_post_data["content"],
            platform=sample_example_post_data["platform"],
            language=sample_example_post_data["language"],
            hook_type=HookType.QUESTION,
            topic_tags=sample_example_post_data["topic_tags"],
            author=sample_example_post_data["author"],
            tone=sample_example_post_data["tone"],
            metrics=PostMetrics(**sample_example_post_data["metrics"]),
        )

        assert post.hook_type == HookType.QUESTION
        assert "inteligencia-artificial" in post.topic_tags
        assert post.author == "Test Author"

    def test_post_with_metrics(self):
        """ExamplePost con métricas completas."""
        from src.data.models import ExamplePost, PostMetrics

        metrics = PostMetrics(
            likes=200, comments=50, shares=30, impressions=10000, engagement_rate=2.8
        )

        post = ExamplePost(
            content="Post con métricas", platform="linkedin", metrics=metrics
        )

        assert post.metrics.likes == 200
        assert post.metrics.engagement_rate == 2.8


class TestPostMetricsModel:
    """Tests para el modelo PostMetrics."""

    def test_create_with_all_values(self):
        """Crear PostMetrics con todos los valores."""
        from src.data.models import PostMetrics

        metrics = PostMetrics(
            likes=150, comments=30, shares=15, impressions=8000, engagement_rate=2.44
        )

        assert metrics.likes == 150
        assert metrics.comments == 30
        assert metrics.shares == 15
        assert metrics.impressions == 8000
        assert metrics.engagement_rate == 2.44

    def test_default_values_are_zero(self):
        """Todos los valores por defecto deben ser 0."""
        from src.data.models import PostMetrics

        metrics = PostMetrics()

        assert metrics.likes == 0
        assert metrics.comments == 0
        assert metrics.shares == 0
        assert metrics.impressions == 0
        assert metrics.engagement_rate == 0.0

    def test_partial_metrics(self):
        """PostMetrics con solo algunos valores."""
        from src.data.models import PostMetrics

        metrics = PostMetrics(likes=100, comments=20)

        assert metrics.likes == 100
        assert metrics.comments == 20
        assert metrics.shares == 0  # default


class TestHookTypeEnum:
    """Tests para el enum HookType."""

    def test_all_hook_types_exist(self):
        """Verificar que existen todos los tipos de hook."""
        from src.data.models import HookType

        expected = [
            "QUESTION",
            "STATISTIC",
            "STORY",
            "CONTROVERSIAL",
            "LIST",
            "QUOTE",
            "CHALLENGE",
            "NEWS",
            "CURIOSITY",
            "HOWTO",
        ]

        for hook_name in expected:
            assert hasattr(HookType, hook_name), f"Falta HookType.{hook_name}"

    def test_hook_type_values_are_lowercase(self):
        """Los valores de HookType deben ser lowercase."""
        from src.data.models import HookType

        assert HookType.QUESTION.value == "question"
        assert HookType.STORY.value == "story"
        assert HookType.STATISTIC.value == "statistic"

    def test_hook_type_from_string(self):
        """Crear HookType desde string."""
        from src.data.models import HookType

        hook = HookType("question")

        assert hook == HookType.QUESTION


class TestPerformanceTierEnum:
    """Tests para el enum PerformanceTier."""

    def test_all_tiers_exist(self):
        """Verificar que existen todos los niveles."""
        from src.data.models import PerformanceTier

        expected = ["LOW", "MEDIUM", "HIGH", "VIRAL"]

        for tier_name in expected:
            assert hasattr(PerformanceTier, tier_name)

    def test_tier_values(self):
        """Verificar valores de tiers."""
        from src.data.models import PerformanceTier

        assert PerformanceTier.LOW.value == "low"
        assert PerformanceTier.VIRAL.value == "viral"


class TestGeneratedPostModel:
    """Tests para el modelo GeneratedPost."""

    def test_create_generated_post(self, sample_generated_post_data):
        """Crear GeneratedPost con datos de ejemplo."""
        from src.data.models import GeneratedPost

        post = GeneratedPost(**sample_generated_post_data)

        assert post.content == sample_generated_post_data["content"]
        assert post.platform == "linkedin"
        assert "es" in post.translations
        assert "en" in post.translations

    def test_generated_post_defaults(self):
        """Verificar valores por defecto de GeneratedPost."""
        from src.data.models import GeneratedPost

        post = GeneratedPost(
            content="Contenido de prueba generado válido", platform="linkedin"
        )

        assert post.base_language == "es"
        assert post.translations == {}
        assert post.quality_score is None


class TestPostAnalyticsModel:
    """Tests para el modelo PostAnalytics."""

    def test_create_analytics(self):
        """Crear PostAnalytics con valores."""
        from src.data.models import PostAnalytics

        analytics = PostAnalytics(
            period="last_30_days",
            total_examples=100,
            avg_engagement_rate=3.5,
            total_likes=5000,
            total_comments=1000,
        )

        assert analytics.period == "last_30_days"
        assert analytics.total_examples == 100
        assert analytics.avg_engagement_rate == 3.5

    def test_analytics_defaults(self):
        """Verificar valores por defecto de analytics."""
        from src.data.models import PostAnalytics

        analytics = PostAnalytics(period="all_time")

        assert analytics.total_examples == 0
        assert analytics.avg_engagement_rate == 0.0
        assert analytics.total_likes == 0
