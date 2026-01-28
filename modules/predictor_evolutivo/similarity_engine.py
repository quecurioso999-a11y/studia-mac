#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Predictor Evolutivo - Similarity Engine
Motor de similitud para encontrar shorts parecidos en el historial.
Funciona en modo local (sin API) y con IA (Claude/DeepSeek).
"""

import re
import math
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import sys
from collections import Counter

BASE_DIR = Path(__file__).parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

try:
    from shared.predictor_data import buscar_shorts_con_metricas, listar_shorts
except ImportError:
    print("[SIMILARITY_ENGINE] Error importando predictor_data")
    raise

# Intentar importar API client
try:
    from shared.api_client import call_claude_api, call_deepseek_api
    from shared.config import get_claude_key, get_deepseek_key
    API_DISPONIBLE = True
except ImportError:
    API_DISPONIBLE = False
    def call_claude_api(*args, **kwargs): return None, None, None
    def call_deepseek_api(*args, **kwargs): return None, None, None
    def get_claude_key(): return None
    def get_deepseek_key(): return None


# ===============================================================================
# STOPWORDS EN ESPAÑOL
# ===============================================================================

STOPWORDS_ES = {
    "el", "la", "los", "las", "un", "una", "unos", "unas",
    "de", "del", "en", "con", "por", "para", "a", "al",
    "que", "y", "o", "pero", "si", "no", "como", "mas", "sin",
    "es", "son", "fue", "era", "ser", "estar", "tiene", "tienen",
    "este", "esta", "estos", "estas", "ese", "esa", "esos", "esas",
    "muy", "mucho", "poco", "todo", "nada", "algo", "quien",
    "se", "lo", "le", "me", "te", "nos",
    "su", "sus", "mi", "mis", "tu", "tus"
}


class SimilarityEngine:
    """Motor de similitud para encontrar shorts parecidos."""

    def __init__(self):
        self._cache_shorts = None
        self._cache_timestamp = None

    def _get_shorts_cache(self) -> List[Dict]:
        """Obtiene shorts con cache simple."""
        # Recargar cada vez por ahora (podria optimizarse)
        return buscar_shorts_con_metricas()

    # ---------------------------------------------------------------------------
    # SIMILITUD LOCAL (SIN API)
    # ---------------------------------------------------------------------------

    def buscar_similares_local(self, datos_short: Dict, limite: int = 5) -> List[Dict]:
        """
        Busca shorts similares usando similitud local (palabras, caracteristicas).
        No requiere API.

        Args:
            datos_short: Dict con titulo, hook, nicho, tipo_contenido
            limite: Cantidad maxima de resultados

        Returns:
            Lista de dicts con short_id, similitud, metricas
        """
        shorts_historial = self._get_shorts_cache()
        if not shorts_historial:
            return []

        titulo_nuevo = datos_short.get("titulo", "")
        hook_nuevo = datos_short.get("hook", "")
        nicho_nuevo = datos_short.get("nicho", "").lower()
        tipo_nuevo = datos_short.get("tipo_contenido", "").lower()

        resultados = []

        for short in shorts_historial:
            pre_pub = short.get("pre_publicacion", {})
            post_pub = short.get("post_publicacion", {})

            # Solo considerar shorts PUBLICADOS (>= 1000 views)
            views_total = post_pub.get("views_total", 0) or post_pub.get("views_7d", 0)
            if views_total < 1000:
                continue

            titulo_hist = pre_pub.get("titulo", "")
            hook_hist = pre_pub.get("hook", "")
            nicho_hist = pre_pub.get("nicho", "").lower()
            tipo_hist = pre_pub.get("tipo_contenido", "").lower()

            # Calcular similitud por componentes
            sim_titulo = self._similitud_texto(titulo_nuevo, titulo_hist)
            sim_hook = self._similitud_texto(hook_nuevo, hook_hist) if hook_nuevo and hook_hist else 0.0
            sim_nicho = 1.0 if nicho_nuevo and nicho_nuevo == nicho_hist else 0.0
            sim_tipo = 1.0 if tipo_nuevo and tipo_nuevo == tipo_hist else 0.0

            # Ponderacion adaptativa: si no hay hooks, titulo tiene mas peso
            if hook_nuevo and hook_hist:
                # Ambos tienen hook: ponderacion normal
                similitud_total = (
                    sim_titulo * 0.35 +
                    sim_hook * 0.35 +
                    sim_nicho * 0.15 +
                    sim_tipo * 0.15
                )
            else:
                # Sin hooks: titulo es lo principal
                similitud_total = (
                    sim_titulo * 0.70 +
                    sim_nicho * 0.15 +
                    sim_tipo * 0.15
                )

            if similitud_total > 0.08:  # Umbral muy bajo para maximizar similares
                resultados.append({
                    "short_id": short.get("id"),
                    "titulo": titulo_hist,
                    "similitud": round(similitud_total, 3),
                    "similitud_titulo": round(sim_titulo, 3),
                    "similitud_hook": round(sim_hook, 3),
                    "mismo_nicho": sim_nicho > 0,
                    "mismo_tipo": sim_tipo > 0,
                    "metricas": {
                        "views_7d": post_pub.get("views_7d", 0) or post_pub.get("views_total", 0),
                        "views_total": post_pub.get("views_total", 0) or post_pub.get("views_7d", 0),
                        "retention": post_pub.get("porcentaje_vieron", 0),
                        "ctr": post_pub.get("ctr", 0)
                    }
                })

        # Ordenar por similitud
        resultados.sort(key=lambda x: x["similitud"], reverse=True)

        return resultados[:limite]

    def _similitud_texto(self, texto1: str, texto2: str) -> float:
        """
        Calcula similitud entre dos textos usando Jaccard sobre palabras.
        """
        if not texto1 or not texto2:
            return 0.0

        # Tokenizar y limpiar
        palabras1 = self._tokenizar(texto1)
        palabras2 = self._tokenizar(texto2)

        if not palabras1 or not palabras2:
            return 0.0

        # Jaccard similarity
        set1 = set(palabras1)
        set2 = set(palabras2)

        interseccion = len(set1 & set2)
        union = len(set1 | set2)

        return interseccion / union if union > 0 else 0.0

    def _tokenizar(self, texto: str) -> List[str]:
        """Tokeniza texto, elimina stopwords y normaliza."""
        # Convertir a minusculas y eliminar caracteres especiales
        texto = texto.lower()
        texto = re.sub(r'[^\w\sáéíóúñü]', ' ', texto)

        # Split y filtrar
        palabras = texto.split()
        palabras = [p for p in palabras if p not in STOPWORDS_ES and len(p) > 2]

        return palabras

    # ---------------------------------------------------------------------------
    # SIMILITUD CON IA (OPCIONAL)
    # ---------------------------------------------------------------------------

    def buscar_similares_ia(self, datos_short: Dict, limite: int = 5) -> List[Dict]:
        """
        Busca shorts similares usando IA para analisis semantico.
        Requiere API de Claude o DeepSeek.

        Returns lista similar a buscar_similares_local, o None si no hay API.
        """
        if not API_DISPONIBLE:
            return None

        claude_key = get_claude_key()
        deepseek_key = get_deepseek_key()

        if not claude_key and not deepseek_key:
            return None

        # Obtener historial para el prompt
        shorts_historial = self._get_shorts_cache()
        if not shorts_historial:
            return None

        # Construir resumen del historial
        historial_resumen = []
        for short in shorts_historial[:30]:  # Limitar para no exceder tokens
            pre_pub = short.get("pre_publicacion", {})
            post_pub = short.get("post_publicacion", {})
            historial_resumen.append({
                "id": short.get("id"),
                "titulo": pre_pub.get("titulo", ""),
                "hook": pre_pub.get("hook", "")[:100],
                "nicho": pre_pub.get("nicho", ""),
                "tipo": pre_pub.get("tipo_contenido", ""),
                "views_7d": post_pub.get("views_7d", 0),
                "retention": post_pub.get("porcentaje_vieron", 0)
            })

        prompt = f"""Eres un experto en analisis de contenido viral.

