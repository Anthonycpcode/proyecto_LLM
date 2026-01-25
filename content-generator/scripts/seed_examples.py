# scripts/seed_examples.py
"""
Script para poblar MongoDB Atlas con posts de ejemplo.

Uso:
    python scripts/seed_examples.py

Este script carga posts de ejemplo que sirven como referencia para:
- El agente estratega (análisis de patrones exitosos)
- El sistema RAG (búsqueda semántica de contenido similar)
- El quality checker (comparación con mejores prácticas)
"""
import asyncio
import sys
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from loguru import logger
from src.data.mongodb_client import get_mongodb_client
from src.data.models.post_models import (
    ExamplePost,
    PostMetrics,
    HookType,
    PerformanceTier,
)
from src.data.repositories.example_repository import ExampleRepository
from src.data.services.sync_service import get_sync_service
from src.core.config import get_settings


# ============================================================
# POSTS DE EJEMPLO - LINKEDIN
# ============================================================
LINKEDIN_EXAMPLES = [
    {
        "platform": "linkedin",
        "content": """El otro día un junior me preguntó: "¿Cuánto tiempo tardaste en ser senior?"

Le respondí: "No se trata de tiempo, se trata de cicatrices."

Los años no te hacen senior. Te hace senior:

→ Haber roto producción un viernes a las 6pm
→ Haber debuggeado 8 horas para encontrar un punto y coma
→ Haber dicho "esto es fácil" y tardar 3 semanas
→ Haber aprendido que "funciona en mi máquina" no es suficiente
→ Haber entendido que el código más difícil de mantener es el tuyo de hace 6 meses

El título es solo una etiqueta.
La experiencia son las historias que puedes contar.

¿Cuál fue tu momento "ahora sí soy senior"?""",
        "hook": 'El otro día un junior me preguntó: "¿Cuánto tiempo tardaste en ser senior?"',
        "cta": '¿Cuál fue tu momento "ahora sí soy senior"?',
        "hook_type": HookType.QUESTION,
        "topic": "carrera profesional",
        "tags": ["desarrollo", "carrera", "programación", "mentoring"],
        "language": "es",
        "metrics": PostMetrics(
            likes=2847, comments=423, shares=156, impressions=45000, saves=312
        ),
        "source": "manual",
        "author_name": "Tech Influencer Example",
        "notes": "Post viral sobre la evolución profesional. El hook de pregunta genera curiosidad inmediata.",
    },
    {
        "platform": "linkedin",
        "content": """Rechacé una oferta de $180k.

Mi jefe actual me paga $95k.

¿Estoy loco? Puede ser. Pero aquí está mi razonamiento:

La oferta de $180k:
❌ Reuniones de 9am a 6pm
❌ "Cultura de urgencia" (aka burnout garantizado)
❌ Stack tecnológico de 2015
❌ 2 semanas de vacaciones
❌ Jefe que me entrevistó mirando el teléfono

Mi trabajo actual de $95k:
✅ Trabajo 100% remoto desde cualquier país
✅ Horario flexible real
✅ Aprendo tecnologías nuevas cada mes
✅ 4 semanas de vacaciones + días ilimitados por salud mental
✅ Un manager que me pregunta cómo estoy... y le importa la respuesta

El dinero importa. Pero no es lo único que importa.

A los 25, habría tomado los $180k sin pensarlo.
A los 35, sé que mi salud mental no tiene precio.

¿Alguna vez rechazaste más dinero por algo mejor?""",
        "hook": "Rechacé una oferta de $180k.",
        "cta": "¿Alguna vez rechazaste más dinero por algo mejor?",
        "hook_type": HookType.CONTROVERSIAL,
        "topic": "trabajo remoto",
        "tags": ["salario", "trabajo remoto", "balance vida-trabajo", "decisiones"],
        "language": "es",
        "metrics": PostMetrics(
            likes=5621, comments=892, shares=234, impressions=120000, saves=567
        ),
        "source": "manual",
        "author_name": "Remote Work Advocate",
        "notes": "Hook controversial que genera debate. La estructura de comparación es muy efectiva.",
    },
    {
        "platform": "linkedin",
        "content": """5 años en Google me enseñaron más sobre lo que NO hacer:

1. No confundas estar ocupado con ser productivo
   → Las mejores ideas vienen en la ducha, no en la reunión #47

2. No optimices para promociones
   → Los que más suben son los que resuelven problemas reales

3. No ignores el síndrome del impostor
   → Si no lo sientes, probablemente no estás creciendo

4. No trabajes solo con gente que piensa como tú
   → La diversidad de opiniones > la comodidad

5. No te cases con tu código
   → Tu PR de hoy será legacy mañana

El mejor consejo que recibí:
"Trabaja como si fueras a irte en 6 meses, pero invierte en relaciones como si fueras a quedarte 10 años."

Guarda esto. Tu yo del futuro te lo agradecerá. 📌""",
        "hook": "5 años en Google me enseñaron más sobre lo que NO hacer:",
        "cta": "Guarda esto. Tu yo del futuro te lo agradecerá. 📌",
        "hook_type": HookType.STORY,
        "topic": "lecciones aprendidas",
        "tags": ["google", "carrera", "productividad", "consejos"],
        "language": "es",
        "metrics": PostMetrics(
            likes=3200, comments=245, shares=890, impressions=75000, saves=1200
        ),
        "source": "manual",
        "author_name": "Ex-FAANG Engineer",
        "notes": "El formato de lista numerada con 'NO hacer' genera curiosidad. El CTA de guardar aumenta saves.",
    },
    {
        "platform": "linkedin",
        "content": """Despedí a mi mejor desarrollador.

No por rendimiento.
No por actitud.
Sino porque era el único que sabía cómo funcionaba todo.

Suena contradictorio, ¿verdad?

Aquí está lo que pasó:

Durante 3 años, fue nuestro "héroe". Resolvía todo.
Pero también creó un problema enorme:

→ Nadie más entendía el sistema
→ Cada deploy dependía de él
→ Las vacaciones eran imposibles
→ El bus factor era 1

Cuando se fue (por decisión mutua), dolió.
Pero nos obligó a:

✅ Documentar todo
✅ Pair programming obligatorio
✅ Rotación de responsabilidades
✅ Código que cualquiera puede mantener

6 meses después, somos un equipo más fuerte.

La lección: 
Los héroes crean dependencias.
Los buenos líderes crean sistemas.

¿Has vivido algo similar?""",
        "hook": "Despedí a mi mejor desarrollador.",
        "cta": "¿Has vivido algo similar?",
        "hook_type": HookType.CONTROVERSIAL,
        "topic": "liderazgo",
        "tags": ["liderazgo", "equipos", "gestión", "desarrollo"],
        "language": "es",
        "metrics": PostMetrics(
            likes=4500, comments=678, shares=345, impressions=95000, saves=890
        ),
        "source": "manual",
        "author_name": "Tech Manager",
        "notes": "Hook muy controversial que genera clicks inmediatos. La revelación gradual mantiene engagement.",
    },
    {
        "platform": "linkedin",
        "content": """I mass-applied to 200 jobs in 2 weeks.

Here's exactly what happened:

📊 The numbers:
- Applications sent: 200
- Auto-rejections: 156
- Screening calls: 31
- Technical interviews: 12
- Final rounds: 4
- Offers: 2

🎯 What actually worked:
1. Customized first line of cover letter
2. Applied within 24h of posting
3. Connected with recruiters on LinkedIn first
4. Followed up exactly 5 days later

❌ What was a waste of time:
1. "Easy Apply" with no message
2. Applications older than 2 weeks
3. Jobs requiring 10+ skills I didn't have
4. Companies with no Glassdoor reviews

The job market is tough, but it's a numbers game WITH strategy.

Don't just apply more. Apply smarter.

Save this for your next job search 🔖""",
        "hook": "I mass-applied to 200 jobs in 2 weeks.",
        "cta": "Save this for your next job search 🔖",
        "hook_type": HookType.STATISTIC,
        "topic": "job search",
        "tags": ["job search", "career", "hiring", "tips"],
        "language": "en",
        "metrics": PostMetrics(
            likes=8900, comments=1200, shares=2300, impressions=250000, saves=4500
        ),
        "source": "manual",
        "author_name": "Career Coach",
        "notes": "Números específicos dan credibilidad. Estructura de datos + insights es muy compartible.",
    },
]

