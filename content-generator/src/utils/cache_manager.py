# src/utils/cache_manager.py
from diskcache import Cache

translation_cache = Cache("./data/cache/translations")


@translation_cache.memoize(expire=86400)  # 24 horas
async def cached_translate(text: str, target_lang: str):
    # Evita retraducciones
    pass
