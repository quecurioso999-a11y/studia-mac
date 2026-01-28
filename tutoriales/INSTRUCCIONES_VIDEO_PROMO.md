# 🎬 VIDEO PROMOCIONAL STUDIA

## ¿Qué es esto?

Un video promocional motion graphics de 30 segundos que muestra **todos los módulos de STUDIA** con animaciones profesionales.

## Estructura del Video

- **0-3s**: Intro épica con logo STUDIA
- **3-25s**: Grid animado mostrando los 10 módulos
- **25-30s**: Outro con CTA

## Ver Preview

1. **Doble click en**: `RENDERIZAR_PROMO.bat`
2. Se abrirá tu navegador en `http://localhost:3000`
3. Selecciona **"PromoSTUDIA"** en el menú lateral
4. Dale al play ▶️ para ver el preview

## Renderizar Video Final

### Opción 1: Desde el navegador
1. En el preview, click en **"Render"** (arriba a la derecha)
2. Elige formato y calidad
3. Click **"Render video"**

### Opción 2: Desde terminal
```bash
cd tutoriales\studia-tutorials
npx remotion render PromoSTUDIA video-promo-studia.mp4
```

## Personalizar

El archivo está en:
```
tutoriales\studia-tutorials\src\compositions\PromoSTUDIA.tsx
```

### Cambios rápidos:

**Duración:**
```tsx
// En Root.tsx, línea del PromoSTUDIA
durationInFrames={900}  // 900 frames = 30s a 30fps
```

**Colores:**
```tsx
const COLORS = {
  bg: '#09090b',
  primary: '#a78bfa',  // Morado principal
  accent: '#22d3ee',   // Cyan
  success: '#4ade80',  // Verde
  warning: '#fb923c',  // Naranja
};
```

**Texto del outro:**
```tsx
<h2>Tu Estudio de Contenido Completo</h2>
<p>Desde la idea hasta la publicación...</p>
```

## Specs Técnicas

- **Resolución**: 1920x1080 (Full HD)
- **FPS**: 30
- **Duración**: 30 segundos (900 frames)
- **Formato**: MP4 (H.264)
- **Framework**: Remotion (React)

## Características del Video

✅ Grid animado con los 10 módulos
✅ Iconos con animaciones spring
✅ Efectos de glow dinámicos
✅ Highlight automático por módulo
✅ Background con grid futurista
✅ Gradientes de color modernos
✅ Transiciones suaves

## Troubleshooting

**Error "npm not found":**
- Instala Node.js desde https://nodejs.org

**El preview no carga:**
```bash
cd tutoriales\studia-tutorials
npm install
npm start
```

**Render muy lento:**
- Usa `--concurrency=2` para limitar CPU
```bash
npx remotion render PromoSTUDIA video.mp4 --concurrency=2
```
