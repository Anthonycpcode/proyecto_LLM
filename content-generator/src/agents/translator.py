# src/agents/translator.py
"""
Translator Agent - Optimizado para M3 con 16GB RAM
Usa llama3.2:3b para traducciones rápidas y eficientes
"""
import asyncio
import hashlib
from typing import Optional
from functools import lru_cache

from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from diskcache import Cache


class Translator:
    """
    Agente traductor optimizado para velocidad.
    Usa caché de disco para evitar traducciones repetidas.
    """

    def __init__(
        self,
        model: str = "llama3.2:3b",
        temperature: float = 0.3,  # Baja para traducciones consistentes
        num_ctx: int = 2048,
        cache_dir: str = "./data/cache/translations",
    ):
        self.llm = ChatOllama(
            model=model,
            temperature=temperature,
            num_ctx=num_ctx,
            num_gpu=99,  # MPS acceleration
        )

        # Caché de disco para traducciones
        self.cache = Cache(cache_dir)
        self.cache_ttl = 86400 * 7  # 7 días

    def _get_cache_key(self, text: str, target_lang: str) -> str:
        """Genera una clave de caché única"""
        content = f"{text}:{target_lang}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    async def translate(
        self,
        text: str,
        target_lang: str,
        source_lang: str = "es",
        preserve_format: bool = True,
    ) -> str:
        """
        Traduce texto al idioma objetivo.

        Args:
            text: Texto a traducir
            target_lang: Código del idioma destino (en, it, fr, de, pt)
            source_lang: Código del idioma origen
            preserve_format: Mantener emojis, hashtags y formato

        Returns:
            str: Texto traducido
        """
        # Verificar caché
        cache_key = self._get_cache_key(text, target_lang)
        cached = self.cache.get(cache_key)
        if cached:
            return cached

        # Si el idioma origen y destino son iguales, retornar el texto
        if source_lang == target_lang:
            return text

        prompt = PromptTemplate.from_template(
            """Eres un traductor experto en contenido para redes sociales.

Texto original ({source_lang}):
{text}

INSTRUCCIONES:
1. Traduce el texto a {target_lang_name}
2. {format_instruction}
3. Adapta expresiones idiomáticas al idioma destino
4. Mantén el tono y estilo del original
5. Los hashtags deben traducirse si es posible, manteniendo el # al inicio

Escribe SOLO la traducción, sin explicaciones ni comentarios."""
        )

        format_instruction = (
            "Preserva todos los emojis, saltos de línea y formato"
            if preserve_format
            else "Puedes ajustar el formato si mejora la legibilidad"
        )

        chain = prompt | self.llm

        try:
            response = await chain.ainvoke(
                {
                    "text": text,
                    "source_lang": self._get_language_name(source_lang),
                    "target_lang_name": self._get_language_name(target_lang),
                    "format_instruction": format_instruction,
                }
            )

            content = (
                response.content if hasattr(response, "content") else str(response)
            )
            translation = content.strip()

            # Guardar en caché
            self.cache.set(cache_key, translation, expire=self.cache_ttl)

            return translation

        except Exception as e:
            print(f"Error en translate: {e}")
            return text  # Retornar original si falla

    async def translate_batch(
        self,
        text: str,
        target_langs: list[str],
        source_lang: str = "es",
    ) -> dict[str, str]:
        """
        Traduce a múltiples idiomas en paralelo.

        Args:
            text: Texto a traducir
            target_langs: Lista de códigos de idioma destino
            source_lang: Código del idioma origen

        Returns:
            dict: {lang_code: translated_text}
        """
        # Filtrar idiomas que no necesitan traducción
        langs_to_translate = [lang for lang in target_langs if lang != source_lang]

        # Ejecutar traducciones en paralelo
        translations = await asyncio.gather(
            *[
                self.translate(text, target_lang, source_lang)
                for target_lang in langs_to_translate
            ]
        )

        # Construir diccionario de resultados
        result = {source_lang: text}  # Incluir idioma original
        for lang, trans in zip(langs_to_translate, translations):
            result[lang] = trans

        return result

    def _get_language_name(self, code: str) -> str:
        """Convierte código de idioma a nombre completo"""
        languages = {
            "es": "español",
            "en": "inglés",
            "it": "italiano",
            "fr": "francés",
            "de": "alemán",
            "pt": "portugués",
            "ja": "japonés",
            "zh": "chino",
            "ko": "coreano",
        }
        return languages.get(code.lower(), code)

    async def detect_language(self, text: str) -> str:
        """Detecta el idioma de un texto"""
        prompt = PromptTemplate.from_template(
            """Analiza el siguiente texto y determina su idioma.

Texto:
{text}

Responde SOLO con el código de idioma de 2 letras (es, en, it, fr, de, pt).
Sin explicaciones."""
        )

        chain = prompt | self.llm

        try:
            response = await chain.ainvoke({"text": text[:500]})  # Limitar texto
            content = (
                response.content if hasattr(response, "content") else str(response)
            )

            # Extraer código de 2 letras
            detected = content.strip().lower()[:2]
            valid_codes = {"es", "en", "it", "fr", "de", "pt", "ja", "zh", "ko"}

            return detected if detected in valid_codes else "es"

        except Exception:
            return "es"  # Default a español

    def clear_cache(self) -> int:
        """Limpia la caché de traducciones"""
        count = len(self.cache)
        self.cache.clear()
        return count

    def get_cache_stats(self) -> dict:
        """Obtiene estadísticas de la caché"""
        return {
            "entries": len(self.cache),
            "size_bytes": self.cache.volume(),
            "directory": self.cache.directory,
        }
