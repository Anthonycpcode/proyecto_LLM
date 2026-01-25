# 🧪 Tests del Content Generator

<div align="center">

![Pytest](https://img.shields.io/badge/Pytest-9.0+-0A9EDC?style=flat-square&logo=pytest)
![Coverage](https://img.shields.io/badge/Coverage-90%25+-success?style=flat-square)
![Tests](https://img.shields.io/badge/Tests-196_passing-brightgreen?style=flat-square)

**Suite completa de tests para verificar el funcionamiento del sistema**

</div>

---

## 📖 ¿Por qué son importantes los tests?

```
                    SIN TESTS                           CON TESTS
                    
    😰 "¿Funcionará en producción?"         ✅ "Los 196 tests pasan"
    😨 "¿Rompí algo al cambiar X?"          ✅ "El test me avisó del error"
    😱 "¿Cómo se usa esta función?"         ✅ "El test me muestra un ejemplo"
```

| Beneficio | Descripción |
|-----------|-------------|
| **🛡️ Confiabilidad** | Detectan errores antes de llegar a producción |
| **🔄 Refactoring seguro** | Cambia código sin miedo a romper cosas |
| **📚 Documentación viva** | Los tests muestran cómo usar cada componente |
| **🐛 Regresiones** | Evitan que bugs corregidos vuelvan a aparecer |

---

## 📋 Índice

1. [Introducción](#introducción)
2. [Estructura de Tests](#estructura-de-tests)
3. [Cómo Ejecutar Tests](#cómo-ejecutar-tests)
4. [Tests por Módulo](#tests-por-módulo)
5. [Fixtures Disponibles](#fixtures-disponibles)
6. [Markers (Etiquetas)](#markers-etiquetas)
7. [Guardrails Recomendados](#guardrails-recomendados)
8. [Mejores Prácticas](#mejores-prácticas)

---

## Introducción

Esta suite de tests verifica el correcto funcionamiento del Content Generator, un sistema de generación de contenido para redes sociales usando LLMs locales (Ollama).

### 📊 Estadísticas Actuales

| Métrica | Valor |
|---------|-------|
| **Total de tests** | 196 |
| **Tests de API** | 44 |
| **Tests de Agentes** | 44 |
| **Tests de Core** | 40 |
| **Tests de Data** | 30 |
| **Tests de Servicios** | 38 |

### ¿Por qué son importantes estos tests?

| Beneficio | Descripción |
|-----------|-------------|
| **Confiabilidad** | Detectan errores antes de llegar a producción |
| **Refactoring seguro** | Permiten cambiar código con confianza |
| **Documentación viva** | Los tests muestran cómo usar cada componente |
| **Regresiones** | Evitan que bugs corregidos vuelvan a aparecer |

---

## Estructura de Tests

```
tests/
├── conftest.py              # Configuración global y fixtures compartidos
├── README.md                # Esta documentación
│
├── test_api/                # Tests de la API REST (FastAPI)
│   ├── __init__.py
│   ├── conftest.py          # Fixtures específicos de API
│   ├── test_schemas.py      # Schemas Pydantic
│   ├── test_content_router.py   # Endpoints de contenido
│   ├── test_rag_router.py   # Endpoints de RAG
│   └── test_health_router.py    # Endpoints de health
│
├── test_agents/             # Tests de agentes LLM
│   ├── __init__.py
│   ├── test_strategist.py   # ContentStrategist
│   ├── test_writer.py       # ContentWriter
│   ├── test_quality_checker.py  # QualityChecker
│   └── test_translator.py   # Translator
│
├── test_core/               # Tests del núcleo del sistema
│   ├── __init__.py
│   ├── test_config.py       # Settings y configuración
│   ├── test_exceptions.py   # Excepciones personalizadas
│   ├── test_memory.py       # RAG con ChromaDB
│   └── test_orchestrator.py # Pipeline de generación
│
├── test_data/               # Tests de la capa de datos
│   ├── __init__.py
│   ├── test_models.py       # Modelos Pydantic
│   ├── test_repositories.py # Repositorios MongoDB
│   └── test_services.py     # Analytics y Sync
│
└── test_services/           # Tests de servicios
    ├── __init__.py
    └── test_content_service.py  # ContentService
```

---

## Cómo Ejecutar Tests

### Requisitos Previos

```bash
# Instalar dependencias de desarrollo
pip install pytest pytest-asyncio pytest-cov

# O usando requirements.txt
pip install -r requirements.txt
```

### Comandos Básicos

```bash
# Ejecutar TODOS los tests (196 tests)
pytest

# Ejecutar con output detallado
pytest -v

# Ejecutar tests de la API
pytest tests/test_api/ -v

# Ejecutar tests de un módulo específico
pytest tests/test_agents/

# Ejecutar un archivo específico
pytest tests/test_agents/test_strategist.py

# Ejecutar un test específico
pytest tests/test_agents/test_strategist.py::TestContentStrategistCreation::test_create_with_default_model

# Ejecutar tests con cobertura
pytest --cov=src --cov-report=html

# Ejecutar solo tests rápidos (sin LLM real)
pytest -m "not slow"

# Ejecutar solo tests unitarios
pytest -m "unit"
```

### Configuración (pytest.ini)

```ini
[pytest]
asyncio_mode = auto
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
markers =
    slow: tests lentos (LLM real)
    integration: tests de integración
    mongodb: requiere MongoDB
    unit: tests unitarios rápidos
```

---

## Tests por Módulo

### 🌐 test_api/ - API REST

#### test_schemas.py
| Test | Propósito |
|------|-----------|
| `test_schema_validation` | Valida que los schemas cumplen con las reglas |
| `test_required_fields` | Verifica que los campos requeridos están presentes |

#### test_content_router.py
| Test | Propósito |
|------|-----------|
| `test_create_content` | Verifica creación de contenido |
| `test_get_content` | Valida obtención de contenido por ID |
| `test_update_content` | Verifica actualización de contenido |
| `test_delete_content` | Valida eliminación de contenido |

#### test_rag_router.py
| Test | Propósito |
|------|-----------|
| `test_search_content` | Verifica búsqueda en RAG |
| `test_add_to_rag` | Valida adición de contenido a RAG |

#### test_health_router.py
| Test | Propósito |
|------|-----------|
| `test_health_check` | Verifica que el sistema está operativo |

**¿Cuándo son útiles?**
- Al modificar endpoints de la API
- Al agregar nuevas rutas o funcionalidades

### 🤖 test_agents/ - Agentes LLM

#### test_strategist.py
| Test | Propósito |
|------|-----------|
| `test_create_with_default_model` | Verifica inicialización con modelo por defecto |
| `test_create_with_custom_model` | Verifica parámetros personalizados |
| `test_plan_content_returns_dict_structure` | Valida estructura de estrategia |
| `test_strategy_accepts_multiple_hashtags` | Verifica manejo de hashtags |

**¿Cuándo son útiles?**
- Al modificar prompts del strategist
- Al cambiar modelos LLM
- Al agregar nuevas plataformas

#### test_writer.py
| Test | Propósito |
|------|-----------|
| `test_write_post_returns_string` | Verifica que genera texto |
| `test_write_post_uses_examples` | Valida uso de RAG |
| `test_clean_deepseek_output_removes_think_tags` | Limpieza de output DeepSeek |
| `test_get_language_name_*` | Conversión de códigos de idioma |

**¿Cuándo son útiles?**
- Al cambiar el modelo writer
- Al modificar el formato de output
- Al integrar nuevos modelos con formatos especiales

#### test_quality_checker.py
| Test | Propósito |
|------|-----------|
| `test_detect_content_too_long_*` | Límites por plataforma |
| `test_detect_missing_emojis` | Verificación de engagement |
| `test_detect_too_many_hashtags_*` | Límites de hashtags |
| `test_check_quality_returns_report` | Estructura de QualityReport |

**¿Cuándo son útiles?**
- Al agregar nuevas reglas de calidad
- Al modificar límites de plataformas
- Al ajustar criterios de aprobación

#### test_translator.py
| Test | Propósito |
|------|-----------|
| `test_translate_returns_string` | Verifica traducción básica |
| `test_translate_accepts_all_supported_languages` | Soporte multi-idioma |

**¿Cuándo son útiles?**
- Al agregar nuevos idiomas
- Al cambiar modelo de traducción

---

### ⚙️ test_core/ - Núcleo del Sistema

#### test_config.py
| Test | Propósito |
|------|-----------|
| `test_default_values` | Valores por defecto correctos |
| `test_singleton_returns_same_instance` | Patrón singleton funciona |
| `test_has_all_subsettings` | Todas las secciones de config existen |

**¿Cuándo son útiles?**
- Al agregar nuevas configuraciones
- Al modificar valores por defecto
- Al cambiar estructura de settings

#### test_memory.py
| Test | Propósito |
|------|-----------|
| `test_find_similar_returns_list` | Búsqueda RAG funciona |
| `test_add_post_returns_id` | Inserción retorna ID |
| `test_add_batch_returns_ids` | Inserción en batch |

**¿Cuándo son útiles?**
- Al cambiar modelo de embeddings
- Al modificar estructura de ChromaDB
- Al optimizar búsquedas

#### test_orchestrator.py
| Test | Propósito |
|------|-----------|
| `test_generate_returns_dict` | Pipeline retorna resultado |
| `test_generate_calls_strategist` | Llama al agente correcto |
| `test_generate_translates_to_requested_languages` | Traduce correctamente |

**¿Cuándo son útiles?**
- Al modificar el flujo del pipeline
- Al agregar nuevos pasos al proceso
- Al optimizar paralelización

---

### 💾 test_data/ - Capa de Datos

#### test_models.py
| Test | Propósito |
|------|-----------|
| `test_create_with_minimal_fields` | Campos mínimos requeridos |
| `test_default_*` | Valores por defecto |
| `test_all_hook_types_exist` | Enum HookType completo |
| `test_post_with_metrics` | PostMetrics integrado |

**¿Cuándo son útiles?**
- Al agregar campos a modelos
- Al modificar validaciones Pydantic
- Al cambiar tipos de datos

#### test_repositories.py
| Test | Propósito |
|------|-----------|
| `test_has_*_method` | Métodos CRUD existen |
| `test_count_returns_integer` | Operaciones retornan tipos correctos |
| `test_find_by_platform_calls_collection` | Llamadas a MongoDB correctas |

**¿Cuándo son útiles?**
- Al agregar nuevos métodos de consulta
- Al modificar queries MongoDB
- Al optimizar índices

#### test_services.py
| Test | Propósito |
|------|-----------|
| `test_has_*_method` | Servicios tienen métodos requeridos |
| Tests de AnalyticsService | Cálculos estadísticos |
| Tests de SyncService | Sincronización MongoDB ↔ ChromaDB |

**¿Cuándo son útiles?**
- Al agregar nuevas métricas
- Al modificar lógica de sincronización
- Al agregar nuevos reportes

---

## Fixtures Disponibles

Los fixtures están en `conftest.py` y se inyectan automáticamente.

### Datos de Ejemplo

| Fixture | Descripción | Uso |
|---------|-------------|-----|
| `sample_strategy` | Estrategia de contenido | Tests de Writer, QualityChecker |
| `sample_post_content` | Post completo generado | Tests de Translator, QualityChecker |
| `sample_example_post_data` | Datos para ExamplePost | Tests de repositorios |
| `sample_generated_post_data` | Datos para GeneratedPost | Tests de repositorios |
| `sample_quality_report` | Reporte de calidad | Tests de QualityChecker |

### Mocks

| Fixture | Descripción | Uso |
|---------|-------------|-----|
| `mock_settings` | Configuración mock | Evitar leer .env real |
| `mock_llm_response` | Respuesta de LLM | Tests de agentes |
| `mock_mongodb_client` | Cliente MongoDB | Tests sin BD real |
| `mock_mongodb_collection` | Colección con CRUD | Tests de repositorios |
| `mock_chromadb_collection` | Colección ChromaDB | Tests de RAG |
| `mock_sentence_transformer` | Embedder mock | Tests de memoria |

### Factories

| Fixture | Descripción | Uso |
|---------|-------------|-----|
| `create_async_mock` | Crea AsyncMock con return value | Tests async |
| `create_example_post` | Crea ExamplePost personalizado | Tests flexibles |

---

## Markers (Etiquetas)

```python
# Test unitario rápido (default)
@pytest.mark.unit
def test_algo():
    pass

# Test que requiere LLM real (lento)
@pytest.mark.slow
async def test_con_llm_real():
    pass

# Test de integración
@pytest.mark.integration
async def test_pipeline_completo():
    pass

# Test que requiere MongoDB
@pytest.mark.mongodb
async def test_con_mongodb():
    pass
```

### Ejecutar por Marker

```bash
# Solo tests unitarios
pytest -m "unit"

# Excluir tests lentos
pytest -m "not slow"

# Solo integración
pytest -m "integration"

# Combinaciones
pytest -m "unit and not mongodb"
```

---

## Guardrails Recomendados

### ¿Qué son los Guardrails?

Los **guardrails** son mecanismos de seguridad y validación que protegen tu sistema de generar contenido inapropiado, de baja calidad o fuera de especificación.

### Guardrails Recomendados para tu Proyecto

#### 1. **Content Safety Guardrails** ⚠️ ALTAMENTE RECOMENDADO
```python
class ContentSafetyGuard:
    """
    Filtra contenido inapropiado antes de publicar.
    
    Beneficios:
    - Evita contenido ofensivo
    - Protege tu reputación profesional
    - Cumplimiento con políticas de plataformas
    """
    
    BLOCKED_PATTERNS = [
        # Palabras/frases a bloquear
    ]
    
    async def check(self, content: str) -> tuple[bool, list[str]]:
        """Retorna (es_seguro, lista_de_problemas)"""
```

**¿Por qué lo necesitas?**
- Los LLMs pueden generar contenido inesperado
- LinkedIn/Twitter tienen políticas estrictas
- Protege tu marca personal

#### 2. **Quality Score Guardrails** ✅ YA IMPLEMENTADO PARCIALMENTE
Tu `QualityChecker` ya hace esto. Mejoras sugeridas:
- Umbral mínimo configurable
- Rechazo automático bajo score 5
- Mejora automática si score < 7

#### 3. **Platform Compliance Guardrails** ✅ YA IMPLEMENTADO
Tus verificaciones de longitud y hashtags ya cubren esto.

#### 4. **Factual Accuracy Guardrails** 🔶 RECOMENDADO
```python
class FactualGuard:
    """
    Detecta afirmaciones que necesitan verificación.
    
    Beneficios:
    - Evita difundir información falsa
    - Marca estadísticas para revisión
    - Aumenta credibilidad
    """
    
    FACT_PATTERNS = [
        r'\d+%',  # Porcentajes
        r'estudios muestran',
        r'según',
    ]
```

**¿Por qué lo necesitas?**
- LLMs pueden "inventar" estadísticas
- Mejora la credibilidad de tu contenido
- Evita problemas legales

#### 5. **Rate Limiting Guardrails** 🔶 RECOMENDADO
```python
class RateLimitGuard:
    """
    Evita sobrecargar recursos.
    
    Beneficios:
    - Protege tu MacBook M3 de sobrecalentamiento
    - Evita costos excesivos si usas APIs
    - Previene bloqueos de plataformas
    """
    
    MAX_POSTS_PER_HOUR = 10
    MAX_TRANSLATIONS_PER_POST = 4
```

#### 6. **PII (Personal Information) Guardrails** 🔶 OPCIONAL
```python
class PIIGuard:
    """
    Detecta información personal sensible.
    
    Beneficios:
    - Cumplimiento GDPR
    - Protege privacidad
    """
```

### Tabla Resumen de Guardrails

| Guardrail | Prioridad | Estado | Beneficio Principal |
|-----------|-----------|--------|---------------------|
| Content Safety | 🔴 Alta | Por implementar | Protección reputacional |
| Quality Score | 🟡 Media | ✅ Parcial | Calidad consistente |
| Platform Compliance | 🟡 Media | ✅ Implementado | Evita rechazos |
| Factual Accuracy | 🟡 Media | Por implementar | Credibilidad |
| Rate Limiting | 🟢 Baja | Por implementar | Protección recursos |
| PII Detection | 🟢 Baja | Opcional | Cumplimiento legal |

### Implementación Sugerida

Crea un archivo `src/guardrails/` con:
```
guardrails/
├── __init__.py
├── content_safety.py
├── factual_guard.py
└── rate_limiter.py
```

---

## Mejores Prácticas

### 1. Nombrado de Tests
```python
# ✅ Bueno: descriptivo y específico
def test_quality_checker_detects_content_exceeding_linkedin_limit():

# ❌ Malo: genérico
def test_checker():
```

### 2. Estructura AAA (Arrange-Act-Assert)
```python
def test_example():
    # Arrange - preparar datos
    content = "Post de prueba"
    
    # Act - ejecutar acción
    result = process(content)
    
    # Assert - verificar resultado
    assert result.success is True
```

### 3. Un Assert por Test (preferible)
```python
# ✅ Preferible: un aspecto por test
def test_post_has_correct_platform():
    post = create_post()
    assert post.platform == "linkedin"

def test_post_has_spanish_language():
    post = create_post()
    assert post.language == "es"
```

### 4. Usar Fixtures para DRY
```python
# ✅ Bueno: reutilizar fixtures
def test_algo(sample_strategy, mock_llm_response):
    # Usa datos preconfigurados
    pass
```

### 5. Mockear Dependencias Externas
```python
# ✅ Bueno: mockear LLM para tests rápidos
@patch('src.agents.content_writer.ChatOllama')
def test_writer(MockLLM):
    MockLLM.return_value = mock_llm
    # Test sin llamar a Ollama real
```

---

## Cobertura de Tests

Para ver la cobertura:

```bash
# Generar reporte HTML
pytest --cov=src --cov-report=html

# Ver en terminal
pytest --cov=src --cov-report=term-missing
```

### Objetivos de Cobertura

| Módulo | Objetivo | Razón |
|--------|----------|-------|
| `models/` | 90%+ | Validación crítica |
| `agents/` | 70%+ | Lógica de negocio |
| `repositories/` | 80%+ | Integridad de datos |
| `services/` | 75%+ | Lógica de sincronización |
| `core/` | 80%+ | Configuración crítica |

---

## Troubleshooting

### Error: "pytest not found"
```bash
pip install pytest pytest-asyncio
```

### Error: "No se pudo resolver importación pytest"
Es un warning del editor, no afecta la ejecución.

### Tests async fallan
Asegúrate de tener `pytest-asyncio` y `asyncio_mode = auto` en pytest.ini.

### Tests lentos
Usa `-m "not slow"` para excluir tests que usan LLM real.

---

## Contribuir

Al agregar nuevos tests:

1. Seguir la estructura existente
2. Usar fixtures de `conftest.py`
3. Agregar docstring descriptivo
4. Usar markers apropiados
5. Actualizar esta documentación

---

*Última actualización: Enero 2026*
