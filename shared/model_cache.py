#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Sistema de Cache de Modelos
Mantiene modelos IA en memoria para evitar recargas costosas.

Uso:
    from shared.model_cache import ModelCache

    # Obtener modelo (carga si no existe)
    model = ModelCache.get("qwen_tts", lambda: cargar_qwen_tts())

    # Liberar memoria
    ModelCache.clear()
    ModelCache.clear("qwen_tts")  # Solo uno especifico
"""

import threading
import gc
import sys
from typing import Dict, Any, Callable, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACION
# ═══════════════════════════════════════════════════════════════════════════════

# Limite de memoria en GB (aproximado) - si se supera, limpia modelos antiguos
MAX_CACHE_GB = 8.0

# Modelos que nunca se descargan automaticamente
PRIORITY_MODELS = ["edge_tts", "kokoro"]  # Modelos ligeros, mantener siempre

# ═══════════════════════════════════════════════════════════════════════════════
# MODELO EN CACHE
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class CachedModel:
    """Representa un modelo en cache."""
    name: str
    model: Any
    loader: Callable
    loaded_at: datetime = field(default_factory=datetime.now)
    last_used: datetime = field(default_factory=datetime.now)
    use_count: int = 0
    estimated_size_gb: float = 0.0

    def touch(self):
        """Marca el modelo como usado recientemente."""
        self.last_used = datetime.now()
        self.use_count += 1

# ═══════════════════════════════════════════════════════════════════════════════
# CACHE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class ModelCache:
    """
    Cache global de modelos IA.
    Thread-safe singleton para uso en toda la aplicacion.
    """

    _instance = None
    _lock = threading.RLock()
    _models: Dict[str, CachedModel] = {}
    _loading: Dict[str, threading.Event] = {}  # Evita cargas duplicadas

    # Tamanos estimados de modelos comunes (en GB)
    MODEL_SIZES = {
        "qwen_tts_0.6b": 1.5,
        "qwen_tts_1.5b": 3.5,
        "chatterbox": 2.0,
        "kokoro": 0.3,
        "edge_tts": 0.0,  # No usa GPU
        "ltx_video": 8.0,
        "animatediff": 4.0,
        "sdxl": 6.5,
        "flux_schnell": 12.0,
        "ollama_qwen": 10.0,
    }

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def get(cls, name: str, loader: Callable, estimated_size_gb: float = None) -> Any:
        """
        Obtiene un modelo del cache o lo carga si no existe.

        Args:
            name: Identificador unico del modelo
            loader: Funcion que carga el modelo (sin argumentos)
            estimated_size_gb: Tamano estimado en GB (opcional)

        Returns:
            El modelo cargado
        """
        with cls._lock:
            # Si ya esta en cache, devolverlo
            if name in cls._models:
                cls._models[name].touch()
                logger.info(f"[CACHE] Modelo '{name}' obtenido de cache (uso #{cls._models[name].use_count})")
                return cls._models[name].model

            # Verificar si ya se esta cargando (evitar duplicados)
            if name in cls._loading:
                event = cls._loading[name]

        # Si se esta cargando en otro thread, esperar
        if name in cls._loading:
            logger.info(f"[CACHE] Esperando carga de '{name}' en otro thread...")
            cls._loading[name].wait(timeout=300)  # Max 5 min
            with cls._lock:
                if name in cls._models:
                    return cls._models[name].model

        # Cargar el modelo
        with cls._lock:
            cls._loading[name] = threading.Event()

        try:
            logger.info(f"[CACHE] Cargando modelo '{name}'...")

            # Verificar memoria antes de cargar
            size = estimated_size_gb or cls.MODEL_SIZES.get(name, 2.0)
            cls._ensure_memory(size, exclude=name)

            # Cargar modelo
            model = loader()

            # Guardar en cache
            with cls._lock:
                cls._models[name] = CachedModel(
                    name=name,
                    model=model,
                    loader=loader,
                    estimated_size_gb=size
                )
                cls._loading[name].set()
                del cls._loading[name]

            logger.info(f"[CACHE] Modelo '{name}' cargado y cacheado ({size:.1f}GB)")
            return model

        except Exception as e:
            with cls._lock:
                if name in cls._loading:
                    cls._loading[name].set()
                    del cls._loading[name]
            logger.error(f"[CACHE] Error cargando '{name}': {e}")
            raise

    @classmethod
    def has(cls, name: str) -> bool:
        """Verifica si un modelo esta en cache."""
        with cls._lock:
            return name in cls._models

    @classmethod
    def clear(cls, name: str = None, force: bool = False):
        """
        Libera modelos del cache.

        Args:
            name: Modelo especifico a liberar (None = todos)
            force: Si True, libera incluso modelos prioritarios
        """
        with cls._lock:
            if name:
                if name in cls._models:
                    if not force and name in PRIORITY_MODELS:
                        logger.info(f"[CACHE] '{name}' es prioritario, no se libera (usa force=True)")
                        return
                    del cls._models[name]
                    logger.info(f"[CACHE] Modelo '{name}' liberado")
            else:
                # Liberar todos
                to_remove = []
                for n in cls._models:
                    if force or n not in PRIORITY_MODELS:
                        to_remove.append(n)

                for n in to_remove:
                    del cls._models[n]

                logger.info(f"[CACHE] {len(to_remove)} modelos liberados")

        # Forzar limpieza de memoria
        cls._cleanup_memory()

    @classmethod
    def _ensure_memory(cls, needed_gb: float, exclude: str = None):
        """Asegura que hay suficiente memoria liberando modelos antiguos."""
        with cls._lock:
            current_usage = sum(m.estimated_size_gb for n, m in cls._models.items() if n != exclude)

            if current_usage + needed_gb <= MAX_CACHE_GB:
                return  # Hay espacio suficiente

            # Ordenar por ultimo uso (mas antiguos primero)
            models_by_age = sorted(
                [(n, m) for n, m in cls._models.items() if n != exclude and n not in PRIORITY_MODELS],
                key=lambda x: x[1].last_used
            )

            # Liberar hasta tener espacio
            freed = 0.0
            for name, model in models_by_age:
                if current_usage - freed + needed_gb <= MAX_CACHE_GB:
                    break
                freed += model.estimated_size_gb
                del cls._models[name]
                logger.info(f"[CACHE] Auto-liberado '{name}' para hacer espacio ({model.estimated_size_gb:.1f}GB)")

            cls._cleanup_memory()

    @classmethod
    def _cleanup_memory(cls):
        """Limpia memoria de GPU y RAM."""
        gc.collect()

        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                torch.cuda.synchronize()
                logger.info("[CACHE] Memoria CUDA liberada")
        except ImportError:
            pass

    @classmethod
    def status(cls) -> Dict[str, Any]:
        """Devuelve estado actual del cache."""
        with cls._lock:
            models_info = []
            total_size = 0.0

            for name, model in cls._models.items():
                models_info.append({
                    "name": name,
                    "size_gb": model.estimated_size_gb,
                    "use_count": model.use_count,
                    "loaded_at": model.loaded_at.isoformat(),
                    "last_used": model.last_used.isoformat(),
                })
                total_size += model.estimated_size_gb

            return {
                "models_count": len(cls._models),
                "total_size_gb": round(total_size, 2),
                "max_size_gb": MAX_CACHE_GB,
                "models": models_info
            }

    @classmethod
    def list_models(cls) -> List[str]:
        """Lista nombres de modelos en cache."""
        with cls._lock:
            return list(cls._models.keys())


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES DE CONVENIENCIA
# ═══════════════════════════════════════════════════════════════════════════════

def get_cached_model(name: str, loader: Callable, size_gb: float = None) -> Any:
    """Atajo para ModelCache.get()"""
    return ModelCache.get(name, loader, size_gb)

def clear_model_cache(name: str = None):
    """Atajo para ModelCache.clear()"""
    ModelCache.clear(name)

def cache_status() -> Dict[str, Any]:
    """Atajo para ModelCache.status()"""
    return ModelCache.status()


# ═══════════════════════════════════════════════════════════════════════════════
# DECORADOR PARA FUNCIONES DE CARGA
# ═══════════════════════════════════════════════════════════════════════════════

def cached_model(name: str, size_gb: float = None):
    """
    Decorador para cachear el resultado de una funcion de carga de modelo.

    Uso:
        @cached_model("mi_modelo", size_gb=2.0)
        def cargar_mi_modelo():
            return Model.from_pretrained("...")
    """
    def decorator(func: Callable):
        def wrapper(*args, **kwargs):
            # Si hay argumentos, incluirlos en el nombre del cache
            if args or kwargs:
                cache_key = f"{name}_{hash(str(args) + str(sorted(kwargs.items())))}"
            else:
                cache_key = name

            return ModelCache.get(cache_key, lambda: func(*args, **kwargs), size_gb)
        return wrapper
    return decorator


# ═══════════════════════════════════════════════════════════════════════════════
# TEST
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import time

    logging.basicConfig(level=logging.INFO, format='[%(name)s] %(message)s')

    print("=" * 50)
    print("TEST DE MODEL CACHE")
    print("=" * 50)

    # Test 1: Cargar modelo simulado
    def fake_loader():
        print("  [Cargando modelo pesado...]")
        time.sleep(0.5)
        return {"type": "fake_model", "loaded": True}

    print("\n1. Primera carga (debe cargar):")
    model1 = ModelCache.get("test_model", fake_loader, 1.0)
    print(f"   Resultado: {model1}")

    print("\n2. Segunda carga (debe usar cache):")
    model2 = ModelCache.get("test_model", fake_loader, 1.0)
    print(f"   Resultado: {model2}")

    print("\n3. Estado del cache:")
    status = ModelCache.status()
    print(f"   Modelos: {status['models_count']}")
    print(f"   Tamano total: {status['total_size_gb']}GB")

    print("\n4. Limpiar cache:")
    ModelCache.clear()
    print(f"   Modelos restantes: {len(ModelCache.list_models())}")

    print("\n[OK] Test completado")
