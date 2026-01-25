# 🤖 Agentes de IA - Content Generator

<div align="center">

![LangChain](https://img.shields.io/badge/LangChain-0.2+-1C3C3C?style=flat-square)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-black?style=flat-square)
![llama3.2](https://img.shields.io/badge/llama3.2-3b-purple?style=flat-square)

**Agentes de IA especializados para generación de contenido**

</div>

---

## 📖 ¿Qué son los Agentes?

Los agentes son **módulos de IA especializados**, cada uno con una tarea específica. Trabajan en equipo (pipeline) para generar contenido de alta calidad.

### 🎯 Analogía: Un Equipo de Marketing

Imagina que tienes un equipo de marketing:

| Rol en Marketing | Agente de IA | Función |
|-----------------|--------------|---------|
| **Director Estratégico** | 🎯 Strategist | Define el ángulo y estructura |
| **Copywriter** | ✍️ Writer | Escribe el contenido |
| **Editor de Calidad** | ✅ Quality Checker | Revisa y puntúa |
| **Traductor** | 🌐 Translator | Adapta a otros idiomas |

---

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                         ORCHESTRATOR                             │
│                    (coordina todo el pipeline)                   │
└─────────────────────────────────────────────────────────────────┘
         │            │           │           │
         ▼            ▼           ▼           ▼
┌─────────────┐ ┌─────────┐ ┌─────────┐ ┌──────────┐
│ 1️⃣          │ │ 2️⃣       │ │ 3️⃣       │ │ 4️⃣        │
│ Strategist │─▶│ Writer  │─▶│ Quality │─▶│Translator│
│             │ │         │ │ Checker │ │          │
└─────────────┘ └─────────┘ └─────────┘ └──────────┘
      │               │           │           │
      └───────────────┴───────────┴───────────┘
                         │
               ┌─────────▼─────────┐
               │   Ollama (Local)  │
               │   llama3.2:3b     │
               │      ~2GB RAM     │
               └───────────────────┘
```

### Flujo de Generación

```
Tema: "5 lecciones de liderazgo"
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 1️⃣ STRATEGIST                                                   │
│    Input:  tema, plataforma, audiencia                          │
│    Output: ángulo, hooks, hashtags, CTA, puntos clave          │
└─────────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 2️⃣ WRITER                                                       │
│    Input:  estrategia + ejemplos del RAG                        │
│    Output: post completo en idioma original                     │
└─────────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3️⃣ QUALITY CHECKER                                              │
│    Input:  contenido generado                                   │
│    Output: score, problemas, sugerencias, conclusiones          │
└─────────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 4️⃣ TRANSLATOR (si hay más idiomas)                              │
│    Input:  contenido + idioma destino                           │
│    Output: contenido traducido manteniendo tono y formato       │
└─────────────────────────────────────────────────────────────────┘
         │
         ▼
    Posts finales en todos los idiomas ✅
```

---

## 📁 Archivos

```
src/agents/
├── __init__.py              # Exports del módulo
├── content_strategist.py    # 🎯 Planifica la estrategia
├── content_writer.py        # ✍️ Escribe el contenido
├── quality_checker.py       # ✅ Evalúa la calidad
├── translator.py            # 🌐 Traduce contenido
├── image_generator.py       # 🖼️ (Experimental) Genera imágenes
├── agente_chat.py          # 💬 Chat interactivo (testing)
├── desarrollo.md           # 📖 Documentación técnica detallada
└── README.md               # 📖 Este archivo
```

---

## 🎯 1. Content Strategist

**Propósito:** Planifica ANTES de escribir. Define el ángulo, hooks y estructura.

### Uso

```python
from src.agents.content_strategist import ContentStrategist

strategist = ContentStrategist()

strategy = await strategist.plan_content(
    topic="Inteligencia Artificial en el trabajo",
    platform="linkedin",          # linkedin, twitter, instagram
    target_audience="profesionales tech",
    additional_context="Enfoque en productividad"
)
```

### Output

```python
ContentStrategy(
    angle="Cómo la IA puede ser tu copiloto, no tu reemplazo",
    hooks=[
        "¿Sabías que el 80% de los profesionales ya usa IA sin saberlo?",
        "Hace 3 meses descubrí algo que cambió mi forma de trabajar...",
        "Opinión impopular: La IA no te va a quitar el trabajo..."
    ],
    hashtags=["#IA", "#Productividad", "#FuturoDelTrabajo"],
    cta="¿Ya estás usando IA en tu día a día? Cuéntame 👇",
    tone="profesional",
    key_points=[
        "IA como herramienta de aumento",
        "Casos de uso prácticos",
        "Cómo empezar sin ser experto"
    ]
)
```

### Características

| Característica | Descripción |
|---------------|-------------|
| Adapta límites | LinkedIn: 3000, Twitter: 280, Instagram: 2200 |
| Múltiples hooks | Para A/B testing |
| Hashtags inteligentes | Específicos por nicho y plataforma |

---

## ✍️ 2. Content Writer

**Propósito:** Escribe el contenido basándose en la estrategia.

### Uso

```python
from src.agents.content_writer import ContentWriter

writer = ContentWriter()

content = await writer.write_post(
    strategy=strategy.dict(),
    language="es",
    examples=[post1, post2]  # Posts exitosos del RAG (opcional)
)
```

### Output

```
El 80% de los profesionales tech ya está usando IA sin darse cuenta 🤖

Y tú, ¿eres parte de ese 80%?

La semana pasada hice un experimento: documenté todas las veces 
que usé IA en mi trabajo...

[contenido desarrollado]

¿Ya estás usando IA en tu día a día? Cuéntame en los comentarios 👇

#IA #Productividad #FuturoDelTrabajo
```

### Características

| Característica | Descripción |
|---------------|-------------|
| Integración RAG | Usa ejemplos exitosos como referencia |
| Respeta el tono | Usa el tono definido en la estrategia |
| Emojis inteligentes | Añade emojis apropiados automáticamente |
| Método extra | `enhance_post()` para mejorar posts existentes |

---

## ✅ 3. Quality Checker

**Propósito:** Evalúa la calidad del contenido y proporciona feedback estructurado.

### Uso

```python
from src.agents.quality_checker import QualityChecker

checker = QualityChecker()

report = await checker.check_quality(
    content="El post generado...",
    platform="linkedin",
    language="es"
)
```

### Output (3 secciones)

```python
QualityReport(
    score=8.5,                      # Puntuación 0-10
    passed=True,                    # ¿Pasa el umbral? (default: 7.0)
    
    # 🔴 PROBLEMAS - Errores que hay que corregir
    issues=[
        "El CTA no es claro",
        "Falta un hook inicial impactante"
    ],
    
    # 🔵 SUGERENCIAS - Mejoras opcionales
    suggestions=[
        "Considera añadir una pregunta al inicio",
        "Los hashtags podrían ser más específicos"
    ],
    
    # 🟢 CONCLUSIONES - Evaluación general
    conclusions=[
        "El contenido está bien estructurado para LinkedIn",
        "El tono es apropiado para la audiencia profesional",
        "Buen potencial de engagement"
    ],
    
    readability_score=8.0,          # Legibilidad
    engagement_potential="high"     # Potencial de engagement
)
```

### Verificaciones

| Tipo | Sin LLM | Con LLM |
|------|---------|---------|
| Longitud | ✅ Mínima y máxima por plataforma | - |
| Hashtags | ✅ Presencia | 🧠 Relevancia |
| CTA | ✅ Presencia | 🧠 Efectividad |
| Claridad | - | 🧠 Análisis completo |
| Gramática | - | 🧠 Errores |
| Engagement | - | 🧠 Potencial |

---

## 🌐 4. Translator

**Propósito:** Traduce manteniendo el tono, formato y elementos especiales.

### Uso

```python
from src.agents.translator import Translator

translator = Translator()

translated = await translator.translate(
    content="El post original en español...",
    source_language="es",
    target_language="en"
)
```

### Características

| Característica | Descripción |
|---------------|-------------|
| Preserva formato | Saltos de línea, estructura |
| Mantiene emojis | En la posición correcta |
| Adapta hashtags | Traduce o mantiene según relevancia |
| Mantiene tono | Profesional, casual, etc. |

### Idiomas Soportados

| Código | Idioma |
|--------|--------|
| `es` | 🇪🇸 Español |
| `en` | 🇺🇸 English |
| `it` | 🇮🇹 Italiano |
| `fr` | 🇫🇷 Français |
| `pt` | 🇵🇹 Português |
| `de` | 🇩🇪 Deutsch |

---

## ⚙️ Configuración de los Modelos

Cada agente usa su propio modelo configurable via `.env`:

```env
# Modelos por agente (puedes usar diferentes modelos)
LLM_STRATEGIST_MODEL=llama3.2:3b
LLM_WRITER_MODEL=llama3.2:3b
LLM_QUALITY_MODEL=llama3.2:3b
LLM_TRANSLATOR_MODEL=llama3.2:3b

# Configuración de Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_TIMEOUT=120
```

### Parámetros de Generación

| Agente | Temperature | Contexto | Razón |
|--------|-------------|----------|-------|
| Strategist | 0.7 | 2048 | Creatividad moderada |
| Writer | 0.8 | 4096 | Más creatividad, espacio para ejemplos |
| Quality | 0.3 | 2048 | Consistencia en evaluaciones |
| Translator | 0.3 | 2048 | Precisión en traducciones |

---

## 💾 Optimización de Memoria (M3/16GB)

Los agentes están optimizados para correr en **Apple Silicon con 16GB RAM**:

| Optimización | Descripción |
|-------------|-------------|
| **llama3.2:3b** | Modelo ligero (~2GB) |
| **Secuencial** | Un agente a la vez |
| **Context limitado** | 2048-4096 tokens |
| **No streaming** | Menos overhead |

### Uso de Memoria Típico

```
Ollama (llama3.2:3b): ~2.5GB
Python + Agentes:     ~1.0GB
ChromaDB:             ~0.5GB
MongoDB (cliente):    ~0.2GB
──────────────────────────────
Total:                ~4.2GB
```

---

## 🧪 Tests

```bash
# Todos los tests de agentes
pytest tests/test_agents/ -v

# Un agente específico
pytest tests/test_agents/test_quality_checker.py -v

# Con coverage
pytest tests/test_agents/ --cov=src/agents
```

---

## 📖 Documentación Adicional

Para documentación técnica más detallada, consulta:
- 📄 [desarrollo.md](./desarrollo.md) - Especificaciones técnicas completas
- 🧪 [tests/README.md](../../tests/README.md) - Documentación de tests
