#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Cola de Tareas Global
Sistema centralizado para gestionar tareas en segundo plano de todos los módulos.

USO:
    from shared.task_queue import TaskQueue, TaskStatus

    # Agregar tarea
    task_id = TaskQueue.add("audio", "Generando voz con Edge TTS", metadata={"texto": "..."})

    # Actualizar progreso
    TaskQueue.update(task_id, progress=50, status="Procesando...")

    # Completar
    TaskQueue.complete(task_id, result="/ruta/archivo.wav")

    # Error
    TaskQueue.fail(task_id, "Error de conexión")

    # Obtener todas las tareas activas
    tareas = TaskQueue.get_active()
"""

import threading
import time
from datetime import datetime
from typing import Optional, Dict, List, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import logging

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# ENUMS Y DATACLASSES
# ═══════════════════════════════════════════════════════════════════════════════

class TaskStatus(Enum):
    """Estados posibles de una tarea."""
    PENDING = "pending"         # En espera
    RUNNING = "running"         # En ejecución
    COMPLETED = "completed"     # Completada exitosamente
    FAILED = "failed"           # Falló
    CANCELLED = "cancelled"     # Cancelada por usuario


@dataclass
class Task:
    """Representa una tarea en la cola."""
    id: str
    module: str                 # Módulo origen (audio, video, imagenes, etc.)
    description: str            # Descripción corta
    status: TaskStatus = TaskStatus.PENDING
    progress: float = 0.0       # 0-100
    status_text: str = ""       # Texto de estado actual
    result: Any = None          # Resultado al completar
    error: str = ""             # Mensaje de error si falló
    metadata: Dict = field(default_factory=dict)  # Datos adicionales
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None

    @property
    def duration_seconds(self) -> float:
        """Duración en segundos."""
        if self.started_at is None:
            return 0
        end = self.finished_at or datetime.now()
        return (end - self.started_at).total_seconds()

    @property
    def is_active(self) -> bool:
        """Si la tarea está activa (pending o running)."""
        return self.status in (TaskStatus.PENDING, TaskStatus.RUNNING)

    @property
    def is_finished(self) -> bool:
        """Si la tarea terminó (completed, failed, cancelled)."""
        return self.status in (TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED)

    def to_dict(self) -> dict:
        """Convierte a diccionario para UI."""
        return {
            "id": self.id,
            "module": self.module,
            "description": self.description,
            "status": self.status.value,
            "progress": self.progress,
            "status_text": self.status_text,
            "duration": self.duration_seconds,
            "created": self.created_at.strftime("%H:%M:%S"),
            "is_active": self.is_active,
        }


# ═══════════════════════════════════════════════════════════════════════════════
# COLA DE TAREAS GLOBAL
# ═══════════════════════════════════════════════════════════════════════════════

class TaskQueue:
    """Cola de tareas global thread-safe."""

    _tasks: Dict[str, Task] = {}
    _lock = threading.Lock()
    _counter = 0
    _callbacks: List[Callable] = []  # Callbacks para notificar cambios

    @classmethod
    def add(
        cls,
        module: str,
        description: str,
        metadata: Dict = None
    ) -> str:
        """
        Agrega una nueva tarea a la cola.

        Args:
            module: Nombre del módulo (audio, video, imagenes, guiones, prompts)
            description: Descripción corta de la tarea
            metadata: Datos adicionales opcionales

        Returns:
            ID único de la tarea
        """
        with cls._lock:
            cls._counter += 1
            task_id = f"{module}_{cls._counter}_{int(time.time())}"

            task = Task(
                id=task_id,
                module=module,
                description=description,
                metadata=metadata or {}
            )

            cls._tasks[task_id] = task
            logger.info(f"Tarea añadida: {task_id} - {description}")

        cls._notify_change(task_id, "added")
        return task_id

    @classmethod
    def start(cls, task_id: str, status_text: str = "Iniciando..."):
        """Marca una tarea como iniciada."""
        with cls._lock:
            if task_id in cls._tasks:
                task = cls._tasks[task_id]
                task.status = TaskStatus.RUNNING
                task.status_text = status_text
                task.started_at = datetime.now()
                logger.info(f"Tarea iniciada: {task_id}")

        cls._notify_change(task_id, "started")

    @classmethod
    def update(
        cls,
        task_id: str,
        progress: float = None,
        status_text: str = None,
        metadata: Dict = None
    ):
        """
        Actualiza el progreso de una tarea.

        Args:
            task_id: ID de la tarea
            progress: Progreso 0-100 (opcional)
            status_text: Texto de estado (opcional)
            metadata: Datos adicionales a mergear (opcional)
        """
        with cls._lock:
            if task_id not in cls._tasks:
                return

            task = cls._tasks[task_id]

            if progress is not None:
                task.progress = max(0, min(100, progress))

            if status_text is not None:
                task.status_text = status_text

            if metadata:
                task.metadata.update(metadata)

        cls._notify_change(task_id, "updated")

    @classmethod
    def complete(cls, task_id: str, result: Any = None):
        """
        Marca una tarea como completada.

        Args:
            task_id: ID de la tarea
            result: Resultado (ej: ruta de archivo generado)
        """
        with cls._lock:
            if task_id not in cls._tasks:
                return

            task = cls._tasks[task_id]
            task.status = TaskStatus.COMPLETED
            task.progress = 100
            task.status_text = "Completado"
            task.result = result
            task.finished_at = datetime.now()
            logger.info(f"Tarea completada: {task_id} ({task.duration_seconds:.1f}s)")

        cls._notify_change(task_id, "completed")

    @classmethod
    def fail(cls, task_id: str, error: str):
        """
        Marca una tarea como fallida.

        Args:
            task_id: ID de la tarea
            error: Mensaje de error
        """
        with cls._lock:
            if task_id not in cls._tasks:
                return

            task = cls._tasks[task_id]
            task.status = TaskStatus.FAILED
            task.status_text = "Error"
            task.error = error
            task.finished_at = datetime.now()
            logger.error(f"Tarea fallida: {task_id} - {error}")

        cls._notify_change(task_id, "failed")

    @classmethod
    def cancel(cls, task_id: str):
        """Cancela una tarea."""
        with cls._lock:
            if task_id not in cls._tasks:
                return

            task = cls._tasks[task_id]
            if task.is_active:
                task.status = TaskStatus.CANCELLED
                task.status_text = "Cancelado"
                task.finished_at = datetime.now()
                logger.info(f"Tarea cancelada: {task_id}")

        cls._notify_change(task_id, "cancelled")

    @classmethod
    def get(cls, task_id: str) -> Optional[Task]:
        """Obtiene una tarea por ID."""
        with cls._lock:
            return cls._tasks.get(task_id)

    @classmethod
    def get_active(cls) -> List[Task]:
        """Obtiene todas las tareas activas (pending o running)."""
        with cls._lock:
            return [t for t in cls._tasks.values() if t.is_active]

    @classmethod
    def get_by_module(cls, module: str) -> List[Task]:
        """Obtiene tareas de un módulo específico."""
        with cls._lock:
            return [t for t in cls._tasks.values() if t.module == module]

    @classmethod
    def get_recent(cls, limit: int = 10) -> List[Task]:
        """Obtiene las tareas más recientes."""
        with cls._lock:
            tasks = sorted(cls._tasks.values(), key=lambda t: t.created_at, reverse=True)
            return tasks[:limit]

    @classmethod
    def clear_finished(cls, older_than_seconds: int = 3600):
        """
        Limpia tareas terminadas más antiguas que X segundos.
        Por defecto: 1 hora.
        """
        now = datetime.now()
        to_remove = []

        with cls._lock:
            for task_id, task in cls._tasks.items():
                if task.is_finished and task.finished_at:
                    age = (now - task.finished_at).total_seconds()
                    if age > older_than_seconds:
                        to_remove.append(task_id)

            for task_id in to_remove:
                del cls._tasks[task_id]

        if to_remove:
            logger.info(f"Limpiadas {len(to_remove)} tareas antiguas")

    @classmethod
    def register_callback(cls, callback: Callable):
        """
        Registra un callback para notificaciones de cambios.

        El callback recibe: (task_id, event_type)
        event_type: "added", "started", "updated", "completed", "failed", "cancelled"
        """
        with cls._lock:
            cls._callbacks.append(callback)

    @classmethod
    def unregister_callback(cls, callback: Callable):
        """Elimina un callback registrado."""
        with cls._lock:
            if callback in cls._callbacks:
                cls._callbacks.remove(callback)

    @classmethod
    def _notify_change(cls, task_id: str, event_type: str):
        """Notifica a los callbacks registrados."""
        callbacks = cls._callbacks.copy()
        for cb in callbacks:
            try:
                cb(task_id, event_type)
            except Exception as e:
                logger.error(f"Error en callback de TaskQueue: {e}")

    @classmethod
    def get_summary(cls) -> Dict[str, Any]:
        """Obtiene un resumen del estado de la cola."""
        with cls._lock:
            tasks = list(cls._tasks.values())

        active = [t for t in tasks if t.is_active]
        completed = [t for t in tasks if t.status == TaskStatus.COMPLETED]
        failed = [t for t in tasks if t.status == TaskStatus.FAILED]

        return {
            "total": len(tasks),
            "active": len(active),
            "completed": len(completed),
            "failed": len(failed),
            "active_by_module": {
                module: len([t for t in active if t.module == module])
                for module in set(t.module for t in active)
            }
        }


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES DE CONVENIENCIA
# ═══════════════════════════════════════════════════════════════════════════════

def task_add(module: str, description: str, **metadata) -> str:
    """Forma corta de añadir tarea."""
    return TaskQueue.add(module, description, metadata)

def task_update(task_id: str, progress: float = None, status: str = None):
    """Forma corta de actualizar tarea."""
    TaskQueue.update(task_id, progress=progress, status_text=status)

def task_complete(task_id: str, result: Any = None):
    """Forma corta de completar tarea."""
    TaskQueue.complete(task_id, result)

def task_fail(task_id: str, error: str):
    """Forma corta de fallar tarea."""
    TaskQueue.fail(task_id, error)


# ═══════════════════════════════════════════════════════════════════════════════
# DECORADOR PARA TRACKING AUTOMATICO
# ═══════════════════════════════════════════════════════════════════════════════

def tracked_task(module: str, description: str = None):
    """
    Decorador para trackear automáticamente funciones como tareas.

    Uso:
        @tracked_task("audio", "Generando audio")
        def generar_audio(texto):
            ...
            return ruta_archivo
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            desc = description or func.__name__
            task_id = TaskQueue.add(module, desc)
            TaskQueue.start(task_id)

            try:
                result = func(*args, **kwargs)
                TaskQueue.complete(task_id, result)
                return result
            except Exception as e:
                TaskQueue.fail(task_id, str(e))
                raise

        return wrapper
    return decorator


