#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Predictor Evolutivo - Data Manager
Gestion de datos, importacion CSV/Excel, y operaciones de persistencia.
"""

import csv
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import sys

# Importar modulo de datos compartido
BASE_DIR = Path(__file__).parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

try:
    from shared.predictor_data import (
        load_data, save_data, crear_short_vacio,
        listar_shorts, obtener_short, crear_short, actualizar_short, eliminar_short,
        obtener_pesos_fichas, actualizar_peso_ficha, ajustar_peso_ficha,
        agregar_patron, listar_patrones,
        obtener_estadisticas, buscar_shorts_con_metricas
    )
except ImportError:
    print("[DATA_MANAGER] Error: No se pudo importar shared.predictor_data")
    raise

# Intentar importar canales_data para integracion
try:
    from shared.canales_data import listar_canales, obtener_canal
    CANALES_DISPONIBLE = True
except ImportError:
    CANALES_DISPONIBLE = False
    def listar_canales(): return []
    def obtener_canal(canal_id): return None


# ===============================================================================
# TIPOS DE CONTENIDO
# ===============================================================================

TIPOS_CONTENIDO = [
    "ranking",
    "teoria",
    "revelacion",
    "VS_comparacion",
    "curiosidad",
    "humor",
    "educativo",
    "reaccion",
    "top_lista",
    "explicacion",
    "secreto",
    "prediccion",
    "review",
    "otro"
]

NIVELES_ALCANCE = [
    ("subnicho", "Solo fans especificos (ej: fans de Naruto)"),
    ("nicho", "Fans del genero (ej: fans del anime)"),
    ("general", "Cualquier persona")
]


# ===============================================================================
# OPERACIONES DE SHORTS
# ===============================================================================

class DataManager:
    """Clase para gestionar datos del Predictor Evolutivo."""

    def __init__(self):
        self._canales_cache = None

    def get_canales(self) -> List[Dict]:
        """Obtiene la lista de canales disponibles."""
        if CANALES_DISPONIBLE:
            return listar_canales()
        return []

    def get_canal_info(self, canal_id: str) -> Optional[Dict]:
        """Obtiene informacion de un canal."""
        if CANALES_DISPONIBLE:
            return obtener_canal(canal_id)
        return None

    # ---------------------------------------------------------------------------
    # CRUD Shorts
    # ---------------------------------------------------------------------------

    def crear_nuevo_short(self, titulo: str, canal_id: str = "", canal_nombre: str = "") -> Dict:
        """Crea un nuevo short para tracking."""
        return crear_short(titulo, canal_id, canal_nombre)

    def guardar_datos_pre_publicacion(self, short_id: str, datos: Dict) -> bool:
        """Guarda los datos pre-publicacion de un short."""
        return actualizar_short(short_id, {"pre_publicacion": datos})

    def guardar_prediccion(self, short_id: str, prediccion: Dict) -> bool:
        """Guarda la prediccion del sistema para un short."""
        return actualizar_short(short_id, {"prediccion": prediccion})

    def guardar_datos_post_publicacion(self, short_id: str, datos: Dict) -> bool:
        """Guarda las metricas reales post-publicacion."""
        short = obtener_short(short_id)
        if not short:
            return False

        # Actualizar estado
        updates = {
            "post_publicacion": datos,
            "estado": "con_metricas"
        }
        return actualizar_short(short_id, updates)

    def guardar_analisis_post(self, short_id: str, analisis: Dict) -> bool:
        """Guarda el analisis post-publicacion."""
        return actualizar_short(short_id, {"analisis_post": analisis})

    def marcar_como_publicado(self, short_id: str, url_video: str = "") -> bool:
        """Marca un short como publicado."""
        updates = {
            "estado": "publicado",
            "post_publicacion": {
                "fecha_publicacion": datetime.now().isoformat(),
                "url_video": url_video
            }
        }
        return actualizar_short(short_id, updates)

    def obtener_todos_shorts(self, limite: int = 100) -> List[Dict]:
        """Obtiene todos los shorts."""
        return listar_shorts(limite=limite)

    def obtener_shorts_con_metricas(self) -> List[Dict]:
        """Obtiene solo shorts que tienen metricas reales."""
        return buscar_shorts_con_metricas()

    def eliminar_short(self, short_id: str) -> bool:
        """Elimina un short."""
        return eliminar_short(short_id)

    # ---------------------------------------------------------------------------
    # Estadisticas
    # ---------------------------------------------------------------------------

    def get_estadisticas(self) -> Dict:
        """Obtiene estadisticas generales."""
        return obtener_estadisticas()

    def get_pesos_fichas(self) -> Dict[str, float]:
        """Obtiene los pesos de las fichas."""
        return obtener_pesos_fichas()

    def get_patrones(self) -> List[Dict]:
        """Obtiene los patrones descubiertos."""
        return listar_patrones()

    # ---------------------------------------------------------------------------
    # Importacion CSV
    # ---------------------------------------------------------------------------

    def importar_desde_csv(self, filepath: str) -> Tuple[int, List[str]]:
        """
        Importa shorts desde un archivo CSV.

        Soporta dos formatos:
        1. Formato YouTube Analytics (exportado de YT Studio)
        2. Formato simple personalizado

        Retorna: (cantidad_importados, lista_errores)
        """
        errores = []
        importados = 0

        try:
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                # Detectar delimitador
                sample = f.read(2048)
                f.seek(0)

                # Intentar detectar delimitador
                if '\t' in sample:
                    delimiter = '\t'
                elif ';' in sample and sample.count(';') > sample.count(','):
                    delimiter = ';'
                else:
                    delimiter = ','

                reader = csv.DictReader(f, delimiter=delimiter)

                # Detectar formato por columnas
                fieldnames = reader.fieldnames or []
                es_youtube_analytics = any('Duración media' in f or 'visualizaciones' in f.lower() for f in fieldnames)

                for i, row in enumerate(reader, start=2):  # start=2 porque linea 1 es header
                    try:
                        if es_youtube_analytics:
                            short = self._procesar_fila_youtube_analytics(row, i)
                        else:
                            short = self._procesar_fila_csv(row, i)
                        if short:
                            importados += 1
                    except Exception as e:
                        errores.append(f"Fila {i}: {str(e)}")

        except Exception as e:
            errores.append(f"Error abriendo archivo: {str(e)}")

        return importados, errores

    def _procesar_fila_youtube_analytics(self, row: Dict, fila_num: int) -> Optional[Dict]:
        """
        Procesa una fila del CSV exportado de YouTube Analytics.

        Columnas esperadas (formato YouTube Studio):
        - Contenido / Título del vídeo
        - Hora de publicación del vídeo
        - Duración
        - Duración media de las visualizaciones
        - Porcentaje medio visto (%)
        - Se quedaron viendo (%)
        - Impresiones
        - Porcentaje de clics de las impresiones (%)
        - Visualizaciones
        - Tiempo de visualización (horas)
        - Suscriptores
        - Ingresos estimados (EUR)
        """
        # Normalizar claves (manejar variaciones de nombres, acentos, etc.)
        row_normalized = {}
        for k, v in row.items():
            if k:
                # Normalizar: minusculas, quitar acentos comunes
                key_lower = k.lower().strip()
                key_lower = key_lower.replace('í', 'i').replace('á', 'a').replace('é', 'e').replace('ó', 'o').replace('ú', 'u').replace('ñ', 'n')
                row_normalized[key_lower] = v.strip() if v else ""

        # Buscar titulo (varias posibles columnas)
        titulo = ""
        for key in ["titulo del video", "título del vídeo", "contenido", "title", "video"]:
            key_norm = key.replace('í', 'i').replace('á', 'a').replace('é', 'e').replace('ó', 'o').replace('ú', 'u')
            if key_norm in row_normalized and row_normalized[key_norm]:
                titulo = row_normalized[key_norm]
                break

        # Saltar fila "Total" o filas sin titulo real
        if not titulo or titulo.lower() == "total":
            return None

        # Crear short
        short = crear_short(titulo, "", "")

        # Datos pre-publicacion
        pre_pub = short.get("pre_publicacion", {})
        pre_pub["titulo"] = titulo

        # Parsear duracion (puede venir como "0:45" o "45")
        duracion_str = ""
        for key in ["duracion", "duration"]:
            if key in row_normalized and row_normalized[key]:
                duracion_str = row_normalized[key]
                break
        pre_pub["duracion_estimada"] = self._parse_duracion(duracion_str)

        # Datos post-publicacion (metricas reales de YouTube)
        post_pub = short.get("post_publicacion", {})

        # Duracion media de visualizaciones
        for key in ["duracion media de las visualizaciones", "duracion media", "avg view duration"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["duracion_media"] = self._parse_duracion(row_normalized[key])
                break

        # Porcentaje vieron / retention
        for key in ["se quedaron viendo (%)", "porcentaje medio visto (%)", "retention"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["porcentaje_vieron"] = self._parse_float(row_normalized[key])
                break

        # Impresiones
        for key in ["impresiones", "impressions"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["impresiones"] = self._parse_int(row_normalized[key])
                break

        # CTR
        for key in ["porcentaje de clics de las impresiones (%)", "ctr", "click-through rate"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["ctr"] = self._parse_float(row_normalized[key])
                break

        # Views (pueden venir como total o "visualizaciones interesadas")
        for key in ["visualizaciones", "views", "visualizaciones interesadas"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["views_total"] = self._parse_int(row_normalized[key])
                post_pub["views_7d"] = post_pub["views_total"]  # Asumir como 7d si no hay desglose
                break

        # Suscriptores ganados
        for key in ["suscriptores", "subscribers"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["suscriptores_ganados"] = self._parse_int(row_normalized[key])
                break

        # Ingresos
        for key in ["ingresos estimados (eur)", "ingresos estimados", "estimated revenue", "revenue"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["ingresos"] = self._parse_float(row_normalized[key])
                break

        # Tiempo de visualizacion
        for key in ["tiempo de visualizacion (horas)", "watch time (hours)", "tiempo visualizacion"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["tiempo_visualizacion_horas"] = self._parse_float(row_normalized[key])
                break

        # Usuarios unicos
        for key in ["usuarios unicos", "unique viewers"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["usuarios_unicos"] = self._parse_int(row_normalized[key])
                break

        # ENGAGEMENT - Likes
        for key in ["me gusta", "likes"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["likes"] = self._parse_int(row_normalized[key])
                break

        # Dislikes
        for key in ["no me gusta", "dislikes"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["dislikes"] = self._parse_int(row_normalized[key])
                break

        # Comentarios
        for key in ["comentarios anadidos", "comentarios", "comments"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["comentarios"] = self._parse_int(row_normalized[key])
                break

        # Shares
        for key in ["compartido", "shares", "shared"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["shares"] = self._parse_int(row_normalized[key])
                break

        # Suscriptores ganados
        for key in ["suscriptores ganados", "subscribers gained"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["suscriptores_ganados"] = self._parse_int(row_normalized[key])
                break

        # Suscriptores perdidos
        for key in ["suscriptores perdidos", "subscribers lost"]:
            if key in row_normalized and row_normalized[key]:
                post_pub["suscriptores_perdidos"] = self._parse_int(row_normalized[key])
                break

        # Determinar estado
        tiene_metricas = post_pub.get("views_total", 0) > 0 or post_pub.get("impresiones", 0) > 0
        estado = "con_metricas" if tiene_metricas else "pre_publicacion"

        # Actualizar short
        actualizar_short(short["id"], {
            "pre_publicacion": pre_pub,
            "post_publicacion": post_pub,
            "estado": estado
        })

        return short

    def _parse_duracion(self, value: str) -> int:
        """Parsea duracion en formato MM:SS o segundos."""
        if not value:
            return 0
        value = str(value).strip()
        if ':' in value:
            parts = value.split(':')
            try:
                if len(parts) == 2:  # MM:SS
                    return int(parts[0]) * 60 + int(parts[1])
                elif len(parts) == 3:  # HH:MM:SS
                    return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
            except ValueError:
                return 0
        return self._parse_int(value)

    def _procesar_fila_csv(self, row: Dict, fila_num: int) -> Optional[Dict]:
        """Procesa una fila del CSV y crea un short."""
        # Normalizar claves (minusculas, sin espacios)
        row_normalized = {k.lower().strip().replace(' ', '_'): v.strip() for k, v in row.items() if v}

        titulo = row_normalized.get('titulo', '') or row_normalized.get('title', '')
        if not titulo:
            return None

        # Crear short
        canal_nombre = row_normalized.get('canal', '') or row_normalized.get('channel', '')
        short = crear_short(titulo, "", canal_nombre)

        # Datos pre-publicacion
        pre_pub = short.get("pre_publicacion", {})
        pre_pub["canal_nombre"] = canal_nombre
        pre_pub["nicho"] = row_normalized.get('nicho', '') or row_normalized.get('niche', '')
        pre_pub["tipo_contenido"] = row_normalized.get('tipo_contenido', '') or row_normalized.get('tipo', '') or row_normalized.get('type', '')
        pre_pub["hook"] = row_normalized.get('hook', '')
        pre_pub["duracion_estimada"] = self._parse_int(row_normalized.get('duracion', 0))
        pre_pub["alcance_tema"] = row_normalized.get('alcance', 'nicho')
        pre_pub["notas_pre"] = row_normalized.get('notas', '') or row_normalized.get('notes', '')

        # Datos post-publicacion
        post_pub = short.get("post_publicacion", {})
        post_pub["views_24h"] = self._parse_int(row_normalized.get('views_24h', 0))
        post_pub["views_48h"] = self._parse_int(row_normalized.get('views_48h', 0))
        post_pub["views_7d"] = self._parse_int(row_normalized.get('views_7d', 0))
        post_pub["views_total"] = self._parse_int(row_normalized.get('views_total', 0) or row_normalized.get('views', 0))
        post_pub["porcentaje_vieron"] = self._parse_float(row_normalized.get('retention', 0))
        post_pub["ctr"] = self._parse_float(row_normalized.get('ctr', 0))
        post_pub["impresiones"] = self._parse_int(row_normalized.get('impresiones', 0) or row_normalized.get('impressions', 0))
        post_pub["likes"] = self._parse_int(row_normalized.get('likes', 0))
        post_pub["comentarios"] = self._parse_int(row_normalized.get('comentarios', 0) or row_normalized.get('comments', 0))
        post_pub["shares"] = self._parse_int(row_normalized.get('shares', 0))
        post_pub["duracion_media"] = self._parse_float(row_normalized.get('duracion_media', 0) or row_normalized.get('avg_watch_time', 0))
        post_pub["nivel_alcance_real"] = row_normalized.get('alcance_real', '')

        # Determinar estado
        tiene_metricas = post_pub["views_7d"] > 0 or post_pub["views_total"] > 0
        estado = "con_metricas" if tiene_metricas else "pre_publicacion"

        # Actualizar short
        actualizar_short(short["id"], {
            "pre_publicacion": pre_pub,
            "post_publicacion": post_pub,
            "estado": estado
        })

        return short

    def _parse_int(self, value) -> int:
        """Parsea un valor a entero."""
        if isinstance(value, int):
            return value
        if isinstance(value, str):
            # Remover separadores de miles
            value = value.replace(',', '').replace('.', '').replace(' ', '')
            try:
                return int(value) if value else 0
            except ValueError:
                return 0
        return 0

    def _parse_float(self, value) -> float:
        """Parsea un valor a float."""
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            # Manejar formato europeo (coma como decimal)
            value = value.replace('%', '').strip()
            if ',' in value and '.' not in value:
                value = value.replace(',', '.')
            try:
                return float(value) if value else 0.0
            except ValueError:
                return 0.0
        return 0.0

    # ---------------------------------------------------------------------------
    # Exportacion
    # ---------------------------------------------------------------------------

    def exportar_a_csv(self, filepath: str) -> Tuple[bool, str]:
        """
        Exporta todos los shorts a CSV.
        Retorna: (exito, mensaje)
        """
        try:
            shorts = listar_shorts(limite=10000)

            if not shorts:
                return False, "No hay shorts para exportar"

            # Definir columnas
            columnas = [
                'id', 'fecha_creacion', 'estado',
                'titulo', 'canal', 'nicho', 'tipo_contenido', 'hook', 'duracion', 'alcance',
                'views_24h', 'views_48h', 'views_7d', 'views_total',
                'retention', 'ctr', 'impresiones',
                'likes', 'comentarios', 'shares',
                'prediccion_resultado', 'prediccion_views_min', 'prediccion_views_max',
                'error_prediccion_views', 'notas'
            ]

            with open(filepath, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=columnas)
                writer.writeheader()

                for short in shorts:
                    pre = short.get('pre_publicacion', {})
                    post = short.get('post_publicacion', {})
                    pred = short.get('prediccion', {})
                    anal = short.get('analisis_post', {})

                    fila = {
                        'id': short.get('id', ''),
                        'fecha_creacion': short.get('fecha_creacion', ''),
                        'estado': short.get('estado', ''),
                        'titulo': pre.get('titulo', ''),
                        'canal': pre.get('canal_nombre', ''),
                        'nicho': pre.get('nicho', ''),
                        'tipo_contenido': pre.get('tipo_contenido', ''),
                        'hook': pre.get('hook', ''),
                        'duracion': pre.get('duracion_estimada', 0),
                        'alcance': pre.get('alcance_tema', ''),
                        'views_24h': post.get('views_24h', 0),
                        'views_48h': post.get('views_48h', 0),
                        'views_7d': post.get('views_7d', 0),
                        'views_total': post.get('views_total', 0),
                        'retention': post.get('porcentaje_vieron', 0),
                        'ctr': post.get('ctr', 0),
                        'impresiones': post.get('impresiones', 0),
                        'likes': post.get('likes', 0),
                        'comentarios': post.get('comentarios', 0),
                        'shares': post.get('shares', 0),
                        'prediccion_resultado': pred.get('resultado', ''),
                        'prediccion_views_min': pred.get('views_estimadas', [0, 0])[0],
                        'prediccion_views_max': pred.get('views_estimadas', [0, 0])[1],
                        'error_prediccion_views': anal.get('error_prediccion_views', 0),
                        'notas': pre.get('notas_pre', '')
                    }
                    writer.writerow(fila)

            return True, f"Exportados {len(shorts)} shorts a {filepath}"

        except Exception as e:
            return False, f"Error: {str(e)}"

    # ---------------------------------------------------------------------------
    # Plantilla CSV
    # ---------------------------------------------------------------------------

    def generar_plantilla_csv(self, filepath: str) -> Tuple[bool, str]:
        """Genera un archivo CSV de plantilla con columnas de ejemplo."""
        try:
            columnas = [
                'titulo', 'canal', 'nicho', 'tipo_contenido', 'hook', 'duracion',
                'views_24h', 'views_48h', 'views_7d', 'retention', 'ctr', 'impresiones',
                'likes', 'comentarios', 'shares', 'alcance', 'notas'
            ]

            ejemplo = {
                'titulo': 'Ejemplo: Por que NUNCA deberias hacer esto',
                'canal': 'Mi Canal',
                'nicho': 'anime',
                'tipo_contenido': 'ranking',
                'hook': 'Sabias que esto puede destruir tu canal?',
                'duracion': '45',
                'views_24h': '50000',
                'views_48h': '120000',
                'views_7d': '350000',
                'retention': '72.5',
                'ctr': '8.3',
                'impresiones': '1500000',
                'likes': '15000',
                'comentarios': '800',
                'shares': '200',
                'alcance': 'nicho',
                'notas': 'El hook de pregunta funciono muy bien'
            }

            with open(filepath, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=columnas)
                writer.writeheader()
                writer.writerow(ejemplo)

            return True, f"Plantilla guardada en {filepath}"

        except Exception as e:
            return False, f"Error: {str(e)}"


# Instancia singleton
_data_manager = None


def get_data_manager() -> DataManager:
    """Obtiene la instancia singleton del DataManager."""
    global _data_manager
    if _data_manager is None:
        _data_manager = DataManager()
    return _data_manager
