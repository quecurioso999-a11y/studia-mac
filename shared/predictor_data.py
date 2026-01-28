#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Sistema de Datos del Predictor Evolutivo
Almacenamiento persistente en ~/.studia/predictor_evolutivo.json
"""

import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import threading

# Directorio de datos
STUDIA_DIR = Path.home() / ".studia"
PREDICTOR_FILE = STUDIA_DIR / "predictor_evolutivo.json"

# Lock para thread-safety
_lock = threading.Lock()


def _ensure_dir():
    """Asegura que el directorio de datos existe."""
    STUDIA_DIR.mkdir(parents=True, exist_ok=True)


def _get_default_data() -> Dict:
    """Retorna la estructura de datos por defecto."""
    return {
        "version": "1.0",
        "metadata": {
            "total_shorts": 0,
            "precision_global": 0.0,
            "fecha_inicio": datetime.now().isoformat(),
            "ultima_actualizacion": datetime.now().isoformat()
        },
        "pesos_fichas": {
            "f0_titulo": 1.0,
            "f1_hook": 1.0,
            "f2_retention": 1.0,
            "f3_engagement": 1.0,
            "f4_loop": 1.0,
            "f5_formato": 1.0,
            "f6_originalidad": 1.0,
            "f7_estructura": 1.0
        },
        "shorts": [],
        "patrones_descubiertos": []
    }


def load_data() -> Dict:
    """Carga los datos del predictor desde el archivo JSON."""
    _ensure_dir()
    if PREDICTOR_FILE.exists():
        try:
            with open(PREDICTOR_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Asegurar que tiene todas las claves necesarias
                default = _get_default_data()
                for key in default:
                    if key not in data:
                        data[key] = default[key]
                return data
        except Exception as e:
            print(f"[PREDICTOR_DATA] Error cargando datos: {e}")
            return _get_default_data()
    return _get_default_data()


def save_data(data: Dict):
    """Guarda los datos del predictor en el archivo JSON."""
    _ensure_dir()
    data["metadata"]["ultima_actualizacion"] = datetime.now().isoformat()
    with _lock:
        with open(PREDICTOR_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


# ===============================================================================
# ESTRUCTURA DE UN SHORT
# ===============================================================================

def crear_short_vacio(titulo: str, canal_id: str = "", canal_nombre: str = "") -> Dict:
    """Crea la estructura de un short nuevo para tracking."""
    return {
        "id": str(uuid.uuid4()),
        "fecha_creacion": datetime.now().isoformat(),
        "estado": "pre_publicacion",  # pre_publicacion, publicado, con_metricas

        # Datos PRE-publicacion
        "pre_publicacion": {
            "canal_id": canal_id,
            "canal_nombre": canal_nombre,
            "nicho": "",
            "nicho_especifico": "",
            "tipo_contenido": "",  # ranking, teoria, revelacion, VS, humor, etc.
            "titulo": titulo,
            "titulos_alternativos": [],
            "hook": "",  # Primeros 3 segundos
            "guion": "",
            "duracion_estimada": 0,  # segundos
            "publico_objetivo": "",
            "descripcion_thumbnail": "",
            "alcance_tema": "nicho",  # subnicho, nicho, general
            "notas_pre": ""
        },

        # Prediccion del sistema
        "prediccion": {
            "score_total": 0,
            "resultado": "",  # VIRAL, SOLID-VIRAL, SOLID, AVERAGE, BAJO, FLOP
            "views_estimadas": [0, 0],
            "retention_estimada": 0,
            "fichas": {
                "f0_titulo": {"score": 0, "pasa": False},
                "f1_hook": {"score": 0, "pasa": False},
                "f2_retention": {"score": 0, "pasa": False},
                "f3_engagement": {"score": 0, "pasa": False},
                "f4_loop": {"score": 0, "pasa": False},
                "f5_formato": {"score": 0, "pasa": False},
                "f6_originalidad": {"score": 0, "pasa": False},
                "f7_estructura": {"score": 0, "pasa": False}
            },
            "shorts_similares": []  # IDs de shorts similares encontrados
        },

        # Datos POST-publicacion (metricas reales)
        "post_publicacion": {
            "fecha_publicacion": None,
            "url_video": "",

            # RETENTION (lo mas critico)
            "duracion_media": 0,  # segundos
            "porcentaje_vieron": 0.0,  # ej: 87%
            "porcentaje_saltaron": 0.0,  # ej: 13%

            # ALCANCE DEL TEMA
            "nivel_alcance_real": "",  # subnicho, nicho, general

            # CTR (titulo + miniatura)
            "impresiones": 0,
            "ctr": 0.0,  # %

            # HOOK
            "hook_retention": 0.0,  # % que se quedo
            "hook_skip": 0.0,  # % que salto

            # VIEWS
            "views_24h": 0,
            "views_48h": 0,
            "views_7d": 0,
            "views_total": 0,

            # Engagement
            "likes": 0,
            "comentarios": 0,
            "shares": 0,

            # Notas
            "que_funciono": "",
            "que_fallo": "",
            "notas_post": ""
        },

        # Analisis post-publicacion (generado automaticamente)
        "analisis_post": {
            "error_prediccion_views": 0.0,  # % de error
            "error_prediccion_retention": 0.0,
            "fichas_que_acertaron": [],
            "fichas_que_fallaron": [],
            "aprendizajes": []
        }
    }


# ===============================================================================
# CRUD DE SHORTS
# ===============================================================================

def listar_shorts(limite: int = 100, estado: Optional[str] = None) -> List[Dict]:
    """Lista todos los shorts, opcionalmente filtrados por estado."""
    data = load_data()
    shorts = data.get("shorts", [])

    if estado:
        shorts = [s for s in shorts if s.get("estado") == estado]

    # Ordenar por fecha de creacion (mas recientes primero)
    shorts.sort(key=lambda x: x.get("fecha_creacion", ""), reverse=True)

    return shorts[:limite]


def obtener_short(short_id: str) -> Optional[Dict]:
    """Obtiene un short por su ID."""
    data = load_data()
    for short in data.get("shorts", []):
        if short.get("id") == short_id:
            return short
    return None


def crear_short(titulo: str, canal_id: str = "", canal_nombre: str = "") -> Dict:
    """Crea un nuevo short y lo guarda."""
    data = load_data()
    nuevo_short = crear_short_vacio(titulo, canal_id, canal_nombre)
    data["shorts"].append(nuevo_short)
    data["metadata"]["total_shorts"] = len(data["shorts"])
    save_data(data)
    return nuevo_short


def actualizar_short(short_id: str, updates: Dict) -> bool:
    """Actualiza un short existente."""
    data = load_data()
    for i, short in enumerate(data["shorts"]):
        if short.get("id") == short_id:
            # Merge profundo para sub-diccionarios
            for key, value in updates.items():
                if isinstance(value, dict) and key in short and isinstance(short[key], dict):
                    short[key].update(value)
                else:
                    short[key] = value
            data["shorts"][i] = short
            save_data(data)
            return True
    return False


def eliminar_short(short_id: str) -> bool:
    """Elimina un short."""
    data = load_data()
    original_len = len(data["shorts"])
    data["shorts"] = [s for s in data["shorts"] if s.get("id") != short_id]
    if len(data["shorts"]) < original_len:
        data["metadata"]["total_shorts"] = len(data["shorts"])
        save_data(data)
        return True
    return False


# ===============================================================================
# PESOS DE FICHAS
# ===============================================================================

def obtener_pesos_fichas() -> Dict[str, float]:
    """Obtiene los pesos actuales de las fichas."""
    data = load_data()
    return data.get("pesos_fichas", _get_default_data()["pesos_fichas"])


def actualizar_peso_ficha(nombre_ficha: str, nuevo_peso: float) -> bool:
    """Actualiza el peso de una ficha especifica."""
    data = load_data()
    if nombre_ficha in data["pesos_fichas"]:
        # Limitar entre 0.1 y 3.0
        data["pesos_fichas"][nombre_ficha] = max(0.1, min(3.0, nuevo_peso))
        save_data(data)
        return True
    return False


def ajustar_peso_ficha(nombre_ficha: str, delta: float) -> float:
    """Ajusta el peso de una ficha sumando delta. Retorna el nuevo peso."""
    data = load_data()
    if nombre_ficha in data["pesos_fichas"]:
        peso_actual = data["pesos_fichas"][nombre_ficha]
        nuevo_peso = max(0.1, min(3.0, peso_actual + delta))
        data["pesos_fichas"][nombre_ficha] = nuevo_peso
        save_data(data)
        return nuevo_peso
    return 1.0


def resetear_pesos() -> Dict[str, float]:
    """Resetea todos los pesos a 1.0."""
    data = load_data()
    data["pesos_fichas"] = _get_default_data()["pesos_fichas"]
    save_data(data)
    return data["pesos_fichas"]


# ===============================================================================
# PATRONES DESCUBIERTOS
# ===============================================================================

def agregar_patron(nombre: str, descripcion: str, confianza: float, muestra: int) -> Dict:
    """Agrega un patron descubierto."""
    data = load_data()
    patron = {
        "id": str(uuid.uuid4()),
        "nombre": nombre,
        "descripcion": descripcion,
        "confianza": confianza,
        "muestra": muestra,
        "fecha_descubierto": datetime.now().isoformat()
    }
    data["patrones_descubiertos"].append(patron)
    save_data(data)
    return patron


def listar_patrones() -> List[Dict]:
    """Lista todos los patrones descubiertos."""
    data = load_data()
    return data.get("patrones_descubiertos", [])


def eliminar_patron(patron_id: str) -> bool:
    """Elimina un patron."""
    data = load_data()
    original_len = len(data["patrones_descubiertos"])
    data["patrones_descubiertos"] = [p for p in data["patrones_descubiertos"] if p.get("id") != patron_id]
    if len(data["patrones_descubiertos"]) < original_len:
        save_data(data)
        return True
    return False


# ===============================================================================
# METADATA Y ESTADISTICAS
# ===============================================================================

def obtener_metadata() -> Dict:
    """Obtiene la metadata del predictor."""
    data = load_data()
    return data.get("metadata", {})


def actualizar_precision_global(nueva_precision: float):
    """Actualiza la precision global del predictor."""
    data = load_data()
    data["metadata"]["precision_global"] = nueva_precision
    save_data(data)


def obtener_estadisticas() -> Dict:
    """Obtiene estadisticas generales del predictor."""
    data = load_data()
    shorts = data.get("shorts", [])

    # Contar por estado
    por_estado = {}
    for short in shorts:
        estado = short.get("estado", "desconocido")
        por_estado[estado] = por_estado.get(estado, 0) + 1

    # Contar por resultado de prediccion
    por_resultado = {}
    for short in shorts:
        resultado = short.get("prediccion", {}).get("resultado", "")
        if resultado:
            por_resultado[resultado] = por_resultado.get(resultado, 0) + 1

    # Calcular precision (solo shorts con metricas)
    shorts_con_metricas = [s for s in shorts if s.get("estado") == "con_metricas"]
    precision = 0.0
    if shorts_con_metricas:
        errores = [abs(s.get("analisis_post", {}).get("error_prediccion_views", 0)) for s in shorts_con_metricas]
        precision = 100 - (sum(errores) / len(errores)) if errores else 0

    return {
        "total_shorts": len(shorts),
        "por_estado": por_estado,
        "por_resultado": por_resultado,
        "precision_global": precision,
        "total_patrones": len(data.get("patrones_descubiertos", [])),
        "pesos_fichas": data.get("pesos_fichas", {})
    }


# ===============================================================================
# BUSQUEDA Y FILTRADO
# ===============================================================================

def buscar_shorts_por_canal(canal_id: str) -> List[Dict]:
    """Busca shorts de un canal especifico."""
    data = load_data()
    return [s for s in data.get("shorts", []) if s.get("pre_publicacion", {}).get("canal_id") == canal_id]


def buscar_shorts_por_nicho(nicho: str) -> List[Dict]:
    """Busca shorts de un nicho especifico."""
    data = load_data()
    nicho_lower = nicho.lower()
    return [s for s in data.get("shorts", []) if nicho_lower in s.get("pre_publicacion", {}).get("nicho", "").lower()]


def buscar_shorts_con_metricas() -> List[Dict]:
    """Retorna solo los shorts que tienen metricas reales."""
    return listar_shorts(limite=1000, estado="con_metricas")


def buscar_shorts_similares_por_tipo(tipo_contenido: str) -> List[Dict]:
    """Busca shorts del mismo tipo de contenido."""
    data = load_data()
    return [s for s in data.get("shorts", []) if s.get("pre_publicacion", {}).get("tipo_contenido", "").lower() == tipo_contenido.lower()]
