# api/v1/routers/health.py
"""
Health Router - Endpoints de Estado del Sistema
=================================================

Endpoints:
- GET /health: Estado general del sistema
- GET /health/ready: Readiness check (para k8s/containers)
- GET /health/live: Liveness check (para k8s/containers)
"""
import asyncio
import time
from typing import Literal

from fastapi import APIRouter, HTTPException
from loguru import logger
import httpx

from api.v1.schemas import HealthResponse, ServiceStatus
from src.core.config import get_settings


router = APIRouter(prefix="/health", tags=["Health"])


# ============================================================
# HELPERS
# ============================================================


async def check_ollama() -> ServiceStatus:
    """Verifica el estado de Ollama."""
    start = time.time()

    try:
        # Ollama corre en localhost:11434 por defecto
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get("http://localhost:11434")
            latency = (time.time() - start) * 1000

            if response.status_code == 200:
                return ServiceStatus(
                    name="ollama",
                    status="healthy",
                    latency_ms=round(latency, 2),
                )
            else:
                return ServiceStatus(
                    name="ollama",
                    status="degraded",
                    latency_ms=round(latency, 2),
                    message=f"HTTP {response.status_code}",
                )
    except httpx.TimeoutException:
        return ServiceStatus(
            name="ollama",
            status="unhealthy",
            message="Timeout al conectar",
        )
    except Exception as e:
        return ServiceStatus(
            name="ollama",
            status="unhealthy",
            message=str(e),
        )


async def check_chromadb() -> ServiceStatus:
    """Verifica el estado de ChromaDB."""
    settings = get_settings()
    start = time.time()

    try:
        # ChromaDB es local, verificamos que podemos crear cliente
        import chromadb

        client = chromadb.PersistentClient(path=settings.rag.chroma_db_dir)
        _ = client.list_collections()
        latency = (time.time() - start) * 1000

        return ServiceStatus(
            name="chromadb",
            status="healthy",
            latency_ms=round(latency, 2),
        )
    except Exception as e:
        return ServiceStatus(
            name="chromadb",
            status="unhealthy",
            message=str(e),
        )


async def check_mongodb() -> ServiceStatus:
    """Verifica el estado de MongoDB."""
    settings = get_settings()
    start = time.time()

    try:
        from motor.motor_asyncio import AsyncIOMotorClient

        client = AsyncIOMotorClient(
            settings.mongodb.uri,
            serverSelectionTimeoutMS=5000,
        )

        # Ping al servidor
        await client.admin.command("ping")
        latency = (time.time() - start) * 1000

        client.close()

        return ServiceStatus(
            name="mongodb",
            status="healthy",
            latency_ms=round(latency, 2),
        )
    except Exception as e:
        return ServiceStatus(
            name="mongodb",
            status="unhealthy",
            message=str(e),
        )


def determine_overall_status(
    services: list[ServiceStatus],
) -> Literal["healthy", "degraded", "unhealthy"]:
    """Determina el estado general basado en los servicios."""
    statuses = [s.status for s in services]

    if all(s == "healthy" for s in statuses):
        return "healthy"
    elif any(s == "unhealthy" for s in statuses):
        return "unhealthy"
    else:
        return "degraded"


# ============================================================
# ENDPOINTS
# ============================================================


@router.get(
    "",
    response_model=HealthResponse,
    summary="Estado general del sistema",
    description="""
    Verifica el estado de todos los servicios del sistema:
    - **Ollama**: LLM para generación de contenido
    - **ChromaDB**: Sistema RAG para búsqueda semántica
    - **MongoDB**: Base de datos para persistencia
    
    Estados posibles:
    - `healthy`: Todos los servicios funcionando
    - `degraded`: Algunos servicios con problemas menores
    - `unhealthy`: Servicios críticos no disponibles
    """,
)
async def health_check() -> HealthResponse:
    """Verifica el estado de todos los servicios."""

    logger.debug("🏥 Health check solicitado")

    # Verificar servicios en paralelo
    services = await asyncio.gather(
        check_ollama(),
        check_chromadb(),
        check_mongodb(),
    )

    overall_status = determine_overall_status(services)

    return HealthResponse(
        status=overall_status,
        version="1.0.0",
        services=list(services),
    )


@router.get(
    "/ready",
    summary="Readiness check",
    description="Verifica si la aplicación está lista para recibir tráfico.",
)
async def readiness_check() -> dict:
    """Readiness probe para Kubernetes/containers."""

    # Verificar servicios críticos
    ollama = await check_ollama()
    mongodb = await check_mongodb()

    if ollama.status == "unhealthy" or mongodb.status == "unhealthy":
        raise HTTPException(
            status_code=503,
            detail={
                "ready": False,
                "services": {
                    "ollama": ollama.status,
                    "mongodb": mongodb.status,
                },
            },
        )

    return {
        "ready": True,
        "services": {
            "ollama": ollama.status,
            "mongodb": mongodb.status,
        },
    }


@router.get(
    "/live",
    summary="Liveness check",
    description="Verifica si la aplicación está viva (para restart automático).",
)
async def liveness_check() -> dict:
    """Liveness probe para Kubernetes/containers."""
    return {"alive": True}
