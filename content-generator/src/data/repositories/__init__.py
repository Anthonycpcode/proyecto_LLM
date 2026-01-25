# src/data/repositories/__init__.py
"""
Repositorios - Acceso a datos MongoDB

Patrón Repository para separar la lógica de acceso a datos.
"""

from .example_repository import ExampleRepository
from .generated_repository import GeneratedRepository

__all__ = [
    "ExampleRepository",
    "GeneratedRepository",
]
