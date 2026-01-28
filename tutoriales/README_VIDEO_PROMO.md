# 🎬 VIDEO PROMOCIONAL STUDIA - COMPLETO

## 📦 ¿Qué incluye?

Un video promocional de **30 segundos** estilo Apple/Microsoft con:

- ✅ **10 módulos** mostrados con animaciones épicas
- ✅ **Motion graphics profesionales** (partículas, glows, transiciones)
- ✅ **Grid animado** de fondo
- ✅ **Efecto carousel 3D** para cada módulo
- ✅ **Progress bar** animada
- ✅ **Intro explosiva** con logo
- ✅ **Outro con CTA** poderoso
- ✅ **Música épica** (opcional, generada con STUDIA)

## 🚀 RENDERIZAR (Método Rápido)

**Doble click en:**
```
RENDER_DIRECTO.bat
```

Espera 3-5 minutos → Video listo en `studia-tutorials\video-promo-studia.mp4`

---

## 🎵 RENDERIZAR CON MÚSICA (Método Completo)

### Paso 1: Generar Música

**Opción A: Con STUDIA (Recomendado)**

1. Abre STUDIA
2. Ve al módulo **"Música"**
3. Usa este prompt:
   ```
   Epic futuristic tech music, uplifting and powerful
   Cinematic electronic beat, modern synthesizers
   Build-up intro, energetic main section
   Perfect for product showcase video
   Duration: 30 seconds
   Style: Blade Runner meets Apple keynote
   ```
4. Genera con **ACE-Step**
5. Guarda como: `studia-tutorials\public\promo-music.wav`

**Opción B: Usa tu propia música**

Coloca cualquier archivo de audio (WAV/MP3) en:
```
studia-tutorials\public\promo-music.wav
```

### Paso 2: Renderizar con Música

**Doble click en:**
```
RENDERIZAR_VIDEO_COMPLETO.bat
```

Sigue las instrucciones → Video final con música en `out\video-promo-studia-FINAL.mp4`

---

## 📋 Estructura del Video

### INTRO (0-3s)
- Logo STUDIA con efecto explosión
- Partículas animadas en círculo
- Glow dinámico pulsante
- Tagline: "Suite Total de Creación de Contenido con IA"

### SHOWCASE (3-25s)
Cada módulo se muestra 2.2 segundos:

1. **Guiones** - Tu escritor viral de guiones
2. **Prompts** - Traduce ideas a lenguaje de IA
3. **Audio** - Voces profesionales al instante
4. **Browser Bot** - Automatización de generación
5. **Thumbnails** - Fórmulas de miniaturas virales
6. **Radar + Ideas** - Detecta tendencias en tiempo real
7. **Validador Viral** - Filtra ideas antes de crear
8. **Predictor Potencial** - Evalúa tu guion antes de publicar
9. **Tracker** - Organiza tu flujo de trabajo
10. **Compresor** - Optimiza tus imágenes

**Por cada módulo muestra:**
- Icono gigante con glow
- Nombre en grande
- Tagline descriptivo
- Descripción completa
- Inputs/Outputs principales

**Incluye:**
- Progress bar abajo
- Contador "X / 10"

### OUTRO (25-30s)
- "Tu Estudio Completo"
- Stats: 10 Módulos / 100% Gratis / Local
- CTA: "STUD.I.A ULTIMATE"
- Subtítulo: "Disponible ahora • Windows & Mac"

---

## 🎨 Personalización

### Cambiar Colores

Edita `src\compositions\PromoSTUDIAComplete.tsx`:

```tsx
const COLORS = {
  bg: '#09090b',       // Fondo negro
  primary: '#a78bfa',  // Morado principal
  accent: '#22d3ee',   // Cyan
  success: '#4ade80',  // Verde
  warning: '#fb923c',  // Naranja
};
```

### Cambiar Duración

En `src\Root.tsx`:

```tsx
<Composition
  id="PromoSTUDIAComplete"
  component={PromoSTUDIAComplete}
  durationInFrames={900}  // 900 = 30s @ 30fps
  {...commonProps}
/>
```

### Cambiar Textos

En `PromoSTUDIAComplete.tsx`:

```tsx
// Intro
<p>Suite Total de Creación de Contenido con IA</p>

// Outro
<h2>Tu Estudio Completo</h2>
<p>Desde la idea hasta la publicación...</p>
```

---

## 🔧 Troubleshooting

### "npm not found"
**Solución:** Instala Node.js desde https://nodejs.org

### Renderizado muy lento
**Solución:** Reduce concurrencia
```bash
npx remotion render PromoSTUDIAComplete video.mp4 --concurrency=1
```

### Error "Cannot find module"
**Solución:** Reinstala dependencias
```bash
cd studia-tutorials
rm -rf node_modules package-lock.json
npm install
```

### FFmpeg no encontrado
**Solución:** Descarga desde https://ffmpeg.org/download.html

---

## 📊 Specs Técnicas

- **Resolución:** 1920x1080 (Full HD)
- **Frame Rate:** 30 FPS
- **Duración:** 30 segundos (900 frames)
- **Codec:** H.264 (MP4)
- **Audio:** AAC 192kbps (si incluye música)
- **Framework:** Remotion (React)
- **Tamaño estimado:** ~15-25 MB

---

## 📝 Archivos Creados

```
tutoriales/
├── RENDER_DIRECTO.bat                 ← Renderizado rápido
├── RENDERIZAR_VIDEO_COMPLETO.bat      ← Con música
├── README_VIDEO_PROMO.md              ← Esta guía
└── studia-tutorials/
    ├── src/compositions/
    │   └── PromoSTUDIAComplete.tsx    ← Composición mejorada
    ├── public/
    │   └── promo-music.wav            ← Música (si la generas)
    └── video-promo-studia.mp4         ← OUTPUT FINAL
```

---

## 🎯 Uso del Video

**Ideal para:**
- Portada de GitHub
- Página de ventas
- Redes sociales (Twitter, LinkedIn)
- YouTube (video corto)
- Presentaciones
- Email marketing

**Formatos derivados:**
- Vertical (9:16): Para Instagram/TikTok
- Cuadrado (1:1): Para Instagram feed
- GIF animado: Para previews

---

**Creado:** 2026-01-26
**Framework:** Remotion
**Duración renderizado:** 3-5 minutos