NUEVO SHORT A ANALIZAR:
- Titulo: {datos_short.get('titulo', '')}
- Hook: {datos_short.get('hook', '')}
- Nicho: {datos_short.get('nicho', '')}
- Tipo: {datos_short.get('tipo_contenido', '')}

HISTORIAL DE SHORTS (con metricas reales):
{self._format_historial_para_prompt(historial_resumen)}

TAREA:
Encuentra los {limite} shorts del historial MAS SIMILARES al nuevo short.
Considera similitud semantica, no solo palabras exactas.
Busca patrones similares de hook, estructura de titulo, y tipo de contenido.

Responde SOLO con JSON:
```json
[
  {{"id": "id_del_short", "similitud": 0.85, "razon": "Ambos usan hook de pregunta controversial sobre el mismo tema"}}
]
```"""

        try:
            if claude_key:
                response, _, _ = call_claude_api(
                    api_key=claude_key,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=1000,
                    timeout=30
                )
            elif deepseek_key:
                response, _, _ = call_deepseek_api(
                    api_key=deepseek_key,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=1000,
                    timeout=30
                )
            else:
                return None

            # Parsear respuesta
            import json
            match = re.search(r'\[.*\]', response, re.DOTALL)
            if match:
                similares_ia = json.loads(match.group())

                # Enriquecer con metricas
                resultados = []
                for sim in similares_ia:
                    short_id = sim.get("id")
                    for short in shorts_historial:
                        if short.get("id") == short_id:
                            post_pub = short.get("post_publicacion", {})
                            resultados.append({
                                "short_id": short_id,
                                "titulo": short.get("pre_publicacion", {}).get("titulo", ""),
                                "similitud": sim.get("similitud", 0),
                                "razon_ia": sim.get("razon", ""),
                                "metricas": {
                                    "views_7d": post_pub.get("views_7d", 0),
                                    "retention": post_pub.get("porcentaje_vieron", 0),
                                    "ctr": post_pub.get("ctr", 0)
                                }
                            })
                            break

                return resultados

        except Exception as e:
            print(f"[SIMILARITY_ENGINE] Error en busqueda IA: {e}")

        return None

    def _format_historial_para_prompt(self, historial: List[Dict]) -> str:
        """Formatea historial para el prompt de IA."""
        lines = []
        for i, short in enumerate(historial, 1):
            lines.append(f"{i}. [{short['id'][:8]}] \"{short['titulo']}\" | {short['nicho']}/{short['tipo']} | {short['views_7d']:,} views")
        return "\n".join(lines)

    # ---------------------------------------------------------------------------
    # BUSQUEDA COMBINADA
    # ---------------------------------------------------------------------------

    def buscar_similares(self, datos_short: Dict, limite: int = 5, usar_ia: bool = False) -> Tuple[List[Dict], str]:
        """
        Busca shorts similares usando el metodo apropiado.

        Args:
            datos_short: Datos del nuevo short
            limite: Cantidad maxima de resultados
            usar_ia: Si True, intenta usar IA primero

        Returns:
            Tuple de (lista_resultados, metodo_usado)
        """
        if usar_ia and API_DISPONIBLE:
            resultados_ia = self.buscar_similares_ia(datos_short, limite)
            if resultados_ia:
                return resultados_ia, "ia"

        # Fallback a local
        resultados_local = self.buscar_similares_local(datos_short, limite)
        return resultados_local, "local"

    # ---------------------------------------------------------------------------
    # ANALISIS DE SIMILITUD
    # ---------------------------------------------------------------------------

    def analizar_rendimiento_similares(self, similares: List[Dict]) -> Dict:
        """
        Analiza el rendimiento de los shorts similares encontrados.
        Retorna estadisticas utiles para prediccion.
        """
        if not similares:
            return {}

        views = [s["metricas"]["views_7d"] for s in similares if s["metricas"]["views_7d"] > 0]
        retentions = [s["metricas"]["retention"] for s in similares if s["metricas"]["retention"] > 0]
        ctrs = [s["metricas"]["ctr"] for s in similares if s["metricas"]["ctr"] > 0]

        analisis = {
            "cantidad_similares": len(similares),
            "similitud_promedio": sum(s["similitud"] for s in similares) / len(similares),
        }

        if views:
            analisis["views"] = {
                "min": min(views),
                "max": max(views),
                "promedio": sum(views) / len(views),
                "mediana": sorted(views)[len(views) // 2]
            }

        if retentions:
            analisis["retention"] = {
                "min": min(retentions),
                "max": max(retentions),
                "promedio": sum(retentions) / len(retentions)
            }

        if ctrs:
            analisis["ctr"] = {
                "min": min(ctrs),
                "max": max(ctrs),
                "promedio": sum(ctrs) / len(ctrs)
            }

        return analisis

    def generar_prediccion_basada_en_similares(self, similares: List[Dict]) -> Dict:
        """
        Genera una prediccion basada en el rendimiento de shorts similares.
        """
        analisis = self.analizar_rendimiento_similares(similares)
        if not analisis or "views" not in analisis:
            return {}

        views_data = analisis["views"]

        # Usar percentiles para el rango de prediccion
        views_ordenadas = sorted([s["metricas"]["views_7d"] for s in similares if s["metricas"]["views_7d"] > 0])
        if len(views_ordenadas) >= 3:
            # P25 a P75 como rango
            p25 = views_ordenadas[len(views_ordenadas) // 4]
            p75 = views_ordenadas[(3 * len(views_ordenadas)) // 4]
        else:
            p25 = views_data["min"]
            p75 = views_data["max"]

        return {
            "views_estimadas": [int(p25), int(p75)],
            "views_promedio_similares": int(views_data["promedio"]),
            "retention_esperada": analisis.get("retention", {}).get("promedio", 0),
            "ctr_esperado": analisis.get("ctr", {}).get("promedio", 0),
            "confianza": "alta" if len(similares) >= 5 else ("media" if len(similares) >= 3 else "baja"),
            "basado_en": len(similares)
        }


# Instancia singleton
_similarity_engine = None


def get_similarity_engine() -> SimilarityEngine:
    """Obtiene la instancia singleton del SimilarityEngine."""
    global _similarity_engine
    if _similarity_engine is None:
        _similarity_engine = SimilarityEngine()
    return _similarity_engine
