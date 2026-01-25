# src/data/models/post_models.py
"""
Modelos de datos para posts - Esquemas Pydantic

Define la estructura de:
- ExamplePost: Posts de ejemplo exitosos para RAG
- GeneratedPost: Posts generados por el sistema
- PostMetrics: Métricas de engagement
- PostAnalytics: Análisis agregado
"""
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field
from bson import ObjectId


class HookType(str, Enum):
    """Tipos de hook para iniciar un post"""

    QUESTION = "question"  # ¿Sabías que...?
    STATISTIC = "statistic"  # El 80% de los developers...
    STORY = "story"  # Hace 3 años, cuando...
    CONTROVERSIAL = "controversial"  # Unpopular opinion:
    LIST = "list"  # 5 cosas que...
    QUOTE = "quote"  # "El mejor código es..."
    CHALLENGE = "challenge"  # Te reto a...
    NEWS = "news"  # Breaking:
    CURIOSITY = "curiosity"  # Lo que nadie te cuenta...
    HOWTO = "howto"  # Cómo logré X en Y días


class PerformanceTier(str, Enum):
    """Nivel de rendimiento del post"""

    VIRAL = "viral"  # Top 5% - engagement > 5%
    HIGH = "high"  # Top 20% - engagement 3-5%
    MEDIUM = "medium"  # Promedio - engagement 1-3%
    LOW = "low"  # Bajo - engagement < 1%


class PostMetrics(BaseModel):
    """Métricas de engagement de un post"""

    likes: int = Field(default=0, ge=0)
    comments: int = Field(default=0, ge=0)
    shares: int = Field(default=0, ge=0)
    impressions: int = Field(default=0, ge=0)
    clicks: int = Field(default=0, ge=0)
    saves: int = Field(default=0, ge=0)

    @property
    def engagement_rate(self) -> float:
        """Calcula la tasa de engagement"""
        if self.impressions == 0:
            return 0.0
        total_interactions = self.likes + self.comments + self.shares + self.saves
        return round((total_interactions / self.impressions) * 100, 2)

    @property
    def performance_tier(self) -> PerformanceTier:
        """Determina el nivel de rendimiento"""
        rate = self.engagement_rate
        if rate >= 5.0:
            return PerformanceTier.VIRAL
        elif rate >= 3.0:
            return PerformanceTier.HIGH
        elif rate >= 1.0:
            return PerformanceTier.MEDIUM
        return PerformanceTier.LOW


class ExamplePost(BaseModel):
    """
    Post de ejemplo exitoso - Para RAG y aprendizaje

    Estos posts se usan para:
    - Alimentar el sistema RAG (ChromaDB)
    - Aprender patrones de éxito
    - Generar contenido similar
    """

    # Identificador
    id: Optional[str] = Field(default=None, alias="_id")

    # Contenido principal
    content: str = Field(..., min_length=10, max_length=5000)
    platform: str = Field(default="linkedin")
    language: str = Field(default="es")

    # Clasificación
    topic_tags: list[str] = Field(default_factory=list)
    hook_type: Optional[HookType] = None
    tone: str = Field(default="profesional")

    # Métricas
    metrics: PostMetrics = Field(default_factory=PostMetrics)
    performance_tier: Optional[PerformanceTier] = None

    # Metadatos
    author: Optional[str] = None
    source_url: Optional[str] = None
    published_at: Optional[datetime] = None
    added_at: datetime = Field(default_factory=datetime.utcnow)

    # Características del contenido
    word_count: int = Field(default=0)
    has_emojis: bool = Field(default=False)
    has_hashtags: bool = Field(default=False)
    has_links: bool = Field(default=False)
    has_media: bool = Field(default=False)

    # Para ChromaDB
    embedding_synced: bool = Field(default=False)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str, datetime: lambda v: v.isoformat()}

    def model_post_init(self, __context) -> None:
        """Calcula campos derivados después de crear el modelo"""
        if self.word_count == 0:
            self.word_count = len(self.content.split())
        if self.performance_tier is None and self.metrics:
            self.performance_tier = self.metrics.performance_tier


class GeneratedPost(BaseModel):
    """
    Post generado por el sistema

    Almacena:
    - El contenido generado
    - La estrategia usada
    - Versiones en diferentes idiomas
    - Historial de mejoras
    """

    # Identificador
    id: Optional[str] = Field(default=None, alias="_id")

    # Contenido
    content: str = Field(..., min_length=10)
    platform: str = Field(default="linkedin")
    base_language: str = Field(default="es")

    # Estrategia usada
    strategy: dict = Field(default_factory=dict)

    # Traducciones
    translations: dict[str, str] = Field(default_factory=dict)

    # Proceso de generación
    examples_used: list[str] = Field(default_factory=list)  # IDs de ejemplos usados
    generation_time_ms: int = Field(default=0)
    model_used: str = Field(default="llama3.2:3b")

    # Estado
    status: str = Field(default="draft")  # draft, published, archived
    quality_score: Optional[float] = None

    # Métricas (si se publica)
    metrics: Optional[PostMetrics] = None

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    published_at: Optional[datetime] = None

    # Historial
    revision_history: list[dict] = Field(default_factory=list)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str, datetime: lambda v: v.isoformat()}


class PostAnalytics(BaseModel):
    """
    Análisis agregado de rendimiento

    Usado para:
    - Dashboard de métricas
    - Aprender qué funciona mejor
    - Optimizar estrategias
    """

    # Período
    period: str = Field(default="all_time")  # daily, weekly, monthly, all_time
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

    # Conteos
    total_posts: int = Field(default=0)
    total_examples: int = Field(default=0)

    # Métricas agregadas
    avg_engagement_rate: float = Field(default=0.0)
    total_likes: int = Field(default=0)
    total_comments: int = Field(default=0)
    total_shares: int = Field(default=0)

    # Mejores performers
    top_hook_types: list[dict] = Field(default_factory=list)
    top_topics: list[dict] = Field(default_factory=list)
    top_platforms: list[dict] = Field(default_factory=list)

    # Insights
    best_posting_times: list[dict] = Field(default_factory=list)
    avg_word_count_by_tier: dict[str, float] = Field(default_factory=dict)

    # Timestamp
    calculated_at: datetime = Field(default_factory=datetime.utcnow)
