# api/v1/schemas.py
"""
Pydantic Schemas para la API v1
===============================

Define los modelos de request/response para todos los endpoints.
Separados de los modelos de dominio (src/data/models) para flexibilidad.
"""
from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field


# ============================================================
# CONTENT GENERATION
# ============================================================


class ContentGenerateRequest(BaseModel):
    """Request para generar contenido."""

    topic: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Tema del post a generar",
        json_schema_extra={
            "example": "Cómo la IA está transformando el trabajo remoto"
        },
    )
    platform: Literal["linkedin", "twitter", "instagram"] = Field(
        default="linkedin",
        description="Plataforma destino",
    )
    languages: list[str] = Field(
        default=["es", "en"],
        description="Idiomas para traducción",
        json_schema_extra={"example": ["es", "en", "it"]},
    )
    audience: str = Field(
        default="profesionales tech",
        description="Audiencia objetivo",
    )

    # Opciones del pipeline
    use_rag: bool = Field(
        default=True,
        description="Usar RAG para encontrar ejemplos similares",
    )
    check_quality: bool = Field(
        default=True,
        description="Validar calidad del contenido generado",
    )
    auto_improve: bool = Field(
        default=True,
        description="Mejorar automáticamente si no pasa calidad",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "topic": "5 lecciones de liderazgo que aprendí en startups",
                "platform": "linkedin",
                "languages": ["es", "en"],
                "audience": "founders y managers",
                "use_rag": True,
                "check_quality": True,
            }
        }


class QualityReportResponse(BaseModel):
    """Reporte de calidad del contenido."""

    score: float = Field(..., ge=0, le=10, description="Puntuación de calidad (0-10)")
    passed: bool = Field(..., description="Si pasó el umbral mínimo de calidad")
    issues: list[str] = Field(default_factory=list, description="Problemas detectados")
    suggestions: list[str] = Field(
        default_factory=list, description="Sugerencias de mejora"
    )
    conclusions: list[str] = Field(
        default_factory=list, description="Conclusiones del análisis"
    )


class ContentGenerateResponse(BaseModel):
    """Response de generación de contenido."""

    # Contenido generado
    posts: dict[str, str] = Field(
        ...,
        description="Posts generados por idioma",
        json_schema_extra={
            "example": {"es": "Post en español...", "en": "Post in English..."}
        },
    )

    # Metadatos
    topic: str = Field(..., description="Tema original")
    platform: str = Field(..., description="Plataforma destino")
    base_language: str = Field(default="es", description="Idioma base de generación")

    # Pipeline info
    strategy: dict = Field(default_factory=dict, description="Estrategia utilizada")
    quality: Optional[QualityReportResponse] = Field(
        None, description="Reporte de calidad"
    )
    rag_examples_count: int = Field(default=0, description="Ejemplos RAG utilizados")

    # Performance
    generation_time_ms: int = Field(..., description="Tiempo de generación en ms")

    # Estado
    success: bool = Field(default=True, description="Si la generación fue exitosa")
    warnings: list[str] = Field(default_factory=list, description="Advertencias")

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ContentGetResponse(BaseModel):
    """Response para obtener un post generado."""

    id: str = Field(..., description="ID del post")
    content: str = Field(..., description="Contenido principal")
    platform: str = Field(..., description="Plataforma")
    base_language: str = Field(default="es", description="Idioma base")
    translations: dict[str, str] = Field(
        default_factory=dict, description="Traducciones"
    )
    strategy: dict = Field(default_factory=dict, description="Estrategia usada")
    quality_score: Optional[float] = Field(None, description="Puntuación de calidad")
    status: str = Field(default="draft", description="Estado del post")
    created_at: datetime = Field(..., description="Fecha de creación")


# ============================================================
# RAG ENDPOINTS
# ============================================================


