#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
STUD.I.A ULTIMATE - RUNPOD VIDEO GENERATOR
Integración con RunPod Serverless para generación automática de vídeos con LTX-2
═══════════════════════════════════════════════════════════════════════════════

REQUISITOS:
pip install runpod requests

CONFIGURACIÓN:
1. Crear cuenta en RunPod (runpod.io)
2. Añadir créditos ($10 mínimo recomendado)
3. Desplegar endpoint de ComfyUI con LTX-2
4. Copiar API Key y Endpoint ID
"""

import os
import sys
import json
import time
import base64
import threading
from pathlib import Path
from typing import Optional, Dict, List, Callable, Any
from dataclasses import dataclass

# Intentar importar runpod
try:
    import runpod
    RUNPOD_AVAILABLE = True
except ImportError:
    RUNPOD_AVAILABLE = False
    print("[WARN] RunPod no instalado. Ejecuta: pip install runpod")

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class RunPodConfig:
    """Configuración para RunPod."""
    api_key: str = ""
    endpoint_id: str = ""
    default_duration: int = 5  # segundos
    default_width: int = 1280
    default_height: int = 720
    default_fps: int = 24
    timeout: int = 300  # 5 minutos máximo por vídeo
    
    def is_configured(self) -> bool:
        """Verifica si está configurado correctamente."""
        return bool(self.api_key and self.endpoint_id)
    
    def to_dict(self) -> dict:
        return {
            "api_key": self.api_key,
            "endpoint_id": self.endpoint_id,
            "default_duration": self.default_duration,
            "default_width": self.default_width,
            "default_height": self.default_height,
            "default_fps": self.default_fps,
            "timeout": self.timeout,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'RunPodConfig':
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


# ═══════════════════════════════════════════════════════════════════════════════
# GENERADOR DE VÍDEOS
# ═══════════════════════════════════════════════════════════════════════════════

class RunPodVideoGenerator:
    """
    Generador de vídeos con LTX-2 via RunPod Serverless.
    
    Ejemplo de uso:
    ```python
    generator = RunPodVideoGenerator(api_key="xxx", endpoint_id="yyy")
    
    # Generar un vídeo
    result = generator.generar_video("A cat walking on the beach at sunset")
    if result['status'] == 'success':
        generator.guardar_video(result['video_base64'], "output.mp4")
    
    # Generar múltiples vídeos
    prompts = ["prompt1", "prompt2", "prompt3"]
    videos = generator.generar_batch(prompts, "output_folder/")
    ```
    """
    
    def __init__(self, api_key: str = "", endpoint_id: str = "", config: RunPodConfig = None):
        """
        Inicializa el generador.
        
        Args:
            api_key: API Key de RunPod
            endpoint_id: ID del endpoint de ComfyUI/LTX-2
            config: Objeto RunPodConfig (opcional, sobrescribe api_key y endpoint_id)
        """
        if config:
            self.config = config
        else:
            self.config = RunPodConfig(api_key=api_key, endpoint_id=endpoint_id)
        
        self.endpoint = None
        self._init_endpoint()
    
    def _init_endpoint(self):
        """Inicializa el endpoint de RunPod."""
        if not RUNPOD_AVAILABLE:
            return
        
        if self.config.is_configured():
            try:
                runpod.api_key = self.config.api_key
                self.endpoint = runpod.Endpoint(self.config.endpoint_id)
            except Exception as e:
                print(f"[WARN] Error inicializando endpoint: {e}")
                self.endpoint = None
    
    def verificar_conexion(self) -> Dict[str, Any]:
        """
        Verifica la conexión con RunPod.
        
        Returns:
            dict con 'status', 'message', 'health' (si disponible)
        """
        if not RUNPOD_AVAILABLE:
            return {
                'status': 'error',
                'message': 'RunPod no instalado. Ejecuta: pip install runpod'
            }
        
        if not self.config.is_configured():
            return {
                'status': 'error',
                'message': 'RunPod no configurado. Añade API Key y Endpoint ID en Ajustes.'
            }
        
        try:
            # Verificar health del endpoint
            health = self.endpoint.health()
            return {
                'status': 'success',
                'message': 'Conexión exitosa',
                'health': health
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error de conexión: {str(e)}'
            }
    
    def generar_video(
        self, 
        prompt: str, 
        duracion_segundos: int = None,
        width: int = None,
        height: int = None,
        negative_prompt: str = "blurry, low quality, distorted, watermark, text",
        guidance_scale: float = 7.5,
        num_inference_steps: int = 30,
    ) -> Dict[str, Any]:
        """
        Genera un vídeo con LTX-2.
        
        Args:
            prompt: Prompt cinematográfico en inglés
            duracion_segundos: Duración del vídeo (5-10 segundos recomendado)
            width: Ancho del vídeo (default: 1280)
            height: Alto del vídeo (default: 720)
            negative_prompt: Prompt negativo
            guidance_scale: Escala de guía (default: 7.5)
            num_inference_steps: Pasos de inferencia (default: 30)
        
        Returns:
            dict con:
                - status: 'success' o 'error'
                - video_base64: Vídeo en base64 (si success)
                - tiempo_segundos: Tiempo de generación
                - coste_estimado: Coste aproximado en USD
                - error: Mensaje de error (si error)
        """
        if not RUNPOD_AVAILABLE:
            return {'status': 'error', 'error': 'RunPod no instalado'}
        
        if not self.endpoint:
            return {'status': 'error', 'error': 'Endpoint no inicializado'}
        
        # Valores por defecto
        duracion = duracion_segundos or self.config.default_duration
        w = width or self.config.default_width
        h = height or self.config.default_height
        fps = self.config.default_fps
        
        # Calcular frames
        num_frames = duracion * fps
        
        # Payload para ComfyUI con LTX-2
        # NOTA: Este payload puede variar según el workflow del endpoint
        payload = {
            "input": {
                "prompt": prompt,
                "negative_prompt": negative_prompt,
                "num_frames": num_frames,
                "width": w,
                "height": h,
                "fps": fps,
                "num_inference_steps": num_inference_steps,
                "guidance_scale": guidance_scale,
            }
        }
        
        start_time = time.time()
        
        try:
            # Llamada síncrona (espera resultado)
            result = self.endpoint.run_sync(payload, timeout=self.config.timeout)
            
            elapsed = time.time() - start_time
            
            if result:
                # El resultado puede venir en diferentes formatos según el endpoint
                video_data = None
                
                # Intentar extraer el vídeo del resultado
                if isinstance(result, dict):
                    video_data = (
                        result.get('output', {}).get('video') or
                        result.get('video') or
                        result.get('output')
                    )
                
                if video_data:
                    # Estimar coste (aproximado basado en tiempo)
                    # RTX 4090 ~ $0.34/hora = $0.00567/minuto
                    coste_estimado = (elapsed / 60) * 0.006
                    
                    return {
                        'status': 'success',
                        'video_base64': video_data,
                        'tiempo_segundos': round(elapsed, 2),
                        'coste_estimado': round(coste_estimado, 4)
                    }
                else:
                    return {
                        'status': 'error',
                        'error': 'No se recibió vídeo en la respuesta',
                        'raw_result': str(result)[:500]
                    }
            else:
                return {
                    'status': 'error',
                    'error': 'Respuesta vacía del endpoint'
                }
                
        except TimeoutError:
            return {
                'status': 'error',
                'error': f'Timeout: El vídeo tardó más de {self.config.timeout}s'
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def guardar_video(self, video_base64: str, output_path: str) -> bool:
        """
        Guarda el vídeo base64 como archivo MP4.
        
        Args:
            video_base64: Vídeo codificado en base64
            output_path: Ruta donde guardar el archivo
        
        Returns:
            True si se guardó correctamente
        """
        try:
            # Limpiar posible prefijo data:video/mp4;base64,
            if ',' in video_base64:
                video_base64 = video_base64.split(',')[1]
            
            video_bytes = base64.b64decode(video_base64)
            
            # Crear carpeta si no existe
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'wb') as f:
                f.write(video_bytes)
            
            print(f"[OK] Video guardado: {output_path}")
            return True

        except Exception as e:
            print(f"[ERROR] Error guardando video: {e}")
            return False
    
    def generar_batch(
        self, 
        prompts: List[str], 
        carpeta_destino: str,
        prefijo: str = "video",
        callback: Callable[[int, int, str], None] = None,
        stop_flag: threading.Event = None
    ) -> List[str]:
        """
        Genera múltiples vídeos.
        
        Args:
            prompts: Lista de prompts
            carpeta_destino: Carpeta donde guardar los vídeos
            prefijo: Prefijo para nombres de archivo
            callback: Función(actual, total, status) para reportar progreso
            stop_flag: Event para detener el proceso
        
        Returns:
            Lista de rutas de vídeos generados exitosamente
        """
        videos_generados = []
        total = len(prompts)
        coste_total = 0
        
        Path(carpeta_destino).mkdir(parents=True, exist_ok=True)
        
        for i, prompt in enumerate(prompts):
            # Verificar si se solicitó parar
            if stop_flag and stop_flag.is_set():
                if callback:
                    callback(i + 1, total, "⏹️ Proceso detenido por el usuario")
                break
            
            if callback:
                callback(i + 1, total, f"🎬 Generando vídeo {i+1}/{total}...")
            
            result = self.generar_video(prompt)
            
            if result['status'] == 'success':
                output_path = str(Path(carpeta_destino) / f"{prefijo}_{i+1:03d}.mp4")
                
                if self.guardar_video(result['video_base64'], output_path):
                    videos_generados.append(output_path)
                    coste_total += result.get('coste_estimado', 0)
                    
                    if callback:
                        tiempo = result.get('tiempo_segundos', 0)
                        callback(i + 1, total, f"✅ Vídeo {i+1} completado ({tiempo}s)")
                else:
                    if callback:
                        callback(i + 1, total, f"⚠️ Vídeo {i+1} generado pero error al guardar")
            else:
                error = result.get('error', 'Error desconocido')
                if callback:
                    callback(i + 1, total, f"❌ Error vídeo {i+1}: {error}")
        
        # Resumen final
        if callback:
            callback(
                total, total, 
                f"🏁 Completado: {len(videos_generados)}/{total} vídeos "
                f"(~${coste_total:.4f})"
            )
        
        return videos_generados


# ═══════════════════════════════════════════════════════════════════════════════
# UTILIDADES
# ═══════════════════════════════════════════════════════════════════════════════

def verificar_instalacion() -> Dict[str, bool]:
    """Verifica qué dependencias están instaladas."""
    return {
        'runpod': RUNPOD_AVAILABLE,
        'requests': REQUESTS_AVAILABLE,
    }


def instalar_dependencias():
    """Intenta instalar las dependencias necesarias."""
    import subprocess
    
    deps = ['runpod', 'requests']
    for dep in deps:
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', dep, '--quiet'])
            print(f"[OK] {dep} instalado correctamente")
        except Exception as e:
            print(f"[ERROR] Error instalando {dep}: {e}")


def cargar_config(filepath: str = "runpod_config.json") -> RunPodConfig:
    """Carga la configuración desde un archivo JSON."""
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)
        return RunPodConfig.from_dict(data)
    except FileNotFoundError:
        return RunPodConfig()
    except Exception as e:
        print(f"Error cargando config: {e}")
        return RunPodConfig()


def guardar_config(config: RunPodConfig, filepath: str = "runpod_config.json"):
    """Guarda la configuración en un archivo JSON."""
    try:
        with open(filepath, 'w') as f:
            json.dump(config.to_dict(), f, indent=2)
        print(f"[OK] Configuracion guardada en {filepath}")
    except Exception as e:
        print(f"[ERROR] Error guardando config: {e}")


# ═══════════════════════════════════════════════════════════════════════════════
# EJEMPLO DE USO / TEST
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("STUD.I.A - RunPod Video Generator")
    print("=" * 60)
    
    # Verificar instalación
    deps = verificar_instalacion()
    print("\nDependencias:")
    for dep, installed in deps.items():
        status = "[OK]" if installed else "[X]"
        print(f"  {status} {dep}")

    if not all(deps.values()):
        print("\n[WARN] Faltan dependencias. Ejecuta:")
        print("pip install runpod requests")
        sys.exit(1)
    
    # Ejemplo de uso (descomentar para probar)
    """
    # Configurar
    config = RunPodConfig(
        api_key="TU_API_KEY_AQUI",
        endpoint_id="TU_ENDPOINT_ID_AQUI"
    )
    
    # Crear generador
    generator = RunPodVideoGenerator(config=config)
    
    # Verificar conexión
    check = generator.verificar_conexion()
    print(f"Conexión: {check}")
    
    # Generar un vídeo
    result = generator.generar_video(
        "A golden retriever running through a field of sunflowers at sunset, "
        "cinematic lighting, 4K quality, smooth motion"
    )
    
    if result['status'] == 'success':
        generator.guardar_video(result['video_base64'], "test_output.mp4")
        print(f"Tiempo: {result['tiempo_segundos']}s")
        print(f"Coste estimado: ${result['coste_estimado']}")
    else:
        print(f"Error: {result['error']}")
    """
    
    print("\n[OK] Modulo cargado correctamente")
    print("Importa este módulo en tu aplicación:")
    print("  from runpod_video import RunPodVideoGenerator, RunPodConfig")
