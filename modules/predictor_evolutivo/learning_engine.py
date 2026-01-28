#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Predictor Evolutivo - Learning Engine
Motor de aprendizaje adaptativo que ajusta pesos segun resultados reales.
"""

import math
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import sys

BASE_DIR = Path(__file__).parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

try:
    from shared.predictor_data import (
        load_data, save_data,
        obtener_short, actualizar_short,
        obtener_pesos_fichas, ajustar_peso_ficha,
        agregar_patron, listar_patrones,
        actualizar_precision_global, buscar_shorts_con_metricas
    )
except ImportError:
    print("[LEARNING_ENGINE] Error importando predictor_data")
    raise


# ===============================================================================
# CONFIGURACION DEL APRENDIZAJE
# ===============================================================================

# Minimo de shorts con metricas para empezar a ajustar pesos
MINIMO_SHORTS_PARA_AJUSTE = 10

# Delta de ajuste de pesos
DELTA_ACIERTO = 0.05  # Cuando la ficha predijo bien
DELTA_FALLO = -0.05   # Cuando la ficha fallo

# Umbrales de error para considerar acierto/fallo
UMBRAL_ERROR_VIEWS_ACIERTO = 25  # % de error aceptable para views
UMBRAL_ERROR_RETENTION_ACIERTO = 10  # % de error aceptable para retention

# Umbrales para patrones
MINIMO_MUESTRA_PATRON = 5
CONFIANZA_MINIMA_PATRON = 0.6

# =============================================================================
# PATRONES VERIFICADOS EMPÍRICAMENTE (26 Enero 2026)
# 277 videos publicados analizados - DATOS REALES, NO SUPOSICIONES
# =============================================================================

PATRONES_VALIDADOS = {
    # Patrones de ÉXITO (usar estos)
    "exito": [
        {
            "nombre": "SIN_EMOJIS",
            "descripcion": "No usar emojis en título",
            "dato": "0% virales con emoji vs 10.5% fracasos",
            "confianza": 0.98,
            "muestra": 277
        },
        {
            "nombre": "SIN_NUMEROS",
            "descripcion": "Evitar números en título",
            "dato": "0% virales con número vs 13.7% fracasos",
            "confianza": 0.98,
            "muestra": 277
        },
        {
            "nombre": "CATALIZADOR_COMPARACION",
            "descripcion": "Usar comparaciones: 'el mejor/peor', VS → 758K avg, 20% viral",
            "dato": "4.2x multiplicador sobre promedio general (5 videos)",
            "confianza": 0.95,
            "muestra": 277
        },
        {
            "nombre": "CATALIZADOR_DESTRUCCION",
            "descripcion": "Usar 'destruye', 'arruina', 'rompe' → 638K avg, 14.3% viral",
            "dato": "3.5x multiplicador, 2 de 4 virales lo usan (14 videos)",
            "confianza": 0.98,
            "muestra": 277
        },
        {
            "nombre": "CATALIZADOR_EXCLUSION",
            "descripcion": "Usar 'menos uno', 'except one', 'solo uno' → 622K avg",
            "dato": "3.4x multiplicador (4 videos)",
            "confianza": 0.92,
            "muestra": 277
        },
        {
            "nombre": "CATALIZADOR_PREGUNTA_STRONG",
            "descripcion": "Preguntas estratégicas funcionan → 579K avg, 18.2% viral",
            "dato": "3.2x multiplicador (22 videos) - contradicción con preguntas simples",
            "confianza": 0.90,
            "muestra": 277
        },
        {
            "nombre": "CATALIZADOR_NADIE",
            "descripcion": "Usar 'nadie', 'no one', 'nobody' → 470K avg, 13% viral",
            "dato": "2.6x multiplicador (23 videos)",
            "confianza": 0.95,
            "muestra": 277
        },
        {
            "nombre": "FRANQUICIA_AOT",
            "descripcion": "Attack on Titan → 518K avg, 11.1% viral",
            "dato": "2.9x multiplicador - MEJOR franquicia (9 videos)",
            "confianza": 0.90,
            "muestra": 277
        },
        {
            "nombre": "FRANQUICIA_JJK",
            "descripcion": "Jujutsu Kaisen → 320K avg, 2.8% viral",
            "dato": "1.8x multiplicador - segunda mejor (71 videos)",
            "confianza": 0.98,
            "muestra": 277
        },
        {
            "nombre": "CROSSOVER_IA",
            "descripcion": "Contenido relacionado con IA → 337K avg, 5.9% viral",
            "dato": "1.9x multiplicador (51 videos)",
            "confianza": 0.95,
            "muestra": 277
        },
        {
            "nombre": "DURACION_45_60",
            "descripcion": "Duración 45-60 segundos es óptima → 2.5% viral",
            "dato": "226K avg (158 videos) - mejor rango",
            "confianza": 0.98,
            "muestra": 277
        },
    ],
    # Patrones de FRACASO/SATURACIÓN (evitar estos)
    "fracaso": [
        {
            "nombre": "EMOJI_EN_TITULO",
            "descripcion": "Emojis en título correlacionan con fracaso",
            "dato": "10.5% fracasos con emoji vs 0% virales",
            "confianza": 0.98,
            "muestra": 277
        },
        {
            "nombre": "NUMERO_EN_TITULO",
            "descripcion": "Números en título correlacionan con fracaso",
            "dato": "13.7% fracasos con número vs 0% virales",
            "confianza": 0.98,
            "muestra": 277
        },
        {
            "nombre": "CATALIZADOR_SECRETO",
            "descripcion": "'secreto', 'oculto', 'hidden' → 111K avg, 0% viral",
            "dato": "0.6x multiplicador - EVITAR (8 videos)",
            "confianza": 0.85,
            "muestra": 277
        },
        {
            "nombre": "FRANQUICIA_NARUTO_SATURADA",
            "descripcion": "Naruto → 93K avg, 1.4% viral - MUY SATURADO",
            "dato": "0.5x multiplicador - peor franquicia (70 videos)",
            "confianza": 0.98,
            "muestra": 277
        },
        {
            "nombre": "FRANQUICIA_ONE_PIECE_SATURADA",
            "descripcion": "One Piece → 157K avg, 0.8% viral - SATURADO",
            "dato": "0.9x multiplicador (119 videos)",
            "confianza": 0.98,
            "muestra": 277
        },
        {
            "nombre": "DURACION_MUY_LARGA",
            "descripcion": "Videos 60-90s+ tienen 0% viral",
            "dato": "137K avg (60-90s) - demasiado largos",
            "confianza": 0.95,
            "muestra": 277
        },
        {
            "nombre": "DURACION_MUY_CORTA",
            "descripcion": "Videos <45s tienen 0% viral",
            "dato": "Muy poca muestra, evitar extremos",
            "confianza": 0.70,
            "muestra": 277
        },
        {
            "nombre": "PREGUNTA_SIMPLE_TITULO",
            "descripcion": "Preguntas simples (?) sin catalizador fuerte → 99K avg, 0% viral",
            "dato": "Contradicción: preguntas estratégicas con catalizador SÍ funcionan (579K avg)",
            "confianza": 0.90,
            "muestra": 277
        },
    ]
}


class LearningEngine:
    """Motor de aprendizaje adaptativo."""

    def __init__(self):
        self.data = load_data()
        self._api_disponible = False
        self._claude_key = None
        self._deepseek_key = None
        self._cargar_apis()

    def _cargar_apis(self):
        """Carga las APIs disponibles."""
        try:
            from shared.config import get_claude_key, get_deepseek_key
            self._claude_key = get_claude_key()
            self._deepseek_key = get_deepseek_key()
            self._api_disponible = bool(self._claude_key or self._deepseek_key)
        except ImportError:
            pass

    def reload_data(self):
        """Recarga datos desde disco."""
        self.data = load_data()
        self._cargar_apis()

    # ---------------------------------------------------------------------------
    # ANALISIS DE OUTLIERS (TOP Y BOTTOM PERFORMERS)
    # ---------------------------------------------------------------------------

    def obtener_outliers(self, top_n: int = 10) -> Dict:
        """
        Identifica los shorts con mejor y peor rendimiento.
        Retorna los que necesitan análisis de guión.

        Umbrales reales:
        - < 1K views: NO PUBLICADO (ignorar)
        - 1K - 100K: FRACASO
        - 100K - 400K: FALTÓ ALGO
        - 400K - 1M: BUENO
        - 1M+: VIRAL
        """
        shorts = buscar_shorts_con_metricas()
        if not shorts:
            return {"top": [], "bottom": [], "sin_guion": [], "por_categoria": {}}

        # Filtrar shorts con >= 1000 views (los demás no están publicados)
        shorts_publicados = [
            s for s in shorts
            if s.get("post_publicacion", {}).get("views_total", 0) >= 1000
        ]

        if not shorts_publicados:
            return {"top": [], "bottom": [], "sin_guion": [], "por_categoria": {}}

        # Categorizar
        virales = []      # 1M+
        buenos = []       # 400K - 1M
        falto_algo = []   # 100K - 400K
        fracasos = []     # 1K - 100K

        for s in shorts_publicados:
            views = s.get("post_publicacion", {}).get("views_total", 0)
            if views >= 1000000:
                virales.append(s)
            elif views >= 400000:
                buenos.append(s)
            elif views >= 100000:
                falto_algo.append(s)
            else:
                fracasos.append(s)

        # Ordenar cada categoría por views
        virales.sort(key=lambda x: x.get("post_publicacion", {}).get("views_total", 0), reverse=True)
        buenos.sort(key=lambda x: x.get("post_publicacion", {}).get("views_total", 0), reverse=True)
        falto_algo.sort(key=lambda x: x.get("post_publicacion", {}).get("views_total", 0), reverse=True)
        fracasos.sort(key=lambda x: x.get("post_publicacion", {}).get("views_total", 0), reverse=True)

        # Top = virales + buenos (éxitos)
        top_performers = (virales + buenos)[:top_n]
        # Bottom = fracasos (peor rendimiento)
        bottom_performers = fracasos[:top_n]

        # Filtrar los que NO tienen guión
        sin_guion_top = [s for s in top_performers if not s.get("pre_publicacion", {}).get("guion")]
        sin_guion_bottom = [s for s in bottom_performers if not s.get("pre_publicacion", {}).get("guion")]

        return {
            "top": top_performers,
            "bottom": bottom_performers,
            "sin_guion_top": sin_guion_top,
            "sin_guion_bottom": sin_guion_bottom,
            "total_sin_guion": len(sin_guion_top) + len(sin_guion_bottom),
            "por_categoria": {
                "virales": len(virales),
                "buenos": len(buenos),
                "falto_algo": len(falto_algo),
                "fracasos": len(fracasos),
                "no_publicados": len(shorts) - len(shorts_publicados)
            }
        }

    def obtener_shorts_pendientes_guion(self, priorizar_outliers: bool = True) -> List[Dict]:
        """
        Obtiene shorts que necesitan guión para análisis completo.
        Prioriza outliers (top y bottom performers).
        """
        if priorizar_outliers:
            outliers = self.obtener_outliers(top_n=15)
            pendientes = outliers["sin_guion_top"] + outliers["sin_guion_bottom"]
            # Eliminar duplicados manteniendo orden
            seen = set()
            resultado = []
            for s in pendientes:
                if s["id"] not in seen:
                    seen.add(s["id"])
                    resultado.append(s)
            return resultado
        else:
            shorts = buscar_shorts_con_metricas()
            return [s for s in shorts if not s.get("pre_publicacion", {}).get("guion")]

    # ---------------------------------------------------------------------------
    # ANALISIS CON IA
    # ---------------------------------------------------------------------------

    def analizar_con_ia(self, shorts_para_analizar: List[Dict]) -> Dict:
        """
        Usa Claude/DeepSeek para analizar patrones en los shorts.
        Requiere que los shorts tengan guión.
        """
        if not self._api_disponible:
            return {"error": "No hay API configurada (Claude o DeepSeek)"}

        shorts_con_guion = [s for s in shorts_para_analizar if s.get("pre_publicacion", {}).get("guion")]
        if not shorts_con_guion:
            return {"error": "Ningún short tiene guión para analizar"}

        # Construir prompt de análisis
        prompt = self._construir_prompt_analisis(shorts_con_guion)

        try:
            from shared.api_client import call_claude_api, call_deepseek_api

            response = None
            if self._claude_key:
                response, _, _ = call_claude_api(
                    api_key=self._claude_key,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=4000,
                    timeout=120
                )
            elif self._deepseek_key:
                response, _, _ = call_deepseek_api(
                    api_key=self._deepseek_key,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=4000,
                    timeout=120
                )

            if response:
                return self._procesar_respuesta_ia(response)
            return {"error": "No se obtuvo respuesta de la IA"}

        except Exception as e:
            return {"error": f"Error llamando a IA: {str(e)}"}

    def _construir_prompt_analisis(self, shorts: List[Dict]) -> str:
        """Construye el prompt para análisis de patrones."""
        prompt = """Eres un experto en análisis de contenido viral de YouTube Shorts.

