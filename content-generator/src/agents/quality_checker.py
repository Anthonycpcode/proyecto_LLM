# src/agents/quality_checker.py
"""
Quality Checker Agent - Optimizado para M3 con 16GB RAM
Valida y mejora la calidad del contenido generado
"""
import re
from typing import Optional, Literal

from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate


class QualityReport(BaseModel):
    """
    Reporte de calidad del contenido.

    Modelo Pydantic para compatibilidad con FastAPI
    y serialización automática.
    """

    score: float = Field(..., ge=0, le=10, description="Puntuación de calidad (0-10)")
    passed: bool = Field(..., description="Si el contenido pasó la validación")
    issues: list[str] = Field(default_factory=list, description="Problemas encontrados")
    suggestions: list[str] = Field(
        default_factory=list, description="Sugerencias de mejora"
    )
    conclusions: list[str] = Field(
        default_factory=list, description="Conclusiones del análisis"
    )
    readability_score: float = Field(
        default=5.0, ge=0, le=10, description="Puntuación de legibilidad"
    )
    engagement_potential: Literal["low", "medium", "high"] = Field(
        default="medium", description="Potencial de engagement"
    )


class QualityChecker:
    """
    Agente que valida la calidad del contenido.
    Usa llama3.2:3b para análisis rápido.
    """

    def __init__(
        self,
        model: str = "llama3.2:3b",
        temperature: float = 0.3,  # Baja para análisis consistente
        num_ctx: int = 2048,
        min_quality_score: float = 7.0,
    ):
        self.llm = ChatOllama(
            model=model,
            temperature=temperature,
            num_ctx=num_ctx,
            num_gpu=99,
        )
        self.min_quality_score = min_quality_score

    async def check_quality(
        self,
        content: str,
        platform: str = "linkedin",
        language: str = "es",
    ) -> QualityReport:
        """
        Evalúa la calidad del contenido.

        Args:
            content: Contenido a evaluar
            platform: Plataforma destino
            language: Idioma del contenido

        Returns:
            QualityReport con puntuación y sugerencias
        """
        # Verificaciones básicas (sin LLM)
        basic_issues = self._basic_checks(content, platform)

        # Análisis con LLM
        prompt = PromptTemplate.from_template(
            """Evalúa este contenido para {platform}:

CONTENIDO:
{content}

Analiza: claridad, engagement, gramática, hook inicial, call-to-action.

IMPORTANTE: Responde SOLO con este formato exacto, sin texto adicional:
SCORE: [número 1-10]
ENGAGEMENT: [bajo/medio/alto]
ISSUES: [problema 1] | [problema 2] | [problema 3]
SUGGESTIONS: [sugerencia 1] | [sugerencia 2] | [sugerencia 3]
CONCLUSIONS: [valoración general] | [punto fuerte] | [estado final]

Ejemplo:
SCORE: 7.5
ENGAGEMENT: medio
ISSUES: Hook poco impactante | Sin datos concretos | CTA genérico
SUGGESTIONS: Añadir estadísticas | Personalizar el hook | Fortalecer el CTA
CONCLUSIONS: Contenido correcto pero mejorable | Buena estructura | Listo con ajustes menores"""
        )

        chain = prompt | self.llm

        try:
            response = await chain.ainvoke(
                {
                    "content": content,
                    "platform": platform,
                }
            )

            result = response.content if hasattr(response, "content") else str(response)
            return self._parse_quality_response(result, basic_issues)

        except Exception as e:
            print(f"Error en check_quality: {e}")
            return QualityReport(
                score=5.0,
                passed=False,
                issues=basic_issues + ["Error en análisis LLM"],
                suggestions=["Revisar manualmente"],
                readability_score=5.0,
                engagement_potential="medium",
            )

    def _clean_list_items(self, items: list[str]) -> list[str]:
        """
        Limpia items de listas eliminando artefactos de markdown.

        Filtra:
        - Items vacíos o solo espacios
        - Asteriscos sueltos (**)
        - Guiones de tablas (---, ---)
        - Headers de tablas (Problema, Descripción, Mejora, etc.)
        - Items muy cortos que no son informativos
        - Labels como SUGGESTIONS:, ISSUES:, etc.
        """
        # Patrones a filtrar completamente
        invalid_patterns = [
            r"^[\*\-_]+$",  # Solo asteriscos, guiones o underscores
            r"^[\|\-\s]+$",  # Separadores de tabla markdown
            r"^(Problema|Descripción|Mejora|Issue|Description|Suggestion|Sugerencia|Conclusion|Conclusión)s?:?$",  # Headers
            r"^\d+\.?\s*$",  # Solo números
            r"^(ISSUES|SUGGESTIONS|CONCLUSIONS|SCORE|ENGAGEMENT|En general|Overall):?\s*$",  # Labels
            r"^(bajo|medio|alto|low|medium|high)\s*$",  # Solo niveles
            r"^(problemas?\s+concretos?|recomendaciones?\s+de\s+mejora|resumen|valoración)s?:?\s*$",  # Headers en español
            r"^\[.*\]$",  # Placeholders como [problema 1]
        ]

        cleaned = []
        for item in items:
            item = item.strip()

            # Saltar items vacíos o muy cortos
            if not item or len(item) < 8:
                continue

            # Verificar contra patrones inválidos
            is_invalid = False
            for pattern in invalid_patterns:
                if re.match(pattern, item, re.IGNORECASE):
                    is_invalid = True
                    break

            if is_invalid:
                continue

            # Limpiar asteriscos al inicio/final
            item = re.sub(r"^[\*\s]+|[\*\s]+$", "", item)

            # Limpiar prefijos de lista numerada o con guiones
            item = re.sub(r"^[\d\.\-\*]+\s*", "", item)

            # Limpiar prefijos como "ISSUES:", "SUGGESTIONS:", "CONCLUSIONS:", etc
            item = re.sub(
                r"^(ISSUES|SUGGESTIONS|CONCLUSIONS|SCORE|ENGAGEMENT):\s*",
                "",
                item,
                flags=re.IGNORECASE,
            )

            # Si después de limpiar queda algo útil, agregarlo
            if item and len(item) >= 8:
                cleaned.append(item)

        return cleaned

    def _basic_checks(self, content: str, platform: str) -> list[str]:
        """Verificaciones básicas sin LLM"""
        issues = []

        # Longitud
        platform_limits = {
            "linkedin": 3000,
            "twitter": 280,
            "instagram": 2200,
        }
        limit = platform_limits.get(platform.lower(), 3000)

        if len(content) > limit:
            issues.append(f"Excede límite de {platform}: {len(content)}/{limit} chars")

        if len(content) < 50:
            issues.append("Contenido muy corto")

        # Hashtags
        hashtags = re.findall(r"#\w+", content)
        if platform.lower() == "linkedin" and len(hashtags) > 5:
            issues.append(f"Demasiados hashtags para LinkedIn: {len(hashtags)}")
        elif platform.lower() == "twitter" and len(hashtags) > 3:
            issues.append(f"Demasiados hashtags para Twitter: {len(hashtags)}")

        # Emojis (verificar que hay algunos para engagement)
        emoji_pattern = re.compile(
            "[\U0001f600-\U0001f64f\U0001f300-\U0001f5ff\U0001f680-\U0001f6ff]"
        )
        emojis = emoji_pattern.findall(content)
        if len(emojis) == 0:
            issues.append("Sin emojis - puede reducir engagement")

        # Links
        urls = re.findall(r"https?://\S+", content)
        if platform.lower() == "linkedin" and len(urls) > 1:
            issues.append("Múltiples links pueden reducir alcance en LinkedIn")

        return issues

    def _parse_quality_response(
        self, response: str, basic_issues: list[str]
    ) -> QualityReport:
        """Parsea la respuesta del LLM"""
        # Valores por defecto
        score = 7.0
        engagement = "medium"
        issues = basic_issues.copy()
        suggestions = []

        # Extraer SCORE
        score_match = re.search(r"SCORE:\s*(\d+(?:\.\d+)?)", response, re.IGNORECASE)
        if score_match:
            score = min(10.0, max(0.0, float(score_match.group(1))))

        # Extraer ENGAGEMENT
        eng_match = re.search(
            r"ENGAGEMENT:\s*(bajo|medio|alto|low|medium|high)", response, re.IGNORECASE
        )
        if eng_match:
            eng_map = {"bajo": "low", "medio": "medium", "alto": "high"}
            engagement = eng_map.get(
                eng_match.group(1).lower(), eng_match.group(1).lower()
            )

        # Extraer ISSUES
        issues_match = re.search(
            r"ISSUES:\s*(.+?)(?=SUGGESTIONS:|$)", response, re.IGNORECASE | re.DOTALL
        )
        if issues_match:
            llm_issues = [
                i.strip() for i in issues_match.group(1).split("|") if i.strip()
            ]
            # Filtrar items inválidos (markdown artifacts)
            llm_issues = self._clean_list_items(llm_issues)
            issues.extend(llm_issues)

        # Extraer SUGGESTIONS
        sug_match = re.search(
            r"SUGGESTIONS:\s*(.+?)(?=CONCLUSIONS:|$)",
            response,
            re.IGNORECASE | re.DOTALL,
        )
        if sug_match:
            suggestions = [
                s.strip() for s in sug_match.group(1).split("|") if s.strip()
            ]
            # Filtrar items inválidos (markdown artifacts)
            suggestions = self._clean_list_items(suggestions)

        # Extraer CONCLUSIONS
        conclusions = []
        conc_match = re.search(
            r"CONCLUSIONS:\s*(.+?)$", response, re.IGNORECASE | re.DOTALL
        )
        if conc_match:
            raw_conclusions = conc_match.group(1)
            conclusions = [c.strip() for c in raw_conclusions.split("|") if c.strip()]
            # Filtrar items inválidos (markdown artifacts)
            conclusions = self._clean_list_items(conclusions)

        return QualityReport(
            score=score,
            passed=score >= self.min_quality_score,
            issues=issues,
            suggestions=suggestions,
            conclusions=conclusions,
            readability_score=score,
            engagement_potential=engagement,
        )

    async def auto_improve(
        self,
        content: str,
        quality_report: QualityReport,
    ) -> str:
        """Mejora automáticamente el contenido basándose en el reporte"""
        if quality_report.passed and not quality_report.issues:
            return content

        prompt = PromptTemplate.from_template(
            """Contenido original:
{content}

Problemas detectados:
{issues}

Sugerencias de mejora:
{suggestions}

Reescribe el contenido corrigiendo los problemas y aplicando las sugerencias.
Mantén el mensaje principal y el tono.
Escribe SOLO el contenido mejorado."""
        )

        chain = prompt | self.llm

        try:
            response = await chain.ainvoke(
                {
                    "content": content,
                    "issues": "\n".join(f"- {i}" for i in quality_report.issues),
                    "suggestions": "\n".join(
                        f"- {s}" for s in quality_report.suggestions
                    ),
                }
            )

            return (
                response.content if hasattr(response, "content") else str(response)
            ).strip()

        except Exception:
            return content