# ============================================================
# POSTS DE EJEMPLO - TWITTER/X
# ============================================================
TWITTER_EXAMPLES = [
    {
        "platform": "twitter",
        "content": """El secreto de productividad que nadie te cuenta:

No es levantarte a las 5am.
No es una app mágica.
No es "eat the frog".

Es simplemente... dormir bien.

8 horas de sueño > 4 horas de sueño + 6 tazas de café.

Tu yo descansado en 4 horas hace más que tu yo zombi en 8.

Fin del thread.""",
        "hook": "El secreto de productividad que nadie te cuenta:",
        "cta": None,
        "hook_type": HookType.CURIOSITY,
        "topic": "productividad",
        "tags": ["productividad", "sueño", "bienestar"],
        "language": "es",
        "metrics": PostMetrics(likes=2300, comments=180, shares=890, impressions=45000),
        "source": "manual",
        "author_name": "Productivity Writer",
        "notes": "Formato de negación múltiple seguida de revelación simple. Muy efectivo en Twitter.",
    },
    {
        "platform": "twitter",
        "content": """Hot take: Los bootcamps de programación son mejores que la universidad para conseguir tu primer trabajo en tech.

Universidad:
- 4 años
- $100k+ en deuda
- 80% teoría
- Profesores que no programan desde 2005

Bootcamp:
- 3-6 meses  
- $15k max
- 90% práctica
- Instructores trabajando en la industria

La universidad es para investigación.
Los bootcamps son para empleabilidad.

Change my mind.""",
        "hook": "Hot take: Los bootcamps de programación son mejores que la universidad",
        "cta": "Change my mind.",
        "hook_type": HookType.CONTROVERSIAL,
        "topic": "educación tech",
        "tags": ["bootcamp", "universidad", "educación", "programación"],
        "language": "es",
        "metrics": PostMetrics(likes=1800, comments=456, shares=234, impressions=38000),
        "source": "manual",
        "author_name": "Bootcamp Graduate",
        "notes": "Las comparaciones directas generan mucho debate. El 'change my mind' invita respuestas.",
    },
]

