# tests/test_api/test_content_router.py
"""
Tests para el router de contenido.
"""
import pytest


class TestGenerateEndpoint:
    """Tests para POST /api/v1/content/generate"""

    def test_generate_content_success(self, client):
        """Genera contenido correctamente."""
        response = client.post(
            "/api/v1/content/generate",
            json={
                "topic": "5 lecciones de liderazgo en startups",
                "platform": "linkedin",
                "languages": ["es", "en"],
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert data["success"] is True
        assert "posts" in data
        assert "es" in data["posts"]
        assert "en" in data["posts"]
        assert data["platform"] == "linkedin"
        assert "generation_time_ms" in data

    def test_generate_content_with_quality(self, client):
        """Incluye reporte de calidad."""
        response = client.post(
            "/api/v1/content/generate",
            json={
                "topic": "Automatización con IA",
                "platform": "linkedin",
                "check_quality": True,
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert data["quality"] is not None
        assert "score" in data["quality"]
        assert "passed" in data["quality"]

    def test_generate_content_minimal_request(self, client):
        """Funciona con request mínima (solo topic)."""
        response = client.post(
            "/api/v1/content/generate",
            json={"topic": "Machine Learning para principiantes"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_generate_content_twitter(self, client):
        """Genera para Twitter/X."""
        response = client.post(
            "/api/v1/content/generate",
            json={
                "topic": "Hot take sobre IA",
                "platform": "twitter",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["platform"] == "twitter"

    def test_generate_content_instagram(self, client):
        """Genera para Instagram."""
        response = client.post(
            "/api/v1/content/generate",
            json={
                "topic": "Tips de productividad",
                "platform": "instagram",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["platform"] == "instagram"

    def test_generate_content_invalid_topic_short(self, client):
        """Rechaza topic muy corto."""
        response = client.post(
            "/api/v1/content/generate",
            json={"topic": "ab"},  # Menos de 3 caracteres
        )

        assert response.status_code == 422  # Validation error

    def test_generate_content_invalid_platform(self, client):
        """Rechaza plataforma inválida."""
        response = client.post(
            "/api/v1/content/generate",
            json={
                "topic": "Tema válido de prueba",
                "platform": "tiktok",  # No soportada
            },
        )

        assert response.status_code == 422

    def test_generate_content_multiple_languages(self, client):
        """Genera en múltiples idiomas."""
        response = client.post(
            "/api/v1/content/generate",
            json={
                "topic": "El futuro del trabajo remoto",
                "languages": ["es", "en", "it", "fr"],
            },
        )

        assert response.status_code == 200
        data = response.json()
        # El mock devuelve es y en, pero la request es válida
        assert data["success"] is True


class TestGetContentEndpoint:
    """Tests para GET /api/v1/content/{post_id}"""

    def test_get_content_success(self, client):
        """Obtiene un post por ID."""
        response = client.get("/api/v1/content/post-123")

        assert response.status_code == 200
        data = response.json()

        assert data["id"] == "post-123"
        assert "content" in data
        assert "platform" in data
        assert "created_at" in data

    def test_get_content_not_found(self, client, mock_generated_repository):
        """Retorna 404 para post inexistente."""
        mock_generated_repository.get_by_id.return_value = None

        response = client.get("/api/v1/content/nonexistent-id")

        assert response.status_code == 404
        data = response.json()
        assert "error" in data["detail"]


class TestListContentEndpoint:
    """Tests para GET /api/v1/content/"""

    def test_list_content_default(self, client):
        """Lista posts con parámetros default."""
        response = client.get("/api/v1/content/")

        assert response.status_code == 200
        data = response.json()

        assert isinstance(data, list)

    def test_list_content_with_filters(self, client):
        """Lista posts con filtros."""
        response = client.get(
            "/api/v1/content/",
            params={"status": "draft", "platform": "linkedin", "limit": 10},
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_list_content_limit_validation(self, client):
        """Valida límite máximo de resultados."""
        response = client.get("/api/v1/content/", params={"limit": 200})

        # Debería fallar validación (max 100)
        assert response.status_code == 422
