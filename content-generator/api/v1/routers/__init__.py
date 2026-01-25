# api/v1/routers/__init__.py
"""
API v1 Routers
==============

Routers organizados por dominio:
- content: Generación de contenido
- rag: Sistema RAG (búsqueda y ejemplos)
- health: Estado del sistema
"""
from .content import router as content_router
from .rag import router as rag_router
from .health import router as health_router

__all__ = ["content_router", "rag_router", "health_router"]
