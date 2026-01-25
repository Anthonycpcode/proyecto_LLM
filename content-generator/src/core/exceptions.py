# src/core/exceptions.py
"""
Excepciones Personalizadas para Content Generator
=================================================

Define excepciones específicas del dominio para:
- Mejor manejo de errores en la API
- Mensajes claros para el usuario
- Logging estructurado
- Códigos HTTP apropiados

Uso:
    from src.core.exceptions import LLMConnectionError, RAGError

    try:
        result = await llm.generate(...)
    except LLMConnectionError as e:
        logger.error(f"LLM no disponible: {e}")
        raise HTTPException(status_code=503, detail=str(e))
"""
from typing import Optional, Any


class ContentGeneratorError(Exception):
    """
    Excepción base para Content Generator.

    Todas las excepciones del proyecto heredan de esta clase,
    permitiendo capturarlas todas con un solo except.
    """

    def __init__(
        self,
        message: str,
        details: Optional[dict[str, Any]] = None,
        original_error: Optional[Exception] = None,
    ):
        super().__init__(message)
        self.message = message
        self.details = details or {}
        self.original_error = original_error

    def to_dict(self) -> dict:
        """Serializa la excepción para respuestas API."""
        return {
            "error": self.__class__.__name__,
            "message": self.message,
            "details": self.details,
        }


# ============================================================
# ERRORES DE LLM (Ollama)
# ============================================================


class LLMError(ContentGeneratorError):
    """Errores relacionados con el modelo de lenguaje."""

    pass


class LLMConnectionError(LLMError):
    """
    Ollama no está disponible o no responde.

    Causas comunes:
    - Ollama no está corriendo
    - Puerto incorrecto
    - Timeout de conexión
    """

    def __init__(
        self,
        message: str = "No se pudo conectar con Ollama",
        host: str = "localhost:11434",
        **kwargs,
    ):
        super().__init__(
            message=message,
            details={"host": host, **kwargs.get("details", {})},
            original_error=kwargs.get("original_error"),
        )


class LLMModelNotFoundError(LLMError):
    """
    El modelo solicitado no está instalado en Ollama.

    Solución: ejecutar `ollama pull <model>`
    """

    def __init__(self, model: str, **kwargs):
        super().__init__(
            message=f"Modelo '{model}' no encontrado en Ollama",
            details={"model": model, "solution": f"Ejecuta: ollama pull {model}"},
            **kwargs,
        )


class LLMGenerationError(LLMError):
    """
    Error durante la generación de contenido.

    Puede ser timeout, error de memoria, o respuesta inválida.
    """

    def __init__(self, message: str, stage: str = "unknown", **kwargs):
        super().__init__(
            message=message,
            details={"stage": stage, **kwargs.get("details", {})},
            original_error=kwargs.get("original_error"),
        )


# ============================================================
# ERRORES DE RAG (ChromaDB)
# ============================================================


class RAGError(ContentGeneratorError):
    """Errores relacionados con el sistema RAG."""

    pass


class RAGConnectionError(RAGError):
    """No se pudo conectar con ChromaDB."""

    def __init__(self, db_path: str = "./data/chroma_db", **kwargs):
        super().__init__(
            message="No se pudo conectar con ChromaDB",
            details={"db_path": db_path},
            **kwargs,
        )


class RAGEmptyResultsError(RAGError):
    """
    No se encontraron ejemplos similares.

    No es crítico - el sistema puede continuar sin RAG.
    """

    def __init__(self, query: str, **kwargs):
        super().__init__(
            message="No se encontraron ejemplos similares",
            details={"query": query[:100]},  # Truncar query largo
            **kwargs,
        )


class EmbeddingError(RAGError):
    """Error al generar embeddings."""

    def __init__(self, message: str = "Error al generar embeddings", **kwargs):
        super().__init__(message=message, **kwargs)


# ============================================================
# ERRORES DE CALIDAD
# ============================================================


class QualityError(ContentGeneratorError):
    """Errores del sistema de calidad."""

    pass


