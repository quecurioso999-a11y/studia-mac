#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Módulo de Saturación de Nicho y Crossover Viral
============================================================
VALIDADO con 1,313 shorts reales (datos propios).

HALLAZGOS CLAVE:
- Nicho puro (Naruto) = 1.1% tasa viral, 41K views promedio
- Anime trending (JJK) = 14% tasa viral, 212K views promedio (5.2x)
- Crossover externo (IA) = hasta 54x multiplicador sobre baseline
- Videos en inglés = 3.9x más views que español

MULTIPLICADORES DE ÉXITO:
- JJK (trending): 5.2x baseline
- Inglés: 3.9x baseline
- Crossover IA/celebridad: hasta 54x
- One Piece: 1.4x baseline
- Naruto (saturado): 1.0x baseline
"""

import re
from typing import Dict, List, Tuple, Optional
from datetime import datetime


# =============================================================================
# CONSTANTES - VALIDADAS CON 1,313 SHORTS REALES
# =============================================================================

# Tasa de viralidad por tipo de contenido (500K+ views)
TASAS_VIRALIDAD = {
    "ANIME_TRENDING": 0.121,      # 12.1% - JJK, Dandadan, etc.
    "META_PRODUCCION": 0.071,     # 7.1%  - Errores de Oda, animadores, etc.
    "CROSSOVER_EXTERNO": 0.047,   # 4.7%  - IA, celebridades, etc.
    "NICHO_PURO": 0.011,          # 1.1%  - Contenido saturado
}

# Views promedio por tipo
VIEWS_PROMEDIO = {
    "ANIME_TRENDING": 184358,
    "CROSSOVER_EXTERNO": 83693,
    "META_PRODUCCION": 68070,
    "NICHO_PURO": 32930,
}

# Multiplicadores vs baseline (Naruto puro = 1.0x)
MULTIPLICADORES_NICHO = {
    # TIER S - Anime trending (alta demanda, poca oferta)
    "jujutsu": 5.2,
    "jjk": 5.2,
    "gojo": 5.2,
    "sukuna": 5.2,
    "megumi": 5.2,
    "itadori": 5.2,
    "kaisen": 5.2,
    "dandadan": 4.5,
    "kaiju no 8": 4.0,
    "kaiju no.8": 4.0,
    "kaiju": 3.5,
    "frieren": 3.5,
    "chainsaw": 3.0,
    "denji": 3.0,
    "makima": 3.0,
    "spy family": 2.5,
    "anya": 2.5,

    # TIER A - Franquicias fuertes
    "one piece": 1.4,
    "onepiece": 1.4,
    "luffy": 1.4,
    "zoro": 1.4,
    "oda": 1.4,
    "yonko": 1.4,
    "mugiwara": 1.4,
    "bleach": 1.3,
    "ichigo": 1.3,
    "attack on titan": 1.2,
    "aot": 1.2,
    "eren": 1.2,

    # TIER B - Baseline
    "demon slayer": 1.0,
    "kimetsu": 1.0,
    "tanjiro": 1.0,

    # TIER C - Saturados (mucha oferta)
    "naruto": 1.0,  # Baseline
    "sasuke": 0.9,
    "kakashi": 0.9,
    "hokage": 0.9,
    "uchiha": 0.9,
    "uzumaki": 0.9,
    "boruto": 0.6,  # Muy saturado + negativo

    # TIER D - Muy saturados
    "dragon ball": 0.5,
    "goku": 0.5,
    "vegeta": 0.5,
    "saiyan": 0.5,
}

# Keywords de crossover externo (alto potencial viral)
# NOTA: Las keywords cortas como "ia" y "ai" se buscan como palabras completas
# para evitar falsos positivos (ej: "kaisen" contiene "ai")
CROSSOVER_EXTERNO_KEYWORDS = {
    # IA / Tecnología (el más potente según datos)
    # IMPORTANTE: "ia" y "ai" requieren búsqueda de palabra completa
    "inteligencia artificial": 10.0,
    " ia ": 10.0,  # Con espacios para palabra completa
    " ai ": 10.0,  # Con espacios para palabra completa
    "#ia": 10.0,   # Hashtag
    "#ai": 10.0,   # Hashtag
    "de ia": 10.0, # Preposición + IA
    "con ia": 10.0,
    "la ia": 10.0,
    "animador": 8.0,
    "animadores": 8.0,
    "animation": 7.0,

    # Celebridades mainstream
    "mrbeast": 8.0,
    "eminem": 6.0,
    "drake": 5.0,
    "kardashian": 5.0,
    "taylor swift": 5.0,
    "elon musk": 5.0,
    "ronaldo": 4.0,
    "messi": 4.0,

    # Plataformas / Empresas
    "netflix": 4.0,
    "disney": 4.0,
    "crunchyroll": 3.5,
    "4kids": 5.0,  # Nostalgia + crítica
    "toei": 4.0,
    "mappa": 3.5,
    "ufotable": 3.0,

    # Cultura pop
    "marvel": 3.0,
    "dc": 3.0,
    "star wars": 3.0,
    "hollywood": 3.0,
    "oscar": 3.0,

    # Gaming
    "gta": 3.5,
    "minecraft": 3.0,
    "fortnite": 3.0,
    "league of legends": 2.5,
    "lol": 2.0,
}

# Keywords de meta-contenido / producción
META_PRODUCCION_KEYWORDS = {
    "animador": 4.0,
    "animadores": 4.0,
    "toei": 3.5,
    "mappa": 3.5,
    "estudio": 3.0,
    "studio": 3.0,
    "produccion": 3.0,
    "production": 3.0,
    "escondio": 4.0,
    "escondió": 4.0,
    "hid": 4.0,
    "hidden": 3.5,
    "detras de camaras": 4.0,
    "behind the scenes": 4.0,
    "error de oda": 5.0,
    "errores de oda": 5.0,
    "kishimoto error": 4.0,
    "error de kishimoto": 4.0,
    "corregir": 3.5,
    "corrigió": 3.5,
    "fixed": 3.5,
    "fix": 3.0,
    "sbs": 5.0,  # Contenido oficial de One Piece
}

# Multiplicador por idioma
MULTIPLICADOR_IDIOMA = {
    "ingles": 3.9,
    "english": 3.9,
    "español": 1.0,
    "spanish": 1.0,
}

# Palabras en inglés para detectar idioma
ENGLISH_INDICATORS = [
    " is ", " the ", " why ", " how ", " what ", " when ", " where ",
    "would be", "not even", "never ", "nobody", "everyone", "always",
    " and ", " but ", " because ", " this ", " that ", "which ",
    "strongest", "weakest", "actually", "literally", "honestly"
]


# =============================================================================
# FUNCIONES DE DETECCIÓN
# =============================================================================

def detectar_saturacion_nicho(titulo: str, guion: str = "") -> Dict:
    """
    Detecta el nivel de saturación del nicho y calcula multiplicador.

    VALIDADO con 1,313 shorts:
    - JJK: 212K avg, 14% viral
    - Naruto: 41K avg, 1.1% viral

    Retorna:
    - nicho_detectado: str
    - tier: S/A/B/C/D
    - multiplicador: float (vs baseline)
    - saturacion: "baja" / "media" / "alta" / "muy_alta"
    - advertencia: str
    """
    texto = f"{titulo} {guion}".lower()

    mejor_match = None
    mejor_multiplicador = 1.0

    for keyword, mult in MULTIPLICADORES_NICHO.items():
        if keyword in texto:
            if mult > mejor_multiplicador or (mult < mejor_multiplicador and mejor_multiplicador == 1.0):
                mejor_match = keyword
                mejor_multiplicador = mult

    # Determinar tier
    if mejor_multiplicador >= 4.0:
        tier = "S"
        saturacion = "baja"
        advertencia = ""
    elif mejor_multiplicador >= 2.0:
        tier = "A"
        saturacion = "baja"
        advertencia = ""
    elif mejor_multiplicador >= 1.2:
        tier = "B"
        saturacion = "media"
        advertencia = "Considerar añadir elemento trending o crossover"
    elif mejor_multiplicador >= 0.8:
        tier = "C"
        saturacion = "alta"
        advertencia = f"NICHO SATURADO ({mejor_match}): Necesita crossover o catalizador muy fuerte"
    else:
        tier = "D"
        saturacion = "muy_alta"
        advertencia = f"NICHO MUY SATURADO ({mejor_match}): Difícil viralizar sin elemento externo"

    return {
        "nicho_detectado": mejor_match or "generico",
        "tier": tier,
        "multiplicador": mejor_multiplicador,
        "saturacion": saturacion,
        "advertencia": advertencia,
        "tasa_viral_estimada": TASAS_VIRALIDAD.get(
            "ANIME_TRENDING" if tier == "S" else "NICHO_PURO",
            0.02
        )
    }


def detectar_crossover_externo(titulo: str, guion: str = "") -> Dict:
    """
    Detecta elementos de crossover externo (IA, celebridades, etc.).

    VALIDADO: El video de IA tuvo 54x más views que el baseline.

    Retorna:
    - tiene_crossover: bool
    - tipo: str (IA/CELEBRIDAD/PLATAFORMA/META/NINGUNO)
    - keywords_encontradas: list
    - multiplicador: float
    - potencial: "explosivo" / "alto" / "medio" / "bajo"
    """
    texto = f" {titulo} {guion} ".lower()  # Espacios al inicio/fin para matching

    encontrados = []
    mejor_mult = 1.0
    tipo = "NINGUNO"

    # Keywords de IA que requieren contexto especial
    IA_KEYWORDS_ESPECIALES = [" ia ", "#ia", "de ia", "con ia", "la ia", " ai ", "#ai", "inteligencia artificial"]

    # Buscar crossover externo
    for keyword, mult in CROSSOVER_EXTERNO_KEYWORDS.items():
        if keyword in texto:
            # Limpiar keyword para mostrar
            keyword_display = keyword.strip()
            if keyword_display not in encontrados:
                encontrados.append(keyword_display)
            if mult > mejor_mult:
                mejor_mult = mult
                # Determinar tipo basado en keyword
                if any(ia_kw in keyword for ia_kw in ["ia", "ai", "inteligencia"]) or keyword in ["animador", "animadores"]:
                    tipo = "IA_TECNOLOGIA"
                elif keyword in ["mrbeast", "eminem", "drake", "taylor swift", "elon musk", "ronaldo", "messi"]:
                    tipo = "CELEBRIDAD"
                elif keyword in ["netflix", "disney", "crunchyroll", "4kids", "toei", "mappa", "ufotable"]:
                    tipo = "PLATAFORMA_ESTUDIO"
                else:
                    tipo = "CULTURA_POP"

    # Buscar meta-producción
    for keyword, mult in META_PRODUCCION_KEYWORDS.items():
        if keyword in texto:
            if keyword not in encontrados:
                encontrados.append(keyword)
            if mult > mejor_mult:
                mejor_mult = mult
                tipo = "META_PRODUCCION"

    # Determinar potencial
    if mejor_mult >= 8.0:
        potencial = "explosivo"
    elif mejor_mult >= 4.0:
        potencial = "alto"
    elif mejor_mult >= 2.0:
        potencial = "medio"
    else:
        potencial = "bajo"

    return {
        "tiene_crossover": len(encontrados) > 0,
        "tipo": tipo,
        "keywords_encontradas": encontrados[:5],
        "multiplicador": mejor_mult,
        "potencial": potencial,
        "sugerencia": _generar_sugerencia_crossover(tipo, mejor_mult)
    }


def detectar_idioma(titulo: str, guion: str = "") -> Dict:
    """
    Detecta si el contenido está en inglés o español.

    VALIDADO: Inglés = 3.9x más views que español.

    Retorna:
    - idioma: "ingles" / "español" / "mixto"
    - multiplicador: float
    - indicadores: list (palabras detectadas)
    """
    texto = f"{titulo} {guion}".lower()

    indicadores_ingles = []
    for indicator in ENGLISH_INDICATORS:
        if indicator in texto:
            indicadores_ingles.append(indicator.strip())

    # Contar indicadores
    num_indicadores = len(indicadores_ingles)

    if num_indicadores >= 5:
        idioma = "ingles"
        multiplicador = 3.9
    elif num_indicadores >= 2:
        idioma = "mixto"
        multiplicador = 2.0
    else:
        idioma = "español"
        multiplicador = 1.0

    return {
        "idioma": idioma,
        "multiplicador": multiplicador,
        "indicadores": indicadores_ingles[:5],
        "sugerencia": "Considerar versión en inglés (+290% views)" if idioma == "español" else ""
    }


def calcular_multiplicador_total(titulo: str, guion: str = "") -> Dict:
    """
    Calcula el multiplicador total combinando todos los factores.

    Fórmula: mult_nicho * mult_crossover * mult_idioma

    Retorna:
    - multiplicador_total: float
    - desglose: dict con cada factor
    - views_estimadas: tuple (min, max)
    - categoria: "EXPLOSIVO" / "ALTO" / "MEDIO" / "BAJO"
    - recomendaciones: list
    """
    nicho = detectar_saturacion_nicho(titulo, guion)
    crossover = detectar_crossover_externo(titulo, guion)
    idioma = detectar_idioma(titulo, guion)

    # Calcular multiplicador total
    mult_nicho = nicho["multiplicador"]
    mult_crossover = crossover["multiplicador"]
    mult_idioma = idioma["multiplicador"]

    # El multiplicador de crossover no se aplica completo si ya hay buen nicho
    if mult_nicho >= 3.0 and mult_crossover > 1.0:
        mult_crossover_ajustado = 1.0 + (mult_crossover - 1.0) * 0.5
    else:
        mult_crossover_ajustado = mult_crossover

    multiplicador_total = mult_nicho * mult_crossover_ajustado * mult_idioma

    # Baseline: 41,000 views (Naruto promedio)
    BASELINE_VIEWS = 41000
    views_estimadas_min = int(BASELINE_VIEWS * multiplicador_total * 0.5)
    views_estimadas_max = int(BASELINE_VIEWS * multiplicador_total * 2.0)

    # Determinar categoría
    if multiplicador_total >= 10.0:
        categoria = "EXPLOSIVO"
    elif multiplicador_total >= 4.0:
        categoria = "ALTO"
    elif multiplicador_total >= 2.0:
        categoria = "MEDIO"
    else:
        categoria = "BAJO"

    # Generar recomendaciones
    recomendaciones = []

    if nicho["saturacion"] in ["alta", "muy_alta"]:
        recomendaciones.append(f"NICHO SATURADO: {nicho['advertencia']}")

    if not crossover["tiene_crossover"] and nicho["tier"] in ["C", "D"]:
        recomendaciones.append("Añadir crossover externo (IA, celebridad, estudio) para romper saturación")

    if idioma["idioma"] == "español" and categoria != "EXPLOSIVO":
        recomendaciones.append("Considerar versión en inglés (+290% views potenciales)")

    if crossover["tiene_crossover"] and crossover["potencial"] == "explosivo":
        recomendaciones.append(f"CROSSOVER DETECTADO ({crossover['tipo']}): Alto potencial viral")

    return {
        "multiplicador_total": round(multiplicador_total, 2),
        "desglose": {
            "nicho": {
                "valor": mult_nicho,
                "detalle": nicho
            },
            "crossover": {
                "valor": mult_crossover_ajustado,
                "detalle": crossover
            },
            "idioma": {
                "valor": mult_idioma,
                "detalle": idioma
            }
        },
        "views_estimadas": (views_estimadas_min, views_estimadas_max),
        "categoria": categoria,
        "recomendaciones": recomendaciones,
        "tasa_viral_estimada": min(0.20,
            TASAS_VIRALIDAD["NICHO_PURO"] * multiplicador_total / 2
        )
    }


def _generar_sugerencia_crossover(tipo: str, multiplicador: float) -> str:
    """Genera sugerencia basada en el tipo de crossover."""
    if tipo == "NINGUNO":
        return "Considerar añadir elemento externo: IA (10x), celebridad (5-8x), o estudio/producción (4x)"
    elif tipo == "IA_TECNOLOGIA":
        return "Excelente crossover con IA - máximo potencial viral"
    elif tipo == "CELEBRIDAD":
        return "Crossover con celebridad detectado - alto potencial"
    elif tipo == "META_PRODUCCION":
        return "Contenido meta/producción - atrae audiencia externa al nicho"
    else:
        return f"Crossover detectado ({tipo}) - multiplicador: {multiplicador}x"


def obtener_animes_trending() -> List[Dict]:
    """
    Retorna lista de animes actualmente trending con sus multiplicadores.
    Útil para sugerir temas.
    """
    return [
        {"anime": "Jujutsu Kaisen", "multiplicador": 5.2, "keywords": ["jjk", "gojo", "sukuna"]},
        {"anime": "Dandadan", "multiplicador": 4.5, "keywords": ["dandadan", "okarun", "momo"]},
        {"anime": "Kaiju No. 8", "multiplicador": 4.0, "keywords": ["kaiju", "kafka"]},
        {"anime": "Frieren", "multiplicador": 3.5, "keywords": ["frieren", "himmel"]},
        {"anime": "Chainsaw Man", "multiplicador": 3.0, "keywords": ["chainsaw", "denji", "makima"]},
        {"anime": "Spy x Family", "multiplicador": 2.5, "keywords": ["spy family", "anya", "loid"]},
    ]


def obtener_crossovers_sugeridos() -> List[Dict]:
    """
    Retorna lista de crossovers de alto potencial para sugerir.
    """
    return [
        {
            "tipo": "IA_ANIMACION",
            "multiplicador": 10.0,
            "ejemplo": "animador destruye a bro de IA",
            "por_que_funciona": "Toca tema controversial + audiencia externa"
        },
        {
            "tipo": "CELEBRIDAD_MUSICA",
            "multiplicador": 6.0,
            "ejemplo": "Oda copió a Eminem",
            "por_que_funciona": "Audiencia de música mainstream"
        },
        {
            "tipo": "YOUTUBER_GRANDE",
            "multiplicador": 8.0,
            "ejemplo": "MrBeast llamó payasos a...",
            "por_que_funciona": "Audiencia masiva de YouTube"
        },
        {
            "tipo": "NOSTALGIA_CRITICA",
            "multiplicador": 5.0,
            "ejemplo": "4Kids ARRUINÓ One Piece",
            "por_que_funciona": "Nostalgia + crítica + audiencia 90s/2000s"
        },
        {
            "tipo": "META_PRODUCCION",
            "multiplicador": 4.0,
            "ejemplo": "Un animador escondió esto en...",
            "por_que_funciona": "Behind the scenes atrae curiosos"
        },
    ]


# =============================================================================
# INTEGRACIÓN CON PREDICTOR
# =============================================================================

def ajustar_prediccion_por_nicho(prediccion_base: Dict, titulo: str, guion: str = "") -> Dict:
    """
    Ajusta una predicción existente aplicando los factores de nicho/crossover.

    Args:
        prediccion_base: Predicción original del scorer
        titulo: Título del video
        guion: Guion del video

    Returns:
        Predicción ajustada con multiplicadores aplicados
    """
    factores = calcular_multiplicador_total(titulo, guion)
    mult = factores["multiplicador_total"]

    # Ajustar views
    views_min = prediccion_base.get("views_min", 50000)
    views_max = prediccion_base.get("views_max", 200000)

    views_min_ajustado = int(views_min * mult)
    views_max_ajustado = int(views_max * mult)

    # Ajustar resultado/clasificación
    clasificacion_original = prediccion_base.get("resultado", "AVERAGE")

    # Si el multiplicador es muy alto, subir clasificación
    if mult >= 5.0 and "FLOP" in clasificacion_original:
        nueva_clasificacion = "AVERAGE (200-400K)"
    elif mult >= 5.0 and "BAJO" in clasificacion_original:
        nueva_clasificacion = "SOLID (400-700K)"
    elif mult >= 5.0 and "AVERAGE" in clasificacion_original:
        nueva_clasificacion = "SOLID-VIRAL (700K-1M)"
    elif mult >= 3.0 and "FLOP" in clasificacion_original:
        nueva_clasificacion = "BAJO (100-200K)"
    elif mult >= 3.0 and "BAJO" in clasificacion_original:
        nueva_clasificacion = "AVERAGE (200-400K)"
    # Si el multiplicador es bajo, bajar clasificación
    elif mult < 0.7 and "VIRAL" in clasificacion_original:
        nueva_clasificacion = "SOLID (400-700K)"
    elif mult < 0.7 and "SOLID" in clasificacion_original:
        nueva_clasificacion = "AVERAGE (200-400K)"
    else:
        nueva_clasificacion = clasificacion_original

    # Construir resultado ajustado
    resultado_ajustado = {
        **prediccion_base,
        "views_min": views_min_ajustado,
        "views_max": views_max_ajustado,
        "resultado": nueva_clasificacion,
        "factores_nicho_crossover": factores,
        "multiplicador_aplicado": mult,
        "ajuste_aplicado": True
    }

    # Añadir sugerencias de nicho/crossover
    sugerencias_originales = prediccion_base.get("sugerencias", [])
    sugerencias_nicho = factores["recomendaciones"]

    # Insertar sugerencias de nicho al principio si son importantes
    if factores["desglose"]["nicho"]["detalle"]["saturacion"] in ["alta", "muy_alta"]:
        resultado_ajustado["sugerencias"] = sugerencias_nicho + sugerencias_originales
    else:
        resultado_ajustado["sugerencias"] = sugerencias_originales + sugerencias_nicho

    return resultado_ajustado


# =============================================================================
# TEST
# =============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("TEST: MÓDULO NICHO/CROSSOVER")
    print("=" * 70)

    # Test 1: Video de IA (crossover fuerte)
    print("\n1. VIDEO CON CROSSOVER IA:")
    titulo1 = "animador destruye a bro de IA #onepiece"
    resultado1 = calcular_multiplicador_total(titulo1)
    print(f"   Título: {titulo1}")
    print(f"   Multiplicador: {resultado1['multiplicador_total']}x")
    print(f"   Categoría: {resultado1['categoria']}")
    print(f"   Views estimadas: {resultado1['views_estimadas'][0]:,} - {resultado1['views_estimadas'][1]:,}")

    # Test 2: JJK trending
    print("\n2. VIDEO JJK (TRENDING):")
    titulo2 = "Gojo es el personaje más TÓXICO de JJK"
    resultado2 = calcular_multiplicador_total(titulo2)
    print(f"   Título: {titulo2}")
    print(f"   Multiplicador: {resultado2['multiplicador_total']}x")
    print(f"   Categoría: {resultado2['categoria']}")
    print(f"   Views estimadas: {resultado2['views_estimadas'][0]:,} - {resultado2['views_estimadas'][1]:,}")

    # Test 3: Naruto saturado
    print("\n3. VIDEO NARUTO (SATURADO):")
    titulo3 = "Por qué Sasuke NUNCA pudo usar su Rinnegan #naruto"
    resultado3 = calcular_multiplicador_total(titulo3)
    print(f"   Título: {titulo3}")
    print(f"   Multiplicador: {resultado3['multiplicador_total']}x")
    print(f"   Categoría: {resultado3['categoria']}")
    print(f"   Views estimadas: {resultado3['views_estimadas'][0]:,} - {resultado3['views_estimadas'][1]:,}")
    print(f"   Advertencia: {resultado3['desglose']['nicho']['detalle']['advertencia']}")

    # Test 4: Video en inglés
    print("\n4. VIDEO EN INGLÉS:")
    titulo4 = "Why NO Hokage Actually Knew How to Lead #naruto"
    resultado4 = calcular_multiplicador_total(titulo4)
    print(f"   Título: {titulo4}")
    print(f"   Multiplicador: {resultado4['multiplicador_total']}x")
    print(f"   Idioma: {resultado4['desglose']['idioma']['detalle']['idioma']}")
    print(f"   Views estimadas: {resultado4['views_estimadas'][0]:,} - {resultado4['views_estimadas'][1]:,}")

    # Test 5: Boruto muy saturado
    print("\n5. VIDEO BORUTO (MUY SATURADO):")
    titulo5 = "¿Y si Boruto tuviera el poder de Naruto?"
    resultado5 = calcular_multiplicador_total(titulo5)
    print(f"   Título: {titulo5}")
    print(f"   Multiplicador: {resultado5['multiplicador_total']}x")
    print(f"   Categoría: {resultado5['categoria']}")
    print(f"   Recomendaciones: {resultado5['recomendaciones']}")

    print("\n" + "=" * 70)
    print("ANIMES TRENDING ACTUALES:")
    print("=" * 70)
    for anime in obtener_animes_trending():
        print(f"  - {anime['anime']}: {anime['multiplicador']}x")
