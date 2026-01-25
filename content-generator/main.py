#!/usr/bin/env python3
# main.py
"""
Content Generator - Punto de entrada principal

Uso:
    python main.py --topic "IA en 2026" --platform linkedin
    python main.py --interactive
"""
import os

# Desactivar telemetría de LangChain y otras librerías
os.environ.setdefault("ANONYMIZED_TELEMETRY", "false")
os.environ.setdefault("LANGCHAIN_TRACING_V2", "false")
os.environ.setdefault("POSTHOG_DISABLED", "true")

import asyncio
import argparse
import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

from src.agents import ContentStrategist, ContentWriter, Translator, QualityChecker
from src.core.config import get_settings
from src.utils.memory_monitor import MemoryMonitor


async def generate_content(
    topic: str,
    platform: str = "linkedin",
    audience: str = "profesionales tech",
    languages: list[str] = None,
    check_quality: bool = True,
) -> dict:
    """
    Pipeline principal de generación de contenido.

    Args:
        topic: Tema del post
        platform: Plataforma destino (linkedin, twitter, instagram)
        audience: Audiencia objetivo
        languages: Idiomas para traducción
        check_quality: Si validar calidad del contenido

    Returns:
        dict con contenido en todos los idiomas y metadatos
    """
    if languages is None:
        languages = ["es", "en"]

    settings = get_settings()
    mem_info = MemoryMonitor.check_memory()

    print(f"\n🚀 Generando contenido sobre: {topic}")
    print(f"   📱 Plataforma: {platform}")
    print(f"   👥 Audiencia: {audience}")
    print(f"   🌍 Idiomas: {', '.join(languages)}")
    print(f"   💾 Memoria disponible: {mem_info['available_gb']:.1f} GB\n")

    # Paso 1: Estrategia
    print("📋 Paso 1/4: Planificando estrategia...")
    strategist = ContentStrategist(model=settings.llm.strategist_model)
    strategy = await strategist.plan_content(
        topic=topic,
        platform=platform,
        target_audience=audience,
    )
    print(f"   ✅ Ángulo: {strategy.get('angle', 'N/A')[:50]}...")

    # Paso 2: Escritura
    print("\n✍️  Paso 2/4: Escribiendo contenido...")
    writer = ContentWriter(model=settings.llm.writer_model)
    base_post = await writer.write_post(
        strategy=strategy,
        language="es",
    )
    print(f"   ✅ Post generado ({len(base_post)} caracteres)")

    # Paso 3: Validación de calidad (opcional)
    quality_report = None
    if check_quality:
        print("\n🔍 Paso 3/4: Verificando calidad...")
        checker = QualityChecker()
        quality_report = await checker.check_quality(
            content=base_post,
            platform=platform,
        )
        print(f"   ✅ Puntuación: {quality_report.score}/10")
        if not quality_report.passed:
            print(f"   ⚠️  Mejorando contenido...")
            base_post = await checker.auto_improve(base_post, quality_report)

    # Paso 4: Traducción
    translations = {"es": base_post}
    other_langs = [lang for lang in languages if lang != "es"]

    if other_langs:
        print(f"\n🌐 Paso 4/4: Traduciendo a {len(other_langs)} idiomas...")
        translator = Translator(model=settings.llm.translator_model)

        for lang in other_langs:
            print(f"   → Traduciendo a {lang}...", end=" ")
            translations[lang] = await translator.translate(
                text=base_post,
                target_lang=lang,
            )
            print("✅")

    # Resultado final
    final_mem = MemoryMonitor.check_memory()
    result = {
        "topic": topic,
        "platform": platform,
        "strategy": strategy,
        "posts": translations,
        "quality": (
            {
                "score": quality_report.score if quality_report else None,
                "passed": quality_report.passed if quality_report else None,
            }
            if quality_report
            else None
        ),
        "memory_available_gb": final_mem["available_gb"],
    }

    print(f"\n✨ ¡Contenido generado exitosamente!")
    print(f"   💾 Memoria disponible: {final_mem['available_gb']:.1f} GB")

    return result


def print_result(result: dict):
    """Imprime el resultado de forma formateada"""
    print("\n" + "=" * 60)
    print("📄 CONTENIDO GENERADO")
    print("=" * 60)

    for lang, post in result["posts"].items():
        print(f"\n🌍 [{lang.upper()}]")
        print("-" * 40)
        print(post)
        print("-" * 40)

    if result.get("quality"):
        print(f"\n📊 Calidad: {result['quality']['score']}/10")


async def interactive_mode():
    """Modo interactivo para generar contenido"""
    print("\n" + "=" * 60)
    print("🤖 Content Generator - Modo Interactivo")
    print("   Optimizado para M3 con 16GB RAM")
    print("=" * 60)

    while True:
        print("\n")
        topic = input("📝 Tema del post (o 'salir'): ").strip()

        if topic.lower() in ["salir", "exit", "q"]:
            print("👋 ¡Hasta luego!")
            break

        if not topic:
            print("⚠️  Por favor, ingresa un tema")
            continue

        platform = input("📱 Plataforma [linkedin/twitter/instagram]: ").strip().lower()
        if platform not in ["linkedin", "twitter", "instagram"]:
            platform = "linkedin"

        langs_input = input("🌍 Idiomas (separados por coma) [es,en]: ").strip()
        languages = (
            [l.strip() for l in langs_input.split(",")] if langs_input else ["es", "en"]
        )

        try:
            result = await generate_content(
                topic=topic,
                platform=platform,
                languages=languages,
            )
            print_result(result)

        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("   Intenta de nuevo o verifica que Ollama esté corriendo.")


def main():
    """Punto de entrada principal"""
    parser = argparse.ArgumentParser(
        description="Content Generator - Genera contenido multilingüe para redes sociales",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python main.py --topic "IA en 2026" --platform linkedin
  python main.py --topic "Python tips" --platform twitter --languages es,en,fr
  python main.py --interactive
        """,
    )

    parser.add_argument("--topic", "-t", type=str, help="Tema del post a generar")
    parser.add_argument(
        "--platform",
        "-p",
        type=str,
        default="linkedin",
        choices=["linkedin", "twitter", "instagram"],
        help="Plataforma destino (default: linkedin)",
    )
    parser.add_argument(
        "--audience",
        "-a",
        type=str,
        default="profesionales tech",
        help="Audiencia objetivo",
    )
    parser.add_argument(
        "--languages",
        "-l",
        type=str,
        default="es,en",
        help="Idiomas separados por coma (default: es,en)",
    )
    parser.add_argument(
        "--interactive", "-i", action="store_true", help="Modo interactivo"
    )
    parser.add_argument(
        "--no-quality-check",
        action="store_true",
        help="Desactivar verificación de calidad",
    )

    args = parser.parse_args()

    # Verificar que Ollama esté disponible
    try:
        import ollama

        ollama.list()
    except Exception:
        print("⚠️  Ollama no parece estar corriendo. Ejecuta: ollama serve")
        sys.exit(1)

    # Ejecutar según modo
    if args.interactive:
        asyncio.run(interactive_mode())
    elif args.topic:
        languages = [l.strip() for l in args.languages.split(",")]
        result = asyncio.run(
            generate_content(
                topic=args.topic,
                platform=args.platform,
                audience=args.audience,
                languages=languages,
                check_quality=not args.no_quality_check,
            )
        )
        print_result(result)
    else:
        parser.print_help()
        print("\n💡 Tip: Usa --interactive para modo interactivo")


if __name__ == "__main__":
    main()
