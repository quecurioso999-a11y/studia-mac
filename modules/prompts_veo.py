#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Generador de Prompts VEO 3.1
Enero 2025

MODULO EXCLUSIVO PARA GOOGLE VEO 3.1
Metodología de clips atómicos cortos (3-5 segundos)
1 acción por clip, división granular del guion

OUTPUT: JSON estructurado con formato LEGO (STYLE DNA, CHARACTERS/OBJECTS, etc.)
"""

import re
from typing import List, Dict, Any

# ============================================================================
# CONFIGURACION VEO 3.1
# ============================================================================

VEO_DURACIONES = [
    (3, "3 segundos", "Clips muy cortos"),
    (4, "4 segundos", "Óptimo para VEO"),
    (5, "5 segundos", "Clips largos"),
]

# Reutilizar paletas y estilos de SORA
from modules.prompts_sora import ESTILOS_VISUALES, SORA_PALETAS

# ============================================================================
# SYSTEM PROMPT PARA ANÁLISIS DE GUIÓN
# ============================================================================

SYSTEM_PROMPT_ANALISIS_VEO = """Eres un experto en análisis de guiones para contenido visual.
Tu trabajo es analizar guiones y extraer información clave para generar videos con IA.
Responde siempre en formato estructurado."""

# ============================================================================
# ANÁLISIS DE GUIÓN PARA CHARACTER DNA
# ============================================================================

def analizar_guion_para_character_dna(guion: str, universo: str = "") -> Dict[str, Any]:
    """
    Analiza un guión con IA para extraer CHARACTER DNA automáticamente.
    
    Similar a prompts_video.py pero optimizado para VEO.
    
    Args:
        guion: Texto completo del guión
        universo: Universo/franquicia si se conoce (Naruto, Dragon Ball, etc.)
    
    Returns:
        Dict con 'character_dna', 'locations', 'analisis_completo'
    """
    import requests
    
    if not guion or not guion.strip():
        return {
            "character_dna": _construir_character_dna_fallback_veo(guion),
            "locations": "",
            "analisis_completo": "",
            "error": "Guión vacío"
        }
    
    # Obtener API key
    api_key = None
    api_url = None
    model = None
    
    try:
        from shared.config import get_claude_key, get_deepseek_key
        
        api_key = get_claude_key()
        if api_key:
            api_url = "https://api.anthropic.com/v1/messages"
            model = "claude-sonnet-4-20250514"
        else:
            api_key = get_deepseek_key()
            if api_key:
                api_url = "https://api.deepseek.com/v1/chat/completions"
                model = "deepseek-chat"
    except ImportError:
        import os
        api_key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_API_KEY")
        if api_key:
            api_url = "https://api.anthropic.com/v1/messages"
            model = "claude-sonnet-4-20250514"
        else:
            api_key = os.environ.get("DEEPSEEK_API_KEY")
            if api_key:
                api_url = "https://api.deepseek.com/v1/chat/completions"
                model = "deepseek-chat"
    
    if not api_key:
        print("[VEO][ANALISIS] No hay API key - usando fallback local")
        return {
            "character_dna": _construir_character_dna_fallback_veo(guion),
            "locations": "",
            "analisis_completo": "",
            "error": "No API key"
        }
    
    # Contexto de IP/Universo si existe
    ip_context = ""
    if universo:
        ip_context = f"""
IMPORTANTE: Este guión está basado en {universo}. 
Los personajes deben describirse con el estilo visual característico de {universo}.
Incluye los rasgos distintivos del universo en cada CHARACTER DNA.
"""
    
    # Prompt de análisis
    prompt = f"""Analiza este guión y extrae TODOS los elementos visuales importantes para crear CHARACTER DNA DETALLADO.

OBJETIVO: Crear descripciones visuales ESPECÍFICAS para que cada elemento se vea IGUAL en todos los clips donde aparece.

IMPORTANTE: CHARACTER DNA incluye PERSONAS + OBJETOS + LUGARES clave. Todo lo visual importante.
{ip_context}
1. CHARACTER DNA - Para CADA elemento importante (formato [Nombre] - descripción):

EJEMPLO PARA PERSONAS:
[Marta] - Adult woman, early 30s, shoulder-length wavy brown hair, warm brown eyes, gentle oval face, wearing cream-colored knit sweater, dark blue jeans, brown leather boots, delicate hands, soft melancholic smile

EJEMPLO PARA OBJETOS:
[Caja Misteriosa] - Weathered wooden box, 30cm, ornate brass hinges, mysterious symbols carved on lid, dust covering, locked with antique padlock

EJEMPLO PARA ESCENARIOS:
[Desván] - Attic room, slanted wooden ceiling, dusty atmosphere, single window with afternoon light streaming in, old furniture covered in white sheets, cobwebs in corners

2. ESCENARIOS PRINCIPALES - Lista de los escenarios/locaciones donde ocurre la acción

---
GUIÓN A ANALIZAR:
{guion}
---

