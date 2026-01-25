# api/v1/dependencies.py
"""
Dependencies - Inyección de Dependencias para FastAPI
======================================================

Centraliza la creación y gestión de dependencias:
- ContentService: Servicio principal de generación
- ContentMemory: Sistema RAG (ChromaDB)
- Repositories: Acceso a MongoDB

Usa el patrón Singleton para reutilizar conexiones.
"""
from functools import lru_cache
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from loguru import logger

from src.services.content_service import ContentService
from src.core.memory import ContentMemory
from src.core.config import get_settings
from src.data.repositories import ExampleRepository, GeneratedRepository


# ============================================================
# SINGLETON INSTANCES
# ============================================================

_mongodb_client: Optional[AsyncIOMotorClient] = None
_mongodb_database: Optional[AsyncIOMotorDatabase] = None
_content_memory: Optional[ContentMemory] = None
_content_service: Optional[ContentService] = None


# ============================================================
# DATABASE
# ============================================================


async def get_mongodb_client() -> AsyncIOMotorClient:
    """Obtiene el cliente MongoDB (singleton)."""
    global _mongodb_client

    if _mongodb_client is None:
        settings = get_settings()
        _mongodb_client = AsyncIOMotorClient(
            settings.mongodb.uri,
            minPoolSize=settings.mongodb.min_pool_size,
            maxPoolSize=settings.mongodb.max_pool_size,
            serverSelectionTimeoutMS=settings.mongodb.timeout_ms,
        )
        logger.info("📦 MongoDB client inicializado")

    return _mongodb_client


async def get_database() -> AsyncIOMotorDatabase:
    """Obtiene la base de datos MongoDB."""
    global _mongodb_database

    if _mongodb_database is None:
        settings = get_settings()
        client = await get_mongodb_client()
        _mongodb_database = client[settings.mongodb.database]
        logger.info(f"📦 MongoDB database: {settings.mongodb.database}")

    return _mongodb_database


# ============================================================
# REPOSITORIES
# ============================================================


async def get_example_repository() -> ExampleRepository:
    """Obtiene el repositorio de ejemplos."""
    db = await get_database()
    return ExampleRepository(db)


async def get_generated_repository() -> GeneratedRepository:
    """Obtiene el repositorio de posts generados."""
    db = await get_database()
    return GeneratedRepository(db)


# ============================================================
# SERVICES
# ============================================================


def get_content_memory() -> ContentMemory:
    """Obtiene el sistema de memoria RAG (singleton)."""
    global _content_memory

    if _content_memory is None:
        settings = get_settings()
        _content_memory = ContentMemory(
            db_path=settings.rag.chroma_db_dir,
            collection_name=settings.rag.chroma_collection_posts,
        )
        logger.info("🧠 ContentMemory (RAG) inicializado")

    return _content_memory


def get_content_service() -> ContentService:
    """Obtiene el servicio de contenido (singleton)."""
    global _content_service

    if _content_service is None:
        memory = get_content_memory()
        _content_service = ContentService(memory=memory)
        logger.info("🚀 ContentService inicializado")

    return _content_service


# ============================================================
# CLEANUP
# ============================================================


async def cleanup_dependencies():
    """Limpia las dependencias al cerrar la aplicación."""
    global _mongodb_client, _mongodb_database, _content_memory, _content_service

    if _mongodb_client is not None:
        _mongodb_client.close()
        logger.info("📦 MongoDB client cerrado")

    _mongodb_client = None
    _mongodb_database = None
    _content_memory = None
    _content_service = None
