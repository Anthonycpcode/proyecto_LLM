# 🎨 Content Generator Frontend

<div align="center">

![React](https://img.shields.io/badge/React-18+-61DAFB?style=flat-square&logo=react)
![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-3178C6?style=flat-square&logo=typescript)
![Vite](https://img.shields.io/badge/Vite-5.0+-646CFF?style=flat-square&logo=vite)
![TailwindCSS](https://img.shields.io/badge/Tailwind-3.4+-06B6D4?style=flat-square&logo=tailwindcss)

**Interfaz moderna para el generador de contenido con IA**

</div>

---

## 📖 ¿Qué es este Frontend?

Es la **interfaz de usuario** del Content Generator. Permite generar contenido para redes sociales de forma visual e intuitiva.

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ 📝 Formulario │  │ 📱 Preview   │  │ 📊 Análisis Calidad │  │
│  │              │  │   LinkedIn   │  │                      │  │
│  │ - Tema      │  │   Twitter    │  │  Score: 8.5/10       │  │
│  │ - Plataforma │  │   Instagram  │  │  ✅ Problemas        │  │
│  │ - Idiomas   │  │              │  │  💡 Sugerencias      │  │
│  │ - Audiencia │  │  + Imágenes  │  │  📌 Conclusiones     │  │
│  │              │  │  + Export   │  │                      │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │   Backend API   │
                    │   (FastAPI)     │
                    └─────────────────┘
```

### ✨ Características Principales

| Característica | Descripción |
|---------------|-------------|
| **🎨 Tema claro/oscuro** | Adaptativo al sistema o manual |
| **📱 Multi-plataforma** | Previews de LinkedIn, Twitter, Instagram |
| **🖼️ Selector de imágenes** | Stock, gradientes o upload custom |
| **📤 Exportar a imagen** | PNG o JPG del post |
| **📊 Análisis de calidad** | 3 secciones: Problemas, Sugerencias, Conclusiones |
| **🌐 Multi-idioma** | Genera en 6 idiomas simultáneamente |

---

## 🚀 Quick Start

### 1. Instalar dependencias

```bash
cd frontend
npm install
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
# Edita .env si es necesario
```

### 3. Iniciar en modo desarrollo

```bash
npm run dev
```

### 4. Abrir en el navegador

```
http://localhost:5173
```

> ⚠️ Asegúrate de que el **backend** esté corriendo en `http://localhost:8000`

---

## 📁 Estructura del Proyecto

```
frontend/
├── public/                  # Assets estáticos
│
├── src/
│   ├── api/                 # 🔌 Clientes API
│   │   ├── client.ts        #    Axios configurado
│   │   ├── content.ts       #    Endpoints de contenido
│   │   ├── health.ts        #    Health checks
│   │   ├── rag.ts          #    Sistema RAG
│   │   └── types.ts        #    Tipos TypeScript
│   │
│   ├── components/          # 🧩 Componentes React
│   │   ├── ui/             #    Componentes base (shadcn/ui)
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   ├── progress.tsx
│   │   │   └── skeleton.tsx
│   │   │
│   │   ├── ContentForm.tsx      # 📝 Formulario principal
│   │   ├── PlatformSelector.tsx # 📱 Selector de plataforma
│   │   ├── LanguageSelector.tsx # 🌐 Selector de idiomas
│   │   ├── PlatformPreview.tsx  # 👁️ Preview del post
│   │   ├── ImageSelector.tsx    # 🖼️ Selector de imágenes
│   │   ├── PostPreview.tsx      # 📄 Vista previa del contenido
│   │   ├── QualityBadge.tsx     # 📊 Análisis de calidad
│   │   ├── Header.tsx           # 🔝 Header con logo
│   │   └── ThemeToggle.tsx      # 🌓 Toggle de tema
│   │
│   ├── hooks/               # 🪝 Custom Hooks
│   │   └── useTheme.ts     #    Hook para tema claro/oscuro
│   │
│   ├── App.tsx             # 🏠 Componente raíz
│   ├── main.tsx            # 🚀 Entry point
│   └── index.css           # 🎨 Estilos globales + Tailwind
│
├── index.html              # HTML base
├── vite.config.ts          # Configuración de Vite
├── tailwind.config.js      # Configuración de Tailwind
├── tsconfig.json           # Configuración de TypeScript
└── package.json            # Dependencias
```

---

## 🧩 Componentes Principales

### 📝 ContentForm

El formulario donde el usuario ingresa el tema y configura la generación.

```tsx
<ContentForm 
  onGenerate={(data) => handleGenerate(data)}
  isLoading={isGenerating}
/>
```

**Inputs:**
- Tema del post
- Audiencia objetivo
- Plataforma (LinkedIn, Twitter, Instagram)
- Idiomas (selección múltiple)

### 📱 PlatformPreview

Muestra cómo se verá el post en cada red social.

```tsx
<PlatformPreview
  platform="linkedin"
  content={generatedContent}
  selectedImage={imageUrl}
  onExport={handleExport}
/>
```

**Características:**
- Mockup realista de LinkedIn, Twitter, Instagram
- Soporte para tema claro/oscuro
- Exportar a PNG/JPG

### 🖼️ ImageSelector

Permite seleccionar una imagen para el post.

```tsx
<ImageSelector
  selectedImage={image}
  onImageSelect={setImage}
/>
```

**Opciones:**
- Stock images predefinidas
- Gradientes de colores
- Upload de imagen custom

### 📊 QualityBadge

Muestra el análisis de calidad del contenido generado.

```tsx
<QualityBadge
  score={8.5}
  issues={["CTA poco claro"]}
  suggestions={["Añadir pregunta al inicio"]}
  conclusions={["Buen potencial de engagement"]}
/>
```

**3 Secciones:**
- 🔴 **Problemas** - Errores a corregir
- 🔵 **Sugerencias** - Mejoras opcionales
- 🟢 **Conclusiones** - Evaluación general

---

## 🎨 Sistema de Temas

El frontend soporta **tema claro y oscuro** que se adapta automáticamente.

### Cómo funciona

```tsx
// En el HTML raíz
<html class="light">  // o "dark"

// En los componentes, usa clases Tailwind
<div className="bg-white dark:bg-gray-900">
  <p className="text-gray-900 dark:text-gray-100">
    Texto adaptativo
  </p>
</div>
```

### Toggle manual

El componente `ThemeToggle` permite cambiar manualmente:

```tsx
<ThemeToggle />  // 🌓 Botón en el header
```

---

## 🔌 Conexión con el Backend

### Cliente API

Usa Axios configurado con base URL y manejo de errores.

```typescript
// src/api/client.ts
const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 60000, // 60s para generación
});
```

### Ejemplo de uso

```typescript
import contentApi from './api/content';

// Generar contenido
const result = await contentApi.generate({
  topic: "5 tips de productividad",
  platform: "linkedin",
  languages: ["es", "en"],
  audience: "developers"
});

console.log(result.posts.es);  // Contenido en español
console.log(result.quality.score);  // 8.5
```

---

## 🛠️ Scripts Disponibles

| Comando | Descripción |
|---------|-------------|
| `npm run dev` | 🚀 Inicia servidor de desarrollo con HMR |
| `npm run build` | 📦 Compila para producción |
| `npm run preview` | 👁️ Preview del build de producción |
| `npm run lint` | 🔍 Ejecuta ESLint |
| `npm run type-check` | ✅ Verifica tipos TypeScript |

---

## 📦 Dependencias Principales

| Paquete | Uso |
|---------|-----|
| `react` | Framework UI |
| `react-dom` | Renderizado |
| `axios` | Cliente HTTP |
| `tailwindcss` | Estilos utility-first |
| `lucide-react` | Iconos |
| `html-to-image` | Exportar previews a PNG/JPG |
| `@radix-ui/*` | Componentes accesibles (shadcn/ui) |

---

## 🐛 Troubleshooting

### Página en blanco

1. Verifica la consola del navegador (F12)
2. Asegúrate de que el backend está corriendo
3. Revisa que `VITE_API_URL` apunta al backend correcto

### Error de CORS

El backend debe permitir `localhost:5173`. Verifica la configuración en `api/main.py`.

### Estilos no cargan

```bash
# Regenera los estilos de Tailwind
npm run dev
```

### Error al exportar imagen

Asegúrate de que `html-to-image` está instalado:
```bash
npm install html-to-image
```

---

## 📚 Recursos

- 📖 [React Docs](https://react.dev/)
- ⚡ [Vite Guide](https://vitejs.dev/guide/)
- 🎨 [Tailwind CSS](https://tailwindcss.com/docs)
- 🧩 [shadcn/ui](https://ui.shadcn.com/)
- 🔤 [Lucide Icons](https://lucide.dev/icons/)