Responde con CHARACTER DNA DETALLADO y VISUAL, sin campos vacíos ni [N/A]."""

    try:
        if "anthropic" in api_url:
            # Claude API
            response = requests.post(
                api_url,
                headers={
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json"
                },
                json={
                    "model": model,
                    "max_tokens": 4000,
                    "system": SYSTEM_PROMPT_ANALISIS_VEO,
                    "messages": [{"role": "user", "content": prompt}]
                },
                timeout=60
            )
            
            if response.status_code == 200:
                resultado = response.json()["content"][0]["text"]
            else:
                print(f"[VEO][ANALISIS] Error API Claude: {response.status_code}")
                return {
                    "character_dna": _construir_character_dna_fallback_veo(guion),
                    "locations": "",
                    "analisis_completo": "",
                    "error": f"API error {response.status_code}"
                }
        else:
            # DeepSeek API
            response = requests.post(
                api_url,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT_ANALISIS_VEO},
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": 4000
                },
                timeout=60
            )
            
            if response.status_code == 200:
                resultado = response.json()["choices"][0]["message"]["content"]
            else:
                print(f"[VEO][ANALISIS] Error API DeepSeek: {response.status_code}")
                return {
                    "character_dna": _construir_character_dna_fallback_veo(guion),
                    "locations": "",
                    "analisis_completo": "",
                    "error": f"API error {response.status_code}"
                }
        
        # Extraer CHARACTER DNA del resultado
        character_dna = _extraer_character_dna_veo(resultado)
        locations = _extraer_locations_veo(resultado)
        
        # Si no se extrajo nada, usar fallback
        if not character_dna or len(character_dna) < 20:
            character_dna = _construir_character_dna_fallback_veo(guion)
        
        return {
            "character_dna": character_dna,
            "locations": locations,
            "analisis_completo": resultado,
            "error": None
        }
        
    except requests.exceptions.Timeout:
        print("[VEO][ANALISIS] Timeout en API")
        return {
            "character_dna": _construir_character_dna_fallback_veo(guion),
            "locations": "",
            "analisis_completo": "",
            "error": "Timeout"
        }
    except Exception as e:
        print(f"[VEO][ANALISIS] Error: {e}")
        return {
            "character_dna": _construir_character_dna_fallback_veo(guion),
            "locations": "",
            "analisis_completo": "",
            "error": str(e)
        }


def _extraer_character_dna_veo(texto_analisis: str) -> str:
    """
    Extrae CHARACTER_DNA del análisis de IA.
    Versión simplificada y robusta.
    """
    resultado = []
    capturando = False
    
    for linea in texto_analisis.split('\n'):
        linea_limpia = linea.strip()
        
        # Detectar inicio de sección CHARACTER DNA
        if 'CHARACTER DNA' in linea_limpia.upper() or 'CHARACTER_DNA' in linea_limpia.upper():
            capturando = True
            continue
        
        # Detectar fin (cuando empieza otra sección)
        if capturando and linea_limpia:
            if linea_limpia.startswith('2.') or 'ESCENARIOS' in linea_limpia.upper() or linea_limpia.startswith('---'):
                capturando = False
                continue
        
        # Capturar líneas con formato [Nombre] - descripción
        if capturando and linea_limpia:
            # Buscar patrón [Nombre] - descripción
            match = re.match(r'\[([^\]]+)\]\s*[-–:]\s*(.+)', linea_limpia)
            if match:
                nombre = match.group(1).strip()
                descripcion = match.group(2).strip()
                
                # Todo como CHARACTER_DNA para compatibilidad
                tipo = "CHARACTER_DNA"
                
                resultado.append(f"{tipo}: {nombre}, {descripcion}")
    
    return '\n'.join(resultado) if resultado else ""


def _extraer_locations_veo(texto_analisis: str) -> str:
    """Extrae las locaciones/escenarios del análisis."""
    resultado = []
    capturando = False
    
    for linea in texto_analisis.split('\n'):
        linea_limpia = linea.strip()
        
        # Detectar inicio de sección ESCENARIOS
        if 'ESCENARIOS' in linea_limpia.upper() or 'LOCATIONS' in linea_limpia.upper():
            capturando = True
            continue
        
        if capturando and linea_limpia:
            # Detectar fin
            if linea_limpia.startswith('---') or linea_limpia.startswith('3.'):
                break
            
            # Capturar líneas con contenido
            if linea_limpia.startswith('-') or linea_limpia.startswith('•') or re.match(r'\[.+\]', linea_limpia):
                resultado.append(linea_limpia)
    
    return '\n'.join(resultado) if resultado else ""


def _construir_character_dna_fallback_veo(guion: str = "") -> str:
    """
    Genera CHARACTER DNA genérico detectando género desde el guión.
    Fallback cuando no hay API disponible.
    """
    genero = _detectar_genero_personaje_veo(guion)
    
    if genero == 'female':
        return """CHARACTER_DNA: Marta, female, early 30s, caucasian, slender build, shoulder-length wavy brown hair with natural highlights, warm brown eyes with expressive eyebrows, gentle oval face, soft smile, wearing casual cream-colored knit sweater, dark blue jeans, small silver earrings, delicate hands, natural makeup, warm and approachable demeanor"""
    else:
        return """CHARACTER_DNA: [Protagonist], male, early 30s, caucasian, athletic build with defined shoulders, short dark brown hair styled naturally, deep blue eyes with strong gaze, square jawline, confident posture, wearing dark navy casual jacket over white shirt, dark pants, no jewelry, strong hands, determined but kind expression"""


def _detectar_genero_personaje_veo(guion: str) -> str:
    """Detecta el género predominante del personaje principal en el guión."""
    if not guion:
        return 'male'
    
    guion_lower = guion.lower()
    
    # Indicadores femeninos
    fem_indicators = ['ella', 'mujer', 'chica', 'madre', 'hija', 'hermana', 'esposa', 'novia', 
                      'abuela', 'tía', 'princesa', 'reina', 'señora', 'dama', 'niña',
                      'la protagonista', 'nuestra heroína', 'marta', 'maría', 'ana', 'lucía']
    
    # Indicadores masculinos  
    masc_indicators = ['él', 'hombre', 'chico', 'padre', 'hijo', 'hermano', 'esposo', 'novio',
                       'abuelo', 'tío', 'príncipe', 'rey', 'señor', 'caballero', 'niño',
                       'el protagonista', 'nuestro héroe', 'juan', 'carlos', 'pedro', 'luis']
    
    fem_count = sum(1 for ind in fem_indicators if ind in guion_lower)
    masc_count = sum(1 for ind in masc_indicators if ind in guion_lower)
    
    if fem_count > masc_count:
        return 'female'
    elif masc_count > fem_count:
        return 'male'
    else:
        return 'female'  # Default femenino (más común en cuentos)


# ============================================================================
# FUNCIONES DE DIVISIÓN ATÓMICA
# ============================================================================

def dividir_escena_atomica(texto: str, duracion_base: int = 4) -> List[Dict[str, Any]]:
    """
    Divide una escena en clips atómicos para VEO.
    Principio: 1 acción/movimiento = 1 clip
    """
    clips = []
    
    # Dividir por oraciones
    oraciones = re.split(r'[.!?]\s+', texto)
    oraciones = [o.strip() for o in oraciones if o.strip() and len(o.strip()) > 10]
    
    for oracion in oraciones:
        # Detectar si tiene múltiples acciones (comas, "y", etc.)
        sub_acciones = re.split(r',\s+|\s+y\s+', oracion)
        
        # Si tiene múltiples sub-acciones, dividir
        if len(sub_acciones) > 1:
            for sub in sub_acciones:
                sub = sub.strip()
                if len(sub) > 15:  # Mínimo 15 caracteres
                    clips.append({
                        "texto": sub,
                        "duracion": duracion_base,
                        "tipo": "accion_atomica"
                    })
        else:
            # Una sola acción
            clips.append({
                "texto": oracion,
                "duracion": duracion_base,
                "tipo": "accion_completa"
            })
    
    return clips


def extraer_verbos_accion(texto: str) -> List[str]:
    """Extrae verbos de acción del texto."""
    texto_lower = texto.lower()
    
    # Lista de verbos de acción comunes
    verbos_accion = [
        "conduc", "corr", "salt", "camin", "vol", "cae",
        "explo", "grit", "llor", "ríe", "mir", "busca",
        "atac", "escap", "huy", "persig", "agarr", "tir",
        "abr", "cierr", "entr", "sal", "sub", "baj"
    ]
    
    verbos_encontrados = []
    for verbo in verbos_accion:
        if verbo in texto_lower:
            verbos_encontrados.append(verbo)
    
    return verbos_encontrados


def detectar_objetos_foco(texto: str) -> List[str]:
    """Detecta objetos o elementos de foco en el texto."""
    texto_lower = texto.lower()
    
    objetos_keywords = {
        "ferrari": "Vehicle",
        "coche": "Car",
        "auto": "Vehicle",
        "dashboard": "Dashboard",
        "velocímetro": "Speedometer",
        "rostro": "Face",
        "cara": "Face",
        "ojos": "Eyes",
        "manos": "Hands",
        "ciudad": "City",
        "edificio": "Building",
        "calle": "Street",
        "perro": "Dog",
        "lobo": "Wolf",
        "explosión": "Explosion",
        "fuego": "Fire",
        "luz": "Light",
        "vela": "Candle"
    }
    
    objetos = []
    for keyword, obj in objetos_keywords.items():
        if keyword in texto_lower:
            objetos.append(obj)
    
    return list(set(objetos))


# ============================================================================
# GENERACIÓN DE PROMPTS VEO
# ============================================================================

def traducir_texto_literal(texto: str) -> str:
    """
    Traduce texto español a inglés de forma literal/simple.
    v2.0 - Traducción básica para prompts VEO.
    """
    traducciones = {
        # Vehículos
        "ferrari": "Ferrari", "ferraris": "Ferrari",
        "coche": "car", "coches": "cars",
        "auto": "car", "autos": "cars",
        "vehículo": "vehicle",
        
        # Acciones de conducción
        "conduc": "driving", "conduces": "driving", "conduce": "driving",
        "maneja": "driving", "manejas": "driving",
        
        # Velocidad
        "300": "300", "km/h": "km/h", "por hora": "per hour",
        "rápido": "fast", "rápida": "fast", "velocidad": "speed",
        
        # Emociones
        "euforia": "euphoria", "eufórico": "euphoric",
        "alegr": "joy", "feliz": "happy",
        "trist": "sad", "soledad": "loneliness",
        "miedo": "fear", "terror": "terror",
        
        # Lugares
        "ciudad": "city", "calle": "street", "calles": "streets",
        "tierra": "Earth", "mundo": "world",
        "autopista": "highway", "carretera": "road",
        
        # Descriptores
        "vacío": "empty", "vacía": "empty", "abandonado": "abandoned",
        "solo": "alone", "última": "last", "último": "last",
        "rey": "king", "eres": "you are",
        "sin": "without", "leyes": "laws", "trabajo": "work",
        
        # Tiempos
        "día": "day", "mes": "month", "año": "year",
        "uno": "one", "cinco": "five",
        
        # Otros
        "persona": "person", "personas": "people",
        "si": "if", "fueras": "were", "última": "last"
    }
    
    resultado = texto.lower()
    for esp, eng in traducciones.items():
        resultado = resultado.replace(esp, eng)
    
    return resultado


def generar_accion_especifica_veo(texto: str, duracion: int) -> str:
    """
    Genera una descripción de acción específica para VEO.
    v4.0 - Detección expandida con más patrones.
    """
    texto_lower = texto.lower()
    
    # Traducir texto para tener contexto en inglés
    texto_traducido = traducir_texto_literal(texto)
    
    # PRIORIDAD 1: Conceptos muy específicos
    # Última persona
    if "última persona" in texto_lower or ("última" in texto_lower and "tierra" in texto_lower):
        return "Character standing completely ALONE in vast empty intersection, arms SPREADING wide in realization, slowly TURNING 360° to scan the abandoned world with mix of shock and wonder"
    
    # Día uno / inicio
    if "día uno" in texto_lower or "día 1" in texto_lower:
        if "euforia" in texto_lower:
            return "Character BURSTING with euphoric energy in empty city, jumping and SPINNING with wild abandon, arms FLYING in celebration of absolute freedom"
        else:
            return "Character experiencing FIRST moments of solitude, facial expression transitioning from confusion to dawning realization"
    
    # Euforia / Alegría intensa
    if "euforia" in texto_lower and ("total" in texto_lower or "alegr" in texto_lower):
        return "Character's face FILLING frame with MANIC euphoric JOY, eyes BLAZING with wild excitement, mouth open in ecstatic laughter, hair whipping in wind"
    
    # Rey del mundo
    if "rey" in texto_lower and "mundo" in texto_lower:
        return "Character striking triumphant KING pose atop elevated position, arms SPREAD wide claiming dominion, silhouette against dramatic sky, confident POWERFUL stance"
    
    # Sin leyes / libertad total
    if ("sin leyes" in texto_lower or "sin trabajo" in texto_lower) and "sin" in texto_lower:
        return "Character REVELING in absolute freedom, tossing jacket away, SPINNING with arms spread, facial expression showing liberation from all constraints"
    
    # VEHÍCULOS: Ferrari siempre es específico
    if "ferrari" in texto_lower or ("conduc" in texto_lower and ("300" in texto_lower or "rápid" in texto_lower)):
        # Si menciona Ferrari, siempre es un Ferrari rojo específico
        if "300" in texto_lower or "velocidad" in texto_lower or "rápid" in texto_lower:
            return "Red Ferrari 488 GTB EXPLODING through empty city streets at 300 km/h, engine ROARING, motion blur streaking, aggressive weaving between abandoned cars"
        else:
            return "Red Ferrari 488 GTB accelerating aggressively through empty streets, sleek aerodynamic body, chrome details gleaming, engine rumbling"
    
    elif "conduc" in texto_lower or "coche" in texto_lower or "auto" in texto_lower:
        return "Luxury sports car driving through empty highway, smooth movement, chrome details gleaming"
    
    elif "dashboard" in texto_lower or "velocímetro" in texto_lower:
        return "Dashboard speedometer needle VIOLENTLY SLAMMING from low to maximum speed, tachometer BOUNCING redline, warning lights FLASHING red"
    
    elif "grit" in texto_lower or "sonr" in texto_lower or "cara" in texto_lower:
        return "Character's face FILLING FRAME with intense expression, eyes BLAZING with emotion, facial features animated"
    
    elif "corr" in texto_lower or "huy" in texto_lower or "escap" in texto_lower:
        return "Character SPRINTING at full speed toward camera, arms PUMPING frantically, desperate expression, obstacles FLYING past"
    
    elif "explo" in texto_lower:
        return "MASSIVE EXPLOSION ERUPTING with orange fireball, SHOCKWAVE expanding outward visibly, debris FLYING"
    
    elif "perro" in texto_lower or "lobo" in texto_lower:
        return "Pack of wild predators with GLOWING eyes emerging from shadows, teeth BARED, stalking toward camera in coordinated formation"
    
    elif "luz" in texto_lower and ("muere" in texto_lower or "apag" in texto_lower):
        return "City lights FLICKERING then DYING in cascading waves, darkness SPREADING like ink across skyline"
    
    elif "tirit" in texto_lower or "frío" in texto_lower or "tiembl" in texto_lower:
        return "Character CONVULSING with violent shivers, wrapped in blankets, breath EXPLODING as white vapor, lips blue"
    
    elif "vela" in texto_lower or "llama" in texto_lower:
        return "Single candle flame WHIPPING dangerously close to dying, hands DESPERATELY cupping around it, orange glow flickering"
    
    elif "habla" in texto_lower or "maniquí" in texto_lower:
        return "Character having animated conversation with mannequin, GESTURING wildly, treating inanimate object as real person"
    
    elif "alucinación" in texto_lower or "fantasma" in texto_lower:
        return "Ghostly transparent figures FLICKERING into existence surrounding character, strobing in-out rapidly"
    
    elif "senta" in texto_lower or "solo" in texto_lower:
        return "Character sitting alone in vast empty space, hunched posture emphasizing isolation and defeat"
    
    else:
        # Acción genérica pero específica
        return "Character performing primary action, focused movement with clear intent, emotional expression visible"


# ============================================================================
# BANCO DE CÁMARAS VARIADAS
# ============================================================================

# Contador global para rotar cámaras (evitar repetición)
_camera_rotation_index = 0

CAMARAS_POR_TIPO = {
    "accion": [
        "FAST TRACKING shot following action at speed",
        "LOW ANGLE dynamic shot emphasizing power",
        "WHIP PAN following rapid movement",
        "HANDHELD shaky cam increasing tension",
        "SNAP ZOOM to intense moment",
        "DUTCH ANGLE tilted dramatic framing",
        "CRANE SHOT sweeping over action",
        "POV shot from character perspective",
        "TRACKING alongside subject in motion",
        "STEADICAM fluid pursuit shot"
    ],
    "emocion": [
        "EXTREME CLOSE-UP on eyes/face",
        "SLOW PUSH-IN building intensity",
        "PULL BACK revealing isolation",
        "CIRCULAR ORBIT around subject",
        "STATIC FRONTAL intimate framing",
        "SIDE PROFILE contemplative angle",
        "OVER SHOULDER intimate perspective",
        "MACRO DETAIL shot on key element",
        "REFLECTION SHOT in surface/mirror",
        "SILHOUETTE against light source"
    ],
    "establecimiento": [
        "WIDE ESTABLISHING panoramic view",
        "AERIAL DRONE sweeping landscape",
        "CRANE UP revealing scale",
        "DOLLY FORWARD into scene",
        "TILT UP revealing height",
        "PAN across environment",
        "STATIC WIDE contextual framing",
        "TRACKING THROUGH environment",
        "BIRD'S EYE overhead perspective",
        "GOLDEN HOUR silhouette shot"
    ],
    "transicion": [
        "MATCH CUT visual transition",
        "FADE THROUGH time passage",
        "ZOOM OUT to reveal context",
        "RACK FOCUS shifting attention",
        "SPLIT SCREEN comparison",
        "MERGE SHOT combining elements",
        "DISSOLVE atmospheric blend",
        "WIPE revealing new scene",
        "HARD CUT dramatic break",
        "SMASH ZOOM sudden intensity"
    ],
    "climax": [
        "SNAP ZOOM to dramatic peak",
        "360 ORBIT around climactic moment",
        "ACCELERATING PUSH-IN building tension",
        "CRANE DOWN to reveal impact",
        "EXPLOSIVE PULL BACK from action",
        "FREEZE FRAME capturing moment",
        "RAPID CUTTING montage style",
        "SLOW MOTION emphasis shot",
        "DRAMATIC LOW ANGLE hero framing",
        "EPIC WIDE capturing scale"
    ]
}

# Cámaras específicas para contenidos de anime
CAMARAS_ANIME = [
    "DRAMATIC LOW ANGLE looking up at character",
    "SPEED LINES tracking rapid motion",
    "EXTREME CLOSE-UP on intense eyes",
    "SIDE PROFILE dramatic lighting",
    "360 ORBIT during power moment",
    "SNAP ZOOM to reaction face",
    "WIDE ESTABLISHING showing scale",
    "OVERHEAD looking down at scene",
    "DUTCH ANGLE during tension",
    "HANDHELD chaos during battle"
]


def generar_movimiento_camara_veo(texto: str, emocion: str, escena_num: int = 1, total_escenas: int = 1) -> str:
    """
    Genera movimiento de cámara VARIADO para VEO.
    v2.0 - Sistema de rotación + detección de tipo de escena
    
    Args:
        texto: Texto de la escena
        emocion: Emoción detectada
        escena_num: Número de escena actual
        total_escenas: Total de escenas (para posición)
    """
    global _camera_rotation_index
    texto_lower = texto.lower()
    
    # 1. Detectar TIPO de escena
    tipo_escena = _detectar_tipo_escena(texto_lower, emocion, escena_num, total_escenas)
    
    # 2. Obtener banco de cámaras para ese tipo
    camaras_disponibles = CAMARAS_POR_TIPO.get(tipo_escena, CAMARAS_POR_TIPO["emocion"])
    
    # 3. Detectar si es contenido anime (para usar cámaras específicas)
    es_anime = _es_contenido_anime(texto_lower)
    if es_anime and tipo_escena in ["accion", "climax"]:
        camaras_disponibles = CAMARAS_ANIME
    
    # 4. Seleccionar cámara rotando (evitar repetición)
    idx = (_camera_rotation_index + escena_num) % len(camaras_disponibles)
    camara_seleccionada = camaras_disponibles[idx]
    
    # 5. Incrementar rotación global
    _camera_rotation_index = (_camera_rotation_index + 1) % 100
    
    # 6. Añadir contexto específico del texto si aplica
    camara_final = _personalizar_camara(camara_seleccionada, texto_lower, emocion)
    
    return camara_final


def _detectar_tipo_escena(texto_lower: str, emocion: str, escena_num: int, total_escenas: int) -> str:
    """Detecta el tipo de escena para seleccionar banco de cámaras apropiado."""
    
    # Posición en el guion
    posicion = escena_num / max(total_escenas, 1)
    
    # Palabras clave para cada tipo
    palabras_accion = ["explo", "atac", "luch", "corr", "salt", "golpe", "ruge", "destru", 
                       "choc", "veloz", "rápid", "dispar", "pelea", "combat"]
    palabras_establecimiento = ["ciudad", "mundo", "tierra", "aldea", "villa", "montaña", 
                                "paisaje", "vista", "lugar", "escenario"]
    palabras_climax = ["final", "poder", "transforma", "despiert", "activ", "máximo", 
                       "último", "explota", "libera", "rinnegan", "sharingan", "byakugan"]
    palabras_transicion = ["años", "tiempo", "pasó", "después", "más tarde", "creció", 
                           "cambió", "transición"]
    
    # Detectar por palabras clave
    for palabra in palabras_climax:
        if palabra in texto_lower:
            return "climax"
    
    for palabra in palabras_accion:
        if palabra in texto_lower:
            return "accion"
    
    for palabra in palabras_transicion:
        if palabra in texto_lower:
            return "transicion"
    
    for palabra in palabras_establecimiento:
        if palabra in texto_lower:
            return "establecimiento"
    
    # Detectar por emoción
    if emocion in ["terror", "miedo", "pánico", "anger", "fury"]:
        return "accion"
    elif emocion in ["tristeza", "soledad", "sadness", "sorrow", "loneliness"]:
        return "emocion"
    elif emocion in ["euphoric joy", "triumphant confidence", "empowerment"]:
        if posicion > 0.8:  # Últimas escenas
            return "climax"
        return "emocion"
    
    # Por defecto según posición
    if posicion < 0.15:  # Primeras escenas
        return "establecimiento"
    elif posicion > 0.85:  # Últimas escenas
        return "climax"
    else:
        return "emocion"


def _es_contenido_anime(texto_lower: str) -> bool:
    """Detecta si el contenido es de anime/manga."""
    palabras_anime = [
        "naruto", "sasuke", "sakura", "kakashi", "hokage", "chakra", "jutsu",
        "goku", "vegeta", "saiyan", "dragon ball", "kamehameha",
        "luffy", "zoro", "one piece", "pirata", "haki",
        "titan", "eren", "mikasa", "levi",
        "ninja", "shinobi", "kunai", "sharingan", "byakugan", "rinnegan",
        "kyubi", "kurama", "jinchuriki", "bijuu",
        "anime", "manga"
    ]
    return any(palabra in texto_lower for palabra in palabras_anime)


def _personalizar_camara(camara_base: str, texto_lower: str, emocion: str) -> str:
    """Añade personalización contextual a la cámara seleccionada."""
    
    # Añadir modificadores según contexto
    if "ojo" in texto_lower or "mirada" in texto_lower or "rinnegan" in texto_lower:
        if "CLOSE" not in camara_base:
            return f"{camara_base}, then SNAP to eyes"
    
    if "paraliz" in texto_lower or "inmóvil" in texto_lower or "congel" in texto_lower:
        return f"{camara_base}, HOLDING on frozen moment"
    
    if "transform" in texto_lower or "despiert" in texto_lower:
        return f"{camara_base} as transformation unfolds"
    
    if "solo" in texto_lower or "aislad" in texto_lower:
        if "PULL" not in camara_base and "WIDE" not in camara_base:
            return f"{camara_base}, emphasizing isolation"
    
    return camara_base


def generar_sfx_veo(texto: str) -> str:
    """
    Genera efectos de sonido específicos para VEO.
    v2.0 - SFX más detallados y cinematográficos.
    """
    texto_lower = texto.lower()
    sfx = []
    
    # Vehículos
    if "ferrari" in texto_lower:
        if "300" in texto_lower or "velocidad" in texto_lower or "rápid" in texto_lower:
            sfx.append("V12 engine SCREAMING at max RPM, tire screeching")
        else:
            sfx.append("Ferrari engine rumbling, exhaust growling")
    elif "motor" in texto_lower or "coche" in texto_lower or "conduc" in texto_lower:
        sfx.append("Engine roaring, tires on asphalt")
    
    # Acciones violentas
    if "explo" in texto_lower:
        sfx.append("Massive explosion boom, shockwave rumble")
    if "crash" in texto_lower or "choca" in texto_lower:
        sfx.append("Metal CRASHING, glass shattering")
    
    # Movimiento humano
    if "corr" in texto_lower or "sprint" in texto_lower:
        sfx.append("Footsteps POUNDING, heavy breathing")
    if "grit" in texto_lower or "grita" in texto_lower:
        sfx.append("Intense vocal expression (visual)")
    
    # Animales
    if "perro" in texto_lower or "lobo" in texto_lower:
        sfx.append("Wild dogs SNARLING aggressively, paws pounding")
    
    # Ambiente
    if "viento" in texto_lower:
        sfx.append("Wind HOWLING through empty streets")
    if "silencio" in texto_lower or "vacío" in texto_lower:
        sfx.append("Oppressive silence, distant echoes")
    if "ciudad" in texto_lower and "vacía" in texto_lower:
        sfx.append("Eerie emptiness, no human sounds")
    
    # Emociones (sonidos ambientales que reflejan emoción)
    if "euforia" in texto_lower or "alegr" in texto_lower or "rey" in texto_lower:
        if not sfx:  # Solo si no hay otros sonidos
            sfx.append("Triumphant atmosphere, wind of freedom")
    
    # Fallback
    if not sfx:
        sfx.append("Atmospheric ambience")
    
    return ", ".join(sfx)


def construir_prompt_veo(
    texto: str,
    style_dna: str,
    character_dna: str,
    duracion: int,
    aspecto: str,
    num_clip: int,
    total_clips: int = 1
) -> str:
    """
    Construye un prompt VEO con formato estructurado (igual que SORA).
    v5.0 - Traducción literal + descripciones específicas + cámaras variadas.
    """
    texto_lower = texto.lower()
    
    # Extraer paleta del STYLE DNA
    paleta = "cinematic color palette"
    if "Palette anchors:" in style_dna:
        for linea in style_dna.split("\n"):
            if "Palette anchors:" in linea:
                paleta = linea.replace("Palette anchors:", "").strip()
    
    # CHARACTERS/OBJECTS - v4.0 MÁS ESPECÍFICO
    characters_section = ""
    
    # Detectar personaje (extraer del CHARACTER DNA si existe)
    if character_dna and "CHARACTER_DNA:" in character_dna:
        try:
            # Extraer descripción básica del CHARACTER DNA
            dna_line = character_dna.split('\n')[0]
            if '[GENERIC]' not in dna_line:
                # Usar CHARACTER DNA específico
                characters_section += f"{dna_line}\n"
            else:
                # Genérico
                characters_section += "Protagonist: Athletic male, 30s, determined expression, casual attire\n"
        except:
            characters_section += "Protagonist: Athletic male, 30s, determined expression, casual attire\n"
    else:
        characters_section += "Protagonist: Athletic male, 30s, determined expression, casual attire\n"
    
    # Detectar objetos específicos del texto
    if "ferrari" in texto_lower:
        characters_section += "Ferrari_488_GTB: Red sports car, aggressive aerodynamics, carbon fiber details, chrome accents\n"
    elif "coche" in texto_lower or "auto" in texto_lower:
        characters_section += "Sports_Car: Luxury vehicle, sleek design, chrome details\n"
    
    if "dashboard" in texto_lower or "velocímetro" in texto_lower:
        characters_section += "Dashboard: Speedometer, tachometer, digital displays, warning lights\n"
    
    if "perro" in texto_lower or "lobo" in texto_lower:
        characters_section += "Wild_Dogs: Pack of feral dogs, glowing yellow eyes, matted fur, aggressive stance\n"
    
    if "maniquí" in texto_lower:
        characters_section += "Mannequin: Department store dummy, blank expression, plastic features\n"
    
    # Detectar emoción básica
    emociones_map = {
        "euforia": "euphoric joy", "alegr": "joy", "feliz": "happiness",
        "trist": "sadness", "llor": "sorrow", "sol": "loneliness",
        "miedo": "fear", "terror": "terror", "pánico": "panic",
        "ira": "anger", "enfad": "anger", "furia": "fury",
        "rey": "triumphant confidence", "poder": "empowerment"
    }
    
    emocion = "neutral"
    for key, emo in emociones_map.items():
        if key in texto_lower:
            emocion = emo
            break
    
    # Generar acción ESPECÍFICA (ya con traducción interna)
    accion = generar_accion_especifica_veo(texto, duracion)
    
    # Aplicar dinamismo (mayúsculas)
    accion = aplicar_dinamismo_veo(accion)
    
    # Camera y SFX - v5.0 con variedad de cámaras
    camera = generar_movimiento_camara_veo(texto, emocion, num_clip, total_clips)
    sfx = generar_sfx_veo(texto)
    
    # Detectar locación (mejorada)
    location = detectar_locacion_veo(texto)
    
    # Construir prompt
    prompt = f"""STYLE DNA: {style_dna.replace('Style:', '').strip()}