class RAGSearchRequest(BaseModel):
    """Request para búsqueda RAG."""

    query: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Texto de búsqueda",
    )
    platform: Optional[str] = Field(
        None,
        description="Filtrar por plataforma",
    )
    limit: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Número máximo de resultados",
    )


class RAGSearchResult(BaseModel):
    """Un resultado de búsqueda RAG."""

    content: str = Field(..., description="Contenido del post")
    platform: str = Field(..., description="Plataforma")
    similarity_score: float = Field(..., description="Score de similitud (0-1)")
    topic_tags: list[str] = Field(default_factory=list, description="Tags del tema")
    hook_type: Optional[str] = Field(None, description="Tipo de hook")
    engagement_rate: Optional[float] = Field(None, description="Tasa de engagement")


class RAGSearchResponse(BaseModel):
    """Response de búsqueda RAG."""

    query: str = Field(..., description="Query original")
    results: list[RAGSearchResult] = Field(..., description="Resultados encontrados")
    total_found: int = Field(..., description="Total de resultados")


class RAGAddExampleRequest(BaseModel):
    """Request para agregar un ejemplo al RAG."""

    content: str = Field(
        ...,
        min_length=10,
        max_length=5000,
        description="Contenido del post de ejemplo",
    )
    platform: str = Field(
        default="linkedin",
        description="Plataforma del post",
    )
    topic_tags: list[str] = Field(
        default_factory=list,
        description="Tags del tema",
    )
    hook_type: Optional[str] = Field(
        None,
        description="Tipo de hook (question, statistic, story, etc.)",
    )
    metrics: Optional[dict] = Field(
        None,
        description="Métricas de engagement (likes, comments, shares, impressions)",
    )


class RAGAddExampleResponse(BaseModel):
    """Response de agregar ejemplo."""

    id: str = Field(..., description="ID del ejemplo agregado")
    message: str = Field(default="Ejemplo agregado exitosamente")
    synced_to_chromadb: bool = Field(
        default=True, description="Si se sincronizó a ChromaDB"
    )


# ============================================================
# HEALTH CHECK
# ============================================================


class ServiceStatus(BaseModel):
    """Estado de un servicio individual."""

    name: str = Field(..., description="Nombre del servicio")
    status: Literal["healthy", "degraded", "unhealthy"] = Field(
        ..., description="Estado del servicio"
    )
    latency_ms: Optional[float] = Field(None, description="Latencia en ms")
    message: Optional[str] = Field(None, description="Mensaje adicional")


class HealthResponse(BaseModel):
    """Response del health check."""

    status: Literal["healthy", "degraded", "unhealthy"] = Field(
        ..., description="Estado general del sistema"
    )
    version: str = Field(default="1.0.0", description="Versión de la API")
    services: list[ServiceStatus] = Field(..., description="Estado de cada servicio")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "services": [
                    {"name": "ollama", "status": "healthy", "latency_ms": 45.2},
                    {"name": "chromadb", "status": "healthy", "latency_ms": 12.5},
                    {"name": "mongodb", "status": "healthy", "latency_ms": 8.3},
                ],
                "timestamp": "2024-01-15T10:30:00Z",
            }
        }


# ============================================================
# ERROR RESPONSES
# ============================================================


class ErrorDetail(BaseModel):
    """Detalle de un error."""

    field: Optional[str] = Field(None, description="Campo con error")
    message: str = Field(..., description="Mensaje de error")


class ErrorResponse(BaseModel):
    """Response de error estándar."""

    error: str = Field(..., description="Tipo de error")
    message: str = Field(..., description="Mensaje descriptivo")
    details: list[ErrorDetail] = Field(
        default_factory=list, description="Detalles adicionales"
    )
    request_id: Optional[str] = Field(
        None, description="ID de la request para tracking"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "error": "ValidationError",
                "message": "El tema debe tener al menos 3 caracteres",
                "details": [{"field": "topic", "message": "min_length is 3"}],
            }
        }
