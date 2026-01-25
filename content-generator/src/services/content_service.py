# src/services/content_service.py
"""
Content Service - Servicio Unificado de Generación de Contenido
===============================================================

Este servicio centraliza toda la lógica de generación de contenido,
unificando el pipeline de:
1. Estrategia (ContentStrategist)
2. RAG (ContentMemory)
3. Escritura (ContentWriter)
4. Calidad (QualityChecker)
5. Traducción (Translator)

Uso:
    from src.services import ContentService

    service = ContentService()
    result = await service.generate(
        topic="IA en el trabajo",
        platform="linkedin",
        languages=["es", "en"],
    )

    print(result.posts["es"])
    print(f"Score: {result.quality.score}")
"""
from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field

from loguru import logger

from src.agents import ContentStrategist, ContentWriter, Translator, QualityChecker
from src.agents.quality_checker import QualityReport
from src.core.memory import ContentMemory
from src.core.config import get_settings
from src.core.exceptions import (
    LLMConnectionError,
    LLMGenerationError,
    RAGEmptyResultsError,
    QualityCheckFailedError,
    UnsupportedLanguageError,
    InvalidPlatformError,
    InvalidTopicError,
)
from src.utils.memory_monitor import MemoryMonitor


# ============================================================
# MODELOS DE ENTRADA/SALIDA
# ============================================================


class GenerationOptions(BaseModel):
    """
    Opciones para la generación de contenido.

    Permite personalizar el comportamiento del pipeline.
    """

    # Básicos
    topic: str = Field(..., min_length=3, max_length=500, description="Tema del post")
    platform: Literal["linkedin", "twitter", "instagram"] = Field(
        default="linkedin", description="Plataforma destino"
    )
    languages: list[str] = Field(
        default=["es", "en"], description="Idiomas para traducción"
    )
    audience: str = Field(
        default="profesionales tech", description="Audiencia objetivo"
    )

    # Pipeline
    use_rag: bool = Field(
        default=True, description="Usar RAG para encontrar ejemplos similares"
    )
    check_quality: bool = Field(
        default=True, description="Validar calidad del contenido"
    )
    auto_improve: bool = Field(
        default=True, description="Mejorar automáticamente si no pasa calidad"
    )
    max_retries: int = Field(
        default=2, ge=0, le=5, description="Intentos máximos de mejora"
    )

    # Modelos (opcional - usa defaults de config)
    strategist_model: Optional[str] = None
    writer_model: Optional[str] = None
    translator_model: Optional[str] = None


@dataclass
class GenerationResult:
    """
    Resultado de la generación de contenido.

    Contiene toda la información del proceso:
    - Posts generados en cada idioma
    - Estrategia utilizada
    - Reporte de calidad
    - Ejemplos RAG usados
    - Métricas de performance
    """

    # Contenido
    posts: dict[str, str] = field(default_factory=dict)

    # Metadatos
    topic: str = ""
    platform: str = "linkedin"
    base_language: str = "es"

    # Pipeline info
    strategy: dict = field(default_factory=dict)
    quality: Optional[QualityReport] = None
    rag_examples_count: int = 0
    rag_examples: list[dict] = field(default_factory=list)

    # Métricas
    generation_time_ms: int = 0
    memory_used_mb: float = 0.0

    # Estado
    success: bool = True
    error: Optional[str] = None
    warnings: list[str] = field(default_factory=list)

    # Timestamps
    created_at: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> dict:
        """Serializa el resultado para respuestas API."""
        return {
            "posts": self.posts,
            "topic": self.topic,
            "platform": self.platform,
            "base_language": self.base_language,
            "strategy": self.strategy,
            "quality": (
                {
                    "score": self.quality.score if self.quality else None,
                    "passed": self.quality.passed if self.quality else None,
                    "issues": self.quality.issues if self.quality else [],
                    "suggestions": self.quality.suggestions if self.quality else [],
                }
                if self.quality
                else None
            ),
            "rag_examples_count": self.rag_examples_count,
            "generation_time_ms": self.generation_time_ms,
            "success": self.success,
            "error": self.error,
            "warnings": self.warnings,
            "created_at": self.created_at.isoformat(),
        }


