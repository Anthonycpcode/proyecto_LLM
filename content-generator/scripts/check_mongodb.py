# scripts/check_mongodb.py
"""
Script para verificar la conexión a MongoDB Atlas.

Uso:
    python scripts/check_mongodb.py
"""
import asyncio
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.config import get_settings


def print_config():
    """Muestra la configuración actual de MongoDB."""
    settings = get_settings()

    # Ocultar password en URI
    uri = settings.mongodb.uri
    if "@" in uri:
        # Ocultar password
        parts = uri.split("@")
        credentials = parts[0].split("://")[1] if "://" in parts[0] else parts[0]
        if ":" in credentials:
            user = credentials.split(":")[0]
            uri_display = uri.replace(credentials, f"{user}:****")
        else:
            uri_display = uri
    else:
        uri_display = uri

    print(
        f"""
╔════════════════════════════════════════════════════════════════╗
║              CONFIGURACIÓN DE MONGODB ATLAS                     ║
╠════════════════════════════════════════════════════════════════╣
║  URI:        {uri_display[:45]}...
║  Database:   {settings.mongodb.database}
║  
║  Colecciones:
║    - Examples:  {settings.mongodb.collection_examples}
║    - Generated: {settings.mongodb.collection_generated}
║    - Analytics: {settings.mongodb.collection_analytics}
║  
║  Pool Config:
║    - Min Pool:  {settings.mongodb.min_pool_size}
║    - Max Pool:  {settings.mongodb.max_pool_size}
║    - Timeout:   {settings.mongodb.timeout_ms}ms
╚════════════════════════════════════════════════════════════════╝
    """
    )


async def test_connection():
    """Prueba la conexión a MongoDB Atlas."""
    from src.data.mongodb_client import get_mongodb_client

    print("\n🔄 Probando conexión a MongoDB Atlas...")

    client = get_mongodb_client()

    try:
        await client.connect()

        # Health check
        health = await client.health_check()
        print(f"✅ Conexión exitosa!")
        print(f"   Estado: {health['status']}")
        print(f"   Database: {health['database']}")

        # Listar colecciones existentes
        db = client.get_database()
        collections = await db.list_collection_names()

        if collections:
            print(f"\n📂 Colecciones existentes:")
            for coll in collections:
                count = await db[coll].count_documents({})
                print(f"   - {coll}: {count} documentos")
        else:
            print("\n📂 No hay colecciones todavía (base de datos vacía)")

        await client.disconnect()
        return True

    except Exception as e:
        print(f"\n❌ Error de conexión: {e}")
        print(
            """
╔════════════════════════════════════════════════════════════════╗
║                    SOLUCIÓN DE PROBLEMAS                        ║
╠════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  1. Verifica que MONGODB_URI en .env sea correcto               ║
║     Formato: mongodb+srv://user:pass@cluster.xxxxx.mongodb.net/ ║
║                                                                  ║
║  2. Verifica tu conexión a internet                             ║
║                                                                  ║
║  3. En MongoDB Atlas, asegúrate de:                             ║
║     - Tu IP esté en Network Access (o 0.0.0.0/0)                ║
║     - El usuario tenga permisos en Database Access               ║
║     - El cluster esté activo (M0 gratuito puede pausarse)        ║
║                                                                  ║
║  4. Para desarrollo local, puedes usar:                         ║
║     MONGODB_URI=mongodb://localhost:27017/                       ║
║                                                                  ║
╚════════════════════════════════════════════════════════════════╝
        """
        )
        return False


async def test_sync_connection():
    """Prueba la conexión síncrona."""
    from src.data.mongodb_client import get_mongodb_client

    print("\n🔄 Probando conexión síncrona...")

    client = get_mongodb_client()

    try:
        client.connect_sync()
        health = client.health_check_sync()
        print(f"✅ Conexión síncrona exitosa!")
        print(f"   Estado: {health['status']}")
        return True
    except Exception as e:
        print(f"❌ Error en conexión síncrona: {e}")
        return False


async def main():
    print_config()

    # Test async
    async_ok = await test_connection()

    if async_ok:
        # Test sync
        await test_sync_connection()

        print(
            """
╔════════════════════════════════════════════════════════════════╗
║                    ¡TODO LISTO!                                 ║
╠════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  Puedes ejecutar el seed de datos:                              ║
║    python scripts/seed_examples.py                               ║
║                                                                  ║
║  O usar los repositorios en tu código:                          ║
║    from src.data.repositories import ExampleRepository          ║
║                                                                  ║
╚════════════════════════════════════════════════════════════════╝
        """
        )


if __name__ == "__main__":
    asyncio.run(main())