Palette anchors: {paleta}
Visual quality: high detail animation, cinematic lighting, 2K resolution

CHARACTERS/OBJECTS IN THIS SCENE:
{characters_section.strip()}

Scene: {location}

[0-{duracion}s]: {accion}

Camera: {camera}
SFX: {sfx}

NO TALKING, NO LIP SYNC, NO TEXT"""
    
    return prompt


def detectar_locacion_veo(texto: str) -> str:
    """
    Detecta locación de forma específica.
    v2.0 - Descripciones más detalladas y cinematográficas.
    """
    texto_lower = texto.lower()
    
    # Locaciones específicas con más detalle
    if "tierra" in texto_lower and ("última" in texto_lower or "solo" in texto_lower):
        return "Post-apocalyptic empty Earth, abandoned civilization, eerie silence"
    elif "ciudad" in texto_lower and ("vacía" in texto_lower or "abandonada" in texto_lower):
        return "Completely abandoned modern city, empty streets, frozen traffic, no people"
    elif "carretera" in texto_lower or "autopista" in texto_lower or "highway" in texto_lower:
        if "vacía" in texto_lower or "abandonada" in texto_lower:
            return "Empty multi-lane highway, abandoned vehicles, desolate landscape"
        else:
            return "Open highway, clear road stretching ahead"
    elif "ciudad" in texto_lower or "calle" in texto_lower or "calles" in texto_lower:
        if "rey" in texto_lower or "poder" in texto_lower:
            return "Urban city streets, commanding presence, dominance over empty space"
        else:
            return "Modern city streets, urban environment, metropolitan setting"
    elif "interior" in texto_lower or "habitación" in texto_lower or "cuarto" in texto_lower:
        if "oscur" in texto_lower or "frío" in texto_lower:
            return "Dark frozen interior room, minimal lighting, cold atmosphere"
        else:
            return "Interior room setting, domestic space"
    elif "bosque" in texto_lower or "naturaleza" in texto_lower:
        return "Overgrown wilderness, nature reclaiming urban space"
    elif "techo" in texto_lower or "azotea" in texto_lower:
        return "Building rooftop, vast empty cityscape visible below"
    elif "mundo" in texto_lower:
        if "rey" in texto_lower:
            return "Panoramic view suggesting dominion over the entire world"
        else:
            return "Wide establishing shot of the world"
    else:
        # Intentar inferir del contexto
        if "conduc" in texto_lower or "ferrari" in texto_lower:
            return "Empty city streets perfect for high-speed driving"
        elif "euforia" in texto_lower or "feliz" in texto_lower:
            return "Open environment reflecting emotional freedom"
        else:
            return "Cinematic environment appropriate for the scene"


def aplicar_dinamismo_veo(accion: str) -> str:
    """Aplica dinamismo con mayúsculas en verbos clave."""
    palabras = [
        "explodes", "crashes", "slams", "bursts", "launches", "speeds",
        "sprints", "runs", "leaps", "flies", "erupts", "blasts",
        "violent", "aggressive", "massive", "desperate", "frantic",
        "fills", "blazing", "pumping", "flickering", "dying", "spreading"
    ]
    
    for palabra in palabras:
        # Mayúscula completa
        accion = accion.replace(palabra, palabra.upper())
        # Capitalize
        accion = accion.replace(palabra.capitalize(), palabra.upper())
    
    return accion


# ============================================================================
# FUNCIÓN PRINCIPAL DE GENERACIÓN VEO
# ============================================================================

def generar_prompts_veo(
    guion: str,
    style_dna: str,
    character_dna: str,
    num_clips_deseados: int,
    duracion_clip: int = 4,
    aspecto: str = "9:16"
) -> List[Dict[str, Any]]:
    """
    Función principal que genera todos los prompts VEO.
    
    Args:
        guion: Texto del guion completo
        style_dna: STYLE DNA (Pixar, etc.)
        character_dna: CHARACTER DNA
        num_clips_deseados: Número de clips que el usuario quiere
        duracion_clip: 3, 4 o 5 segundos
        aspecto: 16:9, 9:16, 1:1
    
    Returns:
        Lista de diccionarios con prompts generados
    """
    
    # Dividir guion en fragmentos base
    fragmentos = [f.strip() for f in guion.split("\n\n") if f.strip()]
    
    # Si hay muy pocos, dividir por oraciones
    if len(fragmentos) < num_clips_deseados // 2:
        nuevos_fragmentos = []
        for frag in fragmentos:
            oraciones = re.split(r'[.!?]\s+', frag)
            for oracion in oraciones:
                oracion = oracion.strip()
                if oracion and len(oracion) > 20:
                    nuevos_fragmentos.append(oracion)
        fragmentos = nuevos_fragmentos if nuevos_fragmentos else fragmentos
    
    # Dividir cada fragmento en clips atómicos
    todos_clips = []
    for frag in fragmentos:
        clips_atomicos = dividir_escena_atomica(frag, duracion_clip)
        todos_clips.extend(clips_atomicos)
    
    # Ajustar al número deseado
    if len(todos_clips) < num_clips_deseados:
        # Subdividir más los clips más largos
        while len(todos_clips) < num_clips_deseados and len(todos_clips) > 0:
            # Buscar clip más largo y dividirlo
            idx_mas_largo = max(range(len(todos_clips)), key=lambda i: len(todos_clips[i]["texto"]))
            clip_largo = todos_clips[idx_mas_largo]
            
            # Intentar dividir por comas
            partes = clip_largo["texto"].split(",")
            if len(partes) > 1 and all(len(p.strip()) > 10 for p in partes):
                todos_clips[idx_mas_largo] = {
                    "texto": partes[0].strip(),
                    "duracion": duracion_clip,
                    "tipo": "subdivided"
                }
                todos_clips.insert(idx_mas_largo + 1, {
                    "texto": partes[1].strip(),
                    "duracion": duracion_clip,
                    "tipo": "subdivided"
                })
            else:
                break
    
    # Limitar al número deseado
    todos_clips = todos_clips[:num_clips_deseados]
    
    # Generar prompts
    prompts_generados = []
    total = len(todos_clips)
    for i, clip in enumerate(todos_clips, 1):
        prompt = construir_prompt_veo(
            texto=clip["texto"],
            style_dna=style_dna,
            character_dna=character_dna,
            duracion=clip["duracion"],
            aspecto=aspecto,
            num_clip=i,
            total_clips=total
        )
        
        prompts_generados.append({
            "index": i,
            "texto_original": clip["texto"],
            "prompt": prompt,
            "duracion": clip["duracion"],
            "tipo": clip["tipo"]
        })
    
    return prompts_generados


# ============================================================================
# UTILIDADES
# ============================================================================

def estimar_clips_veo(guion: str) -> int:
    """Estima cuántos clips VEO se generarán automáticamente."""
    # Contar oraciones
    oraciones = re.split(r'[.!?]\s+', guion)
    oraciones = [o for o in oraciones if o.strip() and len(o.strip()) > 15]
    
    # Estimar ~2-3 clips por oración (porque VEO subdivide más)
    estimacion = len(oraciones) * 2.5
    
    return int(estimacion)


def generar_prompt_veo_single(
    texto_es: str,
    estilo_info: dict,
    plataforma_info: dict,
    escena_num: int = 1,
    total_escenas: int = 1,
    guion_completo: str = "",
    character_dna: str = "",
    ip_detectada: dict = None,
    universo: str = ""
) -> str:
    """
    Genera UN SOLO prompt VEO usando IA (Claude o DeepSeek).
    
    v3.0 - CON SOPORTE PARA UNIVERSO/FRANQUICIA
    
    VEO genera clips atómicos de 3-5 segundos con 1 acción por clip.
    
    Args:
        texto_es: Texto de esta escena/clip (ya atomizado)
        estilo_info: Dict con 'prompt_style' y otros datos de estilo
        plataforma_info: Dict con 'aspect' y otros datos de plataforma
        escena_num: Número de escena actual
        total_escenas: Total de escenas
        guion_completo: Guion completo para contexto
        character_dna: CHARACTER DNA string
        ip_detectada: IP detectada (Dragon Ball, Naruto, etc.)
        universo: Universo/franquicia de los personajes (Naruto, Dragon Ball, etc.)
    
    Returns:
        String con el prompt VEO completo
    """
    import requests
    
    # Intentar obtener API keys
    api_key = None
    api_url = None
    model = None
    
    try:
        from shared.config import get_claude_key, get_deepseek_key
        
        # Intentar Claude primero
        api_key = get_claude_key()
        if api_key:
            api_url = "https://api.anthropic.com/v1/messages"
            model = "claude-sonnet-4-20250514"
            print(f"[VEO] Usando Claude API")
        else:
            # Intentar DeepSeek
            api_key = get_deepseek_key()
            if api_key:
                api_url = "https://api.deepseek.com/v1/chat/completions"
                model = "deepseek-chat"
                print(f"[VEO] Usando DeepSeek API")
    except ImportError:
        print("[VEO] No se pudo importar config, buscando en variables de entorno...")
        import os
        api_key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_API_KEY")
        if api_key:
            api_url = "https://api.anthropic.com/v1/messages"
            model = "claude-sonnet-4-20250514"
        else:
            api_key = os.environ.get("DEEPSEEK_API_KEY")
            if api_key:
                api_url = "https://api.deepseek.com/v1/chat/completions"
                model = "deepseek-chat"
    
    # Determinar el universo PRIMERO (prioridad: parámetro > ip_detectada)
    universo_final = universo
    if not universo_final and ip_detectada:
        universo_final = ip_detectada.get("nombre", "")
    
    if not api_key:
        print("[VEO][ERROR] No hay API key configurada - usando fallback local")
        return _generar_prompt_veo_fallback(texto_es, estilo_info, plataforma_info, escena_num, total_escenas, character_dna, universo_final)
    
    # Extraer style DNA del estilo_info
    style_dna = estilo_info.get('prompt_style', 'Pixar 3D animation style')
    
    # Si no hay character_dna, crear uno genérico
    if not character_dna or not character_dna.strip():
        character_dna = "CHARACTER_DNA: [GENERIC], male, 30s, caucasian, athletic build, short brown hair, blue eyes, determined expression, dark jacket, no accessories"
    
    # Extraer aspecto de plataforma_info
    aspecto = plataforma_info.get('aspect', '9:16')
    
    # Contexto del universo para el system prompt
    universo_context = ""
    if universo_final:
        universo_context = f"""
