# src/core/memory.py
"""
Content Memory - Sistema RAG con ChromaDB
Optimizado para M3 con 16GB RAM
"""
import uuid
from typing import Optional
import chromadb
from sentence_transformers import SentenceTransformer


class ContentMemory:
    """Sistema RAG para recuperar ejemplos de posts similares"""

    def __init__(
        self,
        db_path: str = "./data/chroma_db",
        collection_name: str = "successful_posts",
    ):
        self.client = chromadb.PersistentClient(path=db_path)

        # Modelo de embeddings ligero optimizado para M3
        self.embedder = SentenceTransformer(
            "all-MiniLM-L6-v2",  # Solo 80MB, muy rápido
            device="mps",  # Usar MPS en M3
        )

        # Colección optimizada para 16GB RAM
        self.collection = self.client.get_or_create_collection(
            name=collection_name, metadata={"hnsw:space": "cosine", "hnsw:M": 16}
        )

    async def find_similar_posts(
        self,
        topic: str,
        platform: Optional[str] = None,
        n_results: int = 3,
    ) -> list[dict]:
        """
        Encuentra posts similares para inspiración.

        Args:
            topic: Tema a buscar
            platform: Filtrar por plataforma (opcional)
            n_results: Número de resultados

        Returns:
            Lista de posts similares con metadatos
        """
        query_embedding = self.embedder.encode(topic)

        where_filter = {"platform": platform} if platform else None

        try:
            results = self.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=n_results,
                where=where_filter,
            )

            # Formatear resultados
            posts = []
            if results and results.get("documents"):
                for i, doc in enumerate(results["documents"][0]):
                    metadata = (
                        results["metadatas"][0][i] if results.get("metadatas") else {}
                    )
                    posts.append(
                        {
                            "content": doc,
                            "platform": metadata.get("platform", "unknown"),
                            "engagement": metadata.get("engagement", 0),
                            "language": metadata.get("language", "es"),
                        }
                    )

            return posts

        except Exception as e:
            print(f"Error en find_similar_posts: {e}")
            return []

    async def add_post(
        self,
        content: str,
        platform: str,
        language: str = "es",
        engagement: int = 0,
        tags: Optional[list[str]] = None,
    ) -> str:
        """
        Añade un post exitoso a la memoria.

        Args:
            content: Contenido del post
            platform: Plataforma donde se publicó
            language: Idioma del post
            engagement: Métricas de engagement
            tags: Etiquetas opcionales

        Returns:
            ID del documento añadido
        """
        doc_id = str(uuid.uuid4())
        embedding = self.embedder.encode(content)

        metadata = {
            "platform": platform,
            "language": language,
            "engagement": engagement,
        }
        if tags:
            metadata["tags"] = ",".join(tags)

        self.collection.add(
            ids=[doc_id],
            embeddings=[embedding.tolist()],
            documents=[content],
            metadatas=[metadata],
        )

        return doc_id

    async def add_posts_batch(
        self,
        posts: list[dict],
    ) -> list[str]:
        """
        Añade múltiples posts en batch.

        Args:
            posts: Lista de dicts con {content, platform, language, engagement}

        Returns:
            Lista de IDs añadidos
        """
        if not posts:
            return []

        ids = [str(uuid.uuid4()) for _ in posts]
        contents = [p["content"] for p in posts]
        embeddings = self.embedder.encode(contents)

        metadatas = [
            {
                "platform": p.get("platform", "linkedin"),
                "language": p.get("language", "es"),
                "engagement": p.get("engagement", 0),
            }
            for p in posts
        ]

        self.collection.add(
            ids=ids,
            embeddings=[e.tolist() for e in embeddings],
            documents=contents,
            metadatas=metadatas,
        )

        return ids

    def get_stats(self) -> dict:
        """Obtiene estadísticas de la memoria"""
        return {
            "total_posts": self.collection.count(),
            "collection_name": self.collection.name,
        }

    def clear(self) -> int:
        """Limpia toda la colección"""
        count = self.collection.count()
        # Eliminar y recrear colección
        self.client.delete_collection(self.collection.name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection.name, metadata={"hnsw:space": "cosine", "hnsw:M": 16}
        )
        return count
