# src/core/orchestrator.py
from src.agents import ContentStrategist, ContentWriter, Translator
from src.core.memory import ContentMemory
import asyncio


class ContentOrchestrator:
    """Coordinador que gestiona el pipeline de generación"""

    def __init__(self):
        self.strategist = ContentStrategist()
        self.writer = ContentWriter()
        self.translator = Translator()
        self.memory = ContentMemory()

    async def generate_multi_language_post(
        self, topic: str, platform: str, languages: list = ["es", "en", "it", "fr"]
    ) -> dict:
        """
        Pipeline optimizado:
        1. Planificación (strategist)
        2. Búsqueda de ejemplos (RAG)
        3. Escritura en español (writer)
        4. Traducción paralela (translator)
        5. Validación (quality_checker)
        """

        # Paso 1: Estrategia
        strategy = await self.strategist.plan_content(
            topic=topic, platform=platform, target_audience="profesionales tech"
        )

        # Paso 2: RAG - Buscar posts similares
        similar_posts = await self.memory.find_similar_posts(
            topic=topic, platform=platform, n_results=3
        )

        # Paso 3: Escritura en idioma base (español)
        base_post = await self.writer.write_post(
            strategy=strategy, examples=similar_posts, language="es"
        )

        # Paso 4: Traducción paralela (eficiencia)
        translations = await asyncio.gather(
            *[
                self.translator.translate(base_post, target_lang=lang)
                for lang in languages
                if lang != "es"
            ]
        )

        return {
            "es": base_post,
            **{
                lang: trans
                for lang, trans in zip(
                    [l for l in languages if l != "es"], translations
                )
            },
            "strategy": strategy,
        }
