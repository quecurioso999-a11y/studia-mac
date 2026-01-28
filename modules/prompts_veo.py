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


def generar_movimiento_camara_veo(texto: str, emocion: str) -> str:
    """Genera movimiento de cámara SIMPLE para VEO (solo 1 movimiento)."""
    texto_lower = texto.lower()
    
    # VEO prefiere movimientos simples
    if "explo" in texto_lower or "rápid" in texto_lower or "veloz" in texto_lower:
        return "Fast tracking shot following action"
    elif "cara" in texto_lower or "ojo" in texto_lower or "rostro" in texto_lower:
        return "Slow push-in to close-up"
    elif "corr" in texto_lower or "persig" in texto_lower:
        return "Handheld tracking following character"
    elif "ciudad" in texto_lower or "edificio" in texto_lower:
        return "Smooth aerial establishing shot"
    else:
        # Según emoción
        if emocion in ["terror", "miedo", "pánico"]:
            return "Shaky handheld cam emphasizing urgency"
        elif emocion in ["tristeza", "soledad"]:
            return "Slow dolly-in emphasizing isolation"
        else:
            return "Smooth cinematic tracking shot"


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
    num_clip: int
) -> str:
    """
    Construye un prompt VEO con formato estructurado (igual que SORA).
    v4.0 - Traducción literal + descripciones específicas.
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
    
    # Camera y SFX
    camera = generar_movimiento_camara_veo(texto, emocion)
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
    for i, clip in enumerate(todos_clips, 1):
        prompt = construir_prompt_veo(
            texto=clip["texto"],
            style_dna=style_dna,
            character_dna=character_dna,
            duracion=clip["duracion"],
            aspecto=aspecto,
            num_clip=i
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
    ip_detectada: dict = None
) -> str:
    """
    Wrapper para generar UN SOLO prompt VEO desde prompts_video.py
    
    VEO genera clips atómicos de 3-5 segundos con 1 acción por clip.
    Esta función adapta la interfaz de prompts_video.py al generador VEO.
    
    Args:
        texto_es: Texto de esta escena/clip (ya atomizado)
        estilo_info: Dict con 'prompt_style' y otros datos de estilo
        plataforma_info: Dict con 'aspect' y otros datos de plataforma
        escena_num: Número de escena actual
        total_escenas: Total de escenas
        guion_completo: Guion completo para contexto
        character_dna: CHARACTER DNA string
        ip_detectada: IP detectada (Dragon Ball, Naruto, etc.)
    
    Returns:
        String con el prompt VEO completo
    """
    # Extraer style DNA del estilo_info
    style_dna = estilo_info.get('prompt_style', 'Pixar 3D animation style')
    
    # Si no hay character_dna, crear uno genérico
    if not character_dna or not character_dna.strip():
        character_dna = "CHARACTER_DNA: [GENERIC], male, 30s, caucasian, athletic build, short brown hair, blue eyes, determined expression, dark jacket, no accessories"
    
    # Extraer aspecto de plataforma_info
    aspecto = plataforma_info.get('aspect', '9:16')
    
    # Para VEO, generar UN SOLO clip atómico con texto_es
    # (prompts_video.py ya dividió en acciones atómicas)
    resultado = generar_prompts_veo(
        guion=texto_es,  # Ya es atómico
        style_dna=style_dna,
        character_dna=character_dna,
        num_clips_deseados=1,  # Solo 1 clip atómico
        duracion_clip=4,  # 4s típico de VEO
        aspecto=aspecto
    )
    
    # Devolver el prompt generado
    if resultado and len(resultado) > 0:
        return resultado[0]["prompt"]
    else:
        return f"[ERROR] No se pudo generar prompt VEO para: {texto_es[:100]}"
