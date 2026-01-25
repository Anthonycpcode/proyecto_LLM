# 🤖 Agentes del Content Generator

> Documentación técnica de los agentes de IA implementados en el sistema.

## 📋 Índice

1. [Arquitectura General](#arquitectura-general)
2. [Content Strategist](#1-content-strategist)
3. [Content Writer](#2-content-writer)
4. [Quality Checker](#3-quality-checker)
5. [Translator](#4-translator)
6. [Image Generator](#5-image-generator)
7. [Agente Chat (Testing)](#6-agente-chat)
8. [Optimizaciones M3](#optimizaciones-para-m3-16gb)

---

## Arquitectura General

Los agentes están diseñados siguiendo el patrón **Agent-as-a-Service**, donde cada uno tiene una responsabilidad específica y se comunican a través del **Orchestrator**.

```
┌─────────────────────────────────────────────────────────────────┐
│                         ORCHESTRATOR                             │
│                    (src/core/orchestrator.py)                    │
└─────────────────────────────────────────────────────────────────┘
         │            │           │           │           │
         ▼            ▼           ▼           ▼           ▼
┌─────────────┐ ┌─────────┐ ┌─────────┐ ┌──────────┐ ┌─────────┐
│  Strategist │ │  Writer │ │ Quality │ │Translator│ │  Image  │
│             │ │         │ │ Checker │ │          │ │Generator│
└─────────────┘ └─────────┘ └─────────┘ └──────────┘ └─────────┘
      │               │           │           │           │
      └───────────────┴───────────┴───────────┴───────────┘
                              │
                    ┌─────────▼─────────┐
                    │   LangChain +     │
                    │   Ollama (Local)  │
                    │   llama3.2:3b     │
                    └───────────────────┘
```

---

## 1. Content Strategist

📁 **Archivo:** `content_strategist.py`

### Propósito
Planifica la **estrategia de contenido** antes de la escritura. Analiza el tema, audiencia y plataforma para generar una estructura coherente.

### Modelo Usado
- **llama3.2:3b** (2GB RAM)
- Temperature: 0.7 (creatividad moderada)
- Context: 2048 tokens

### Entrada
```python
await strategist.plan_content(
    topic="Inteligencia Artificial en el trabajo",
    platform="linkedin",
    target_audience="profesionales tech",
    additional_context="Enfoque en productividad"
)
```

### Salida (ContentStrategy)
```json
{
    "angle": "Cómo la IA puede ser tu copiloto, no tu reemplazo",
    "hooks": [
        "¿Sabías que el 80% de los profesionales...",
        "Hace 3 meses descubrí algo que cambió mi forma de trabajar...",
        "Opinión impopular: La IA no te va a quitar el trabajo..."
    ],
    "hashtags": ["#IA", "#Productividad", "#FuturoDelTrabajo", "#Tech", "#Innovación"],
    "cta": "¿Ya estás usando IA en tu día a día? Cuéntame en los comentarios",
    "tone": "profesional",
    "key_points": [
        "La IA como herramienta de aumento, no reemplazo",
        "Casos de uso prácticos en el trabajo diario",
        "Cómo empezar sin ser experto técnico"
    ]
}
```

### Características Clave
- ✅ Adapta límites de caracteres según plataforma (LinkedIn: 3000, Twitter: 280, Instagram: 2200)
- ✅ Genera múltiples hooks para A/B testing
- ✅ Parser JSON estructurado con Pydantic
- ✅ Soporte para contexto adicional (datos de RAG)

---

## 2. Content Writer

📁 **Archivo:** `content_writer.py`

### Propósito
**Escribe el contenido final** del post basándose en la estrategia generada por el Strategist. Puede usar ejemplos de posts exitosos (RAG) como referencia.

### Modelo Usado
- **llama3.2:3b** (2GB RAM)
- Temperature: 0.8 (más creatividad para escritura)
- Context: 4096 tokens (más espacio para ejemplos)

### Entrada
```python
await writer.write_post(
    strategy=strategy_dict,
    language="es",
    examples=[post1, post2, post3]  # Posts de ejemplo de MongoDB/ChromaDB
)
```

### Salida
```
El 80% de los profesionales tech ya está usando IA sin darse cuenta 🤖

Y tú, ¿eres parte de ese 80%?

La semana pasada hice un experimento: documenté todas las veces que usé IA en mi trabajo...

[contenido desarrollado con los key_points]

¿Ya estás usando IA en tu día a día? Cuéntame en los comentarios 👇

#IA #Productividad #FuturoDelTrabajo #Tech #Innovación
```

### Características Clave
- ✅ Integración con sistema RAG (usa ejemplos exitosos)
- ✅ Respeta el tono definido en la estrategia
- ✅ Incluye emojis apropiados automáticamente
- ✅ Método adicional `enhance_post()` para mejorar posts existentes

---

## 3. Quality Checker

📁 **Archivo:** `quality_checker.py`

### Propósito
**Evalúa la calidad** del contenido generado y proporciona una puntuación con sugerencias de mejora. Actúa como "editor" antes de publicar.

### Modelo Usado
- **llama3.2:3b** (2GB RAM)
- Temperature: 0.3 (consistencia en evaluaciones)
- Context: 2048 tokens

### Entrada
```python
report = await checker.check_quality(
    content="El post generado...",
    platform="linkedin",
    language="es"
)
```

### Salida (QualityReport)
```python
QualityReport(
    score=8.5,                    # Puntuación 0-10
    passed=True,                  # ¿Pasa el umbral mínimo? (default: 7.0)
    issues=[                      # Problemas detectados
        "El CTA podría ser más específico"
    ],
    suggestions=[                 # Sugerencias de mejora
        "Considera añadir una pregunta directa al inicio",
        "Los hashtags podrían ser más específicos del nicho"
    ],
    readability_score=8.0,        # Legibilidad
    engagement_potential="high"   # Potencial de engagement
)
```

### Verificaciones Realizadas

#### Verificaciones Básicas (sin LLM)
| Check | LinkedIn | Twitter | Instagram |
|-------|----------|---------|-----------|
| Longitud mínima | 100 chars | 50 chars | 100 chars |
| Longitud máxima | 3000 chars | 280 chars | 2200 chars |
| Tiene hashtags | ✅ | ✅ | ✅ |
| Tiene CTA | ✅ | - | ✅ |

#### Análisis con LLM
- Claridad del mensaje
- Efectividad del hook inicial
- Fuerza del call-to-action
- Errores gramaticales
- Potencial de engagement

---

## 4. Translator

📁 **Archivo:** `translator.py`

### Propósito
**Traduce contenido** manteniendo el tono, formato y elementos especiales (emojis, hashtags, saltos de línea).

### Modelo Usado
- **llama3.2:3b** (2GB RAM)
- Temperature: 0.3 (consistencia en traducciones)
- Context: 2048 tokens

### Idiomas Soportados
| Código | Idioma |
|--------|--------|
| `es` | Español |
| `en` | Inglés |
| `it` | Italiano |
| `fr` | Francés |
| `de` | Alemán |
| `pt` | Portugués |

### Entrada
```python
translated = await translator.translate(
    text="Post en español con #hashtags y emojis 🚀",
    target_lang="en",
    source_lang="es",
    preserve_format=True
)
```

### Salida
```
Post in English with #hashtags and emojis 🚀
```

### Características Clave
- ✅ **Caché de disco**: Evita traducciones repetidas (TTL: 7 días)
- ✅ **Preserva formato**: Emojis, hashtags, saltos de línea
- ✅ **Batch processing**: Traducir a múltiples idiomas en paralelo
- ✅ **Adaptación idiomática**: Adapta expresiones al idioma destino

### Traducción en Lote
```python
translations = await translator.batch_translate(
    text="Contenido original",
    target_langs=["en", "it", "fr"],
    source_lang="es"
)
# Resultado: {"en": "...", "it": "...", "fr": "..."}
```

---

## 5. Image Generator

📁 **Archivo:** `image_generator.py`

### Propósito
**Genera imágenes** para acompañar los posts usando Stable Diffusion, optimizado para el chip M3 con aceleración MPS.

### Modelos Usados
- **Stable Diffusion 1.5** (imagen) - `runwayml/stable-diffusion-v1-5`
- **llama3.2:3b** (generación de prompts)

### Configuración
- Device: MPS (Metal Performance Shaders)
- Dtype: float16 (menor uso de memoria)
- Attention slicing: Habilitado
- Dimensiones default: 512x512

### Flujo de Trabajo
```
Contenido del Post → LLM genera prompt → Stable Diffusion → Imagen final
```

### Entrada
```python
image = await generator.generate_image(
    content="Post sobre productividad y trabajo remoto",
    style="professional",
    dimensions=(512, 512)
)
```

### Salida (GeneratedImage)
```python
GeneratedImage(
    path="./data/generated_images/img_20240115_143022.png",
    prompt_used="Professional workspace with laptop, coffee cup, natural lighting...",
    negative_prompt="blurry, low quality, distorted...",
    dimensions=(512, 512),
    seed=42
)
```

### Estilos Disponibles
| Estilo | Descripción |
|--------|-------------|
| `professional` | Imágenes corporativas, limpias |
| `creative` | Artísticas, coloridas |
| `minimalist` | Simples, fondos claros |
| `tech` | Tecnológicas, futuristas |

### ⚠️ Consideraciones de Memoria
```python
# Liberar memoria después de generar
generator.unload_pipeline()
```

---

## 6. Agente Chat

📁 **Archivo:** `agente_chat.py`

### Propósito
Script simple de **testing** para verificar la conexión con Ollama y los modelos instalados.

### Uso
```bash
python -m src.agents.agente_chat
```

### Salida Esperada
```
Iniciando chat con DeepSeek-R1...

Respuesta del modelo:
Hello! How can I help you today?
```

---

## Optimizaciones para M3 16GB

Todos los agentes están optimizados para funcionar en MacBook Air M3 con 16GB de RAM:

### 🔧 Configuraciones Clave

```python
# Todos los agentes usan estas optimizaciones
ChatOllama(
    model="llama3.2:3b",      # Modelo ligero (2GB)
    num_gpu=99,               # Usar todas las capas GPU (MPS)
    num_ctx=2048,             # Contexto reducido para menor RAM
)
```

### 📊 Uso de Memoria por Agente

| Agente | Modelo | RAM Estimada | GPU (MPS) |
|--------|--------|--------------|-----------|
| Strategist | llama3.2:3b | ~2.5 GB | ✅ |
| Writer | llama3.2:3b | ~3 GB | ✅ |
| Quality Checker | llama3.2:3b | ~2.5 GB | ✅ |
| Translator | llama3.2:3b | ~2.5 GB | ✅ |
| Image Generator | SD 1.5 + llama | ~5 GB | ✅ |

### 💡 Recomendaciones

1. **No ejecutar múltiples agentes pesados simultáneamente**
2. **Liberar el pipeline de imágenes después de usar** (`unload_pipeline()`)
3. **Usar caché de traducciones** para evitar procesamientos repetidos
4. **Monitorear RAM** con `src/utils/memory_monitor.py`

---

## 🔄 Flujo Completo de Generación

```
1. Usuario ingresa tema
         │
         ▼
2. ContentStrategist.plan_content()
   → Genera estrategia (angle, hooks, hashtags, CTA)
         │
         ▼
3. RAG busca ejemplos similares en ChromaDB
         │
         ▼
4. ContentWriter.write_post()
   → Escribe post usando estrategia + ejemplos
         │
         ▼
5. QualityChecker.check_quality()
   → Si score < 7: volver al paso 4 con sugerencias
         │
         ▼
6. Translator.batch_translate()
   → Genera versiones en múltiples idiomas
         │
         ▼
7. ImageGenerator.generate_image() [opcional]
   → Crea imagen para el post
         │
         ▼
8. Guardar en MongoDB (GeneratedRepository)
   → Post listo para publicar
```

---

## 📁 Estructura de Archivos

```
src/agents/
├── __init__.py              # Exports del módulo
├── desarrollo.md            # Esta documentación
├── agente_chat.py           # Testing de conexión
├── content_strategist.py    # Planificación estratégica
├── content_writer.py        # Escritura de contenido
├── quality_checker.py       # Validación de calidad
├── translator.py            # Traducción multiidioma
└── image_generator.py       # Generación de imágenes
```