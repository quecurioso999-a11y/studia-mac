#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Datos Compartidos
Sistema de comunicación entre módulos
"""

import json
import shutil
import threading
import traceback
from pathlib import Path
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime

# ═══════════════════════════════════════════════════════════════════════════════
# ARCHIVO DE DATOS
# ═══════════════════════════════════════════════════════════════════════════════

DATA_FILE = Path.home() / "studia_ultimate_data.json"

# ═══════════════════════════════════════════════════════════════════════════════
# DATOS POR DEFECTO
# ═══════════════════════════════════════════════════════════════════════════════

DEFAULT_DATA = {
    "stats": {
        "guiones_creados": 0,
        "prompts_generados": 0,
        "imagenes_generadas": 0,
        "audios_creados": 0,
        "videos_publicados": 0,
    },
    "guiones": [],           # Lista de guiones guardados
    "proyectos": [],         # Proyectos activos (guion + prompts + imagenes)
    "calendario": [],        # Videos programados
    "canales": {},           # Configuración de canales
    "historial": [],         # Historial de acciones
    "current_workflow": {    # Workflow actual en progreso
        "guion": None,
        "prompts_json": None,
        "imagenes_folder": None,
        "audio_folder": None,
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# CLASE DE DATOS COMPARTIDOS
# ═══════════════════════════════════════════════════════════════════════════════

class SharedData:
    """Gestor de datos compartidos entre módulos."""

    _instance = None
    _instance_lock = threading.Lock()
    _save_lock = threading.Lock()
    _data: Dict[str, Any] = {}
    _callbacks: Dict[str, List[Callable]] = {}

    def __new__(cls):
        with cls._instance_lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._load()
                cls._instance._callbacks = {}
        return cls._instance
    
    def _load(self):
        """Carga datos desde archivo con manejo robusto de errores."""
        if DATA_FILE.exists():
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if not content.strip():
                        raise json.JSONDecodeError("Archivo vacío", content, 0)
                    self._data = json.loads(content)

                # Validar que sea un diccionario
                if not isinstance(self._data, dict):
                    raise ValueError("Data debe ser un diccionario")

                # Merge con defaults
                for key, value in DEFAULT_DATA.items():
                    if key not in self._data:
                        self._data[key] = value

            except json.JSONDecodeError as e:
                print(f"[DATA] Error: archivo JSON corrupto ({e}). Creando backup y usando defaults.")
                self._backup_corrupted_file(DATA_FILE)
                self._data = DEFAULT_DATA.copy()
                self._save()
            except Exception as e:
                print(f"[DATA] Error cargando datos: {e}. Usando defaults.")
                self._data = DEFAULT_DATA.copy()
        else:
            self._data = DEFAULT_DATA.copy()
            self._save()

    def _backup_corrupted_file(self, filepath: Path):
        """Crea backup de archivo corrupto antes de sobrescribir."""
        try:
            backup_name = f"{filepath.stem}_corrupted_{datetime.now().strftime('%Y%m%d_%H%M%S')}{filepath.suffix}"
            backup_path = filepath.parent / backup_name
            shutil.copy2(filepath, backup_path)
            print(f"[DATA] Backup creado: {backup_path}")
        except Exception as e:
            print(f"[DATA] No se pudo crear backup: {e}")
    
    def _save(self):
        """Guarda datos en archivo."""
        with self._save_lock:
            try:
                with open(DATA_FILE, 'w', encoding='utf-8') as f:
                    json.dump(self._data, f, indent=2, ensure_ascii=False, default=str)
            except Exception as e:
                print(f"Error guardando datos: {e}")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # SISTEMA DE CALLBACKS (Para comunicación entre módulos)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def subscribe(self, event: str, callback: Callable):
        """Suscribe un callback a un evento."""
        if event not in self._callbacks:
            self._callbacks[event] = []
        self._callbacks[event].append(callback)
    
    def unsubscribe(self, event: str, callback: Callable):
        """Desuscribe un callback de un evento."""
        if event in self._callbacks and callback in self._callbacks[event]:
            self._callbacks[event].remove(callback)
    
    def emit(self, event: str, data: Any = None):
        """Emite un evento a todos los suscriptores."""
        if event in self._callbacks:
            for callback in self._callbacks[event]:
                try:
                    callback(data)
                except Exception as e:
                    print(f"[DATA] Error en callback '{event}': {e}")
                    traceback.print_exc()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STATS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_stats(self) -> Dict[str, int]:
        """Obtiene todas las estadísticas."""
        return self._data.get("stats", DEFAULT_DATA["stats"]).copy()
    
    def increment_stat(self, stat: str, amount: int = 1):
        """Incrementa una estadística."""
        if "stats" not in self._data:
            self._data["stats"] = DEFAULT_DATA["stats"].copy()
        if stat in self._data["stats"]:
            self._data["stats"][stat] += amount
            self._save()
            self.emit("stats_updated", self._data["stats"])
    
    # ═══════════════════════════════════════════════════════════════════════════
    # WORKFLOW ACTUAL
    # ═══════════════════════════════════════════════════════════════════════════
    
    def set_current_guion(self, guion: str):
        """Establece el guion actual del workflow."""
        self._data["current_workflow"]["guion"] = guion
        self._save()
        self.emit("guion_ready", guion)
    
    def get_current_guion(self) -> Optional[str]:
        """Obtiene el guion actual."""
        return self._data.get("current_workflow", {}).get("guion")
    
    def set_current_prompts(self, prompts_json: Dict):
        """Establece los prompts actuales del workflow."""
        self._data["current_workflow"]["prompts_json"] = prompts_json
        self._save()
        self.emit("prompts_ready", prompts_json)
    
    def get_current_prompts(self) -> Optional[Dict]:
        """Obtiene los prompts actuales."""
        return self._data.get("current_workflow", {}).get("prompts_json")
    
    def set_current_images_folder(self, folder: str):
        """Establece la carpeta de imágenes del workflow."""
        self._data["current_workflow"]["imagenes_folder"] = folder
        self._save()
        self.emit("images_ready", folder)
    
    def get_current_images_folder(self) -> Optional[str]:
        """Obtiene la carpeta de imágenes actual."""
        return self._data.get("current_workflow", {}).get("imagenes_folder")
    
    def set_current_audio_folder(self, folder: str):
        """Establece la carpeta de audios del workflow."""
        self._data["current_workflow"]["audio_folder"] = folder
        self._save()
        self.emit("audio_ready", folder)
    
    def get_current_audio_folder(self) -> Optional[str]:
        """Obtiene la carpeta de audios actual."""
        return self._data.get("current_workflow", {}).get("audio_folder")
    
    def clear_workflow(self):
        """Limpia el workflow actual."""
        self._data["current_workflow"] = DEFAULT_DATA["current_workflow"].copy()
        self._save()
        self.emit("workflow_cleared", None)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # GUIONES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def save_guion(self, titulo: str, contenido: str, config: Dict = None):
        """Guarda un guion."""
        guion = {
            "id": len(self._data.get("guiones", [])) + 1,
            "titulo": titulo,
            "contenido": contenido,
            "config": config or {},
            "fecha": datetime.now().isoformat(),
        }
        if "guiones" not in self._data:
            self._data["guiones"] = []
        self._data["guiones"].append(guion)
        self._save()
        self.increment_stat("guiones_creados")
        return guion
    
    def get_guiones(self) -> List[Dict]:
        """Obtiene todos los guiones."""
        return self._data.get("guiones", [])
    
    def get_guion_by_id(self, id: int) -> Optional[Dict]:
        """Obtiene un guion por ID."""
        for guion in self._data.get("guiones", []):
            if guion.get("id") == id:
                return guion
        return None
    
    def rename_guion(self, id: int, nuevo_titulo: str) -> bool:
        """Renombra un guion."""
        for guion in self._data.get("guiones", []):
            if guion.get("id") == id:
                guion["titulo"] = nuevo_titulo
                guion["fecha_modificacion"] = datetime.now().isoformat()
                self._save()
                return True
        return False
    
    def delete_guion(self, id: int) -> bool:
        """Elimina un guion."""
        guiones = self._data.get("guiones", [])
        for i, guion in enumerate(guiones):
            if guion.get("id") == id:
                del guiones[i]
                self._save()
                return True
        return False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TIMER PERSISTENTE (Para Tracker)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def save_timer_state(self, channel: str, video: str, task: str, 
                         elapsed: float, running: bool, start_time: float = None):
        """Guarda el estado del timer para que persista entre módulos."""
        self._data["timer_state"] = {
            "channel": channel,
            "video": video,
            "task": task,
            "elapsed": elapsed,
            "running": running,
            "start_time": start_time,
            "saved_at": datetime.now().isoformat()
        }
        self._save()
    
    def get_timer_state(self) -> Optional[Dict]:
        """Obtiene el estado guardado del timer."""
        return self._data.get("timer_state")
    
    def clear_timer_state(self):
        """Limpia el estado del timer."""
        if "timer_state" in self._data:
            del self._data["timer_state"]
            self._save()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # SISTEMA DE PROYECTOS CON PASOS (NUEVO)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def create_video_project(self, nombre: str) -> Dict:
        """Crea un nuevo proyecto de video con pasos."""
        proyecto = {
            "id": len(self._data.get("video_projects", [])) + 1,
            "nombre": nombre,
            "fecha_creacion": datetime.now().isoformat(),
            "fecha_modificacion": datetime.now().isoformat(),
            "paso_actual": 1,
            "pasos": {
                "1_idea": {"estado": "pendiente", "datos": {}},
                "2_thumbnail": {"estado": "bloqueado", "datos": {}},
                "3_guion": {"estado": "bloqueado", "datos": {}},
                "4_prompts": {"estado": "bloqueado", "datos": {}},
                "5_video": {"estado": "bloqueado", "datos": {}},
                "6_publicar": {"estado": "bloqueado", "datos": {}}
            }
        }
        if "video_projects" not in self._data:
            self._data["video_projects"] = []
        self._data["video_projects"].append(proyecto)
        self._data["proyecto_activo_id"] = proyecto["id"]
        self._save()
        return proyecto
    
    def get_video_projects(self) -> List[Dict]:
        """Obtiene todos los proyectos de video."""
        return self._data.get("video_projects", [])
    
    def get_active_project(self) -> Optional[Dict]:
        """Obtiene el proyecto activo."""
        active_id = self._data.get("proyecto_activo_id")
        if not active_id:
            return None
        for p in self._data.get("video_projects", []):
            if p["id"] == active_id:
                return p
        return None
    
    def set_active_project(self, project_id: int):
        """Establece el proyecto activo."""
        self._data["proyecto_activo_id"] = project_id
        self._save()
    
    def update_project_step(self, project_id: int, paso: str, estado: str, datos: Dict = None):
        """Actualiza el estado de un paso del proyecto."""
        for p in self._data.get("video_projects", []):
            if p["id"] == project_id:
                if paso in p["pasos"]:
                    p["pasos"][paso]["estado"] = estado
                    if datos:
                        p["pasos"][paso]["datos"].update(datos)
                    p["fecha_modificacion"] = datetime.now().isoformat()
                    
                    # Desbloquear siguiente paso si este se completó
                    if estado == "completado":
                        pasos_orden = ["1_idea", "2_thumbnail", "3_guion", "4_prompts", "5_video", "6_publicar"]
                        idx = pasos_orden.index(paso)
                        if idx < len(pasos_orden) - 1:
                            siguiente = pasos_orden[idx + 1]
                            if p["pasos"][siguiente]["estado"] == "bloqueado":
                                p["pasos"][siguiente]["estado"] = "pendiente"
                            p["paso_actual"] = idx + 2
                    
                    self._save()
                    return True
        return False
    
    def delete_video_project(self, project_id: int) -> bool:
        """Elimina un proyecto de video."""
        projects = self._data.get("video_projects", [])
        for i, p in enumerate(projects):
            if p["id"] == project_id:
                del projects[i]
                if self._data.get("proyecto_activo_id") == project_id:
                    self._data["proyecto_activo_id"] = None
                self._save()
                return True
        return False
    
    def rename_video_project(self, project_id: int, nuevo_nombre: str) -> bool:
        """Renombra un proyecto de video."""
        for p in self._data.get("video_projects", []):
            if p["id"] == project_id:
                p["nombre"] = nuevo_nombre
                p["fecha_modificacion"] = datetime.now().isoformat()
                self._save()
                return True
        return False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROYECTOS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def create_project(self, nombre: str, canal: str = "") -> Dict:
        """Crea un nuevo proyecto."""
        proyecto = {
            "id": len(self._data.get("proyectos", [])) + 1,
            "nombre": nombre,
            "canal": canal,
            "guion": None,
            "prompts_file": None,
            "imagenes_folder": None,
            "audio_folder": None,
            "status": "nuevo",
            "fecha_creacion": datetime.now().isoformat(),
            "fecha_modificacion": datetime.now().isoformat(),
        }
        if "proyectos" not in self._data:
            self._data["proyectos"] = []
        self._data["proyectos"].append(proyecto)
        self._save()
        return proyecto
    
    def update_project(self, project_id: int, updates: Dict):
        """Actualiza un proyecto."""
        for proyecto in self._data.get("proyectos", []):
            if proyecto.get("id") == project_id:
                proyecto.update(updates)
                proyecto["fecha_modificacion"] = datetime.now().isoformat()
                self._save()
                return proyecto
        return None
    
    def get_projects(self) -> List[Dict]:
        """Obtiene todos los proyectos."""
        return self._data.get("proyectos", [])
    
    # ═══════════════════════════════════════════════════════════════════════════
    # CALENDARIO
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_video_to_calendar(self, titulo: str, fecha: str, canal: str, status: str = "Planificado"):
        """Añade un video al calendario."""
        video = {
            "id": len(self._data.get("calendario", [])) + 1,
            "title": titulo,
            "date": fecha,
            "channel": canal,
            "status": status,
            "revenue": "0",
        }
        if "calendario" not in self._data:
            self._data["calendario"] = []
        self._data["calendario"].append(video)
        self._save()
        self.emit("calendar_updated", video)
        return video
    
    def get_calendar(self) -> List[Dict]:
        """Obtiene el calendario."""
        return self._data.get("calendario", [])
    
    def get_videos_by_date(self, date: str) -> List[Dict]:
        """Obtiene videos de una fecha específica."""
        return [v for v in self._data.get("calendario", []) if v.get("date") == date]
    
    def update_video(self, video_id: int, updates: Dict):
        """Actualiza un video en el calendario."""
        for video in self._data.get("calendario", []):
            if video.get("id") == video_id:
                video.update(updates)
                self._save()
                self.emit("calendar_updated", video)
                return video
        return None
    
    # ═══════════════════════════════════════════════════════════════════════════
    # CANALES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_channel(self, nombre: str, config: Dict = None):
        """Añade un canal."""
        if "canales" not in self._data:
            self._data["canales"] = {}
        self._data["canales"][nombre] = config or {
            "buffer": 5,
            "freq": 2,
            "hourly_rate": 15,
        }
        self._save()
    
    def get_channels(self) -> Dict:
        """Obtiene todos los canales."""
        return self._data.get("canales", {})
    
    def get_channel_names(self) -> List[str]:
        """Obtiene nombres de canales."""
        return list(self._data.get("canales", {}).keys())
    
    # ═══════════════════════════════════════════════════════════════════════════
    # HISTORIAL
    # ═══════════════════════════════════════════════════════════════════════════
    
    def log_action(self, modulo: str, accion: str, detalles: str = ""):
        """Registra una acción en el historial."""
        entry = {
            "fecha": datetime.now().isoformat(),
            "modulo": modulo,
            "accion": accion,
            "detalles": detalles,
        }
        if "historial" not in self._data:
            self._data["historial"] = []
        self._data["historial"].append(entry)
        # Mantener solo últimas 500 entradas
        if len(self._data["historial"]) > 500:
            self._data["historial"] = self._data["historial"][-500:]
        self._save()
    
    def get_history(self, limit: int = 50) -> List[Dict]:
        """Obtiene el historial reciente."""
        return self._data.get("historial", [])[-limit:]
    
    # ═══════════════════════════════════════════════════════════════════════════
    # UTILIDADES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_all(self) -> Dict[str, Any]:
        """Devuelve todos los datos."""
        return self._data.copy()
    
    def reload(self):
        """Recarga datos desde archivo."""
        self._load()
    
    def export_to_file(self, filepath: str):
        """Exporta datos a un archivo."""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self._data, f, indent=2, ensure_ascii=False, default=str)
    
    def import_from_file(self, filepath: str):
        """Importa datos desde un archivo."""
        with open(filepath, 'r', encoding='utf-8') as f:
            imported = json.load(f)
            self._data.update(imported)
            self._save()


# ═══════════════════════════════════════════════════════════════════════════════
# INSTANCIA GLOBAL
# ═══════════════════════════════════════════════════════════════════════════════

shared_data = SharedData()


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES DE ACCESO RÁPIDO
# ═══════════════════════════════════════════════════════════════════════════════

def get_stats():
    return shared_data.get_stats()

def set_current_guion(guion: str):
    shared_data.set_current_guion(guion)

def get_current_guion() -> Optional[str]:
    return shared_data.get_current_guion()

def set_current_prompts(prompts: Dict):
    shared_data.set_current_prompts(prompts)

def get_current_prompts() -> Optional[Dict]:
    return shared_data.get_current_prompts()

def subscribe(event: str, callback: Callable):
    shared_data.subscribe(event, callback)

def emit(event: str, data: Any = None):
    shared_data.emit(event, data)
