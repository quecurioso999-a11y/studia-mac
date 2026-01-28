"""
STUD.I.A - Cliente API centralizado
Maneja llamadas a Claude y DeepSeek con retry logic y validación.
Incluye sistema de estadísticas de consumo de API.
"""

import time
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
import requests
from typing import Optional, Dict, Any, Tuple

# Configuración de retry
MAX_RETRIES = 3
RETRY_DELAY = 2  # segundos
TIMEOUT_DEFAULT = 120

# Configuración de estadísticas
STATS_DIR = Path.home() / ".studia"
STATS_FILE = STATS_DIR / "api_stats.json"

# Precios por millón de tokens (USD)
PRICING = {
    "claude": {
        "input": 3.0,    # $3 por millón de tokens de entrada
        "output": 15.0   # $15 por millón de tokens de salida
    },
    "deepseek": {
        "input": 0.14,   # $0.14 por millón de tokens de entrada
        "output": 0.28   # $0.28 por millón de tokens de salida
    }
}


def _ensure_stats_dir():
    """Asegura que el directorio de estadísticas exista."""
    STATS_DIR.mkdir(parents=True, exist_ok=True)


def _load_stats() -> Dict[str, Any]:
    """Carga las estadísticas desde el archivo JSON."""
    _ensure_stats_dir()
    if STATS_FILE.exists():
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return _get_empty_stats()
    return _get_empty_stats()


def _get_empty_stats() -> Dict[str, Any]:
    """Retorna una estructura de estadísticas vacía."""
    return {
        "daily_usage": {},      # {fecha: {input_tokens, output_tokens, cost}}
        "provider_calls": {     # Número de llamadas por proveedor
            "claude": 0,
            "deepseek": 0
        },
        "total_cost": 0.0,
        "total_input_tokens": 0,
        "total_output_tokens": 0,
        "call_history": []      # Lista de las últimas llamadas
    }


def _save_stats(stats: Dict[str, Any]):
    """Guarda las estadísticas en el archivo JSON."""
    _ensure_stats_dir()
    try:
        with open(STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=2, ensure_ascii=False)
    except IOError as e:
        print(f"[WARN] No se pudieron guardar estadísticas: {e}")


def _calculate_cost(provider: str, input_tokens: int, output_tokens: int) -> float:
    """Calcula el costo estimado de una llamada."""
    provider = provider.lower()
    if provider not in PRICING:
        return 0.0

    prices = PRICING[provider]
    input_cost = (input_tokens / 1_000_000) * prices["input"]
    output_cost = (output_tokens / 1_000_000) * prices["output"]
    return input_cost + output_cost


def _record_api_call(provider: str, input_tokens: int, output_tokens: int):
    """
    Registra una llamada exitosa a la API.

    Args:
        provider: "claude" o "deepseek"
        input_tokens: Número de tokens de entrada
        output_tokens: Número de tokens de salida
    """
    stats = _load_stats()

    # Normalizar proveedor
    provider = provider.lower()
    if provider == "anthropic":
        provider = "claude"

    # Calcular costo
    cost = _calculate_cost(provider, input_tokens, output_tokens)

    # Fecha actual
    today = datetime.now().strftime("%Y-%m-%d")
    timestamp = datetime.now().isoformat()

    # Actualizar uso diario
    if today not in stats["daily_usage"]:
        stats["daily_usage"][today] = {
            "input_tokens": 0,
            "output_tokens": 0,
            "cost": 0.0,
            "calls": 0
        }

    stats["daily_usage"][today]["input_tokens"] += input_tokens
    stats["daily_usage"][today]["output_tokens"] += output_tokens
    stats["daily_usage"][today]["cost"] += cost
    stats["daily_usage"][today]["calls"] += 1

    # Actualizar llamadas por proveedor
    if provider not in stats["provider_calls"]:
        stats["provider_calls"][provider] = 0
    stats["provider_calls"][provider] += 1

    # Actualizar totales
    stats["total_cost"] += cost
    stats["total_input_tokens"] += input_tokens
    stats["total_output_tokens"] += output_tokens

    # Agregar a historial (mantener últimas 100 llamadas)
    call_record = {
        "timestamp": timestamp,
        "provider": provider,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost": round(cost, 6)
    }
    stats["call_history"].append(call_record)
    if len(stats["call_history"]) > 100:
        stats["call_history"] = stats["call_history"][-100:]

    _save_stats(stats)


