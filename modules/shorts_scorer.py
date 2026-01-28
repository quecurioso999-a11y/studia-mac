#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🎯 SHORTS SCORER v8.0 - Sistema de 7 Fichas + Validación 62B + Nicho/Crossover
Predicción de viralidad basada en:
- Estudio Paddy Galloway (3.3B views)
- Estudio Richard_YTS / 1of10.com (62B views, 323K videos)
- Datos propios: 1,313 shorts validados (saturación de nicho + crossover)

NUEVO EN v8.0:
- Factor de saturación de nicho (Naruto 1.0x vs JJK 5.2x)
- Factor de crossover externo (IA hasta 10x, celebridades 5-8x)
- Factor de idioma (inglés 3.9x vs español 1.0x)
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

# Importar módulo de nicho/crossover
try:
    from modules.nicho_crossover import (
        calcular_multiplicador_total,
        detectar_saturacion_nicho,
        detectar_crossover_externo,
        detectar_idioma,
        ajustar_prediccion_por_nicho
    )
    NICHO_CROSSOVER_DISPONIBLE = True
except ImportError:
    try:
        from nicho_crossover import (
            calcular_multiplicador_total,
            detectar_saturacion_nicho,
            detectar_crossover_externo,
            detectar_idioma,
            ajustar_prediccion_por_nicho
        )
        NICHO_CROSSOVER_DISPONIBLE = True
    except ImportError:
        NICHO_CROSSOVER_DISPONIBLE = False

# ═══════════════════════════════════════════════════════════════════════════════
# VALIDADOR DE TÍTULO - DATOS 62B VIEWS
# ═══════════════════════════════════════════════════════════════════════════════

def validar_titulo_62b(titulo: str, nicho: str = "") -> dict:
    """
    Valida título según estudio de 62B views (323K videos analizados).
    
    Args:
        titulo: El título a validar
        nicho: Opcional - ajusta recomendaciones por nicho
        
    Returns:
        dict con score, issues, tips y métricas
    """
    palabras = len(titulo.split())
    caracteres = len(titulo)
    
    # Detectar patrones
    tiene_numero = bool(re.search(r'\d', titulo))
    tiene_año = bool(re.search(r'\b20\d{2}\b', titulo))
    tiene_precio_extremo = bool(re.search(r'\$\d+.*vs.*\$\d+', titulo, re.I))
    tiene_pregunta = titulo.strip().startswith('¿') or '?' in titulo
    
    score = 100
    issues = []
    tips = []
    
    # ══════════════════════════════════════════════════════════════════════════
    # PALABRAS (óptimo: 5, máximo: 6)
    # Datos: 5 palabras = 65K views, 6 = 60K, 10 = 43K, 15 = 37K
    # ══════════════════════════════════════════════════════════════════════════
    if palabras <= 5:
        issues.append(f"✅ {palabras} palabras - ÓPTIMO (65K median views)")
    elif palabras == 6:
        issues.append(f"✅ {palabras} palabras - BUENO (60K median views)")
    elif palabras <= 8:
        score -= 10
        issues.append(f"⚠️ {palabras} palabras (óptimo: 5-6, -15% views)")
        tips.append("Reducir a 5-6 palabras para +15% views potenciales")
    elif palabras <= 10:
        score -= 20
        issues.append(f"❌ {palabras} palabras - DEMASIADAS (-35% vs óptimo)")
        tips.append("URGENTE: Reducir a máximo 6 palabras")
    else:
        score -= 30
        issues.append(f"❌ {palabras} palabras - CRÍTICO (-43% views)")
        tips.append("CRÍTICO: Reescribir título completamente (<6 palabras)")
    
    # ══════════════════════════════════════════════════════════════════════════
    # CARACTERES (óptimo: ≤30, máximo: 60)
    # Datos: 30 chars = 70K views (+60% vs 70 chars), 87 chars = 18K
    # ══════════════════════════════════════════════════════════════════════════
    if caracteres <= 30:
        issues.append(f"✅ {caracteres} chars - ÓPTIMO (+60% vs 70 chars)")
    elif caracteres <= 50:
        score -= 5
        issues.append(f"⚠️ {caracteres} chars (óptimo: ≤30)")
        tips.append("Acortar a <30 caracteres para +25% views")
    elif caracteres <= 60:
        score -= 10
        issues.append(f"⚠️ {caracteres} chars - YouTube puede cortar")
        tips.append("Reducir a <50 caracteres")
    elif caracteres <= 70:
        score -= 15
        issues.append(f"❌ {caracteres} chars - YouTube CORTARÁ el título")
        tips.append("URGENTE: Reducir a <60 caracteres")
    else:
        score -= 25
        issues.append(f"❌ {caracteres} chars - DEMASIADO LARGO (-75% views)")
        tips.append("CRÍTICO: Título será cortado y perderás -75% views")
    
    # ══════════════════════════════════════════════════════════════════════════
    # NÚMEROS (evitar excepto excepciones)
    # Datos: Sin números = 48K, Con números = 43K (-11%)
    # ══════════════════════════════════════════════════════════════════════════
    if tiene_numero:
        if tiene_precio_extremo:
            issues.append(f"✅ Precio extremo ($X vs $Y) - Excepción válida")
        elif tiene_año:
            score -= 5
            issues.append(f"⚠️ Año en título ({re.search(r'20\d{2}', titulo)}) - OK pero -5%")
        else:
            score -= 11
            issues.append(f"❌ Número en título = -11% views")
            tips.append("Eliminar números si es posible (excepto precios extremos)")
    
    # ══════════════════════════════════════════════════════════════════════════
    # BONIFICACIONES
    # ══════════════════════════════════════════════════════════════════════════
    if tiene_pregunta:
        score += 5
        issues.append("✅ Pregunta detectada (+5% engagement)")
    
    # Detectar emociones top (joy, controversy, anger)
    emociones_top = [
        (r"(?i)(jaja|lol|😂|gracioso|absurdo|wtf|increíble)", "joy", 5),
        (r"(?i)(vs\b|debate|polémic|controver|te mintieron|engaño)", "controversy", 5),
        (r"(?i)(indignante|injusto|merecía|desperdici|arruinó|destruyó)", "anger", 4),
    ]
    for pattern, emocion, bonus in emociones_top:
        if re.search(pattern, titulo):
            score += bonus
            issues.append(f"✅ Emoción '{emocion}' detectada (+{bonus}% - Top 3 emociones)")
            break
    
    # ══════════════════════════════════════════════════════════════════════════
    # AJUSTES POR NICHO
    # ══════════════════════════════════════════════════════════════════════════
    nicho_lower = nicho.lower() if nicho else ""
    if nicho_lower:
        nicho_data = {
            "gaming": {"sentimiento_optimo": "negativo", "boost": "+31%"},
            "anime": {"sentimiento_optimo": "negativo", "boost": "+31%"},
            "movies": {"sentimiento_optimo": "positivo", "excepcion": True},
            "tv": {"sentimiento_optimo": "positivo", "excepcion": True},
            "finance": {"sentimiento_optimo": "negativo", "views": "28K"},
            "business": {"sentimiento_optimo": "negativo", "views": "32K"},
        }
        if any(n in nicho_lower for n in nicho_data.keys()):
            for n, data in nicho_data.items():
                if n in nicho_lower:
                    if data.get("excepcion"):
                        tips.append(f"💡 En {n.upper()}: títulos POSITIVOS funcionan mejor (excepción)")
                    else:
                        tips.append(f"💡 En {n.upper()}: títulos NEGATIVOS/controversiales +22% views")
    
    return {
        "score": max(min(score, 100), 0),
        "issues": issues,
        "tips": tips,
        "metricas": {
            "palabras": palabras,
            "caracteres": caracteres,
            "tiene_numero": tiene_numero,
            "tiene_pregunta": tiene_pregunta
        },
        "recomendacion": _generar_recomendacion_titulo(score)
    }


