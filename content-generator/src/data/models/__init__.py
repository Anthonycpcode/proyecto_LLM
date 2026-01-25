# src/data/models/__init__.py
"""
Modelos de datos para MongoDB

Esquemas Pydantic que definen la estructura de los documentos.
"""

from .post_models import (
    ExamplePost,
    GeneratedPost,
    PostMetrics,
    PostAnalytics,
    HookType,
    PerformanceTier,
)

__all__ = [
    "ExamplePost",
    "GeneratedPost",
    "PostMetrics",
    "PostAnalytics",
    "HookType",
    "PerformanceTier",
]
