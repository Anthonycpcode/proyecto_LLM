# 🗄️ Repositories - Patrón Repository para MongoDB

Este directorio implementa el patrón Repository, proporcionando una capa de abstracción sobre las operaciones de MongoDB.

## 📁 Archivos

```
repositories/
├── __init__.py              # Exports
├── example_repository.py    # CRUD para posts de ejemplo
└── generated_repository.py  # CRUD para posts generados
```

## 🎯 Propósito del Patrón Repository

El patrón Repository:
- Encapsula la lógica de acceso a datos
- Permite cambiar la base de datos sin afectar el resto del código
- Facilita el testing con mocks
- Centraliza queries complejas

## 📖 ExampleRepository

Maneja los posts de ejemplo que alimentan el sistema RAG.

### Inicialización

```python
from src.data.mongodb_client import init_mongodb
from src.data.repositories import ExampleRepository

# Async
client = await init_mongodb()
db = client.get_database()
repo = ExampleRepository(db)
```

### Operaciones CRUD

```python
# Crear
post_id = await repo.add(example_post)

# Leer por ID
post = await repo.find_by_id(post_id)

# Actualizar métricas
await repo.update_metrics(post_id, new_metrics)

# Eliminar
await repo.delete(post_id)
```

### Búsquedas Especializadas

```python
# Por plataforma
linkedin_posts = await repo.find_by_platform("linkedin", limit=20)

# Por tema
productivity_posts = await repo.find_by_topic("productividad", limit=10)

# Por tipo de hook
question_posts = await repo.find_by_hook_type(HookType.QUESTION, limit=15)

# Top performers (ordenados por engagement)
top_posts = await repo.get_top_performers(
    platform="linkedin",
    limit=10,
    min_engagement=5.0  # engagement_rate mínimo
)

# Muestras aleatorias (para variedad en RAG)
random_posts = await repo.get_random_samples(
    platform="linkedin",
    count=5
)
```

### Sincronización con ChromaDB

```python
# Marcar como sincronizado
await repo.mark_as_synced(post_id)

# Obtener pendientes de sincronización
pending = await repo.find_pending_sync(limit=100)

# Estadísticas
stats = await repo.get_stats()
# {
#     "total": 150,
#     "by_platform": {"linkedin": 100, "twitter": 30, "instagram": 20},
#     "synced": 145,
#     "pending_sync": 5
# }
```

## 📝 GeneratedRepository

Maneja los posts creados por el sistema de IA.

### Inicialización

```python
from src.data.repositories import GeneratedRepository

repo = GeneratedRepository(db)
```

### Ciclo de Vida de un Post

```python
# 1. Guardar borrador
post_id = await repo.save(generated_post)

# 2. Actualizar estado a "review"
await repo.update_status(post_id, "review")

# 3. Agregar revisión
await repo.add_revision(
    post_id,
    revised_content="Contenido mejorado...",
    revision_notes="Ajustado el CTA"
)

# 4. Aprobar
await repo.update_status(post_id, "approved")

# 5. Marcar como publicado
await repo.mark_published(
    post_id,
    published_url="https://linkedin.com/post/..."
)
```

### Búsquedas

```python
# Por estado
drafts = await repo.find_by_status("draft", limit=10)
pending_review = await repo.find_by_status("review")

# Recientes
recent = await repo.find_recent(days=7, limit=20)

# Por plataforma y estado
linkedin_approved = await repo.find_by_platform_and_status(
    platform="linkedin",
    status="approved"
)
```

### Archivar Posts

```python
# Archivar un post (soft delete)
await repo.archive(post_id, reason="Ya no es relevante")

# No aparecerá en búsquedas normales
```

### Estadísticas

```python
stats = await repo.get_stats()
# {
#     "total": 500,
#     "by_status": {
#         "draft": 50,
#         "review": 30,
#         "approved": 100,
#         "published": 300,
#         "archived": 20
#     },
#     "by_platform": {...},
#     "published_this_week": 15
# }
```

## 🔧 Configuración de Índices

Los repositorios crean índices automáticamente para optimizar queries:

```python
# ExampleRepository crea:
# - platform_1_engagement_rate_-1 (para top performers)
# - hook_type_1
# - synced_to_chroma_1
# - topic_text (para búsqueda de texto)

# GeneratedRepository crea:
# - status_1_created_at_-1
# - platform_1_status_1
# - published_at_-1
```

## 🧪 Testing

Los repositorios son fáciles de mockear:

```python
from unittest.mock import AsyncMock

# Mock del repositorio
mock_repo = AsyncMock(spec=ExampleRepository)
mock_repo.find_by_platform.return_value = [mock_post]

# Usar en tests
result = await mock_repo.find_by_platform("linkedin")
assert len(result) == 1
```

## 📊 Ejemplo Completo

```python
import asyncio
from src.data.mongodb_client import init_mongodb
from src.data.repositories import ExampleRepository, GeneratedRepository
from src.data.models import ExamplePost, GeneratedPost, PostMetrics, HookType

async def main():
    # Conectar
    client = await init_mongodb()
    db = client.get_database()
    
    # Repositorios
    example_repo = ExampleRepository(db)
    generated_repo = GeneratedRepository(db)
    
    # Obtener ejemplos para RAG
    examples = await example_repo.get_top_performers(
        platform="linkedin",
        limit=5,
        min_engagement=3.0
    )
    
    # ... usar ejemplos para generar contenido ...
    
    # Guardar post generado
    new_post = GeneratedPost(
        platform="linkedin",
        content_versions={"es": "Nuevo contenido..."},
        topic="AI",
        status="draft"
    )
    post_id = await generated_repo.save(new_post)
    
    print(f"Post guardado: {post_id}")

asyncio.run(main())
```
