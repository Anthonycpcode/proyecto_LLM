# src/agents/content_writer.py
"""
Content Writer Agent - Optimizado para M3 con 16GB RAM
Usa llama3.2:3b para escritura rápida y eficiente en memoria
"""
import re
from typing import Optional

from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from pydantic import BaseModel, Field


class WrittenPost(BaseModel):
    """Esquema del post escrito"""

    content: str = Field(description="Contenido completo del post")
    title: Optional[str] = Field(default=None, description="Título si aplica")
    emoji_usage: list[str] = Field(default_factory=list, description="Emojis usados")
    word_count: int = Field(default=0, description="Conteo de palabras")


class ContentWriter:
    """
    Agente escritor optimizado para M3 16GB.
    Usa llama3.2:3b (2GB) para balance velocidad/calidad.
    """

    def __init__(
        self,
        model: str = "llama3.2:3b",  # Modelo ligero instalado
        temperature: float = 0.8,
        num_ctx: int = 4096,
    ):
        self.llm = ChatOllama(
            model=model,
            temperature=temperature,
            num_ctx=num_ctx,
            num_gpu=99,  # MPS acceleration
        )

    async def write_post(
        self,
        strategy: dict,
        language: str = "es",
        examples: Optional[list] = None,
    ) -> str:
        """
        Escribe el post basándose en la estrategia.

        Args:
            strategy: Estrategia generada por ContentStrategist
            language: Idioma del post
            examples: Posts de ejemplo similares (RAG)

        Returns:
            str: Post completo escrito
        """
        # Preparar sección de ejemplos si existen
        examples_section = ""
        if examples:
            examples_section = "Posts de ejemplo exitosos:\n"
            for i, ex in enumerate(examples[:3], 1):  # Máximo 3 ejemplos
                content = ex.get("content", ex) if isinstance(ex, dict) else str(ex)
                examples_section += f"Ejemplo {i}:\n{content[:500]}...\n\n"

        # Construir el prompt
        prompt = PromptTemplate.from_template(
            """Eres un escritor de contenido experto para redes sociales.

ESTRATEGIA:
- Ángulo: {angle}
- Hooks sugeridos: {hooks}
- Tono: {tone}
- Puntos clave: {key_points}
- Hashtags: {hashtags}
- Call-to-action: {cta}

{examples_section}

INSTRUCCIONES:
1. Escribe un post en {language} que siga la estrategia
2. Usa uno de los hooks sugeridos para empezar
3. Desarrolla los puntos clave de forma natural
4. Incluye el call-to-action al final
5. Añade los hashtags al final
6. Usa emojis apropiados para engagement
7. Mantén un tono {tone}

Escribe SOLO el post, sin explicaciones. El post debe ser directo y listo para publicar."""
        )

        # Extraer datos de la estrategia
        angle = strategy.get("angle", "Perspectiva general")
        hooks = ", ".join(strategy.get("hooks", ["Hook genérico"]))
        tone = strategy.get("tone", "profesional")
        key_points = ", ".join(strategy.get("key_points", []))
        hashtags = " ".join(strategy.get("hashtags", []))
        cta = strategy.get("cta", "Comenta tu opinión")

        chain = prompt | self.llm

        try:
            response = await chain.ainvoke(
                {
                    "angle": angle,
                    "hooks": hooks,
                    "tone": tone,
                    "key_points": key_points,
                    "hashtags": hashtags,
                    "cta": cta,
                    "examples_section": examples_section,
                    "language": self._get_language_name(language),
                }
            )

            content = (
                response.content if hasattr(response, "content") else str(response)
            )

            # Limpiar el contenido (remover etiquetas de pensamiento de DeepSeek)
            content = self._clean_deepseek_output(content)

            return content.strip()

        except Exception as e:
            print(f"Error en write_post: {e}")
            return self._create_fallback_post(strategy, language)

    def _clean_deepseek_output(self, content: str) -> str:
        """Limpia la salida de DeepSeek removiendo etiquetas de pensamiento"""
        # Remover bloques <think>...</think>
        content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL)
        # Remover otros patrones de razonamiento
        content = re.sub(r"\[thinking\].*?\[/thinking\]", "", content, flags=re.DOTALL)
        return content.strip()

    def _get_language_name(self, code: str) -> str:
        """Convierte código de idioma a nombre completo"""
        languages = {
            "es": "español",
            "en": "inglés",
            "it": "italiano",
            "fr": "francés",
            "de": "alemán",
            "pt": "portugués",
        }
        return languages.get(code.lower(), "español")

    def _create_fallback_post(self, strategy: dict, language: str) -> str:
        """Post de respaldo si falla el LLM"""
        hooks = strategy.get("hooks", ["Un tema interesante"])
        cta = strategy.get("cta", "¿Qué opinas?")
        hashtags = " ".join(strategy.get("hashtags", ["#contenido"]))

        return f"""{hooks[0] if hooks else '💡 Reflexión del día'}

{strategy.get('angle', 'Hoy quiero compartir algo importante contigo.')}

{cta}

{hashtags}"""

    async def improve_post(self, post: str, feedback: str, language: str = "es") -> str:
        """Mejora un post existente basándose en feedback"""
        prompt = PromptTemplate.from_template(
            """Post actual:
{post}

Feedback: {feedback}

Mejora el post manteniendo su esencia pero incorporando el feedback.
Escribe SOLO el post mejorado en {language}, sin explicaciones."""
        )

        chain = prompt | self.llm

        try:
            response = await chain.ainvoke(
                {
                    "post": post,
                    "feedback": feedback,
                    "language": self._get_language_name(language),
                }
            )

            content = (
                response.content if hasattr(response, "content") else str(response)
            )
            return self._clean_deepseek_output(content).strip()

        except Exception:
            return post

    async def generate_variations(
        self, post: str, num_variations: int = 3
    ) -> list[str]:
        """Genera variaciones de un post para A/B testing"""
        prompt = PromptTemplate.from_template(
            """Post original:
{post}

Genera {num_variations} variaciones del post, cada una con un enfoque diferente:
1. Variación más emocional
2. Variación más directa/profesional
3. Variación con formato de lista

Separa cada variación con "---"
Escribe SOLO las variaciones, sin explicaciones."""
        )

        chain = prompt | self.llm

        try:
            response = await chain.ainvoke(
                {
                    "post": post,
                    "num_variations": num_variations,
                }
            )

            content = (
                response.content if hasattr(response, "content") else str(response)
            )
            content = self._clean_deepseek_output(content)

            # Dividir por separadores
            variations = [v.strip() for v in content.split("---") if v.strip()]
            return variations[:num_variations]

        except Exception:
            return [post]
