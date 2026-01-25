# 📋 Models - Modelos de Datos Pydantic

Este directorio contiene todos los modelos de datos del proyecto, definidos con Pydantic para validación automática y serialización.

## 📁 Archivos

```
models/
├── __init__.py          # Exports
└── post_models.py       # Modelos de posts y métricas
```

## 📊 Modelos Disponibles

### `post_models.py`

#### Enums

```python
from src.data.models import HookType, PerformanceTier

# Tipos de hook para posts
HookType.QUESTION      # "¿Sabías que...?"
HookType.STORY         # "El otro día me pasó..."
HookType.STATISTIC     # "El 80% de las personas..."
HookType.CONTROVERSIAL # "Opinión impopular:..."
HookType.CURIOSITY     # "Lo que nadie te cuenta sobre..."
HookType.HOWTO         # "Cómo logré X en Y días"
HookType.LIST          # "5 cosas que aprendí..."

# Niveles de rendimiento
PerformanceTier.VIRAL      # Top 1% - engagement_rate > 10%
PerformanceTier.HIGH       # Top 10% - engagement_rate > 5%
PerformanceTier.GOOD       # Top 25% - engagement_rate > 2%
PerformanceTier.AVERAGE    # Promedio - engagement_rate > 1%
PerformanceTier.LOW        # Bajo rendimiento - resto
```

#### PostMetrics

Métricas de rendimiento de un post:

```python
from src.data.models import PostMetrics

metrics = PostMetrics(
    likes=500,
    comments=50,
    shares=25,
    impressions=10000,
    saves=100,
    clicks=200
)

# Engagement rate se calcula automáticamente
print(metrics.engagement_rate)  # 5.75% = (500+50+25)/10000 * 100
```

#### ExamplePost

Post de ejemplo para entrenar el sistema RAG:

```python
from src.data.models import ExamplePost, PostMetrics, HookType

post = ExamplePost(
    platform="linkedin",
    content="El contenido completo del post...",
    hook="La primera línea que captura atención",
    cta="¿Qué opinas tú?",
    hook_type=HookType.QUESTION,
    topic="productividad",
    tags=["tips", "trabajo", "eficiencia"],
    language="es",
    metrics=PostMetrics(
        likes=1000,
        comments=150,
        shares=50,
        impressions=20000
    ),
    source="manual",  # o "scraped", "imported"
    author_name="Nombre del autor original",
    notes="Notas sobre por qué funciona bien"
)
```

#### GeneratedPost

Post generado por el sistema de IA:

```python
from src.data.models import GeneratedPost

post = GeneratedPost(
    platform="linkedin",
    prompt_used="Genera un post sobre...",
    topic="inteligencia artificial",
    target_audience="profesionales tech",
    content_versions={
        "es": "Contenido en español...",
        "en": "Content in English..."
    },
    status="draft",  # draft -> review -> approved -> published
    generation_params={
        "model": "llama3.2:3b",
        "temperature": 0.8
    }
)
```

#### PostAnalytics

Registro de analíticas para un post publicado:

```python
from src.data.models import PostAnalytics

analytics = PostAnalytics(
    post_id="uuid-del-post",
    platform="linkedin",
    metrics_snapshots=[
        {"timestamp": "2024-01-15T10:00:00Z", "likes": 100, ...},
        {"timestamp": "2024-01-15T14:00:00Z", "likes": 250, ...}
    ],
    peak_engagement_hour=14,
    audience_demographics={"country": {"ES": 45, "MX": 30, ...}}
)
```

## 🔧 Validación Automática

Todos los modelos incluyen validación automática:

```python
# Esto fallará con ValidationError
post = ExamplePost(
    platform="tiktok",  # No soportado
    content=""  # Muy corto
)

# Validación de métricas
metrics = PostMetrics(
    likes=-10,  # Error: debe ser >= 0
    impressions=0  # Error: debe ser > 0 para calcular engagement
)
```

## 📤 Serialización

```python
# A diccionario (para MongoDB)
post_dict = post.model_dump()

# A JSON
post_json = post.model_dump_json()

# Desde diccionario
post = ExamplePost(**document_from_mongodb)
```

## 🎯 Campos Computados

Algunos campos se calculan automáticamente:

```python
metrics = PostMetrics(likes=100, comments=10, shares=5, impressions=2000)

# engagement_rate es un campo computado
print(metrics.engagement_rate)  # 5.75

# performance_tier también
print(metrics.performance_tier)  # PerformanceTier.GOOD
```

## 📚 Relaciones entre Modelos

```
┌──────────────┐
│ ExamplePost  │─────┐
└──────────────┘     │
                     ▼
              ┌─────────────┐
              │ PostMetrics │
              └─────────────┘
                     ▲
┌───────────────┐    │
│ GeneratedPost │────┘
└───────────────┘
        │
        ▼
┌───────────────┐
│ PostAnalytics │
└───────────────┘
```
