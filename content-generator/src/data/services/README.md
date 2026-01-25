# ⚙️ Services - Lógica de Negocio

Este directorio contiene servicios que implementan lógica de negocio compleja, combinando operaciones de múltiples repositorios.

## 📁 Archivos

```
services/
├── __init__.py           # Exports
├── analytics_service.py  # Métricas y reportes
└── sync_service.py       # Sincronización MongoDB ↔ ChromaDB
```

## 📊 AnalyticsService

Proporciona análisis, métricas y recomendaciones basadas en los datos de posts.

### Inicialización

```python
from src.data.mongodb_client import init_mongodb
from src.data.services import AnalyticsService

client = await init_mongodb()
db = client.get_database()
analytics = AnalyticsService(db)
```

### Resumen General

```python
summary = await analytics.get_summary(platform="linkedin")
# {
#     "total_examples": 150,
#     "total_generated": 500,
#     "avg_engagement_rate": 4.2,
#     "top_performing_hook_type": "QUESTION",
#     "most_common_topic": "productividad",
#     "posts_this_week": 25
# }
```

### Análisis de Hooks

```python
# Qué tipos de hook funcionan mejor
top_hooks = await analytics.get_top_hook_types(
    platform="linkedin",
    min_samples=10
)
# [
#     {"hook_type": "QUESTION", "avg_engagement": 5.8, "count": 45},
#     {"hook_type": "STORY", "avg_engagement": 4.9, "count": 38},
#     ...
# ]
```

### Análisis de Temas

```python
# Qué temas generan más engagement
top_topics = await analytics.get_top_topics(
    platform="linkedin",
    limit=10
)
# [
#     {"topic": "carrera profesional", "avg_engagement": 6.2, "count": 28},
#     {"topic": "productividad", "avg_engagement": 5.5, "count": 42},
#     ...
# ]
```

### Distribución de Rendimiento

```python
distribution = await analytics.get_performance_distribution(platform="linkedin")
# {
#     "viral": 5,      # >10% engagement
#     "high": 25,      # 5-10%
#     "good": 45,      # 2-5%
#     "average": 50,   # 1-2%
#     "low": 25        # <1%
# }
```

### Insights y Recomendaciones

```python
insights = await analytics.get_insights(platform="linkedin")
# {
#     "best_hook_type": {
#         "type": "QUESTION",
#         "recommendation": "Usa preguntas directas para mayor engagement"
#     },
#     "optimal_content_length": {
#         "words": 150,
#         "recommendation": "Posts de 100-200 palabras funcionan mejor"
#     },
#     "best_posting_topics": ["carrera", "productividad", "liderazgo"],
#     "areas_to_improve": [
#         "Pocas muestras de posts tipo HOWTO",
#         "El engagement promedio bajó esta semana"
#     ]
# }
```

## 🔄 SyncService

Mantiene sincronizados los datos entre MongoDB Atlas y ChromaDB para el sistema RAG.

### Inicialización

```python
from src.data.services import SyncService

sync = SyncService()
# o con repositorio existente
sync = SyncService(example_repo=my_repo)
```

### Sincronización de Posts

```python
# Sincronizar un post individual
success = await sync.sync_post_to_chroma(example_post)

# Sincronizar todos los pendientes
result = await sync.sync_all_pending()
# {
#     "total": 25,
#     "synced": 23,
#     "failed": 2,
#     "already_synced": 0,
#     "started_at": "2024-01-15T10:00:00Z",
#     "completed_at": "2024-01-15T10:00:15Z"
# }
```

### Resincronización Completa

```python
# ⚠️ Elimina todo de ChromaDB y lo recrea
result = await sync.full_resync()
```

### Estado de Sincronización

```python
status = await sync.get_sync_status()
# {
#     "mongodb": {
#         "total": 150,
#         "synced": 145,
#         "pending": 5
#     },
#     "chromadb": {
#         "documents": 145,
#         "collection": "successful_posts"
#     },
#     "in_sync": True,
#     "checked_at": "2024-01-15T10:30:00Z"
# }
```

### Búsqueda Semántica

```python
# Buscar posts similares usando embeddings
similar_posts = await sync.search_similar(
    query="consejos para mejorar la productividad en el trabajo",
    n_results=5,
    platform="linkedin",
    min_engagement=3.0
)
# [
#     {
#         "id": "uuid-123",
#         "content": "El contenido del post...",
#         "metadata": {"platform": "linkedin", "engagement_rate": 5.2, ...},
#         "similarity": 0.89
#     },
#     ...
# ]
```

## 🔧 Flujo de Datos

```
┌─────────────────────────────────────────────────────────────┐
│                      Content Generator                       │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      AnalyticsService                        │
│  - Análisis de rendimiento                                   │
│  - Recomendaciones                                           │
│  - Métricas agregadas                                        │
└─────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┴───────────────┐
              ▼                               ▼
┌─────────────────────────┐     ┌─────────────────────────┐
│   ExampleRepository     │     │   GeneratedRepository   │
│   (Posts de ejemplo)    │     │   (Posts generados)     │
└─────────────────────────┘     └─────────────────────────┘
              │                               │
              │         SyncService           │
              │    ┌──────────────────┐       │
              └───▶│ MongoDB ↔ Chroma │       │
                   └──────────────────┘       │
                            │                 │
              ┌─────────────┴─────────────────┘
              ▼
┌─────────────────────────────────────────────────────────────┐
│                      MongoDB Atlas                           │
│  - example_posts                                             │
│  - generated_posts                                           │
│  - post_analytics                                            │
└─────────────────────────────────────────────────────────────┘
              │
              │ SyncService.sync_all_pending()
              ▼
┌─────────────────────────────────────────────────────────────┐
│                        ChromaDB                              │
│  - successful_posts (embeddings para RAG)                    │
└─────────────────────────────────────────────────────────────┘
```

## 🧪 Testing

```python
import pytest
from unittest.mock import AsyncMock, MagicMock

@pytest.fixture
def mock_analytics():
    service = AnalyticsService.__new__(AnalyticsService)
    service.db = MagicMock()
    return service

async def test_get_summary(mock_analytics):
    mock_analytics.db["example_posts"].count_documents = AsyncMock(return_value=100)
    # ... más mocks ...
    
    result = await mock_analytics.get_summary()
    assert result["total_examples"] == 100
```

## 📚 Ejemplo de Uso Completo

```python
import asyncio
from src.data.mongodb_client import init_mongodb
from src.data.services import AnalyticsService, SyncService

async def analyze_and_sync():
    # Conectar
    client = await init_mongodb()
    db = client.get_database()
    
    # Analytics
    analytics = AnalyticsService(db)
    
    # Obtener insights para mejorar contenido
    insights = await analytics.get_insights(platform="linkedin")
    print(f"Mejor tipo de hook: {insights['best_hook_type']['type']}")
    print(f"Recomendación: {insights['best_hook_type']['recommendation']}")
    
    # Sincronización
    sync = SyncService()
    
    # Verificar estado
    status = await sync.get_sync_status()
    if not status["in_sync"]:
        print(f"Hay {status['mongodb']['pending']} posts pendientes de sync")
        
        # Sincronizar
        result = await sync.sync_all_pending()
        print(f"Sincronizados: {result['synced']}/{result['total']}")
    
    # Buscar contenido similar para inspiración
    similar = await sync.search_similar(
        query="cómo ser más productivo trabajando remoto",
        n_results=3
    )
    
    for post in similar:
        print(f"\n--- Similaridad: {post['similarity']:.2f} ---")
        print(post['content'][:200] + "...")

asyncio.run(analyze_and_sync())
```
