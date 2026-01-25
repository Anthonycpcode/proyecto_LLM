# tests/test_api/test_rag_router.py
"""
Tests para el router RAG.
"""
import pytest


class TestRAGSearchEndpoint:
    """Tests para GET /api/v1/rag/search"""

    def test_search_similar_success(self, client):
        """Busca posts similares correctamente."""
        response = client.get(
            "/api/v1/rag/search",
            params={"query": "Liderazgo en startups tech"},
        )

        assert response.status_code == 200
        data = response.json()

        assert "query" in data
        assert "results" in data
        assert "total_found" in data
        assert isinstance(data["results"], list)

    def test_search_similar_with_platform(self, client):
        """Busca con filtro de plataforma."""
        response = client.get(
            "/api/v1/rag/search",
            params={
                "query": "Inteligencia artificial aplicada",
                "platform": "linkedin",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["query"] == "Inteligencia artificial aplicada"

    def test_search_similar_with_limit(self, client):
        """Busca con límite de resultados."""
        response = client.get(
            "/api/v1/rag/search",
            params={"query": "Machine learning basics", "limit": 10},
        )

        assert response.status_code == 200

    def test_search_similar_short_query(self, client):
        """Rechaza query muy corta."""
        response = client.get(
            "/api/v1/rag/search",
            params={"query": "ab"},  # Menos de 3 caracteres
        )

        assert response.status_code == 422

    def test_search_similar_post_method(self, client):
        """Busca usando método POST."""
        response = client.post(
            "/api/v1/rag/search",
            json={
                "query": "Un query más largo que necesita POST para enviar cómodamente",
                "platform": "linkedin",
                "limit": 5,
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "results" in data


class TestRAGAddExampleEndpoint:
    """Tests para POST /api/v1/rag/examples"""

    def test_add_example_success(self, client):
        """Agrega un ejemplo correctamente."""
        response = client.post(
            "/api/v1/rag/examples",
            json={
                "content": "Este es un post de ejemplo exitoso sobre liderazgo tech que generó mucho engagement.",
                "platform": "linkedin",
                "topic_tags": ["liderazgo", "tech", "startup"],
                "hook_type": "story",
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert "id" in data
        assert "message" in data
        assert "synced_to_chromadb" in data

    def test_add_example_minimal(self, client):
        """Agrega ejemplo con datos mínimos."""
        response = client.post(
            "/api/v1/rag/examples",
            json={
                "content": "Post de ejemplo mínimo pero válido para el sistema RAG.",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "id" in data

    def test_add_example_with_metrics(self, client):
        """Agrega ejemplo con métricas."""
        response = client.post(
            "/api/v1/rag/examples",
            json={
                "content": "Post viral sobre startups tech que consiguió miles de interacciones.",
                "platform": "linkedin",
                "topic_tags": ["viral", "startup"],
                "metrics": {
                    "likes": 5000,
                    "comments": 300,
                    "shares": 150,
                    "impressions": 100000,
                },
            },
        )

        assert response.status_code == 200

    def test_add_example_content_too_short(self, client):
        """Rechaza contenido muy corto."""
        response = client.post(
            "/api/v1/rag/examples",
            json={"content": "Corto"},  # Menos de 10 caracteres
        )

        assert response.status_code == 422


class TestRAGStatsEndpoint:
    """Tests para GET /api/v1/rag/stats"""

    def test_get_stats_success(self, client):
        """Obtiene estadísticas del sistema RAG."""
        response = client.get("/api/v1/rag/stats")

        assert response.status_code == 200
        data = response.json()

        assert "chromadb" in data
        assert "mongodb" in data
        assert "total_examples" in data["chromadb"]
