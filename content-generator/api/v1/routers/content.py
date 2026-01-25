# api/v1/routers/content.py
"""
Content Router - Endpoints de Generación de Contenido
======================================================

Endpoints:
- POST /content/generate: Genera contenido multi-idioma
- GET /content/{post_id}: Obtiene un post generado por ID
- GET /content/recent: Lista posts recientes
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from loguru import logger

from api.v1.schemas import (
    ContentGenerateRequest,
    ContentGenerateResponse,
    ContentGetResponse,
    QualityReportResponse,
    ErrorResponse,
)
from src.services.content_service import ContentService
from src.core.exceptions import (
    ContentGeneratorError,
    LLMConnectionError,
    InvalidPlatformError,
    InvalidTopicError,
    UnsupportedLanguageError,
)
from api.v1.dependencies import get_content_service, get_generated_repository


router = APIRouter(prefix="/content", tags=["Content Generation"])


# ============================================================
# ENDPOINTS
# ============================================================


@router.post(
    "/generate",
    response_model=ContentGenerateResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Datos de entrada inválidos"},
        503: {"model": ErrorResponse, "description": "Servicio no disponible (Ollama)"},
        500: {"model": ErrorResponse, "description": "Error interno"},
    },
    summary="Genera contenido multi-idioma",
    description="""
    Genera un post optimizado para la plataforma especificada.
    
    El pipeline incluye:
    1. **Estrategia**: Define hook, estructura y llamada a la acción
    2. **RAG**: Busca ejemplos similares exitosos para inspiración
    3. **Escritura**: Genera el contenido con el LLM
    4. **Calidad**: Valida y mejora si es necesario
    5. **Traducción**: Traduce a los idiomas solicitados
    
    Plataformas soportadas: linkedin, twitter, instagram
    Idiomas soportados: es, en, it, fr, pt, de
    """,
)
async def generate_content(
    request: ContentGenerateRequest,
    service: ContentService = Depends(get_content_service),
) -> ContentGenerateResponse:
    """Genera contenido multi-idioma optimizado para redes sociales."""

    logger.info(
        f"🚀 Generando contenido: topic='{request.topic}', platform={request.platform}"
    )

    try:
        # Generar contenido pasando parámetros individuales
        result = await service.generate(
            topic=request.topic,
            platform=request.platform,
            languages=request.languages,
            audience=request.audience,
            use_rag=request.use_rag,
            check_quality=request.check_quality,
            auto_improve=request.auto_improve,
        )

        # Convertir resultado a response
        quality_response = None
        if result.quality:
            quality_response = QualityReportResponse(
                score=result.quality.score,
                passed=result.quality.passed,
                issues=result.quality.issues,
                suggestions=result.quality.suggestions,
                conclusions=result.quality.conclusions,
            )

        return ContentGenerateResponse(
            posts=result.posts,
            topic=result.topic,
            platform=result.platform,
            base_language=result.base_language,
            strategy=result.strategy,
            quality=quality_response,
            rag_examples_count=result.rag_examples_count,
            generation_time_ms=result.generation_time_ms,
            success=result.success,
            warnings=result.warnings,
            created_at=result.created_at,
        )

    except LLMConnectionError as e:
        logger.error(f"❌ Ollama no disponible: {e}")
        raise HTTPException(
            status_code=503,
            detail={
                "error": "LLMConnectionError",
                "message": str(e),
                "details": e.details,
            },
        )
    except (InvalidPlatformError, InvalidTopicError, UnsupportedLanguageError) as e:
        logger.warning(f"⚠️ Validación fallida: {e}")
        raise HTTPException(
            status_code=400,
            detail={
                "error": e.__class__.__name__,
                "message": str(e),
                "details": e.details,
            },
        )
    except ContentGeneratorError as e:
        logger.error(f"❌ Error de generación: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": e.__class__.__name__,
                "message": str(e),
                "details": e.details,
            },
        )
    except Exception as e:
        logger.exception(f"❌ Error inesperado: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "InternalServerError",
                "message": "Error interno del servidor",
                "details": {"original_error": str(e)},
            },
        )


@router.get(
    "/{post_id}",
    response_model=ContentGetResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Post no encontrado"},
    },
    summary="Obtiene un post generado por ID",
)
async def get_content(
    post_id: str,
    repository=Depends(get_generated_repository),
) -> ContentGetResponse:
    """Obtiene un post generado previamente por su ID."""

    logger.info(f"📖 Obteniendo post: {post_id}")

    try:
        post = await repository.get_by_id(post_id)

        if not post:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": "NotFoundError",
                    "message": f"Post con ID '{post_id}' no encontrado",
                },
            )

        return ContentGetResponse(
            id=post.id or post_id,
            content=post.content,
            platform=post.platform,
            base_language=post.base_language,
            translations=post.translations,
            strategy=post.strategy,
            quality_score=post.quality_score,
            status=post.status,
            created_at=post.created_at,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"❌ Error obteniendo post: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "InternalServerError",
                "message": "Error al obtener el post",
            },
        )


@router.get(
    "/",
    response_model=list[ContentGetResponse],
    summary="Lista posts recientes",
    description="Obtiene los posts generados más recientes, filtrados opcionalmente por estado y plataforma.",
)
async def list_content(
    status: str = Query(
        default="draft", description="Filtrar por estado (draft, published, archived)"
    ),
    platform: str = Query(default=None, description="Filtrar por plataforma"),
    limit: int = Query(
        default=20, ge=1, le=100, description="Número máximo de resultados"
    ),
    repository=Depends(get_generated_repository),
) -> list[ContentGetResponse]:
    """Lista posts generados recientes."""

    logger.info(
        f"📋 Listando posts: status={status}, platform={platform}, limit={limit}"
    )

    try:
        posts = await repository.find_by_status(
            status=status,
            platform=platform,
            limit=limit,
        )

        return [
            ContentGetResponse(
                id=post.id or "",
                content=post.content,
                platform=post.platform,
                base_language=post.base_language,
                translations=post.translations,
                strategy=post.strategy,
                quality_score=post.quality_score,
                status=post.status,
                created_at=post.created_at,
            )
            for post in posts
        ]

    except Exception as e:
        logger.exception(f"❌ Error listando posts: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "InternalServerError",
                "message": "Error al listar posts",
            },
        )
