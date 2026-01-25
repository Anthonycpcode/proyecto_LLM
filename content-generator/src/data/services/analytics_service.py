# src/data/services/analytics_service.py
"""
Servicio de Analytics - Análisis de rendimiento de posts

Proporciona:
- Métricas agregadas
- Análisis de qué funciona mejor
- Insights para mejorar estrategias
"""
from datetime import datetime, timedelta
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from loguru import logger

from src.data.models import PostAnalytics, HookType, PerformanceTier
from src.core.config import get_settings


class AnalyticsService:
    """
    Servicio de análisis y métricas.

    Uso:
        service = AnalyticsService(db)

        # Obtener resumen
        analytics = await service.get_summary()

        # Mejores hooks
        top_hooks = await service.get_top_hook_types()

        # Insights
        insights = await service.get_insights(platform="linkedin")
    """

    def __init__(self, database: AsyncIOMotorDatabase):
        settings = get_settings()
        self.examples_collection = database[settings.mongodb.collection_examples]
        self.generated_collection = database[settings.mongodb.collection_generated]
        self.analytics_collection = database[settings.mongodb.collection_analytics]

    async def get_summary(
        self,
        platform: Optional[str] = None,
        days: Optional[int] = None,
    ) -> PostAnalytics:
        """
        Obtiene un resumen de analytics.

        Args:
            platform: Filtrar por plataforma
            days: Últimos N días (None = todo el tiempo)
        """
        match_stage = {}

        if platform:
            match_stage["platform"] = platform

        if days:
            cutoff = datetime.utcnow() - timedelta(days=days)
            match_stage["added_at"] = {"$gte": cutoff}

        # Pipeline de agregación
        pipeline = [
            {"$match": match_stage} if match_stage else {"$match": {}},
            {
                "$group": {
                    "_id": None,
                    "total": {"$sum": 1},
                    "total_likes": {"$sum": "$metrics.likes"},
                    "total_comments": {"$sum": "$metrics.comments"},
                    "total_shares": {"$sum": "$metrics.shares"},
                    "total_impressions": {"$sum": "$metrics.impressions"},
                }
            },
        ]

        result = await self.examples_collection.aggregate(pipeline).to_list(1)

        if not result:
            return PostAnalytics(period="custom" if days else "all_time")

        data = result[0]

        # Calcular engagement rate promedio
        avg_engagement = 0.0
        if data["total_impressions"] > 0:
            total_interactions = (
                data["total_likes"] + data["total_comments"] + data["total_shares"]
            )
            avg_engagement = round(
                (total_interactions / data["total_impressions"]) * 100, 2
            )

        return PostAnalytics(
            period=f"last_{days}_days" if days else "all_time",
            total_examples=data["total"],
            avg_engagement_rate=avg_engagement,
            total_likes=data["total_likes"],
            total_comments=data["total_comments"],
            total_shares=data["total_shares"],
            calculated_at=datetime.utcnow(),
        )

    async def get_top_hook_types(
        self,
        platform: Optional[str] = None,
        limit: int = 5,
    ) -> list[dict]:
        """
        Obtiene los tipos de hook con mejor rendimiento.

        Returns:
            Lista de {hook_type, count, avg_engagement}
        """
        match_stage = {"hook_type": {"$ne": None}}
        if platform:
            match_stage["platform"] = platform

        pipeline = [
            {"$match": match_stage},
            {
                "$group": {
                    "_id": "$hook_type",
                    "count": {"$sum": 1},
                    "total_likes": {"$sum": "$metrics.likes"},
                    "total_impressions": {"$sum": "$metrics.impressions"},
                }
            },
            {
                "$project": {
                    "hook_type": "$_id",
                    "count": 1,
                    "avg_engagement": {
                        "$cond": [
                            {"$eq": ["$total_impressions", 0]},
                            0,
                            {
                                "$multiply": [
                                    {"$divide": ["$total_likes", "$total_impressions"]},
                                    100,
                                ]
                            },
                        ]
                    },
                }
            },
            {"$sort": {"avg_engagement": -1}},
            {"$limit": limit},
        ]

        results = []
        async for doc in self.examples_collection.aggregate(pipeline):
            results.append(
                {
                    "hook_type": doc["hook_type"],
                    "count": doc["count"],
                    "avg_engagement": round(doc["avg_engagement"], 2),
                }
            )

        return results

    async def get_top_topics(
        self,
        platform: Optional[str] = None,
        limit: int = 10,
    ) -> list[dict]:
        """
        Obtiene los topics más exitosos.

        Returns:
            Lista de {topic, count, avg_likes}
        """
        match_stage = {}
        if platform:
            match_stage["platform"] = platform

        pipeline = [
            {"$match": match_stage} if match_stage else {"$match": {}},
            {"$unwind": "$topic_tags"},
            {
                "$group": {
                    "_id": "$topic_tags",
                    "count": {"$sum": 1},
                    "avg_likes": {"$avg": "$metrics.likes"},
                }
            },
            {"$sort": {"avg_likes": -1}},
            {"$limit": limit},
        ]

        results = []
        async for doc in self.examples_collection.aggregate(pipeline):
            results.append(
                {
                    "topic": doc["_id"],
                    "count": doc["count"],
                    "avg_likes": round(doc["avg_likes"] or 0, 1),
                }
            )

        return results

    async def get_performance_distribution(
        self,
        platform: Optional[str] = None,
    ) -> dict[str, int]:
        """
        Obtiene la distribución por nivel de rendimiento.

        Returns:
            {viral: N, high: N, medium: N, low: N}
        """
        match_stage = {}
        if platform:
            match_stage["platform"] = platform

        pipeline = [
            {"$match": match_stage} if match_stage else {"$match": {}},
            {
                "$group": {
                    "_id": "$performance_tier",
                    "count": {"$sum": 1},
                }
            },
        ]

        distribution = {tier.value: 0 for tier in PerformanceTier}

        async for doc in self.examples_collection.aggregate(pipeline):
            if doc["_id"]:
                distribution[doc["_id"]] = doc["count"]

        return distribution

    async def get_insights(
        self,
        platform: str = "linkedin",
    ) -> dict:
        """
        Genera insights accionables basados en los datos.

        Returns:
            Diccionario con insights y recomendaciones
        """
        top_hooks = await self.get_top_hook_types(platform, limit=3)
        top_topics = await self.get_top_topics(platform, limit=5)
        distribution = await self.get_performance_distribution(platform)

        # Calcular word count promedio por tier
        pipeline = [
            {"$match": {"platform": platform}},
            {
                "$group": {
                    "_id": "$performance_tier",
                    "avg_words": {"$avg": "$word_count"},
                }
            },
        ]

        word_counts = {}
        async for doc in self.examples_collection.aggregate(pipeline):
            if doc["_id"]:
                word_counts[doc["_id"]] = round(doc["avg_words"] or 0)

        # Generar recomendaciones
        recommendations = []

        if top_hooks:
            best_hook = top_hooks[0]
            recommendations.append(
                f"🎯 Usa hooks tipo '{best_hook['hook_type']}' - "
                f"{best_hook['avg_engagement']}% engagement promedio"
            )

        if top_topics:
            topics_str = ", ".join([t["topic"] for t in top_topics[:3]])
            recommendations.append(f"📌 Topics que funcionan: {topics_str}")

        if word_counts:
            viral_words = word_counts.get("viral", 0)
            if viral_words > 0:
                recommendations.append(
                    f"📝 Posts virales tienen ~{viral_words} palabras en promedio"
                )

        return {
            "platform": platform,
            "top_hooks": top_hooks,
            "top_topics": top_topics,
            "performance_distribution": distribution,
            "avg_word_count_by_tier": word_counts,
            "recommendations": recommendations,
            "generated_at": datetime.utcnow().isoformat(),
        }

    async def save_analytics_snapshot(self, analytics: PostAnalytics) -> str:
        """Guarda un snapshot de analytics para histórico"""
        result = await self.analytics_collection.insert_one(analytics.model_dump())
        return str(result.inserted_id)