class QualityCheckFailedError(QualityError):
    """
    El contenido no pasó la validación de calidad.

    Incluye el score y las razones del fallo.
    """

    def __init__(self, score: float, min_score: float, issues: list[str], **kwargs):
        super().__init__(
            message=f"Contenido no pasó validación de calidad (score: {score}/{min_score})",
            details={
                "score": score,
                "min_score": min_score,
                "issues": issues,
            },
            **kwargs,
        )


class ContentTooShortError(QualityError):
    """El contenido generado es demasiado corto."""

    def __init__(self, length: int, min_length: int, **kwargs):
        super().__init__(
            message=f"Contenido muy corto ({length} chars, mínimo: {min_length})",
            details={"length": length, "min_length": min_length},
            **kwargs,
        )


class ContentTooLongError(QualityError):
    """El contenido excede el límite de la plataforma."""

    def __init__(self, length: int, max_length: int, platform: str, **kwargs):
        super().__init__(
            message=f"Contenido muy largo para {platform} ({length} chars, máximo: {max_length})",
            details={"length": length, "max_length": max_length, "platform": platform},
            **kwargs,
        )


# ============================================================
# ERRORES DE TRADUCCIÓN
# ============================================================


class TranslationError(ContentGeneratorError):
    """Errores durante la traducción."""

    pass


class UnsupportedLanguageError(TranslationError):
    """Idioma no soportado para traducción."""

    def __init__(self, language: str, supported: list[str], **kwargs):
        super().__init__(
            message=f"Idioma '{language}' no soportado",
            details={"language": language, "supported": supported},
            **kwargs,
        )


# ============================================================
# ERRORES DE DATOS (MongoDB)
# ============================================================


class DataError(ContentGeneratorError):
    """Errores relacionados con persistencia de datos."""

    pass


class DatabaseConnectionError(DataError):
    """No se pudo conectar con MongoDB."""

    def __init__(self, uri: str = "***", **kwargs):
        # Ocultar credenciales en el URI
        safe_uri = uri.split("@")[-1] if "@" in uri else uri
        super().__init__(
            message="No se pudo conectar con MongoDB",
            details={"host": safe_uri},
            **kwargs,
        )


class DocumentNotFoundError(DataError):
    """Documento no encontrado en la base de datos."""

    def __init__(self, collection: str, doc_id: str, **kwargs):
        super().__init__(
            message=f"Documento no encontrado: {doc_id}",
            details={"collection": collection, "id": doc_id},
            **kwargs,
        )


# ============================================================
# ERRORES DE VALIDACIÓN
# ============================================================


class ValidationError(ContentGeneratorError):
    """Errores de validación de entrada."""

    pass


class InvalidPlatformError(ValidationError):
    """Plataforma no válida."""

    SUPPORTED_PLATFORMS = ["linkedin", "twitter", "instagram"]

    def __init__(self, platform: str, **kwargs):
        super().__init__(
            message=f"Plataforma '{platform}' no soportada",
            details={
                "platform": platform,
                "supported": self.SUPPORTED_PLATFORMS,
            },
            **kwargs,
        )


class InvalidTopicError(ValidationError):
    """Tema vacío o inválido."""

    def __init__(self, topic: str, reason: str = "Tema inválido", **kwargs):
        super().__init__(
            message=reason, details={"topic": topic[:50] if topic else ""}, **kwargs
        )


# ============================================================
# ERRORES DE RECURSOS
# ============================================================


class ResourceError(ContentGeneratorError):
    """Errores de recursos del sistema."""

    pass


class MemoryLimitError(ResourceError):
    """Memoria insuficiente para la operación."""

    def __init__(self, available_gb: float, required_gb: float, **kwargs):
        super().__init__(
            message=f"Memoria insuficiente: {available_gb:.1f}GB disponible, {required_gb:.1f}GB requerido",
            details={"available_gb": available_gb, "required_gb": required_gb},
            **kwargs,
        )


class RateLimitError(ResourceError):
    """Se excedió el límite de peticiones."""

    def __init__(self, limit: int, window_seconds: int, **kwargs):
        super().__init__(
            message=f"Límite de {limit} peticiones por {window_seconds}s excedido",
            details={"limit": limit, "window_seconds": window_seconds},
            **kwargs,
        )
