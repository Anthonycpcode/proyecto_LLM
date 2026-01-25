# api/main.py
"""
Content Generator API - FastAPI Application
=============================================

API REST para el generador de contenido multi-idioma.

Ejecutar:
    uvicorn api.main:app --reload --port 8000

Documentación:
    - Swagger UI: http://localhost:8000/docs
    - ReDoc: http://localhost:8000/redoc
"""
import os

# Desactivar telemetría de LangChain y otras librerías
os.environ.setdefault("ANONYMIZED_TELEMETRY", "false")
os.environ.setdefault("LANGCHAIN_TRACING_V2", "false")
os.environ.setdefault("POSTHOG_DISABLED", "true")

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
from pydantic import ValidationError

from api.v1.routers import content_router, rag_router, health_router
from api.v1.dependencies import cleanup_dependencies
from src.core.config import get_settings
from src.core.exceptions import ContentGeneratorError


# ============================================================
# LIFESPAN (STARTUP/SHUTDOWN)
# ============================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestiona el ciclo de vida de la aplicación."""
    # Startup
    logger.info("🚀 Iniciando Content Generator API...")
    settings = get_settings()
    logger.info(f"📝 Entorno: {settings.app.app_env}")
    logger.info(f"🤖 Modelo writer: {settings.llm.writer_model}")

    yield

    # Shutdown
    logger.info("🛑 Cerrando Content Generator API...")
    await cleanup_dependencies()
    logger.info("✅ API cerrada correctamente")


# ============================================================
# APP FACTORY
# ============================================================


def create_app() -> FastAPI:
    """Crea y configura la aplicación FastAPI."""

    settings = get_settings()

    app = FastAPI(
        title="Content Generator API",
        description="""
        ## 🚀 API para Generación de Contenido Multi-Idioma
        
        Genera posts optimizados para redes sociales usando:
        - **LLM (Ollama)**: Generación de texto con modelos locales
        - **RAG (ChromaDB)**: Aprendizaje de ejemplos exitosos
        - **MongoDB**: Persistencia y análisis
        
        ### Características
        - ✅ Generación de contenido para LinkedIn, Twitter, Instagram
        - ✅ Traducción automática a múltiples idiomas
        - ✅ Sistema de calidad con mejora automática
        - ✅ Optimizado para MacBook Air M3 (16GB RAM)
        
        ### Plataformas Soportadas
        - LinkedIn (hasta 3000 caracteres)
        - Twitter/X (hasta 280 caracteres)
        - Instagram (hasta 2200 caracteres)
        
        ### Idiomas Soportados
        - Español (es)
        - English (en)
        - Italiano (it)
        - Français (fr)
        - Português (pt)
        - Deutsch (de)
        """,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # ============================================================
    # CORS
    # ============================================================

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",  # React dev
            "http://localhost:5173",  # Vite dev
            "http://localhost:8080",  # Vue dev
            "http://127.0.0.1:3000",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:8080",
            "*" if settings.app.app_env == "development" else "",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ============================================================
    # EXCEPTION HANDLERS
    # ============================================================

    @app.exception_handler(ContentGeneratorError)
    async def content_generator_exception_handler(
        request: Request, exc: ContentGeneratorError
    ) -> JSONResponse:
        """Maneja excepciones del dominio."""
        logger.error(f"ContentGeneratorError: {exc}")
        return JSONResponse(
            status_code=500,
            content={
                "error": exc.__class__.__name__,
                "message": str(exc),
                "details": exc.details,
            },
        )

    @app.exception_handler(ValidationError)
    async def validation_exception_handler(
        request: Request, exc: ValidationError
    ) -> JSONResponse:
        """Maneja errores de validación de Pydantic."""
        logger.warning(f"ValidationError: {exc}")
        errors = []
        for error in exc.errors():
            errors.append(
                {
                    "field": ".".join(str(loc) for loc in error["loc"]),
                    "message": error["msg"],
                }
            )
        return JSONResponse(
            status_code=422,
            content={
                "error": "ValidationError",
                "message": "Error de validación en los datos de entrada",
                "details": errors,
            },
        )

    # ============================================================
    # ROUTERS
    # ============================================================

    # API v1
    app.include_router(content_router, prefix="/api/v1")
    app.include_router(rag_router, prefix="/api/v1")
    app.include_router(health_router, prefix="/api/v1")

    # ============================================================
    # ROOT ENDPOINT
    # ============================================================

    @app.get("/", tags=["Root"])
    async def root():
        """Endpoint raíz con información de la API."""
        return {
            "name": "Content Generator API",
            "version": "1.0.0",
            "docs": "/docs",
            "health": "/api/v1/health",
            "endpoints": {
                "generate": "POST /api/v1/content/generate",
                "get_content": "GET /api/v1/content/{post_id}",
                "search_rag": "GET /api/v1/rag/search",
                "add_example": "POST /api/v1/rag/examples",
                "health": "GET /api/v1/health",
            },
        }

    @app.get("/favicon.ico", include_in_schema=False)
    async def favicon():
        """Silencia las peticiones de favicon del navegador."""
        from fastapi.responses import Response

        return Response(status_code=204)

    return app


# ============================================================
# APP INSTANCE
# ============================================================


app = create_app()


# ============================================================
# MAIN (para desarrollo)
# ============================================================


if __name__ == "__main__":
    import uvicorn

    settings = get_settings()

    uvicorn.run(
        "api.main:app",
        host=settings.app.api_host,
        port=settings.app.api_port,
        reload=settings.app.app_env == "development",
        log_level="info",
    )
