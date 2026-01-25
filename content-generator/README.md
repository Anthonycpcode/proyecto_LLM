# 🚀 Content Generator

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green?style=for-the-badge&logo=fastapi)
![React](https://img.shields.io/badge/React-18+-61DAFB?style=for-the-badge&logo=react)
![Ollama](https://img.shields.io/badge/Ollama-LLM_Local-black?style=for-the-badge)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-green?style=for-the-badge&logo=mongodb)

**Generador de contenido inteligente para redes sociales con IA local**

[Demo](#-demo) • [Instalación](#-instalación) • [Documentación](#-documentación) • [Contribuir](#-contribuir)

</div>

---

## 📖 ¿Qué es Content Generator?

**Content Generator** es una aplicación que utiliza **Inteligencia Artificial local** para crear contenido optimizado para redes sociales. A diferencia de otras herramientas que dependen de APIs externas costosas (OpenAI, Claude), esta solución corre **100% en tu máquina** usando [Ollama](https://ollama.ai).

### 🎯 Problema que resuelve

| Sin Content Generator | Con Content Generator |
|----------------------|----------------------|
| ⏰ Horas escribiendo posts | ⚡ Posts en segundos |
| 💸 $20+/mes en APIs de IA | 🆓 Gratis (IA local) |
| 🌐 Un idioma a la vez | 🗣️ 6 idiomas simultáneos |
| 📱 Una plataforma | 📱 LinkedIn, Twitter, Instagram |
| ❓ Calidad variable | ✅ Análisis de calidad automático |

---

## ✨ Características

### 🤖 Agentes de IA Especializados

```
┌─────────────────────────────────────────────────────────────────┐
│                    PIPELINE DE GENERACIÓN                        │
└─────────────────────────────────────────────────────────────────┘

   📝 Tema                                              📱 Posts
     │                                                     ▲
     ▼                                                     │
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐  │
│ 🎯      │    │ ✍️      │    │ 🌐      │    │ ✅      │  │
│Strategist│───▶│ Writer  │───▶│Translator│───▶│ Quality │──┘
│         │    │         │    │         │    │ Checker │
└─────────┘    └─────────┘    └─────────┘    └─────────┘
     │              │              │              │
     └──────────────┴──────────────┴──────────────┘
                         │
                         ▼
                   ┌─────────┐
                   │ 🧠 LLM  │
                   │ (Ollama)│
                   └─────────┘
```

| Agente | Función | Modelo |
|--------|---------|--------|
| **🎯 Strategist** | Define ángulo, hooks, tono y CTA | llama3.2:3b |
| **✍️ Writer** | Escribe el contenido optimizado | llama3.2:3b |
| **🌐 Translator** | Traduce manteniendo el tono | llama3.2:3b |
| **✅ Quality Checker** | Analiza y puntúa el contenido | llama3.2:3b |

### 🧠 Sistema RAG (Retrieval-Augmented Generation)

El sistema **aprende de ejemplos exitosos** para mejorar las generaciones:

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Posts       │     │   ChromaDB   │     │   Búsqueda   │
│  Exitosos    │────▶│   (Vectores) │────▶│  Semántica   │
└──────────────┘     └──────────────┘     └──────────────┘
                                                │
                                                ▼
                                         ┌──────────────┐
                                         │  Ejemplos    │
                                         │  Relevantes  │
                                         └──────────────┘
```

### 📱 Multi-Plataforma

| Plataforma | Límite | Optimizaciones |
|------------|--------|----------------|
| **LinkedIn** | 3,000 chars | Tono profesional, hashtags moderados |
| **Twitter/X** | 280 chars | Conciso, impactante, hilos |
| **Instagram** | 2,200 chars | Visual, emojis, storytelling |

### 🌐 Multi-Idioma

Genera y traduce automáticamente a **6 idiomas**:

🇪🇸 Español • 🇺🇸 English • 🇮🇹 Italiano • 🇫🇷 Français • 🇵🇹 Português • 🇩🇪 Deutsch

### 🎨 Frontend Moderno

- ⚡ **React 18** + TypeScript
- 🎨 **Tailwind CSS** + shadcn/ui
- 🌙 **Tema oscuro/claro**
- 📱 **Preview en tiempo real** (LinkedIn, Twitter, Instagram)
- 📤 **Exportar a imagen** (PNG/JPG)

---

## 🏗️ Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              FRONTEND                                    │
│                         React + TypeScript                               │
│                         (Puerto 5173)                                    │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ HTTP/REST
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                              BACKEND                                     │
│                         FastAPI + Python                                 │
│                         (Puerto 8000)                                    │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │   Routers   │  │   Schemas   │  │Dependencies │  │  Middleware │    │
│  │  (Endpoints)│  │  (Pydantic) │  │(Inyección)  │  │   (CORS)    │    │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘    │
│                                                                          │
├─────────────────────────────────────────────────────────────────────────┤
│                           SERVICIOS                                      │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │                      ContentService                              │   │
│  │  (Orquesta todo el pipeline de generación)                       │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                          │
├─────────────────────────────────────────────────────────────────────────┤
│                            AGENTES                                       │
│                                                                          │
│  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌───────────┐              │
│  │Strategist │ │  Writer   │ │Translator │ │  Quality  │              │
│  └───────────┘ └───────────┘ └───────────┘ └───────────┘              │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
         │                    │                         │
         ▼                    ▼                         ▼
┌─────────────────┐  ┌─────────────────┐     ┌─────────────────┐
│     Ollama      │  │    ChromaDB     │     │  MongoDB Atlas  │
│   (LLM Local)   │  │  (Vector DB)    │     │   (Histórico)   │
│                 │  │                 │     │                 │
│  llama3.2:3b    │  │ Sentence        │     │ Posts generados │
│  deepseek-r1    │  │ Transformers    │     │ Analytics       │
└─────────────────┘  └─────────────────┘     └─────────────────┘
```

---

## 🛠️ Stack Tecnológico

### Backend

| Tecnología | Versión | Uso |
|------------|---------|-----|
| **Python** | 3.11+ | Lenguaje principal |
| **FastAPI** | 0.100+ | Framework API REST |
| **Pydantic** | 2.0+ | Validación de datos |
| **LangChain** | 0.1+ | Orquestación LLM |
| **Ollama** | Latest | LLM local |
| **ChromaDB** | 0.4+ | Base de datos vectorial |
| **MongoDB** | 6.0+ | Base de datos documental |

### Frontend

| Tecnología | Versión | Uso |
|------------|---------|-----|
| **React** | 18+ | UI Framework |
| **TypeScript** | 5.0+ | Tipado estático |
| **Vite** | 5.0+ | Build tool |
| **Tailwind CSS** | 3.0+ | Estilos |
| **shadcn/ui** | Latest | Componentes UI |
| **html-to-image** | 1.11+ | Exportar previews |

### Infraestructura

| Tecnología | Uso |
|------------|-----|
| **Docker** | Containerización (opcional) |
| **MongoDB Atlas** | Base de datos en la nube |
| **Ollama** | Servidor LLM local |

---

## 📦 Instalación

### Prerrequisitos

```bash
# macOS
brew install python@3.11 node ollama

# Descargar modelo LLM (2GB)
ollama pull llama3.2:3b
```

### 1️⃣ Clonar repositorio

```bash
git clone https://github.com/tu-usuario/content-generator.git
cd content-generator
```

### 2️⃣ Backend

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus configuraciones (MongoDB URI, etc.)
```

### 3️⃣ Frontend

```bash
cd frontend
npm install
```

### 4️⃣ Iniciar servicios

```bash
# Terminal 1: Ollama
ollama serve

# Terminal 2: Backend
source venv/bin/activate
uvicorn api.main:app --reload --port 8000

# Terminal 3: Frontend
cd frontend
npm run dev
```

### 5️⃣ Acceder

- 🖥️ **Frontend**: http://localhost:5173
- 📡 **API Docs**: http://localhost:8000/docs
- ❤️ **Health Check**: http://localhost:8000/api/v1/health

---

## 🎮 Uso

### Desde el Frontend

1. Abre http://localhost:5173
2. Escribe tu tema (ej: "5 lecciones de liderazgo")
3. Selecciona plataforma(s) e idioma(s)
4. Haz clic en "Generar"
5. Revisa el análisis de calidad
6. Exporta como imagen si lo deseas

### Desde la API

```bash
# Generar contenido
curl -X POST http://localhost:8000/api/v1/content/generate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Cómo la IA está cambiando el marketing",
    "platform": "linkedin",
    "languages": ["es", "en"],
    "audience": "marketers",
    "check_quality": true
  }'
```

### Respuesta ejemplo

```json
{
  "posts": {
    "es": "🚀 La IA está revolucionando el marketing...",
    "en": "🚀 AI is revolutionizing marketing..."
  },
  "quality": {
    "score": 8.5,
    "passed": true,
    "issues": [],
    "suggestions": ["Añadir estadísticas"],
    "conclusions": ["Contenido de alta calidad"]
  },
  "generation_time_ms": 12500
}
```

---

## 🧪 Tests

El proyecto incluye **196 tests** organizados por componente:

```bash
# Ejecutar todos los tests
pytest

# Por categoría
pytest tests/test_agents/     # Tests de agentes (49)
pytest tests/test_api/        # Tests de API (44)
pytest tests/test_core/       # Tests del core (43)
pytest tests/test_data/       # Tests de datos (48)
pytest tests/test_services/   # Tests de servicios (12)

# Con cobertura
pytest --cov=src --cov=api --cov-report=html
open htmlcov/index.html
```

---

## 📁 Estructura del Proyecto

```
content-generator/
│
├── 📁 api/                      # API REST (FastAPI)
│   ├── main.py                  # Punto de entrada
│   └── v1/                      # Versión 1 de la API
│       ├── routers/             # Endpoints
│       ├── schemas.py           # Modelos request/response
│       └── dependencies.py      # Inyección de dependencias
│
├── 📁 src/                      # Código fuente principal
│   ├── agents/                  # Agentes de IA
│   │   ├── content_strategist.py
│   │   ├── content_writer.py
│   │   ├── translator.py
│   │   └── quality_checker.py
│   ├── core/                    # Utilidades core
│   │   ├── config.py            # Configuración
│   │   ├── exceptions.py        # Excepciones
│   │   └── memory.py            # Sistema RAG
│   ├── data/                    # Capa de datos
│   │   ├── models/              # Modelos Pydantic
│   │   ├── repositories/        # Repositorios MongoDB
│   │   └── services/            # Servicios de datos
│   └── services/                # Lógica de negocio
│       └── content_service.py   # Servicio principal
│
├── 📁 frontend/                 # Aplicación React
│   ├── src/
│   │   ├── components/          # Componentes UI
│   │   ├── api/                 # Cliente API
│   │   ├── hooks/               # Custom hooks
│   │   └── pages/               # Páginas
│   └── package.json
│
├── 📁 tests/                    # Suite de tests (196)
│   ├── test_agents/
│   ├── test_api/
│   ├── test_core/
│   ├── test_data/
│   └── test_services/
│
├── 📁 data/                     # Datos locales
│   ├── chroma_db/               # Base vectorial
│   └── cache/                   # Caché de traducciones
│
├── 📁 scripts/                  # Scripts útiles
│   ├── seed_examples.py         # Poblar ejemplos RAG
│   └── check_mongodb.py         # Verificar conexión
│
├── .env.example                 # Variables de entorno ejemplo
├── requirements.txt             # Dependencias Python
└── pytest.ini                   # Configuración tests
```

---

## 📚 Documentación Adicional

| Documento | Descripción |
|-----------|-------------|
| [📡 API Reference](api/README.md) | Endpoints, schemas, ejemplos |
| [🤖 Agentes](src/agents/README.md) | Documentación de agentes IA |
| [💾 Data Layer](src/data/README.md) | Modelos, repositorios, MongoDB |
| [🧪 Tests](tests/README.md) | Guía de testing |
| [🎨 Frontend](frontend/README.md) | Componentes React |

---

## 🗺️ Roadmap

- [x] ✅ **Fase 1**: Backend core (agentes, RAG, MongoDB)
- [x] ✅ **Fase 2**: API REST (FastAPI)
- [x] ✅ **Fase 3**: Frontend (React + TypeScript)
- [x] ✅ **Fase 4**: Análisis de calidad con 3 secciones
- [x] ✅ **Fase 5**: Preview de plataformas + Exportar imagen
- [ ] 🔄 **Fase 6**: Guardrails (validación avanzada)
- [ ] 📅 **Fase 7**: Programación de posts
- [ ] 📊 **Fase 8**: Dashboard de analytics

---

## 🤝 Contribuir

1. Fork el repositorio
2. Crea una rama (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -m 'feat: nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

---

## 📄 Licencia

MIT License - ver [LICENSE](LICENSE) para más detalles.

---

<div align="center">

**Hecho con ❤️ usando IA local**

⭐ Si te gusta el proyecto, ¡dale una estrella!

</div>