def get_stats_summary() -> Dict[str, Any]:
    """
    Retorna un resumen de las estadísticas de uso de API.

    Returns:
        Dict con:
        - total_cost: Costo total estimado (USD)
        - total_input_tokens: Total de tokens de entrada
        - total_output_tokens: Total de tokens de salida
        - provider_calls: Llamadas por proveedor
        - today: Estadísticas del día actual
        - last_7_days: Estadísticas de los últimos 7 días
        - last_call: Información de la última llamada
    """
    stats = _load_stats()
    today = datetime.now().strftime("%Y-%m-%d")

    # Calcular estadísticas de últimos 7 días
    last_7_days = {
        "input_tokens": 0,
        "output_tokens": 0,
        "cost": 0.0,
        "calls": 0
    }

    for i in range(7):
        date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        if date in stats["daily_usage"]:
            day_stats = stats["daily_usage"][date]
            last_7_days["input_tokens"] += day_stats.get("input_tokens", 0)
            last_7_days["output_tokens"] += day_stats.get("output_tokens", 0)
            last_7_days["cost"] += day_stats.get("cost", 0.0)
            last_7_days["calls"] += day_stats.get("calls", 0)

    # Obtener estadísticas de hoy
    today_stats = stats["daily_usage"].get(today, {
        "input_tokens": 0,
        "output_tokens": 0,
        "cost": 0.0,
        "calls": 0
    })

    # Última llamada
    last_call = stats["call_history"][-1] if stats["call_history"] else None

    return {
        "total_cost": round(stats.get("total_cost", 0.0), 4),
        "total_input_tokens": stats.get("total_input_tokens", 0),
        "total_output_tokens": stats.get("total_output_tokens", 0),
        "provider_calls": stats.get("provider_calls", {}),
        "today": {
            "date": today,
            "input_tokens": today_stats.get("input_tokens", 0),
            "output_tokens": today_stats.get("output_tokens", 0),
            "cost": round(today_stats.get("cost", 0.0), 4),
            "calls": today_stats.get("calls", 0)
        },
        "last_7_days": {
            "input_tokens": last_7_days["input_tokens"],
            "output_tokens": last_7_days["output_tokens"],
            "cost": round(last_7_days["cost"], 4),
            "calls": last_7_days["calls"]
        },
        "last_call": last_call
    }


def reset_stats():
    """Resetea todas las estadísticas (útil para testing)."""
    _save_stats(_get_empty_stats())


def call_claude_api(
    api_key: str,
    messages: list,
    system: str = "",
    max_tokens: int = 4000,
    timeout: int = TIMEOUT_DEFAULT
) -> Tuple[str, int, int]:
    """
    Llama a la API de Claude con retry logic.

    Returns:
        Tuple de (texto_respuesta, tokens_entrada, tokens_salida)

    Raises:
        Exception: Si falla después de todos los reintentos
    """
    if not api_key or not api_key.strip():
        raise ValueError("API key de Claude no proporcionada")

    api_key = api_key.strip()
    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "x-api-key": api_key,
        "content-type": "application/json",
        "anthropic-version": "2023-06-01"
    }

    payload = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": max_tokens,
        "messages": messages
    }

    if system:
        payload["system"] = system

    last_error = None
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=timeout)

            if response.status_code == 200:
                data = response.json()
                if isinstance(data, dict) and "content" in data and isinstance(data["content"], list) and len(data["content"]) > 0:
                    text = data["content"][0].get("text", "")
                    usage = data.get("usage", {})
                    input_tokens = usage.get("input_tokens", 0)
                    output_tokens = usage.get("output_tokens", 0)
                    # Registrar estadísticas
                    _record_api_call("claude", input_tokens, output_tokens)
                    return text, input_tokens, output_tokens
                raise ValueError("Respuesta de Claude con formato inesperado")

            elif response.status_code == 429:  # Rate limit
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY * (attempt + 1))
                    continue
                raise Exception("Rate limit excedido en Claude API")

            elif response.status_code == 401:
                raise Exception("API key de Claude inválida")

            else:
                error_msg = f"Error Claude ({response.status_code})"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg = error_data["error"].get("message", error_msg)
                except:
                    pass
                raise Exception(error_msg)

        except requests.exceptions.Timeout:
            last_error = "Timeout en conexión con Claude"
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
                continue
        except requests.exceptions.ConnectionError:
            last_error = "Error de conexión con Claude. Verifica tu internet."
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
                continue
        except Exception as e:
            last_error = str(e)
            if "Rate limit" not in str(e) and attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
                continue
            raise

    raise Exception(last_error or "Error desconocido en Claude API")


