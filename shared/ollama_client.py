#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Cliente Ollama para LLMs Locales
Permite usar modelos como Qwen3, Llama, Mistral sin APIs de pago.

INSTALACION:
1. Descargar Ollama: https://ollama.com/download
2. Ejecutar: ollama pull qwen3:14b  (o el modelo que prefieras)
3. Ollama corre automaticamente en localhost:11434

USO:
    from shared.ollama_client import OllamaClient, ollama_generate

    # Forma simple
    respuesta = ollama_generate("Escribe un guion sobre...")

    # Forma completa
    client = OllamaClient()
    respuesta = client.generate("prompt", model="qwen3:14b", system="...")
"""

import requests
import json
import logging
from typing import Optional, Dict, List, Any, Generator
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACION
# ═══════════════════════════════════════════════════════════════════════════════

OLLAMA_BASE_URL = "http://localhost:11434"

# Modelos recomendados para cada tarea
MODELOS_RECOMENDADOS = {
    "guiones": [
        ("qwen3:14b", "Qwen3 14B", "Mejor para espanol, 10GB RAM"),
        ("qwen3:7b", "Qwen3 7B", "Rapido, 5GB RAM"),
        ("llama3.3:70b", "Llama 3.3 70B", "Maxima calidad, 35GB RAM"),
        ("mistral:7b", "Mistral 7B", "Rapido y bueno, 5GB RAM"),
    ],
    "prompts": [
        ("qwen3:7b", "Qwen3 7B", "Rapido para prompts"),
        ("llama3.2:3b", "Llama 3.2 3B", "Ultra rapido, 2GB RAM"),
        ("phi4:14b", "Phi-4 14B", "Microsoft, muy capaz"),
    ],
    "analisis": [
        ("qwen3:14b", "Qwen3 14B", "Mejor comprension"),
        ("deepseek-r1:14b", "DeepSeek R1 14B", "Razonamiento avanzado"),
    ]
}

# Modelo por defecto
DEFAULT_MODEL = "qwen3:7b"

# ═══════════════════════════════════════════════════════════════════════════════
# CLIENTE OLLAMA
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class OllamaResponse:
    """Respuesta de Ollama."""
    text: str
    model: str
    tokens_prompt: int = 0
    tokens_response: int = 0
    duration_ms: int = 0


class OllamaClient:
    """Cliente para interactuar con Ollama local."""

    def __init__(self, base_url: str = OLLAMA_BASE_URL):
        self.base_url = base_url.rstrip("/")
        self._available_models: Optional[List[str]] = None

    def is_running(self) -> bool:
        """Verifica si Ollama esta corriendo."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False

    def get_models(self, refresh: bool = False) -> List[str]:
        """Obtiene lista de modelos disponibles."""
        if self._available_models is not None and not refresh:
            return self._available_models

        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                self._available_models = [m["name"] for m in data.get("models", [])]
                return self._available_models
        except Exception as e:
            logger.error(f"Error obteniendo modelos: {e}")

        return []

    def has_model(self, model: str) -> bool:
        """Verifica si un modelo esta disponible."""
        models = self.get_models()
        # Normalizar nombre (qwen3:14b == qwen3:14b-instruct)
        model_base = model.split(":")[0]
        return any(model_base in m for m in models)

    def pull_model(self, model: str, callback: callable = None) -> bool:
        """Descarga un modelo (puede tardar)."""
        try:
            response = requests.post(
                f"{self.base_url}/api/pull",
                json={"name": model, "stream": True},
                stream=True,
                timeout=None  # Sin timeout para descargas largas
            )

            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    if callback:
                        status = data.get("status", "")
                        callback(status)
                    if data.get("status") == "success":
                        self._available_models = None  # Invalidar cache
                        return True

            return False
        except Exception as e:
            logger.error(f"Error descargando modelo: {e}")
            return False

    def generate(
        self,
        prompt: str,
        model: str = DEFAULT_MODEL,
        system: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        stream: bool = False
    ) -> OllamaResponse:
        """
        Genera texto con Ollama.

        Args:
            prompt: Prompt del usuario
            model: Modelo a usar (ej: qwen3:14b)
            system: System prompt opcional
            temperature: Creatividad (0-1)
            max_tokens: Tokens maximos de respuesta
            stream: Si retornar un generador

        Returns:
            OllamaResponse con el texto generado
        """
        if not self.is_running():
            raise ConnectionError(
                "Ollama no esta corriendo.\n\n"
                "Soluciones:\n"
                "1. Instala Ollama: https://ollama.com/download\n"
                "2. Ejecuta 'ollama serve' en terminal\n"
                "3. Verifica que localhost:11434 responde"
            )

        # Verificar modelo
        if not self.has_model(model):
            available = self.get_models()
            if available:
                # Usar primer modelo disponible como fallback
                model = available[0]
                logger.warning(f"Modelo no encontrado, usando: {model}")
            else:
                raise ValueError(
                    f"Modelo '{model}' no instalado.\n\n"
                    f"Ejecuta: ollama pull {model}"
                )

        # Preparar request
        data = {
            "model": model,
            "prompt": prompt,
            "stream": stream,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }

        if system:
            data["system"] = system

        try:
            if stream:
                return self._generate_stream(data)
            else:
                return self._generate_sync(data)

        except requests.exceptions.Timeout:
            raise TimeoutError("Ollama tardo demasiado en responder")
        except Exception as e:
            logger.error(f"Error generando con Ollama: {e}")
            raise

    def _generate_sync(self, data: dict) -> OllamaResponse:
        """Generacion sincrona."""
        response = requests.post(
            f"{self.base_url}/api/generate",
            json=data,
            timeout=300  # 5 min timeout
        )

        if response.status_code != 200:
            raise ValueError(f"Error Ollama: {response.text}")

        result = response.json()

        return OllamaResponse(
            text=result.get("response", ""),
            model=result.get("model", data["model"]),
            tokens_prompt=result.get("prompt_eval_count", 0),
            tokens_response=result.get("eval_count", 0),
            duration_ms=result.get("total_duration", 0) // 1_000_000
        )

    def _generate_stream(self, data: dict) -> Generator[str, None, None]:
        """Generacion con streaming."""
        data["stream"] = True

        response = requests.post(
            f"{self.base_url}/api/generate",
            json=data,
            stream=True,
            timeout=300
        )

        for line in response.iter_lines():
            if line:
                chunk = json.loads(line)
                if "response" in chunk:
                    yield chunk["response"]
                if chunk.get("done"):
                    break

    def chat(
        self,
        messages: List[Dict[str, str]],
        model: str = DEFAULT_MODEL,
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> OllamaResponse:
        """
        Chat con historial de mensajes.

        Args:
            messages: Lista de {"role": "user/assistant/system", "content": "..."}
            model: Modelo a usar
            temperature: Creatividad
            max_tokens: Tokens maximos
        """
        if not self.is_running():
            raise ConnectionError("Ollama no esta corriendo")

        data = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }

        response = requests.post(
            f"{self.base_url}/api/chat",
            json=data,
            timeout=300
        )

        if response.status_code != 200:
            raise ValueError(f"Error Ollama: {response.text}")

        result = response.json()
        message = result.get("message", {})

        return OllamaResponse(
            text=message.get("content", ""),
            model=result.get("model", model),
            tokens_prompt=result.get("prompt_eval_count", 0),
            tokens_response=result.get("eval_count", 0),
            duration_ms=result.get("total_duration", 0) // 1_000_000
        )


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES DE CONVENIENCIA
# ═══════════════════════════════════════════════════════════════════════════════

