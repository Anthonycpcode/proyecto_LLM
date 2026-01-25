# 🚀 Content Generator API

<div align="center">

![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=flat-square&logo=fastapi)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python)
![Pydantic](https://img.shields.io/badge/Pydantic-V2-E92063?style=flat-square)
![Swagger](https://img.shields.io/badge/Swagger-OpenAPI_3.0-85EA2D?style=flat-square&logo=swagger)

**API REST para generación de contenido multi-idioma con IA local**

</div>

---

## 📖 ¿Qué es esta API?

Esta API es el **backend** del Content Generator. Actúa como puente entre:

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Frontend   │────▶│    API      │────▶│  Agentes IA │
│   (React)   │◀────│  (FastAPI)  │◀────│  (Ollama)   │
└─────────────┘     └─────────────┘     └─────────────┘
                           │
                    ┌──────┴──────┐
                    ▼             ▼
              ┌─────────┐   ┌─────────┐
              │ MongoDB │   │ChromaDB │
              └─────────┘   └─────────┘
```

### 🎯 ¿Para qué sirve?

| Sin la API | Con la API |
|------------|------------|
| Los agentes solo funcionan en scripts | Acceso vía HTTP desde cualquier cliente |
| No hay validación de datos | Validación automática con Pydantic |
| Sin documentación de endpoints | Swagger UI automático |
| Difícil de integrar | REST estándar, fácil integración |

---

## 🚀 Quick Start

### 1. Iniciar el servidor

```bash
# Opción 1: Desarrollo con hot-reload
uvicorn api.main:app --reload --port 8000

# Opción 2: Usando el módulo Python
python -m uvicorn api.main:app --reload --port 8000
```

### 2. Verificar que funciona

```bash
curl http://localhost:8000/api/v1/health/live
# {"status":"ok"}
```

### 3. Explorar la documentación

| Herramienta | URL | Descripción |
|-------------|-----|-------------|
| **Swagger UI** | http://localhost:8000/docs | Interfaz interactiva para probar endpoints |
| **ReDoc** | http://localhost:8000/redoc | Documentación en formato lectura |
| **OpenAPI** | http://localhost:8000/openapi.json | Spec JSON para generadores de clientes |

---

## 🛠️ Endpoints

### 📝 Content Generation

El corazón de la API. Genera contenido optimizado para redes sociales.

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/api/v1/content/generate` | 🎯 **Principal**: Genera contenido multi-idioma |
| `GET` | `/api/v1/content/{post_id}` | Obtiene un post guardado por ID |
| `GET` | `/api/v1/content/` | Lista los posts más recientes |

### 🧠 RAG System (Retrieval-Augmented Generation)

El sistema que "aprende" de posts exitosos para mejorar la generación.

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/api/v1/rag/search` | Busca posts similares semánticamente |
| `POST` | `/api/v1/rag/search` | Búsqueda avanzada (para queries largas) |
| `POST` | `/api/v1/rag/examples` | ➕ Agrega un post exitoso al sistema |
| `GET` | `/api/v1/rag/stats` | Estadísticas de la base de conocimiento |

### 🏥 Health Check

Endpoints para monitoreo y orquestación (K8s, Docker, etc.)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/api/v1/health` | Estado completo de todos los servicios |
| `GET` | `/api/v1/health/ready` | ✅ Readiness probe (K8s) |
| `GET` | `/api/v1/health/live` | 💓 Liveness probe (K8s) |

---

## 📝 Ejemplos de Uso Detallados

### 🎯 Generar Contenido (Endpoint Principal)

Este es el endpoint más importante. Genera contenido optimizado para una plataforma.

**Request:**
```bash
curl -X POST http://localhost:8000/api/v1/content/generate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "5 lecciones de liderazgo en startups",
    "platform": "linkedin",
    "languages": ["es", "en"],
    "audience": "founders y CTOs"
  }'
```

**¿Qué pasa internamente?**
```
1. 🎯 Strategist → Define ángulo y estructura
2. ✍️ Writer → Escribe el contenido
3. 🌐 Translator → Traduce a idiomas solicitados
4. ✅ Quality Checker → Evalúa con problemas, sugerencias y conclusiones
5. 📤 Respuesta → JSON con todo el contenido
```

**Response:**
```json
{
  "posts": {
    "es": "🚀 5 lecciones que aprendí liderando startups...",
    "en": "🚀 5 lessons I learned leading startups..."
  },
  "topic": "5 lecciones de liderazgo en startups",
  "platform": "linkedin",
  "quality": {
    "score": 8.5,
    "passed": true,
    "issues": [
      "El CTA podría ser más específico"
    ],
    "suggestions": [
      "Considera agregar una pregunta directa al inicio"
    ],
    "conclusions": [
      "Contenido bien estructurado para LinkedIn",
      "Buen potencial de engagement"
    ]
  },
  "generation_time_ms": 3500,
  "success": true
}
```

### 🔍 Buscar Posts Similares (RAG)

Encuentra posts exitosos similares a tu tema. Útil para inspiración.

```bash
# Búsqueda simple
curl "http://localhost:8000/api/v1/rag/search?query=liderazgo%20tech&limit=5"

# Búsqueda avanzada (con filtros)
curl -X POST http://localhost:8000/api/v1/rag/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "consejos de productividad para developers",
    "platform": "linkedin",
    "limit": 10
  }'
```

### ➕ Agregar Post Exitoso al RAG

¿Tienes un post que funcionó muy bien? Agrégalo para mejorar futuras generaciones.

```bash
curl -X POST http://localhost:8000/api/v1/rag/examples \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Post de ejemplo exitoso sobre liderazgo...",
    "platform": "linkedin",
    "topic_tags": ["liderazgo", "tech"],
    "hook_type": "story"
  }'
```

### 🏥 Health Check Completo

Verifica el estado de todos los servicios (útil para debugging).

```bash
curl http://localhost:8000/api/v1/health
```

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "services": [
    {"name": "ollama", "status": "healthy", "latency_ms": 45.2},
    {"name": "chromadb", "status": "healthy", "latency_ms": 12.5},
    {"name": "mongodb", "status": "healthy", "latency_ms": 8.3}
  ]
}
```

---

## 📁 Estructura del Código

```
api/
├── __init__.py          # Inicialización del módulo
├── main.py              # 🏭 FastAPI app factory
│                        #    - Crea la aplicación
│                        #    - Configura CORS, middleware
│                        #    - Registra routers
│
└── v1/                  # Versión 1 de la API
    ├── __init__.py
    ├── dependencies.py  # 💉 Dependency Injection
    │                    #    - Obtiene instancias de servicios
    │                    #    - Gestiona conexiones a DB
    │
    ├── schemas.py       # 📋 Pydantic Models
    │                    #    - Validación de requests
    │                    #    - Serialización de responses
    │
    └── routers/         # 🛣️ Endpoints organizados
        ├── __init__.py
        ├── content.py   # POST /generate, GET /{id}
        ├── rag.py       # GET/POST /search, POST /examples
        └── health.py    # GET /health, /ready, /live
```

### 🔄 Flujo de una Request

```
Request HTTP
    │
    ▼
┌─────────────┐
│   FastAPI   │  ← CORS, validación automática
└─────────────┘
    │
    ▼
┌─────────────┐
│   Router    │  ← Endpoint específico
└─────────────┘
    │
    ▼
┌─────────────┐
│ Dependencies│  ← Inyección de servicios
└─────────────┘
    │
    ▼
┌─────────────┐
│  Services   │  ← Lógica de negocio
└─────────────┘
    │
    ▼
Response JSON
```

---

## 🔧 Configuración

La API usa variables de entorno. Copia `.env.example` a `.env` y ajusta:

```env
# 🖥️ Servidor
API_HOST=0.0.0.0
API_PORT=8000
APP_ENV=development          # development | production

# 🤖 LLM (Ollama) - Modelos por agente
LLM_WRITER_MODEL=llama3.2:3b
LLM_STRATEGIST_MODEL=llama3.2:3b
LLM_TRANSLATOR_MODEL=llama3.2:3b
LLM_QUALITY_MODEL=llama3.2:3b

# 🧠 RAG (ChromaDB)
CHROMA_DB_DIR=./data/chroma_db
CHROMA_COLLECTION_POSTS=successful_posts

# 🗄️ MongoDB
MONGODB_URI=mongodb://localhost:27017/
MONGODB_DATABASE=content_generator
```

---

## 🔐 CORS (Cross-Origin Resource Sharing)

La API permite requests desde estos orígenes:

| Origen | Puerto | Framework |
|--------|--------|-----------|
| `localhost:3000` | React CRA |
| `localhost:5173` | Vite (actual) |
| `localhost:8080` | Vue.js |
| `*` (todos) | Solo en desarrollo |

> ⚠️ En producción, configura `ALLOWED_ORIGINS` con los dominios específicos.

---

## 🧪 Tests

```bash
# Todos los tests de la API
pytest tests/test_api/ -v

# Con cobertura de código
pytest tests/test_api/ --cov=api --cov-report=term-missing

# Solo un archivo de tests
pytest tests/test_api/test_content_router.py -v
```

### 📊 Cobertura actual

```
tests/test_api/
├── test_schemas.py         ✅ Validación de schemas
├── test_content_router.py  ✅ Endpoints de contenido  
├── test_rag_router.py      ✅ Endpoints de RAG
└── test_health_router.py   ✅ Health checks
```

---

## 📊 Plataformas Soportadas

| Plataforma | Límite | Optimizaciones |
|------------|--------|----------------|
| **LinkedIn** | 3,000 chars | Tono profesional, hashtags moderados |
| **Twitter/X** | 280 chars | Conciso, impactante |
| **Instagram** | 2,200 chars | Visual, storytelling |

## 🌐 Idiomas Soportados

| Código | Idioma | Bandera |
|--------|--------|---------|
| `es` | Español | 🇪🇸 |
| `en` | English | 🇺🇸 |
| `it` | Italiano | 🇮🇹 |
| `fr` | Français | 🇫🇷 |
| `pt` | Português | 🇵🇹 |
| `de` | Deutsch | 🇩🇪 |

---

## 🚨 Errores Comunes

### 422 Unprocessable Entity
```json
{"detail": [{"loc": ["body", "platform"], "msg": "field required"}]}
```
**Solución:** Revisa que envías todos los campos requeridos.

### 503 Service Unavailable
```json
{"detail": "Ollama service not available"}
```
**Solución:** Asegúrate de que Ollama está corriendo: `ollama serve`

### 500 Internal Server Error
**Solución:** Revisa los logs del servidor para más detalles.

---

## 📚 Recursos Adicionales

- 📖 [Documentación de FastAPI](https://fastapi.tiangolo.com/)
- 🦙 [Ollama - Modelos disponibles](https://ollama.ai/library)
- 📊 [Pydantic V2 - Validación](https://docs.pydantic.dev/latest/)