def _generar_recomendacion_titulo(score: int) -> str:
    """Genera recomendación basada en score del título."""
    if score >= 90:
        return "🟢 EXCELENTE - Título optimizado según datos 62B"
    elif score >= 75:
        return "🟡 BUENO - Pequeñas mejoras posibles"
    elif score >= 60:
        return "🟠 MEJORABLE - Revisar sugerencias para +20% views"
    elif score >= 40:
        return "🔴 DÉBIL - Necesita reescritura significativa"
    else:
        return "⛔ CRÍTICO - Reescribir completamente"


# ═══════════════════════════════════════════════════════════════════════════════
# DATOS 62B - EMOCIONES Y SENTIMIENTOS
# ═══════════════════════════════════════════════════════════════════════════════

EMOCIONES_62B = {
    "joy_funny": {"views": 61381, "rank": 1, "patterns": [r"(?i)(jaja|lol|gracioso|absurdo|wtf)"]},
    "controversy": {"views": 55469, "rank": 2, "patterns": [r"(?i)(vs\b|debate|polémic|te mintieron)"]},
    "anger": {"views": 53586, "rank": 3, "patterns": [r"(?i)(indignante|injusto|merecía|arruinó)"]},
    "fear": {"views": 45531, "rank": 4, "patterns": [r"(?i)(peligro|advertencia|nunca|error fatal)"]},
    "nostalgia": {"views": 44222, "rank": 5, "patterns": [r"(?i)(recuerdas|antes|era dorada|clásico)"]},
    "curiosity": {"views": 41597, "rank": 6, "patterns": [r"(?i)(secreto|nadie sabe|oculto|misterio)"]},
    "relatable": {"views": 41257, "rank": 7, "patterns": [r"(?i)(todos|siempre|típico|cuando)"]},
    "sad": {"views": 39237, "rank": 8, "patterns": [r"(?i)(triste|pérdida|murió|final)"]},
    "desire": {"views": 30867, "rank": 9, "patterns": [r"(?i)(quiero|deseo|sueño|aspiración)"]}
}

SENTIMIENTO_62B = {
    "negativo": {"views": 52529, "boost": "+22%"},
    "neutral": {"views": 46147, "boost": "0%"},
    "positivo": {"views": 43154, "boost": "-18%"}
}

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE FICHAS
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ResultadoFicha:
    pasa: bool
    score: float  # 0-100
    detalles: str
    sugerencias: List[str]

