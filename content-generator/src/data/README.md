# 📦 Data Layer - Content Generator

<div align="center">

![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-00684A?style=flat-square&logo=mongodb)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vectores-FF6F00?style=flat-square)
![Pydantic](https://img.shields.io/badge/Pydantic-V2-E92063?style=flat-square)

**Capa de datos con MongoDB Atlas y ChromaDB para RAG**

</div>

---

## 📖 ¿Qué es la Data Layer?

Es la capa que maneja **toda la persistencia de datos** del Content Generator:

```
┌─────────────────────────────────────────────────────────────────┐
│                       DATA LAYER                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────┐         ┌──────────────────┐             │
│  │     MongoDB      │◄────────│    SyncService   │─────────────▶│
│  │     (Atlas)      │         │                  │             │
│  │                  │         └──────────────────┘             │
│  │ • Posts de ejemplo│                │                        │
│  │ • Posts generados │                │                        │
│  │ • Analytics      │                 ▼                        │
│  └──────────────────┘         ┌──────────────────┐             │
│                               │     ChromaDB     │             │
│                               │    (Vectores)    │             │
│                               │                  │             │
│                               │ • Embeddings     │             │
│                               │ • Búsqueda RAG   │             │
│                               └──────────────────┘             │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 🎯 ¿Para qué sirve?

| Sin Data Layer | Con Data Layer |
|----------------|----------------|
| Posts se pierden al reiniciar | Persistencia en MongoDB |
| No hay historial | Registro de todos los posts |
| Sin aprendizaje | RAG aprende de posts exitosos |
| Búsqueda por texto exacto | Búsqueda semántica con vectores |

## 📁 Estructura

```
src/data/
├── __init__.py              # Exports del módulo
├── mongodb_client.py        # Cliente singleton de MongoDB
├── models/                  # Modelos de datos (Pydantic)
│   ├── __init__.py
│   └── post_models.py       # ExamplePost, GeneratedPost, Analytics
├── repositories/            # Patrón Repository (CRUD)
│   ├── __init__.py
│   ├── example_repository.py    # Posts de ejemplo
│   └── generated_repository.py  # Posts generados
└── services/               # Lógica de negocio
    ├── __init__.py
    ├── analytics_service.py     # Métricas y reportes
    └── sync_service.py          # Sincronización MongoDB ↔ ChromaDB
```

## 🚀 Uso Rápido

### Conexión a MongoDB Atlas

```python
from src.data.mongodb_client import get_mongodb_client, init_mongodb

# Async (recomendado para FastAPI/agentes)
client = await init_mongodb()
db = client.get_database()

# Sync (para scripts/CLI)
client = get_mongodb_client()
db = client.get_sync_database()
```

### Trabajar con Posts de Ejemplo

```python
from src.data.repositories import ExampleRepository
from src.data.models import ExamplePost, PostMetrics, HookType

# Inicializar
repo = ExampleRepository(db)

# Crear un post
post = ExamplePost(
    platform="linkedin",
    content="Tu contenido aquí...",
    hook="El hook que captura atención",
    hook_type=HookType.QUESTION,
    topic="productividad",
    metrics=PostMetrics(likes=100, comments=20, shares=10, impressions=5000)
)

# Guardar
post_id = await repo.add(post)

# Buscar
top_posts = await repo.get_top_performers(platform="linkedin", limit=10)
```

### Sincronizar con ChromaDB

```python
from src.data.services import SyncService

sync = SyncService()

# Sincronizar posts pendientes
result = await sync.sync_all_pending()

# Ver estado de sincronización
status = await sync.get_sync_status()

# Búsqueda semántica
similar = await sync.search_similar(
    query="consejos de productividad",
    n_results=5,
    platform="linkedin"
)
```

## 🔧 Configuración

Las variables de entorno necesarias están en `.env`:

```env
# MongoDB Atlas
MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/
MONGODB_DATABASE=content_generator
MONGODB_COLLECTION_EXAMPLES=example_posts
MONGODB_COLLECTION_GENERATED=generated_posts
MONGODB_COLLECTION_ANALYTICS=post_analytics

# Pool de conexiones
MONGODB_MIN_POOL_SIZE=1
MONGODB_MAX_POOL_SIZE=10
MONGODB_TIMEOUT_MS=5000
```

## 📊 Modelos de Datos

### 🎯 ¿Qué son los modelos?

Los modelos definen la **estructura** de los datos. Usan Pydantic para validación automática.

```python
# Ejemplo: si pasas datos incorrectos, Pydantic los rechaza
post = ExamplePost(
    platform="tiktok",  # ❌ Error! Solo linkedin, twitter, instagram
    content=""          # ❌ Error! No puede estar vacío
)
```

### ExamplePost
Posts de referencia que el sistema RAG usa para aprender.

```python
from src.data.models import ExamplePost, PostMetrics, HookType

post = ExamplePost(
    platform="linkedin",
    content="El 80% de los desarrolladores...",
    hook="¿Sabías que el 80%...?",
    hook_type=HookType.QUESTION,      # QUESTION, STORY, STATISTIC, BOLD_CLAIM
    topic="productividad",
    metrics=PostMetrics(
        likes=150,
        comments=45,
        shares=20,
        impressions=8000
    )
)
```

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | str | UUID único (auto-generado) |
| `platform` | str | linkedin, twitter, instagram |
| `content` | str | Texto completo del post |
| `hook` | str | Primera línea que captura atención |
| `hook_type` | HookType | Tipo de gancho utilizado |
| `topic` | str | Tema/categoría del post |
| `metrics` | PostMetrics | Métricas de rendimiento |
| `synced_to_chroma` | bool | ¿Ya está en ChromaDB? |
| `created_at` | datetime | Fecha de creación |

### GeneratedPost
Posts creados por el sistema de IA.

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | str | UUID único |
| `topic` | str | Tema original de la solicitud |
| `platform` | str | Plataforma destino |
| `content_versions` | dict | `{"es": "...", "en": "..."}` |
| `quality_score` | float | Puntuación 0-10 |
| `status` | str | draft, review, approved, published |
| `created_at` | datetime | Fecha de generación |

---

## 🔄 Sistema RAG: MongoDB + ChromaDB

### ¿Cómo funciona?

```
                    FLUJO DE DATOS
                    
┌─────────────────────────────────────────────────────────────────┐
│  1. NUEVO POST DE EJEMPLO                                        │
│     ExamplePost → MongoDB (guardado)                            │
└─────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  2. SINCRONIZACIÓN                                               │
│     SyncService lee posts con synced_to_chroma=false            │
│     → Genera embeddings con el modelo de lenguaje               │
│     → Guarda vectores en ChromaDB                               │
│     → Actualiza synced_to_chroma=true                           │
└─────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  3. BÚSQUEDA SEMÁNTICA (RAG)                                     │
│     Usuario pregunta: "tips de productividad"                   │
│     → Se convierte a vector (embedding)                         │
│     → ChromaDB encuentra posts similares                        │
│     → Se usan como contexto para generar nuevo contenido        │
└─────────────────────────────────────────────────────────────────┘
```

### Ejemplo de Búsqueda Semántica

```python
from src.data.services import SyncService

sync = SyncService()

# Buscar posts similares a un tema
results = await sync.search_similar(
    query="consejos para ser más productivo trabajando remoto",
    n_results=5,
    platform="linkedin"  # Opcional: filtrar por plataforma
)

# results contiene los 5 posts más relevantes semánticamente
for post in results:
    print(f"Similitud: {post.score}")
    print(f"Contenido: {post.content[:100]}...")
```

---

## 📝 Scripts de Utilidad

```bash
# 📥 Poblar base de datos con ejemplos predefinidos
python scripts/seed_examples.py

# 🔄 Limpiar y repoblar desde cero
python scripts/seed_examples.py --clear

# 🗑️ Solo limpiar (vaciar colecciones)
python scripts/seed_examples.py --clear-only

# 🔍 Verificar conexión a MongoDB
python scripts/check_mongodb.py
```

---

## 🏗️ Patrón Repository

El módulo sigue el patrón **Repository** para separar responsabilidades:

```
┌─────────────────────────────────────────────────────────────────┐
│                        ARQUITECTURA                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   ┌─────────────┐    ┌──────────────┐    ┌─────────────┐       │
│   │   Models    │    │ Repositories │    │  Services   │       │
│   │  (Pydantic) │    │    (CRUD)    │    │  (Lógica)   │       │
│   └─────────────┘    └──────────────┘    └─────────────┘       │
│         │                   │                   │                │
│   Define qué es      Cómo guardar/      Operaciones            │
│   un Post           leer de MongoDB    complejas               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Beneficios

| Beneficio | Descripción |
|-----------|-------------|
| **Testeable** | Cada capa se puede probar independientemente |
| **Flexible** | Puedes cambiar MongoDB por otra DB sin romper nada |
| **Mantenible** | Código organizado y fácil de entender |
| **Escalable** | Fácil agregar nuevas operaciones |

---

## 🧪 Tests

```bash
# Todos los tests de data
pytest tests/test_data/ -v

# Solo modelos
pytest tests/test_data/test_models.py -v

# Solo repositorios
pytest tests/test_data/test_repositories.py -v

# Con coverage
pytest tests/test_data/ --cov=src/data
```

---

## 🐛 Troubleshooting

### Error de conexión a MongoDB

```python
# Verificar que la URI es correcta
MONGODB_URI=mongodb+srv://usuario:password@cluster.mongodb.net/
```

**Solución:** 
1. Verifica credenciales en MongoDB Atlas
2. Asegúrate de que tu IP está en la whitelist
3. Verifica el nombre del cluster

### ChromaDB no sincroniza

**Síntoma:** `synced_to_chroma` siempre en `false`

**Solución:**
```python
from src.data.services import SyncService
sync = SyncService()
await sync.sync_all_pending()  # Forzar sincronización
```

### Posts duplicados

**Solución:** Los modelos usan UUID único. Si ves duplicados, limpia y repobla:
```bash
python scripts/seed_examples.py --clear
```
