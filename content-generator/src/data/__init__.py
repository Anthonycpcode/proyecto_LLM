# src/data/__init__.py
"""
Módulo de acceso a datos - MongoDB Atlas + ChromaDB

Este módulo proporciona:
- Conexión a MongoDB Atlas
- Repositorios para posts de ejemplo y generados
- Servicio de analytics
- Sincronización con ChromaDB para RAG
"""

from .mongodb_client import MongoDBClient, get_mongodb_client
from .repositories.example_repository import ExampleRepository
from .repositories.generated_repository import GeneratedRepository
from .services.analytics_service import AnalyticsService
from .services.sync_service import SyncService

__all__ = [
    "MongoDBClient",
    "get_mongodb_client",
    "ExampleRepository",
    "GeneratedRepository",
    "AnalyticsService",
    "SyncService",
]
