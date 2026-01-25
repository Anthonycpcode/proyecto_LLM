# src/data/repositories/generated_repository.py
"""
Repositorio de Posts Generados - CRUD para MongoDB Atlas

Almacena posts generados por el sistema para:
- Historial de generaciones
- Seguimiento de publicaciones
- Análisis de rendimiento
"""
from datetime import datetime
from typing import Optional
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorCollection
from loguru import logger

from src.data.models import GeneratedPost, PostMetrics
from src.core.config import get_settings


class GeneratedRepository:
    """
    Repositorio para posts generados por el sistema.

    Uso:
        repo = GeneratedRepository(db)

        # Guardar post generado
        post_id = await repo.save(GeneratedPost(content="...", strategy={...}))

        # Buscar por estado
        drafts = await repo.find_by_status("draft")

        # Marcar como publicado
        await repo.mark_published(post_id)
    """

    def __init__(self, database):
        """
        Args:
            database: Base de datos MongoDB (AsyncIOMotorDatabase)
        """
        settings = get_settings()
        self.collection: AsyncIOMotorCollection = database[
            settings.mongodb.collection_generated
        ]

    async def save(self, post: GeneratedPost) -> str:
        """
        Guarda un nuevo post generado.

        Args:
            post: GeneratedPost a guardar

        Returns:
            ID del documento insertado
        """
        post_dict = post.model_dump(by_alias=True, exclude={"id"})
        post_dict["created_at"] = datetime.utcnow()
        post_dict["updated_at"] = datetime.utcnow()

        result = await self.collection.insert_one(post_dict)
        logger.info(f"✅ Post generado guardado: {result.inserted_id}")
        return str(result.inserted_id)

    async def get_by_id(self, post_id: str) -> Optional[GeneratedPost]:
        """Obtiene un post por su ID"""
        doc = await self.collection.find_one({"_id": ObjectId(post_id)})
        if doc:
            doc["_id"] = str(doc["_id"])
            return GeneratedPost(**doc)
        return None

    async def find_by_status(
        self,
        status: str,
        platform: Optional[str] = None,
        limit: int = 50,
    ) -> list[GeneratedPost]:
        """
        Busca posts por estado.

        Args:
            status: draft, published, archived
            platform: Filtrar por plataforma
            limit: Máximo de resultados
        """
        query = {"status": status}

        if platform:
            query["platform"] = platform

        cursor = self.collection.find(query).sort("created_at", -1).limit(limit)

        posts = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            posts.append(GeneratedPost(**doc))

        return posts

    async def find_recent(
        self,
        days: int = 7,
        platform: Optional[str] = None,
        limit: int = 50,
    ) -> list[GeneratedPost]:
        """Obtiene posts generados recientemente"""
        from datetime import timedelta

        cutoff = datetime.utcnow() - timedelta(days=days)
        query = {"created_at": {"$gte": cutoff}}

        if platform:
            query["platform"] = platform

        cursor = self.collection.find(query).sort("created_at", -1).limit(limit)

        posts = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            posts.append(GeneratedPost(**doc))

        return posts

    async def update(self, post_id: str, updates: dict) -> bool:
        """
        Actualiza campos de un post.

        Args:
            post_id: ID del post
            updates: Diccionario con campos a actualizar
        """
        updates["updated_at"] = datetime.utcnow()

        result = await self.collection.update_one(
            {"_id": ObjectId(post_id)}, {"$set": updates}
        )
        return result.modified_count > 0

    async def mark_published(
        self,
        post_id: str,
        published_url: Optional[str] = None,
    ) -> bool:
        """Marca un post como publicado"""
        updates = {
            "status": "published",
            "published_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }

        if published_url:
            updates["published_url"] = published_url

        result = await self.collection.update_one(
            {"_id": ObjectId(post_id)}, {"$set": updates}
        )
        return result.modified_count > 0

    async def update_metrics(
        self,
        post_id: str,
        metrics: PostMetrics,
    ) -> bool:
        """Actualiza las métricas de un post publicado"""
        result = await self.collection.update_one(
            {"_id": ObjectId(post_id)},
            {
                "$set": {
                    "metrics": metrics.model_dump(),
                    "updated_at": datetime.utcnow(),
                }
            },
        )
        return result.modified_count > 0

    async def add_revision(
        self,
        post_id: str,
        new_content: str,
        reason: str,
    ) -> bool:
        """
        Agrega una revisión al historial.

        Args:
            post_id: ID del post
            new_content: Nuevo contenido
            reason: Razón del cambio
        """
        # Obtener contenido actual para historial
        current = await self.get_by_id(post_id)
        if not current:
            return False

        revision = {
            "previous_content": current.content,
            "reason": reason,
            "revised_at": datetime.utcnow().isoformat(),
        }

        result = await self.collection.update_one(
            {"_id": ObjectId(post_id)},
            {
                "$set": {
                    "content": new_content,
                    "updated_at": datetime.utcnow(),
                },
                "$push": {"revision_history": revision},
            },
        )
        return result.modified_count > 0

    async def archive(self, post_id: str) -> bool:
        """Archiva un post"""
        return await self.update(post_id, {"status": "archived"})

    async def delete(self, post_id: str) -> bool:
        """Elimina un post generado"""
        result = await self.collection.delete_one({"_id": ObjectId(post_id)})
        return result.deleted_count > 0

    async def count(
        self,
        status: Optional[str] = None,
        platform: Optional[str] = None,
    ) -> int:
        """Cuenta posts generados"""
        query = {}
        if status:
            query["status"] = status
        if platform:
            query["platform"] = platform
        return await self.collection.count_documents(query)

    async def get_stats(self) -> dict:
        """Obtiene estadísticas de posts generados"""
        pipeline = [
            {
                "$group": {
                    "_id": {"status": "$status", "platform": "$platform"},
                    "count": {"$sum": 1},
                    "avg_quality": {"$avg": "$quality_score"},
                }
            }
        ]

        stats = {"by_status": {}, "by_platform": {}, "total": 0}

        async for doc in self.collection.aggregate(pipeline):
            status = doc["_id"]["status"]
            platform = doc["_id"]["platform"]

            if status not in stats["by_status"]:
                stats["by_status"][status] = 0
            stats["by_status"][status] += doc["count"]

            if platform not in stats["by_platform"]:
                stats["by_platform"][platform] = 0
            stats["by_platform"][platform] += doc["count"]

            stats["total"] += doc["count"]

        return stats