10. UNIVERSE/FRANCHISE: This content is from the {universo_final} universe
    - Use visual style and aesthetics characteristic of {universo_final}
    - Character designs should match {universo_final} art style
    - Environment and atmosphere should feel like {universo_final}
"""
    
    # SYSTEM PROMPT para VEO 3.1 - v5.0 con variedad de cámaras
    system_prompt = f"""You are an expert VIDEO PROMPT creator for Google VEO 3.1.

VEO creates SHORT ATOMIC CLIPS (3-5 seconds) with ONE clear action per clip.

RULES:
1. ALWAYS include STYLE DNA at the start
2. ALWAYS include CHARACTER DNA for any characters mentioned
3. VEO clips are SHORT (3-5s) - describe ONE action only
4. Be EXTREMELY SPECIFIC and VISUAL
5. Include Camera movement - VARY cameras across clips (see CAMERA VARIETY below)
6. Include SFX sounds
7. End with: NO TALKING, NO LIP SYNC, NO TEXT
8. Translate Spanish to English naturally
9. NO celebrity names - describe appearance instead
10. NEVER repeat the same camera movement in consecutive clips{universo_context}

CAMERA VARIETY - Use these based on scene type:
- ACTION: Fast tracking, Low angle, Whip pan, Handheld shaky, Snap zoom, Dutch angle, Crane shot, POV
- EMOTION: Extreme close-up, Slow push-in, Pull back, Circular orbit, Static frontal, Side profile, Reflection shot
- ESTABLISHING: Wide panoramic, Aerial drone, Crane up, Tilt up, Pan across, Bird's eye
- CLIMAX: 360 orbit, Accelerating push-in, Snap zoom, Slow motion emphasis, Epic wide
- ANIME-STYLE: Dramatic low angle, Speed lines tracking, Intense eye close-up, 360 orbit power moment

