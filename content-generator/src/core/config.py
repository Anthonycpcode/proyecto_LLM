# src/core/config.py
from typing import List
from functools import lru_cache

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """Configuración general de la aplicación."""

    model_config = SettingsConfigDict(
        env_prefix="",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="ContentGenerator", alias="ContentGenerator")
    app_env: str = Field(default="development", alias="APP_ENV")
    app_debug: bool = Field(default=True, alias="APP_DEBUG")

    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")

    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_json: bool = Field(default=False, alias="LOG_JSON")


class LLMSettings(BaseSettings):
    """Configuración de modelos LLM (Ollama)."""

    model_config = SettingsConfigDict(
        env_prefix="",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    strategist_model: str = Field(default="llama3.2:3b", alias="LLM_STRATEGIST_MODEL")
    writer_model: str = Field(default="deepseek-r1:7b", alias="LLM_WRITER_MODEL")
    translator_model: str = Field(default="llama3.2:3b", alias="LLM_TRANSLATOR_MODEL")

    temperature_strategist: float = Field(
        default=0.7, alias="LLM_TEMPERATURE_STRATEGIST"
    )
    temperature_writer: float = Field(default=0.8, alias="LLM_TEMPERATURE_WRITER")
    temperature_translator: float = Field(
        default=0.4, alias="LLM_TEMPERATURE_TRANSLATOR"
    )

    max_tokens: int = Field(default=1024, alias="LLM_MAX_TOKENS")


class ContentSettings(BaseSettings):
    """Configuración de contenido y lenguajes."""

    model_config = SettingsConfigDict(
        env_prefix="",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    default_platform: str = Field(default="linkedin", alias="DEFAULT_PLATFORM")
    base_language: str = Field(default="es", alias="BASE_LANGUAGE")
    default_audience: str = Field(
        default="profesionales tech", alias="DEFAULT_AUDIENCE"
    )

    # CSV -> list[str]
    supported_langs_raw: str = Field(default="es,en,it,fr", alias="SUPPORTED_LANGS")

    @computed_field(return_type=list[str])
    @property
    def supported_langs(self) -> list[str]:
        return [
            lang.strip() for lang in self.supported_langs_raw.split(",") if lang.strip()
        ]


class RAGSettings(BaseSettings):
    """Configuración de ChromaDB / RAG."""

    model_config = SettingsConfigDict(
        env_prefix="",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    chroma_db_dir: str = Field(default="./data/chroma_db", alias="CHROMA_DB_DIR")
    chroma_collection_posts: str = Field(
        default="successful_posts", alias="CHROMA_COLLECTION_POSTS"
    )


class CacheSettings(BaseSettings):
    """Configuración de caché y rendimiento."""

    model_config = SettingsConfigDict(
        env_prefix="",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    diskcache_dir: str = Field(default="./data/cache", alias="DISKCACHE_DIR")
    translation_cache_ttl: int = Field(default=86400, alias="TRANSLATION_CACHE_TTL")

    max_concurrent_jobs: int = Field(default=3, alias="MAX_CONCURRENT_JOBS")
    ram_warning_percent: int = Field(default=85, alias="RAM_WARNING_PERCENT")


class MCPSettings(BaseSettings):
    """Configuración del ecosistema MCP."""

    model_config = SettingsConfigDict(
        env_prefix="",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    enabled: bool = Field(default=True, alias="MCP_ENABLED")
    linkedin_server_name: str = Field(
        default="linkedin_server", alias="MCP_LINKEDIN_SERVER_NAME"
    )
    image_server_name: str = Field(
        default="image_server", alias="MCP_IMAGE_SERVER_NAME"
    )
    translation_server_name: str = Field(
        default="translation_server", alias="MCP_TRANSLATION_SERVER_NAME"
    )


class ImageSettings(BaseSettings):
    """Configuración de generación de imágenes."""

    model_config = SettingsConfigDict(
        env_prefix="",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    image_model_sd15: str = Field(
        default="runwayml/stable-diffusion-v1-5", alias="IMAGE_MODEL_SD15"
    )
    image_model_sdxl: str = Field(
        default="stabilityai/stable-diffusion-xl-base-1.0",
        alias="IMAGE_MODEL_SDXL",
    )
    image_device: str = Field(default="mps", alias="IMAGE_DEVICE")
    image_enable_sdxl_offload: bool = Field(
        default=True, alias="IMAGE_ENABLE_SDXL_OFFLOAD"
    )


class MongoDBSettings(BaseSettings):
    """Configuración de MongoDB Atlas."""

    model_config = SettingsConfigDict(
        env_prefix="",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Conexión
    uri: str = Field(
        default="mongodb://localhost:27017/",
        alias="MONGODB_URI",
        description="URI de conexión a MongoDB Atlas",
    )
    database: str = Field(
        default="content_generator",
        alias="MONGODB_DATABASE",
        description="Nombre de la base de datos",
    )

    # Colecciones
    collection_examples: str = Field(
        default="example_posts", alias="MONGODB_COLLECTION_EXAMPLES"
    )
    collection_generated: str = Field(
        default="generated_posts", alias="MONGODB_COLLECTION_GENERATED"
    )
    collection_analytics: str = Field(
        default="post_analytics", alias="MONGODB_COLLECTION_ANALYTICS"
    )

    # Pool de conexiones (optimizado para M3 16GB)
    min_pool_size: int = Field(default=1, alias="MONGODB_MIN_POOL_SIZE")
    max_pool_size: int = Field(default=10, alias="MONGODB_MAX_POOL_SIZE")
    timeout_ms: int = Field(default=5000, alias="MONGODB_TIMEOUT_MS")


class Settings(BaseSettings):
    """Configuración global, punto único de acceso."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app: AppSettings = AppSettings()
    llm: LLMSettings = LLMSettings()
    content: ContentSettings = ContentSettings()
    rag: RAGSettings = RAGSettings()
    cache: CacheSettings = CacheSettings()
    mcp: MCPSettings = MCPSettings()
    image: ImageSettings = ImageSettings()
    mongodb: MongoDBSettings = MongoDBSettings()


@lru_cache
def get_settings() -> Settings:
    """
    Punto de entrada recomendado para obtener settings en toda la app.
    Usa cache para evitar reread del .env. [web:80][web:87]
    """
    return Settings()