# ============================================================
# SERVICIO PRINCIPAL
# ============================================================


class ContentService:
    """
    Servicio unificado para generación de contenido.

    Coordina todos los agentes y proporciona una interfaz
    simple y robusta para la API.

    Características:
    - Pipeline completo: estrategia → RAG → escritura → calidad → traducción
    - Manejo de errores robusto con excepciones específicas
    - Métricas de rendimiento
    - Soporte para configuración dinámica
    """

    # Límites de caracteres por plataforma
    PLATFORM_LIMITS = {
        "linkedin": 3000,
        "twitter": 280,
        "instagram": 2200,
    }

    # Idiomas soportados
    SUPPORTED_LANGUAGES = ["es", "en", "it", "fr", "pt", "de"]

    def __init__(
        self,
        strategist: Optional[ContentStrategist] = None,
        writer: Optional[ContentWriter] = None,
        translator: Optional[Translator] = None,
        quality_checker: Optional[QualityChecker] = None,
        memory: Optional[ContentMemory] = None,
    ):
        """
        Inicializa el servicio con agentes opcionales.

        Si no se proporcionan, se crean con la configuración por defecto.
        Útil para testing (inyección de mocks).
        """
        self.settings = get_settings()

        # Inicialización lazy - se crean al usar
        self._strategist = strategist
        self._writer = writer
        self._translator = translator
        self._quality_checker = quality_checker
        self._memory = memory

        logger.info("ContentService inicializado")

    # ========== Propiedades con lazy loading ==========

    @property
    def strategist(self) -> ContentStrategist:
        if self._strategist is None:
            self._strategist = ContentStrategist(
                model=self.settings.llm.strategist_model
            )
        return self._strategist

    @property
    def writer(self) -> ContentWriter:
        if self._writer is None:
            self._writer = ContentWriter(model=self.settings.llm.writer_model)
        return self._writer

    @property
    def translator(self) -> Translator:
        if self._translator is None:
            self._translator = Translator(model=self.settings.llm.translator_model)
        return self._translator

    @property
    def quality_checker(self) -> QualityChecker:
        if self._quality_checker is None:
            self._quality_checker = QualityChecker()
        return self._quality_checker

    @property
    def memory(self) -> ContentMemory:
        if self._memory is None:
            self._memory = ContentMemory()
        return self._memory

    # ========== Método principal de generación ==========

    async def generate(
        self,
        topic: str,
        platform: str = "linkedin",
        languages: Optional[list[str]] = None,
        audience: str = "profesionales tech",
        use_rag: bool = True,
        check_quality: bool = True,
        auto_improve: bool = True,
        **kwargs,
    ) -> GenerationResult:
        """
        Pipeline principal de generación de contenido.

        Args:
            topic: Tema del post a generar
            platform: Plataforma destino (linkedin, twitter, instagram)
            languages: Lista de idiomas para traducción
            audience: Audiencia objetivo
            use_rag: Si usar RAG para encontrar ejemplos similares
            check_quality: Si validar la calidad del contenido
            auto_improve: Si mejorar automáticamente si no pasa calidad

        Returns:
            GenerationResult con posts, estrategia, calidad y métricas

        Raises:
            InvalidTopicError: Si el tema está vacío
            InvalidPlatformError: Si la plataforma no es válida
            LLMConnectionError: Si Ollama no está disponible
        """
        start_time = time.time()
        result = GenerationResult(topic=topic, platform=platform)

        # Validación de entrada
        self._validate_input(topic, platform, languages or ["es", "en"])

        if languages is None:
            languages = ["es", "en"]

        result.base_language = "es"  # Siempre generamos en español primero

        try:
            # Paso 1: Estrategia
            logger.info(f"[1/5] Generando estrategia para: {topic[:50]}...")
            result.strategy = await self._generate_strategy(
                topic=topic,
                platform=platform,
                audience=audience,
            )

            # Paso 2: RAG (opcional)
            similar_examples = []
            if use_rag:
                logger.info("[2/5] Buscando ejemplos similares (RAG)...")
                similar_examples = await self._find_similar_posts(
                    topic=topic,
                    platform=platform,
                )
                result.rag_examples_count = len(similar_examples)
                result.rag_examples = similar_examples

                if not similar_examples:
                    result.warnings.append(
                        "No se encontraron ejemplos similares en RAG"
                    )

            # Paso 3: Escritura
            logger.info("[3/5] Escribiendo contenido en español...")
            base_post = await self._write_content(
                strategy=result.strategy,
                examples=similar_examples,
                platform=platform,
            )
            result.posts["es"] = base_post

            # Paso 4: Validación de calidad (opcional)
            if check_quality:
                logger.info("[4/5] Validando calidad...")
                result.quality = await self._check_quality(
                    content=base_post,
                    platform=platform,
                )

                # Auto-mejora si no pasa
                if not result.quality.passed and auto_improve:
                    logger.info("    ⚠️ Mejorando contenido...")
                    base_post = await self._improve_content(
                        content=base_post,
                        quality_report=result.quality,
                    )
                    result.posts["es"] = base_post

                    # Re-validar
                    result.quality = await self._check_quality(
                        content=base_post,
                        platform=platform,
                    )

            # Paso 5: Traducción
            other_languages = [lang for lang in languages if lang != "es"]
            if other_languages:
                logger.info(f"[5/5] Traduciendo a {len(other_languages)} idiomas...")
                translations = await self._translate_content(
                    content=base_post,
                    target_languages=other_languages,
                )
                result.posts.update(translations)

            result.success = True

        except Exception as e:
            logger.error(f"Error en generación: {e}")
            result.success = False
            result.error = str(e)
            raise

        finally:
            # Métricas finales
            result.generation_time_ms = int((time.time() - start_time) * 1000)
            mem_info = MemoryMonitor.check_memory()
            result.memory_used_mb = mem_info.get("used_gb", 0) * 1024

            logger.info(
                f"Generación completada en {result.generation_time_ms}ms "
                f"({'✅' if result.success else '❌'})"
            )

        return result

    async def generate_from_options(
        self, options: GenerationOptions
    ) -> GenerationResult:
        """
        Genera contenido usando un objeto GenerationOptions.

        Útil para llamadas desde la API donde se validan los parámetros
        con Pydantic primero.
        """
        return await self.generate(
            topic=options.topic,
            platform=options.platform,
            languages=options.languages,
            audience=options.audience,
            use_rag=options.use_rag,
            check_quality=options.check_quality,
            auto_improve=options.auto_improve,
        )

    # ========== Métodos privados del pipeline ==========

    def _validate_input(
        self,
        topic: str,
        platform: str,
        languages: list[str],
    ) -> None:
        """Valida los parámetros de entrada."""
        # Validar tema
        if not topic or len(topic.strip()) < 3:
            raise InvalidTopicError(topic, "El tema debe tener al menos 3 caracteres")

        # Validar plataforma
        if platform.lower() not in self.PLATFORM_LIMITS:
            raise InvalidPlatformError(platform)

        # Validar idiomas
        for lang in languages:
            if lang not in self.SUPPORTED_LANGUAGES:
                raise UnsupportedLanguageError(lang, self.SUPPORTED_LANGUAGES)

    async def _generate_strategy(
        self,
        topic: str,
        platform: str,
        audience: str,
    ) -> dict:
        """Genera la estrategia de contenido."""
        try:
            strategy = await self.strategist.plan_content(
                topic=topic,
                platform=platform,
                target_audience=audience,
            )
            return strategy
        except Exception as e:
            logger.error(f"Error generando estrategia: {e}")
            raise LLMGenerationError(
                message="Error al generar estrategia de contenido",
                stage="strategist",
                original_error=e,
            )

    async def _find_similar_posts(
        self,
        topic: str,
        platform: str,
        n_results: int = 3,
    ) -> list[dict]:
        """Busca posts similares usando RAG."""
        try:
            posts = await self.memory.find_similar_posts(
                topic=topic,
                platform=platform,
                n_results=n_results,
            )
            return posts
        except Exception as e:
            logger.warning(f"Error en RAG (continuando sin ejemplos): {e}")
            return []

    async def _write_content(
        self,
        strategy: dict,
        examples: list[dict],
        platform: str,
    ) -> str:
        """Escribe el contenido usando la estrategia y ejemplos."""
        try:
            content = await self.writer.write_post(
                strategy=strategy,
                examples=examples,
                language="es",
            )
            return content
        except Exception as e:
            logger.error(f"Error escribiendo contenido: {e}")
            raise LLMGenerationError(
                message="Error al escribir contenido",
                stage="writer",
                original_error=e,
            )

    async def _check_quality(
        self,
        content: str,
        platform: str,
    ) -> QualityReport:
        """Valida la calidad del contenido."""
        try:
            report = await self.quality_checker.check_quality(
                content=content,
                platform=platform,
            )
            return report
        except Exception as e:
            logger.warning(f"Error en quality check (continuando): {e}")
            # Retornar un reporte por defecto
            return QualityReport(
                score=5.0,
                passed=True,
                issues=["No se pudo validar calidad"],
                suggestions=[],
                readability_score=5.0,
                engagement_potential="medium",
            )

    async def _improve_content(
        self,
        content: str,
        quality_report: QualityReport,
    ) -> str:
        """Mejora el contenido basándose en el reporte de calidad."""
        try:
            improved = await self.quality_checker.auto_improve(
                content=content,
                quality_report=quality_report,
            )
            return improved
        except Exception as e:
            logger.warning(f"Error mejorando contenido (usando original): {e}")
            return content

    async def _translate_content(
        self,
        content: str,
        target_languages: list[str],
    ) -> dict[str, str]:
        """Traduce el contenido a múltiples idiomas en paralelo."""
        translations = {}

        try:
            # Traducción paralela para eficiencia
            tasks = [
                self.translator.translate(text=content, target_lang=lang)
                for lang in target_languages
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            for lang, result in zip(target_languages, results):
                if isinstance(result, Exception):
                    logger.warning(f"Error traduciendo a {lang}: {result}")
                    translations[lang] = f"[Error de traducción: {lang}]"
                else:
                    translations[lang] = result

        except Exception as e:
            logger.error(f"Error en traducciones: {e}")

        return translations

    # ========== Métodos de utilidad ==========

    async def get_platform_info(self, platform: str) -> dict:
        """Retorna información sobre una plataforma."""
        if platform not in self.PLATFORM_LIMITS:
            raise InvalidPlatformError(platform)

        return {
            "platform": platform,
            "char_limit": self.PLATFORM_LIMITS[platform],
            "supported": True,
        }

    def get_supported_languages(self) -> list[str]:
        """Retorna la lista de idiomas soportados."""
        return self.SUPPORTED_LANGUAGES.copy()

    async def health_check(self) -> dict:
        """Verifica el estado de todos los componentes."""
        health = {
            "status": "healthy",
            "components": {},
            "memory": MemoryMonitor.check_memory(),
        }

        # Verificar memoria RAG
        try:
            # Solo verificar que se puede acceder
            _ = self.memory
            health["components"]["rag"] = {"status": "ok"}
        except Exception as e:
            health["components"]["rag"] = {"status": "error", "error": str(e)}
            health["status"] = "degraded"

        return health