@dataclass
class ResultadoAnalisis:
    clasificacion: str  # VIRAL, SOLID-VIRAL, SOLID, AVERAGE, BAJO, FLOP
    views_min: int
    views_max: int
    fichas_pasadas: int
    fichas_total: int
    retention_estimada: float
    hook_capture: float
    comentarios_min: int
    comentarios_max: int
    confianza: str
    explicacion: str
    sugerencias: List[str]
    ficha_fallo: Optional[str]
    detalles_fichas: Dict[str, ResultadoFicha]
    titulo_score: Optional[int] = None  # Score del título 62B
    # NUEVO v8.0: Factores de nicho/crossover
    factores_nicho: Optional[Dict] = None
    multiplicador_nicho: Optional[float] = None
    saturacion_nicho: Optional[str] = None
    tiene_crossover: Optional[bool] = None

# ═══════════════════════════════════════════════════════════════════════════════
# PATRONES Y REGLAS
# ═══════════════════════════════════════════════════════════════════════════════

# HOOKS POSITIVOS (alto capture rate) - ACTUALIZADO CON EMOCIONES 62B
HOOKS_POSITIVOS = [
    # JOY/FUNNY (Rank #1 - 61K views)
    (r"(?i)(jajaja|wtf|increíble|absurdo)", 92, "joy_funny"),
    
    # CONTROVERSY (Rank #2 - 55K views)
    (r"(?i)\bvs\b", 91, "versus_controversy"),
    (r"(?i)te mintieron", 90, "te_mintieron"),
    (r"(?i)(es )?(completamente )?(falso|mentira)", 89, "falso"),
    
    # ANGER (Rank #3 - 54K views)
    (r"(?i)(indignante|injusto|merecía|desperdici)", 88, "anger"),
    
    # Pregunta curiosa (85-92%)
    (r"^\s*¿.*\?", 90, "pregunta_curiosa"),
    (r"(?i)sabías que", 88, "sabias_que"),
    (r"(?i)por qué .* nunca", 87, "por_que_nunca"),
    
    # Comparativa/VS (88-94%)
    (r"(?i)cuál es (mejor|peor|más)", 89, "comparativa"),
    (r"(?i)la diferencia entre", 88, "diferencia"),
    
    # Revelación/Secreto (86-93%)
    (r"(?i)nadie (te )?(contó|dijo|habla|sabe)", 90, "nadie_sabe"),
    (r"(?i)el secreto", 89, "secreto"),
    (r"(?i)lo que .* no quiere", 88, "no_quiere"),
    
    # Contradicción (84-91%)
    (r"(?i)todo lo que (sabes|crees)", 85, "todo_mal"),
    
    # Lista/Ranking (82-89%)
    (r"(?i)(los|las|top) \d+", 85, "ranking"),
    (r"(?i)más (fuerte|débil|poderoso|infravalorado)", 87, "superlativo"),
    
    # Resultado primero (80-88%)
    (r"(?i)esto cambió todo", 84, "cambio_todo"),
    (r"(?i)aquí (está|viene) (la|el)", 82, "aqui_esta"),
]

# HOOKS NEGATIVOS (alto skip rate)
HOOKS_NEGATIVOS = [
    (r"(?i)^hola", 35, "saludo"),
    (r"(?i)^bienvenidos?", 35, "bienvenida"),
    (r"(?i)^qué tal", 30, "que_tal"),
    (r"(?i)^hey", 28, "hey"),
    (r"(?i)no sabe", 24, "no_sabe"),
    (r"(?i)el error de", 22, "error_de"),
    (r"(?i)por qué .* es malo", 26, "es_malo"),
    (r"(?i)el fallo de", 21, "fallo_de"),
    (r"(?i)lo peor de", 25, "lo_peor"),
    (r"(?i)el problema (con|de)", 20, "problema"),
    (r"(?i)antes de empezar", 28, "antes_empezar"),
    (r"(?i)en este video", 25, "en_este_video"),
]

# PALABRAS DE RELLENO (reducen retención)
PALABRAS_RELLENO = [
    (r"(?i)la cosa es que", 8),
    (r"(?i)básicamente", 6),
    (r"(?i)resulta que", 5),
    (r"(?i)lo que pasa es", 7),
    (r"(?i)en realidad", 4),
    (r"(?i)como ya sabes", 9),
    (r"(?i)obviamente", 5),
    (r"(?i)literalmente", 3),
    (r"(?i)sinceramente", 4),
    (r"(?i)honestamente", 4),
    (r"(?i)la verdad es que", 5),
    (r"(?i)digamos que", 4),
    (r"(?i)o sea", 3),
    (r"(?i)tipo que", 3),
    (r"(?i)es como que", 4),
]

# TRIGGERS DE ENGAGEMENT
ENGAGEMENT_TRIGGERS = [
    (r"(?i)¿(tú )?qué (opinas|crees|piensas)", 15, "pregunta_opinion"),
    (r"(?i)déjame(lo)? en (los )?comentarios", 12, "cta_comentarios"),
    (r"(?i)¿cuál es tu", 10, "cual_es_tu"),
    (r"(?i)¿estás de acuerdo", 12, "de_acuerdo"),
    (r"(?i)esto va a generar debate", 8, "genera_debate"),
    (r"(?i)muchos no (lo )?aceptan", 10, "no_aceptan"),
    (r"(?i)la mayoría está equivocada", 12, "mayoria_equivocada"),
]

# PATTERN INTERRUPTS
PATTERN_INTERRUPTS = [
    r"(?i)pero (aquí|ahora) viene",
    r"(?i)y esto es donde",
    r"(?i)espera(te)? porque",
    r"(?i)lo más (loco|interesante|brutal)",
    r"(?i)y aquí viene lo",
    r"(?i)pero ojo (con esto)?",
    r"(?i)ahora bien",
    r"(?i)sin embargo",
]