_client: Optional[OllamaClient] = None

def get_ollama_client() -> OllamaClient:
    """Obtiene cliente singleton."""
    global _client
    if _client is None:
        _client = OllamaClient()
    return _client

def ollama_available() -> bool:
    """Verifica si Ollama esta disponible."""
    return get_ollama_client().is_running()

def ollama_models() -> List[str]:
    """Lista modelos disponibles."""
    return get_ollama_client().get_models()

def ollama_generate(
    prompt: str,
    system: str = "",
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
    max_tokens: int = 4096
) -> str:
    """
    Genera texto de forma simple.

    Returns:
        Texto generado (string)
    """
    client = get_ollama_client()
    response = client.generate(
        prompt=prompt,
        model=model,
        system=system,
        temperature=temperature,
        max_tokens=max_tokens
    )
    return response.text


# ═══════════════════════════════════════════════════════════════════════════════
# VERIFICACION DE SISTEMA
# ═══════════════════════════════════════════════════════════════════════════════

def check_ollama_setup() -> Dict[str, Any]:
    """
    Verifica el estado de Ollama.

    Returns:
        Dict con info del sistema
    """
    result = {
        "installed": False,
        "running": False,
        "models": [],
        "recommended_models": [],
        "message": ""
    }

    client = get_ollama_client()

    if not client.is_running():
        result["message"] = (
            "Ollama no detectado.\n\n"
            "Para usar LLMs locales:\n"
            "1. Descarga: https://ollama.com/download\n"
            "2. Instala y ejecuta Ollama\n"
            "3. Ejecuta: ollama pull qwen3:7b"
        )
        return result

    result["installed"] = True
    result["running"] = True
    result["models"] = client.get_models()

    if not result["models"]:
        result["message"] = (
            "Ollama esta corriendo pero no hay modelos.\n\n"
            "Ejecuta en terminal:\n"
            "  ollama pull qwen3:7b  (5GB, recomendado)\n"
            "  ollama pull qwen3:14b (10GB, mejor calidad)"
        )
    else:
        result["message"] = f"Ollama listo con {len(result['models'])} modelos"

    # Verificar modelos recomendados
    for model_id, name, desc in MODELOS_RECOMENDADOS.get("guiones", []):
        if client.has_model(model_id):
            result["recommended_models"].append(model_id)

    return result


# ═══════════════════════════════════════════════════════════════════════════════
# TEST
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 50)
    print("TEST OLLAMA CLIENT")
    print("=" * 50)

    # Verificar setup
    status = check_ollama_setup()
    print(f"\nEstado: {'OK' if status['running'] else 'NO DISPONIBLE'}")
    print(f"Modelos: {status['models']}")
    print(f"Mensaje: {status['message']}")

    if status["running"] and status["models"]:
        print("\n" + "=" * 50)
        print("TEST DE GENERACION")
        print("=" * 50)

        try:
            response = ollama_generate(
                "Escribe un haiku sobre programacion",
                model=status["models"][0]
            )
            print(f"\nRespuesta:\n{response}")
        except Exception as e:
            print(f"Error: {e}")
