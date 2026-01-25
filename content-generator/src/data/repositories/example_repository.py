# src/data/repositories/example_repository.py
"""
Repositorio de Posts de Ejemplo - CRUD para MongoDB Atlas

Gestiona posts exitosos que se usan para:
- Alimentar el RAG (ChromaDB)
- Aprender patrones de éxito
- Inspirar nuevos posts
"""
from datetime import datetime
from typing import Optional
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorCollection
from loguru import logger

from src.data.models import ExamplePost, PostMetrics, HookType, PerformanceTier
from src.core.config import get_settings


class ExampleRepository:
    """
    Repositorio para posts de ejemplo exitosos.

    Uso:
        repo = ExampleRepository(db)

        # Agregar ejemplo
        post_id = await repo.add(ExamplePost(content="...", platform="linkedin"))

        # Buscar por plataforma
        posts = await repo.find_by_platform("linkedin", min_engagement=3.0)

        # Obtener mejores posts
        top_posts = await repo.get_top_performers(limit=10)
    """

    def __init__(self, database):
        """
        Args:
            database: Base de datos MongoDB (AsyncIOMotorDatabase)
        """
        settings = get_settings()
        self.collection: AsyncIOMotorCollection = database[
            settings.mongodb.collection_examples
        ]

    async def add(self, post: ExamplePost) -> str:
        """
        Agrega un nuevo post de ejemplo.

        Args:
            post: ExamplePost a agregar

        Returns:
            ID del documento insertado
        """
        post_dict = post.model_dump(by_alias=True, exclude={"id"})
        post_dict["added_at"] = datetime.utcnow()

        # Calcular campos derivados
        post_dict["word_count"] = len(post.content.split())
        post_dict["has_emojis"] = any(ord(c) > 127 for c in post.content)
        post_dict["has_hashtags"] = "#" in post.content
        post_dict["has_links"] = "http" in post.content.lower()

        result = await self.collection.insert_one(post_dict)
        logger.info(f"✅ Ejemplo agregado: {result.inserted_id}")
        return str(result.inserted_id)

    async def add_many(self, posts: list[ExamplePost]) -> list[str]:
        """
        Agrega múltiples posts de ejemplo.

        Args:
            posts: Lista de ExamplePost

        Returns:
            Lista de IDs insertados
        """
        if not posts:
            return []

        posts_dicts = []
        for post in posts:
            post_dict = post.model_dump(by_alias=True, exclude={"id"})
            post_dict["added_at"] = datetime.utcnow()
            post_dict["word_count"] = len(post.content.split())
            posts_dicts.append(post_dict)

        result = await self.collection.insert_many(posts_dicts)
        logger.info(f"✅ {len(result.inserted_ids)} ejemplos agregados")
        return [str(id) for id in result.inserted_ids]

    async def get_by_id(self, post_id: str) -> Optional[ExamplePost]:
        """Obtiene un post por su ID"""
        doc = await self.collection.find_one({"_id": ObjectId(post_id)})
        if doc:
            doc["_id"] = str(doc["_id"])
            return ExamplePost(**doc)
        return None

    async def find_by_platform(
        self,
        platform: str,
        language: Optional[str] = None,
        min_engagement: Optional[float] = None,
        limit: int = 50,
    ) -> list[ExamplePost]:
        """
        Busca posts por plataforma con filtros opcionales.

        Args:
            platform: linkedin, twitter, instagram
            language: Filtrar por idioma (es, en, etc.)
            min_engagement: Engagement mínimo requerido
            limit: Máximo de resultados
        """
        query = {"platform": platform}

        if language:
            query["language"] = language

        if min_engagement:
            # Nota: engagement_rate es calculado, necesitamos filtrar en memoria
            # o almacenar el valor precalculado
            pass

        cursor = self.collection.find(query).limit(limit)

        posts = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            post = ExamplePost(**doc)

            # Filtrar por engagement si se especificó
            if min_engagement and post.metrics.engagement_rate < min_engagement:
                continue

            posts.append(post)

        return posts

    async def find_by_topic(
        self,
        topics: list[str],
        platform: Optional[str] = None,
        limit: int = 20,
    ) -> list[ExamplePost]:
        """
        Busca posts que contengan alguno de los topics.

        Args:
            topics: Lista de tags a buscar
            platform: Filtrar por plataforma
            limit: Máximo de resultados
        """
        query = {"topic_tags": {"$in": topics}}

        if platform:
            query["platform"] = platform

        cursor = self.collection.find(query).limit(limit)

        posts = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            posts.append(ExamplePost(**doc))

        return posts

    async def find_by_hook_type(
        self,
        hook_type: HookType,
        platform: Optional[str] = None,
        limit: int = 20,
    ) -> list[ExamplePost]:
        """Busca posts por tipo de hook"""
        query = {"hook_type": hook_type.value}

        if platform:
            query["platform"] = platform

        cursor = self.collection.find(query).limit(limit)

        posts = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            posts.append(ExamplePost(**doc))

        return posts

    async def get_top_performers(
        self,
        platform: Optional[str] = None,
        tier: PerformanceTier = PerformanceTier.HIGH,
        limit: int = 10,
    ) -> list[ExamplePost]:
        """
        Obtiene los posts con mejor rendimiento.

        Args:
            platform: Filtrar por plataforma
            tier: Nivel mínimo de rendimiento (HIGH, VIRAL)
            limit: Máximo de resultados
        """
        tiers_to_include = [tier.value]
        if tier == PerformanceTier.HIGH:
            tiers_to_include.append(PerformanceTier.VIRAL.value)

        query = {"performance_tier": {"$in": tiers_to_include}}

        if platform:
            query["platform"] = platform

        # Ordenar por likes descendente
        cursor = self.collection.find(query).sort("metrics.likes", -1).limit(limit)

        posts = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            posts.append(ExamplePost(**doc))

        return posts

    async def get_random_samples(
        self,
        platform: Optional[str] = None,
        count: int = 3,
    ) -> list[ExamplePost]:
        """Obtiene posts aleatorios para variedad"""
        pipeline = [{"$sample": {"size": count}}]

        if platform:
            pipeline.insert(0, {"$match": {"platform": platform}})

        posts = []
        async for doc in self.collection.aggregate(pipeline):
            doc["_id"] = str(doc["_id"])
            posts.append(ExamplePost(**doc))

        return posts

    async def update_metrics(
        self,
        post_id: str,
        metrics: PostMetrics,
    ) -> bool:
        """Actualiza las métricas de un post"""
        result = await self.collection.update_one(
            {"_id": ObjectId(post_id)},
            {
                "$set": {
                    "metrics": metrics.model_dump(),
                    "performance_tier": metrics.performance_tier.value,
                }
            },
        )
        return result.modified_count > 0

    async def mark_as_synced(self, post_id: str) -> bool:
        """Marca un post como sincronizado con ChromaDB"""
        result = await self.collection.update_one(
            {"_id": ObjectId(post_id)}, {"$set": {"embedding_synced": True}}
        )
        return result.modified_count > 0

    async def get_unsynced(self, limit: int = 100) -> list[ExamplePost]:
        """Obtiene posts no sincronizados con ChromaDB"""
        cursor = self.collection.find({"embedding_synced": {"$ne": True}}).limit(limit)

        posts = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            posts.append(ExamplePost(**doc))

        return posts

    async def delete(self, post_id: str) -> bool:
        """Elimina un post de ejemplo"""
        result = await self.collection.delete_one({"_id": ObjectId(post_id)})
        return result.deleted_count > 0

    async def count(self, platform: Optional[str] = None) -> int:
        """Cuenta el total de ejemplos"""
        query = {"platform": platform} if platform else {}
        return await self.collection.count_documents(query)

    async def get_stats(self) -> dict:
        """Obtiene estadísticas del repositorio"""
        pipeline = [
            {
                "$group": {
                    "_id": "$platform",
                    "count": {"$sum": 1},
                    "avg_likes": {"$avg": "$metrics.likes"},
                    "avg_comments": {"$avg": "$metrics.comments"},
                }
            }
        ]

        stats = {"platforms": {}, "total": 0}
        async for doc in self.collection.aggregate(pipeline):
            stats["platforms"][doc["_id"]] = {
                "count": doc["count"],
                "avg_likes": round(doc["avg_likes"] or 0, 1),
                "avg_comments": round(doc["avg_comments"] or 0, 1),
            }
            stats["total"] += doc["count"]

        return stats
