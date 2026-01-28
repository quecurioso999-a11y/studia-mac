#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Sistema de Gestión de Canales
Almacenamiento y gestión centralizada de canales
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
CANALES_FILE = STUDIA_DIR / "canales.json"

# Lock para thread-safety
_lock = threading.Lock()


def _ensure_dir():
    """Asegura que el directorio de datos existe."""
    STUDIA_DIR.mkdir(parents=True, exist_ok=True)


def _load_canales() -> Dict:
    """Carga los datos de canales desde el archivo JSON."""
    _ensure_dir()
    if CANALES_FILE.exists():
        try:
            with open(CANALES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {"canales": [], "version": "1.0"}
    return {"canales": [], "version": "1.0"}


def _save_canales(data: Dict):
    """Guarda los datos de canales en el archivo JSON."""
    _ensure_dir()
    with _lock:
        with open(CANALES_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


# ═══════════════════════════════════════════════════════════════════════════════
# ESTRUCTURA DE CANAL
# ═══════════════════════════════════════════════════════════════════════════════

def crear_canal_vacio(nombre: str, nicho: str) -> Dict:
    """Crea la estructura de un canal nuevo."""
    return {
        "id": str(uuid.uuid4()),
        "nombre": nombre,
        "nicho": nicho,
        "plataformas": ["youtube"],
        "fecha_creacion": datetime.now().isoformat(),
        "links": {
            "youtube_studio": "",
            "tiktok_creator": "",
            "carpeta_assets": "",
            "notion": "",
            "otros": []
        },
        "workflow": [
            {"paso": 1, "nombre": "Guion", "modulo": "guiones", "prompt_guardado": "", "config": {}},
            {"paso": 2, "nombre": "Imagenes", "modulo": "prompts", "prompt_guardado": "", "config": {}},
            {"paso": 3, "nombre": "Audio", "modulo": "audio", "config": {"voz": "es-ES-AlvaroNeural", "velocidad": "1.0"}},
            {"paso": 4, "nombre": "Video", "modulo": "auto_video", "config": {}},
            {"paso": 5, "nombre": "Publicar", "links": ["youtube"]}
        ],
        "prompts_guardados": {
            "guion_base": "",
            "style_imagenes": "",
            "hook_formula": ""
        },
        "config": {
            "buffer_minimo": 7,
            "frecuencia_publicacion": "diario",
            "mejor_hora": "18:00",
            "idioma": "es"
        },
        "stats": {
            "videos_en_buffer": 0,
            "total_videos_publicados": 0,
            "ingresos_mes": 0.0,
            "horas_invertidas_mes": 0.0,
            "ultimo_video": None
        },
        "notas": ""
    }


# ═══════════════════════════════════════════════════════════════════════════════
# CRUD DE CANALES
# ═══════════════════════════════════════════════════════════════════════════════

def listar_canales() -> List[Dict]:
    """Retorna la lista de todos los canales."""
    data = _load_canales()
    return data.get("canales", [])


def obtener_canal(canal_id: str) -> Optional[Dict]:
    """Obtiene un canal por su ID."""
    canales = listar_canales()
    for canal in canales:
        if canal.get("id") == canal_id:
            return canal
    return None


def obtener_canal_por_nombre(nombre: str) -> Optional[Dict]:
    """Obtiene un canal por su nombre."""
    canales = listar_canales()
    for canal in canales:
        if canal.get("nombre", "").lower() == nombre.lower():
            return canal
    return None


def crear_canal(nombre: str, nicho: str) -> Dict:
    """Crea un nuevo canal y lo guarda."""
    data = _load_canales()
    nuevo_canal = crear_canal_vacio(nombre, nicho)
    data["canales"].append(nuevo_canal)
    _save_canales(data)
    return nuevo_canal


def actualizar_canal(canal_id: str, updates: Dict) -> bool:
    """Actualiza un canal existente."""
    data = _load_canales()
    for i, canal in enumerate(data["canales"]):
        if canal.get("id") == canal_id:
            # Merge updates
            data["canales"][i] = {**canal, **updates}
            data["canales"][i]["id"] = canal_id  # Preservar ID
            _save_canales(data)
            return True
    return False


def eliminar_canal(canal_id: str) -> bool:
    """Elimina un canal."""
    data = _load_canales()
    original_len = len(data["canales"])
    data["canales"] = [c for c in data["canales"] if c.get("id") != canal_id]
    if len(data["canales"]) < original_len:
        _save_canales(data)
        return True
    return False


def clonar_canal(canal_id: str, nuevo_nombre: str, nuevo_nicho: Optional[str] = None) -> Optional[Dict]:
    """Clona un canal existente con nuevo nombre."""
    original = obtener_canal(canal_id)
    if not original:
        return None

    data = _load_canales()
    nuevo_canal = {
        **original,
        "id": str(uuid.uuid4()),
        "nombre": nuevo_nombre,
        "nicho": nuevo_nicho or original.get("nicho", ""),
        "fecha_creacion": datetime.now().isoformat(),
        "links": {
            "youtube_studio": "",
            "tiktok_creator": "",
            "carpeta_assets": "",
            "notion": "",
            "otros": []
        },
        "stats": {
            "videos_en_buffer": 0,
            "total_videos_publicados": 0,
            "ingresos_mes": 0.0,
            "horas_invertidas_mes": 0.0,
            "ultimo_video": None
        }
    }
    data["canales"].append(nuevo_canal)
    _save_canales(data)
    return nuevo_canal


# ═══════════════════════════════════════════════════════════════════════════════
# STATS Y BUFFER
# ═══════════════════════════════════════════════════════════════════════════════

def actualizar_stats(canal_id: str, stats_update: Dict) -> bool:
    """Actualiza las estadisticas de un canal."""
    canal = obtener_canal(canal_id)
    if not canal:
        return False

    stats = canal.get("stats", {})
    stats.update(stats_update)
    return actualizar_canal(canal_id, {"stats": stats})


def incrementar_buffer(canal_id: str, cantidad: int = 1) -> bool:
    """Incrementa el contador de videos en buffer."""
    canal = obtener_canal(canal_id)
    if not canal:
        return False

    stats = canal.get("stats", {})
    stats["videos_en_buffer"] = stats.get("videos_en_buffer", 0) + cantidad
    return actualizar_canal(canal_id, {"stats": stats})


def decrementar_buffer(canal_id: str, cantidad: int = 1) -> bool:
    """Decrementa el contador de videos en buffer (cuando se publica)."""
    canal = obtener_canal(canal_id)
    if not canal:
        return False

    stats = canal.get("stats", {})
    nuevo_valor = max(0, stats.get("videos_en_buffer", 0) - cantidad)
    stats["videos_en_buffer"] = nuevo_valor
    stats["total_videos_publicados"] = stats.get("total_videos_publicados", 0) + cantidad
    stats["ultimo_video"] = datetime.now().isoformat()
    return actualizar_canal(canal_id, {"stats": stats})


def verificar_alertas_buffer() -> List[Dict]:
    """Verifica todos los canales y retorna alertas de buffer bajo."""
    alertas = []
    for canal in listar_canales():
        buffer_actual = canal.get("stats", {}).get("videos_en_buffer", 0)
        buffer_minimo = canal.get("config", {}).get("buffer_minimo", 7)

        if buffer_actual < buffer_minimo:
            urgencia = "critica" if buffer_actual <= 1 else ("alta" if buffer_actual <= 3 else "media")
            alertas.append({
                "canal_id": canal.get("id"),
                "canal_nombre": canal.get("nombre"),
                "buffer_actual": buffer_actual,
                "buffer_minimo": buffer_minimo,
                "faltan": buffer_minimo - buffer_actual,
                "urgencia": urgencia
            })

    # Ordenar por urgencia (critica primero)
    orden_urgencia = {"critica": 0, "alta": 1, "media": 2}
    alertas.sort(key=lambda x: orden_urgencia.get(x["urgencia"], 3))

    return alertas


# ═══════════════════════════════════════════════════════════════════════════════
# PROMPTS GUARDADOS
# ═══════════════════════════════════════════════════════════════════════════════

def guardar_prompt(canal_id: str, nombre_prompt: str, contenido: str) -> bool:
    """Guarda o actualiza un prompt en un canal."""
    canal = obtener_canal(canal_id)
    if not canal:
        return False

    prompts = canal.get("prompts_guardados", {})
    prompts[nombre_prompt] = contenido
    return actualizar_canal(canal_id, {"prompts_guardados": prompts})


def obtener_prompt(canal_id: str, nombre_prompt: str) -> Optional[str]:
    """Obtiene un prompt guardado de un canal."""
    canal = obtener_canal(canal_id)
    if not canal:
        return None
    return canal.get("prompts_guardados", {}).get(nombre_prompt)


def listar_prompts(canal_id: str) -> Dict[str, str]:
    """Lista todos los prompts de un canal."""
    canal = obtener_canal(canal_id)
    if not canal:
        return {}
    return canal.get("prompts_guardados", {})


# ═══════════════════════════════════════════════════════════════════════════════
# LINKS
# ═══════════════════════════════════════════════════════════════════════════════

def actualizar_link(canal_id: str, tipo_link: str, url: str) -> bool:
    """Actualiza un link de un canal."""
    canal = obtener_canal(canal_id)
    if not canal:
        return False

    links = canal.get("links", {})
    links[tipo_link] = url
    return actualizar_canal(canal_id, {"links": links})


def agregar_link_otro(canal_id: str, nombre: str, url: str) -> bool:
    """Agrega un link personalizado."""
    canal = obtener_canal(canal_id)
    if not canal:
        return False

    links = canal.get("links", {})
    otros = links.get("otros", [])
    otros.append({"nombre": nombre, "url": url})
    links["otros"] = otros
    return actualizar_canal(canal_id, {"links": links})


# ═══════════════════════════════════════════════════════════════════════════════
# WORKFLOW
# ═══════════════════════════════════════════════════════════════════════════════

def actualizar_workflow(canal_id: str, workflow: List[Dict]) -> bool:
    """Actualiza el workflow completo de un canal."""
    return actualizar_canal(canal_id, {"workflow": workflow})


def actualizar_paso_workflow(canal_id: str, paso_num: int, updates: Dict) -> bool:
    """Actualiza un paso especifico del workflow."""
    canal = obtener_canal(canal_id)
    if not canal:
        return False

    workflow = canal.get("workflow", [])
    for i, paso in enumerate(workflow):
        if paso.get("paso") == paso_num:
            workflow[i] = {**paso, **updates}
            return actualizar_canal(canal_id, {"workflow": workflow})
    return False


# ═══════════════════════════════════════════════════════════════════════════════
# RENTABILIDAD
# ═══════════════════════════════════════════════════════════════════════════════

def calcular_roi(canal_id: str) -> Dict:
    """Calcula el ROI de un canal."""
    canal = obtener_canal(canal_id)
    if not canal:
        return {"error": "Canal no encontrado"}

    stats = canal.get("stats", {})
    ingresos = stats.get("ingresos_mes", 0.0)
    horas = stats.get("horas_invertidas_mes", 0.0)

    roi_hora = ingresos / horas if horas > 0 else 0

    # Clasificacion automatica
    if roi_hora >= 50:
        estado = "ESCALAR"
        color = "verde"
    elif roi_hora >= 30:
        estado = "MANTENER"
        color = "amarillo"
    else:
        estado = "EVALUAR"
        color = "rojo"

    return {
        "canal_id": canal_id,
        "canal_nombre": canal.get("nombre"),
        "ingresos_mes": ingresos,
        "horas_mes": horas,
        "roi_hora": round(roi_hora, 2),
        "estado": estado,
        "color": color,
        "videos_publicados": stats.get("total_videos_publicados", 0)
    }


def obtener_resumen_rentabilidad() -> Dict:
    """Obtiene un resumen de rentabilidad de todos los canales."""
    canales = listar_canales()

    total_ingresos = 0.0
    total_horas = 0.0
    detalles = []

    for canal in canales:
        roi_data = calcular_roi(canal["id"])
        if "error" not in roi_data:
            total_ingresos += roi_data["ingresos_mes"]
            total_horas += roi_data["horas_mes"]
            detalles.append(roi_data)

    # Ordenar por ROI descendente
    detalles.sort(key=lambda x: x.get("roi_hora", 0), reverse=True)

    roi_total = total_ingresos / total_horas if total_horas > 0 else 0

    return {
        "total_ingresos": round(total_ingresos, 2),
        "total_horas": round(total_horas, 1),
        "roi_promedio": round(roi_total, 2),
        "num_canales": len(canales),
        "detalles": detalles
    }


# ═══════════════════════════════════════════════════════════════════════════════
# HISTORIAL DE VIDEOS
# ═══════════════════════════════════════════════════════════════════════════════

HISTORIAL_FILE = STUDIA_DIR / "historial_videos.json"


def _load_historial() -> Dict:
    """Carga el historial de videos."""
    _ensure_dir()
    if HISTORIAL_FILE.exists():
        try:
            with open(HISTORIAL_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {"videos": [], "version": "1.0"}
    return {"videos": [], "version": "1.0"}


def _save_historial(data: Dict):
    """Guarda el historial de videos."""
    _ensure_dir()
    with _lock:
        with open(HISTORIAL_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


def crear_video(canal_id: str, titulo: str, idea: str = "") -> Dict:
    """
    Crea un nuevo video en el historial de un canal.
    Estados: idea -> guion -> audio -> video -> listo -> publicado
    """
    canal = obtener_canal(canal_id)
    if not canal:
        return {"error": "Canal no encontrado"}

    video = {
        "id": str(uuid.uuid4()),
        "canal_id": canal_id,
        "canal_nombre": canal.get("nombre", ""),
        "titulo": titulo,
        "idea": idea,
        "estado": "idea",
        "fecha_creacion": datetime.now().isoformat(),
        "fecha_actualizacion": datetime.now().isoformat(),
        "contenido": {
            "guion": "",
            "prompts_imagenes": [],
            "audio_path": "",
            "video_path": "",
            "thumbnail_path": ""
        },
        "metadata": {
            "duracion_estimada": "",
            "palabras": 0,
            "notas": ""
        }
    }

    data = _load_historial()
    data["videos"].append(video)
    _save_historial(data)

    return video


def obtener_video(video_id: str) -> Optional[Dict]:
    """Obtiene un video por su ID."""
    data = _load_historial()
    for video in data.get("videos", []):
        if video.get("id") == video_id:
            return video
    return None


def listar_videos_canal(canal_id: str, estado: Optional[str] = None, limite: int = 50) -> List[Dict]:
    """
    Lista los videos de un canal, opcionalmente filtrados por estado.
    Estados: idea, guion, audio, video, listo, publicado
    """
    data = _load_historial()
    videos = [v for v in data.get("videos", []) if v.get("canal_id") == canal_id]

    if estado:
        videos = [v for v in videos if v.get("estado") == estado]

    # Ordenar por fecha de actualización (más recientes primero)
    videos.sort(key=lambda x: x.get("fecha_actualizacion", ""), reverse=True)

    return videos[:limite]


def actualizar_video(video_id: str, updates: Dict) -> bool:
    """Actualiza un video existente."""
    data = _load_historial()
    for i, video in enumerate(data["videos"]):
        if video.get("id") == video_id:
            data["videos"][i] = {**video, **updates}
            data["videos"][i]["id"] = video_id
            data["videos"][i]["fecha_actualizacion"] = datetime.now().isoformat()
            _save_historial(data)
            return True
    return False


def actualizar_estado_video(video_id: str, nuevo_estado: str) -> bool:
    """
    Actualiza el estado de un video.
    Si pasa a 'listo', incrementa el buffer del canal.
    Si pasa a 'publicado', decrementa el buffer.
    """
    video = obtener_video(video_id)
    if not video:
        return False

    estado_anterior = video.get("estado")
    canal_id = video.get("canal_id")

    # Actualizar estado
    result = actualizar_video(video_id, {"estado": nuevo_estado})
    if not result:
        return False

    # Gestionar buffer automáticamente
    if nuevo_estado == "listo" and estado_anterior != "listo":
        # Video completado, añadir al buffer
        incrementar_buffer(canal_id, 1)
    elif nuevo_estado == "publicado" and estado_anterior == "listo":
        # Video publicado, decrementar buffer
        decrementar_buffer(canal_id, 1)

    return True


def guardar_guion_video(video_id: str, guion: str) -> bool:
    """Guarda el guion de un video y actualiza su estado."""
    video = obtener_video(video_id)
    if not video:
        return False

    contenido = video.get("contenido", {})
    contenido["guion"] = guion

    # Contar palabras
    palabras = len(guion.split())
    metadata = video.get("metadata", {})
    metadata["palabras"] = palabras
    metadata["duracion_estimada"] = f"{palabras // 150} min" if palabras > 0 else ""

    return actualizar_video(video_id, {
        "contenido": contenido,
        "metadata": metadata,
        "estado": "guion" if video.get("estado") == "idea" else video.get("estado")
    })


def eliminar_video(video_id: str) -> bool:
    """Elimina un video del historial."""
    data = _load_historial()
    original_len = len(data["videos"])
    data["videos"] = [v for v in data["videos"] if v.get("id") != video_id]
    if len(data["videos"]) < original_len:
        _save_historial(data)
        return True
    return False


def obtener_estadisticas_historial(canal_id: str) -> Dict:
    """Obtiene estadísticas del historial de videos de un canal."""
    videos = listar_videos_canal(canal_id, limite=1000)

    estados = {}
    for video in videos:
        estado = video.get("estado", "idea")
        estados[estado] = estados.get(estado, 0) + 1

    total_palabras = sum(v.get("metadata", {}).get("palabras", 0) for v in videos)

    return {
        "total_videos": len(videos),
        "por_estado": estados,
        "ideas": estados.get("idea", 0),
        "guiones_listos": estados.get("guion", 0),
        "videos_listos": estados.get("listo", 0),
        "publicados": estados.get("publicado", 0),
        "total_palabras": total_palabras
    }


# ═══════════════════════════════════════════════════════════════════════════════
# CANAL ACTIVO (para integración con otros módulos)
# ═══════════════════════════════════════════════════════════════════════════════

_canal_activo = None


def set_canal_activo(canal_id: str):
    """Establece el canal activo actual (para integración con otros módulos)."""
    global _canal_activo
    _canal_activo = canal_id


def get_canal_activo() -> Optional[str]:
    """Obtiene el ID del canal activo."""
    global _canal_activo
    return _canal_activo


def get_canal_activo_info() -> Optional[Dict]:
    """Obtiene la información completa del canal activo."""
    canal_id = get_canal_activo()
    if canal_id:
        return obtener_canal(canal_id)
    return None


# ═══════════════════════════════════════════════════════════════════════════════
# DATOS DE EJEMPLO
# ═══════════════════════════════════════════════════════════════════════════════

def crear_datos_ejemplo():
    """Crea canales de ejemplo para probar el sistema."""
    ejemplos = [
        {
            "nombre": "Naruto Viral ES",
            "nicho": "anime",
            "buffer": 3,
            "buffer_min": 7,
            "ingresos": 850.0,
            "horas": 12.0,
            "videos": 156,
            "prompts": {
                "guion_base": "Eres un experto en Naruto Shippuden. Genera guiones virales que revelen secretos, teorias o datos poco conocidos del anime. Usa un tono energico y misterioso.",
                "style_imagenes": "anime style, naruto shippuden aesthetic, dramatic lighting, epic scene",
                "hook_formula": "X cosa que NADIE te ha contado sobre {tema}..."
            }
        },
        {
            "nombre": "One Piece Facts",
            "nicho": "anime",
            "buffer": 2,
            "buffer_min": 5,
            "ingresos": 620.0,
            "horas": 10.0,
            "videos": 89,
            "prompts": {
                "guion_base": "Experto en One Piece. Genera contenido sobre teorias, Easter eggs y conexiones ocultas en la obra de Oda.",
                "style_imagenes": "one piece manga style, eiichiro oda art, dramatic",
                "hook_formula": "Oda CONFIRMO que {tema}..."
            }
        },
        {
            "nombre": "Historia Random",
            "nicho": "historia",
            "buffer": 8,
            "buffer_min": 7,
            "ingresos": 150.0,
            "horas": 8.0,
            "videos": 45,
            "prompts": {
                "guion_base": "Historiador que cuenta hechos historicos poco conocidos de forma entretenida y dramatica.",
                "style_imagenes": "historical painting, dramatic, renaissance style",
                "hook_formula": "La historia que tu profesor NUNCA te conto..."
            }
        }
    ]

    data = _load_canales()

    for ej in ejemplos:
        # Verificar si ya existe
        existe = any(c.get("nombre") == ej["nombre"] for c in data["canales"])
        if existe:
            continue

        canal = crear_canal_vacio(ej["nombre"], ej["nicho"])
        canal["stats"] = {
            "videos_en_buffer": ej["buffer"],
            "total_videos_publicados": ej["videos"],
            "ingresos_mes": ej["ingresos"],
            "horas_invertidas_mes": ej["horas"],
            "ultimo_video": datetime.now().isoformat()
        }
        canal["config"]["buffer_minimo"] = ej["buffer_min"]
        canal["prompts_guardados"] = ej["prompts"]

        data["canales"].append(canal)

    _save_canales(data)
    return len(ejemplos)


# Inicializar sistema de canales
def inicializar():
    """Inicializa el sistema de canales."""
    _ensure_dir()
    # Los clientes empiezan con hub vacío y crean sus propios canales
    return True
