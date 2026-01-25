# api/v1/routers/rag.py
"""
RAG Router - Endpoints del Sistema RAG
=======================================

Endpoints:
- GET /rag/search: Busca posts similares
- POST /rag/examples: Agrega un ejemplo al sistema
- GET /rag/stats: Estadísticas del sistema RAG
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from loguru import logger

from api.v1.schemas import (
    RAGSearchRequest,
    RAGSearchResponse,
    RAGSearchResult,
    RAGAddExampleRequest,
    RAGAddExampleResponse,
    ErrorResponse,
)
from src.core.memory import ContentMemory
from src.data.models import ExamplePost, PostMetrics
from api.v1.dependencies import get_content_memory, get_example_repository


router = APIRouter(prefix="/rag", tags=["RAG System"])


# ============================================================
# ENDPOINTS
# ============================================================


@router.get(
    "/search",
    response_model=RAGSearchResponse,
    summary="Busca posts similares",
    description="""
    Busca en el sistema RAG (ChromaDB) posts similares al query proporcionado.
    
    Útil para:
    - Encontrar inspiración antes de generar
    - Ver qué contenido similar existe
    - Analizar patrones de posts exitosos
    """,
)
async def search_similar(
    query: str = Query(..., min_length=3, description="Texto de búsqueda"),
    platform: str = Query(default=None, description="Filtrar por plataforma"),
    limit: int = Query(
        default=5, ge=1, le=20, description="Número máximo de resultados"
    ),
    memory: ContentMemory = Depends(get_content_memory),
) -> RAGSearchResponse:
    """Busca posts similares en el sistema RAG."""

    logger.info(
        f"🔍 Búsqueda RAG: query='{query[:50]}...', platform={platform}, limit={limit}"
    )

    try:
        # Buscar en ChromaDB
        results = await memory.find_similar_posts(
            topic=query,
            platform=platform,
            n_results=limit,
        )

        # Convertir a response
        search_results = []
        for result in results:
            search_results.append(
                RAGSearchResult(
                    content=result.get("content", ""),
                    platform=result.get("platform", "linkedin"),
                    similarity_score=result.get("similarity", 0.0),
                    topic_tags=result.get("topic_tags", []),
                    hook_type=result.get("hook_type"),
                    engagement_rate=result.get("engagement_rate"),
                )
            )

        return RAGSearchResponse(
            query=query,
            results=search_results,
            total_found=len(search_results),
        )

    except Exception as e:
        logger.exception(f"❌ Error en búsqueda RAG: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "RAGSearchError",
                "message": "Error al buscar en el sistema RAG",
                "details": {"original_error": str(e)},
            },
        )


@router.post(
    "/search",
    response_model=RAGSearchResponse,
    summary="Busca posts similares (POST)",
    description="Versión POST del endpoint de búsqueda para queries más largas.",
)
async def search_similar_post(
    request: RAGSearchRequest,
    memory: ContentMemory = Depends(get_content_memory),
) -> RAGSearchResponse:
    """Busca posts similares (versión POST para queries largas)."""

    return await search_similar(
        query=request.query,
        platform=request.platform,
        limit=request.limit,
        memory=memory,
    )


@router.post(
    "/examples",
    response_model=RAGAddExampleResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Datos inválidos"},
    },
    summary="Agrega un ejemplo al sistema RAG",
    description="""
    Agrega un nuevo post de ejemplo exitoso al sistema RAG.
    
    El post se almacena en:
    1. **MongoDB**: Para persistencia y consultas estructuradas
    2. **ChromaDB**: Para búsqueda semántica por similitud
    
    Incluir métricas de engagement mejora la calidad del sistema.
    """,
)
async def add_example(
    request: RAGAddExampleRequest,
    memory: ContentMemory = Depends(get_content_memory),
    repository=Depends(get_example_repository),
) -> RAGAddExampleResponse:
    """Agrega un ejemplo al sistema RAG."""

    logger.info(
        f"➕ Agregando ejemplo: platform={request.platform}, tags={request.topic_tags}"
    )

    try:
        # Crear modelo de ejemplo
        metrics = None
        if request.metrics:
            metrics = PostMetrics(**request.metrics)

        example = ExamplePost(
            content=request.content,
            platform=request.platform,
            topic_tags=request.topic_tags,
            hook_type=request.hook_type,
            metrics=metrics or PostMetrics(),
        )

        # Guardar en MongoDB
        post_id = await repository.add(example)

        # Sincronizar a ChromaDB
        synced = False
        try:
            await memory.add_post(
                content=request.content,
                platform=request.platform,
                language="es",
                engagement=0,
                tags=request.topic_tags,
            )
            synced = True
        except Exception as e:
            logger.warning(f"⚠️ No se pudo sincronizar a ChromaDB: {e}")

        return RAGAddExampleResponse(
            id=post_id,
            message="Ejemplo agregado exitosamente",
            synced_to_chromadb=synced,
        )

    except Exception as e:
        logger.exception(f"❌ Error agregando ejemplo: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "RAGAddError",
                "message": "Error al agregar ejemplo",
                "details": {"original_error": str(e)},
            },
        )


@router.get(
    "/stats",
    summary="Estadísticas del sistema RAG",
    description="Obtiene estadísticas del sistema RAG (número de ejemplos, etc.)",
)
async def get_stats(
    memory: ContentMemory = Depends(get_content_memory),
    repository=Depends(get_example_repository),
) -> dict:
    """Obtiene estadísticas del sistema RAG."""

    logger.info("📊 Obteniendo estadísticas RAG")

    try:
        # Contar en ChromaDB
        chromadb_count = memory.collection.count()

        # Contar en MongoDB
        mongodb_count = await repository.count()

        return {
            "chromadb": {
                "total_examples": chromadb_count,
                "collection_name": memory.collection.name,
            },
            "mongodb": {
                "total_examples": mongodb_count,
            },
            "sync_status": (
                "synced" if chromadb_count == mongodb_count else "out_of_sync"
            ),
        }

    except Exception as e:
        logger.exception(f"❌ Error obteniendo estadísticas: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "StatsError",
                "message": "Error al obtener estadísticas",
            },
        )