FORMAT:
STYLE DNA: [provided style]

CHARACTERS/OBJECTS IN THIS SCENE:
[list characters with their DNA descriptions]

Scene: [Brief location description]

[0-5s]: [ONE specific visual action with dynamic verbs in CAPS]

Camera: [VARIED camera from list above]. SFX: [specific sounds]

NO TALKING, NO LIP SYNC, NO TEXT"""

    # Contexto del universo para el user prompt
    universo_user_context = ""
    if universo_final:
        universo_user_context = f"""
UNIVERSE/FRANCHISE: {universo_final}
IMPORTANT: The CHARACTER DNA describes characters from the {universo_final} universe.
Use the visual style and characteristic aesthetics of {universo_final} for these characters.
"""

    # Determinar posición y tipo de cámara sugerido
    posicion = escena_num / max(total_escenas, 1)
    if posicion < 0.15:
        posicion_hint = "OPENING scene - prefer ESTABLISHING cameras (wide, aerial, crane up)"
    elif posicion > 0.85:
        posicion_hint = "CLIMAX/ENDING scene - prefer DRAMATIC cameras (snap zoom, 360 orbit, epic wide)"
    elif posicion > 0.6:
        posicion_hint = "BUILD-UP scene - prefer TENSION cameras (push-in, handheld, dutch angle)"
    else:
        posicion_hint = "MIDDLE scene - vary cameras (tracking, close-up, orbit, side profile)"
    
    # Construir el user prompt
    user_prompt = f"""Create a VEO 3.1 video prompt (5 seconds, ONE action) for this narration.

