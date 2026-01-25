# tests/test_api/test_health_router.py
"""
Tests para el router de health.
"""
import pytest
from unittest.mock import patch, AsyncMock


class TestHealthEndpoint:
    """Tests para GET /api/v1/health"""

    def test_health_check_structure(self, client_no_mocks):
        """Verifica estructura del health check."""
        response = client_no_mocks.get("/api/v1/health")

        # El endpoint debería responder aunque algunos servicios fallen
        assert response.status_code == 200
        data = response.json()

        assert "status" in data
        assert "version" in data
        assert "services" in data
        assert "timestamp" in data
        assert isinstance(data["services"], list)

    def test_health_check_services_present(self, client_no_mocks):
        """Verifica que todos los servicios están presentes."""
        response = client_no_mocks.get("/api/v1/health")
        data = response.json()

        service_names = [s["name"] for s in data["services"]]

        assert "ollama" in service_names
        assert "chromadb" in service_names
        assert "mongodb" in service_names


class TestReadinessEndpoint:
    """Tests para GET /api/v1/health/ready"""

    def test_readiness_returns_status(self, client_no_mocks):
        """El readiness check responde."""
        response = client_no_mocks.get("/api/v1/health/ready")

        # Puede ser 200 o 503 dependiendo del estado de servicios
        assert response.status_code in [200, 503]
        data = response.json()

        assert "ready" in data or "detail" in data


class TestLivenessEndpoint:
    """Tests para GET /api/v1/health/live"""

    def test_liveness_always_ok(self, client_no_mocks):
        """El liveness check siempre responde OK."""
        response = client_no_mocks.get("/api/v1/health/live")

        assert response.status_code == 200
        data = response.json()

        assert data["alive"] is True


class TestRootEndpoint:
    """Tests para GET /"""

    def test_root_returns_info(self, client_no_mocks):
        """El endpoint raíz devuelve info de la API."""
        response = client_no_mocks.get("/")

        assert response.status_code == 200
        data = response.json()

        assert "name" in data
        assert "version" in data
        assert "docs" in data
        assert "endpoints" in data

    def test_root_endpoints_documented(self, client_no_mocks):
        """El endpoint raíz documenta los endpoints principales."""
        response = client_no_mocks.get("/")
        data = response.json()

        endpoints = data["endpoints"]

        assert "generate" in endpoints
        assert "health" in endpoints
