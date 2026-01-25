# 🛠️ Scripts - Utilidades y Mantenimiento

Este directorio contiene scripts de utilidad para el mantenimiento y configuración del proyecto.

## 📁 Archivos

```
scripts/
├── check_mongodb.py    # Verificar conexión a MongoDB Atlas
└── seed_examples.py    # Poblar base de datos con ejemplos
```

## 🔧 Scripts Disponibles

### `check_mongodb.py` - Verificar Conexión

Verifica que la conexión a MongoDB Atlas esté correctamente configurada.

```bash
python scripts/check_mongodb.py
```

**Output esperado:**
```
╔════════════════════════════════════════════════════════════════╗
║              CONFIGURACIÓN DE MONGODB ATLAS                     ║
╠════════════════════════════════════════════════════════════════╣
║  URI:        mongodb+srv://user:****@cluster.xxxxx.mongodb.net/
║  Database:   content_generator
║  ...
╚════════════════════════════════════════════════════════════════╝

🔄 Probando conexión a MongoDB Atlas...
✅ Conexión exitosa!
   Estado: healthy
   Database: content_generator
```

### `seed_examples.py` - Poblar Base de Datos

Carga posts de ejemplo que sirven como referencia para el sistema RAG.

```bash
# Insertar ejemplos (mantiene datos existentes)
python scripts/seed_examples.py

# Limpiar y reinsertar
python scripts/seed_examples.py --clear

# Solo limpiar (elimina todos los datos)
python scripts/seed_examples.py --clear-only
```

**Ejemplos incluidos:**
- 5 posts de LinkedIn (español e inglés)
- 2 posts de Twitter
- 1 post de Instagram

**Temas cubiertos:**
- Carrera profesional
- Trabajo remoto
- Productividad
- Liderazgo
- Job search

## 📋 Requisitos Previos

1. **Dependencias instaladas:**
   ```bash
   pip install -r requirements.txt
   ```

2. **MongoDB Atlas configurado:**
   - Tener un cluster activo (M0 gratuito funciona)
   - Usuario con permisos de lectura/escritura
   - IP en Network Access
   - URI configurado en `.env`

3. **Archivo `.env` con:**
   ```env
   MONGODB_URI=mongodb+srv://user:pass@cluster.xxxxx.mongodb.net/
   MONGODB_DATABASE=content_generator
   ```

## 🚀 Flujo de Inicio Rápido

```bash
# 1. Verificar conexión
python scripts/check_mongodb.py

# 2. Si la conexión es exitosa, poblar datos
python scripts/seed_examples.py

# 3. Verificar que los datos se cargaron
python scripts/check_mongodb.py
# Debería mostrar "example_posts: 8 documentos"
```

## 🔍 Solución de Problemas

### Error: "DNS query name does not exist"
- El URI de MongoDB Atlas no es correcto
- Verifica el formato: `mongodb+srv://user:pass@cluster.xxxxx.mongodb.net/`
- Copia el URI exacto desde Atlas > Connect > Drivers

### Error: "Authentication failed"
- Usuario o contraseña incorrectos
- Verifica en Atlas > Database Access

### Error: "Connection timed out"
- Tu IP no está en Network Access
- Agrega tu IP o usa `0.0.0.0/0` para desarrollo

### Error: "Module not found"
- Ejecuta `pip install -r requirements.txt`
- Asegúrate de estar en el directorio correcto

## 📝 Agregar Nuevos Scripts

Al crear un nuevo script, sigue esta estructura:

```python
# scripts/my_script.py
"""
Descripción del script.

Uso:
    python scripts/my_script.py [opciones]
"""
import asyncio
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data.mongodb_client import init_mongodb
# ... otros imports ...

async def main():
    # Tu lógica aquí
    pass

if __name__ == "__main__":
    asyncio.run(main())
```