def call_deepseek_api(
    api_key: str,
    messages: list,
    system: str = "",
    max_tokens: int = 4000,
    timeout: int = TIMEOUT_DEFAULT
) -> Tuple[str, int, int]:
    """
    Llama a la API de DeepSeek con retry logic.

    Returns:
        Tuple de (texto_respuesta, tokens_entrada, tokens_salida)

    Raises:
        Exception: Si falla después de todos los reintentos
    """
    if not api_key or not api_key.strip():
        raise ValueError("API key de DeepSeek no proporcionada")

    api_key = api_key.strip()
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    all_messages = []
    if system:
        all_messages.append({"role": "system", "content": system})
    all_messages.extend(messages)

    payload = {
        "model": "deepseek-chat",
        "messages": all_messages,
        "max_tokens": min(max_tokens, 8000)
    }

    last_error = None
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=timeout)

            if response.status_code == 200:
                data = response.json()
                if isinstance(data, dict) and "choices" in data and isinstance(data["choices"], list) and len(data["choices"]) > 0:
                    message = data["choices"][0].get("message", {})
                    if isinstance(message, dict):
                        text = message.get("content", "")
                        usage = data.get("usage", {})
                        input_tokens = usage.get("prompt_tokens", 0)
                        output_tokens = usage.get("completion_tokens", 0)
                        # Registrar estadísticas
                        _record_api_call("deepseek", input_tokens, output_tokens)
                        return text, input_tokens, output_tokens
                raise ValueError("Respuesta de DeepSeek con formato inesperado")

            elif response.status_code == 429:  # Rate limit
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY * (attempt + 1))
                    continue
                raise Exception("Rate limit excedido en DeepSeek API")

            elif response.status_code == 401:
                raise Exception("API key de DeepSeek inválida")

            else:
                error_msg = f"Error DeepSeek ({response.status_code})"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg = error_data["error"].get("message", error_msg)
                except:
                    pass
                raise Exception(error_msg)

        except requests.exceptions.Timeout:
            last_error = "Timeout en conexión con DeepSeek"
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
                continue
        except requests.exceptions.ConnectionError:
            last_error = "Error de conexión con DeepSeek. Verifica tu internet."
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
                continue
        except Exception as e:
            last_error = str(e)
            if "Rate limit" not in str(e) and attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
                continue
            raise

    raise Exception(last_error or "Error desconocido en DeepSeek API")


def call_api(
    provider: str,
    api_key: str,
    messages: list,
    system: str = "",
    max_tokens: int = 4000,
    timeout: int = TIMEOUT_DEFAULT
) -> Tuple[str, int, int]:
    """
    Wrapper que selecciona el proveedor correcto.

    Args:
        provider: "claude" o "deepseek"
    """
    provider = provider.lower().strip()
    if provider in ("claude", "anthropic"):
        return call_claude_api(api_key, messages, system, max_tokens, timeout)
    elif provider in ("deepseek",):
        return call_deepseek_api(api_key, messages, system, max_tokens, timeout)
    else:
        raise ValueError(f"Proveedor desconocido: {provider}")