# CATEGORÍAS DE CONTENIDO (por potencial de comentarios) - ACTUALIZADO CON 62B
CATEGORIAS_CONTENIDO = {
    "power_scaling": {
        "patterns": [r"(?i)(más fuerte|vs|ganaría|pelea|poder)", r"(?i)nivel de poder"],
        "comentarios": (400, 800),
        "engagement_mult": 1.4,
        "emocion_62b": "controversy"  # Rank #2
    },
    "ranking": {
        "patterns": [r"(?i)(top|ranking|los \d+ más|mejores|peores)"],
        "comentarios": (350, 700),
        "engagement_mult": 1.3,
        "emocion_62b": "controversy"
    },
    "injusticia": {
        "patterns": [r"(?i)(merecía|injusto|desperdiciado|infrautilizado|infravalorado)"],
        "comentarios": (300, 600),
        "engagement_mult": 1.25,
        "emocion_62b": "anger"  # Rank #3
    },
    "teoria": {
        "patterns": [r"(?i)(teoría|y si|podría ser|en realidad era)"],
        "comentarios": (250, 500),
        "engagement_mult": 1.2,
        "emocion_62b": "curiosity"  # Rank #6
    },
    "revelacion": {
        "patterns": [r"(?i)(nadie sabe|secreto|oculto|dato)"],
        "comentarios": (200, 400),
        "engagement_mult": 1.15,
        "emocion_62b": "curiosity"
    },
    "critica": {
        "patterns": [r"(?i)(problema|fallo|error|malo)"],
        "comentarios": (150, 300),
        "engagement_mult": 1.0,
        "emocion_62b": "anger"
    },
    "educativo": {
        "patterns": [r"(?i)(explicación|cómo funciona|qué es)"],
        "comentarios": (50, 150),
        "engagement_mult": 0.9,
        "emocion_62b": "curiosity"
    },
    # Nuevas categorías basadas en 62B
    "humor": {
        "patterns": [r"(?i)(gracioso|jaja|wtf|absurdo|fail)"],
        "comentarios": (300, 600),
        "engagement_mult": 1.35,
        "emocion_62b": "joy_funny"  # Rank #1 - 61K views
    },
    "nostalgia": {
        "patterns": [r"(?i)(recuerdas|antes|clásico|era dorada|infancia)"],
        "comentarios": (200, 400),
        "engagement_mult": 1.1,
        "emocion_62b": "nostalgia"  # Rank #5
    }
}

# DATOS DE NICHOS 62B - Para ajustar predicciones
NICHOS_62B = {
    "gaming": {"median_views": 62000, "vs_avg": 1.31, "duracion_min": 18},
    "anime": {"median_views": 62000, "vs_avg": 1.31, "duracion_min": 18},
    "entertainment": {"median_views": 57500, "vs_avg": 1.24, "duracion_min": 15},
    "movies": {"median_views": 55000, "vs_avg": 1.19, "titulo_positivo": True},
    "food": {"median_views": 52000, "vs_avg": 1.13, "duracion_min": 18},
    "music": {"median_views": 48000, "vs_avg": 1.04},
    "sports": {"median_views": 42000, "vs_avg": 0.91, "duracion_min": 11},
    "health": {"median_views": 36000, "vs_avg": 0.78, "duracion_min": 22},
    "tech": {"median_views": 36000, "vs_avg": 0.78},
    "makeup": {"median_views": 34000, "vs_avg": 0.74, "duracion_min": 8},
    "business": {"median_views": 32000, "vs_avg": 0.69, "duracion_min": 27},
    "finance": {"median_views": 28000, "vs_avg": 0.61, "duracion_min": 2},
}

# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class ShortsScorer:
    def __init__(self, duracion_segundos: int = 60):
        self.duracion = duracion_segundos
        
    def analizar(self, guion: str, titulo: str = "", nicho: str = "") -> ResultadoAnalisis:
        """Analiza un guión de short y devuelve predicción completa."""
        
        # ══════════════════════════════════════════════════════════════════════
        # NUEVO: Validar título con datos 62B
        # ══════════════════════════════════════════════════════════════════════
        titulo_validacion = None
        if titulo:
            titulo_validacion = validar_titulo_62b(titulo, nicho)
        
        # Analizar cada ficha
        ficha1 = self._analizar_ficha1_hook(guion, titulo)
        ficha2 = self._analizar_ficha2_retention(guion)
        ficha3 = self._analizar_ficha3_engagement(guion)
        ficha4 = self._analizar_ficha4_loop(guion)
        ficha5 = self._analizar_ficha5_formato(guion)
        ficha6 = self._analizar_ficha6_originalidad(guion, titulo)
        ficha7 = self._analizar_ficha7_estructura(guion)
        
        fichas = {
            "hook": ficha1,
            "retention": ficha2,
            "engagement": ficha3,
            "loop": ficha4,
            "formato": ficha5,
            "originalidad": ficha6,
            "estructura": ficha7
        }
        
        # Contar fichas pasadas
        fichas_pasadas = sum(1 for f in fichas.values() if f.pasa)
        
        # Determinar clasificación
        clasificacion, views_min, views_max = self._calcular_clasificacion(fichas_pasadas, fichas)
        
        # ══════════════════════════════════════════════════════════════════════
        # NUEVO: Ajustar views según score de título 62B
        # ══════════════════════════════════════════════════════════════════════
        titulo_score = None
        if titulo_validacion:
            titulo_score = titulo_validacion["score"]
            # Ajustar views basado en score de título
            if titulo_score >= 90:
                views_min = int(views_min * 1.15)  # +15% por título excelente
                views_max = int(views_max * 1.15)
            elif titulo_score < 60:
                views_min = int(views_min * 0.75)  # -25% por título débil
                views_max = int(views_max * 0.75)
        
        # Ajustar por nicho 62B (legado)
        nicho_lower = nicho.lower() if nicho else ""
        for n, data in NICHOS_62B.items():
            if n in nicho_lower:
                mult = data.get("vs_avg", 1.0)
                views_min = int(views_min * mult)
                views_max = int(views_max * mult)
                break

        # ══════════════════════════════════════════════════════════════════════
        # NUEVO v8.0: Ajustar por saturación de nicho + crossover + idioma
        # Validado con 1,313 shorts reales
        # ══════════════════════════════════════════════════════════════════════
        factores_nicho = None
        if NICHO_CROSSOVER_DISPONIBLE and titulo:
            factores_nicho = calcular_multiplicador_total(titulo, guion)
            mult_nicho = factores_nicho["multiplicador_total"]

            # Aplicar multiplicador de forma moderada para no inflar predicciones
            # El multiplicador indica potencial relativo, no absoluto
            if mult_nicho >= 5.0:
                # Alto potencial: aplicar 30% del bonus
                bonus = 1.0 + (mult_nicho - 1.0) * 0.3
                views_min = int(views_min * bonus)
                views_max = int(views_max * bonus)
            elif mult_nicho > 1.5:
                # Buen potencial: aplicar 25% del bonus
                bonus = 1.0 + (mult_nicho - 1.0) * 0.25
                views_min = int(views_min * bonus)
                views_max = int(views_max * bonus)
            elif mult_nicho < 0.8:
                # Penalización por nicho saturado (aplicar completa)
                views_min = int(views_min * mult_nicho)
                views_max = int(views_max * mult_nicho)
        
        # Calcular métricas
        hook_capture = ficha1.score
        retention = ficha2.score
        
        # Detectar categoría y comentarios
        categoria = self._detectar_categoria(guion)
        comentarios_min, comentarios_max = CATEGORIAS_CONTENIDO.get(
            categoria, {"comentarios": (100, 200)}
        )["comentarios"]
        
        # Determinar ficha que falló (si alguna)
        ficha_fallo = None
        for nombre, ficha in fichas.items():
            if not ficha.pasa:
                ficha_fallo = nombre.upper()
                break
        
        # Generar explicación
        explicacion = self._generar_explicacion(fichas, categoria)
        
        # Recopilar sugerencias
        sugerencias = []
        
        # NUEVO: Añadir sugerencias de título 62B primero (son importantes)
        if titulo_validacion and titulo_validacion["tips"]:
            sugerencias.extend([f"📝 TÍTULO: {tip}" for tip in titulo_validacion["tips"][:2]])
        
        for ficha in fichas.values():
            sugerencias.extend(ficha.sugerencias)
        sugerencias = sugerencias[:7]  # Aumentado a 7 para incluir título
        
        # Determinar confianza
        if fichas_pasadas >= 6:
            confianza = "alta"
        elif fichas_pasadas >= 4:
            confianza = "media"
        else:
            confianza = "baja"
        
        # NUEVO: Bajar confianza si título es muy débil
        if titulo_score and titulo_score < 50:
            confianza = "baja" if confianza == "media" else confianza
        
        # Extraer info de factores_nicho para el resultado
        mult_nicho = factores_nicho["multiplicador_total"] if factores_nicho else None
        saturacion = factores_nicho["desglose"]["nicho"]["detalle"]["saturacion"] if factores_nicho else None
        tiene_cross = factores_nicho["desglose"]["crossover"]["detalle"]["tiene_crossover"] if factores_nicho else None

        # Añadir sugerencias de nicho/crossover si relevantes
        if factores_nicho and factores_nicho["recomendaciones"]:
            for rec in factores_nicho["recomendaciones"][:2]:
                sugerencias.insert(0, f"🎯 {rec}")

        return ResultadoAnalisis(
            clasificacion=clasificacion,
            views_min=views_min,
            views_max=views_max,
            fichas_pasadas=fichas_pasadas,
            fichas_total=7,
            retention_estimada=retention,
            hook_capture=hook_capture,
            comentarios_min=comentarios_min,
            comentarios_max=comentarios_max,
            confianza=confianza,
            explicacion=explicacion,
            sugerencias=sugerencias[:8],  # Máximo 8 sugerencias
            ficha_fallo=ficha_fallo,
            detalles_fichas=fichas,
            titulo_score=titulo_score,
            # NUEVO v8.0
            factores_nicho=factores_nicho,
            multiplicador_nicho=mult_nicho,
            saturacion_nicho=saturacion,
            tiene_crossover=tiene_cross
        )
    
    def _analizar_ficha1_hook(self, guion: str, titulo: str) -> ResultadoFicha:
        """FICHA 1: Hook Capture (0-3 segundos)"""
        texto_inicio = (guion[:200] + " " + titulo).lower()
        sugerencias = []
        
        # Buscar hooks negativos primero
        for pattern, skip_rate, tipo in HOOKS_NEGATIVOS:
            if re.search(pattern, texto_inicio):
                sugerencias.append(f"❌ Hook negativo detectado ({tipo}): causa {skip_rate}% skip rate")
                return ResultadoFicha(
                    pasa=False,
                    score=100 - skip_rate,
                    detalles=f"Hook negativo: {tipo}",
                    sugerencias=[f"Eliminar '{tipo}' del inicio", "Usar hook de curiosidad positiva"]
                )
        
        # Buscar hooks positivos
        mejor_hook = None
        mejor_score = 70  # Base
        
        for pattern, capture_rate, tipo in HOOKS_POSITIVOS:
            if re.search(pattern, texto_inicio):
                if capture_rate > mejor_score:
                    mejor_score = capture_rate
                    mejor_hook = tipo
        
        if mejor_hook:
            return ResultadoFicha(
                pasa=True,
                score=mejor_score,
                detalles=f"Hook positivo detectado: {mejor_hook}",
                sugerencias=[]
            )
        else:
            sugerencias.append("Añadir hook de curiosidad en primeros 3 segundos")
            sugerencias.append("Probar: pregunta, comparativa, revelación o ranking")
            return ResultadoFicha(
                pasa=mejor_score >= 70,
                score=mejor_score,
                detalles="Hook neutral - podría mejorarse",
                sugerencias=sugerencias
            )
    
    def _analizar_ficha2_retention(self, guion: str) -> ResultadoFicha:
        """FICHA 2: Retention (estructura y ritmo)"""
        palabras = guion.split()
        num_palabras = len(palabras)
        sugerencias = []
        
        # Calcular velocidad
        velocidad = num_palabras / self.duracion if self.duracion > 0 else 0
        
        # Detectar palabras de relleno
        relleno_total = 0
        rellenos_encontrados = []
        for pattern, penalizacion in PALABRAS_RELLENO:
            matches = re.findall(pattern, guion)
            if matches:
                relleno_total += penalizacion * len(matches)
                rellenos_encontrados.append(pattern.replace("(?i)", ""))
        
        # Detectar pattern interrupts
        interrupts = 0
        for pattern in PATTERN_INTERRUPTS:
            interrupts += len(re.findall(pattern, guion))
        
        # Calcular cebos esperados vs detectados
        cebos_esperados = self.duracion // 10
        
        # Contar oraciones como proxy de cebos
        oraciones = re.split(r'[.!?]', guion)
        oraciones = [o.strip() for o in oraciones if len(o.strip()) > 10]
        cebos_detectados = len(oraciones)
        
        # Calcular score
        score = 85  # Base
        
        # Penalizar por relleno
        score -= min(relleno_total, 20)
        
        # Penalizar por velocidad incorrecta
        if velocidad < 2.0:
            score -= 10
            sugerencias.append("Guión muy lento - añadir más contenido")
        elif velocidad > 3.5:
            score -= 5
            sugerencias.append("Guión muy rápido - reducir velocidad")
        
        # Bonificar por pattern interrupts
        score += min(interrupts * 3, 10)
        
        # Penalizar por pocos cebos
        if cebos_detectados < cebos_esperados:
            score -= (cebos_esperados - cebos_detectados) * 3
            sugerencias.append(f"Añadir más cebos/datos ({cebos_detectados} detectados, {cebos_esperados} recomendados)")
        
        if rellenos_encontrados:
            sugerencias.append(f"Eliminar relleno: {', '.join(rellenos_encontrados[:3])}")
        
        if interrupts < 2 and self.duracion >= 45:
            sugerencias.append("Añadir pattern interrupts cada 15-20 segundos")
        
        pasa = score >= 75
        
        return ResultadoFicha(
            pasa=pasa,
            score=max(score, 50),
            detalles=f"Velocidad: {velocidad:.1f} p/s | Cebos: {cebos_detectados} | Interrupts: {interrupts}",
            sugerencias=sugerencias
        )
    
    def _analizar_ficha3_engagement(self, guion: str) -> ResultadoFicha:
        """FICHA 3: Engagement (potencial de comentarios)"""
        sugerencias = []
        score = 70  # Base
        
        # Detectar triggers de engagement
        triggers_encontrados = []
        for pattern, bonus, tipo in ENGAGEMENT_TRIGGERS:
            if re.search(pattern, guion):
                score += bonus
                triggers_encontrados.append(tipo)
        
        # Detectar categoría
        categoria = self._detectar_categoria(guion)
        mult = CATEGORIAS_CONTENIDO.get(categoria, {}).get("engagement_mult", 1.0)
        
        score = int(score * mult)
        
        if not triggers_encontrados:
            sugerencias.append("Añadir pregunta al final invitando a comentar")
            sugerencias.append("Incluir afirmación que genere debate")
        
        if categoria == "educativo":
            sugerencias.append("Considerar añadir elemento de ranking o comparativa para más engagement")
        
        pasa = score >= 75 or len(triggers_encontrados) >= 1
        
        return ResultadoFicha(
            pasa=pasa,
            score=min(score, 100),
            detalles=f"Categoría: {categoria} | Triggers: {len(triggers_encontrados)}",
            sugerencias=sugerencias
        )
    
    def _analizar_ficha4_loop(self, guion: str) -> ResultadoFicha:
        """FICHA 4: Loop/Replay potential"""
        sugerencias = []
        score = 70  # Base
        
        # Detectar giro final
        final = guion[-300:].lower() if len(guion) > 300 else guion.lower()
        
        giros_final = [
            r"(?i)pero (lo más|aquí viene)",
            r"(?i)(y )?esto es lo (más )?loco",
            r"(?i)solo (uno|una)",
            r"(?i)la (única|único)",
            r"(?i)ningún otro",
            r"(?i)el (único|única) que",
        ]
        
        tiene_giro = any(re.search(p, final) for p in giros_final)
        
        if tiene_giro:
            score += 15
        else:
            sugerencias.append("Añadir giro/revelación sorpresa al final")
        
        # Detectar datos densos (números, comparativas)
        numeros = len(re.findall(r'\d+', guion))
        if numeros >= 3:
            score += 5
        
        # Detectar listas
        if re.search(r'(?i)(primero|segundo|tercero|por último|finalmente)', guion):
            score += 5
        
        pasa = score >= 75
        
        return ResultadoFicha(
            pasa=pasa,
            score=score,
            detalles=f"Giro final: {'Sí' if tiene_giro else 'No'} | Datos: {numeros}",
            sugerencias=sugerencias
        )
    
    def _analizar_ficha5_formato(self, guion: str) -> ResultadoFicha:
        """FICHA 5: Formato técnico"""
        palabras = len(guion.split())
        sugerencias = []
        
        # Rangos óptimos por duración
        rangos = {
            30: (75, 90),
            45: (110, 135),
            60: (150, 180),
            90: (225, 270)
        }
        
        rango = rangos.get(self.duracion, (150, 180))
        min_palabras, max_palabras = rango
        
        if palabras < min_palabras:
            score = 70
            sugerencias.append(f"Guión corto ({palabras} palabras). Añadir {min_palabras - palabras} más")
        elif palabras > max_palabras:
            score = 75
            sugerencias.append(f"Guión largo ({palabras} palabras). Reducir {palabras - max_palabras}")
        else:
            score = 90
        
        pasa = score >= 75
        
        return ResultadoFicha(
            pasa=pasa,
            score=score,
            detalles=f"Palabras: {palabras} (óptimo: {min_palabras}-{max_palabras})",
            sugerencias=sugerencias
        )
    
    def _analizar_ficha6_originalidad(self, guion: str, titulo: str) -> ResultadoFicha:
        """FICHA 6: Originalidad (básico - sin acceso a datos externos)"""
        # Esta ficha es limitada sin acceso a datos de competencia
        # Se basa en detectar patrones genéricos vs específicos
        
        sugerencias = []
        score = 80  # Asumimos originalidad media
        
        # Detectar afirmaciones genéricas
        genericos = [
            r"(?i)todos saben",
            r"(?i)como siempre",
            r"(?i)obviamente",
            r"(?i)claramente",
            r"(?i)sin duda",
        ]
        
        for pattern in genericos:
            if re.search(pattern, guion):
                score -= 5
        
        # Detectar datos específicos (señal de originalidad)
        if re.search(r'\d+%', guion):  # Porcentajes
            score += 5
        if re.search(r'\d{4}', guion):  # Años
            score += 3
        
        pasa = score >= 70
        
        return ResultadoFicha(
            pasa=pasa,
            score=score,
            detalles="Análisis básico de originalidad",
            sugerencias=sugerencias if sugerencias else ["Añadir datos específicos que otros no mencionan"]
        )
    
    def _analizar_ficha7_estructura(self, guion: str) -> ResultadoFicha:
        """FICHA 7: Estructura temporal"""
        sugerencias = []
        
        # Dividir en secciones aproximadas
        partes = len(guion) // 4
        inicio = guion[:partes]
        desarrollo = guion[partes:partes*3]
        final = guion[partes*3:]
        
        score = 80
        
        # Verificar que inicio es impactante (más corto y denso)
        palabras_inicio = len(inicio.split())
        if palabras_inicio > 40:
            score -= 10
            sugerencias.append("Inicio demasiado largo - ir al grano más rápido")
        
        # Verificar que final tiene punch
        tiene_punch = any([
            re.search(r'(?i)pero', final),
            re.search(r'(?i)lo más', final),
            re.search(r'(?i)único', final),
            re.search(r'[!?]', final),
        ])
        
        if not tiene_punch:
            score -= 10
            sugerencias.append("Final sin punch - añadir giro o pregunta")
        
        pasa = score >= 70
        
        return ResultadoFicha(
            pasa=pasa,
            score=score,
            detalles=f"Estructura: inicio-desarrollo-clímax",
            sugerencias=sugerencias
        )
    
    def _detectar_categoria(self, guion: str) -> str:
        """Detecta la categoría de contenido"""
        for categoria, config in CATEGORIAS_CONTENIDO.items():
            for pattern in config["patterns"]:
                if re.search(pattern, guion):
                    return categoria
        return "educativo"  # Default
    
    def _calcular_clasificacion(self, fichas_pasadas: int, fichas: dict) -> Tuple[str, int, int]:
        """Calcula clasificación y rango de views"""
        
        # Verificar si ficha 1 (hook) falló - crítico
        if not fichas["hook"].pasa:
            return "FLOP (<200K)", 50000, 150000
        
        # Verificar si ficha 2 (retention) falló - crítico
        if not fichas["retention"].pasa:
            return "BAJO (200K-400K)", 100000, 300000
        
        if fichas_pasadas >= 7:
            return "VIRAL (1M+)", 1000000, 5000000
        elif fichas_pasadas >= 6:
            return "SOLID-VIRAL (700K-1M)", 700000, 1200000
        elif fichas_pasadas >= 5:
            return "SOLID (400-700K)", 400000, 700000
        elif fichas_pasadas >= 4:
            return "AVERAGE (200-400K)", 200000, 400000
        elif fichas_pasadas >= 3:
            return "BAJO (100-200K)", 100000, 200000
        else:
            return "FLOP (<100K)", 50000, 100000
    
    def _generar_explicacion(self, fichas: dict, categoria: str) -> str:
        """Genera explicación del análisis"""
        partes = []
        
        # Hook
        if fichas["hook"].pasa:
            partes.append(f"✅ HOOK: {fichas['hook'].detalles}")
        else:
            partes.append(f"❌ HOOK: {fichas['hook'].detalles}")
        
        # Retention
        if fichas["retention"].pasa:
            partes.append(f"✅ RETENTION: {fichas['retention'].detalles}")
        else:
            partes.append(f"❌ RETENTION: {fichas['retention'].detalles}")
        
        # Engagement
        partes.append(f"📊 ENGAGEMENT: {fichas['engagement'].detalles}")
        
        # Categoría
        partes.append(f"📁 Categoría detectada: {categoria}")
        
        return "\n".join(partes)


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIÓN DE ACCESO RÁPIDO
# ═══════════════════════════════════════════════════════════════════════════════

