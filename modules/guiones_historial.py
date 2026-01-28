#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📚 HISTORIAL DE GUIONES + ESTILOS v1.0
Sistema de guardado automático de guiones con métricas
+ Estilos personalizados para el asistente

STUD.I.A ULTIMATE
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import hashlib

# ═══════════════════════════════════════════════════════════════════════════════
# RUTAS DE DATOS
# ═══════════════════════════════════════════════════════════════════════════════

DATA_DIR = Path.home() / ".studia"
HISTORIAL_FILE = DATA_DIR / "historial_guiones.json"
ESTILOS_FILE = DATA_DIR / "estilos_asistente.json"

# Crear directorio si no existe
DATA_DIR.mkdir(exist_ok=True)

# ═══════════════════════════════════════════════════════════════════════════════
# CLASE: HISTORIAL DE GUIONES
# ═══════════════════════════════════════════════════════════════════════════════

class HistorialGuiones:
    """Gestiona el historial de guiones generados con sus configuraciones."""
    
    def __init__(self):
        self.historial = self._cargar()
    
    def _cargar(self) -> Dict:
        """Carga el historial desde el archivo JSON."""
        if HISTORIAL_FILE.exists():
            try:
                with open(HISTORIAL_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {"guiones": [], "version": "1.0"}
    
    def _guardar(self):
        """Guarda el historial en el archivo JSON."""
        with open(HISTORIAL_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.historial, f, ensure_ascii=False, indent=2)
    
    def _generar_id(self, tema: str) -> str:
        """Genera un ID único para el guión."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        hash_corto = hashlib.md5(tema.encode()).hexdigest()[:6]
        return f"{timestamp}_{hash_corto}"
    
    def guardar_guion(self, config: Dict, guion: str, prediccion: Optional[Dict] = None) -> str:
        """
        Guarda un guión generado con toda su configuración.
        
        Args:
            config: Configuración usada (tema, estructura, hook, etc.)
            guion: Texto del guión generado
            prediccion: Predicción del scorer (opcional)
        
        Returns:
            ID del guión guardado
        """
        guion_id = self._generar_id(config.get('tema', 'sin_tema'))
        
        entrada = {
            "id": guion_id,
            "fecha": datetime.now().isoformat(),
            "config": {
                "tema": config.get('tema', ''),
                "nicho": config.get('nicho', ''),
                "estructura": config.get('estructura', ''),
                "hook": config.get('hook', ''),
                "arco": config.get('arco', ''),
                "activador": config.get('activador', ''),
                "cialdini": config.get('cialdini', ''),
                "cliffhanger": config.get('cliffhanger', ''),
                "cta": config.get('cta', ''),
                "titulo": config.get('titulo', ''),
                "duracion": config.get('duracion', ''),
                "tono": config.get('tono', ''),
                "plataforma": config.get('plataforma', ''),
                "objetivo": config.get('objetivo', ''),
                "audiencia": config.get('audiencia', ''),
                "formato": config.get('formato', ''),
                "idioma": config.get('idioma', ''),
                "musica": config.get('musica', ''),
            },
            "guion": guion[:5000],  # Primeros 5000 chars para no hacer archivo enorme
            "palabras": len(guion.split()),
            "prediccion": prediccion,
            "metricas": {
                "views": None,
                "likes": None,
                "comentarios": None,
                "retencion": None,
                "ctr": None,
                "publicado": False,
                "fecha_publicacion": None,
                "url": None,
                "notas": ""
            }
        }
        
        self.historial["guiones"].insert(0, entrada)  # Más reciente primero
        
        # Limitar a últimos 500 guiones
        if len(self.historial["guiones"]) > 500:
            self.historial["guiones"] = self.historial["guiones"][:500]
        
        self._guardar()
        return guion_id
    
    def actualizar_metricas(self, guion_id: str, metricas: Dict) -> bool:
        """Actualiza las métricas de un guión existente."""
        for guion in self.historial["guiones"]:
            if guion["id"] == guion_id:
                guion["metricas"].update(metricas)
                self._guardar()
                return True
        return False
    
    def obtener_guion(self, guion_id: str) -> Optional[Dict]:
        """Obtiene un guión por su ID."""
        for guion in self.historial["guiones"]:
            if guion["id"] == guion_id:
                return guion
        return None
    
    def listar_guiones(self, filtro: Optional[Dict] = None, limite: int = 50) -> List[Dict]:
        """Lista guiones con filtros opcionales."""
        guiones = self.historial["guiones"]
        
        if filtro:
            if filtro.get("nicho"):
                guiones = [g for g in guiones if filtro["nicho"].lower() in g["config"].get("nicho", "").lower()]
            if filtro.get("estructura"):
                guiones = [g for g in guiones if filtro["estructura"] in g["config"].get("estructura", "")]
            if filtro.get("publicado") is not None:
                guiones = [g for g in guiones if g["metricas"]["publicado"] == filtro["publicado"]]
            if filtro.get("con_views"):
                guiones = [g for g in guiones if g["metricas"]["views"] is not None]
        
        return guiones[:limite]
    
    def obtener_mejores(self, metrica: str = "views", limite: int = 10) -> List[Dict]:
        """Obtiene los guiones con mejores métricas."""
        guiones_con_metrica = [
            g for g in self.historial["guiones"] 
            if g["metricas"].get(metrica) is not None
        ]
        return sorted(guiones_con_metrica, key=lambda x: x["metricas"].get(metrica, 0), reverse=True)[:limite]
    
    def obtener_estadisticas(self) -> Dict:
        """Obtiene estadísticas generales del historial."""
        guiones = self.historial["guiones"]
        publicados = [g for g in guiones if g["metricas"]["publicado"]]
        con_views = [g for g in guiones if g["metricas"]["views"] is not None]
        
        return {
            "total_guiones": len(guiones),
            "publicados": len(publicados),
            "con_metricas": len(con_views),
            "views_promedio": sum(g["metricas"]["views"] for g in con_views) / len(con_views) if con_views else 0,
            "mejor_views": max((g["metricas"]["views"] for g in con_views), default=0),
            "estructuras_usadas": self._contar_campo("estructura"),
            "hooks_usados": self._contar_campo("hook"),
            "nichos": self._contar_campo("nicho"),
        }
    
    def _contar_campo(self, campo: str) -> Dict[str, int]:
        """Cuenta frecuencia de valores en un campo."""
        conteo = {}
        for guion in self.historial["guiones"]:
            valor = guion["config"].get(campo, "Sin definir")
            if valor:
                conteo[valor] = conteo.get(valor, 0) + 1
        return dict(sorted(conteo.items(), key=lambda x: x[1], reverse=True)[:10])
    
    def eliminar_guion(self, guion_id: str) -> bool:
        """Elimina un guión del historial."""
        for i, guion in enumerate(self.historial["guiones"]):
            if guion["id"] == guion_id:
                del self.historial["guiones"][i]
                self._guardar()
                return True
        return False


# ═══════════════════════════════════════════════════════════════════════════════
# CLASE: ESTILOS DEL ASISTENTE
# ═══════════════════════════════════════════════════════════════════════════════

class EstilosAsistente:
    """Gestiona los estilos/presets del asistente de configuración."""
    
    # Valores por defecto del sistema
    DEFAULTS_SISTEMA = {
        "objetivo": 2,          # ENTRETENER
        "plataforma": 3,        # YouTube Largo
        "duracion": 5,          # 8-10 Min
        "formato": 0,           # Horizontal
        "tono": 0,              # Conversacional
        "audiencia": 0,         # General
        "nicho": 0,             # Primer nicho
        "idioma": 0,            # Español
        "placeholder": "Ej: Por qué el Madrid gana tantas Champions"
    }
    
    def __init__(self):
        self.data = self._cargar()
    
    def _cargar(self) -> Dict:
        """Carga los estilos desde el archivo JSON."""
        if ESTILOS_FILE.exists():
            try:
                with open(ESTILOS_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {
            "version": "1.0",
            "estilo_defecto": None,  # Nombre del estilo por defecto
            "defaults_asistente": self.DEFAULTS_SISTEMA.copy(),
            "estilos": {}
        }
    
    def _guardar(self):
        """Guarda los estilos en el archivo JSON."""
        with open(ESTILOS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def guardar_estilo(self, nombre: str, config: Dict, hacer_defecto: bool = False) -> bool:
        """
        Guarda un nuevo estilo.
        
        Args:
            nombre: Nombre del estilo (ej: "Mi estilo Naruto")
            config: Configuración completa del asistente
            hacer_defecto: Si True, este será el estilo por defecto
        """
        estilo = {
            "nombre": nombre,
            "fecha_creacion": datetime.now().isoformat(),
            "config": {
                "objetivo": config.get("objetivo", 2),
                "plataforma": config.get("plataforma", 3),
                "duracion": config.get("duracion", 5),
                "formato": config.get("formato", 0),
                "tono": config.get("tono", 0),
                "audiencia": config.get("audiencia", 0),
                "nicho": config.get("nicho", 0),
                "idioma": config.get("idioma", 0),
                "placeholder": config.get("placeholder", ""),
                # Configuraciones adicionales
                "estructura_preferida": config.get("estructura", ""),
                "hook_preferido": config.get("hook", ""),
                "arco_preferido": config.get("arco", ""),
            }
        }
        
        self.data["estilos"][nombre] = estilo
        
        if hacer_defecto:
            self.data["estilo_defecto"] = nombre
        
        self._guardar()
        return True
    
    def obtener_estilo(self, nombre: str) -> Optional[Dict]:
        """Obtiene un estilo por nombre."""
        return self.data["estilos"].get(nombre)
    
    def obtener_estilo_defecto(self) -> Optional[Dict]:
        """Obtiene el estilo marcado como defecto."""
        nombre_defecto = self.data.get("estilo_defecto")
        if nombre_defecto:
            return self.data["estilos"].get(nombre_defecto)
        return None
    
    def obtener_defaults_asistente(self) -> Dict:
        """
        Obtiene los valores por defecto para el asistente.
        Prioriza: estilo_defecto > defaults_asistente > DEFAULTS_SISTEMA
        """
        estilo_defecto = self.obtener_estilo_defecto()
        if estilo_defecto:
            return estilo_defecto.get("config", self.DEFAULTS_SISTEMA)
        return self.data.get("defaults_asistente", self.DEFAULTS_SISTEMA)
    
    def establecer_defecto(self, nombre: str) -> bool:
        """Establece un estilo como defecto."""
        if nombre in self.data["estilos"]:
            self.data["estilo_defecto"] = nombre
            self._guardar()
            return True
        return False
    
    def quitar_defecto(self):
        """Quita el estilo por defecto (vuelve a defaults del sistema)."""
        self.data["estilo_defecto"] = None
        self._guardar()
    
    def guardar_defaults_asistente(self, config: Dict):
        """Guarda los valores por defecto del asistente sin crear un estilo."""
        self.data["defaults_asistente"] = {
            "objetivo": config.get("objetivo", 2),
            "plataforma": config.get("plataforma", 3),
            "duracion": config.get("duracion", 5),
            "formato": config.get("formato", 0),
            "tono": config.get("tono", 0),
            "audiencia": config.get("audiencia", 0),
            "nicho": config.get("nicho", 0),
            "idioma": config.get("idioma", 0),
            "placeholder": config.get("placeholder", "")
        }
        self._guardar()
    
    def listar_estilos(self) -> List[str]:
        """Lista todos los estilos guardados."""
        return list(self.data["estilos"].keys())
    
    def eliminar_estilo(self, nombre: str) -> bool:
        """Elimina un estilo."""
        if nombre in self.data["estilos"]:
            del self.data["estilos"][nombre]
            if self.data["estilo_defecto"] == nombre:
                self.data["estilo_defecto"] = None
            self._guardar()
            return True
        return False


# ═══════════════════════════════════════════════════════════════════════════════
# INSTANCIAS GLOBALES
# ═══════════════════════════════════════════════════════════════════════════════

historial_guiones = HistorialGuiones()
estilos_asistente = EstilosAsistente()


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES DE CONVENIENCIA
# ═══════════════════════════════════════════════════════════════════════════════

def guardar_guion_auto(config: Dict, guion: str, prediccion: Optional[Dict] = None) -> str:
    """Guarda un guión automáticamente."""
    return historial_guiones.guardar_guion(config, guion, prediccion)

def obtener_defaults() -> Dict:
    """Obtiene los defaults del asistente."""
    return estilos_asistente.obtener_defaults_asistente()

def guardar_estilo_rapido(nombre: str, config: Dict, es_defecto: bool = False) -> bool:
    """Guarda un estilo rápidamente."""
    return estilos_asistente.guardar_estilo(nombre, config, es_defecto)


# ═══════════════════════════════════════════════════════════════════════════════
# TEST
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("[TEST] Historial de Guiones")
    print("=" * 50)
    
    # Test guardar guión
    config_test = {
        "tema": "Por qué Itachi es el mejor personaje",
        "nicho": "Anime/Naruto",
        "estructura": "⚡ SHORT",
        "hook": "🤔 Pregunta Curiosa",
    }
    
    guion_id = historial_guiones.guardar_guion(config_test, "Este es un guión de prueba...")
    print(f"[OK] Guion guardado: {guion_id}")

    # Test estadísticas
    stats = historial_guiones.obtener_estadisticas()
    print(f"[STATS] Total guiones: {stats['total_guiones']}")

    # Test estilos
    print("\n[TEST] Test Estilos")
    print("=" * 50)

    estilo_config = {
        "objetivo": 2,
        "plataforma": 0,  # Shorts
        "duracion": 1,    # 60s
        "nicho": 0,
        "placeholder": "Ej: Por qué Itachi mató a su clan"
    }

    estilos_asistente.guardar_estilo("Mi estilo Naruto", estilo_config, hacer_defecto=True)
    print("[OK] Estilo 'Mi estilo Naruto' guardado como defecto")

    defaults = obtener_defaults()
    print(f"[INFO] Defaults actuales: {defaults}")

    print("\n[OK] Tests completados")
