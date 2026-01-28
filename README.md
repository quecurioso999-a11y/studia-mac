# STUD.I.A ULTIMATE v2.0

## Suite Total Unificada de Inteligencia Artificial

Sistema modular completo para creación de contenido con IA.

---

## REQUISITOS

- **Python 3.12** (obligatorio)
- **GPU NVIDIA 8GB+** (recomendado para Windows)
- **Apple Silicon M1/M2/M3** (recomendado para Mac)
- **8GB RAM mínimo** (16GB recomendado)

---

## INSTALACIÓN RÁPIDA

### Windows

1. **Instala Python 3.12** desde [python.org](https://python.org/downloads/)
   - IMPORTANTE: Marca ✅ "Add Python to PATH"
2. **Ejecuta** `INSTALAR_DEPENDENCIAS.bat` (doble clic)
3. **Inicia** con `INICIAR.bat`

### Mac

1. **Instala Homebrew** (si no lo tienes):
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

2. **Instala Python 3.12**:
   ```bash
   brew install python@3.12
   ```

3. **Da permisos a los scripts**:
   ```bash
   chmod +x INICIAR_MAC.sh INSTALAR_DEPENDENCIAS_MAC.sh
   ```

4. **Instala dependencias**:
   ```bash
   ./INSTALAR_DEPENDENCIAS_MAC.sh
   ```

5. **Inicia STUD.I.A**:
   ```bash
   ./INICIAR_MAC.sh
   ```

---

## MÓDULOS INCLUIDOS

### 1. Guiones Virales
- Sistema de bloques v3.0 (180 palabras/bloque)
- 10 tipos de hooks
- 9 estructuras narrativas
- Sistema anti-detección IA

### 2. Prompts Cinematográficos
- 12 POVs cinematográficos
- 10 tipos de iluminación
- Formatos: 16:9, 9:16, 1:1, 21:9

### 3. Generador de Imágenes
- NanoBanana Pro 2K/4K
- Flux Schnell/Dev

### 4. Audio TTS
- Edge TTS (GRATIS - 100+ voces)
- ElevenLabs (premium)
- Kokoro TTS (local)
- Qwen3-TTS (local con clonación)

### 5. Música y SFX (NUEVO)
- ACE-Step: Música hasta 4 minutos con letra
- AudioLDM2: Efectos de sonido hasta 30s
- 100% monetizable (licencia Apache 2.0)

### 6. Video IA Local
- LTX-Video: Generación de video con IA
- Requiere GPU 8GB+

---

## CONFIGURACIÓN

Las API keys se configuran en **Ajustes** dentro de la aplicación.

APIs soportadas:
- **Claude (Anthropic)** - Generación de guiones
- **DeepSeek** - Alternativa económica
- **Replicate** - Generación de imágenes
- **ElevenLabs** - Audio premium

---

## NOTAS IMPORTANTES

### Windows con GPU NVIDIA
- Se detecta automáticamente tu GPU
- RTX 30/40: CUDA 12.1
- RTX 5000 (Blackwell): CUDA 12.8
- Sin GPU: Modo CPU (más lento)

### Mac
- Apple Silicon (M1/M2/M3): Usa Metal (MPS)
- Intel Mac: Modo CPU (más lento)
- El módulo de música funciona mejor en Apple Silicon

---

## SOPORTE

Si tienes problemas:
1. Verifica que tienes Python 3.12
2. Ejecuta el instalador de dependencias
3. Revisa los logs en la carpeta `logs/`

---

## LICENCIA

STUD.I.A © 2025 - Todos los derechos reservados.
