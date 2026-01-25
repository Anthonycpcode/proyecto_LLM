# src/data/mongodb_client.py
"""
Cliente de MongoDB Atlas - Conexión singleton optimizada para el proyecto

Este módulo maneja:
- Conexión a MongoDB Atlas con motor (async) y pymongo (sync)
- Pool de conexiones configurado para M3 16GB
- Reconexión automática
- Health checks
"""
from functools import lru_cache
from typing import Optional
import asyncio

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from loguru import logger

from src.core.config import get_settings


class MongoDBClient:
    """
    Cliente de MongoDB con soporte async/sync.

    Uso:
        # Async (recomendado para FastAPI/agentes)
        client = MongoDBClient()
        await client.connect()
        db = client.get_database()

        # Sync (para scripts/CLI)
        client = MongoDBClient()
        db = client.get_sync_database()
    """

    def __init__(self):
        self.settings = get_settings()
        self._async_client: Optional[AsyncIOMotorClient] = None
        self._sync_client: Optional[MongoClient] = None
        self._database_name = self.settings.mongodb.database

    @property
    def uri(self) -> str:
        """URI de conexión a MongoDB Atlas"""
        return self.settings.mongodb.uri

    async def connect(self) -> None:
        """Establece conexión asíncrona a MongoDB Atlas"""
        if self._async_client is not None:
            return

        try:
            self._async_client = AsyncIOMotorClient(
                self.uri,
                minPoolSize=self.settings.mongodb.min_pool_size,
                maxPoolSize=self.settings.mongodb.max_pool_size,
                serverSelectionTimeoutMS=self.settings.mongodb.timeout_ms,
            )

            # Verificar conexión
            await self._async_client.admin.command("ping")
            logger.info(f"✅ Conectado a MongoDB Atlas: {self._database_name}")

        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"❌ Error conectando a MongoDB Atlas: {e}")
            self._async_client = None
            raise

    async def disconnect(self) -> None:
        """Cierra la conexión asíncrona"""
        if self._async_client:
            self._async_client.close()
            self._async_client = None
            logger.info("🔌 Desconectado de MongoDB Atlas")

    def get_database(self) -> AsyncIOMotorDatabase:
        """Obtiene la base de datos asíncrona"""
        if self._async_client is None:
            raise RuntimeError("MongoDB no conectado. Llama a connect() primero.")
        return self._async_client[self._database_name]

    def connect_sync(self) -> None:
        """Establece conexión síncrona a MongoDB Atlas"""
        if self._sync_client is not None:
            return

        try:
            self._sync_client = MongoClient(
                self.uri,
                minPoolSize=self.settings.mongodb.min_pool_size,
                maxPoolSize=self.settings.mongodb.max_pool_size,
                serverSelectionTimeoutMS=self.settings.mongodb.timeout_ms,
            )

            # Verificar conexión
            self._sync_client.admin.command("ping")
            logger.info(f"✅ Conectado a MongoDB Atlas (sync): {self._database_name}")

        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"❌ Error conectando a MongoDB Atlas: {e}")
            self._sync_client = None
            raise

    def get_sync_database(self):
        """Obtiene la base de datos síncrona"""
        if self._sync_client is None:
            self.connect_sync()
        return self._sync_client[self._database_name]

    async def health_check(self) -> dict:
        """Verifica el estado de la conexión"""
        try:
            if self._async_client:
                await self._async_client.admin.command("ping")
                return {"status": "healthy", "database": self._database_name}
            else:
                return {"status": "disconnected", "database": self._database_name}
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}

    def health_check_sync(self) -> dict:
        """Verifica el estado de la conexión (sync)"""
        try:
            if self._sync_client:
                self._sync_client.admin.command("ping")
                return {"status": "healthy", "database": self._database_name}
            else:
                return {"status": "disconnected", "database": self._database_name}
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}


# Singleton global
_mongodb_client: Optional[MongoDBClient] = None


def get_mongodb_client() -> MongoDBClient:
    """Obtiene el cliente singleton de MongoDB"""
    global _mongodb_client
    if _mongodb_client is None:
        _mongodb_client = MongoDBClient()
    return _mongodb_client


async def init_mongodb() -> MongoDBClient:
    """Inicializa y conecta MongoDB (para usar en startup)"""
    client = get_mongodb_client()
    await client.connect()
    return client