# ============================================================
# POSTS DE EJEMPLO - INSTAGRAM
# ============================================================
INSTAGRAM_EXAMPLES = [
    {
        "platform": "instagram",
        "content": """Mi setup de home office en 2024 💻✨

Después de 3 años trabajando remoto, encontré lo que realmente necesitas:

Lo ESENCIAL:
• Monitor externo (tu cuello te lo agradecerá)
• Silla ergonómica (invertí $400, mejor decisión)
• Luz natural o ring light
• Buenos audífonos con cancelación de ruido

Lo que PARECE necesario pero NO lo es:
• Escritorio standing de $2000
• 3 monitores
• Teclado mecánico de $300
• Decoración aesthetic

La productividad viene de la comodidad, no del aesthetic.

Guarda esto y arma tu espacio ideal 📌

#homeoffice #trabajoremoto #setup #productividad #oficina""",
        "hook": "Mi setup de home office en 2024 💻✨",
        "cta": "Guarda esto y arma tu espacio ideal 📌",
        "hook_type": HookType.HOWTO,
        "topic": "home office",
        "tags": ["homeoffice", "trabajoremoto", "setup", "productividad"],
        "language": "es",
        "metrics": PostMetrics(
            likes=3400, comments=234, shares=120, impressions=28000, saves=1800
        ),
        "source": "manual",
        "author_name": "Remote Worker",
        "notes": "Carruseles de setup funcionan muy bien. La estructura esencial vs no esencial añade valor.",
    },
]


async def seed_database():
    """Poblar la base de datos con posts de ejemplo"""
    logger.info("🌱 Iniciando seed de posts de ejemplo...")

    # Conectar a MongoDB
    client = get_mongodb_client()
    await client.connect()
    db = client.get_database()

    # Inicializar repositorio
    repo = ExampleRepository(db)

    # Combinar todos los ejemplos
    all_examples = LINKEDIN_EXAMPLES + TWITTER_EXAMPLES + INSTAGRAM_EXAMPLES

    stats = {"total": len(all_examples), "inserted": 0, "skipped": 0, "errors": 0}

    for example_data in all_examples:
        try:
            # Crear el modelo usando los campos reales del ExamplePost
            post = ExamplePost(
                platform=example_data["platform"],
                content=example_data["content"],
                language=example_data.get("language", "es"),
                topic_tags=example_data.get("tags", []),
                hook_type=example_data.get("hook_type"),
                metrics=example_data.get("metrics", PostMetrics()),
                author=example_data.get("author_name"),
                embedding_synced=False,
            )

            # Insertar
            post_id = await repo.add(post)
            topic_preview = (
                ", ".join(post.topic_tags[:2]) if post.topic_tags else "sin tags"
            )
            logger.info(
                f"  ✅ Insertado: {post.platform} - {topic_preview} ({post_id[:8]}...)"
            )
            stats["inserted"] += 1

        except Exception as e:
            logger.error(f"  ❌ Error insertando post: {e}")
            stats["errors"] += 1

    # Mostrar resumen
    logger.info(
        f"""
╔════════════════════════════════════════╗
║        SEED COMPLETADO                 ║
╠════════════════════════════════════════╣
║  Total ejemplos: {stats['total']:>4}                  ║
║  Insertados:     {stats['inserted']:>4}                  ║
║  Errores:        {stats['errors']:>4}                  ║
╚════════════════════════════════════════╝
    """
    )

    # Sincronizar con ChromaDB
    logger.info("🔄 Sincronizando con ChromaDB...")
    sync_service = get_sync_service()
    sync_result = await sync_service.sync_all_pending()

    logger.info(f"📊 Sincronización: {sync_result}")

    # Desconectar
    await client.disconnect()

    return stats


async def clear_database():
    """Limpiar la base de datos (usar con cuidado)"""
    logger.warning("⚠️ Limpiando base de datos...")

    client = get_mongodb_client()
    await client.connect()
    db = client.get_database()

    settings = get_settings()

    # Eliminar colecciones
    collections = [
        settings.mongodb.collection_examples,
        settings.mongodb.collection_generated,
        settings.mongodb.collection_analytics,
    ]

    for coll_name in collections:
        result = await db[coll_name].delete_many({})
        logger.info(f"  🗑️ {coll_name}: {result.deleted_count} documentos eliminados")

    await client.disconnect()
    logger.info("✅ Base de datos limpiada")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Seed de posts de ejemplo")
    parser.add_argument(
        "--clear",
        action="store_true",
        help="Limpiar la base de datos antes de insertar",
    )
    parser.add_argument(
        "--clear-only",
        action="store_true",
        help="Solo limpiar la base de datos, no insertar",
    )

    args = parser.parse_args()

    if args.clear_only:
        asyncio.run(clear_database())
    elif args.clear:
        asyncio.run(clear_database())
        asyncio.run(seed_database())
    else:
        asyncio.run(seed_database())
