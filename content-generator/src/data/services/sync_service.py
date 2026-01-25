# src/data/services/sync_service.py
"""
Servicio de Sincronización MongoDB ↔ ChromaDB

Este servicio mantiene sincronizados los posts de ejemplo entre:
- MongoDB Atlas: Almacenamiento persistente con métricas y metadata
- ChromaDB: Base de datos vectorial para búsqueda semántica

Flujo de sincronización:
1. Los posts se guardan primero en MongoDB (fuente de verdad)
2. Se generan embeddings y se sincronizan a ChromaDB
3. Se marca el post como sincronizado en MongoDB
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional, Dict, Any, TYPE_CHECKING
import asyncio

from loguru import logger

from src.core.config import get_settings

if TYPE_CHECKING:
    from src.data.repositories.example_repository import ExampleRepository
    from src.data.models.post_models import ExamplePost


class SyncService:
    """
    Servicio para sincronizar datos entre MongoDB y ChromaDB.

    Responsabilidades:
    - Sincronizar posts de ejemplo a ChromaDB para RAG
    - Mantener consistencia entre ambas bases de datos
    - Manejar sincronización incremental (solo cambios)
    - Proporcionar métricas de sincronización
    """

    def __init__(self, example_repo: Optional["ExampleRepository"] = None):
        self.settings = get_settings()
        self.example_repo = example_repo
        self._chroma_client = None
        self._chroma_collection = None

    async def _ensure_repos(self) -> None:
        """Asegura que los repositorios estén inicializados"""
        if self.example_repo is None:
            # Import lazy para evitar circularidad
            from src.data.mongodb_client import get_mongodb_client
            from src.data.repositories.example_repository import ExampleRepository

            mongo_client = get_mongodb_client()
            await mongo_client.connect()
            db = mongo_client.get_database()
            self.example_repo = ExampleRepository(db)

    def _get_chroma_collection(self):
        """Obtiene o crea la colección de ChromaDB"""
        if self._chroma_collection is not None:
            return self._chroma_collection

        try:
            import chromadb
            from chromadb.config import Settings as ChromaSettings

            # Inicializar cliente de ChromaDB
            self._chroma_client = chromadb.PersistentClient(
                path=self.settings.rag.chroma_db_dir,
                settings=ChromaSettings(anonymized_telemetry=False),
            )

            # Obtener o crear colección
            self._chroma_collection = self._chroma_client.get_or_create_collection(
                name=self.settings.rag.chroma_collection_posts,
                metadata={"description": "Posts de ejemplo exitosos para RAG"},
            )

            logger.info(
                f"✅ ChromaDB colección inicializada: {self.settings.rag.chroma_collection_posts}"
            )
            return self._chroma_collection

        except Exception as e:
            logger.error(f"❌ Error inicializando ChromaDB: {e}")
            raise

    async def sync_post_to_chroma(self, post: "ExamplePost") -> bool:
        """
        Sincroniza un post individual a ChromaDB.

        Args:
            post: Post de ejemplo a sincronizar

        Returns:
            True si la sincronización fue exitosa
        """
        try:
            collection = self._get_chroma_collection()

            # Preparar documento para ChromaDB
            doc_id = str(post.id)

            # Crear texto combinado para embedding
            document_text = self._create_document_text(post)

            # Metadata para filtrado (usando campos reales del modelo)
            metadata = {
                "platform": post.platform,
                "hook_type": post.hook_type.value if post.hook_type else "unknown",
                "topics": ",".join(post.topic_tags) if post.topic_tags else "",
                "language": post.language,
                "engagement_rate": (
                    post.metrics.engagement_rate if post.metrics else 0.0
                ),
                "author": post.author or "unknown",
                "synced_at": datetime.now(timezone.utc).isoformat(),
            }

            # Upsert en ChromaDB
            collection.upsert(
                ids=[doc_id], documents=[document_text], metadatas=[metadata]
            )

            # Marcar como sincronizado en MongoDB
            await self.example_repo.mark_as_synced(post.id)

            logger.debug(f"✅ Post sincronizado a ChromaDB: {doc_id[:8]}...")
            return True

        except Exception as e:
            logger.error(f"❌ Error sincronizando post {post.id}: {e}")
            return False

    def _create_document_text(self, post: "ExamplePost") -> str:
        """Crea el texto del documento para embedding"""
        parts = []

        # Contenido principal (lo más importante)
        parts.append(f"Contenido: {post.content}")

        # Contexto adicional
        if post.topic_tags:
            parts.append(f"Temas: {', '.join(post.topic_tags)}")

        # Tipo de hook
        if post.hook_type:
            parts.append(f"Tipo de hook: {post.hook_type.value}")

        # Plataforma y tono
        parts.append(f"Plataforma: {post.platform}")
        parts.append(f"Tono: {post.tone}")

        return "\n\n".join(parts)

    async def sync_all_pending(self) -> Dict[str, Any]:
        """
        Sincroniza todos los posts pendientes de MongoDB a ChromaDB.

        Returns:
            Estadísticas de sincronización
        """
        await self._ensure_repos()

        # Import lazy
        from src.data.mongodb_client import get_mongodb_client
        from src.data.models.post_models import ExamplePost

        stats = {
            "total": 0,
            "synced": 0,
            "failed": 0,
            "already_synced": 0,
            "started_at": datetime.now(timezone.utc).isoformat(),
        }

        try:
            # Obtener posts no sincronizados
            # El modelo usa 'embedding_synced' en lugar de 'synced_to_chroma'
            from src.data.mongodb_client import get_mongodb_client

            db = get_mongodb_client().get_database()
            collection = db[self.settings.mongodb.collection_examples]

            cursor = collection.find({"embedding_synced": False})
            pending_posts = await cursor.to_list(length=None)

            stats["total"] = len(pending_posts)

            for doc in pending_posts:
                try:
                    # Convertir _id a string si es ObjectId
                    if "_id" in doc:
                        doc["_id"] = str(doc["_id"])

                    # Import lazy del modelo
                    from src.data.models.post_models import ExamplePost

                    post = ExamplePost(**doc)
                    success = await self.sync_post_to_chroma(post)

                    if success:
                        stats["synced"] += 1
                    else:
                        stats["failed"] += 1

                except Exception as e:
                    logger.error(f"Error procesando post {doc.get('_id')}: {e}")
                    stats["failed"] += 1

            stats["completed_at"] = datetime.now(timezone.utc).isoformat()
            logger.info(f"📊 Sincronización completada: {stats}")

            return stats

        except Exception as e:
            logger.error(f"❌ Error en sincronización masiva: {e}")
            stats["error"] = str(e)
            return stats

    async def full_resync(self) -> Dict[str, Any]:
        """
        Resincroniza TODOS los posts (útil para reconstruir ChromaDB).

        ⚠️ ADVERTENCIA: Esto elimina todos los datos de ChromaDB y los recrea.

        Returns:
            Estadísticas de sincronización
        """
        await self._ensure_repos()

        # Import lazy
        from src.data.mongodb_client import get_mongodb_client

        logger.warning("🔄 Iniciando resincronización completa...")

        stats = {
            "total": 0,
            "synced": 0,
            "failed": 0,
            "started_at": datetime.now(timezone.utc).isoformat(),
        }

        try:
            # Limpiar colección de ChromaDB
            collection = self._get_chroma_collection()

            # Obtener todos los IDs existentes y eliminarlos
            existing = collection.get()
            if existing["ids"]:
                collection.delete(ids=existing["ids"])
                logger.info(
                    f"🗑️ Eliminados {len(existing['ids'])} documentos de ChromaDB"
                )

            # Resetear flags de sincronización en MongoDB
            from src.data.mongodb_client import get_mongodb_client

            db = get_mongodb_client().get_database()
            mongo_collection = db[self.settings.mongodb.collection_examples]

            await mongo_collection.update_many(
                {}, {"$set": {"embedding_synced": False}}
            )

            # Sincronizar todos
            return await self.sync_all_pending()

        except Exception as e:
            logger.error(f"❌ Error en resincronización: {e}")
            stats["error"] = str(e)
            return stats

    async def get_sync_status(self) -> Dict[str, Any]:
        """
        Obtiene el estado actual de sincronización.

        Returns:
            Estado de sincronización con contadores
        """
        await self._ensure_repos()

        # Import lazy
        from src.data.mongodb_client import get_mongodb_client, init_mongodb

        try:
            client = get_mongodb_client()
            # Asegurar conexión
            if client._async_client is None:
                await client.connect()
            db = client.get_database()
            collection = db[self.settings.mongodb.collection_examples]

            # Contadores (usando 'embedding_synced' del modelo)
            total = await collection.count_documents({})
            synced = await collection.count_documents({"embedding_synced": True})
            pending = await collection.count_documents({"embedding_synced": False})

            # Info de ChromaDB
            chroma_collection = self._get_chroma_collection()
            chroma_count = chroma_collection.count()

            return {
                "mongodb": {"total": total, "synced": synced, "pending": pending},
                "chromadb": {
                    "documents": chroma_count,
                    "collection": self.settings.rag.chroma_collection_posts,
                },
                "in_sync": synced == chroma_count,
                "checked_at": datetime.now(timezone.utc).isoformat(),
            }

        except Exception as e:
            logger.error(f"❌ Error obteniendo estado de sync: {e}")
            return {"error": str(e)}

    async def search_similar(
        self,
        query: str,
        n_results: int = 5,
        platform: Optional[str] = None,
        min_engagement: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        """
        Busca posts similares usando ChromaDB (búsqueda semántica).

        Args:
            query: Texto de búsqueda
            n_results: Número de resultados
            platform: Filtrar por plataforma
            min_engagement: Engagement mínimo

        Returns:
            Lista de posts similares con scores
        """
        try:
            collection = self._get_chroma_collection()

            # Construir filtros
            where_filter = {}
            if platform:
                where_filter["platform"] = platform
            if min_engagement is not None:
                where_filter["engagement_rate"] = {"$gte": min_engagement}

            # Búsqueda
            results = collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where_filter if where_filter else None,
                include=["documents", "metadatas", "distances"],
            )

            # Formatear resultados
            formatted = []
            if results and results["ids"] and results["ids"][0]:
                for i, doc_id in enumerate(results["ids"][0]):
                    formatted.append(
                        {
                            "id": doc_id,
                            "content": (
                                results["documents"][0][i]
                                if results["documents"]
                                else None
                            ),
                            "metadata": (
                                results["metadatas"][0][i]
                                if results["metadatas"]
                                else {}
                            ),
                            "similarity": (
                                1 - results["distances"][0][i]
                                if results["distances"]
                                else 0
                            ),
                        }
                    )

            return formatted

        except Exception as e:
            logger.error(f"❌ Error en búsqueda semántica: {e}")
            return []


# Función de utilidad para obtener instancia
_sync_service: Optional[SyncService] = None


def get_sync_service() -> SyncService:
    """Obtiene instancia singleton del servicio de sincronización"""
    global _sync_service
    if _sync_service is None:
        _sync_service = SyncService()
    return _sync_service
