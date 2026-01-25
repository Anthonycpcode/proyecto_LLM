# 🚀 Content Generator - Sistema de Generación de Contenido con IA

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/LangChain-0.3.x-green.svg" alt="LangChain">
  <img src="https://img.shields.io/badge/Ollama-Local_LLM-orange.svg" alt="Ollama">
  <img src="https://img.shields.io/badge/MongoDB-Atlas-brightgreen.svg" alt="MongoDB">
  <img src="https://img.shields.io/badge/Apple_Silicon-M3_Optimized-black.svg" alt="M3">
</p>

Sistema inteligente de generación de contenido para redes sociales, optimizado para **MacBook Air M3 con 16GB RAM**. Utiliza agentes de IA locales (Ollama), base de datos vectorial (ChromaDB) y MongoDB Atlas para crear posts multilingües de alta calidad.

---

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Arquitectura](#-arquitectura)
- [Requisitos](#-requisitos)
- [Instalación](#-instalación)
- [Configuración](#-configuración)
- [Uso](#-uso)
- [Flujo de Trabajo](#-flujo-de-trabajo)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Componentes](#-componentes)
- [Scripts Disponibles](#-scripts-disponibles)
- [API de Datos](#-api-de-datos)
- [Optimizaciones M3](#-optimizaciones-m3)

---

## ✨ Características

### 🤖 Generación de Contenido
- **Multi-plataforma**: LinkedIn, Twitter/X, Instagram
- **Multi-idioma**: Español, Inglés, Italiano, Francés, Alemán, Portugués
- **Estrategia automática**: Genera hooks, CTAs, hashtags y ángulos únicos
- **Control de calidad**: Validación automática con puntuación 0-10

### 🧠 Inteligencia Artificial Local
- **100% Local**: Usa Ollama, sin depender de APIs externas
- **Modelo ligero**: llama3.2:3b (2GB RAM) optimizado para M3
- **Aceleración MPS**: Aprovecha el GPU de Apple Silicon
- **RAG integrado**: Aprende de posts exitosos

### 💾 Persistencia de Datos
- **MongoDB Atlas**: Almacena posts de ejemplo y generados
- **ChromaDB**: Base vectorial para búsqueda semántica (RAG)
- **Caché de traducciones**: Evita procesamientos repetidos

### 🎨 Generación de Imágenes
- **Stable Diffusion 1.5**: Imágenes para acompañar posts
- **Prompts automáticos**: El LLM genera el prompt de imagen
- **Optimizado para MPS**: Funciona eficientemente en M3

---

## 🏗 Arquitectura

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              USUARIO                                     │
│                    (CLI / Modo Interactivo)                              │
└─────────────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           main.py                                        │
│                    (Punto de Entrada)                                    │
└─────────────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        ORCHESTRATOR                                      │
│              (src/core/orchestrator.py)                                  │
│  Coordina el flujo entre todos los agentes                               │
└─────────────────────────────────────────────────────────────────────────┘
          │              │              │              │              │
          ▼              ▼              ▼              ▼              ▼
    ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
    │Strategist│  │  Writer  │  │ Quality  │  │Translator│  │  Image   │
    │          │  │          │  │ Checker  │  │          │  │Generator │
    └──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘
          │              │              │              │              │
          └──────────────┴──────────────┴──────────────┴──────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────┐
                    │     LangChain + Ollama   │
                    │      (llama3.2:3b)       │
                    └──────────────────────────┘
                                   │
          ┌────────────────────────┼────────────────────────┐
          ▼                        ▼                        ▼
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│  MongoDB Atlas   │    │    ChromaDB      │    │   Disk Cache     │
│  (Posts, Analytics)│  │  (Embeddings/RAG) │    │  (Traducciones)  │
└──────────────────┘    └──────────────────┘    └──────────────────┘
```

---

## 📦 Requisitos

### Hardware
- **CPU**: Apple Silicon M1/M2/M3 (recomendado M3)
- **RAM**: Mínimo 16GB
- **Almacenamiento**: 10GB libres (modelos + datos)

### Software
- **macOS**: Sonoma 14+ o Sequoia 15+
- **Python**: 3.11 o 3.12
- **Ollama**: Última versión
- **MongoDB Atlas**: Cuenta gratuita (M0)

---

## 🛠 Instalación

### 1. Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/content-generator.git
cd content-generator
```

### 2. Crear entorno virtual
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Instalar Ollama y modelo
```bash
# Instalar Ollama (si no lo tienes)
brew install ollama

# Iniciar servicio
ollama serve

# En otra terminal, descargar modelo
ollama pull llama3.2:3b
```

### 5. Configurar MongoDB Atlas
1. Crear cuenta en [MongoDB Atlas](https://cloud.mongodb.com/)
2. Crear cluster gratuito M0
3. Configurar usuario y contraseña
4. Agregar IP a Network Access (o 0.0.0.0/0 para desarrollo)
5. Copiar connection string

---

## ⚙️ Configuración

### Archivo `.env`

Crear archivo `.env` en `content-generator/`:

```env
# =========================
# APP CONFIG
# =========================
APP_NAME=ContentGenerator
APP_ENV=development
APP_DEBUG=true

# =========================
# LLM CONFIG (Ollama)
# =========================
LLM_STRATEGIST_MODEL=llama3.2:3b
LLM_WRITER_MODEL=llama3.2:3b
LLM_TRANSLATOR_MODEL=llama3.2:3b
LLM_TEMPERATURE_STRATEGIST=0.7
LLM_TEMPERATURE_WRITER=0.8
LLM_TEMPERATURE_TRANSLATOR=0.4

# =========================
# CONTENT CONFIG
# =========================
DEFAULT_PLATFORM=linkedin
SUPPORTED_LANGS=es,en,it,fr
BASE_LANGUAGE=es

# =========================
# RAG / VECTOR DB (ChromaDB)
# =========================
CHROMA_DB_DIR=./data/chroma_db
CHROMA_COLLECTION_POSTS=successful_posts

# =========================
# MONGODB ATLAS
# =========================
MONGODB_URI=mongodb+srv://usuario:password@cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority
MONGODB_DATABASE=content_generator
MONGODB_COLLECTION_EXAMPLES=example_posts
MONGODB_COLLECTION_GENERATED=generated_posts
MONGODB_COLLECTION_ANALYTICS=post_analytics
```

---

## 🚀 Uso

### Modo Comando Directo
```bash
cd content-generator

# Generar post sobre un tema
python main.py --topic "Inteligencia Artificial en 2026" --platform linkedin

# Generar para Twitter en múltiples idiomas
python main.py --topic "Python tips" --platform twitter --languages es,en,fr

# Sin verificación de calidad (más rápido)
python main.py --topic "Productividad" --platform linkedin --no-quality-check
```

### Modo Interactivo
```bash
python main.py --interactive
```

Ejemplo de sesión:
```
🤖 Content Generator - Modo Interactivo
   Optimizado para M3 con 16GB RAM

📝 Tema del post (o 'salir'): Trabajo remoto en 2026
📱 Plataforma [linkedin/twitter/instagram]: linkedin
🌍 Idiomas (separados por coma) [es,en]: es,en,it

🚀 Generando contenido sobre: Trabajo remoto en 2026
   📱 Plataforma: linkedin
   👥 Audiencia: profesionales tech
   🌍 Idiomas: es, en, it
   💾 Memoria disponible: 10.2 GB

📋 Paso 1/4: Planificando estrategia...
   ✅ Ángulo: El trabajo remoto ya no es el futuro, es el p...

✍️  Paso 2/4: Escribiendo contenido...
   ✅ Post generado (1847 caracteres)

🔍 Paso 3/4: Verificando calidad...
   ✅ Puntuación: 8.5/10

🌐 Paso 4/4: Traduciendo a 2 idiomas...
   → Traduciendo a en... ✅
   → Traduciendo a it... ✅

✨ ¡Contenido generado exitosamente!
```

---

## 🔄 Flujo de Trabajo

### Pipeline de Generación Completo

```
┌─────────────────────────────────────────────────────────────────┐
│  1️⃣  ENTRADA: Usuario proporciona tema + plataforma + idiomas   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  2️⃣  ESTRATEGIA (ContentStrategist)                             │
│     • Genera ángulo único                                        │
│     • Crea 3 hooks alternativos                                  │
│     • Define hashtags relevantes                                 │
│     • Establece CTA efectivo                                     │
│     • Identifica puntos clave                                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  3️⃣  BÚSQUEDA RAG (ContentMemory + SyncService)                 │
│     • Busca posts similares en ChromaDB                          │
│     • Recupera ejemplos exitosos de MongoDB                      │
│     • Proporciona inspiración al Writer                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  4️⃣  ESCRITURA (ContentWriter)                                  │
│     • Escribe post en español (idioma base)                      │
│     • Usa estrategia + ejemplos RAG                              │
│     • Aplica tono definido                                       │
│     • Incluye emojis y formato                                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  5️⃣  VALIDACIÓN (QualityChecker)                                │
│     • Verifica longitud según plataforma                         │
│     • Evalúa claridad y engagement                               │
│     • Detecta errores gramaticales                               │
│     • Puntuación 0-10                                            │
│     • Si score < 7: mejora automática                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  6️⃣  TRADUCCIÓN (Translator)                                    │
│     • Traduce a idiomas seleccionados                            │
│     • Preserva emojis, hashtags, formato                         │
│     • Usa caché para evitar repeticiones                         │
│     • Traducción paralela (eficiente)                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  7️⃣  IMAGEN (ImageGenerator) [Opcional]                         │
│     • LLM genera prompt de imagen                                │
│     • Stable Diffusion crea imagen                               │
│     • Optimizado para MPS                                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  8️⃣  SALIDA: Posts en todos los idiomas + metadatos             │
│     • Contenido listo para publicar                              │
│     • Estrategia documentada                                     │
│     • Puntuación de calidad                                      │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Estructura del Proyecto

```
content-generator/
├── main.py                      # 🚀 Punto de entrada principal
├── requirements.txt             # 📦 Dependencias del proyecto
├── .env                         # ⚙️ Configuración (no en git)
│
├── data/                        # 💾 Datos persistentes
│   ├── cache/                   # Caché de traducciones
│   │   └── translations/
│   ├── chroma_db/               # Base de datos vectorial
│   └── examples/                # Posts de ejemplo (JSON)
│
├── scripts/                     # 🛠️ Scripts de utilidad
│   ├── check_mongodb.py         # Verificar conexión MongoDB
│   ├── seed_examples.py         # Poblar BD con ejemplos
│   └── README.md
│
└── src/                         # 📂 Código fuente
    │
    ├── agents/                  # 🤖 Agentes de IA
    │   ├── content_strategist.py    # Planificación
    │   ├── content_writer.py        # Escritura
    │   ├── quality_checker.py       # Validación
    │   ├── translator.py            # Traducción
    │   ├── image_generator.py       # Imágenes
    │   └── desarrollo.md            # Documentación
    │
    ├── core/                    # ⚙️ Núcleo del sistema
    │   ├── config.py                # Configuración Pydantic
    │   ├── orchestrator.py          # Coordinador de agentes
    │   └── memory.py                # Sistema RAG
    │
    ├── data/                    # 💾 Capa de datos
    │   ├── mongodb_client.py        # Cliente MongoDB
    │   ├── models/                  # Modelos Pydantic
    │   │   └── post_models.py
    │   ├── repositories/            # Patrón Repository
    │   │   ├── example_repository.py
    │   │   └── generated_repository.py
    │   └── services/                # Servicios de negocio
    │       ├── analytics_service.py
    │       └── sync_service.py      # Sync MongoDB ↔ ChromaDB
    │
    ├── mcp/                     # 🔌 Model Context Protocol
    │   ├── servers/                 # Servidores MCP
    │   └── tools/                   # Herramientas MCP
    │
    ├── prompts/                 # 📝 Plantillas de prompts
    │   ├── strategist_prompts.py
    │   ├── writer_prompts.py
    │   └── translator_prompts.py
    │
    └── utils/                   # 🔧 Utilidades
        ├── cache_manager.py         # Gestión de caché
        └── memory_monitor.py        # Monitor de RAM
```

---

## 🔧 Componentes

### Agentes de IA

| Agente | Archivo | Propósito | Modelo |
|--------|---------|-----------|--------|
| **Strategist** | `content_strategist.py` | Planifica estrategia de contenido | llama3.2:3b |
| **Writer** | `content_writer.py` | Escribe el post | llama3.2:3b |
| **Quality Checker** | `quality_checker.py` | Valida y mejora calidad | llama3.2:3b |
| **Translator** | `translator.py` | Traduce a múltiples idiomas | llama3.2:3b |
| **Image Generator** | `image_generator.py` | Genera imágenes | SD 1.5 + llama |

### Capa de Datos

| Componente | Archivo | Propósito |
|------------|---------|-----------|
| **MongoDBClient** | `mongodb_client.py` | Conexión singleton a Atlas |
| **ExampleRepository** | `example_repository.py` | CRUD posts de ejemplo |
| **GeneratedRepository** | `generated_repository.py` | CRUD posts generados |
| **AnalyticsService** | `analytics_service.py` | Métricas y reportes |
| **SyncService** | `sync_service.py` | Sincronización MongoDB ↔ ChromaDB |

---

## 📜 Scripts Disponibles

### Verificar conexión MongoDB
```bash
python scripts/check_mongodb.py
```
Muestra configuración y prueba la conexión a Atlas.

### Poblar base de datos con ejemplos
```bash
# Insertar posts de ejemplo
python scripts/seed_examples.py

# Limpiar y reinsertar
python scripts/seed_examples.py --clear

# Solo limpiar
python scripts/seed_examples.py --clear-only
```

### Verificar memoria del sistema
```python
from src.utils.memory_monitor import MemoryMonitor

mem = MemoryMonitor.check_memory()
print(f"RAM disponible: {mem['available_gb']:.1f} GB")
```

---

## 💾 API de Datos

### Trabajar con Posts de Ejemplo

```python
import asyncio
from src.data.mongodb_client import init_mongodb
from src.data.repositories import ExampleRepository

async def example():
    # Conectar
    client = await init_mongodb()
    db = client.get_database()
    repo = ExampleRepository(db)
    
    # Buscar posts de LinkedIn con alto engagement
    top_posts = await repo.get_top_performers(
        platform="linkedin",
        limit=5,
        min_engagement=3.0
    )
    
    for post in top_posts:
        print(f"Engagement: {post.metrics.engagement_rate}%")
        print(f"Contenido: {post.content[:100]}...")
    
    await client.disconnect()

asyncio.run(example())
```

### Búsqueda Semántica (RAG)

```python
from src.data.services import SyncService

async def search():
    sync = SyncService()
    
    results = await sync.search_similar(
        query="consejos para mejorar productividad",
        n_results=3,
        platform="linkedin"
    )
    
    for r in results:
        print(f"Similaridad: {r['similarity']:.2f}")
        print(f"Contenido: {r['content'][:100]}...")

asyncio.run(search())
```

### Analytics

```python
from src.data.services import AnalyticsService

async def analytics():
    client = await init_mongodb()
    db = client.get_database()
    analytics = AnalyticsService(db)
    
    summary = await analytics.get_summary()
    print(f"Total ejemplos: {summary.total_examples}")
    print(f"Engagement promedio: {summary.avg_engagement_rate}%")
    
    await client.disconnect()

asyncio.run(analytics())
```

---

## ⚡ Optimizaciones M3

### Uso de Memoria por Componente

| Componente | RAM Estimada | Notas |
|------------|--------------|-------|
| Ollama (llama3.2:3b) | ~2.5 GB | Modelo en memoria |
| ChromaDB | ~500 MB | Depende del tamaño de la BD |
| Sentence Transformers | ~300 MB | Embeddings |
| Python + deps | ~500 MB | Overhead base |
| **Total activo** | **~4 GB** | Deja ~12 GB libres |

### Configuraciones Aplicadas

```python
# Todos los agentes usan:
ChatOllama(
    model="llama3.2:3b",   # Modelo ligero
    num_gpu=99,            # Usar todas las capas GPU (MPS)
    num_ctx=2048,          # Contexto reducido
)

# Image Generator usa:
torch_dtype=torch.float16  # Menor uso de memoria
enable_attention_slicing() # Procesamiento por partes
```

### Recomendaciones

1. **Cerrar apps pesadas** antes de generar imágenes
2. **Liberar pipeline de imágenes** después de usar: `generator.unload_pipeline()`
3. **Usar caché de traducciones** para evitar reprocesamiento
4. **Monitorear RAM** con `MemoryMonitor.check_memory()`

---

## 🤝 Contribuir

1. Fork el repositorio
2. Crea una rama (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agrega nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

---

## 📄 Licencia

Este proyecto está bajo la licencia MIT. Ver `LICENSE` para más detalles.

---

## 🙏 Créditos

- [LangChain](https://langchain.com/) - Framework de orquestación
- [Ollama](https://ollama.ai/) - LLMs locales
- [ChromaDB](https://www.trychroma.com/) - Base de datos vectorial
- [MongoDB Atlas](https://www.mongodb.com/atlas) - Base de datos en la nube
- [Hugging Face](https://huggingface.co/) - Modelos de difusión

---

<p align="center">
  Desarrollado con ❤️ para Apple Silicon
</p>