# ═══════════════════════════════════════════════════════════════════════════════
# TEST
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 50)
    print("TEST TASK QUEUE")
    print("=" * 50)

    # Test básico
    task_id = TaskQueue.add("audio", "Generando voz con Edge TTS")
    print(f"Tarea creada: {task_id}")

    TaskQueue.start(task_id, "Conectando a Microsoft...")
    time.sleep(0.5)

    TaskQueue.update(task_id, progress=30, status_text="Procesando texto...")
    time.sleep(0.5)

    TaskQueue.update(task_id, progress=70, status_text="Generando audio...")
    time.sleep(0.5)

    TaskQueue.complete(task_id, "/ruta/archivo.wav")

    # Ver resumen
    print("\nResumen:")
    print(TaskQueue.get_summary())

    # Ver tarea
    task = TaskQueue.get(task_id)
    if task:
        print(f"\nTarea: {task.to_dict()}")
        print(f"Duración: {task.duration_seconds:.2f}s")

    # Test con decorador
    @tracked_task("video", "Test de video")
    def proceso_test():
        time.sleep(0.2)
        return "OK"

    resultado = proceso_test()
    print(f"\nResultado decorador: {resultado}")

    # Ver todas las tareas
    print("\nTareas recientes:")
    for t in TaskQueue.get_recent():
        print(f"  - {t.module}: {t.description} [{t.status.value}]")