def evaluar_short_rapido(guion: str, titulo: str = "", nicho: str = "", duracion: int = 60) -> dict:
    """
    Función de acceso rápido para evaluar un short.
    Retorna diccionario compatible con el sistema anterior.

    NUEVO v8.0:
    - titulo_score: Score de título 62B
    - multiplicador_nicho: Factor de saturación/crossover
    - saturacion_nicho: "baja"/"media"/"alta"/"muy_alta"
    - tiene_crossover: bool
    - factores_nicho: Desglose completo
    """
    scorer = ShortsScorer(duracion_segundos=duracion)
    resultado = scorer.analizar(guion, titulo, nicho)

    return {
        "resultado": resultado.clasificacion,
        "views_min": resultado.views_min,
        "views_max": resultado.views_max,
        "comentarios_min": resultado.comentarios_min,
        "comentarios_max": resultado.comentarios_max,
        "retention": resultado.retention_estimada,
        "hook_capture": resultado.hook_capture,
        "confianza": resultado.confianza,
        "explicacion": resultado.explicacion,
        "sugerencias": resultado.sugerencias,
        "ficha_fallo": resultado.ficha_fallo,
        "fichas_pasadas": resultado.fichas_pasadas,
        "fichas_total": resultado.fichas_total,
        "titulo_score": resultado.titulo_score,
        # NUEVO v8.0: Factores de nicho/crossover
        "multiplicador_nicho": resultado.multiplicador_nicho,
        "saturacion_nicho": resultado.saturacion_nicho,
        "tiene_crossover": resultado.tiene_crossover,
        "factores_nicho": resultado.factores_nicho
    }