Analiza estos shorts con sus métricas reales y guiones para descubrir PATRONES de éxito y fracaso.

SHORTS A ANALIZAR:
"""
        for i, short in enumerate(shorts[:20], 1):  # Limitar a 20 para no exceder tokens
            pre = short.get("pre_publicacion", {})
            post = short.get("post_publicacion", {})

            prompt += f"""
--- SHORT {i} ---
Título: {pre.get('titulo', 'N/A')}
Views: {post.get('views_total', 0):,}
Retention: {post.get('porcentaje_vieron', 0):.1f}%
CTR: {post.get('ctr', 0):.1f}%
Duración: {pre.get('duracion_estimada', 0)}s

GUIÓN:
{pre.get('guion', 'No disponible')[:500]}
"""

        prompt += """

TAREAS:
1. Identifica 3-5 PATRONES DE ÉXITO (qué tienen en común los shorts con más views)
2. Identifica 3-5 PATRONES DE FRACASO (qué tienen en común los shorts con menos views)
3. Analiza los HOOKS: ¿qué tipo de hooks funcionan mejor?
4. Analiza la ESTRUCTURA: ¿qué estructura narrativa da mejor retention?
5. Da 5 RECOMENDACIONES ESPECÍFICAS para mejorar futuros shorts

Responde en formato JSON:
```json
{
  "patrones_exito": [
    {"patron": "descripción", "confianza": 0.85, "ejemplos": ["título1", "título2"]}
  ],
  "patrones_fracaso": [
    {"patron": "descripción", "confianza": 0.80, "ejemplos": ["título1"]}
  ],
  "analisis_hooks": {
    "hooks_efectivos": ["tipo1", "tipo2"],
    "hooks_inefectivos": ["tipo1"],
    "mejor_formula": "descripción"
  },
  "analisis_estructura": {
    "estructura_ganadora": "descripción",
    "errores_comunes": ["error1", "error2"]
  },
  "recomendaciones": [
    "recomendación específica 1",
    "recomendación específica 2"
  ],
  "insights_adicionales": "observaciones importantes"
}
```"""
        return prompt

    def _procesar_respuesta_ia(self, response: str) -> Dict:
        """Procesa la respuesta de la IA."""
        import json
        import re

        try:
            # Buscar JSON en la respuesta
            match = re.search(r'```json\s*(.*?)\s*```', response, re.DOTALL)
            if match:
                data = json.loads(match.group(1))
            else:
                # Intentar parsear directamente
                data = json.loads(response)

            # Guardar patrones descubiertos
            for patron in data.get("patrones_exito", []):
                agregar_patron(
                    nombre=f"ÉXITO: {patron.get('patron', '')[:50]}",
                    descripcion=patron.get('patron', ''),
                    confianza=patron.get('confianza', 0.7),
                    muestra=len(patron.get('ejemplos', []))
                )

            for patron in data.get("patrones_fracaso", []):
                agregar_patron(
                    nombre=f"EVITAR: {patron.get('patron', '')[:50]}",
                    descripcion=patron.get('patron', ''),
                    confianza=patron.get('confianza', 0.7),
                    muestra=len(patron.get('ejemplos', []))
                )

            return {
                "exito": True,
                "analisis": data,
                "patrones_guardados": len(data.get("patrones_exito", [])) + len(data.get("patrones_fracaso", []))
            }

        except json.JSONDecodeError:
            return {
                "exito": False,
                "respuesta_raw": response,
                "error": "No se pudo parsear la respuesta como JSON"
            }

    # ---------------------------------------------------------------------------
    # ANALISIS POST-PUBLICACION
    # ---------------------------------------------------------------------------

    def analizar_short_post_publicacion(self, short_id: str) -> Dict:
        """
        Analiza un short despues de recibir metricas reales.
        Calcula errores de prediccion y determina que fichas acertaron/fallaron.

        Retorna el analisis generado.
        """
        short = obtener_short(short_id)
        if not short:
            return {"error": "Short no encontrado"}

        prediccion = short.get("prediccion", {})
        post_pub = short.get("post_publicacion", {})

        # Verificar que hay datos para analizar
        if not prediccion.get("views_estimadas") or not post_pub.get("views_7d"):
            return {"error": "Faltan datos de prediccion o metricas reales"}

        # Calcular error de views
        views_pred_min, views_pred_max = prediccion.get("views_estimadas", [0, 0])
        views_pred_medio = (views_pred_min + views_pred_max) / 2 if views_pred_max > 0 else 0
        views_real = post_pub.get("views_7d", 0) or post_pub.get("views_total", 0)

        if views_pred_medio > 0:
            error_views = ((views_real - views_pred_medio) / views_pred_medio) * 100
        else:
            error_views = 100 if views_real > 0 else 0

        # Calcular error de retention
        retention_pred = prediccion.get("retention_estimada", 0)
        retention_real = post_pub.get("porcentaje_vieron", 0)

        if retention_pred > 0:
            error_retention = ((retention_real - retention_pred) / retention_pred) * 100
        else:
            error_retention = 0

        # Determinar fichas que acertaron/fallaron
        fichas_pred = prediccion.get("fichas", {})
        fichas_acertaron = []
        fichas_fallaron = []

        # Determinar si el resultado general fue correcto
        resultado_pred = prediccion.get("resultado", "")
        resultado_real = self._determinar_resultado_real(views_real, retention_real)

        # Comparar predicciones de fichas individuales
        for ficha_nombre, ficha_data in fichas_pred.items():
            ficha_pasa = ficha_data.get("pasa", False)

            # Heuristica: si el short fue viral/bueno y la ficha dijo que pasaba, acerto
            # Si el short fue fracaso y la ficha dijo que fallaba, tambien acerto
            es_exito = resultado_real in ["VIRAL", "BUENO"]

            if (ficha_pasa and es_exito) or (not ficha_pasa and not es_exito):
                fichas_acertaron.append(ficha_nombre)
            else:
                fichas_fallaron.append(ficha_nombre)

        # Generar aprendizajes
        aprendizajes = self._generar_aprendizajes(short, error_views, error_retention, resultado_real)

        analisis = {
            "error_prediccion_views": round(error_views, 2),
            "error_prediccion_retention": round(error_retention, 2),
            "resultado_predicho": resultado_pred,
            "resultado_real": resultado_real,
            "fichas_que_acertaron": fichas_acertaron,
            "fichas_que_fallaron": fichas_fallaron,
            "aprendizajes": aprendizajes,
            "fecha_analisis": datetime.now().isoformat()
        }

        # Guardar analisis
        actualizar_short(short_id, {"analisis_post": analisis})

        return analisis

    def _determinar_resultado_real(self, views: int, retention: float) -> str:
        """Determina el resultado real basado en metricas."""
        # Umbrales reales del usuario:
        # < 1K = no publicado (ignorar)
        # 1K - 100K = fracaso
        # 100K - 400K = faltó algo
        # 400K - 1M = bueno
        # 1M+ = éxito viral
        if views >= 1000000:
            return "VIRAL"
        elif views >= 400000:
            return "BUENO"
        elif views >= 100000:
            return "FALTO_ALGO"
        elif views >= 1000:
            return "FRACASO"
        else:
            return "NO_PUBLICADO"

    def _generar_aprendizajes(self, short: Dict, error_views: float, error_retention: float, resultado_real: str) -> List[str]:
        """Genera aprendizajes basados en el analisis."""
        aprendizajes = []
        pre_pub = short.get("pre_publicacion", {})
        post_pub = short.get("post_publicacion", {})

        # Analisis de views
        if error_views > 50:
            aprendizajes.append(f"Prediccion MUY optimista: {abs(error_views):.0f}% menos views de lo esperado")
        elif error_views < -50:
            aprendizajes.append(f"Prediccion MUY conservadora: {abs(error_views):.0f}% mas views de lo esperado")

        # Analisis de retention
        retention_real = post_pub.get("porcentaje_vieron", 0)
        if retention_real >= 80:
            aprendizajes.append(f"Excelente retention ({retention_real}%). Hook y contenido funcionaron.")
        elif retention_real < 50:
            aprendizajes.append(f"Retention baja ({retention_real}%). Revisar hook y ritmo.")

        # Analisis de CTR
        ctr = post_pub.get("ctr", 0)
        if ctr >= 10:
            aprendizajes.append(f"CTR excepcional ({ctr}%). Titulo + thumbnail muy efectivos.")
        elif ctr < 3:
            aprendizajes.append(f"CTR bajo ({ctr}%). Mejorar titulo y thumbnail.")

        # Analisis de tipo de contenido
        tipo = pre_pub.get("tipo_contenido", "")
        if tipo and resultado_real in ["VIRAL", "SOLID-VIRAL"]:
            aprendizajes.append(f"El tipo '{tipo}' funciono bien con resultado {resultado_real}")

        # Analisis de alcance
        alcance = pre_pub.get("alcance_tema", "")
        if alcance == "subnicho" and post_pub.get("views_7d", 0) > 300000:
            aprendizajes.append("Un tema de subnicho logro alcance masivo - formula potencialmente replicable")

        return aprendizajes

    # ---------------------------------------------------------------------------
    # AJUSTE DE PESOS
    # ---------------------------------------------------------------------------

    def ajustar_pesos_tras_analisis(self, short_id: str) -> Dict[str, float]:
        """
        Ajusta los pesos de las fichas basado en el analisis de un short.
        Solo ajusta si hay suficientes shorts con metricas.

        Retorna los nuevos pesos.
        """
        shorts_con_metricas = buscar_shorts_con_metricas()
        if len(shorts_con_metricas) < MINIMO_SHORTS_PARA_AJUSTE:
            return obtener_pesos_fichas()

        short = obtener_short(short_id)
        if not short:
            return obtener_pesos_fichas()

        analisis = short.get("analisis_post", {})
        if not analisis:
            return obtener_pesos_fichas()

        # Ajustar pesos segun fichas que acertaron/fallaron
        for ficha in analisis.get("fichas_que_acertaron", []):
            ajustar_peso_ficha(ficha, DELTA_ACIERTO)

        for ficha in analisis.get("fichas_que_fallaron", []):
            ajustar_peso_ficha(ficha, DELTA_FALLO)

        return obtener_pesos_fichas()

    def recalcular_todos_los_pesos(self) -> Dict[str, float]:
        """
        Recalcula todos los pesos basado en el historial completo.
        Mas preciso pero mas lento.
        """
        shorts = buscar_shorts_con_metricas()
        if len(shorts) < MINIMO_SHORTS_PARA_AJUSTE:
            return obtener_pesos_fichas()

        # Contar aciertos y fallos por ficha
        conteos = {}
        for ficha in ["f0_titulo", "f1_hook", "f2_retention", "f3_engagement",
                      "f4_loop", "f5_formato", "f6_originalidad", "f7_estructura"]:
            conteos[ficha] = {"aciertos": 0, "fallos": 0}

        for short in shorts:
            analisis = short.get("analisis_post", {})
            for ficha in analisis.get("fichas_que_acertaron", []):
                if ficha in conteos:
                    conteos[ficha]["aciertos"] += 1
            for ficha in analisis.get("fichas_que_fallaron", []):
                if ficha in conteos:
                    conteos[ficha]["fallos"] += 1

        # Calcular nuevos pesos basados en ratio de acierto
        data = load_data()
        for ficha, stats in conteos.items():
            total = stats["aciertos"] + stats["fallos"]
            if total > 0:
                ratio = stats["aciertos"] / total
                # Peso proporcional al ratio de acierto (0.5-2.0)
                nuevo_peso = 0.5 + (ratio * 1.5)
                data["pesos_fichas"][ficha] = round(nuevo_peso, 2)

        save_data(data)
        return data["pesos_fichas"]

    # ---------------------------------------------------------------------------
    # DESCUBRIMIENTO DE PATRONES
    # ---------------------------------------------------------------------------

    def descubrir_patrones(self) -> List[Dict]:
        """
        Analiza el historial para descubrir patrones de exito.
        Busca correlaciones entre caracteristicas y resultados.
        """
        shorts = buscar_shorts_con_metricas()
        if len(shorts) < MINIMO_MUESTRA_PATRON:
            return []

        patrones_encontrados = []

        # Analizar por tipo de contenido
        patrones_tipo = self._analizar_patron_por_campo("tipo_contenido", shorts)
        patrones_encontrados.extend(patrones_tipo)

        # Analizar por alcance
        patrones_alcance = self._analizar_patron_por_campo("alcance_tema", shorts)
        patrones_encontrados.extend(patrones_alcance)

        # Analizar patrones de hook (keywords)
        patrones_hook = self._analizar_patrones_hook(shorts)
        patrones_encontrados.extend(patrones_hook)

        # Analizar patrones de duracion
        patrones_duracion = self._analizar_patrones_duracion(shorts)
        patrones_encontrados.extend(patrones_duracion)

        # Guardar patrones nuevos
        patrones_existentes = {p["nombre"] for p in listar_patrones()}
        for patron in patrones_encontrados:
            if patron["nombre"] not in patrones_existentes:
                agregar_patron(
                    patron["nombre"],
                    patron["descripcion"],
                    patron["confianza"],
                    patron["muestra"]
                )

        return patrones_encontrados

    def _analizar_patron_por_campo(self, campo: str, shorts: List[Dict]) -> List[Dict]:
        """Analiza patrones agrupando por un campo especifico."""
        patrones = []

        # Agrupar shorts por valor del campo
        grupos = {}
        for short in shorts:
            valor = short.get("pre_publicacion", {}).get(campo, "")
            if valor:
                if valor not in grupos:
                    grupos[valor] = []
                grupos[valor].append(short)

        # Analizar cada grupo
        for valor, grupo in grupos.items():
            if len(grupo) < MINIMO_MUESTRA_PATRON:
                continue

            # Calcular metricas promedio
            views_promedio = sum(s.get("post_publicacion", {}).get("views_7d", 0) for s in grupo) / len(grupo)
            retention_promedio = sum(s.get("post_publicacion", {}).get("porcentaje_vieron", 0) for s in grupo) / len(grupo)

            # Calcular promedio general para comparar
            views_general = sum(s.get("post_publicacion", {}).get("views_7d", 0) for s in shorts) / len(shorts)
            retention_general = sum(s.get("post_publicacion", {}).get("porcentaje_vieron", 0) for s in shorts) / len(shorts)

            # Si el grupo tiene mejor rendimiento, es un patron positivo
            if views_promedio > views_general * 1.2:
                diff_pct = ((views_promedio - views_general) / views_general) * 100
                patrones.append({
                    "nombre": f"{campo.replace('_', ' ').title()}: {valor} = +{diff_pct:.0f}% views",
                    "descripcion": f"Los shorts con {campo}='{valor}' tienen en promedio {views_promedio:,.0f} views ({diff_pct:.0f}% mas que el promedio)",
                    "confianza": min(0.95, 0.6 + (len(grupo) / 50)),
                    "muestra": len(grupo)
                })

            if retention_promedio > retention_general * 1.1:
                diff_pct = ((retention_promedio - retention_general) / retention_general) * 100
                patrones.append({
                    "nombre": f"{campo.replace('_', ' ').title()}: {valor} = +{diff_pct:.0f}% retention",
                    "descripcion": f"Los shorts con {campo}='{valor}' tienen {retention_promedio:.1f}% retention ({diff_pct:.0f}% mas que el promedio)",
                    "confianza": min(0.95, 0.6 + (len(grupo) / 50)),
                    "muestra": len(grupo)
                })

        return patrones

    def _analizar_patrones_hook(self, shorts: List[Dict]) -> List[Dict]:
        """Analiza patrones en los hooks (palabras clave que funcionan)."""
        patrones = []

        # Keywords a buscar
        keywords = ["nunca", "secreto", "error", "peor", "mejor", "increible",
                   "nadie", "todos", "siempre", "jamas", "verdad", "mentira",
                   "pregunta", "por que", "como", "que", "quien"]

        for keyword in keywords:
            shorts_con_keyword = []
            shorts_sin_keyword = []

            for short in shorts:
                hook = short.get("pre_publicacion", {}).get("hook", "").lower()
                titulo = short.get("pre_publicacion", {}).get("titulo", "").lower()

                if keyword in hook or keyword in titulo:
                    shorts_con_keyword.append(short)
                else:
                    shorts_sin_keyword.append(short)

            if len(shorts_con_keyword) >= MINIMO_MUESTRA_PATRON and len(shorts_sin_keyword) >= MINIMO_MUESTRA_PATRON:
                views_con = sum(s.get("post_publicacion", {}).get("views_7d", 0) for s in shorts_con_keyword) / len(shorts_con_keyword)
                views_sin = sum(s.get("post_publicacion", {}).get("views_7d", 0) for s in shorts_sin_keyword) / len(shorts_sin_keyword)

                if views_sin > 0:
                    diff_pct = ((views_con - views_sin) / views_sin) * 100

                    if abs(diff_pct) > 15:
                        signo = "+" if diff_pct > 0 else ""
                        patrones.append({
                            "nombre": f"Hook con '{keyword}' = {signo}{diff_pct:.0f}% views",
                            "descripcion": f"Usar '{keyword}' en hook/titulo: {views_con:,.0f} views promedio vs {views_sin:,.0f} sin la palabra",
                            "confianza": min(0.9, 0.5 + (len(shorts_con_keyword) / 30)),
                            "muestra": len(shorts_con_keyword)
                        })

        return patrones

    def _analizar_patrones_duracion(self, shorts: List[Dict]) -> List[Dict]:
        """Analiza patrones de duracion optima."""
        patrones = []

        # Agrupar por rangos de duracion
        rangos = {
            "muy_corto": (0, 30),
            "corto": (30, 45),
            "medio": (45, 60),
            "largo": (60, 90)
        }

        grupos = {k: [] for k in rangos}
        for short in shorts:
            duracion = short.get("pre_publicacion", {}).get("duracion_estimada", 0)
            for nombre, (min_d, max_d) in rangos.items():
                if min_d <= duracion < max_d:
                    grupos[nombre].append(short)
                    break

        # Encontrar el rango optimo
        mejor_rango = None
        mejor_views = 0

        for rango, grupo in grupos.items():
            if len(grupo) >= MINIMO_MUESTRA_PATRON:
                views_prom = sum(s.get("post_publicacion", {}).get("views_7d", 0) for s in grupo) / len(grupo)
                if views_prom > mejor_views:
                    mejor_views = views_prom
                    mejor_rango = rango

        if mejor_rango:
            min_d, max_d = rangos[mejor_rango]
            patrones.append({
                "nombre": f"Duracion optima: {min_d}-{max_d}s",
                "descripcion": f"Los shorts de {min_d}-{max_d} segundos tienen mejor rendimiento ({mejor_views:,.0f} views promedio)",
                "confianza": 0.7,
                "muestra": len(grupos[mejor_rango])
            })

        return patrones

    # ---------------------------------------------------------------------------
    # PRECISION GLOBAL
    # ---------------------------------------------------------------------------

    def calcular_precision_global(self) -> float:
        """Calcula la precision global del predictor."""
        shorts = buscar_shorts_con_metricas()
        if not shorts:
            return 0.0

        errores = []
        for short in shorts:
            error = abs(short.get("analisis_post", {}).get("error_prediccion_views", 0))
            errores.append(error)

        # Precision = 100 - error promedio (limitado a 0-100)
        precision = max(0, min(100, 100 - (sum(errores) / len(errores))))
        actualizar_precision_global(precision)
        return precision

    # ---------------------------------------------------------------------------
    # RECOMENDACIONES PERSONALIZADAS
    # ---------------------------------------------------------------------------

    def generar_recomendaciones(self, datos_nuevo_short: Dict) -> List[str]:
        """
        Genera recomendaciones personalizadas basadas en:
        1. PATRONES VALIDADOS (1,313 videos) - Prioridad máxima
        2. SATURACIÓN DE NICHO + CROSSOVER - NUEVO v2.0
        3. Patrones descubiertos por IA
        4. Historial personal
        """
        recomendaciones = []
        patrones = listar_patrones()
        pesos = obtener_pesos_fichas()

        # =====================================================================
        # 0. ANÁLISIS DE SATURACIÓN DE NICHO + CROSSOVER (NUEVO v2.0)
        # =====================================================================
        titulo = datos_nuevo_short.get("titulo", "").lower()
        guion = datos_nuevo_short.get("guion", "").lower()

        try:
            from modules.nicho_crossover import (
                calcular_multiplicador_total,
                detectar_saturacion_nicho,
                detectar_crossover_externo,
                obtener_crossovers_sugeridos
            )

            factores = calcular_multiplicador_total(titulo, guion)
            saturacion = factores["desglose"]["nicho"]["detalle"]
            crossover = factores["desglose"]["crossover"]["detalle"]

            # Advertencia crítica si nicho saturado sin crossover
            if saturacion["saturacion"] in ["alta", "muy_alta"] and not crossover["tiene_crossover"]:
                recomendaciones.insert(0, f"⚠️ NICHO SATURADO ({saturacion['nicho_detectado']}): Solo 1.1% tasa viral. AÑADIR CROSSOVER EXTERNO")
                recomendaciones.insert(1, "💡 Crossovers sugeridos: IA (10x), celebridad (5-8x), producción/animadores (4x)")

            # Sugerir si hay crossover de alto potencial
            if crossover["tiene_crossover"] and crossover["potencial"] in ["explosivo", "alto"]:
                recomendaciones.insert(0, f"✅ CROSSOVER DETECTADO ({crossover['tipo']}): {crossover['multiplicador']}x multiplicador")

            # Sugerir inglés si es español
            idioma = factores["desglose"]["idioma"]["detalle"]
            if idioma["idioma"] == "español" and saturacion["saturacion"] in ["alta", "muy_alta"]:
                recomendaciones.append("💡 CONSIDERAR INGLÉS: +290% views potenciales (3.9x multiplicador)")

        except ImportError:
            pass  # Módulo no disponible

        # =====================================================================
        # 1. PATRONES VALIDADOS (1,313 videos) - Siempre aplicar
        # =====================================================================

        # Importar funciones de análisis
        try:
            from .analizador_guion import (
                detectar_emojis, detectar_catalizador,
                detectar_franquicia, detectar_numeros_titulo,
                detectar_posicion_hook
            )

            # Verificar emojis (+1236% sin ellos)
            if detectar_emojis(titulo) > 0:
                recomendaciones.insert(0, "⚠️ QUITAR EMOJIS: 0% de virales usan emoji (+1236% views sin ellos)")

            # Verificar números (+186% sin ellos)
            nums = detectar_numeros_titulo(titulo)
            if nums.get("tiene_numero"):
                recomendaciones.insert(0, "⚠️ QUITAR NÚMERO del título (+186% views sin números)")

            # Verificar catalizador
            cat = detectar_catalizador(titulo, guion)
            if not cat.get("tiene_catalizador"):
                recomendaciones.insert(0, "⚠️ AÑADIR CATALIZADOR: 'menos uno' (310K avg) o 'destruye' (187K avg)")
            elif cat.get("tipo") == "COMPARACION":
                recomendaciones.insert(0, "⚠️ CAMBIAR CATALIZADOR: 'el mejor/peor' NO funciona (40K avg)")

            # Verificar franquicia
            franq = detectar_franquicia(titulo, guion)
            if franq.get("tier") in ["C", "D"]:
                recomendaciones.append(f"⚠️ FRANQUICIA SATURADA ({franq['franquicia']}): Necesita catalizador muy fuerte")
            elif franq.get("tier") == "S":
                recomendaciones.append(f"✅ FRANQUICIA TOP ({franq['franquicia']}): 31% tasa de viralidad")

            # Verificar hook
            if guion:
                hook = detectar_posicion_hook(guion)
                if not hook.get("hook_al_inicio"):
                    recomendaciones.insert(0, "⚠️ MOVER HOOK AL INICIO: El punch debe estar en las primeras 3 frases")

            # Verificar si es pregunta
            if "?" in titulo and not cat.get("tiene_catalizador"):
                recomendaciones.insert(0, "⚠️ PREGUNTA SIN CATALIZADOR = -17% views. Añade NUNCA/NADIE o cambia a afirmación")

        except ImportError:
            pass  # Si no se puede importar, continuar con recomendaciones básicas

        # =====================================================================
        # 2. Patrones descubiertos por IA
        # =====================================================================
        tipo_contenido = datos_nuevo_short.get("tipo_contenido", "")
        for patron in patrones:
            if tipo_contenido and tipo_contenido in patron.get("nombre", ""):
                if patron.get("confianza", 0) > 0.7:
                    recomendaciones.append(f"Patron IA: {patron['descripcion']}")

        # Recomendar segun pesos de fichas
        fichas_mas_predictivas = sorted(pesos.items(), key=lambda x: x[1], reverse=True)[:3]
        if fichas_mas_predictivas:
            nombres_fichas = {
                "f0_titulo": "Titulo",
                "f1_hook": "Hook",
                "f2_retention": "Retention",
                "f3_engagement": "Engagement",
                "f4_loop": "Loop/Replay",
                "f5_formato": "Formato",
                "f6_originalidad": "Originalidad",
                "f7_estructura": "Estructura"
            }
            top_fichas = [nombres_fichas.get(f[0], f[0]) for f in fichas_mas_predictivas]
            recomendaciones.append(f"Fichas mas importantes para TU contenido: {', '.join(top_fichas)}")

        # Analizar historial del mismo tipo de contenido
        if tipo_contenido:
            shorts_similares = [s for s in buscar_shorts_con_metricas()
                              if s.get("pre_publicacion", {}).get("tipo_contenido") == tipo_contenido]
            if shorts_similares:
                views_prom = sum(s.get("post_publicacion", {}).get("views_7d", 0) for s in shorts_similares) / len(shorts_similares)
                recomendaciones.append(f"Tus shorts de tipo '{tipo_contenido}' promedian {views_prom:,.0f} views")

        return recomendaciones


# Instancia singleton
_learning_engine = None


def get_learning_engine() -> LearningEngine:
    """Obtiene la instancia singleton del LearningEngine."""
    global _learning_engine
    if _learning_engine is None:
        _learning_engine = LearningEngine()
    return _learning_engine
