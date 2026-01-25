# src/agents/content_strategist.py
"""
Content Strategist Agent - Optimizado para M3 con 16GB RAM
Usa llama3.2:3b para tareas de planificación eficientes
"""
import json
import re
from typing import Optional

from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field


class ContentStrategy(BaseModel):
    """Esquema de la estrategia de contenido"""

    angle: str = Field(description="Ángulo único del post")
    hooks: list[str] = Field(description="3 hooks iniciales para captar atención")
    hashtags: list[str] = Field(description="5 hashtags relevantes")
    cta: str = Field(description="Call-to-action efectivo")
    tone: str = Field(default="profesional", description="Tono del contenido")
    key_points: list[str] = Field(
        default_factory=list, description="Puntos clave a cubrir"
    )


class ContentStrategist:
    """
    Agente que planifica la estrategia del post.
    Optimizado para M3: usa modelo ligero y contexto reducido.
    """

    def __init__(
        self,
        model: str = "llama3.2:3b",
        temperature: float = 0.7,
        num_ctx: int = 2048,
    ):
        self.llm = ChatOllama(
            model=model,
            temperature=temperature,
            num_ctx=num_ctx,
            num_gpu=99,  # Usar todas las capas GPU disponibles (MPS)
        )
        self.parser = JsonOutputParser(pydantic_object=ContentStrategy)

    async def plan_content(
        self,
        topic: str,
        platform: str,
        target_audience: str,
        additional_context: Optional[str] = None,
    ) -> dict:
        """
        Genera estructura del contenido.

        Args:
            topic: Tema principal del post
            platform: Plataforma destino (linkedin, twitter, instagram)
            target_audience: Audiencia objetivo
            additional_context: Contexto adicional opcional

        Returns:
            dict: {angle, hooks, hashtags, cta, tone, key_points}
        """
        # Ajustar límites según plataforma
        platform_limits = {
            "linkedin": {"chars": 3000, "hashtags": 5},
            "twitter": {"chars": 280, "hashtags": 3},
            "instagram": {"chars": 2200, "hashtags": 30},
        }
        limits = platform_limits.get(platform.lower(), platform_limits["linkedin"])

        prompt = PromptTemplate.from_template(
            """Eres un estratega de contenido experto en redes sociales.

Tema: {topic}
Plataforma: {platform}
Audiencia: {target_audience}
Límite de caracteres: {char_limit}
Número de hashtags recomendados: {hashtag_limit}
{context_section}

Genera una estrategia de contenido en formato JSON con esta estructura exacta:
{{
    "angle": "Un ángulo único y diferenciador para abordar el tema",
    "hooks": ["Hook 1 (pregunta provocadora)", "Hook 2 (dato sorprendente)", "Hook 3 (historia personal)"],
    "hashtags": ["#hashtag1", "#hashtag2", "#hashtag3", "#hashtag4", "#hashtag5"],
    "cta": "Un call-to-action específico y actionable",
    "tone": "profesional/casual/inspirador/educativo",
    "key_points": ["Punto clave 1", "Punto clave 2", "Punto clave 3"]
}}

Responde SOLO con el JSON, sin explicaciones adicionales."""
        )

        context_section = (
            f"Contexto adicional: {additional_context}" if additional_context else ""
        )

        chain = prompt | self.llm

        try:
            response = await chain.ainvoke(
                {
                    "topic": topic,
                    "platform": platform,
                    "target_audience": target_audience,
                    "char_limit": limits["chars"],
                    "hashtag_limit": limits["hashtags"],
                    "context_section": context_section,
                }
            )

            # Extraer JSON del contenido de respuesta
            content = (
                response.content if hasattr(response, "content") else str(response)
            )

            # Limpiar y parsear JSON
            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                strategy_dict = json.loads(json_match.group())
                # Validar con Pydantic
                strategy = ContentStrategy(**strategy_dict)
                return strategy.model_dump()
            else:
                # Fallback si no se encuentra JSON válido
                return self._create_fallback_strategy(topic, platform, limits)

        except Exception as e:
            print(f"Error en plan_content: {e}")
            return self._create_fallback_strategy(topic, platform, limits)

    def _create_fallback_strategy(
        self, topic: str, platform: str, limits: dict
    ) -> dict:
        """Estrategia de respaldo si falla el LLM"""
        return ContentStrategy(
            angle=f"Perspectiva única sobre {topic}",
            hooks=[
                f"¿Sabías que {topic} está cambiando todo?",
                f"La verdad sobre {topic} que nadie te cuenta",
                f"Mi experiencia con {topic}: lecciones aprendidas",
            ],
            hashtags=[
                f"#{topic.replace(' ', '').lower()}",
                "#contenido",
                "#aprendizaje",
                "#desarrollo",
                "#innovación",
            ][: limits["hashtags"]],
            cta="¿Qué opinas? Comparte tu experiencia en los comentarios 👇",
            tone="profesional",
            key_points=[
                f"Introducción a {topic}",
                "Beneficios principales",
                "Cómo implementarlo",
            ],
        ).model_dump()

    async def refine_strategy(self, strategy: dict, feedback: str) -> dict:
        """Refina una estrategia existente basándose en feedback"""
        prompt = PromptTemplate.from_template(
            """Estrategia actual:
{strategy}

Feedback recibido: {feedback}

Mejora la estrategia manteniendo el formato JSON original.
Responde SOLO con el JSON mejorado."""
        )

        chain = prompt | self.llm

        try:
            response = await chain.ainvoke(
                {
                    "strategy": json.dumps(strategy, indent=2, ensure_ascii=False),
                    "feedback": feedback,
                }
            )

            content = (
                response.content if hasattr(response, "content") else str(response)
            )
            json_match = re.search(r"\{.*\}", content, re.DOTALL)

            if json_match:
                return json.loads(json_match.group())
            return strategy

        except Exception:
            return strategy
