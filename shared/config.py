#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Configuración Compartida
Gestión centralizada de API keys y configuración
"""

import json
import shutil
import threading
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

# ═══════════════════════════════════════════════════════════════════════════════
# RUTAS DE ARCHIVOS
# ═══════════════════════════════════════════════════════════════════════════════

CONFIG_FILE = Path.home() / "studia_ultimate_config.json"
DATA_FILE = Path.home() / "studia_ultimate_data.json"

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN POR DEFECTO
# ═══════════════════════════════════════════════════════════════════════════════

DEFAULT_CONFIG = {
    "api_keys": {
        "claude": "",
        "deepseek": "",
        "replicate": "",
        "elevenlabs": "",
        "fish_audio": "",
        "tavily": "",  # Búsqueda web avanzada
        "youtube": "",  # YouTube Data API (10,000/día gratis)
        "currents": "",  # Currents News API (1,000/día gratis)
    },
    "voice_settings": {
        "elevenlabs_voice_id": "pNInz6obpgDQGcFmaJgB",  # Adam
        "local_voice_path": "",
        "local_voice_model": "",
        "qwen3_model_size": "0.6B",
        "qwen3_default_voice": "Ryan",
        "qwen3_voice_cloning_enabled": False,
        "qwen3_ref_audio_path": "",
        "qwen3_ref_text": "",
    },
    "preferences": {
        "default_provider": "Claude",
        "default_duration": "📺 Video 8-10 Min (YouTube)",
        "default_style": "general",
        "auto_save": True,
        "theme": "dark",
    },
    "paths": {
        "output_folder": "",
        "projects_folder": "",
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# CLASE DE CONFIGURACIÓN
# ═══════════════════════════════════════════════════════════════════════════════

class Config:
    """Gestor de configuración centralizado."""

    _instance = None
    _instance_lock = threading.Lock()
    _save_lock = threading.Lock()
    _config: Dict[str, Any] = {}

    def __new__(cls):
        with cls._instance_lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._load()
        return cls._instance
    
    def _load(self):
        """Carga la configuración desde archivo con manejo robusto de errores."""
        if CONFIG_FILE.exists():
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if not content.strip():
                        raise json.JSONDecodeError("Archivo vacío", content, 0)
                    self._config = json.loads(content)

                # Validar que sea un diccionario
                if not isinstance(self._config, dict):
                    raise ValueError("Config debe ser un diccionario")

                # Merge con defaults para nuevas keys
                self._config = self._merge_defaults(self._config, DEFAULT_CONFIG)

            except json.JSONDecodeError as e:
                print(f"[CONFIG] Error: archivo JSON corrupto ({e}). Creando backup y usando defaults.")
                self._backup_corrupted_file(CONFIG_FILE)
                self._config = DEFAULT_CONFIG.copy()
                self._save()
            except Exception as e:
                print(f"[CONFIG] Error cargando config: {e}. Usando defaults.")
                self._config = DEFAULT_CONFIG.copy()
        else:
            self._config = DEFAULT_CONFIG.copy()
            self._save()

    def _backup_corrupted_file(self, filepath: Path):
        """Crea backup de archivo corrupto antes de sobrescribir."""
        try:
            backup_name = f"{filepath.stem}_corrupted_{datetime.now().strftime('%Y%m%d_%H%M%S')}{filepath.suffix}"
            backup_path = filepath.parent / backup_name
            shutil.copy2(filepath, backup_path)
            print(f"[CONFIG] Backup creado: {backup_path}")
        except Exception as e:
            print(f"[CONFIG] No se pudo crear backup: {e}")
    
    def _merge_defaults(self, config: Dict, defaults: Dict) -> Dict:
        """Mezcla configuración con valores por defecto."""
        result = defaults.copy()
        for key, value in config.items():
            if key in result:
                if isinstance(value, dict) and isinstance(result[key], dict):
                    result[key] = self._merge_defaults(value, result[key])
                else:
                    result[key] = value
            else:
                result[key] = value
        return result
    
    def _save(self):
        """Guarda la configuración en archivo."""
        with self._save_lock:
            try:
                with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                    json.dump(self._config, f, indent=2, ensure_ascii=False)
            except Exception as e:
                print(f"Error guardando config: {e}")
    
    def save(self):
        """Método público para guardar configuración."""
        self._save()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # API KEYS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_api_key(self, service: str) -> str:
        """Obtiene una API key."""
        return self._config.get("api_keys", {}).get(service, "")
    
    def set_api_key(self, service: str, key: str):
        """Establece una API key."""
        if "api_keys" not in self._config:
            self._config["api_keys"] = {}
        self._config["api_keys"][service] = key
        self._save()
    
    @property
    def claude_key(self) -> str:
        return self.get_api_key("claude")
    
    @claude_key.setter
    def claude_key(self, value: str):
        self.set_api_key("claude", value)
    
    @property
    def deepseek_key(self) -> str:
        return self.get_api_key("deepseek")
    
    @deepseek_key.setter
    def deepseek_key(self, value: str):
        self.set_api_key("deepseek", value)
    
    @property
    def replicate_key(self) -> str:
        return self.get_api_key("replicate")
    
    @replicate_key.setter
    def replicate_key(self, value: str):
        self.set_api_key("replicate", value)
    
    @property
    def elevenlabs_key(self) -> str:
        return self.get_api_key("elevenlabs")
    
    @elevenlabs_key.setter
    def elevenlabs_key(self, value: str):
        self.set_api_key("elevenlabs", value)
    
    @property
    def fish_audio_key(self) -> str:
        return self.get_api_key("fish_audio")
    
    @fish_audio_key.setter
    def fish_audio_key(self, value: str):
        self.set_api_key("fish_audio", value)
    
    @property
    def tavily_key(self) -> str:
        return self.get_api_key("tavily")
    
    @tavily_key.setter
    def tavily_key(self, value: str):
        self.set_api_key("tavily", value)
    
    @property
    def youtube_key(self) -> str:
        return self.get_api_key("youtube")
    
    @youtube_key.setter
    def youtube_key(self, value: str):
        self.set_api_key("youtube", value)
    
    @property
    def currents_key(self) -> str:
        return self.get_api_key("currents")
    
    @currents_key.setter
    def currents_key(self, value: str):
        self.set_api_key("currents", value)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # VOZ
    # ═══════════════════════════════════════════════════════════════════════════
    
    @property
    def elevenlabs_voice_id(self) -> str:
        return self._config.get("voice_settings", {}).get("elevenlabs_voice_id", "pNInz6obpgDQGcFmaJgB")
    
    @elevenlabs_voice_id.setter
    def elevenlabs_voice_id(self, value: str):
        if "voice_settings" not in self._config:
            self._config["voice_settings"] = {}
        self._config["voice_settings"]["elevenlabs_voice_id"] = value
        self._save()
    
    @property
    def local_voice_path(self) -> str:
        return self._config.get("voice_settings", {}).get("local_voice_path", "")
    
    @local_voice_path.setter
    def local_voice_path(self, value: str):
        if "voice_settings" not in self._config:
            self._config["voice_settings"] = {}
        self._config["voice_settings"]["local_voice_path"] = value
        self._save()
    
    @property
    def local_voice_model(self) -> str:
        return self._config.get("voice_settings", {}).get("local_voice_model", "")

    @local_voice_model.setter
    def local_voice_model(self, value: str):
        if "voice_settings" not in self._config:
            self._config["voice_settings"] = {}
        self._config["voice_settings"]["local_voice_model"] = value
        self._save()

    # Qwen3-TTS settings
    @property
    def qwen3_model_size(self) -> str:
        return self._config.get("voice_settings", {}).get("qwen3_model_size", "0.6B")

    @qwen3_model_size.setter
    def qwen3_model_size(self, value: str):
        if "voice_settings" not in self._config:
            self._config["voice_settings"] = {}
        self._config["voice_settings"]["qwen3_model_size"] = value
        self._save()

    @property
    def qwen3_default_voice(self) -> str:
        return self._config.get("voice_settings", {}).get("qwen3_default_voice", "Ryan")

    @qwen3_default_voice.setter
    def qwen3_default_voice(self, value: str):
        if "voice_settings" not in self._config:
            self._config["voice_settings"] = {}
        self._config["voice_settings"]["qwen3_default_voice"] = value
        self._save()

    @property
    def qwen3_voice_cloning_enabled(self) -> bool:
        return self._config.get("voice_settings", {}).get("qwen3_voice_cloning_enabled", False)

    @qwen3_voice_cloning_enabled.setter
    def qwen3_voice_cloning_enabled(self, value: bool):
        if "voice_settings" not in self._config:
            self._config["voice_settings"] = {}
        self._config["voice_settings"]["qwen3_voice_cloning_enabled"] = value
        self._save()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PREFERENCIAS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Obtiene una preferencia."""
        return self._config.get("preferences", {}).get(key, default)
    
    def set_preference(self, key: str, value: Any):
        """Establece una preferencia."""
        if "preferences" not in self._config:
            self._config["preferences"] = {}
        self._config["preferences"][key] = value
        self._save()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # RUTAS
    # ═══════════════════════════════════════════════════════════════════════════
    
    @property
    def output_folder(self) -> str:
        return self._config.get("paths", {}).get("output_folder", "")
    
    @output_folder.setter
    def output_folder(self, value: str):
        if "paths" not in self._config:
            self._config["paths"] = {}
        self._config["paths"]["output_folder"] = value
        self._save()
    
    @property
    def projects_folder(self) -> str:
        return self._config.get("paths", {}).get("projects_folder", "")
    
    @projects_folder.setter
    def projects_folder(self, value: str):
        if "paths" not in self._config:
            self._config["paths"] = {}
        self._config["paths"]["projects_folder"] = value
        self._save()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # UTILIDADES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_all(self) -> Dict[str, Any]:
        """Devuelve toda la configuración."""
        return self._config.copy()
    
    def reload(self):
        """Recarga la configuración desde archivo."""
        self._load()
    
    def reset(self):
        """Resetea a valores por defecto."""
        self._config = DEFAULT_CONFIG.copy()
        self._save()


# ═══════════════════════════════════════════════════════════════════════════════
# INSTANCIA GLOBAL
# ═══════════════════════════════════════════════════════════════════════════════

config = Config()


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES DE ACCESO RÁPIDO
# ═══════════════════════════════════════════════════════════════════════════════

def get_claude_key() -> str:
    return config.claude_key

def get_deepseek_key() -> str:
    return config.deepseek_key

def get_replicate_key() -> str:
    return config.replicate_key

def get_elevenlabs_key() -> str:
    return config.elevenlabs_key

def get_elevenlabs_voice_id() -> str:
    return config.elevenlabs_voice_id

def get_tavily_key() -> str:
    return config.tavily_key

def get_youtube_key() -> str:
    return config.youtube_key

def get_currents_key() -> str:
    return config.currents_key

def has_api_key(service: str) -> bool:
    """Verifica si hay una API key configurada."""
    return bool(config.get_api_key(service))
