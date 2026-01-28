#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Predictor Evolutivo - Analizador de Guiones v3.0
Detecta patrones de viralidad basados en:
- Análisis de 1313 shorts reales (1173 con métricas)
- Investigación científica (150+ papers): Berger 2011/2012, Brady 2017, Rathje 2021

PATRONES CIENTÍFICOS CLAVE:
- AROUSAL > VALENCE: Emociones de alta activación (+20-40% shares) - Berger 2011
- OUT-GROUP ANIMOSITY: Enemigo identificable (+67% shares) - Rathje 2021
- MORAL-EMOTIONAL: +20% RT por palabra moral-emocional - Brady 2017
- CURIOSITY GAP: Información incompleta crea impulso - Loewenstein 1994

PATRONES DE DATOS REALES (317 shorts validados):
- CATALIZADORES: destruye (+127%), nunca/nadie (+60%), menos uno, el peor
- FRACASOS: Preguntas sin catalizador (-17%), emojis, genérico ("ESTO")

NUEVO v3.0 - SATURACIÓN DE NICHO + CROSSOVER (1,313 shorts validados):
- JJK (trending): 5.2x multiplicador, 14% tasa viral
- Crossover externo (IA): hasta 54x multiplicador
- Naruto (saturado): 1.0x baseline, 1.1% tasa viral
- Inglés: 3.9x más views que español
"""

import re
from typing import Dict, List, Tuple
import sys
from pathlib import Path

# Importar módulo de nicho/crossover
try:
    BASE_DIR = Path(__file__).parent.parent.parent
    sys.path.insert(0, str(BASE_DIR))
    from modules.nicho_crossover import (
        calcular_multiplicador_total,
        detectar_saturacion_nicho,
        detectar_crossover_externo,
        detectar_idioma,
        obtener_animes_trending,
        obtener_crossovers_sugeridos
    )
    NICHO_CROSSOVER_DISPONIBLE = True
except ImportError:
    NICHO_CROSSOVER_DISPONIBLE = False


# =============================================================================
# PALABRAS Y PATRONES
# =============================================================================

# Palabras de OPINIÓN FUERTE (virales las usan)
PALABRAS_OPINION = [
    "patético", "pathetic", "ridículo", "ridiculous", "absurdo", "absurd",
    "increíble", "incredible", "horrible", "terrible", "brutal", "bestial",
    "tóxico", "toxic", "peor", "worst", "mejor", "best", "nadie", "nobody",
    "todos", "everyone", "siempre", "always", "nunca", "never", "jamás",
    "mentira", "lie", "verdad", "truth", "trampa", "trap", "error", "mistake",
    "destruye", "destroys", "arruina", "ruins", "perfecto", "perfect",
    "imposible", "impossible", "obvio", "obvious", "secreto", "secret",
    "oculto", "hidden", "prohibido", "forbidden", "ilegal", "illegal"
]

# Palabras de EMOCIÓN INTENSA
PALABRAS_EMOCION = [
    "hermoso", "beautiful", "odio", "hate", "amo", "love", "miedo", "fear",
    "locura", "madness", "genio", "genius", "estúpido", "stupid", "idiota",
    "brillante", "brilliant", "épico", "epic", "legendario", "legendary",
    "desastre", "disaster", "caos", "chaos", "explosivo", "explosive",
    "salvaje", "savage", "loco", "crazy", "insano", "insane", "demente",
    "voló la mente", "blew my mind", "sin palabras", "speechless"
]

# Frases de CONFLICTO/PROVOCACIÓN
FRASES_CONFLICTO = [
    "nadie puede", "nobody can", "nadie quiere admitir", "no one wants to admit",
    "están equivocados", "they're wrong", "todo el mundo cree", "everyone thinks",
    "la verdad es que", "the truth is", "te mintieron", "they lied",
    "lo que no te dicen", "what they don't tell you", "problema que nadie menciona",
    "y esto es lo gordo", "pero aquí viene lo gordo", "y aquí está el detalle",
    "falso", "wrong", "error total", "ni de coña", "no way"
]

# Frases de CURIOSIDAD GAP (historia)
FRASES_CURIOSIDAD = [
    "lo que pasó después", "what happened next", "y entonces", "and then",
    "pero espera", "but wait", "y aquí viene", "here's the thing",
    "nadie esperaba", "nobody expected", "sorpresa", "surprise",
    "el giro", "the twist", "no vas a creer", "you won't believe",
    "descubrí", "i discovered", "me dejó", "left me", "cambió todo"
]

# Frases EDUCATIVAS/NEUTRAS (fracasos las usan mucho)
FRASES_EDUCATIVAS = [
    "sabían que", "did you know", "dato curioso", "fun fact",
    "en realidad", "actually", "técnicamente", "technically",
    "según", "according to", "estudios muestran", "studies show",
    "la razón es", "the reason is", "esto significa", "this means",
    "básicamente", "basically", "simplemente", "simply",
    "veamos", "let's see", "analicemos", "let's analyze"
]


# =============================================================================
# CATALIZADORES VIRALES (validado con 317 shorts, 5K+ views)
# Datos: Catalizador = +65% views, Destrucción = +127% views
# =============================================================================

# Verbos de DESTRUCCIÓN/ACCIÓN VIOLENTA (+127% views - EL MÁS POTENTE)
CATALIZADORES_DESTRUCCION = [
    "destruye", "destroys", "destruyen", "destroy", "destruyó",
    "arruina", "ruins", "arruinó", "ruined",
    "olvidó", "forgot", "olvidaron", "forgotten", "olvida",
    "fracasó", "failed", "fracasaron", "fracasa",
    "muriendo", "dying", "muere", "dies", "murió",
    "corregir", "fix", "corrigió", "fixed",
    "rompe", "breaks", "rompió", "broke",
    "mata", "kills", "mató", "killed",
    "traicionó", "betrayed", "traiciona", "betrays",
    "borró", "erased", "borra", "erases",
    "acabó", "ended", "acaba", "acabar",
    "eliminó", "eliminated", "elimina"
]

# Frases de ACUSACIÓN/ENGAÑO (genera indignación)
CATALIZADORES_ACUSACION = [
    "hizo trampa", "cheated", "hace trampa",
    "mintió", "lied", "miente", "lies",
    "engañó", "deceived", "engaña",
    "robó", "stole", "roba",
    "copió", "copied", "copia",
    "manipuló", "manipulated", "manipula",
    "ocultó", "hid", "oculta", "escondió"
]

# Frases de EXCLUSIÓN (genera curiosidad extrema)
CATALIZADORES_EXCLUSION = [
    "except one", "menos uno", "menos una",
    "solo uno", "solo una", "only one",
    "el único", "la única", "the only",
    "ninguno excepto", "none except",
    "todos menos", "all but",
    "nadie excepto", "nobody except",
    "y no es quien crees", "and it's not who you think"
]

# Frases de NEGACIÓN TOTAL (valida con datos: +60% en 500K+)
CATALIZADORES_NEGACION = [
    "nunca", "never", "jamás",
    "nadie", "nobody", "no one",
    "ninguno", "none", "ningún",
    "no es", "is not", "isn't",
    "no puede", "cannot", "can't",
    "no era", "was not", "wasn't"
]

# Frases de PARADOJA (cognitive hook)
CATALIZADORES_PARADOJA = [
    "invicto que siempre pierde", "undefeated who always loses",
    "el más fuerte que nunca gana", "strongest who never wins",
    "el héroe que es villano", "hero who is villain",
    "protege destruyendo", "protects by destroying",
    "salvó matando", "saved by killing",
    "ganó perdiendo", "won by losing",
    "el mejor que es el peor", "best who is worst"
]

# Comparaciones EXTREMAS (polariza audiencia)
CATALIZADORES_COMPARACION = [
    "el peor", "the worst", "el mejor", "the best",
    "más fuerte que", "stronger than",
    "más débil que", "weaker than",
    "weakest", "strongest",
    "más tóxica", "most toxic", "más tóxico",
    "not even close", "ni de cerca",
    "y no está ni cerca", "and it's not close",
    "sobrevalorado", "overrated", "sobrevalorada",
    "más rota", "most broken", "más roto"
]


# =============================================================================
# PATRONES CIENTÍFICOS (Berger 2011, Brady 2017, Rathje 2021)
# =============================================================================

# HIGH AROUSAL - Emociones de alta activación (+20-40% shares - Berger 2011)
PALABRAS_HIGH_AROUSAL = [
    # Ira/Indignación (arousal muy alto - más viral)
    "indignante", "outrageous", "inaceptable", "unacceptable", "vergonzoso",
    "shameful", "escandaloso", "scandalous", "imperdonable", "unforgivable",

    # Ansiedad/Miedo (arousal alto)
    "aterrador", "terrifying", "escalofriante", "chilling", "perturbador",
    "disturbing", "inquietante", "unsettling", "peligroso", "dangerous",

    # Asombro/Excitación (arousal alto positivo)
    "impactante", "shocking", "alucinante", "mind-blowing", "explosivo",
    "explosive", "brutal", "insano", "insane", "épico", "epic",

    # Urgencia
    "urgente", "urgent", "ahora", "now", "ya", "inmediatamente"
]

# LOW AROUSAL - Palabras tibias (NO viralizan - Berger 2011)
PALABRAS_LOW_AROUSAL = [
    "interesante", "interesting", "curioso", "curious", "notable", "notable",
    "relevante", "relevant", "significativo", "significant", "importante",
    "cabe destacar", "worth noting", "es posible", "it's possible"
]

# OUT-GROUP ANIMOSITY - Enemigo identificable (+67% shares - Rathje 2021)
FRASES_OUTGROUP = [
    # Contra grupo específico
    "fans de", "fans of", "los que creen", "those who think",
    "la gente que", "people who", "los que dicen", "those who say",

    # Nosotros vs Ellos
    "están equivocados", "they're wrong", "no entienden", "don't understand",
    "se niegan a ver", "refuse to see", "ignoran que", "ignore that",

    # Llamada tribal
    "verdaderos fans", "true fans", "los que saben", "those who know"
]

# MORAL-EMOTIONAL - +20% RT por palabra (Brady 2017)
PALABRAS_MORAL_EMOCIONAL = [
    # Moral positiva
    "justo", "just", "correcto", "right", "merecido", "deserved",
    "honesto", "honest", "leal", "loyal", "valiente", "brave",

    # Moral negativa (más viral según datos)
    "injusto", "unjust", "traición", "betrayal", "cobarde", "coward",
    "hipócrita", "hypocrite", "corrupto", "corrupt", "egoísta", "selfish",
    "despreciable", "despicable", "vil", "vile"
]

# PATRONES DE FRACASO (validado con 789 videos)
# Estos patrones son 9-16x más frecuentes en fracasos
PATRONES_FRACASO = [
    # Genérico sin especificidad
    "esto es", "this is", "esto te", "esto va",

    # What-if / Fanmade (9.3x-9.6x más en fracasos)
    "what if", "y si", "qué pasaría si", "imagina que", "fanmade", "whatif",
    "hubiera", "would have", "si hubiera", "if he had",

    # Clickbait vacío
    "no creerás", "increíble lo que", "mira lo que"
]

# FRANQUICIAS (validado con 789 videos)
# JJK: 497K avg, 31% tasa viralidad
# Naruto: 30K avg, 0.5% tasa viralidad
# ACTUALIZADO v3.0 con datos de 1,313 shorts:
# - JJK: 212K avg, 14% tasa viral, 5.2x multiplicador
# - Naruto: 41K avg, 1.1% tasa viral, 1.0x multiplicador
FRANQUICIAS_TIER = {
    "S": ["jujutsu", "jjk", "gojo", "sukuna", "megumi", "yuji", "itadori", "maldicion", "kaisen",
          "dandadan", "kaiju no 8", "kaiju"],  # NUEVO: Animes trending 2024-2025
    "A": ["one piece", "onepiece", "luffy", "zoro", "yonko", "oda", "mugiwara",
          "frieren", "chainsaw", "spy family"],  # Franquicias fuertes
    "B": ["bleach", "ichigo", "bankai", "shinigami", "demon slayer", "kimetsu"],
    "C": ["naruto", "sasuke", "kakashi", "hokage", "uchiha", "uzumaki"],  # Saturada
    "D": ["dragon ball", "goku", "vegeta", "saiyan", "boruto"],  # Muy saturada (boruto movido a D)
}

# Palabras que correlacionan con FRACASO (validado)
PALABRAS_FRACASO = [
    "boruto",  # 16.6x más en fracasos
    "fanmade",  # 9.6x
    "whatif",  # 9.3x
    "saitama",  # 8.1x
    "onepunchman",  # 7.9x
    "bluelock",  # 4.4x
    "hubiera",  # 2.9x
]

# Regex para detectar emojis (correlación NEGATIVA con viralidad)
EMOJIS_PATTERN = re.compile(
    "["
    "\U0001F600-\U0001F64F"  # emoticons
    "\U0001F300-\U0001F5FF"  # symbols & pictographs
    "\U0001F680-\U0001F6FF"  # transport & map
    "\U0001F1E0-\U0001F1FF"  # flags
    "\U00002702-\U000027B0"
    "\U000024C2-\U0001F251"
    "]+", flags=re.UNICODE
)


# =============================================================================
# FUNCIONES DE ANÁLISIS
# =============================================================================

def normalizar(texto: str) -> str:
    """Normaliza texto quitando acentos."""
    reemplazos = {
        'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
        'ä': 'a', 'ë': 'e', 'ï': 'i', 'ö': 'o', 'ü': 'u',
        'ñ': 'n', 'ç': 'c'
    }
    texto = texto.lower()
    for original, reemplazo in reemplazos.items():
        texto = texto.replace(original, reemplazo)
    return texto


def contar_patrones(texto: str, patrones: List[str]) -> Tuple[int, List[str]]:
    """Cuenta cuántos patrones aparecen en el texto."""
    texto_norm = normalizar(texto)
    encontrados = []
    for patron in patrones:
        patron_norm = normalizar(patron)
        if patron_norm in texto_norm:
            encontrados.append(patron)
    return len(encontrados), encontrados


def detectar_emojis(texto: str) -> int:
    """
    Detecta emojis en el texto.
    Emojis correlacionan NEGATIVAMENTE con viralidad en datos reales.
    """
    return len(EMOJIS_PATTERN.findall(texto))


def detectar_especificidad(titulo: str) -> Tuple[bool, str]:
    """
    Detecta si el título es específico o genérico.

    ESPECÍFICO (viral): "Yoruichi DESTRUYE a los capitanes"
    GENÉRICO (fracaso): "ESTO te dejará sin palabras"

    Retorna (es_especifico, tipo)
    """
    titulo_lower = titulo.lower()

    # Patrones genéricos (malo)
    for gen in ["esto es", "esto te", "esto va", "mira esto", "this is"]:
        if gen in titulo_lower:
            return False, "generico"

    # Patrones específicos (bueno) - nombre propio + verbo de acción
    if re.search(r'[A-Z][a-záéíóú]+\s+(destruye|humilla|vs|contra|derrota)', titulo):
        return True, "especifico_con_accion"

    # Superlativo específico: "el/la más X de Y"
    if re.search(r'(el|la|los|las)\s+m[aá]s\s+\w+\s+de\s+\w+', titulo_lower):
        return True, "superlativo_especifico"

    return True, "neutral"


def calcular_arousal_score(texto: str) -> Tuple[float, List[str]]:
    """
    Calcula el nivel de arousal (activación emocional) del texto.
    Basado en Berger 2011: High arousal = +20-40% más shares

    Retorna (score 0-100, palabras encontradas)
    """
    high_count, high_found = contar_patrones(texto, PALABRAS_HIGH_AROUSAL)
    low_count, _ = contar_patrones(texto, PALABRAS_LOW_AROUSAL)

    # Score: high arousal suma, low arousal resta
    score = (high_count * 15) - (low_count * 10)
    score = max(0, min(100, score + 30))  # Base de 30

    return score, high_found


def detectar_outgroup(texto: str) -> Tuple[int, List[str], bool]:
    """
    Detecta animosidad hacia out-group.
    Rathje 2021: +67% shares cuando hay enemigo identificable.

    Retorna (count, frases, tiene_enemigo_claro)
    """
    count, found = contar_patrones(texto, FRASES_OUTGROUP)

    # Detectar si hay un "enemigo" específico nombrado
    tiene_enemigo = bool(re.search(
        r'(fans de \w+|los que|quienes|people who).*(equivocad|no entiend|ignoran|wrong)',
        texto.lower()
    ))

    return count, found, tiene_enemigo


def detectar_franquicia(titulo: str, guion: str = "") -> Dict:
    """
    Detecta la franquicia del contenido y su tier de viralidad.
    VALIDADO con 789 videos:
    - JJK (Tier S): 497K avg, 31% tasa viralidad
    - Naruto (Tier C): 30K avg, 0.5% tasa viralidad

    Retorna:
    - franquicia: nombre de la franquicia
    - tier: S/A/B/C/D
    - multiplicador: factor de dificultad
    - advertencia: si la franquicia está saturada
    """
    texto = normalizar(f"{titulo} {guion}")

    for tier, keywords in FRANQUICIAS_TIER.items():
        for kw in keywords:
            if kw in texto:
                multiplicadores = {"S": 1.5, "A": 1.2, "B": 1.0, "C": 0.6, "D": 0.3}
                advertencias = {
                    "S": "",
                    "A": "",
                    "B": "",
                    "C": "Franquicia SATURADA (0.5% tasa viralidad). Necesita catalizador fuerte.",
                    "D": "Franquicia MUY SATURADA. Muy difícil viralizar."
                }
                return {
                    "franquicia": kw,
                    "tier": tier,
                    "multiplicador": multiplicadores[tier],
                    "advertencia": advertencias[tier]
                }

    return {
        "franquicia": "otro",
        "tier": "B",
        "multiplicador": 1.0,
        "advertencia": ""
    }


def detectar_numeros_titulo(titulo: str) -> Dict:
    """
    Detecta números en el título.
    VALIDADO con 789 videos:
    - Con número: 34K avg views
    - Sin número: 99K avg views (+186%)
    - Virales: 8.1% tienen números
    - Fracasos: 15.7% tienen números
    """
    tiene_numero = bool(re.search(r'\d', titulo))

    # Excepción: números como parte de nombres (Gear 5, etc.)
    excepciones = ["gear 5", "gear5", "boruto 2", "part 2", "season 2"]
    es_excepcion = any(exc in titulo.lower() for exc in excepciones)

    return {
        "tiene_numero": tiene_numero and not es_excepcion,
        "penalizacion": -15 if (tiene_numero and not es_excepcion) else 0,
        "advertencia": "Números en título = -186% views (dato: 8% virales vs 16% fracasos)" if tiene_numero and not es_excepcion else ""
    }


def detectar_palabras_fracaso(titulo: str, guion: str) -> Dict:
    """
    Detecta palabras que correlacionan fuertemente con fracasos.
    VALIDADO con 789 videos.
    """
    texto = normalizar(f"{titulo} {guion}")
    encontradas = []

    for palabra in PALABRAS_FRACASO:
        if palabra in texto:
            encontradas.append(palabra)

    return {
        "encontradas": encontradas,
        "penalizacion": len(encontradas) * -10,
        "advertencia": f"Palabras de fracaso detectadas: {', '.join(encontradas)}" if encontradas else ""
    }


def detectar_posicion_hook(guion: str) -> Dict:
    """
    Detecta si el contenido provocativo está al INICIO o al FINAL.
    DATO VALIDADO: Virales (616K+) ponen la acusación en primeras 3 frases.
    Fracasos relativos (240K) guardan el "punch" para el final.

    Retorna:
    - hook_al_inicio: bool (el contenido provocativo está al principio)
    - score_inicio: 0-100 (densidad emocional en primera mitad)
    - score_final: 0-100 (densidad emocional en segunda mitad)
    - problema: str (descripción si hay problema)
    - sugerencia: str (cómo mejorar)
    """
    if not guion or len(guion) < 100:
        return {
            "hook_al_inicio": False,
            "score_inicio": 0,
            "score_final": 0,
            "problema": "Guion muy corto para analizar",
            "sugerencia": ""
        }

    # Dividir guion en primera y segunda mitad
    mitad = len(guion) // 2
    primera_mitad = guion[:mitad].lower()
    segunda_mitad = guion[mitad:].lower()

    # También analizar las primeras 3 oraciones (hook crítico)
    oraciones = re.split(r'[.!?]', guion)
    primeras_3 = ' '.join(oraciones[:3]).lower() if len(oraciones) >= 3 else primera_mitad

    # Palabras de ataque/acusación (deben estar al INICIO para viral)
    palabras_ataque = [
        "olvidó", "forgot", "abandonó", "abandoned",
        "mintió", "lied", "falló", "failed",
        "arruinó", "ruined", "destruyó", "destroyed",
        "tienen razón", "they're right", "es verdad", "it's true",
        "sin sentido", "makes no sense", "sin explicación",
        "lo peor", "the worst", "es patético", "pathetic",
        "nadie puede defender", "nobody can defend",
        "están equivocados", "they're wrong"
    ]

    # Palabras de alta emoción
    palabras_emocion_alta = [
        "brutal", "aterrador", "terrifying", "locura", "madness",
        "cabrea", "pissed", "indignante", "outrageous",
        "rotas", "broken", "imperdonable", "unforgivable",
        "escandaloso", "scandalous", "increíble", "incredible"
    ]

    # Validación tribal (MUY importante al inicio)
    validacion_tribal = [
        "fans tienen razón", "fans have right", "los fans llevan",
        "todos sabemos", "we all know", "la comunidad sabe",
        "nadie puede negar", "nobody can deny"
    ]

    # Contar en cada sección
    ataque_inicio, _ = contar_patrones(primeras_3, palabras_ataque)
    ataque_final, _ = contar_patrones(segunda_mitad, palabras_ataque)

    emocion_inicio, _ = contar_patrones(primera_mitad, palabras_emocion_alta)
    emocion_final, _ = contar_patrones(segunda_mitad, palabras_emocion_alta)

    tribal_inicio, _ = contar_patrones(primeras_3, validacion_tribal)

    # Calcular scores
    score_inicio = min(100, (ataque_inicio * 20) + (emocion_inicio * 15) + (tribal_inicio * 25))
    score_final = min(100, (ataque_final * 20) + (emocion_final * 15))

    # Determinar si hook está bien posicionado
    hook_al_inicio = score_inicio >= 25 and score_inicio > score_final

    # Problema y sugerencia
    if hook_al_inicio:
        problema = ""
        sugerencia = "ÓPTIMO: Acusación/emoción al inicio - patrón de 600K+ views"
    elif score_final > score_inicio and score_final >= 30:
        problema = "HOOK AL FINAL: El contenido provocativo está al final, no al inicio"
        sugerencia = "MOVER la acusación a las PRIMERAS 3 frases. Los 600K+ no 'guardan' el punch"
    elif score_inicio < 20 and score_final < 20:
        problema = "SIN PUNCH: Falta contenido provocativo en todo el guion"
        sugerencia = "Añadir acusación + validación tribal ('fans tienen razón') al INICIO"
    else:
        problema = "HOOK DÉBIL: Contenido provocativo insuficiente al inicio"
        sugerencia = "Empezar con acusación directa, no con pregunta o contexto"

    return {
        "hook_al_inicio": hook_al_inicio,
        "score_inicio": score_inicio,
        "score_final": score_final,
        "tiene_tribal": tribal_inicio > 0,
        "problema": problema,
        "sugerencia": sugerencia
    }


def detectar_catalizador(titulo: str, guion: str) -> Dict:
    """
    Detecta si el guion tiene un CATALIZADOR viral.
    VALIDADO con 317 shorts (5K+ views):
    - Catalizador = +65% views promedio
    - Destrucción = +127% views (el más potente)
    - Pregunta SIN catalizador = -17% views

    Retorna:
    - tiene_catalizador: bool
    - tipo: str (DESTRUCCION/ACUSACION/NEGACION/EXCLUSION/COMPARACION/PARADOJA/NINGUNO)
    - score: 0-100
    - encontrados: lista de catalizadores detectados
    - en_titulo: bool (crítico - debe estar en título)
    - es_pregunta: bool
    - pregunta_sin_cat: bool (penalización)
    """
    titulo_lower = titulo.lower()
    texto_completo = f"{titulo} {guion}".lower()

    # Detectar si es pregunta
    es_pregunta = '?' in titulo or titulo.startswith('¿')

    resultados = {
        "destruccion": contar_patrones(titulo_lower, CATALIZADORES_DESTRUCCION),
        "acusacion": contar_patrones(titulo_lower, CATALIZADORES_ACUSACION),
        "negacion": contar_patrones(titulo_lower, CATALIZADORES_NEGACION),
        "exclusion": contar_patrones(texto_completo, CATALIZADORES_EXCLUSION),
        "comparacion": contar_patrones(titulo_lower, CATALIZADORES_COMPARACION),
        "paradoja": contar_patrones(texto_completo, CATALIZADORES_PARADOJA)
    }

    # Verificar si está en el TÍTULO (crítico)
    cat_en_titulo = {
        "destruccion": resultados["destruccion"][0] > 0,
        "acusacion": resultados["acusacion"][0] > 0,
        "negacion": resultados["negacion"][0] > 0,
        "exclusion": contar_patrones(titulo_lower, CATALIZADORES_EXCLUSION)[0] > 0,
        "comparacion": resultados["comparacion"][0] > 0,
        "paradoja": contar_patrones(titulo_lower, CATALIZADORES_PARADOJA)[0] > 0
    }

    # Calcular score (PESOS VALIDADOS con 789 videos)
    # EXCLUSION: 310K avg (mejor!)
    # DESTRUCCION: 187K avg
    # NEGACION: 91K avg
    # SIN_CATALIZADOR: 84K avg
    # COMPARACION: 40K avg (peor que nada!)
    score = 0
    tipo_principal = "NINGUNO"
    encontrados = []
    en_titulo = False

    # EXCLUSIÓN = +60 puntos (310K avg - EL MEJOR CATALIZADOR)
    if resultados["exclusion"][0] > 0:
        score += 60 if cat_en_titulo["exclusion"] else 25
        tipo_principal = "EXCLUSION"
        encontrados.extend(resultados["exclusion"][1])
        en_titulo = cat_en_titulo["exclusion"]

    # DESTRUCCIÓN en título = +50 puntos (187K avg)
    if resultados["destruccion"][0] > 0:
        score += 50 if cat_en_titulo["destruccion"] else 20
        if tipo_principal == "NINGUNO":
            tipo_principal = "DESTRUCCION"
        encontrados.extend(resultados["destruccion"][1])
        en_titulo = en_titulo or cat_en_titulo["destruccion"]

    # ACUSACIÓN en título = +40 puntos (hizo trampa, mintió, engañó)
    if resultados["acusacion"][0] > 0:
        score += 40 if cat_en_titulo["acusacion"] else 15
        if tipo_principal == "NINGUNO":
            tipo_principal = "ACUSACION"
        encontrados.extend(resultados["acusacion"][1])
        en_titulo = en_titulo or cat_en_titulo["acusacion"]

    # NEGACIÓN en título = +30 puntos (91K avg - solo +8% sobre baseline)
    if resultados["negacion"][0] > 0:
        score += 30 if cat_en_titulo["negacion"] else 12
        if tipo_principal == "NINGUNO":
            tipo_principal = "NEGACION"
        encontrados.extend(resultados["negacion"][1])
        en_titulo = en_titulo or cat_en_titulo["negacion"]

    # COMPARACIÓN extrema = +10 puntos (40K avg - PEOR que no tener catalizador!)
    # OJO: Este catalizador NO funciona según los datos
    if resultados["comparacion"][0] > 0:
        score += 10 if cat_en_titulo["comparacion"] else 5
        if tipo_principal == "NINGUNO":
            tipo_principal = "COMPARACION"
        encontrados.extend(resultados["comparacion"][1])
        en_titulo = en_titulo or cat_en_titulo["comparacion"]

    # PARADOJA = +25 puntos (raro pero efectivo cuando funciona)
    if resultados["paradoja"][0] > 0:
        score += 25
        if tipo_principal == "NINGUNO":
            tipo_principal = "PARADOJA"
        encontrados.extend(resultados["paradoja"][1])

    # Bonus: múltiples catalizadores
    tipos_activos = sum([1 for k, v in resultados.items() if v[0] > 0])
    if tipos_activos >= 2:
        score += 15  # Combo bonus

    # Detectar pregunta sin catalizador (PENALIZACIÓN: -17% views según datos)
    tiene_catalizador = score >= 25
    pregunta_sin_cat = es_pregunta and not tiene_catalizador

    # Ajustar score final
    score = min(100, score)

    # Calcular recomendación de mejora
    if pregunta_sin_cat:
        sugerencia = "ALERTA: Pregunta sin catalizador = -17% views. Añade NUNCA/NADIE o cambia a afirmación"
    elif es_pregunta and tiene_catalizador:
        sugerencia = "OK: Pregunta CON catalizador. Considera cambiar a afirmación para +83% views"
    elif tiene_catalizador and en_titulo:
        sugerencia = "ÓPTIMO: Afirmación con catalizador en título"
    elif tiene_catalizador:
        sugerencia = "BUENO: Tiene catalizador pero no está en título. Moverlo aumentaría CTR"
    else:
        sugerencia = "MEJORAR: Sin catalizador. Añade destruye/nunca/el peor/menos uno al título"

    return {
        "tiene_catalizador": tiene_catalizador,
        "tipo": tipo_principal,
        "score": score,
        "encontrados": encontrados[:5],  # Máx 5
        "en_titulo": en_titulo,
        "es_pregunta": es_pregunta,
        "pregunta_sin_cat": pregunta_sin_cat,
        "sugerencia": sugerencia,
        "detalle": {
            "destruccion": resultados["destruccion"][1],
            "acusacion": resultados["acusacion"][1],
            "negacion": resultados["negacion"][1],
            "exclusion": resultados["exclusion"][1],
            "comparacion": resultados["comparacion"][1],
            "paradoja": resultados["paradoja"][1]
        }
    }


def analizar_guion(titulo: str, guion: str) -> Dict:
    """
    Analiza un guion y detecta patrones de viralidad.

    NUEVA VERSIÓN con:
    - Catalizadores validados con datos (317 shorts)
    - Arousal score (Berger 2011)
    - Out-group detection (Rathje 2021)
    - Detección de emojis/genéricos (correlación negativa)

    Retorna dict con:
    - puntuacion: 0-100 (probabilidad de éxito)
    - categoria_predicha: VIRAL/BUENO/MEDIO/FRACASO
    - fortalezas: qué tiene bien
    - debilidades: qué le falta
    - recomendaciones: cómo mejorarlo
    - metricas_ciencia: scores basados en investigación
    """
    texto_completo = f"{titulo} {guion}".lower()
    hook = guion[:300].lower() if guion else ""

    # =========================================================================
    # ANÁLISIS DE PATRONES ORIGINALES
    # =========================================================================
    opinion_count, opinion_found = contar_patrones(texto_completo, PALABRAS_OPINION)
    emocion_count, emocion_found = contar_patrones(texto_completo, PALABRAS_EMOCION)
    conflicto_count, conflicto_found = contar_patrones(texto_completo, FRASES_CONFLICTO)
    curiosidad_count, curiosidad_found = contar_patrones(texto_completo, FRASES_CURIOSIDAD)
    educativo_count, educativo_found = contar_patrones(texto_completo, FRASES_EDUCATIVAS)

    # Análisis del hook específicamente
    hook_opinion, _ = contar_patrones(hook, PALABRAS_OPINION)
    hook_emocion, _ = contar_patrones(hook, PALABRAS_EMOCION)
    hook_conflicto, _ = contar_patrones(hook, FRASES_CONFLICTO)

    # =========================================================================
    # NUEVOS ANÁLISIS CIENTÍFICOS
    # =========================================================================

    # 1. Emojis (correlación negativa - datos reales)
    emojis = detectar_emojis(f"{titulo} {guion}")

    # 2. Especificidad del título
    es_especifico, tipo_especificidad = detectar_especificidad(titulo)

    # 3. Arousal score (Berger 2011)
    arousal_score, arousal_words = calcular_arousal_score(texto_completo)

    # 4. Out-group animosity (Rathje 2021)
    outgroup_count, outgroup_found, tiene_enemigo = detectar_outgroup(texto_completo)

    # 5. Moral-emotional words (Brady 2017)
    moral_count, moral_found = contar_patrones(texto_completo, PALABRAS_MORAL_EMOCIONAL)

    # 6. Patrones de fracaso
    fracaso_count, fracaso_found = contar_patrones(texto_completo, PATRONES_FRACASO)

    # =========================================================================
    # NUEVOS ANÁLISIS VALIDADOS (789 videos)
    # =========================================================================

    # 7. Franquicia (JJK: 497K avg vs Naruto: 30K avg)
    franquicia = detectar_franquicia(titulo, guion)

    # 8. Números en título (+186% views sin números)
    numeros_titulo = detectar_numeros_titulo(titulo)

    # 9. Palabras de fracaso específicas
    palabras_fracaso = detectar_palabras_fracaso(titulo, guion)

    # =========================================================================
    # CÁLCULO DE PUNTUACIÓN
    # =========================================================================
    puntos = 0

    # POSITIVOS - Patrones originales
    puntos += min(opinion_count * 10, 30)
    puntos += min(emocion_count * 8, 20)
    puntos += min(conflicto_count * 12, 25)
    puntos += min(curiosidad_count * 8, 15)

    # POSITIVOS - Patrones científicos
    puntos += min(outgroup_count * 10, 20)       # Out-group (+67% científico)
    puntos += min(moral_count * 6, 15)           # Moral-emotional (+20% por palabra)

    # BONUS arousal alto
    if arousal_score >= 60:
        puntos += 12
    elif arousal_score >= 40:
        puntos += 6

    # BONUS enemigo identificable (MUY potente según Rathje 2021)
    if tiene_enemigo:
        puntos += 15

    # BONUS especificidad
    if tipo_especificidad == "especifico_con_accion":
        puntos += 12
    elif tipo_especificidad == "superlativo_especifico":
        puntos += 10

    # BONUS por hook fuerte
    puntos += hook_opinion * 6
    puntos += hook_conflicto * 8
    puntos += hook_emocion * 4

    # COMBO BONUSES
    if opinion_count >= 2 and conflicto_count >= 1:
        puntos += 10
    if hook_opinion >= 1 and hook_conflicto >= 1:
        puntos += 8
    if tiene_enemigo and arousal_score >= 50:
        puntos += 12  # Combo científico potente

    # =========================================================================
    # NEGATIVOS (restan puntos) - VALIDADO con 789 videos
    # =========================================================================
    puntos -= educativo_count * 5
    puntos -= fracaso_count * 10              # Patrones de fracaso

    # EMOJIS: 0% virales vs 25.5% fracasos (+1236% views sin emoji)
    puntos -= emojis * 20  # Penalización FUERTE

    # NÚMEROS EN TÍTULO: +186% views sin números
    puntos += numeros_titulo["penalizacion"]  # -15 si tiene número

    # PALABRAS DE FRACASO: boruto, fanmade, whatif, etc.
    puntos += palabras_fracaso["penalizacion"]  # -10 por palabra

    # FRANQUICIA SATURADA
    if franquicia["tier"] in ["C", "D"]:
        puntos -= 10  # Penalty por franquicia saturada

    # Genérico = malo
    if tipo_especificidad == "generico":
        puntos -= 12

    # Ajustar rango
    puntos = max(0, min(100, puntos))

    # Determinar categoría inicial
    if puntos >= 70:
        categoria = "VIRAL"
    elif puntos >= 50:
        categoria = "BUENO"
    elif puntos >= 30:
        categoria = "MEDIO"
    else:
        categoria = "FRACASO"

    # =========================================================================
    # FORTALEZAS
    # =========================================================================
    fortalezas = []

    if tiene_enemigo:
        fortalezas.append("Enemigo identificable (+67% shares - Rathje 2021)")
    if arousal_score >= 60:
        fortalezas.append(f"Alto arousal ({arousal_score}/100): {', '.join(arousal_words[:2])}")
    if opinion_count >= 2:
        fortalezas.append(f"Opiniones fuertes ({opinion_count}): {', '.join(opinion_found[:3])}")
    if conflicto_count >= 1:
        fortalezas.append(f"Genera conflicto: {', '.join(conflicto_found[:2])}")
    if outgroup_count >= 1:
        fortalezas.append(f"Animosidad tribal: {', '.join(outgroup_found[:2])}")
    if tipo_especificidad in ["especifico_con_accion", "superlativo_especifico"]:
        fortalezas.append("Título específico con gancho")
    if hook_opinion > 0 or hook_conflicto > 0:
        fortalezas.append("Hook con impacto emocional")
    if emojis == 0:
        fortalezas.append("Sin emojis (+1236% views - dato: 0% virales usan emoji)")
    if not numeros_titulo["tiene_numero"]:
        fortalezas.append("Sin números en título (+186% views)")
    if franquicia["tier"] == "S":
        fortalezas.append(f"Franquicia TOP: {franquicia['franquicia'].upper()} (497K avg, 31% tasa viral)")
    if emocion_count >= 2:
        fortalezas.append(f"Carga emocional ({emocion_count}): {', '.join(emocion_found[:3])}")
    if curiosidad_count >= 1:
        fortalezas.append(f"Curiosidad gap: {', '.join(curiosidad_found[:2])}")

    # =========================================================================
    # DEBILIDADES
    # =========================================================================
    debilidades = []

    if emojis > 0:
        debilidades.append(f"⚠️ Tiene {emojis} emoji(s) - ELIMINAR (0% virales usan emoji, +1236% sin)")
    if numeros_titulo["tiene_numero"]:
        debilidades.append("⚠️ Número en título (-186% views, 8% virales vs 16% fracasos)")
    if palabras_fracaso["encontradas"]:
        debilidades.append(f"⚠️ Palabras de fracaso: {', '.join(palabras_fracaso['encontradas'])}")
    if franquicia["advertencia"]:
        debilidades.append(f"⚠️ {franquicia['advertencia']}")
    if tipo_especificidad == "generico":
        debilidades.append("Título genérico ('ESTO...') - falta especificidad")
    if arousal_score < 40:
        debilidades.append(f"Bajo arousal ({arousal_score}/100) - contenido tibio")
    if not tiene_enemigo and outgroup_count == 0:
        debilidades.append("Sin enemigo identificable - pierde +67% potencial")
    if opinion_count < 2:
        debilidades.append("Falta opinión fuerte - muy neutral")
    if conflicto_count == 0:
        debilidades.append("No genera conflicto ni provoca")
    if educativo_count >= 3:
        debilidades.append(f"Demasiado educativo/neutral ({educativo_count} frases)")
    if hook_opinion == 0 and hook_conflicto == 0:
        debilidades.append("Hook sin gancho - empieza muy neutro")
    if fracaso_count > 0:
        debilidades.append(f"Patrones de fracaso: {', '.join(fracaso_found[:2])}")

    # =========================================================================
    # RECOMENDACIONES (con base científica)
    # =========================================================================
    recomendaciones = []

    # Recomendaciones científicas (prioridad)
    if not tiene_enemigo:
        recomendaciones.append({
            "tipo": "ENEMIGO",
            "ciencia": "Rathje 2021: +67% shares con out-group animosity",
            "problema": "No hay enemigo o grupo identificable",
            "solucion": "Define un 'ellos' vs 'nosotros'",
            "ejemplos": [
                "Los fans de X no entienden que...",
                "La gente que cree Y está equivocada",
                "Quienes dicen Z ignoran completamente..."
            ]
        })

    if arousal_score < 50:
        recomendaciones.append({
            "tipo": "AROUSAL",
            "ciencia": "Berger 2011: High arousal = +20-40% más shares",
            "problema": f"Arousal bajo ({arousal_score}/100) - contenido tibio",
            "solucion": "Usa palabras de alta activación emocional",
            "ejemplos": [
                "indignante, escandaloso, imperdonable (ira)",
                "aterrador, escalofriante, perturbador (miedo)",
                "alucinante, explosivo, brutal (asombro)"
            ]
        })

    if emojis > 0:
        recomendaciones.append({
            "tipo": "EMOJIS",
            "ciencia": "Datos reales: Emojis correlacionan negativamente",
            "problema": f"Tienes {emojis} emoji(s) - los virales no los usan",
            "solucion": "Elimina TODOS los emojis del título y hook",
            "ejemplos": ["Usa MAYÚSCULAS para énfasis en lugar de emojis"]
        })

    if tipo_especificidad == "generico":
        recomendaciones.append({
            "tipo": "ESPECIFICIDAD",
            "ciencia": "Datos reales: 'ESTO' = patrón de fracaso",
            "problema": "Título genérico sin especificidad",
            "solucion": "Nombra personajes/cosas específicas + verbo de acción",
            "ejemplos": [
                "ESTO te sorprenderá → Yoruichi DESTRUYE a los capitanes",
                "No creerás esto → Itachi HUMILLA a Orochimaru",
                "Increíble → Gojo es el personaje más TÓXICO de JJK"
            ]
        })

    if moral_count == 0:
        recomendaciones.append({
            "tipo": "MORAL-EMOCIONAL",
            "ciencia": "Brady 2017: +20% RT por palabra moral-emocional",
            "problema": "Sin carga moral - pierde potencia viral",
            "solucion": "Añade juicios morales",
            "ejemplos": [
                "traición, cobarde, hipócrita, injusto",
                "Es una TRAICIÓN a los fans",
                "X es un COBARDE y esto lo demuestra"
            ]
        })

    # Recomendaciones de patrones clásicos
    if opinion_count < 2:
        recomendaciones.append({
            "tipo": "OPINIÓN",
            "problema": "El guion es muy neutral, no toma postura",
            "solucion": "Añade juicios de valor fuertes",
            "ejemplos": ["X es PATÉTICO y nadie puede defenderlo", "Esto es una TRAMPA", "X es RIDÍCULO"]
        })

    if conflicto_count == 0:
        recomendaciones.append({
            "tipo": "CONFLICTO",
            "problema": "No hay provocación ni conflicto",
            "solucion": "Desafía la opinión popular",
            "ejemplos": ["Todo el mundo cree X, pero están equivocados", "Te mintieron sobre X", "El problema que nadie menciona"]
        })

    if hook_opinion == 0 and hook_conflicto == 0 and hook_emocion == 0:
        recomendaciones.append({
            "tipo": "HOOK",
            "problema": "El hook (primeros 3 segundos) es débil",
            "solucion": "El hook DEBE tener opinión fuerte o conflicto",
            "ejemplos": ["X es PATÉTICO y nadie puede defenderlo", "X DESTRUYE todo lo que creías saber"]
        })

    if educativo_count >= 3:
        recomendaciones.append({
            "tipo": "TONO",
            "problema": "Suena a clase/documental, no a contenido viral",
            "solucion": "Elimina frases como '¿Sabían que...?', 'En realidad...'",
            "ejemplos": ["En vez de 'Sabían que X tiene Y' → 'X tiene Y y esto es una locura'"]
        })

    # Análisis de catalizador viral (VALIDADO con 317 shorts)
    catalizador = detectar_catalizador(titulo, guion)

    # Análisis de POSICIÓN DEL HOOK (VALIDADO: 616K vs 240K)
    posicion_hook = detectar_posicion_hook(guion)

    # Ajustar puntuación según POSICIÓN DEL HOOK (dato validado: 616K vs 240K)
    if posicion_hook["hook_al_inicio"]:
        puntos += 15  # Hook bien posicionado = +15
        fortalezas.append(f"Hook al INICIO: acusación en primeras frases (patrón 600K+)")
        if posicion_hook.get("tiene_tribal"):
            puntos += 8  # Bonus extra por validación tribal
            fortalezas.append("Validación tribal temprana ('fans tienen razón')")
    else:
        if posicion_hook["score_final"] > posicion_hook["score_inicio"]:
            puntos -= 12  # Penalty por guardar punch para el final
            debilidades.append(f"⚠️ HOOK AL FINAL: punch guardado para el final (-12 pts)")
        elif posicion_hook["score_inicio"] < 20:
            puntos -= 8
            debilidades.append("Hook débil: falta contenido provocativo al inicio")

        # Recomendación de posición de hook
        recomendaciones.insert(0, {
            "tipo": "⚠️ POSICIÓN DEL HOOK",
            "ciencia": "Dato validado: 616K pone acusación al INICIO, 240K lo guarda para el final",
            "problema": posicion_hook["problema"],
            "solucion": posicion_hook["sugerencia"],
            "ejemplos": [
                "INICIO: 'Kishimoto introdujo técnicas rotas y las mandó al olvido. Sin explicación.'",
                "INICIO: 'Los fans tienen razón, esto es una locura.'",
                "NO: Contexto largo → revelación al final"
            ]
        })

    puntos = max(0, min(100, puntos))

    # Ajustar puntuación según catalizador (datos reales)
    if catalizador["tiene_catalizador"]:
        if catalizador["en_titulo"]:
            # Afirmación + catalizador en título = +83% views
            if not catalizador["es_pregunta"]:
                puntos += 20
            else:
                # Pregunta + catalizador = ok pero no óptimo
                puntos += 10
        else:
            puntos += 5

        # Bonus extra por DESTRUCCIÓN (+127% views - el más potente)
        if catalizador["tipo"] == "DESTRUCCION":
            puntos += 10

        puntos = min(100, puntos)

        # Actualizar categoría si subió puntos
        if puntos >= 70:
            categoria = "VIRAL"
        elif puntos >= 50:
            categoria = "BUENO"
        elif puntos >= 30:
            categoria = "MEDIO"

        # Añadir fortaleza de catalizador (VALIDADO con 789 videos)
        if catalizador["tipo"] == "EXCLUSION":
            fortalezas.append(f"EXCLUSIÓN detectada: {', '.join(catalizador['encontrados'][:2])} (310K avg - MEJOR catalizador)")
        elif catalizador["tipo"] == "DESTRUCCION":
            fortalezas.append(f"DESTRUCCIÓN detectada: {', '.join(catalizador['encontrados'][:2])} (187K avg)")
        elif catalizador["tipo"] == "COMPARACION":
            # COMPARACION es peor que no tener catalizador según datos
            debilidades.append(f"⚠️ COMPARACIÓN detectada pero es ineficaz (40K avg - peor que sin catalizador)")
        else:
            fortalezas.append(f"Catalizador {catalizador['tipo']}: {', '.join(catalizador['encontrados'][:2])}")

    else:
        # Sin catalizador
        debilidades.append("Sin catalizador viral en título (-65% views potenciales)")

        # PENALIZACIÓN por pregunta sin catalizador (-17% views según datos)
        if catalizador["pregunta_sin_cat"]:
            puntos -= 10
            puntos = max(0, puntos)
            debilidades.append("⚠️ PREGUNTA SIN CATALIZADOR (-17% views según datos)")

            # Recalcular categoría
            if puntos >= 70:
                categoria = "VIRAL"
            elif puntos >= 50:
                categoria = "BUENO"
            elif puntos >= 30:
                categoria = "MEDIO"
            else:
                categoria = "FRACASO"

        # Añadir recomendación específica según el caso
        if catalizador["pregunta_sin_cat"]:
            recomendaciones.insert(0, {  # Insertar primero (más importante)
                "tipo": "⚠️ PREGUNTA SIN CATALIZADOR",
                "problema": "Las preguntas sin catalizador tienen -17% views (dato validado con 317 shorts)",
                "solucion": "OPCIÓN 1: Añadir NUNCA/NADIE → '¿Por qué NUNCA usó X?'. OPCIÓN 2: Cambiar a afirmación",
                "ejemplos": [
                    "¿Por qué X? → X NUNCA pudo hacer Y",
                    "¿Quién es más fuerte? → X es MÁS FUERTE y no está ni cerca",
                    "¿Qué pasó con X? → X OLVIDÓ completamente a Y"
                ]
            })
        else:
            recomendaciones.append({
                "tipo": "CATALIZADOR",
                "problema": "Sin catalizador = views promedio más bajas (dato validado con 789 videos)",
                "solucion": "MEJOR: EXCLUSIÓN (310K avg) o DESTRUCCIÓN (187K avg). EVITAR: comparaciones (40K avg)",
                "ejemplos": [
                    "TODOS murieron menos UNO (EXCLUSIÓN - 310K avg)",
                    "X DESTRUYE todo lo que creías (DESTRUCCIÓN - 187K avg)",
                    "NADIE recuerda que X hizo Y (NEGACIÓN - 91K avg)"
                ]
            })

    # =========================================================================
    # NUEVO v3.0: ANÁLISIS DE SATURACIÓN DE NICHO + CROSSOVER
    # Validado con 1,313 shorts reales
    # =========================================================================
    factores_nicho = None
    if NICHO_CROSSOVER_DISPONIBLE:
        factores_nicho = calcular_multiplicador_total(titulo, guion)
        mult_nicho = factores_nicho["multiplicador_total"]

        # Ajustar puntuación según multiplicador
        if mult_nicho >= 5.0:
            puntos += 20  # Gran bonus por trending/crossover
            fortalezas.append(f"MULTIPLICADOR ALTO: {mult_nicho}x (trending/crossover detectado)")
        elif mult_nicho >= 2.0:
            puntos += 10
            fortalezas.append(f"Buen multiplicador: {mult_nicho}x")
        elif mult_nicho < 0.8:
            puntos -= 10
            debilidades.append(f"NICHO MUY SATURADO: {mult_nicho}x multiplicador")

        # Añadir recomendaciones de nicho/crossover
        for rec in factores_nicho.get("recomendaciones", []):
            recomendaciones.insert(0, {
                "tipo": "SATURACIÓN/CROSSOVER",
                "ciencia": "Datos propios: 1,313 shorts validados",
                "problema": rec,
                "solucion": "Aplicar crossover externo o cambiar a anime trending",
                "ejemplos": [s["ejemplo"] for s in obtener_crossovers_sugeridos()[:3]] if NICHO_CROSSOVER_DISPONIBLE else []
            })

        # Recalcular categoría con ajuste de nicho
        puntos = max(0, min(100, puntos))
        if puntos >= 70:
            categoria = "VIRAL"
        elif puntos >= 50:
            categoria = "BUENO"
        elif puntos >= 30:
            categoria = "MEDIO"
        else:
            categoria = "FRACASO"

    return {
        "puntuacion": puntos,
        "categoria_predicha": categoria,
        "analisis": {
            "opinion": {"count": opinion_count, "found": opinion_found},
            "emocion": {"count": emocion_count, "found": emocion_found},
            "conflicto": {"count": conflicto_count, "found": conflicto_found},
            "curiosidad": {"count": curiosidad_count, "found": curiosidad_found},
            "educativo": {"count": educativo_count, "found": educativo_found},
            "hook_score": hook_opinion + hook_conflicto + hook_emocion
        },
        "metricas_ciencia": {
            "arousal_score": arousal_score,
            "arousal_words": arousal_words,
            "outgroup_count": outgroup_count,
            "tiene_enemigo": tiene_enemigo,
            "moral_emotional_count": moral_count,
            "emojis": emojis,
            "especificidad": tipo_especificidad,
            "patrones_fracaso": fracaso_count,
            "hook_inicio_score": posicion_hook["score_inicio"],
            "hook_final_score": posicion_hook["score_final"],
            "hook_bien_posicionado": posicion_hook["hook_al_inicio"]
        },
        "metricas_datos": {
            "franquicia": franquicia,
            "tiene_numero": numeros_titulo["tiene_numero"],
            "palabras_fracaso": palabras_fracaso["encontradas"]
        },
        # NUEVO v3.0: Factores de nicho/crossover
        "factores_nicho_crossover": factores_nicho,
        "posicion_hook": posicion_hook,
        "fortalezas": fortalezas,
        "debilidades": debilidades,
        "recomendaciones": recomendaciones,
        "catalizador": catalizador
    }


def generar_receta_viral() -> Dict:
    """
    Genera la 'receta' de lo que debe tener un guion viral.
    ACTUALIZADA con investigación científica y datos reales.
    """
    return {
        "titulo": "RECETA VIRAL CIENTÍFICA",
        "base_cientifica": [
            "Berger & Milkman 2012: High arousal emotions drive sharing",
            "Rathje et al. 2021: Out-group animosity +67% shares",
            "Brady et al. 2017: +20% RT per moral-emotional word",
            "Loewenstein 1994: Information gap theory (curiosity)",
            "Datos propios: 317 shorts validados, 1313 analizados"
        ],
        "ingredientes": [
            {
                "elemento": "CATALIZADOR EN TÍTULO",
                "importancia": "CRÍTICO",
                "ciencia": "+127% views con DESTRUYE (datos validados)",
                "descripcion": "DESTRUYE/NUNCA/NADIE/menos uno/el peor EN EL TÍTULO",
                "ejemplos": [
                    "X DESTRUYE todo lo que creías (+127%)",
                    "NADIE recuerda que X hizo Y",
                    "El PEOR personaje... y no está ni cerca"
                ]
            },
            {
                "elemento": "ENEMIGO IDENTIFICABLE",
                "importancia": "CRÍTICO",
                "ciencia": "+67% shares (Rathje 2021)",
                "descripcion": "Define un 'ellos' vs 'nosotros'",
                "ejemplos": [
                    "Los fans de X no entienden que...",
                    "La gente que cree Y está equivocada",
                    "Quienes defienden Z ignoran que..."
                ]
            },
            {
                "elemento": "HIGH AROUSAL",
                "importancia": "CRÍTICO",
                "ciencia": "+20-40% shares (Berger 2011)",
                "descripcion": "Emociones de alta activación (ira, asombro, ansiedad)",
                "palabras_clave": [
                    "indignante, escandaloso, imperdonable",
                    "aterrador, escalofriante, perturbador",
                    "alucinante, explosivo, brutal"
                ]
            },
            {
                "elemento": "AFIRMACIÓN PROVOCADORA",
                "importancia": "ALTO",
                "ciencia": "Preguntas sin catalizador = -17% views",
                "descripcion": "Afirma con fuerza, no preguntes",
                "ejemplos": [
                    "X es PATÉTICO y nadie puede defenderlo",
                    "X es el personaje más TÓXICO de Z"
                ]
            },
            {
                "elemento": "ESPECIFICIDAD",
                "importancia": "ALTO",
                "ciencia": "Genérico ('ESTO') = patrón de fracaso",
                "descripcion": "Nombra personajes + verbos de acción",
                "ejemplo_malo": "ESTO te dejará sin palabras",
                "ejemplo_bueno": "Yoruichi DESTRUYE a los capitanes"
            },
            {
                "elemento": "MORAL-EMOTIONAL",
                "importancia": "MEDIO",
                "ciencia": "+20% RT por palabra (Brady 2017)",
                "descripcion": "Juicios morales fuertes",
                "palabras_clave": ["traición", "cobarde", "injusto", "hipócrita"]
            }
        ],
        "evitar": [
            {
                "elemento": "EMOJIS",
                "ciencia": "Correlación negativa en datos reales",
                "problema": "Los virales NO usan emojis",
                "solucion": "Usa MAYÚSCULAS para énfasis"
            },
            {
                "elemento": "PREGUNTAS SIN CATALIZADOR",
                "ciencia": "-17% views (datos validados)",
                "problema": "Las preguntas solas no provocan",
                "solucion": "Añade NUNCA/NADIE o cambia a afirmación"
            },
            {
                "elemento": "GENÉRICO",
                "ciencia": "Patrón de fracaso en datos",
                "problema": "'ESTO', 'esto te', sin especificidad",
                "solucion": "Nombra personajes específicos"
            },
            {
                "elemento": "LOW AROUSAL",
                "ciencia": "No viraliza (Berger 2011)",
                "problema": "interesante, curioso, notable",
                "solucion": "Usa palabras de alta activación"
            },
            {
                "elemento": "TONO EDUCATIVO",
                "ciencia": "Bajo arousal, no provoca",
                "problema": "¿Sabían que...?, En realidad...",
                "solucion": "Transforma en provocación"
            }
        ]
    }


# =============================================================================
# TEST
# =============================================================================

if __name__ == "__main__":
    # Test con guion fracaso (patrones detectados en datos reales)
    guion_fracaso = """
    ¿Sabían que el 90% de los fans de One Piece malinterpretan completamente los
    autógrafos de los sombreros de paja? Estos simples garabatos revelan secretos
    psicológicos que Oda escondió por años.
    """

    # Test con guion viral (patrones de datos reales + ciencia)
    guion_viral = """
    Yorozu es el personaje más patético de Jujutsu Kaisen y nadie puede defenderla.
    Esta tía esperó 1000 años para matar al hombre que amaba. Sí, habéis oído bien.
    Su plan de amor era asesinarlo porque según ella así le enseñaría sobre la soledad.
    Los fans de Yorozu están completamente equivocados si creen que es un buen personaje.
    Es una traición a todo lo que representa el manga.
    """

    print("=" * 60)
    print("ANÁLISIS GUION FRACASO")
    print("=" * 60)
    resultado = analizar_guion("Autógrafos One Piece", guion_fracaso)
    print(f"Puntuacion: {resultado['puntuacion']}/100")
    print(f"Categoria: {resultado['categoria_predicha']}")
    print(f"\nMetricas cientificas:")
    for k, v in resultado['metricas_ciencia'].items():
        print(f"  - {k}: {v}")
    print(f"\nCatalizador: {resultado['catalizador']['tipo']} (tiene: {resultado['catalizador']['tiene_catalizador']})")
    print(f"\nDebilidades: {resultado['debilidades'][:3]}")
    print()

    print("=" * 60)
    print("ANÁLISIS GUION VIRAL")
    print("=" * 60)
    resultado = analizar_guion("Yorozu es PATÉTICA - JJK", guion_viral)
    print(f"Puntuacion: {resultado['puntuacion']}/100")
    print(f"Categoria: {resultado['categoria_predicha']}")
    print(f"\nMetricas cientificas:")
    for k, v in resultado['metricas_ciencia'].items():
        print(f"  - {k}: {v}")
    print(f"\nCatalizador: {resultado['catalizador']['tipo']} (tiene: {resultado['catalizador']['tiene_catalizador']})")
    print(f"\nFortalezas: {resultado['fortalezas'][:4]}")
    print()

    # Test catalizadores específicos
    print("=" * 60)
    print("TEST CATALIZADORES")
    print("=" * 60)

    # Test DESTRUCCION
    cat = detectar_catalizador("X DESTRUYE todo lo que creías", "Este video destruye la narrativa.")
    print(f"DESTRUYE: tipo={cat['tipo']}, score={cat['score']}, en_titulo={cat['en_titulo']}")

    # Test EXCLUSION
    cat = detectar_catalizador("TODOS murieron menos UNO", "Y el único que sobrevivió fue...")
    print(f"MENOS UNO: tipo={cat['tipo']}, score={cat['score']}, en_titulo={cat['en_titulo']}")

    # Test COMPARACION
    cat = detectar_catalizador("El PEOR personaje de la historia", "Y no está ni cerca.")
    print(f"EL PEOR: tipo={cat['tipo']}, score={cat['score']}, en_titulo={cat['en_titulo']}")

    # Test SIN CATALIZADOR
    cat = detectar_catalizador("Los 5 mejores momentos de Naruto", "Número 5...")
    print(f"SIN CAT: tipo={cat['tipo']}, score={cat['score']}, tiene={cat['tiene_catalizador']}")
