# Instrucciones para Claude Code: Integrar Qwen3-TTS en STUD.I.A

## Objetivo
Añadir Qwen3-TTS como tercera opción de TTS en `modules/audio.py`, junto a Edge TTS y ElevenLabs existentes.

## Contexto técnico crítico

### Qwen3-TTS usa su propia librería, NO transformers pipeline
```python
# CORRECTO
from qwen_tts import Qwen3TTSModel

# INCORRECTO - no usar
from transformers import pipeline
```

### Requisitos de instalación
```bash
pip install qwen-tts --break-system-packages
```

### Modelos disponibles en Hugging Face
- `Qwen/Qwen3-TTS-12Hz-0.6B-Base` - ligero, 2-3GB VRAM
- `Qwen/Qwen3-TTS-12Hz-1.7B-Base` - calidad máxima, 4-5GB VRAM
- `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` - para voces predefinidas

## Implementación requerida

### 1. Añadir clase Qwen3TTSProvider en audio.py

```python
class Qwen3TTSProvider:
    """Proveedor TTS usando Qwen3-TTS local"""
    
    def __init__(self):
        self.model = None
        self.is_loaded = False
        self._lock = threading.Lock()
    
    def load_model(self, model_size="0.6B"):
        """Carga lazy del modelo - solo cuando se usa"""
        if self.is_loaded:
            return True
        
        try:
            import torch
            from qwen_tts import Qwen3TTSModel
            
            model_name = f"Qwen/Qwen3-TTS-12Hz-{model_size}-Base"
            
            # Detectar dispositivo
            device = "cuda:0" if torch.cuda.is_available() else "cpu"
            dtype = torch.bfloat16 if device != "cpu" else torch.float32
            
            self.model = Qwen3TTSModel.from_pretrained(
                model_name,
                device_map=device,
                dtype=dtype,
                # NO usar flash_attention_2 en Windows
            )
            self.is_loaded = True
            return True
            
        except Exception as e:
            logging.error(f"Error cargando Qwen3-TTS: {e}")
            return False
    
    def generate(self, text: str, output_path: str, voice: str = "Ryan", language: str = "Spanish") -> bool:
        """Genera audio con voz predefinida"""
        with self._lock:
            if not self.load_model():
                return False
            
            try:
                import soundfile as sf
                
                wavs, sr = self.model.generate_custom_voice(
                    text=text,
                    language=language,
                    speaker=voice,
                )
                
                sf.write(output_path, wavs[0], sr)
                return True
                
            except Exception as e:
                logging.error(f"Error generando audio Qwen3: {e}")
                return False
    
    def generate_cloned(self, text: str, output_path: str, ref_audio: str, ref_text: str, language: str = "Spanish") -> bool:
        """Genera audio con voz clonada"""
        with self._lock:
            if not self.load_model():
                return False
            
            try:
                import soundfile as sf
                
                # Crear prompt de voz clonada
                voice_prompt = self.model.create_voice_clone_prompt(
                    ref_audio=ref_audio,
                    ref_text=ref_text,
                )
                
                wavs, sr = self.model.generate_voice_clone(
                    text=text,
                    language=language,
                    voice_clone_prompt=voice_prompt,
                )
                
                sf.write(output_path, wavs[0], sr)
                return True
                
            except Exception as e:
                logging.error(f"Error generando audio clonado: {e}")
                return False
    
    def get_voices(self) -> list:
        """Voces predefinidas disponibles"""
        return ["Vivian", "Serena", "Uncle_Fu", "Dylan", "Eric", "Ryan", "Aiden", "Ono_Anna", "Sohee"]
    
    def unload_model(self):
        """Libera memoria GPU"""
        if self.model:
            del self.model
            self.model = None
            self.is_loaded = False
            
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
```

### 2. Integrar en la UI existente

Añadir en el selector de proveedor TTS:
- Opción "Qwen3 (Local)" junto a Edge TTS y ElevenLabs
- Checkbox "Usar voice cloning" que muestre campos para:
  - Seleccionar archivo de audio de referencia
  - Texto de transcripción del audio
- Selector de modelo: "0.6B (Rápido)" / "1.7B (Calidad)"

### 3. Actualizar config.py

Añadir claves de configuración:
```python
"qwen3_model_size": "0.6B",  # o "1.7B"
"qwen3_default_voice": "Ryan",
"qwen3_voice_cloning_enabled": False,
"qwen3_ref_audio_path": "",
"qwen3_ref_text": "",
```

### 4. Actualizar run_modern.py para auto-instalación

Añadir a la lista de dependencias opcionales:
```python
OPTIONAL_DEPS = {
    "qwen3": ["qwen-tts", "soundfile"],
}
```

## Consideraciones importantes

1. **Carga lazy obligatoria** - El modelo solo se carga cuando el usuario selecciona Qwen3, no al iniciar la app

2. **Threading** - Usar locks porque la generación puede tardar y no debe bloquear la UI

3. **Fallback a CPU** - Si no hay CUDA, funciona pero lento, avisar al usuario

4. **Memoria GPU** - Añadir botón "Liberar memoria" que llame a unload_model() para cuando termine de usar Qwen3

5. **Formato salida** - Guardar como WAV a 24000 Hz, igual que hace Edge TTS

## NO hacer

- No mezclar con el código de video_generator.py aunque ambos usen torch
- No cargar el modelo al iniciar la app
- No usar flash_attention_2 (no funciona en Windows)
- No cambiar la versión de transformers global, mantener compatibilidad con LTX-2

## Testing

Después de implementar, probar:
1. Generación básica con voz predefinida "Ryan"
2. Voice cloning con un audio de 5-10 segundos
3. Cambio entre proveedores (Edge → Qwen3 → ElevenLabs)
4. Liberar memoria después de usar