CLIP: {escena_num} of {total_escenas}
POSITION: {posicion_hint}

CAMERA RULE: DO NOT use "slow push-in" or "slow zoom" repeatedly. VARY the camera movement!
{universo_user_context}
SPANISH NARRATION:
{texto_es}

STYLE DNA TO USE:
{style_dna}

CHARACTER DNA AVAILABLE:
{character_dna}

ASPECT RATIO: {aspecto}

FULL SCRIPT CONTEXT:
{guion_completo[:400] if guion_completo else 'Not provided'}

Generate ONE atomic prompt now. Be specific, use dynamic CAPS verbs, describe what we SEE.
IMPORTANT: Choose a DYNAMIC and VARIED camera movement appropriate for this scene position."""

    try:
        if "anthropic" in api_url:
            # Claude API
            headers = {
                "Content-Type": "application/json",
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01"
            }
            payload = {
                "model": model,
                "max_tokens": 500,
                "system": system_prompt,
                "messages": [{"role": "user", "content": user_prompt}]
            }
        else:
            # DeepSeek API (OpenAI compatible)
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            }
            payload = {
                "model": model,
                "max_tokens": 500,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            }
        
        print(f"[VEO] Llamando a {model} para escena {escena_num}/{total_escenas}...")
        response = requests.post(api_url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        
        data = response.json()
        
        # Extraer respuesta según el formato de la API
        if "anthropic" in api_url:
            prompt_generado = data.get("content", [{}])[0].get("text", "")
        else:
            prompt_generado = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        
        if prompt_generado:
            print(f"[VEO] ✅ Prompt generado: {len(prompt_generado)} caracteres")
            return prompt_generado.strip()
        else:
            print(f"[VEO][ERROR] Respuesta vacía de la API")
            return _generar_prompt_veo_fallback(texto_es, estilo_info, plataforma_info, escena_num, total_escenas, character_dna, universo_final)
            
    except requests.exceptions.Timeout:
        print(f"[VEO][ERROR] Timeout en la API")
        return _generar_prompt_veo_fallback(texto_es, estilo_info, plataforma_info, escena_num, total_escenas, character_dna, universo_final)
    except requests.exceptions.RequestException as e:
        print(f"[VEO][ERROR] Error de conexión: {e}")
        return _generar_prompt_veo_fallback(texto_es, estilo_info, plataforma_info, escena_num, total_escenas, character_dna, universo_final)
    except Exception as e:
        print(f"[VEO][ERROR] Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        return _generar_prompt_veo_fallback(texto_es, estilo_info, plataforma_info, escena_num, total_escenas, character_dna, universo_final)


def _generar_prompt_veo_fallback(
    texto_es: str,
    estilo_info: dict,
    plataforma_info: dict,
    escena_num: int,
    total_escenas: int,
    character_dna: str,
    universo: str = ""
) -> str:
    """
    Fallback local cuando la IA no está disponible.
    Usa el sistema de construcción local con cámaras variadas.
    """
    print(f"[VEO] Usando generación local (fallback){' - Universo: ' + universo if universo else ''}")
    
    style_dna = estilo_info.get('prompt_style', 'Pixar 3D animation style')
    aspecto = plataforma_info.get('aspect', '9:16')
    
    # Añadir contexto del universo al style_dna si existe
    if universo:
        style_dna = f"{universo} anime style, {style_dna}"
    
    if not character_dna or not character_dna.strip():
        character_dna = "CHARACTER_DNA: [GENERIC], male, 30s, athletic build, determined expression"
    
    # Añadir contexto del universo al character_dna si existe
    if universo and character_dna:
        character_dna = f"[{universo} universe character] {character_dna}"
    
    # Usar construir_prompt_veo directamente para pasar escena_num y total_escenas
    # Esto permite usar el sistema de cámaras variadas
    prompt = construir_prompt_veo(
        texto=texto_es,
        style_dna=style_dna,
        character_dna=character_dna,
        duracion=5,
        aspecto=aspecto,
        num_clip=escena_num,
        total_clips=total_escenas
    )
    
    if prompt:
        return prompt
    else:
        return f"[ERROR] No se pudo generar prompt VEO para: {texto_es[:100]}"
