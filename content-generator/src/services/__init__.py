# src/services/__init__.py
"""
Servicios de Content Generator
==============================

Capa de servicios que orquesta la lógica de negocio.
Actúa como intermediario entre la API y los agentes/repositorios.

Servicios disponibles:
- ContentService: Generación de contenido (pipeline principal)
- RAGService: Operaciones de búsqueda semántica
"""
from .content_service import ContentService, GenerationResult, GenerationOptions

__all__ = [
    "ContentService",
    "GenerationResult",
    "GenerationOptions",
]