# ═══════════════════════════════════════════════════════════════════════════════
# TEST
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Test con ejemplo real
    guion_test = """
    ¿Cuál es el jutsu más DEVASTADOR de cada Hokage? Algunos son tan bestias que hasta están prohibidos en combate.
    Todos los Hokages tienen poder de sobra, pero cada uno dejó su marca con una técnica que los define.
    Hashirama Senju creó el Shin Suusenju, las 1000 manos verdaderas, un monstruo de madera gigante con miles de brazos, capaz de aplastar cualquier cosa.
    De hecho, fue la única técnica que pudo derrotar al susano perfecto de Madara.
    Tobirama Senju inventó el temido Edo Tensei, la reencarnación del mundo impuro, un jutsu prohibido que literalmente trae a los muertos de vuelta.
    Irónicamente, su creación casi destruye al mundo ninja entero en la cuarta guerra.
    Y finalmente, Naruto Uzumaki llevó el Rasengan a otro nivel con el Rasen Shuriken, un arma de destrucción masiva que corta a nivel celular.
    Pero aquí viene lo más loco. Solo una de todas estas técnicas fue prohibida para su propio creador.
    ¿Cuál crees que es la más poderosa?
    """
    
    resultado = evaluar_short_rapido(guion_test, "¿Cuál es el jutsu más DEVASTADOR de cada Hokage?", "anime")
    
    print("=" * 60)
    print(f"RESULTADO: {resultado['resultado']}")
    print(f"Views: {resultado['views_min']:,} - {resultado['views_max']:,}")
    print(f"Fichas: {resultado['fichas_pasadas']}/{resultado['fichas_total']}")
    print(f"Hook Capture: {resultado['hook_capture']:.1f}%")
    print(f"Retention: {resultado['retention']:.1f}%")
    print("=" * 60)
    print("EXPLICACIÓN:")
    print(resultado['explicacion'])
    print("=" * 60)
    print("SUGERENCIAS:")
    for s in resultado['sugerencias']:
        print(f"  • {s}")
