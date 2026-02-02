#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Generador de Prompts Simplificado
v7.0 - Enero 2025

FLUJO SIMPLIFICADO:
1. ¿Video o Imagen?
2. Plataforma (YouTube, TikTok, Instagram)
3. Pega guion + análisis automático
4. Elige cantidad de clips según duración
5. Estilo visual (presets rápidos)
6. Genera + gestión de fallos
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import tkinter as tk
import json
import os
import re
import threading
import logging
from datetime import datetime
from pathlib import Path
import requests
from typing import Optional, Dict, List, Any, Callable

# Logger para este módulo
logger = logging.getLogger(__name__)

# Importar sistema compartido
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from shared.config import config, get_claude_key, get_deepseek_key
    from shared.data import shared_data, set_current_prompts
    from shared.theme import THEME
    STANDALONE = False
except ImportError:
    STANDALONE = True

# Notificaciones Telegram
try:
    from shared.telegram_bot import telegram_notify, telegram_error
except ImportError:
    def telegram_notify(*args, **kwargs): pass
    def telegram_error(*args, **kwargs): pass

# Cola de tareas global
try:
    from shared.task_queue import TaskQueue, task_add, task_update, task_complete, task_fail
    TASK_QUEUE_AVAILABLE = True
except ImportError:
    TASK_QUEUE_AVAILABLE = False
    def task_add(*args, **kwargs): return None
    def task_update(*args, **kwargs): pass
    def task_complete(*args, **kwargs): pass
    def task_fail(*args, **kwargs): pass

# Importar datos completos del módulo original
try:
    from modules.prompts import (
        POVS_CINEMATOGRAFICOS,
        ILUMINACION_NARRATIVA,
        VEO_CAMERA_MOVEMENTS,
        IP_DETECTION,
        SYSTEM_PROMPT_ANALISIS,
        SYSTEM_PROMPT_JSON,
        COMPOSICION,
        validar_nombres_censurados,
        limpiar_nombres_censurados
    )
    DATOS_COMPLETOS = True
except ImportError:
    try:
        from prompts import (
            POVS_CINEMATOGRAFICOS,
            ILUMINACION_NARRATIVA,
            VEO_CAMERA_MOVEMENTS,
            IP_DETECTION,
            SYSTEM_PROMPT_ANALISIS,
            SYSTEM_PROMPT_JSON,
            COMPOSICION,
            validar_nombres_censurados,
            limpiar_nombres_censurados
        )
        DATOS_COMPLETOS = True
    except ImportError:
        DATOS_COMPLETOS = False
        # Datos mínimos si no se puede importar
        POVS_CINEMATOGRAFICOS = {}
        ILUMINACION_NARRATIVA = {}
        VEO_CAMERA_MOVEMENTS = {}
        IP_DETECTION = {}
        COMPOSICION = {}
        SYSTEM_PROMPT_ANALISIS = "Analiza el guion y extrae personajes y escenarios."
        SYSTEM_PROMPT_JSON = "Genera prompts visuales en inglés."

        def validar_nombres_censurados(t): return []
        def limpiar_nombres_censurados(t): return t

# ============================================================================
# CONFIGURACIÓN VISUAL
# ============================================================================

COLORS = {
    "bg_dark": "#0a0a0f",
    "bg_medium": "#0f0f1a",
    "bg_light": "#1a1a2e",
    "bg_card": "#12121f",
    "bg_input": "#16213e",
    "bg_hover": "#252538",
    "primary": "#6366f1",
    "primary_hover": "#818cf8",
    "secondary": "#8b5cf6",
    "cyan": "#00d4ff",
    "green": "#22c55e",
    "yellow": "#f59e0b",
    "orange": "#f97316",
    "red": "#ef4444",
    "pink": "#ec4899",
    "text": "#f8fafc",
    "text_secondary": "#94a3b8",
    "text_muted": "#64748b",
    "border": "#2d2d3d",
}

FONTS = {
    "title": ("Segoe UI", 24, "bold"),
    "subtitle": ("Segoe UI", 16, "bold"),
    "heading": ("Segoe UI", 14, "bold"),
    "body": ("Segoe UI", 12),
    "body_bold": ("Segoe UI", 12, "bold"),
    "small": ("Segoe UI", 11),
    "tiny": ("Segoe UI", 10),
    "mono": ("Consolas", 11),
}

# ============================================================================
# CONFIGURACIÓN DE PLATAFORMAS
# ============================================================================

PLATAFORMAS = {
    "youtube": {
        "nombre": "YouTube",
        "icono": "📺",
        "aspect": "16:9",
        "descripcion": "Videos horizontales",
        "duracion_tipica": "60-600s",
    },
    "tiktok": {
        "nombre": "TikTok/Shorts",
        "icono": "📱",
        "aspect": "9:16",
        "descripcion": "Videos verticales cortos",
        "duracion_tipica": "15-60s",
    },
    "instagram": {
        "nombre": "Instagram",
        "icono": "📷",
        "aspect": "1:1",
        "descripcion": "Videos cuadrados",
        "duracion_tipica": "15-60s",
    },
}

# ============================================================================
# BIBLIOTECA COMPLETA DE ESTILOS
# ============================================================================

ESTILOS_ANIME = {
    "shinkai": "Makoto Shinkai style, photorealistic backgrounds, detailed clouds and sky, soft lighting, emotional atmosphere, Your Name aesthetic",
    "ghibli": "Studio Ghibli style, hand-painted backgrounds, warm colors, whimsical atmosphere, Miyazaki aesthetic, soft edges",
    "trigger": "Studio Trigger style, dynamic poses, exaggerated expressions, bold colors, action lines, Kill la Kill energy",
    "ufotable": "Ufotable style, fluid animation quality, dramatic lighting, detailed effects, Demon Slayer aesthetic",
    "kyoani": "Kyoto Animation style, beautiful character designs, soft lighting, emotional expressions, detailed backgrounds",
    "mappa": "MAPPA style, dynamic action, detailed character designs, modern anime aesthetic, Attack on Titan quality",
    "shonen": "classic shonen anime style, dynamic action poses, speed lines, determined expressions, battle ready",
    "seinen": "seinen anime style, mature themes, realistic proportions, detailed art, psychological depth",
    "retro90s": "90s anime aesthetic, cel shading, VHS quality, nostalgic color palette, Evangelion era",
    "chibi": "chibi anime style, cute proportions, big eyes, small body, kawaii aesthetic"
}

ESTILOS_CUENTOS = {
    "watercolor": "children's book watercolor illustration, soft edges, gentle colors, storybook aesthetic, hand-painted feel",
    "disney_classic": "classic Disney animation style, expressive characters, magical atmosphere, fairytale aesthetic",
    "pixar_3d": "Pixar 3D animation style, subsurface scattering, expressive eyes, detailed textures, emotional lighting",
    "cartoon_simple": "simple cartoon style, bold outlines, flat colors, friendly characters, educational aesthetic",
    "fairytale": "fairytale illustration style, magical lighting, enchanted forest aesthetic, whimsical details",
    "popup_book": "pop-up book style, layered paper aesthetic, dimensional storytelling, craft aesthetic",
    "crayon": "crayon drawing style, childlike charm, textured strokes, primary colors, innocent aesthetic",
    "pastel_soft": "soft pastel illustration, gentle gradients, dreamy atmosphere, nursery aesthetic"
}

ESTILOS_ANIMACION = {
    "3d_cinematic": "Stylized 3D CGI animation, semi-realistic character proportions with artistic stylization, mature sophisticated character designs, dramatic cinematic lighting with volumetric god rays, rich color palette with deep shadows, detailed skin with subtle subsurface scattering, expressive eyes with realistic reflections, fluid natural motion, atmospheric depth of field, film-quality rendering, professional studio animation aesthetic",
    "dreamworks": "DreamWorks animation style, expressive characters, cinematic lighting, detailed environments",
    "cartoon_network": "Cartoon Network style, bold shapes, vibrant colors, expressive animation",
    "nickelodeon": "Nickelodeon cartoon style, quirky characters, bright colors, comedic expressions",
    "looney_tunes": "Looney Tunes classic style, exaggerated expressions, slapstick poses, vintage cartoon",
    "modern_2d": "modern 2D animation, clean lines, dynamic poses, vibrant palette, streaming quality",
    "rubber_hose": "1930s rubber hose animation style, bouncy limbs, pie-cut eyes, vintage cartoon",
    "flash_animation": "Flash animation style, vector graphics, smooth movements, clean shapes, web cartoon aesthetic"
}

ESTILOS_REALISMO = {
    "photorealistic": "photorealistic, ultra detailed, 8K resolution, realistic lighting, photograph quality",
    "cinematic": "cinematic still, film grain, anamorphic lens, movie scene, dramatic lighting, 35mm film",
    "portrait_photo": "professional portrait photography, studio lighting, shallow depth of field, 85mm lens, f/1.8",
    "documentary": "documentary photography style, natural lighting, candid moment, authentic atmosphere",
    "fashion": "high fashion photography, editorial style, dramatic pose, professional lighting, vogue aesthetic",
    "product": "product photography, clean white background, studio lighting, commercial quality, sharp details"
}

ESTILOS_ARTE_DIGITAL = {
    "concept_art": "concept art style, digital painting, detailed environment, epic scale, professional illustration",
    "fantasy_art": "fantasy digital art, magical atmosphere, ethereal lighting, detailed characters, epic composition",
    "sci_fi": "science fiction art, futuristic design, neon lights, cyberpunk elements, technological aesthetic",
    "horror_art": "dark fantasy art, ominous atmosphere, dramatic shadows, gothic elements, unsettling mood",
    "game_art": "video game concept art, stylized characters, vibrant colors, action-oriented composition",
    "book_cover": "book cover illustration, dramatic composition, professional quality, eye-catching design"
}

ESTILOS_ARTISTICOS = {
    "oil_painting": "oil painting style, visible brushstrokes, rich colors, classical technique, museum quality",
    "impressionist": "impressionist painting style, soft brushstrokes, light and color focus, Monet-inspired",
    "art_nouveau": "Art Nouveau style, organic flowing lines, decorative patterns, elegant curves, Mucha-inspired",
    "art_deco": "Art Deco style, geometric patterns, bold colors, luxurious aesthetic, 1920s glamour",
    "pop_art": "pop art style, bold colors, Ben-Day dots, Andy Warhol inspired, graphic design elements",
    "ukiyo_e": "ukiyo-e Japanese woodblock print style, flat colors, bold outlines, traditional Japanese art",
    "comic_book": "comic book art style, bold ink lines, halftone shading, dynamic panels, superhero aesthetic"
}

ESTILOS_SOCIAL = {
    "instagram": "Instagram aesthetic, vibrant colors, lifestyle photography style, aspirational, trendy",
    "tiktok_viral": "TikTok viral style, eye-catching, bold text-friendly composition, dynamic, attention-grabbing",
    "youtube_thumb": "YouTube thumbnail style, expressive faces, bold colors, high contrast, clickable aesthetic",
    "meme_format": "meme format, impact font ready, reaction image style, viral potential, shareable",
    "vaporwave": "vaporwave aesthetic, pink and blue gradient, retro 80s, glitch effects, nostalgic",
    "dark_academia": "dark academia aesthetic, vintage books, warm lighting, scholarly atmosphere, moody"
}

ESTILOS_JUEGOS = {
    "fortnite": "Fortnite game style, cel-shaded 3D, vibrant saturated colors, battle royale aesthetic",
    "minecraft": "Minecraft style, voxel art, blocky 3D, pixel textures, cubic world",
    "gta": "GTA V style, realistic 3D, urban crime aesthetic, Los Santos vibe",
    "valorant": "Valorant style, stylized tactical shooter, cel-shaded characters",
    "league": "League of Legends splash art style, detailed fantasy characters, magical effects",
    "genshin": "Genshin Impact style, anime-inspired open world, elemental magic effects",
    "pokemon": "Pokemon style, creature design, vibrant anime colors, battle-ready poses",
    "sonic": "Sonic the Hedgehog style, fast motion blur, blue energy trails",
    "mario": "Super Mario style, Nintendo aesthetic, bright primary colors"
}

# Categorías organizadas
CATEGORIAS_ESTILOS = {
    "anime": {"nombre": "Anime", "icono": "🎌", "estilos": ESTILOS_ANIME},
    "cuentos": {"nombre": "Cuentos/Infantil", "icono": "📚", "estilos": ESTILOS_CUENTOS},
    "animacion": {"nombre": "Animación", "icono": "🎬", "estilos": ESTILOS_ANIMACION},
    "realismo": {"nombre": "Realismo", "icono": "📸", "estilos": ESTILOS_REALISMO},
    "arte_digital": {"nombre": "Arte Digital", "icono": "🎨", "estilos": ESTILOS_ARTE_DIGITAL},
    "artistico": {"nombre": "Artístico", "icono": "🖼️", "estilos": ESTILOS_ARTISTICOS},
    "social": {"nombre": "Redes Sociales", "icono": "📱", "estilos": ESTILOS_SOCIAL},
    "juegos": {"nombre": "Videojuegos", "icono": "🎮", "estilos": ESTILOS_JUEGOS},
}

# Nombres censurados por VEO 3
VEO_CENSORED_NAMES = [
    "elon musk", "mark zuckerberg", "jeff bezos", "bill gates", "steve jobs",
    "donald trump", "joe biden", "barack obama", "vladimir putin", "xi jinping",
    "taylor swift", "beyonce", "kim kardashian", "kanye west",
    "cristiano ronaldo", "lionel messi", "lebron james",
    "tom hanks", "leonardo dicaprio", "brad pitt", "johnny depp", "will smith",
    "dwayne johnson", "the rock", "keanu reeves", "sylvester stallone", "stallone",
    "arnold schwarzenegger", "schwarzenegger", "tom cruise",
    "rocky balboa", "rambo", "terminator", "iron man", "tony stark",
]

# ============================================================================
# CONTEXTO DE UNIVERSOS/IPs - Información detallada para análisis
# ============================================================================

IP_UNIVERSE_CONTEXT = {
    "naruto": """UNIVERSO: Naruto (Masashi Kishimoto)
CONTEXTO: Mundo ninja con aldeas ocultas, chakra como energía vital, jutsus (técnicas ninja).

PERSONAJES PRINCIPALES Y SUS CARACTERÍSTICAS VISUALES:
- Naruto Uzumaki: Cabello rubio puntiagudo, ojos azules, marcas de bigotes en mejillas (3 líneas a cada lado), jinchuriki del Kyubi (Zorro de Nueve Colas). Hijo de Minato Namikaze (4º Hokage, cabello rubio) y Kushina Uzumaki (cabello rojo largo). Suele vestir naranja.
- Sasuke Uchiha: Cabello negro azulado, ojos negros (Sharingan cuando se activa - rojo con tomoes), piel pálida, expresión seria. Clan Uchiha.
- Sakura Haruno: Cabello rosa, ojos verdes, frente amplia. Ninja médico.
- Kakashi Hatake: Cabello gris/plateado puntiagudo, máscara cubriendo boca y nariz, banda ninja cubriendo ojo izquierdo (Sharingan oculto).
- Iruka Umino: Cabello marrón en cola de caballo, cicatriz horizontal en nariz, expresión amable.
- Hokage: Líder de Konoha, usa sombrero triangular rojo/blanco con kanji de "fuego".

LUGARES CARACTERÍSTICOS:
- Konoha (Aldea Oculta de la Hoja): Arquitectura japonesa tradicional, montaña con rostros de Hokages tallados, bosques densos.
- Academia Ninja: Edificio escolar japonés, patio con columpios.
- Campo de entrenamiento: Bosques con postes de madera para práctica.

ESTILO VISUAL: Anime japonés, líneas definidas, ojos expresivos grandes.""",

    "dragon_ball": """UNIVERSO: Dragon Ball (Akira Toriyama)
CONTEXTO: Mundo de artes marciales, transformaciones de poder, esferas del dragón que conceden deseos.

PERSONAJES PRINCIPALES Y SUS CARACTERÍSTICAS VISUALES:
- Goku: Cabello negro puntiagudo (dorado en Super Saiyan), gi naranja con kanji, cola de mono (de niño), expresión inocente/determinada. Saiyan criado en la Tierra.
- Vegeta: Cabello negro en punta hacia arriba (forma de flama), ceño fruncido permanente, armadura Saiyan azul, estatura baja pero musculoso. Príncipe Saiyan, orgulloso.
- Bulma: Cabello azul/turquesa, científica genio, ropa moderna.
- Piccolo: Piel verde, antenas en la cabeza, orejas puntiagudas, capa blanca con turbante, expresión seria. Namekiano.
- Gohan: Hijo de Goku, cabello negro, mezcla de rasgos de Goku y humano.
- Krilin: Calvo, sin nariz visible, 6 puntos en la frente (marcas de monje), baja estatura.

TRANSFORMACIONES:
- Super Saiyan: Cabello dorado erizado, aura dorada, ojos verdes/azules.
- Super Saiyan Blue: Cabello y aura azul brillante.

ESTILO VISUAL: Líneas gruesas, músculos definidos, efectos de ki/energía brillantes.""",

    "one_piece": """UNIVERSO: One Piece (Eiichiro Oda)
CONTEXTO: Era de los piratas, búsqueda del tesoro One Piece, frutas del diablo que dan poderes.

PERSONAJES PRINCIPALES Y SUS CARACTERÍSTICAS VISUALES:
- Monkey D. Luffy: Sombrero de paja (marca distintiva), cabello negro desordenado, cicatriz bajo ojo izquierdo, chaleco rojo abierto, pantalones cortos azules. Cuerpo de goma por Fruta Gomu Gomu.
- Roronoa Zoro: Cabello verde corto, 3 espadas (una en boca al pelear), cicatriz en ojo izquierdo (cerrado), haramaki verde.
- Nami: Cabello naranja largo, tatuaje de mandarina/molino en hombro, navegante.
- Sanji: Cabello rubio cubriendo ojo izquierdo, cejas rizadas, traje negro, cigarrillo, cocinero.
- Chopper: Reno pequeño con nariz azul, sombrero rosa con X, puede transformarse.
- Robin: Cabello negro largo, expresión serena, puede crear brazos/cuerpos múltiples.

ELEMENTOS VISUALES:
- Jolly Roger: Bandera pirata con calavera y huesos.
- Grand Line: Mar peligroso con islas extrañas.
- Barcos piratas: Thousand Sunny (cabeza de león/sol).

ESTILO VISUAL: Proporciones exageradas, expresiones muy dramáticas, efectos de poderes coloridos.""",

    "pokemon": """UNIVERSO: Pokémon (Nintendo/Game Freak)
CONTEXTO: Mundo donde humanos conviven con criaturas llamadas Pokémon, entrenadores los capturan y entrenan.

PERSONAJES Y POKÉMON PRINCIPALES:
- Ash/Satoshi: Gorra roja/blanca, cabello negro puntiagudo, marcas en mejillas, chaqueta azul, guantes sin dedos. Eterno niño de 10 años.
- Pikachu: Ratón amarillo eléctrico, mejillas rojas (bolsas eléctricas), orejas puntiagudas con puntas negras, cola en forma de rayo.
- Misty/Kasumi: Cabello naranja en cola lateral, ropa deportiva.
- Brock/Takeshi: Ojos siempre cerrados (rasgados), piel morena, pelo puntiagudo marrón.

ELEMENTOS VISUALES:
- Pokébolas: Esferas rojo/blanco para capturar Pokémon.
- Centros Pokémon: Edificios con techo rojo, logo de Pokébola.
- Gimnasios: Edificios especializados por tipo de Pokémon.

ESTILO VISUAL: Colores brillantes y saturados, diseños simples y redondeados, expresiones amigables.""",

    "minecraft": """UNIVERSO: Minecraft (Mojang)
CONTEXTO: Mundo de bloques cúbicos, supervivencia, construcción, criaturas hostiles de noche.

ELEMENTOS VISUALES:
- Steve: Personaje humano pixelado, piel morena, camisa azul claro, pantalones azules.
- Creeper: Criatura verde pixelada, cara triste (frown), explota.
- Enderman: Alto, negro, ojos morados brillantes, teleportación.
- Bloques: Todo es cúbico - tierra marrón, piedra gris, madera, hierba verde.

ESTILO VISUAL: Todo en bloques/voxels, texturas pixeladas 16x16, sin curvas.""",

    "fortnite": """UNIVERSO: Fortnite (Epic Games)
CONTEXTO: Battle Royale, 100 jugadores, construcción rápida, skins coloridos.

ESTILO VISUAL: Cel-shaded 3D, colores vibrantes saturados, personajes estilizados con proporciones cartoon, efectos brillantes."""
}

# ============================================================================
# SISTEMA SORA 2 - PALETAS Y CONFIGURACION OBLIGATORIA
# ============================================================================

# Paletas de colores por estilo - OBLIGATORIO en cada prompt SORA
SORA_PALETAS = {
    "shinkai": "brilliant azure, golden sunset orange, soft pink, deep twilight purple, warm amber",
    "ghibli": "forest green, warm cream, soft sky blue, earth brown, gentle gold",
    "mappa": "dark indigo, blood crimson, electric blue, stark white, shadow black",
    "shonen": "vibrant orange, electric blue, bold red, bright yellow, pure white",
    "seinen": "muted gray, deep burgundy, forest green, midnight blue, ash white",
    "ufotable": "deep purple, flame orange, night black, neon cyan, crimson red",
    "trigger": "hot pink, electric yellow, bold red, neon green, deep black",
    "kyoani": "soft pink, sky blue, warm cream, gentle purple, light gold",
    "retro90s": "faded teal, warm orange, muted purple, cream white, dusty rose",
    "pixar_3d": "warm orange, sky blue, grass green, sunny yellow, soft shadow",
    "disney_classic": "royal blue, warm gold, rose red, forest green, cream white",
    "watercolor": "soft pastels, muted blues, gentle greens, warm pinks, cream",
    "cinematic": "deep black, warm amber, cool blue, silver highlight, blood red",
    "default": "deep navy, crimson red, silver metallic, warm amber, soft white"
}

# Transiciones cinematograficas para multiples cortes
SORA_TRANSICIONES = [
    "CUTS TO",
    "DISSOLVE TO",
    "SMASH CUT TO",
    "MATCH CUT TO",
    "then camera REVEALS",
    "camera PUSHES IN to",
    "camera PULLS BACK revealing",
]

# Separadores que indican multiples conceptos en el guion
SORA_SEPARADORES_CONCEPTOS = [
    ", mientras ", ", luego ", ", entonces ", ", después ", ", y luego ",
    ". Mientras ", ". Luego ", ". Entonces ", ". Después ",
    " - ", " -- ", "; ",
    ", while ", ", then ", ", after ", ", and then ",
    ". While ", ". Then ", ". After ",
]

# ============================================================================
# SYSTEM PROMPTS PARA IA
# ============================================================================

SYSTEM_PROMPT_ANALISIS = """Eres un experto en análisis de guiones para contenido visual.
Tu trabajo es analizar guiones y extraer información clave para generar videos.
Responde siempre en formato estructurado."""

SYSTEM_PROMPT_PROMPTS = """Eres un experto en crear prompts para generación de video con IA (VEO 3, Sora).
Creas prompts visuales, descriptivos y cinematográficos en inglés.
Cada prompt debe ser una escena completa y autosuficiente.
NO uses nombres de personas famosas reales.
Incluye: acción, ambiente, iluminación, estilo de cámara."""

# SYSTEM PROMPT SORA 2 - v4.0 SISTEMA LEGO (ENSAMBLAJE MODULAR)
SYSTEM_PROMPT_SORA2 = """You are a LEGO ASSEMBLER for SORA 2 video prompts.

Your job: Assemble video prompts from PRE-DEFINED PIECES. DO NOT create new pieces.

═══════════════════════════════════════════════════════════════

🟥 FIXED PIECES (MANDATORY - EVERY CLIP):

1. COMPLETE STYLE DNA (copy EXACTLY as provided, including color palette)
2. Scene description
3. Timing breakdown: [0-3s], [3-7s], [7-10s]
4. Camera movement
5. SFX sounds
6. Closing: "NO TALKING, NO LIP SYNC, NO TEXT"

═══════════════════════════════════════════════════════════════

🟦 MODULAR PIECES (USE ONLY IF MENTIONED):

CHARACTER DNA list → characters, objects, sensory elements
LOCATION DNA list → places, settings

SELECTION RULES:
1. READ the Spanish narration carefully
2. TRANSLATE key nouns to English:
   - "Marta" → Marta
   - "reloj" → watch, clock, Reloj
   - "desván" → attic, Desvan
   - "habitación" → room, bedroom, Habitacion
3. SEARCH the provided CHARACTER/LOCATION lists for matching names
4. IF FOUND → COPY the COMPLETE description EXACTLY
5. IF NOT FOUND → DO NOT INVENT - mark as "[ELEMENT NOT IN DNA]"

═══════════════════════════════════════════════════════════════

❌ STRICT PROHIBITIONS:

- DO NOT invent elements not in the DNA lists
- DO NOT use generic descriptions (e.g., "antique watch") when specific DNA exists
- DO NOT omit the color palette from STYLE
- DO NOT create new objects, characters, or locations
- DO NOT interpret isolated Spanish words as new objects

═══════════════════════════════════════════════════════════════

ASSEMBLY EXAMPLE:

Narration: "En el desván, Marta encontró un reloj"

Step 1 - Translate: attic=desván, Marta=Marta, watch=reloj
Step 2 - Search DNA lists:
  ✓ Found: Marta (with full description)
  ✓ Found: Reloj_de_Bolsillo (with full description)  
  ✓ Found: Desvan_Antiguo (with full description)
Step 3 - Assemble:
  🟥 STYLE DNA (complete with palette)
  🟦 Marta (copy full description)
  🟦 Reloj_de_Bolsillo (copy full description)
  🟩 Desvan_Antiguo (copy full description)
  🟥 Timing [0-3s], [3-7s], [7-10s]
  🟥 Camera + SFX + closing

Result: Consistent, modular prompt using ONLY pre-defined pieces.

FORMAT:
[Style from DNA] with dynamic animation.
NO MUSIC, NO VOICE, ONLY SFX

STYLE DNA:
[copy from user]

CHARACTERS/OBJECTS IN THIS SCENE:
[list only those mentioned in narration, with EXACT DNA]

Scene: [Brief description of location and atmosphere]

[0-2s]: 💥 EXPLOSIVE HOOK - Extreme visual impact, something BURSTS/CRASHES/EXPLODES into frame, particles/debris FLYING, dramatic lighting shift
[2-4s]: 🔥 ESCALATE - Camera WHIPS to new angle, secondary elements ERUPT, motion blur, speed lines effect, intensity DOUBLES
[4-6s]: ⚡ CLIMAX - Maximum chaos, multiple elements moving simultaneously, EXTREME close-up on key moment, time feels slowed
[6-8s]: 💫 IMPACT - Consequence VISIBLE, shockwave/ripple effect, emotional reaction FILLS frame, dust/particles settling
[8-10s]: 🎯 RESOLVE - Powerful final image, dramatic pose/composition, lighting SHIFTS for emphasis, setup next scene

Camera: AGGRESSIVE movement (CRASH zoom / WHIP pan / DOLLY explosion / CRANE sweep)
SFX: [0-2s] IMPACT sound [2-4s] WHOOSH/movement [4-6s] CLIMAX sound [6-8s] ECHO/reverb [8-10s] TENSION sound

VISUAL EFFECTS TO INCLUDE:
- Particles (dust, debris, sparks, papers, coins, leaves)
- Light rays, lens flares, dramatic shadows
- Motion blur on fast movements
- Fabric/hair WHIPPING in motion
- Environmental reactions (objects RATTLING, liquids SPLASHING)

NO TALKING, NO LIP SYNC, NO TEXT

CHARACTER CONSISTENCY RULES:
- Use EXACT description from CHARACTER DNA (don't paraphrase)
- Same clothing/appearance in every clip where character appears
- Only actions/positions change, never appearance
- If narration has quoted dialogue, show character's lips moving/expression NOT the text

🚫 NO REAL NAMES - CRITICAL FOR SORA:
- NEVER use names of real/historical people in prompts
- Seward → "The Secretary of State" or "The American Statesman"
- Lincoln → "The President" or "The Tall Bearded Leader"
- Napoleon → "The French Emperor" or "The Military Commander"
- Replace ALL proper names with role/description
- In CHARACTERS section: "The Secretary: Middle-aged statesman, 50s..." NOT "Seward: ..."
- This prevents SORA watermarks and content flags"""

# ============================================================================
# CLASE PRINCIPAL
# ============================================================================

class PromptsVideoGenerator:
    """Generador de prompts simplificado para videos."""

    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame or root

        # Variables de estado
        self.tipo_contenido = tk.StringVar(value="video")  # video o imagen
        self.provider = tk.StringVar(value="veo3")  # veo3 o sora2
        self.plataforma = tk.StringVar(value="youtube")
        self.estilo = tk.StringVar(value=ESTILOS_ANIME["shinkai"])  # Prompt completo
        self.num_clips = tk.IntVar(value=6)
        self.duracion_estimada = tk.IntVar(value=30)

        # Datos
        self.guion_text = ""
        self.analisis_data = {}
        self.escenas_generadas = []
        self.escenas_fallidas = []

        # Paso actual (1-6)
        self.paso_actual = tk.IntVar(value=1)

        if not embedded:
            ctk.set_appearance_mode("dark")
            self.root.title("STUD.I.A - Generador de Prompts")
            self.root.geometry("1000x700")
            self.root.configure(fg_color=COLORS["bg_dark"])

        self._crear_interfaz()

    def _crear_interfaz(self):
        """Crea la interfaz principal."""
        container = self.parent_frame if self.embedded else self.root

        # Frame principal con scroll
        self.main_frame = ctk.CTkScrollableFrame(
            container,
            fg_color=COLORS["bg_dark"]
        )
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Header con progreso
        self._crear_header()

        # Contenedor de pasos
        self.steps_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.steps_container.pack(fill="both", expand=True, pady=10)

        # Crear todos los pasos
        self._crear_paso_1()  # Tipo contenido
        self._crear_paso_2()  # Plataforma
        self._crear_paso_3()  # Guion
        self._crear_paso_4()  # Cantidad clips
        self._crear_paso_5()  # Estilo
        self._crear_paso_6()  # Resultados

        # Mostrar paso 1
        self._mostrar_paso(1)

    def _crear_header(self):
        """Crea el header con indicador de progreso."""
        header = ctk.CTkFrame(self.main_frame, fg_color=COLORS["bg_medium"], corner_radius=15)
        header.pack(fill="x", pady=(0, 15))

        header_inner = ctk.CTkFrame(header, fg_color="transparent")
        header_inner.pack(padx=20, pady=15)

        # Título
        ctk.CTkLabel(
            header_inner,
            text="🎬 GENERADOR DE PROMPTS",
            font=FONTS["title"],
            text_color=COLORS["cyan"]
        ).pack()

        # Indicador de pasos
        steps_frame = ctk.CTkFrame(header_inner, fg_color="transparent")
        steps_frame.pack(pady=(15, 0))

        pasos = [
            ("1", "Tipo"),
            ("2", "Plataforma"),
            ("3", "Guion"),
            ("4", "Clips"),
            ("5", "Estilo"),
            ("6", "Resultado"),
        ]

        self.step_indicators = []
        for i, (num, nombre) in enumerate(pasos):
            step_frame = ctk.CTkFrame(steps_frame, fg_color="transparent")
            step_frame.pack(side="left", padx=5)

            # Círculo con número
            circle = ctk.CTkLabel(
                step_frame,
                text=num,
                font=FONTS["body_bold"],
                width=30,
                height=30,
                fg_color=COLORS["border"],
                corner_radius=15,
                text_color=COLORS["text_muted"]
            )
            circle.pack()

            # Nombre del paso
            label = ctk.CTkLabel(
                step_frame,
                text=nombre,
                font=FONTS["tiny"],
                text_color=COLORS["text_muted"]
            )
            label.pack()

            self.step_indicators.append((circle, label))

            # Línea conectora (excepto el último)
            if i < len(pasos) - 1:
                ctk.CTkLabel(
                    steps_frame,
                    text="───",
                    font=FONTS["small"],
                    text_color=COLORS["border"]
                ).pack(side="left", padx=2)

    def _actualizar_indicadores(self, paso_activo):
        """Actualiza los indicadores de pasos."""
        for i, (circle, label) in enumerate(self.step_indicators):
            paso_num = i + 1
            if paso_num < paso_activo:
                # Completado
                circle.configure(fg_color=COLORS["green"], text_color=COLORS["bg_dark"])
                label.configure(text_color=COLORS["green"])
            elif paso_num == paso_activo:
                # Activo
                circle.configure(fg_color=COLORS["cyan"], text_color=COLORS["bg_dark"])
                label.configure(text_color=COLORS["cyan"])
            else:
                # Pendiente
                circle.configure(fg_color=COLORS["border"], text_color=COLORS["text_muted"])
                label.configure(text_color=COLORS["text_muted"])

    def _mostrar_paso(self, paso):
        """Muestra un paso específico."""
        self.paso_actual.set(paso)
        self._actualizar_indicadores(paso)

        # Ocultar todos los pasos
        for widget in self.steps_container.winfo_children():
            widget.pack_forget()

        # Mostrar el paso actual
        paso_frames = {
            1: self.paso1_frame,
            2: self.paso2_frame,
            3: self.paso3_frame,
            4: self.paso4_frame,
            5: self.paso5_frame,
            6: self.paso6_frame,
        }

        if paso in paso_frames:
            paso_frames[paso].pack(fill="both", expand=True)

    # ========================================================================
    # PASO 1: TIPO DE CONTENIDO
    # ========================================================================

    def _crear_paso_1(self):
        """Paso 1: ¿Video o Imagen?"""
        self.paso1_frame = ctk.CTkFrame(self.steps_container, fg_color="transparent")

        # Titulo
        ctk.CTkLabel(
            self.paso1_frame,
            text="Que quieres crear?",
            font=FONTS["subtitle"],
            text_color=COLORS["text"]
        ).pack(pady=(20, 30))

        # Opciones
        options_frame = ctk.CTkFrame(self.paso1_frame, fg_color="transparent")
        options_frame.pack()

        # VIDEO
        video_card = self._crear_card_seleccion(
            options_frame,
            icono="[VIDEO]",
            titulo="VIDEOS",
            descripcion="Para YouTube, TikTok, Shorts\nGenera clips de video con IA",
            valor="video",
            variable=self.tipo_contenido
        )
        video_card.pack(side="left", padx=20)

        # IMAGEN
        imagen_card = self._crear_card_seleccion(
            options_frame,
            icono="[IMG]",
            titulo="IMAGENES",
            descripcion="Miniaturas, posts, arte\nFormatos Grid para generar varias",
            valor="imagen",
            variable=self.tipo_contenido
        )
        imagen_card.pack(side="left", padx=20)

        # === SELECTOR DE PROVEEDOR (solo para video) ===
        self.provider_frame = ctk.CTkFrame(self.paso1_frame, fg_color="transparent")
        self.provider_frame.pack(pady=(20, 0))

        ctk.CTkLabel(
            self.provider_frame,
            text="Proveedor de video:",
            font=FONTS["body_bold"],
            text_color=COLORS["text_secondary"]
        ).pack(pady=(0, 10))

        provider_options = ctk.CTkFrame(self.provider_frame, fg_color="transparent")
        provider_options.pack()

        # VEO 3.1
        veo_card = self._crear_card_provider(
            provider_options,
            titulo="VEO 3.1",
            descripcion="Google Flow - 5s clips\n6-12 clips por video",
            valor="veo3",
            color=COLORS["cyan"]
        )
        veo_card.pack(side="left", padx=10)

        # SORA 2
        sora_card = self._crear_card_provider(
            provider_options,
            titulo="SORA 2",
            descripcion="OpenAI - 10s clips\n3-4 clips por video",
            valor="sora2",
            color=COLORS["pink"]
        )
        sora_card.pack(side="left", padx=10)

        # Actualizar visibilidad del provider segun tipo
        def on_tipo_change(*args):
            if self.tipo_contenido.get() == "video":
                self.provider_frame.pack(pady=(20, 0))
            else:
                self.provider_frame.pack_forget()

        self.tipo_contenido.trace_add("write", on_tipo_change)

        # Boton siguiente
        btn_frame = ctk.CTkFrame(self.paso1_frame, fg_color="transparent")
        btn_frame.pack(pady=40)

        ctk.CTkButton(
            btn_frame,
            text="Siguiente ->",
            font=FONTS["body_bold"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            corner_radius=10,
            height=45,
            width=200,
            command=lambda: self._mostrar_paso(2)
        ).pack()

    def _crear_card_provider(self, parent, titulo, descripcion, valor, color):
        """Crea una card de seleccion de proveedor."""
        is_selected = self.provider.get() == valor

        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=2,
            border_color=color if is_selected else COLORS["border"],
            width=180,
            height=100
        )
        card.pack_propagate(False)

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(expand=True, pady=10)

        # Titulo
        lbl_titulo = ctk.CTkLabel(
            content,
            text=titulo,
            font=FONTS["body_bold"],
            text_color=color if is_selected else COLORS["text"]
        )
        lbl_titulo.pack()

        # Descripcion
        lbl_desc = ctk.CTkLabel(
            content,
            text=descripcion,
            font=FONTS["tiny"],
            text_color=COLORS["text_secondary"],
            justify="center"
        )
        lbl_desc.pack(pady=(5, 0))

        def on_click(e=None):
            self.provider.set(valor)
            print(f"[DEBUG] Provider cambiado a: {valor}")  # DEBUG
            # Actualizar todas las cards de provider
            for widget in parent.winfo_children():
                if isinstance(widget, ctk.CTkFrame):
                    widget.configure(border_color=COLORS["border"])
                    for child in widget.winfo_children():
                        if isinstance(child, ctk.CTkFrame):
                            for subchild in child.winfo_children():
                                if isinstance(subchild, ctk.CTkLabel):
                                    subchild.configure(text_color=COLORS["text"])
                                    break
                            break
            # Resaltar la seleccionada
            card.configure(border_color=color)
            lbl_titulo.configure(text_color=color)

        card.bind("<Button-1>", on_click)
        for child in card.winfo_children():
            child.bind("<Button-1>", on_click)
            for subchild in child.winfo_children():
                subchild.bind("<Button-1>", on_click)

        return card

    def _crear_card_seleccion(self, parent, icono, titulo, descripcion, valor, variable):
        """Crea una card de selección clickeable."""
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["bg_card"],
            corner_radius=15,
            border_width=2,
            border_color=COLORS["border"],
            width=250,
            height=200
        )
        card.pack_propagate(False)

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(expand=True, pady=20)

        # Icono
        ctk.CTkLabel(
            content,
            text=icono,
            font=("Segoe UI", 48)
        ).pack()

        # Título
        ctk.CTkLabel(
            content,
            text=titulo,
            font=FONTS["subtitle"],
            text_color=COLORS["text"]
        ).pack(pady=(10, 5))

        # Descripción
        ctk.CTkLabel(
            content,
            text=descripcion,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            justify="center"
        ).pack()

        # Radio button oculto
        radio = ctk.CTkRadioButton(
            content,
            text="",
            variable=variable,
            value=valor,
            width=0,
            height=0
        )

        def on_click(event=None):
            variable.set(valor)
            self._actualizar_cards_seleccion(parent, valor)

        card.bind("<Button-1>", on_click)
        for child in card.winfo_children():
            child.bind("<Button-1>", on_click)
            for subchild in child.winfo_children():
                subchild.bind("<Button-1>", on_click)

        card.valor = valor
        return card

    def _actualizar_cards_seleccion(self, parent, valor_seleccionado):
        """Actualiza el estilo de las cards según selección."""
        for card in parent.winfo_children():
            if hasattr(card, 'valor'):
                if card.valor == valor_seleccionado:
                    card.configure(border_color=COLORS["cyan"], fg_color=COLORS["bg_light"])
                else:
                    card.configure(border_color=COLORS["border"], fg_color=COLORS["bg_card"])

    # ========================================================================
    # PASO 2: PLATAFORMA
    # ========================================================================

    def _crear_paso_2(self):
        """Paso 2: Selección de plataforma."""
        self.paso2_frame = ctk.CTkFrame(self.steps_container, fg_color="transparent")

        # Título dinámico según tipo
        self.paso2_titulo = ctk.CTkLabel(
            self.paso2_frame,
            text="¿Para qué plataforma?",
            font=FONTS["subtitle"],
            text_color=COLORS["text"]
        )
        self.paso2_titulo.pack(pady=(20, 30))

        # Contenedor de opciones
        self.paso2_options = ctk.CTkFrame(self.paso2_frame, fg_color="transparent")
        self.paso2_options.pack()

        # Crear cards para cada plataforma
        for key, info in PLATAFORMAS.items():
            card = self._crear_card_plataforma(
                self.paso2_options,
                icono=info["icono"],
                titulo=info["nombre"],
                aspect=info["aspect"],
                descripcion=info["descripcion"],
                valor=key
            )
            card.pack(side="left", padx=15)

        # Navegación
        nav_frame = ctk.CTkFrame(self.paso2_frame, fg_color="transparent")
        nav_frame.pack(pady=40)

        ctk.CTkButton(
            nav_frame,
            text="← Atrás",
            font=FONTS["body"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=10,
            height=45,
            width=120,
            command=lambda: self._mostrar_paso(1)
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            nav_frame,
            text="Siguiente →",
            font=FONTS["body_bold"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            corner_radius=10,
            height=45,
            width=200,
            command=lambda: self._mostrar_paso(3)
        ).pack(side="left", padx=10)

    def _crear_card_plataforma(self, parent, icono, titulo, aspect, descripcion, valor):
        """Crea card de plataforma."""
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["bg_card"],
            corner_radius=15,
            border_width=2,
            border_color=COLORS["border"],
            width=200,
            height=180
        )
        card.pack_propagate(False)

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(expand=True, pady=15)

        ctk.CTkLabel(content, text=icono, font=("Segoe UI", 36)).pack()
        ctk.CTkLabel(content, text=titulo, font=FONTS["heading"], text_color=COLORS["text"]).pack(pady=(5, 2))
        ctk.CTkLabel(content, text=aspect, font=FONTS["body_bold"], text_color=COLORS["cyan"]).pack()
        ctk.CTkLabel(content, text=descripcion, font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(pady=(5, 0))

        def on_click(event=None):
            self.plataforma.set(valor)
            self._actualizar_cards_plataforma(parent, valor)

        card.bind("<Button-1>", on_click)
        for child in card.winfo_children():
            child.bind("<Button-1>", on_click)
            for subchild in child.winfo_children():
                subchild.bind("<Button-1>", on_click)

        card.valor = valor
        return card

    def _actualizar_cards_plataforma(self, parent, valor_seleccionado):
        """Actualiza cards de plataforma."""
        for card in parent.winfo_children():
            if hasattr(card, 'valor'):
                if card.valor == valor_seleccionado:
                    card.configure(border_color=COLORS["cyan"], fg_color=COLORS["bg_light"])
                else:
                    card.configure(border_color=COLORS["border"], fg_color=COLORS["bg_card"])

    # ========================================================================
    # PASO 3: GUION CON ANÁLISIS
    # ========================================================================

    def _crear_paso_3(self):
        """Paso 3: Entrada de guion con análisis y CHARACTER DNA."""
        self.paso3_frame = ctk.CTkFrame(self.steps_container, fg_color="transparent")

        # Variables de análisis
        self.character_dna = tk.StringVar(value="")
        self.universo = tk.StringVar(value="")  # Universo/franquicia de los personajes
        self.ip_detectada = None
        self.analisis_resultado = ""

        # Título
        ctk.CTkLabel(
            self.paso3_frame,
            text="Pega tu guion",
            font=FONTS["subtitle"],
            text_color=COLORS["text"]
        ).pack(pady=(10, 5))

        ctk.CTkLabel(
            self.paso3_frame,
            text="El texto que se narrará en el video",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        ).pack(pady=(0, 10))

        # Área de texto del guion
        self.txt_guion = ctk.CTkTextbox(
            self.paso3_frame,
            height=120,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=10
        )
        self.txt_guion.pack(fill="x", padx=20, pady=5)
        self.txt_guion.bind("<KeyRelease>", self._on_guion_change)

        # Panel de métricas básicas
        metrics_frame = ctk.CTkFrame(self.paso3_frame, fg_color=COLORS["bg_card"], corner_radius=10)
        metrics_frame.pack(fill="x", padx=20, pady=5)

        metrics_inner = ctk.CTkFrame(metrics_frame, fg_color="transparent")
        metrics_inner.pack(padx=15, pady=10, fill="x")

        # Fila de métricas
        m_row = ctk.CTkFrame(metrics_inner, fg_color="transparent")
        m_row.pack(fill="x")

        # Duración
        ctk.CTkLabel(m_row, text="⏱️ Duración:", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(side="left")
        self.lbl_duracion = ctk.CTkLabel(m_row, text="--", font=FONTS["body_bold"], text_color=COLORS["yellow"])
        self.lbl_duracion.pack(side="left", padx=(5, 20))

        # Palabras
        ctk.CTkLabel(m_row, text="📝 Palabras:", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(side="left")
        self.lbl_palabras = ctk.CTkLabel(m_row, text="--", font=FONTS["body_bold"], text_color=COLORS["text"])
        self.lbl_palabras.pack(side="left", padx=(5, 20))

        # Frases
        ctk.CTkLabel(m_row, text="📋 Frases:", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(side="left")
        self.lbl_frases = ctk.CTkLabel(m_row, text="--", font=FONTS["body_bold"], text_color=COLORS["text"])
        self.lbl_frases.pack(side="left", padx=(5, 20))

        # IP Detectada
        self.lbl_ip = ctk.CTkLabel(m_row, text="", font=FONTS["small"], text_color=COLORS["cyan"])
        self.lbl_ip.pack(side="left", padx=(10, 0))

        # Botón de análisis
        self.btn_analizar = ctk.CTkButton(
            m_row,
            text="🔬 ANALIZAR",
            font=FONTS["small"],
            fg_color=COLORS["secondary"],
            hover_color=COLORS["primary"],
            corner_radius=8,
            height=30,
            width=100,
            command=self._analizar_guion
        )
        self.btn_analizar.pack(side="right")

        # Panel de CHARACTER DNA
        dna_frame = ctk.CTkFrame(self.paso3_frame, fg_color=COLORS["bg_medium"], corner_radius=10)
        dna_frame.pack(fill="x", padx=20, pady=5)

        dna_inner = ctk.CTkFrame(dna_frame, fg_color="transparent")
        dna_inner.pack(padx=15, pady=10, fill="x")

        dna_header = ctk.CTkFrame(dna_inner, fg_color="transparent")
        dna_header.pack(fill="x")

        ctk.CTkLabel(
            dna_header,
            text="🧬 CHARACTER DNA",
            font=FONTS["body_bold"],
            text_color=COLORS["green"]
        ).pack(side="left")

        ctk.CTkLabel(
            dna_header,
            text="(Descripción física de personajes para consistencia visual)",
            font=FONTS["tiny"],
            text_color=COLORS["text_muted"]
        ).pack(side="left", padx=10)

        self.lbl_estado_dna = ctk.CTkLabel(
            dna_header,
            text="",
            font=FONTS["tiny"],
            text_color=COLORS["yellow"]
        )
        self.lbl_estado_dna.pack(side="right")

        # Entrada de CHARACTER DNA (altura generosa para múltiples personajes/objetos/lugares)
        self.txt_dna = ctk.CTkTextbox(
            dna_inner,
            height=300,
            font=FONTS["mono"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["green"],
            border_width=1,
            corner_radius=8,
            wrap="word"
        )
        self.txt_dna.pack(fill="x", pady=(5, 0))
        self.txt_dna.insert("1.0", "CHARACTER_DNA: [GENERIC], male, 30s, caucasian, athletic build, short brown hair, blue eyes, determined expression, dark jacket, no accessories\n\n⚠️ Este DNA se actualizará automáticamente al detectar género del guión")

        # Panel de análisis expandible (oculto por defecto)
        self.analisis_expandible = ctk.CTkFrame(self.paso3_frame, fg_color=COLORS["bg_card"], corner_radius=10)

        analisis_header = ctk.CTkFrame(self.analisis_expandible, fg_color="transparent")
        analisis_header.pack(fill="x", padx=15, pady=(10, 5))

        ctk.CTkLabel(analisis_header, text="📋 ANÁLISIS COMPLETO", font=FONTS["body_bold"], text_color=COLORS["cyan"]).pack(side="left")

        self.txt_analisis = ctk.CTkTextbox(
            self.analisis_expandible,
            height=100,
            font=FONTS["mono"],
            fg_color=COLORS["bg_input"],
            corner_radius=8
        )
        self.txt_analisis.pack(fill="x", padx=15, pady=(0, 10))

        # Navegación
        nav_frame = ctk.CTkFrame(self.paso3_frame, fg_color="transparent")
        nav_frame.pack(pady=15)

        ctk.CTkButton(
            nav_frame,
            text="← Atrás",
            font=FONTS["body"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=10,
            height=45,
            width=120,
            command=lambda: self._mostrar_paso(2)
        ).pack(side="left", padx=10)

        self.btn_siguiente_3 = ctk.CTkButton(
            nav_frame,
            text="Siguiente →",
            font=FONTS["body_bold"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            corner_radius=10,
            height=45,
            width=200,
            command=self._ir_a_paso_4,
            state="disabled"
        )
        self.btn_siguiente_3.pack(side="left", padx=10)

    def _on_guion_change(self, event=None):
        """Callback cuando cambia el guion."""
        texto = self.txt_guion.get("1.0", "end").strip()

        if len(texto) < 10:
            self.lbl_duracion.configure(text="--")
            self.lbl_palabras.configure(text="--")
            self.lbl_frases.configure(text="--")
            self.lbl_ip.configure(text="")
            self.btn_siguiente_3.configure(state="disabled")
            return

        # Contar palabras
        palabras = len(texto.split())
        self.lbl_palabras.configure(text=str(palabras))

        # Estimar duración (150 palabras por minuto promedio)
        duracion_seg = int((palabras / 150) * 60)
        self.duracion_estimada.set(duracion_seg)

        if duracion_seg < 60:
            self.lbl_duracion.configure(text=f"~{duracion_seg}s")
        else:
            mins = duracion_seg // 60
            segs = duracion_seg % 60
            self.lbl_duracion.configure(text=f"~{mins}m {segs}s")

        # Contar frases
        frases = re.split(r'[.!?]+', texto)
        frases = [f.strip() for f in frases if f.strip()]
        self.lbl_frases.configure(text=str(len(frases)))

        # Detectar IP (franquicia)
        ip = self._detectar_ip(texto)
        if ip:
            self.ip_detectada = ip
            self.lbl_ip.configure(text=f"🎯 {ip['nombre']}")
        else:
            self.ip_detectada = None
            self.lbl_ip.configure(text="")

        # Habilitar siguiente
        self.btn_siguiente_3.configure(state="normal")

    def _detectar_ip(self, texto: str):
        """Detecta si el guion pertenece a una IP conocida (Dragon Ball, Naruto, etc.)"""
        if not IP_DETECTION:
            return None

        texto_lower = texto.lower()
        mejor_match = None
        mejor_score = 0

        for ip_key, ip_data in IP_DETECTION.items():
            keywords = ip_data.get("keywords", [])
            score = sum(1 for kw in keywords if kw.lower() in texto_lower)
            # Reducido a 1 keyword para detectar mejor (antes era 3)
            if score >= 1 and score > mejor_score:
                mejor_score = score
                mejor_match = {
                    "key": ip_key,
                    "nombre": ip_data["nombre"],
                    "estilo": ip_data.get("estilo", "anime"),
                    "categoria": ip_data.get("categoria", "anime"),
                    "iluminacion": ip_data.get("iluminacion", "heroico"),
                    "score": score
                }

        return mejor_match

    def _analizar_conceptos_escena(self, texto: str) -> dict:
        """
        Analiza un fragmento de guion y determina:
        - Numero de conceptos/eventos visuales
        - Transiciones necesarias
        - Timing por concepto

        El guion determina cuantos "cortes" hay en 10 segundos.
        """
        texto_lower = texto.lower()

        # Contar conceptos basado en separadores
        conceptos = 1
        for sep in SORA_SEPARADORES_CONCEPTOS:
            conceptos += texto_lower.count(sep.lower())

        # Contar comas que separan acciones (", " indica nueva acción)
        comas = texto.count(', ')

        # Contar " y " / " and " que une acciones (ej: "corre, salta y aterriza")
        y_conjuncion = texto_lower.count(' y ') + texto_lower.count(' and ')

        # Contar verbos de acción comunes en español e inglés
        verbos_encontrados = 0
        verbos = ['corre', 'salta', 'cae', 'sube', 'baja', 'gira', 'mira', 'agarra', 'lanza',
                  'golpea', 'esquiva', 'dispara', 'vuela', 'nada', 'camina', 'aterriza', 'saca',
                  'descubre', 'encuentra', 'abre', 'cierra', 'toma', 'deja', 'levanta', 'tira',
                  'rie', 'llora', 'grita', 'susurra', 'compra', 'vende', 'huye', 'escapa',
                  'runs', 'jumps', 'falls', 'climbs', 'turns', 'looks', 'grabs', 'throws',
                  'hits', 'dodges', 'shoots', 'flies', 'swims', 'walks', 'lands', 'draws',
                  'discovers', 'finds', 'opens', 'closes', 'takes', 'drops', 'lifts']
        for verbo in verbos:
            if verbo in texto_lower:
                verbos_encontrados += 1

        # Calcular conceptos: comas+1 da el número de elementos separados
        # "saca espada, corre, salta y aterriza" = 3 comas/y = 4 acciones
        conceptos_por_separadores = comas + y_conjuncion + 1 if (comas > 0 or y_conjuncion > 0) else 1

        # Usar el máximo entre separadores detectados, verbos encontrados, o análisis previo
        conceptos = max(conceptos, conceptos_por_separadores, verbos_encontrados)

        # Limitar a maximo 5 conceptos por clip de 10s (minimo 2s por concepto)
        conceptos = max(1, min(conceptos, 5))

        # Calcular timing
        duracion_total = 10  # segundos para SORA 2
        tiempo_por_concepto = duracion_total / conceptos

        # Seleccionar transiciones
        import random
        transiciones = []
        if conceptos > 1:
            for i in range(conceptos - 1):
                transiciones.append(random.choice(SORA_TRANSICIONES))

        return {
            "num_conceptos": conceptos,
            "tiempo_por_concepto": round(tiempo_por_concepto, 1),
            "necesita_transiciones": conceptos > 1,
            "transiciones": transiciones,
            "timing_descripcion": f"{conceptos} beats de ~{tiempo_por_concepto:.1f}s" if conceptos > 1 else "toma continua de 10s"
        }

    def _extraer_conceptos_visuales(self, texto: str) -> str:
        """
        Extrae TODOS los conceptos visuales mencionados en el texto.
        v2.0 MEJORADO - Expandido con anime/manga y más conceptos.
        Devuelve una lista formateada de elementos que DEBEN aparecer en el prompt.
        """
        texto_lower = texto.lower()
        conceptos_encontrados = []

        # Diccionario de palabras clave → descripción visual obligatoria
        CONCEPTOS_VISUALES = {
            # ═══════════════════════════════════════════════════════════════
            # ANIME/MANGA ESPECÍFICO
            # ═══════════════════════════════════════════════════════════════
            # Dragon Ball
            "goku": "→ SHOW: Goku with spiky black hair, orange gi, martial artist stance",
            "vegeta": "→ SHOW: Vegeta with flame-shaped black hair, blue battle armor, proud stance",
            "kamehameha": "→ SHOW: Blue energy beam firing from cupped hands, intense concentration",
            "super saiyajin": "→ SHOW: Golden aura, spiky golden hair standing up, intense eyes",
            "super saiyan": "→ SHOW: Golden aura, spiky golden hair standing up, intense eyes",
            "genki dama": "→ SHOW: Massive energy sphere above head, arms raised to sky",
            "spirit bomb": "→ SHOW: Massive energy sphere above head, arms raised to sky",

            # One Piece
            "luffy": "→ SHOW: Luffy with straw hat, red vest, rubber stretching powers",
            "zoro": "→ SHOW: Zoro with green hair, three swords, bandana, serious expression",
            "gear 5": "→ SHOW: White hair and clothes, rubbery cartoon-like transformation, laughing",
            "gear fifth": "→ SHOW: White hair and clothes, rubbery cartoon-like transformation",
            "haki": "→ SHOW: Dark lightning aura emanating, intimidating presence",
            "fruta del diablo": "→ SHOW: Supernatural power manifestation, ability in action",
            "pirata": "→ SHOW: Pirate character, jolly roger, ship elements",

            # Naruto
            "naruto": "→ SHOW: Naruto with spiky blonde hair, orange outfit, whisker marks",
            "sasuke": "→ SHOW: Sasuke with black spiky hair, dark clothes, sharingan eyes",
            "rasengan": "→ SHOW: Spinning blue energy sphere in palm, chakra visible",
            "sharingan": "→ SHOW: Red eyes with black tomoe pattern, intense gaze",
            "chakra": "→ SHOW: Visible energy aura flowing around body",
            "jutsu": "→ SHOW: Hand signs, technique activating, visual effect",
            "hokage": "→ SHOW: Kage robes, village symbol, leadership pose",

            # Attack on Titan
            "titan": "→ SHOW: Giant humanoid form, steam rising, massive scale",
            "titan colosal": "→ SHOW: Enormous skinless titan, steam, destruction",
            "muralla": "→ SHOW: Massive walls, fortress architecture, titans outside",
            "eren": "→ SHOW: Eren with dark hair, green cloak, determined expression",
            "maniobras": "→ SHOW: 3D maneuver gear, cable swinging, aerial combat",

            # My Hero Academia
            "quirk": "→ SHOW: Superpower activating, visual manifestation of ability",
            "deku": "→ SHOW: Izuku with green messy hair, green costume, power lines on body",
            "all might": "→ SHOW: Muscular hero, blonde hair, heroic smile, American style",
            "one for all": "→ SHOW: Power inheritance, energy flowing through body",

            # Demon Slayer
            "respiracion": "→ SHOW: Breathing technique visual effects, water/flame/lightning patterns",
            "nichirin": "→ SHOW: Colored katana blade, demon slayer sword",
            "demonio": "→ SHOW: Demonic creature, supernatural horror, red eyes",
            "hashira": "→ SHOW: Elite warrior, distinctive uniform, powerful presence",

            # General Anime Combat
            "poder": "→ SHOW: Power surge, aura explosion, energy visible",
            "transformacion": "→ SHOW: Body changing, light effects, power up sequence",
            "aura": "→ SHOW: Visible energy surrounding character, glowing",
            "energia": "→ SHOW: Energy blast, ki/chakra visible, power manifestation",
            "explosion": "→ SHOW: Massive blast, debris flying, shockwave",
            "espada": "→ SHOW: Sword blade gleaming, combat stance, weapon prominent",
            "katana": "→ SHOW: Japanese sword, traditional grip, blade shine",

            # ═══════════════════════════════════════════════════════════════
            # OBJETOS DE VALOR
            # ═══════════════════════════════════════════════════════════════
            "oro": "→ SHOW: Shining gold, golden nuggets, metallic gleam",
            "plata": "→ SHOW: Shining silver metal, bright reflections",
            "dinero": "→ SHOW: Bills, coins, wealth symbols",
            "billones": "→ SHOW: Enormous figures, money piles, ascending charts",
            "millones": "→ SHOW: Large numbers, accumulating money",
            "riqueza": "→ SHOW: Opulence, luxury, material abundance",
            "petróleo": "→ SHOW: Black liquid, extraction towers, oil wells",
            "petroleo": "→ SHOW: Black liquid, extraction towers, oil wells",
            "tesoro": "→ SHOW: Chest, jewels, valuable objects gleaming",

            # ═══════════════════════════════════════════════════════════════
            # LUGARES/CONSTRUCCIONES
            # ═══════════════════════════════════════════════════════════════
            "base militar": "→ SHOW: Military facility, soldiers, military vehicles",
            "bases militares": "→ SHOW: Multiple facilities, strategy, map with locations",
            "palacio": "→ SHOW: Majestic building, imperial architecture",
            "castillo": "→ SHOW: Medieval fortress, towers, walls",
            "ciudad": "→ SHOW: Urban skyline, buildings, streets",
            "arena": "→ SHOW: Battle arena, colosseum, fighting ring",
            "templo": "→ SHOW: Temple architecture, sacred place, spiritual",
            "bosque": "→ SHOW: Forest environment, trees, natural setting",
            "montaña": "→ SHOW: Mountain landscape, peaks, dramatic terrain",
            "oceano": "→ SHOW: Ocean waters, waves, vast sea",

            # ═══════════════════════════════════════════════════════════════
            # EMOCIONES/REACCIONES
            # ═══════════════════════════════════════════════════════════════
            "risa": "→ SHOW: Laughing facial expressions, open mouths",
            "riéndose": "→ SHOW: People laughing, mocking expressions",
            "riendose": "→ SHOW: People laughing, mocking expressions",
            "burla": "→ SHOW: Dismissive gestures, pointing, mocking expressions",
            "burlándose": "→ SHOW: Group laughing at someone, mocking gestures",
            "humillación": "→ SHOW: Head down person, isolated, others turning away",
            "sorpresa": "→ SHOW: Wide eyes, open mouth, shock expression",
            "arrepentimiento": "→ SHOW: Regret expression, head down, hands on face",
            "miedo": "→ SHOW: Terror expression, wide eyes, backing away",
            "rabia": "→ SHOW: Fury expression, clenched fists, tense face",
            "furia": "→ SHOW: Intense anger, veins visible, aggressive stance",
            "llanto": "→ SHOW: Tears, sadness expression, wet eyes",
            "determinacion": "→ SHOW: Resolute expression, firm stance, focused eyes",
            "confianza": "→ SHOW: Confident smirk, relaxed powerful stance",
            "desesperacion": "→ SHOW: Desperate expression, reaching out, anguish",

            # ═══════════════════════════════════════════════════════════════
            # ACCIONES
            # ═══════════════════════════════════════════════════════════════
            "compra": "→ SHOW: Exchange, handshake, documents being signed",
            "compró": "→ SHOW: Historic transaction, signatures, documents",
            "venta": "→ SHOW: Negotiation, delivery, goods exchange",
            "descubr": "→ SHOW: Revelation moment, light illuminating, eyes opening",
            "encontr": "→ SHOW: Discovery, excavation, hands holding finding",
            "guerra": "→ SHOW: Conflict, explosions, military tension",
            "batalla": "→ SHOW: Combat, confrontation, battle action",
            "pelea": "→ SHOW: Physical confrontation, punches, tension",
            "negocio": "→ SHOW: Meeting, deals, handshake",
            "muerte": "→ SHOW: Death scene, falling, fading light",
            "sacrificio": "→ SHOW: Heroic sacrifice, saving others, selfless act",
            "victoria": "→ SHOW: Triumphant pose, raised fists, celebration",
            "derrota": "→ SHOW: Defeated pose, on knees, broken",
            "entrenamiento": "→ SHOW: Training sequence, effort, improvement",
            "despertar": "→ SHOW: Power awakening, eyes opening with new power",

            # ═══════════════════════════════════════════════════════════════
            # PERSONAJES/ROLES
            # ═══════════════════════════════════════════════════════════════
            "presidente": "→ SHOW: Authority figure, presidential desk, power symbols",
            "rey": "→ SHOW: Crown, throne, royal mantle",
            "zar": "→ SHOW: Russian nobility, imperial crown, palace",
            "general": "→ SHOW: Military uniform, decorations, commanding pose",
            "político": "→ SHOW: Person in suit, tribune, speech gestures",
            "periodista": "→ SHOW: Notebook, camera, person reporting",
            "periódico": "→ SHOW: Newspaper headline, printed news",
            "héroe": "→ SHOW: Heroic stance, cape flowing, determined expression",
            "heroe": "→ SHOW: Heroic stance, cape flowing, determined expression",
            "villano": "→ SHOW: Menacing figure, dark presence, evil expression",
            "maestro": "→ SHOW: Wise mentor figure, teaching pose",
            "guerrero": "→ SHOW: Warrior stance, battle ready, weapon drawn",

            # ═══════════════════════════════════════════════════════════════
            # GEOGRAFÍA
            # ═══════════════════════════════════════════════════════════════
            "alaska": "→ SHOW: Snowy landscape, mountains, wild nature",
            "rusia": "→ SHOW: Russian architecture, imperial symbols",
            "estados unidos": "→ SHOW: American flag, USA symbols",
            "japon": "→ SHOW: Japanese architecture, cherry blossoms, traditional",
            "hielo": "→ SHOW: Frozen landscape, glaciers, white snow",
            "nieve": "→ SHOW: Falling snowflakes, white surface, cold",
            "desierto": "→ SHOW: Desert landscape, sand dunes, heat waves",
            "volcan": "→ SHOW: Volcano erupting, lava, smoke",

            # ═══════════════════════════════════════════════════════════════
            # NÚMEROS/CANTIDADES
            # ═══════════════════════════════════════════════════════════════
            "7.2 millones": "→ SHOW: Figure in documents, historic money exchange",
            "700 millones": "→ SHOW: Enormous numbers, immeasurable wealth",
        }

        # Buscar cada concepto en el texto
        for clave, descripcion in CONCEPTOS_VISUALES.items():
            if clave in texto_lower:
                conceptos_encontrados.append(f"- '{clave.upper()}' {descripcion}")

        # Si no se encontraron conceptos específicos, analizar el texto
        if not conceptos_encontrados:
            return f"- Representar LITERALMENTE: {texto[:150]}..."

        return "\n".join(conceptos_encontrados)

    def _construir_style_dna(self, estilo_info: dict) -> str:
        """
        Construye el STYLE DNA obligatorio para cada prompt SORA.
        NUNCA debe estar vacio.
        """
        estilo_base = estilo_info.get('prompt_style', 'modern anime style, high quality animation')

        # Detectar categoria para paleta de colores
        estilo_lower = estilo_base.lower()
        paleta = SORA_PALETAS.get("default")

        for key in SORA_PALETAS:
            if key in estilo_lower:
                paleta = SORA_PALETAS[key]
                break

        # Si tiene IP detectada, usar esa paleta
        if hasattr(self, 'ip_detectada') and self.ip_detectada:
            estilo_key = self.ip_detectada.get('estilo', '').lower()
            if estilo_key in SORA_PALETAS:
                paleta = SORA_PALETAS[estilo_key]

        return f"""Style: {estilo_base}, dynamic compositions, professional quality
Palette anchors: {paleta}
Visual quality: high detail animation, cinematic lighting, detailed backgrounds, 2K resolution"""

    def _detectar_genero_personaje(self, guion_completo: str) -> str:
        """Detecta el género del personaje principal desde el guión."""
        import re
        
        # Buscar nombres propios comunes
        nombres_femeninos = [
            'marta', 'maria', 'ana', 'lucia', 'elena', 'sofia', 'carmen',
            'laura', 'paula', 'sara', 'claudia', 'andrea', 'gabriela',
            'valeria', 'daniela', 'victoria', 'isabella', 'emma', 'olivia'
        ]
        
        nombres_masculinos = [
            'juan', 'carlos', 'miguel', 'pedro', 'david', 'jose', 'luis',
            'francisco', 'antonio', 'manuel', 'diego', 'alejandro', 'fernando',
            'jorge', 'sergio', 'pablo', 'andres', 'roberto', 'eduardo'
        ]
        
        texto_lower = guion_completo.lower()
        
        # Buscar nombres
        for nombre in nombres_femeninos:
            if nombre in texto_lower:
                print(f"[DEBUG] Detectado personaje femenino: {nombre}")
                return 'female'
        
        for nombre in nombres_masculinos:
            if nombre in texto_lower:
                print(f"[DEBUG] Detectado personaje masculino: {nombre}")
                return 'male'
        
        # Buscar pronombres
        if any(p in texto_lower for p in ['ella', 'su hija', 'la mujer', 'la joven']):
            print("[DEBUG] Detectado género femenino por pronombres")
            return 'female'
        if any(p in texto_lower for p in ['él', 'su hijo', 'el hombre', 'el joven']):
            print("[DEBUG] Detectado género masculino por pronombres")
            return 'male'
        
        # Por defecto neutro/femenino (más común en cuentos)
        return 'female'

    def _construir_character_dna_fallback(self, guion_completo="") -> str:
        """Genera CHARACTER DNA ESPECÍFICO detectando género desde el guión.
        
        IMPORTANTE: El DNA debe ser MUY específico para mantener consistencia
        entre todos los clips del mismo video en SORA 2.
        """
        
        genero = self._detectar_genero_personaje(guion_completo)
        
        if genero == 'female':
            return """CHARACTER_DNA: Marta, female, early 30s, caucasian, slender build, shoulder-length wavy brown hair with natural highlights, warm brown eyes with expressive eyebrows, gentle oval face, soft smile, wearing casual cream-colored knit sweater, dark blue jeans, small silver earrings, delicate hands, natural makeup, warm and approachable demeanor"""
        else:
            return """CHARACTER_DNA: [Protagonist], male, early 30s, caucasian, athletic build with defined shoulders, short dark brown hair styled naturally, deep blue eyes with strong gaze, square jawline, confident posture, wearing dark navy casual jacket over white shirt, dark pants, no jewelry, strong hands, determined but kind expression"""

    def _extraer_acciones_guion(self, texto_es: str, num_conceptos: int) -> str:
        """
        Extrae y traduce las acciones del guion al inglés.
        v2.0 MEJORADO - Diccionario expandido + detección inteligente
        LITERAL - no inventa, traduce directamente lo que dice el guion.
        """
        import unicodedata

        def quitar_tildes(s):
            return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

        texto_lower = quitar_tildes(texto_es.lower())

        # =================================================================
        # DICCIONARIO EXPANDIDO DE TRADUCCIONES VISUALES
        # Cada entrada: (palabra_clave, descripción_visual_en_inglés)
        # =================================================================
        ACCIONES_VISUALES = [
            # --- ANIME/MANGA ESPECÍFICO ---
            ("kamehameha", "FIRES massive blue energy beam from hands, intense concentration"),
            ("rasengan", "FORMS spinning blue energy sphere in palm, chakra swirling"),
            ("bankai", "ACTIVATES ultimate form, massive spiritual pressure erupts"),
            ("gear", "TRANSFORMS with steam/lightning, power surging"),
            ("haki", "EMANATES dark lightning aura, intimidating presence"),
            ("ki", "GLOWS with energy aura, power radiating"),
            ("chakra", "CHANNELS energy, visible aura flowing"),
            ("titan", "TRANSFORMS into giant humanoid form, steam rising"),
            ("devil fruit", "DEMONSTRATES supernatural ability"),
            ("jutsu", "PERFORMS hand signs, technique activating"),
            ("super saiyan", "TRANSFORMS with golden aura, hair rising"),
            ("sharingan", "EYES glow red with tomoe pattern"),
            ("byakugan", "EYES turn pale white, veins visible"),

            # --- COMBATE ---
            ("golpe", "STRIKES with powerful punch, impact visible"),
            ("punetazo", "THROWS devastating punch, shockwave"),
            ("patada", "KICKS with force, target recoiling"),
            ("ataque", "ATTACKS fiercely, combat intensity"),
            ("pelea", "FIGHTS in intense combat, exchanging blows"),
            ("batalla", "BATTLES in epic confrontation"),
            ("combate", "ENGAGES in fierce combat"),
            ("lucha", "FIGHTS with determination"),
            ("corte", "SLASHES with blade, cutting motion"),
            ("espada", "WIELDS sword, blade gleaming"),
            ("dispara", "FIRES projectile, shooting"),
            ("lanza", "THROWS/LAUNCHES attack"),
            ("bloquea", "BLOCKS incoming attack, defensive stance"),
            ("esquiva", "DODGES attack, evasive movement"),
            ("contraataca", "COUNTERATTACKS swiftly"),

            # --- EMOCIONES/REACCIONES ---
            ("sorpresa", "REACTS with shock, eyes wide, mouth open"),
            ("sorprendido", "SHOWS surprise, stunned expression"),
            ("furia", "DISPLAYS rage, intense angry expression"),
            ("enfurecido", "SHOWS fury, veins visible, teeth clenched"),
            ("rabia", "EXHIBITS anger, fists clenched"),
            ("llora", "CRIES with tears streaming down face"),
            ("llorando", "WEEPS, tears flowing"),
            ("rie", "LAUGHS, joyful expression"),
            ("riendo", "LAUGHS loudly, amused"),
            ("burla", "MOCKS with dismissive gesture"),
            ("miedo", "SHOWS fear, trembling, eyes wide"),
            ("aterrorizado", "DISPLAYS terror, backing away"),
            ("determinacion", "SHOWS determination, resolute expression"),
            ("confianza", "DISPLAYS confidence, smirking"),
            ("desesperacion", "SHOWS desperation, desperate expression"),

            # --- MOVIMIENTO ---
            ("corre", "RUNS at speed, legs moving"),
            ("corriendo", "SPRINTS dynamically"),
            ("salta", "JUMPS high into the air"),
            ("saltando", "LEAPS dynamically"),
            ("cae", "FALLS downward, descending"),
            ("cayendo", "PLUMMETS dramatically"),
            ("vuela", "FLIES through the air"),
            ("volando", "SOARS through sky"),
            ("camina", "WALKS forward, stepping"),
            ("caminando", "STRIDES purposefully"),
            ("sube", "RISES upward, ascending"),
            ("baja", "DESCENDS, going down"),
            ("gira", "TURNS around, rotating"),
            ("aparece", "APPEARS suddenly, emerging"),
            ("desaparece", "VANISHES, fading away"),
            ("llega", "ARRIVES at destination"),
            ("escapa", "ESCAPES, fleeing scene"),
            ("huye", "FLEES in retreat"),

            # --- TRANSFORMACIONES ---
            ("transforma", "TRANSFORMS, body changing"),
            ("transformacion", "UNDERGOES transformation, morphing"),
            ("evoluciona", "EVOLVES into new form"),
            ("poder", "POWERS UP, energy surging"),
            ("despertar", "AWAKENS new power, eyes glowing"),
            ("libera", "UNLEASHES power, energy releasing"),

            # --- DESTRUCCIÓN/EFECTOS ---
            ("explota", "EXPLODES with massive blast"),
            ("explosion", "MASSIVE EXPLOSION erupts"),
            ("destruye", "DESTROYS target, debris flying"),
            ("destruccion", "DESTRUCTION spreads, devastation"),
            ("impacto", "IMPACT creates shockwave"),
            ("temblor", "GROUND SHAKES, earthquake effect"),
            ("fuego", "FLAMES erupt, fire spreading"),
            ("hielo", "ICE forms, freezing effect"),
            ("rayo", "LIGHTNING strikes, electrical"),
            ("agua", "WATER surges, waves crashing"),
            ("viento", "WIND blows powerfully"),

            # --- OBJETOS/ELEMENTOS ---
            ("oro", "GOLD gleams, golden treasure visible"),
            ("dinero", "MONEY/WEALTH displayed"),
            ("billones", "BILLIONS shown in numbers/wealth"),
            ("millones", "MILLIONS depicted visually"),
            ("petroleo", "OIL gushes, black liquid"),
            ("tesoro", "TREASURE revealed, valuable items"),
            ("arma", "WEAPON brandished, threatening"),
            ("escudo", "SHIELD raised defensively"),

            # --- LUGARES ---
            ("ciudad", "CITY skyline visible"),
            ("pueblo", "VILLAGE/TOWN setting"),
            ("montaña", "MOUNTAIN landscape"),
            ("mar", "SEA/OCEAN waters"),
            ("bosque", "FOREST environment"),
            ("desierto", "DESERT landscape"),
            ("cielo", "SKY backdrop"),
            ("base militar", "MILITARY BASE facility"),
            ("palacio", "PALACE architecture"),
            ("castillo", "CASTLE fortress"),

            # --- PERSONAJES/ROLES ---
            ("heroe", "HERO stands heroically"),
            ("villano", "VILLAIN appears menacingly"),
            ("protagonista", "PROTAGONIST in focus"),
            ("enemigo", "ENEMY confronts"),
            ("aliado", "ALLY supports"),
            ("maestro", "MASTER/MENTOR figure"),
            ("discipulo", "STUDENT/DISCIPLE learning"),

            # --- NARRATIVOS ---
            ("revela", "REVEALS secret, dramatic revelation"),
            ("descubre", "DISCOVERS something, realization"),
            ("recuerda", "REMEMBERS, flashback imagery"),
            ("promete", "MAKES promise, determined expression"),
            ("traiciona", "BETRAYS, shocking turn"),
            ("sacrifica", "SACRIFICES self, heroic moment"),
            ("muerte", "DEATH scene, falling/fading"),
            ("muere", "DIES dramatically"),
            ("vive", "SURVIVES, alive"),
            ("gana", "WINS victory, triumphant"),
            ("pierde", "LOSES, defeated expression"),
        ]

        # Detectar conceptos en orden de aparición en el texto
        conceptos_encontrados = []
        texto_procesado = texto_lower

        for palabra, descripcion in ACCIONES_VISUALES:
            palabra_normalizada = quitar_tildes(palabra)
            if palabra_normalizada in texto_procesado:
                # Encontrar posición para ordenar por aparición
                pos = texto_procesado.find(palabra_normalizada)
                conceptos_encontrados.append((pos, descripcion))

        # Ordenar por posición de aparición en el texto
        conceptos_encontrados.sort(key=lambda x: x[0])

        # Extraer solo las descripciones, ya ordenadas
        conceptos = [desc for pos, desc in conceptos_encontrados]

        # Si no encontró nada específico, intentar traducción básica del texto
        if not conceptos:
            traduccion = self._traducir_escena_basico(texto_es[:150])
            return f"- 0-10s: Scene shows {traduccion}"

        # Eliminar duplicados manteniendo orden
        conceptos_unicos = []
        for c in conceptos:
            if c not in conceptos_unicos:
                conceptos_unicos.append(c)

        # Limitar a num_conceptos (máximo 5 para 10 segundos)
        conceptos = conceptos_unicos[:min(len(conceptos_unicos), num_conceptos, 5)]

        # Calcular timing basado en número de conceptos
        duracion_por_concepto = 10 // len(conceptos)
        actions = []
        for i, concepto in enumerate(conceptos):
            inicio = i * duracion_por_concepto
            fin = (i + 1) * duracion_por_concepto if i < len(conceptos) - 1 else 10
            actions.append(f"- {inicio}-{fin}s: {concepto}")

        return "\n".join(actions)

    def _traducir_escena_basico(self, texto_es: str) -> str:
        """
        Traduce la descripción de escena del español al inglés.
        v2.0 MEJORADO - Diccionario expandido para anime/manga y contenido general.
        Solo para el fallback cuando no hay IA.
        """
        # Traducciones ordenadas de más largo a más corto para evitar conflictos
        traducciones = [
            # === FRASES LARGAS PRIMERO ===
            ("bases militares estratégicas", "strategic military bases"),
            ("bases militares estrategicas", "strategic military bases"),
            ("recursos naturales brutales", "brutal natural resources"),
            ("recursos naturales", "natural resources"),
            ("la guerra fría", "the Cold War"),
            ("la guerra fria", "the Cold War"),
            ("guerra fría", "Cold War"),
            ("guerra fria", "Cold War"),
            ("bases militares", "military bases"),
            ("sin ver que", "without seeing that"),
            ("sin ver", "without seeing"),
            ("al mismo tiempo", "at the same time"),
            ("por primera vez", "for the first time"),
            ("en ese momento", "at that moment"),
            ("de repente", "suddenly"),
            ("sin embargo", "however"),
            ("por eso", "that's why"),
            ("a pesar de", "despite"),

            # === ANIME/MANGA ESPECÍFICO ===
            ("super saiyajin", "Super Saiyan"),
            ("super saiyan", "Super Saiyan"),
            ("dragon ball", "Dragon Ball"),
            ("one piece", "One Piece"),
            ("fruta del diablo", "Devil Fruit"),
            ("gear fifth", "Gear Fifth"),
            ("gear 5", "Gear 5"),
            ("haki de conquista", "Conqueror's Haki"),
            ("haki de observacion", "Observation Haki"),
            ("haki de armadura", "Armament Haki"),
            ("el rey de los piratas", "the Pirate King"),
            ("hokage", "Hokage"),
            ("chakra", "chakra"),
            ("sharingan", "Sharingan"),
            ("byakugan", "Byakugan"),
            ("rinnegan", "Rinnegan"),
            ("titan colosal", "Colossal Titan"),
            ("titan de ataque", "Attack Titan"),
            ("muerte note", "Death Note"),
            ("shinigami", "Shinigami"),
            ("hollow", "Hollow"),
            ("bankai", "Bankai"),
            ("shikai", "Shikai"),
            ("zanpakuto", "Zanpakuto"),
            ("plus ultra", "Plus Ultra"),
            ("quirk", "Quirk"),
            ("one for all", "One For All"),
            ("all for one", "All For One"),

            # === VERBOS ACCIÓN ===
            ("está luchando", "is FIGHTING"),
            ("está corriendo", "is RUNNING"),
            ("está atacando", "is ATTACKING"),
            ("está huyendo", "is FLEEING"),
            ("está muriendo", "is DYING"),
            ("encontraron", "DISCOVERED"),
            ("murió ridiculizado", "DIED ridiculed"),
            ("murio ridiculizado", "DIED ridiculed"),
            ("murió", "DIED"),
            ("murio", "DIED"),
            ("valdría", "would be worth"),
            ("valdria", "would be worth"),
            ("ganaron", "WON"),
            ("perdieron", "LOST"),
            ("lucharon", "FOUGHT"),
            ("atacaron", "ATTACKED"),
            ("defendieron", "DEFENDED"),
            ("escaparon", "ESCAPED"),
            ("destruyeron", "DESTROYED"),
            ("crearon", "CREATED"),
            ("revelaron", "REVEALED"),
            ("descubrieron", "DISCOVERED"),
            ("transformaron", "TRANSFORMED"),
            ("derrotaron", "DEFEATED"),
            ("vencieron", "OVERCAME"),
            ("mataron", "KILLED"),
            ("salvaron", "SAVED"),
            ("protegieron", "PROTECTED"),
            ("traicionaron", "BETRAYED"),
            ("sacrificaron", "SACRIFICED"),

            # === VERBOS PRESENTE ===
            ("lucha", "FIGHTS"),
            ("corre", "RUNS"),
            ("salta", "JUMPS"),
            ("cae", "FALLS"),
            ("vuela", "FLIES"),
            ("ataca", "ATTACKS"),
            ("defiende", "DEFENDS"),
            ("esquiva", "DODGES"),
            ("golpea", "STRIKES"),
            ("dispara", "FIRES"),
            ("lanza", "THROWS"),
            ("bloquea", "BLOCKS"),
            ("grita", "SHOUTS"),
            ("llora", "CRIES"),
            ("ríe", "LAUGHS"),
            ("rie", "LAUGHS"),
            ("muere", "DIES"),
            ("vive", "LIVES"),
            ("gana", "WINS"),
            ("pierde", "LOSES"),
            ("descubre", "DISCOVERS"),
            ("revela", "REVEALS"),
            ("transforma", "TRANSFORMS"),
            ("despierta", "AWAKENS"),
            ("aparece", "APPEARS"),
            ("desaparece", "VANISHES"),
            ("explota", "EXPLODES"),

            # === SUSTANTIVOS ===
            ("oro", "GOLD"),
            ("plata", "SILVER"),
            ("petróleo", "OIL"),
            ("petroleo", "OIL"),
            ("billones", "BILLIONS"),
            ("millones", "MILLIONS"),
            ("tesoro", "treasure"),
            ("poder", "power"),
            ("fuerza", "strength"),
            ("energía", "energy"),
            ("energia", "energy"),
            ("ataque", "attack"),
            ("defensa", "defense"),
            ("batalla", "battle"),
            ("guerra", "war"),
            ("pelea", "fight"),
            ("combate", "combat"),
            ("enemigo", "enemy"),
            ("aliado", "ally"),
            ("héroe", "hero"),
            ("heroe", "hero"),
            ("villano", "villain"),
            ("monstruo", "monster"),
            ("demonio", "demon"),
            ("ángel", "angel"),
            ("angel", "angel"),
            ("dios", "god"),
            ("rey", "king"),
            ("reina", "queen"),
            ("príncipe", "prince"),
            ("principe", "prince"),
            ("princesa", "princess"),
            ("guerrero", "warrior"),
            ("ninja", "ninja"),
            ("samurai", "samurai"),
            ("pirata", "pirate"),
            ("espada", "sword"),
            ("katana", "katana"),
            ("escudo", "shield"),
            ("armadura", "armor"),
            ("capa", "cape"),
            ("máscara", "mask"),
            ("mascara", "mask"),

            # === EMOCIONES ===
            ("locura", "madness"),
            ("rabia", "rage"),
            ("furia", "fury"),
            ("miedo", "fear"),
            ("terror", "terror"),
            ("alegría", "joy"),
            ("alegria", "joy"),
            ("tristeza", "sadness"),
            ("desesperación", "desperation"),
            ("desesperacion", "desperation"),
            ("esperanza", "hope"),
            ("determinación", "determination"),
            ("determinacion", "determination"),
            ("sorpresa", "surprise"),

            # === ADJETIVOS ===
            ("ridiculizado", "ridiculed"),
            ("estratégicas", "strategic"),
            ("estrategicas", "strategic"),
            ("brutales", "brutal"),
            ("poderoso", "powerful"),
            ("fuerte", "strong"),
            ("débil", "weak"),
            ("debil", "weak"),
            ("rápido", "fast"),
            ("rapido", "fast"),
            ("lento", "slow"),
            ("grande", "large"),
            ("pequeño", "small"),
            ("pequeno", "small"),
            ("oscuro", "dark"),
            ("brillante", "bright"),
            ("épico", "epic"),
            ("epico", "epic"),
            ("legendario", "legendary"),
            ("increíble", "incredible"),
            ("increible", "incredible"),
            ("imposible", "impossible"),
            ("invencible", "invincible"),
            ("mortal", "mortal"),
            ("inmortal", "immortal"),

            # === LUGARES ===
            ("ciudad", "city"),
            ("pueblo", "village"),
            ("montaña", "mountain"),
            ("montana", "mountain"),
            ("océano", "ocean"),
            ("oceano", "ocean"),
            ("mar", "sea"),
            ("cielo", "sky"),
            ("infierno", "hell"),
            ("paraíso", "paradise"),
            ("paraiso", "paradise"),
            ("bosque", "forest"),
            ("desierto", "desert"),
            ("castillo", "castle"),
            ("palacio", "palace"),
            ("templo", "temple"),
            ("arena", "arena"),
            ("campo de batalla", "battlefield"),

            # === CONECTORES (solo palabras largas para evitar romper otras) ===
            ("pero entonces", "But then"),
            ("después", "then"),
            ("despues", "then"),
            ("mientras", "while"),
            ("cuando", "when"),
            ("porque", "because"),
            ("aunque", "although"),
            ("entonces", "then"),
            ("finalmente", "finally"),
            ("ahora", "now"),
            ("antes", "before"),
            ("siempre", "always"),
            ("nunca", "never"),
            ("también", "also"),
            ("tambien", "also"),
            ("pero", "but"),
            # NOTA: Artículos cortos (el, la, los, un, etc.) REMOVIDOS
            # porque rompen palabras como "Alaska" → "Atheska"
        ]

        resultado = texto_es
        import re
        for esp, eng in traducciones:
            # IMPORTANTE: Usar word boundaries (\b) para no romper palabras
            # Ejemplo: "oro" debe coincidir con "oro" pero no con "tesoro"
            try:
                # Word boundary al inicio y final para palabras completas
                pattern = re.compile(r'\b' + re.escape(esp) + r'\b', re.IGNORECASE)
                resultado = pattern.sub(eng, resultado)
            except:
                # Fallback si el patrón falla
                pass

        return resultado[:250]

    def _analizar_guion(self):
        """Analiza el guion con IA para extraer CHARACTER DNA y escenarios."""
        texto = self.txt_guion.get("1.0", "end").strip()
        if not texto:
            messagebox.showwarning("Aviso", "Primero introduce un guion")
            return

        self.lbl_estado_dna.configure(text="⏳ Analizando...", text_color=COLORS["yellow"])
        self.btn_analizar.configure(state="disabled")

        def analizar_thread():
            try:
                # DETECTAR IP AUTOMÁTICAMENTE si no está detectada
                if not self.ip_detectada:
                    ip_auto = self._detectar_ip(texto)
                    if ip_auto:
                        self.ip_detectada = ip_auto
                        print(f"[DEBUG] IP detectada automáticamente: {ip_auto.get('nombre', '')}")
                
                # Construir contexto de IP si se detectó - AHORA CON INFO DETALLADA
                ip_context = ""
                if self.ip_detectada:
                    ip_key = self.ip_detectada.get('key', '').lower()
                    ip_nombre = self.ip_detectada.get('nombre', '')
                    
                    # Obtener contexto detallado del universo si existe
                    universe_info = IP_UNIVERSE_CONTEXT.get(ip_key, "")
                    
                    if universe_info:
                        ip_context = f"""
═══════════════════════════════════════════════════════════════════════════════
CONTEXTO DEL UNIVERSO DETECTADO: {ip_nombre}
═══════════════════════════════════════════════════════════════════════════════

{universe_info}

INSTRUCCIONES ESPECIALES:
- USA la información anterior para identificar correctamente a los personajes
- Si el guion menciona "Naruto", es Naruto Uzumaki con todas sus características visuales
- Incluye los rasgos distintivos del universo en cada CHARACTER DNA
- Los personajes deben verse como en el anime/manga original
═══════════════════════════════════════════════════════════════════════════════
"""
                    else:
                        ip_context = f"\nIMPORTANTE: Este guion está basado en {ip_nombre}. Usa el estilo visual característico de esta franquicia.\n"

                prompt = f"""Analiza este guion y extrae TODOS los elementos visuales importantes para crear CHARACTER DNA DETALLADO.

OBJETIVO: Crear descripciones visuales ESPECÍFICAS para que cada elemento se vea IGUAL en todos los clips donde aparece.

IMPORTANTE: CHARACTER DNA incluye PERSONAS + OBJETOS + LUGARES clave. Todo lo visual importante.

1. CHARACTER DNA - Para CADA elemento importante (formato [Nombre] - descripción):

EJEMPLO PARA PERSONAS:
[Marta] - Adult woman, early 30s, shoulder-length wavy brown hair, warm brown eyes, gentle oval face, wearing cream-colored knit sweater, dark blue jeans, brown leather boots, delicate hands, soft melancholic smile

EJEMPLO PARA OBJETOS:
[Reloj_de_Bolsillo] - Antique gold pocket watch, Victorian design, intricate floral engravings on cover, white enamel face with black Roman numerals, hands frozen at 3:15, aged golden patina, brown leather chain, fits in palm

EJEMPLO PARA LUGARES:
[Desvan] - Old dusty attic, slanted wooden beams covered in spider webs, cardboard boxes stacked high, antique furniture draped in white sheets, single hanging lightbulb casting warm yellow light, creaking wooden floorboards

EJEMPLO PARA PRESENCIAS:
[Abuelo_Ghost] - Elderly man presence, 70s, invisible but implied through pipe tobacco and mint scent, warm paternal energy, gentle protective aura, wisdom-filled voice with slight rasp from age

REGLAS:
- Incluye TODOS los elementos visuales importantes del guion
- PERSONAS: ropa específica (colores), pelo, edad, expresión, rasgos
- OBJETOS: materiales, colores, tamaño, textura, detalles únicos
- LUGARES: arquitectura, iluminación, atmósfera, detalles visuales
- PRESENCIAS: cómo se manifiestan visualmente o sensorialmente
- SIN [N/A] - inventa detalles visuales coherentes con el contexto
- Formato: [Nombre_Descriptivo] - descripción visual detallada

2. ESCENARIOS ADICIONALES (si hay lugares secundarios no cubiertos en DNA)

3. ESTILO VISUAL recomendado

4. TONO EMOCIONAL
{ip_context}
GUION:
---
{texto}
---

Responde con CHARACTER DNA DETALLADO y VISUAL, sin campos vacíos ni [N/A]."""

                resultado = self._llamar_api_ia(SYSTEM_PROMPT_ANALISIS, prompt)

                if resultado:
                    self.analisis_resultado = resultado

                    # Extraer CHARACTER DNA y ESCENARIOS automáticamente
                    dna_extraido = self._extraer_character_dna(resultado)
                    escenarios_extraidos = self._extraer_escenarios(resultado)
                    
                    # Combinar CHARACTER DNA + ESCENARIOS
                    dna_completo = dna_extraido
                    if escenarios_extraidos:
                        dna_completo += "\n\n" + escenarios_extraidos

                    # Actualizar UI de forma segura
                    def mostrar_resultado(res=resultado, dna=dna_completo):
                        try:
                            self._mostrar_analisis(res, dna)
                        except Exception:
                            pass
                    self.root.after(0, mostrar_resultado)
                else:
                    def mostrar_error_analisis():
                        try:
                            if hasattr(self, 'lbl_estado_dna') and self.lbl_estado_dna.winfo_exists():
                                self.lbl_estado_dna.configure(text="❌ Error en análisis", text_color=COLORS["red"])
                        except Exception:
                            pass
                    self.root.after(0, mostrar_error_analisis)

            except Exception as e:
                error_txt = str(e)[:30]
                def mostrar_excepcion(msg=error_txt):
                    try:
                        if hasattr(self, 'lbl_estado_dna') and self.lbl_estado_dna.winfo_exists():
                            self.lbl_estado_dna.configure(text=f"❌ Error: {msg}", text_color=COLORS["red"])
                    except Exception:
                        pass
                self.root.after(0, mostrar_excepcion)

            def habilitar_boton():
                try:
                    if hasattr(self, 'btn_analizar') and self.btn_analizar.winfo_exists():
                        self.btn_analizar.configure(state="normal")
                except Exception:
                    pass
            self.root.after(0, habilitar_boton)

        threading.Thread(target=analizar_thread, daemon=True).start()

    def _extraer_character_dna(self, texto_analisis: str) -> str:
        """Extrae CHARACTER_DNA del análisis - versión simplificada y robusta."""
        import re
        
        resultado = []
        capturando = False
        
        for linea in texto_analisis.split('\n'):
            linea_limpia = linea.strip()
            
            # Detectar inicio (cualquier variante de CHARACTER DNA)
            if 'CHARACTER DNA' in linea_limpia.upper():
                capturando = True
                print(f"[DEBUG] Inicio DNA detectado: {linea_limpia}")
                continue
            
            # Detectar fin (ESCENARIOS ADICIONALES, ESTILO, etc)
            if capturando and linea_limpia.startswith('##') and 'CHARACTER' not in linea_limpia.upper():
                print(f"[DEBUG] Fin DNA detectado: {linea_limpia}")
                break
            
            # Capturar líneas con formato [Nombre] - descripción
            if capturando and linea_limpia.startswith('[') and '] -' in linea_limpia:
                match = re.match(r'\[([^\]]+)\]\s*-\s*(.+)', linea_limpia)
                if match:
                    nombre = match.group(1)
                    descripcion = match.group(2)
                    
                    # TODO: Clasificar como LOCATION si es claramente un lugar
                    # Por ahora todo es CHARACTER_DNA para compatibilidad
                    tipo = "CHARACTER_DNA"
                    
                    resultado.append(f"{tipo}: {nombre}, {descripcion}")
                    print(f"[DEBUG] Extraído: {tipo}: {nombre}")
        
        texto_final = '\n\n'.join(resultado)
        print(f"[DEBUG] Total extraído: {len(resultado)} elementos")
        return texto_final

    def _extraer_escenarios(self, texto_analisis: str) -> str:
        """Extrae ESCENARIOS del análisis - ya capturados por _extraer_character_dna."""
        # Los lugares ya se capturan como LOCATION: en _extraer_character_dna
        # Esta función retorna vacío para evitar duplicados
        print(f"[DEBUG] ESCENARIOS: ya incluidos en CHARACTER DNA como LOCATION")
        return ""


    def _mostrar_analisis(self, resultado: str, dna_extraido: str):
        """Muestra los resultados del análisis en la UI."""
        # Proteger contra widgets destruidos
        try:
            if not hasattr(self, 'analisis_expandible') or not self.analisis_expandible.winfo_exists():
                return
        except Exception:
            return

        try:
            # Mostrar panel de análisis
            self.analisis_expandible.pack(fill="x", padx=20, pady=5)

            # Insertar resultado
            if hasattr(self, 'txt_analisis') and self.txt_analisis.winfo_exists():
                self.txt_analisis.delete("1.0", "end")
                self.txt_analisis.insert("1.0", resultado)

            # Actualizar CHARACTER DNA si se extrajo
            if dna_extraido:
                # Contar cuántos elementos se extrajeron
                num_chars = dna_extraido.count('CHARACTER_DNA:')
                num_locs = dna_extraido.count('LOCATION:')
                num_total = num_chars + num_locs
                print(f"[DEBUG] DNA a insertar: {num_chars} personajes/objetos + {num_locs} escenarios")
                print(f"[DEBUG] Primeros 500 caracteres: {dna_extraido[:500]}")
                
                if hasattr(self, 'txt_dna') and self.txt_dna.winfo_exists():
                    print(f"[DEBUG] Widget txt_dna existe, actualizando...")
                    self.txt_dna.delete("1.0", "end")
                    self.txt_dna.insert("1.0", dna_extraido)
                    # Verificar que se insertó
                    contenido_actual = self.txt_dna.get("1.0", "end").strip()
                    print(f"[DEBUG] Contenido insertado, primeros 200 chars: {contenido_actual[:200]}")
                else:
                    print(f"[DEBUG] ERROR: Widget txt_dna NO existe")
                    
                if hasattr(self, 'character_dna'):
                    self.character_dna.set(dna_extraido)
                if hasattr(self, 'lbl_estado_dna') and self.lbl_estado_dna.winfo_exists():
                    # Mensaje según lo que se extrajo
                    if num_locs > 0:
                        msg = f"✅ DNA extraído ({num_chars} personajes + {num_locs} lugares)"
                    else:
                        msg = f"✅ DNA extraído ({num_total} elementos)"
                    self.lbl_estado_dna.configure(text=msg, text_color=COLORS["green"])
            else:
                # Si NO se extrajo DNA de la IA, generar automáticamente con detección de género
                guion_completo = self.txt_guion.get("1.0", "end").strip()
                dna_fallback = self._construir_character_dna_fallback(guion_completo)
                
                if hasattr(self, 'txt_dna') and self.txt_dna.winfo_exists():
                    self.txt_dna.delete("1.0", "end")
                    self.txt_dna.insert("1.0", dna_fallback)
                if hasattr(self, 'character_dna'):
                    self.character_dna.set(dna_fallback)
                if hasattr(self, 'lbl_estado_dna') and self.lbl_estado_dna.winfo_exists():
                    self.lbl_estado_dna.configure(text="✅ DNA generado automáticamente (revisa género)", text_color=COLORS["cyan"])

            # Aplicar estilo de IP si se detectó
            if self.ip_detectada:
                self._aplicar_estilo_ip()
        except Exception:
            pass  # Widget destruido, ignorar

    def _aplicar_estilo_ip(self):
        """Aplica el estilo de la IP detectada."""
        if not self.ip_detectada:
            return

        ip = self.ip_detectada
        categoria = ip.get("categoria", "anime")
        estilo = ip.get("estilo", "shonen")
        nombre_ip = ip.get("nombre", "")

        # Actualizar categoría y estilo si existen
        if hasattr(self, 'categoria_estilo'):
            self.categoria_estilo.set(categoria)
        
        # Configurar el universo automáticamente
        if hasattr(self, 'universo') and nombre_ip:
            self.universo.set(nombre_ip)
            print(f"[DEBUG] Universo configurado automáticamente: {nombre_ip}")

    def _llamar_api_ia(self, system_prompt: str, user_prompt: str) -> Optional[str]:
        """Llama a la API de IA (Claude o DeepSeek)."""
        try:
            api_key = None
            api_url = None
            model = None

            if not STANDALONE:
                api_key = get_claude_key()
                if api_key:
                    api_url = "https://api.anthropic.com/v1/messages"
                    model = "claude-sonnet-4-20250514"
                else:
                    api_key = get_deepseek_key()
                    if api_key:
                        api_url = "https://api.deepseek.com/v1/chat/completions"
                        model = "deepseek-chat"

            if not api_key:
                return None

            if "anthropic" in api_url:
                headers = {
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json"
                }
                data = {
                    "model": model,
                    "max_tokens": 2000,
                    "system": system_prompt,
                    "messages": [{"role": "user", "content": user_prompt}]
                }
            else:
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
                data = {
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "max_tokens": 2000
                }

            response = requests.post(api_url, headers=headers, json=data, timeout=60)

            if response.status_code == 200:
                result = response.json()
                if "anthropic" in api_url:
                    return result["content"][0]["text"]
                else:
                    return result["choices"][0]["message"]["content"]

            return None

        except Exception as e:
            print(f"Error API: {e}")
            return None

    def _ir_a_paso_4(self):
        """Guarda el guion y CHARACTER DNA, va al paso 4."""
        self.guion_text = self.txt_guion.get("1.0", "end").strip()
        
        # Guardar CHARACTER DNA
        dna_text = self.txt_dna.get("1.0", "end").strip()
        
        # Si es el DNA genérico por defecto, reemplazar con detección automática
        dna_generico_male = "CHARACTER_DNA: [Nombre], male, 30s, caucasian, athletic build, short brown hair, blue eyes, determined expression, dark jacket, no accessories"
        dna_generico_generic = "CHARACTER_DNA: [GENERIC], male, 30s"
        
        if (not dna_text or 
            dna_text == dna_generico_male or 
            dna_generico_generic in dna_text or
            "[Nombre]" in dna_text or
            "[GENERIC]" in dna_text):
            
            # PRIMERO: intentar extraer del análisis completo si existe
            if hasattr(self, 'analisis_resultado') and self.analisis_resultado:
                print("[DEBUG] Extrayendo DNA del análisis existente...")
                dna_extraido = self._extraer_character_dna(self.analisis_resultado)
                escenarios_extraidos = self._extraer_escenarios(self.analisis_resultado)
                
                # Combinar CHARACTER DNA + ESCENARIOS
                dna_auto = dna_extraido
                if escenarios_extraidos:
                    dna_auto += "\n\n" + escenarios_extraidos
                
                if dna_auto:
                    print(f"[DEBUG] DNA extraído del análisis: {len(dna_auto)} caracteres")
                    # Actualizar el campo de texto
                    self.txt_dna.delete("1.0", "end")
                    self.txt_dna.insert("1.0", dna_auto)
                    dna_text = dna_auto
                    
                    # Contar elementos
                    num_chars = dna_auto.count('CHARACTER_DNA:')
                    num_locs = dna_auto.count('LOCATION:')
                    
                    # Notificar al usuario
                    if num_locs > 0:
                        msg = f"✅ DNA extraído del análisis ({num_chars} personajes + {num_locs} lugares)"
                    else:
                        msg = f"✅ DNA extraído del análisis ({num_chars} elementos)"
                    self.lbl_estado_dna.configure(text=msg, text_color=COLORS["green"])
                else:
                    # Fallback si no se pudo extraer
                    print("[DEBUG] No se pudo extraer DNA del análisis, usando fallback...")
                    dna_auto = self._construir_character_dna_fallback(self.guion_text)
                    self.txt_dna.delete("1.0", "end")
                    self.txt_dna.insert("1.0", dna_auto)
                    dna_text = dna_auto
                    self.lbl_estado_dna.configure(
                        text="✅ DNA generado automáticamente (género detectado)", 
                        text_color=COLORS["cyan"]
                    )
            else:
                # No hay análisis, usar fallback simple
                print("[DEBUG] No hay análisis guardado, generando DNA básico...")
                dna_auto = self._construir_character_dna_fallback(self.guion_text)
                
                # Actualizar el campo de texto
                self.txt_dna.delete("1.0", "end")
                self.txt_dna.insert("1.0", dna_auto)
                dna_text = dna_auto
                
                # Notificar al usuario
                self.lbl_estado_dna.configure(
                    text="✅ DNA generado automáticamente (género detectado)", 
                    text_color=COLORS["cyan"]
                )
        
        self.character_dna.set(dna_text)
        self._mostrar_paso(4)
        self._actualizar_opciones_clips()

    # ========================================================================
    # PASO 4: CANTIDAD DE CLIPS
    # ========================================================================

    def _crear_paso_4(self):
        """Paso 4: Elegir cantidad de clips."""
        self.paso4_frame = ctk.CTkFrame(self.steps_container, fg_color="transparent")

        # Título
        ctk.CTkLabel(
            self.paso4_frame,
            text="¿Cuántos clips quieres generar?",
            font=FONTS["subtitle"],
            text_color=COLORS["text"]
        ).pack(pady=(20, 10))

        # Info de duración
        self.lbl_duracion_p4 = ctk.CTkLabel(
            self.paso4_frame,
            text="Duración del audio: ~30s",
            font=FONTS["body"],
            text_color=COLORS["yellow"]
        )
        self.lbl_duracion_p4.pack(pady=(0, 20))

        # Opciones de clips
        self.clips_options_frame = ctk.CTkFrame(self.paso4_frame, fg_color="transparent")
        self.clips_options_frame.pack(pady=10)

        # Se llenan dinámicamente en _actualizar_opciones_clips

        # === ENTRADA MANUAL DE CLIPS (v2.0) ===
        manual_frame = ctk.CTkFrame(self.paso4_frame, fg_color="transparent")
        manual_frame.pack(pady=(10, 5))
        
        ctk.CTkLabel(
            manual_frame,
            text="O escribe el número exacto:",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        ).pack(side="left", padx=(0, 10))
        
        self.clips_manual_entry = ctk.CTkEntry(
            manual_frame,
            width=60,
            height=35,
            font=FONTS["body"],
            fg_color=COLORS["bg_card"],
            border_color=COLORS["border"],
            text_color=COLORS["text"],
            placeholder_text="15"
        )
        self.clips_manual_entry.pack(side="left", padx=5)
        
        def aplicar_clips_manual():
            try:
                valor = int(self.clips_manual_entry.get())
                if 2 <= valor <= 100:
                    self.num_clips.set(valor)
                    self._actualizar_cards_clips(self.clips_options_frame, valor)
                    self.clips_manual_entry.configure(border_color=COLORS["cyan"])
                else:
                    self.clips_manual_entry.configure(border_color=COLORS["red"])
            except ValueError:
                self.clips_manual_entry.configure(border_color=COLORS["red"])
        
        ctk.CTkButton(
            manual_frame,
            text="Aplicar",
            font=FONTS["small"],
            fg_color=COLORS["cyan"],
            hover_color=COLORS["primary"],
            corner_radius=8,
            height=35,
            width=70,
            command=aplicar_clips_manual
        ).pack(side="left", padx=5)

        # Explicación
        info_frame = ctk.CTkFrame(self.paso4_frame, fg_color=COLORS["bg_card"], corner_radius=10)
        info_frame.pack(fill="x", padx=20, pady=20)

        info_inner = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_inner.pack(padx=15, pady=15)

        ctk.CTkLabel(
            info_inner,
            text="[?] Cuantos clips elegir?",
            font=FONTS["body_bold"],
            text_color=COLORS["cyan"]
        ).pack(anchor="w")

        self.lbl_info_clips = ctk.CTkLabel(
            info_inner,
            text="VEO 3.1: clips de ~4s | SORA 2: clips de ~10s\n" +
                 "• 3 frases/clip = Compacto (combina varias frases)\n" +
                 "• 2 frases/clip = Balanceado ⭐\n" +
                 "• 1 frase/clip = Detallado (1 acción por clip)\n" +
                 "• Granular = Subdivide frases (máximo detalle)",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            justify="left"
        )
        self.lbl_info_clips.pack(anchor="w", pady=(5, 0))

        # Navegación
        nav_frame = ctk.CTkFrame(self.paso4_frame, fg_color="transparent")
        nav_frame.pack(pady=30)

        ctk.CTkButton(
            nav_frame,
            text="← Atrás",
            font=FONTS["body"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=10,
            height=45,
            width=120,
            command=lambda: self._mostrar_paso(3)
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            nav_frame,
            text="Siguiente →",
            font=FONTS["body_bold"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            corner_radius=10,
            height=45,
            width=200,
            command=lambda: self._mostrar_paso(5)
        ).pack(side="left", padx=10)

    def _actualizar_opciones_clips(self):
        """Actualiza las opciones de clips DINAMICAMENTE segun guion y provider."""
        # Limpiar opciones anteriores
        for widget in self.clips_options_frame.winfo_children():
            widget.destroy()

        duracion = self.duracion_estimada.get()
        provider = self.provider.get()

        # Obtener longitud del guion
        guion = getattr(self, 'guion_text', '')
        palabras = len(guion.split()) if guion else 0
        
        # Contar frases (oraciones) - separadas por . ! ?
        import re
        frases = re.split(r'[.!?]+', guion) if guion else []
        frases = [f.strip() for f in frases if f.strip() and len(f.strip()) > 10]  # Filtrar frases muy cortas
        num_frases = len(frases)
        
        # Resetear etiquetas de opciones
        self._clip_option_labels = None
        
        # Ajustar segun provider (v3.0 - lógica diferenciada)
        if provider == "sora2":
            duracion_clip_base = 10
            # SORA: clips más largos (10s) → MENOS clips necesarios
            # Regla: ~1 clip cada 2-3 frases (agrupa múltiples acciones)
            clips_recomendados = max(2, (num_frases + 1) // 2)  # Divide frases/2
            
            # Opciones SORA: clips_base, +1, +2, +3
            clip_options = [
                max(2, clips_recomendados),
                max(2, clips_recomendados + 1),
                max(2, clips_recomendados + 2),
                max(2, clips_recomendados + 3)
            ]
            self.lbl_duracion_p4.configure(
                text=f"Audio: ~{duracion}s | Guion: {num_frases} frases | SORA 2 (10s/clip)"
            )
        else:
            duracion_clip_base = 4
            # VEO 3.1 v3.0 - Opciones por "FRASES POR ESCENA" (más intuitivo)
            # 
            # Opciones:
            #   - 3 frases/escena = compacto (menos clips)
            #   - 2 frases/escena = balanceado
            #   - 1 frase/escena = detallado (1 clip por frase)
            #   - 0.5 frases/escena = granular (subdivide frases)
            
            # Calcular clips para cada opción
            clips_3_frases = max(4, (num_frases + 2) // 3)  # 33 frases → 11 clips
            clips_2_frases = max(4, (num_frases + 1) // 2)  # 33 frases → 17 clips
            clips_1_frase = max(4, num_frases)              # 33 frases → 33 clips
            clips_granular = max(4, int(num_frases * 1.5))  # 33 frases → 50 clips
            
            # El recomendado es 2 frases por escena (balanceado)
            clips_recomendados = clips_2_frases
            
            clip_options = [
                clips_3_frases,   # Compacto
                clips_2_frases,   # Balanceado (recomendado)
                clips_1_frase,    # Detallado
                clips_granular    # Granular
            ]
            
            # Guardar etiquetas para las cards
            self._clip_option_labels = [
                "3 frases/clip",
                "2 frases/clip", 
                "1 frase/clip",
                "Granular"
            ]
            
            self.lbl_duracion_p4.configure(
                text=f"Audio: ~{duracion}s | Guion: {num_frases} frases | VEO 3.1 (4s/clip)"
            )

        default_clips = clips_recomendados

        # Calcular opciones de clips
        opciones = []
        
        # Usar etiquetas específicas si están disponibles (VEO v3.0)
        labels = getattr(self, '_clip_option_labels', None)
        
        for i, n_clips in enumerate(clip_options):
            duracion_total = n_clips * duracion_clip_base
            cobertura = min(100, (duracion_total / duracion) * 100) if duracion > 0 else 100

            # Usar etiqueta específica si existe, sino generar automática
            if labels and i < len(labels):
                nivel = labels[i]
                if n_clips == clips_recomendados:
                    nivel += " ⭐"
            elif n_clips == clips_recomendados:
                nivel = "RECOMENDADO"
            elif cobertura >= 100:
                nivel = "Cobertura completa"
            elif cobertura >= 80:
                nivel = "Buena cobertura"
            else:
                nivel = "Cobertura basica"

            opciones.append({
                "clips": n_clips,
                "duracion": f"~{duracion_clip_base}s c/u",
                "nivel": nivel,
                "cobertura": f"{cobertura:.0f}%"
            })

        # Crear cards
        for i, opt in enumerate(opciones[:4]):  # Maximo 4 opciones
            card = self._crear_card_clips(
                self.clips_options_frame,
                clips=opt["clips"],
                duracion=opt["duracion"],
                nivel=opt["nivel"],
                default=opt["clips"] == default_clips
            )
            card.pack(side="left", padx=10)

        # Setear default al recomendado
        self.num_clips.set(default_clips)

    def _crear_card_clips(self, parent, clips, duracion, nivel, default=False):
        """Crea card de seleccion de clips."""
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["bg_light"] if default else COLORS["bg_card"],
            corner_radius=12,
            border_width=2,
            border_color=COLORS["cyan"] if default else COLORS["border"],
            width=140,
            height=120
        )
        card.pack_propagate(False)

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(expand=True, pady=10)

        ctk.CTkLabel(content, text=f"{clips}", font=("Segoe UI", 28, "bold"), text_color=COLORS["cyan"]).pack()
        ctk.CTkLabel(content, text="clips", font=FONTS["small"], text_color=COLORS["text"]).pack()
        ctk.CTkLabel(content, text=duracion, font=FONTS["tiny"], text_color=COLORS["text_secondary"]).pack(pady=(5, 0))
        ctk.CTkLabel(content, text=nivel, font=FONTS["tiny"], text_color=COLORS["yellow"]).pack()

        def on_click(event=None):
            self.num_clips.set(clips)
            self._actualizar_cards_clips(parent, clips)

        card.bind("<Button-1>", on_click)
        for child in card.winfo_children():
            child.bind("<Button-1>", on_click)
            for subchild in child.winfo_children():
                subchild.bind("<Button-1>", on_click)

        card.valor = clips

        return card

    def _actualizar_cards_clips(self, parent, valor_seleccionado):
        """Actualiza cards de clips."""
        for card in parent.winfo_children():
            if hasattr(card, 'valor'):
                if card.valor == valor_seleccionado:
                    card.configure(border_color=COLORS["cyan"], fg_color=COLORS["bg_light"])
                else:
                    card.configure(border_color=COLORS["border"], fg_color=COLORS["bg_card"])

    # ========================================================================
    # PASO 5: ESTILO VISUAL (CON CATEGORÍAS)
    # ========================================================================

    def _crear_paso_5(self):
        """Paso 5: Selección de estilo visual con categorías."""
        self.paso5_frame = ctk.CTkFrame(self.steps_container, fg_color="transparent")

        # Variables para categoría y estilo específico
        self.categoria_estilo = tk.StringVar(value="anime")
        self.estilo_especifico = tk.StringVar(value="shinkai")

        # Título
        ctk.CTkLabel(
            self.paso5_frame,
            text="Elige el estilo visual",
            font=FONTS["subtitle"],
            text_color=COLORS["text"]
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            self.paso5_frame,
            text="Primero la categoría, luego el estilo específico",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        ).pack(pady=(0, 15))

        # CATEGORÍAS
        cat_label = ctk.CTkLabel(
            self.paso5_frame,
            text="📁 CATEGORÍA",
            font=FONTS["body_bold"],
            text_color=COLORS["cyan"]
        )
        cat_label.pack(anchor="w", padx=30)

        categorias_frame = ctk.CTkFrame(self.paso5_frame, fg_color="transparent")
        categorias_frame.pack(pady=10, padx=20)

        # Crear 2 filas de categorías
        cat_row1 = ctk.CTkFrame(categorias_frame, fg_color="transparent")
        cat_row1.pack(pady=3)
        cat_row2 = ctk.CTkFrame(categorias_frame, fg_color="transparent")
        cat_row2.pack(pady=3)

        categorias_list = list(CATEGORIAS_ESTILOS.items())
        self.categoria_buttons = {}

        for i, (key, info) in enumerate(categorias_list[:4]):
            btn = self._crear_btn_categoria(cat_row1, key, info)
            btn.pack(side="left", padx=5)

        for i, (key, info) in enumerate(categorias_list[4:]):
            btn = self._crear_btn_categoria(cat_row2, key, info)
            btn.pack(side="left", padx=5)

        # ESTILOS ESPECÍFICOS
        ctk.CTkLabel(
            self.paso5_frame,
            text="🎨 ESTILO ESPECÍFICO",
            font=FONTS["body_bold"],
            text_color=COLORS["yellow"]
        ).pack(anchor="w", padx=30, pady=(15, 5))

        # Frame scrollable para estilos
        self.estilos_scroll = ctk.CTkScrollableFrame(
            self.paso5_frame,
            fg_color=COLORS["bg_medium"],
            corner_radius=10,
            height=150
        )
        self.estilos_scroll.pack(fill="x", padx=20, pady=5)

        # Preview del estilo seleccionado (ANTES de cargar estilos)
        self.preview_frame = ctk.CTkFrame(self.paso5_frame, fg_color=COLORS["bg_card"], corner_radius=10)
        self.preview_frame.pack(fill="x", padx=20, pady=10)

        preview_inner = ctk.CTkFrame(self.preview_frame, fg_color="transparent")
        preview_inner.pack(padx=15, pady=10, fill="x")

        ctk.CTkLabel(preview_inner, text="👁️ Preview:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.lbl_preview_estilo = ctk.CTkLabel(
            preview_inner,
            text="Makoto Shinkai style, photorealistic backgrounds...",
            font=FONTS["mono"],
            text_color=COLORS["cyan"],
            wraplength=800
        )
        self.lbl_preview_estilo.pack(anchor="w", pady=(5, 0))

        # Cargar estilos de la categoría inicial (DESPUÉS de crear preview)
        self._actualizar_estilos_categoria()

        # Navegación
        nav_frame = ctk.CTkFrame(self.paso5_frame, fg_color="transparent")
        nav_frame.pack(pady=20)

        ctk.CTkButton(
            nav_frame,
            text="← Atrás",
            font=FONTS["body"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=10,
            height=45,
            width=120,
            command=lambda: self._mostrar_paso(4)
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            nav_frame,
            text="🚀 GENERAR PROMPTS",
            font=FONTS["body_bold"],
            fg_color=COLORS["green"],
            hover_color="#16a34a",
            corner_radius=10,
            height=50,
            width=220,
            command=self._generar_prompts
        ).pack(side="left", padx=10)

    def _crear_btn_categoria(self, parent, key, info):
        """Crea botón de categoría."""
        btn = ctk.CTkButton(
            parent,
            text=f"{info['icono']} {info['nombre']}",
            font=FONTS["small"],
            fg_color=COLORS["bg_card"] if key != "anime" else COLORS["primary"],
            hover_color=COLORS["bg_hover"],
            corner_radius=8,
            height=35,
            width=130,
            command=lambda k=key: self._seleccionar_categoria(k)
        )
        self.categoria_buttons[key] = btn
        return btn

    def _seleccionar_categoria(self, categoria):
        """Selecciona una categoría y muestra sus estilos."""
        self.categoria_estilo.set(categoria)

        # Actualizar botones
        for key, btn in self.categoria_buttons.items():
            if key == categoria:
                btn.configure(fg_color=COLORS["primary"])
            else:
                btn.configure(fg_color=COLORS["bg_card"])

        # Actualizar estilos
        self._actualizar_estilos_categoria()

    def _actualizar_estilos_categoria(self):
        """Actualiza los estilos mostrados según la categoría."""
        # Limpiar estilos anteriores
        for widget in self.estilos_scroll.winfo_children():
            widget.destroy()

        categoria = self.categoria_estilo.get()
        cat_info = CATEGORIAS_ESTILOS.get(categoria, CATEGORIAS_ESTILOS["anime"])
        estilos = cat_info["estilos"]

        # Crear grid de estilos (3 por fila)
        row_frame = None
        self.estilo_buttons = {}

        for i, (key, prompt) in enumerate(estilos.items()):
            if i % 3 == 0:
                row_frame = ctk.CTkFrame(self.estilos_scroll, fg_color="transparent")
                row_frame.pack(fill="x", pady=2)

            # Nombre legible
            nombre = key.replace("_", " ").title()

            btn = ctk.CTkButton(
                row_frame,
                text=nombre,
                font=FONTS["small"],
                fg_color=COLORS["bg_card"],
                hover_color=COLORS["bg_hover"],
                corner_radius=8,
                height=32,
                width=180,
                command=lambda k=key, p=prompt: self._seleccionar_estilo(k, p)
            )
            btn.pack(side="left", padx=5, pady=2)
            self.estilo_buttons[key] = btn

        # Seleccionar el primero por defecto
        if estilos:
            primer_key = list(estilos.keys())[0]
            primer_prompt = estilos[primer_key]
            self._seleccionar_estilo(primer_key, primer_prompt)

    def _seleccionar_estilo(self, estilo_key, prompt_style):
        """Selecciona un estilo específico."""
        self.estilo_especifico.set(estilo_key)
        self.estilo.set(prompt_style)  # Guardamos el prompt completo

        # Actualizar botones
        for key, btn in self.estilo_buttons.items():
            if key == estilo_key:
                btn.configure(fg_color=COLORS["cyan"], text_color=COLORS["bg_dark"])
            else:
                btn.configure(fg_color=COLORS["bg_card"], text_color=COLORS["text"])

        # Actualizar preview
        preview_text = prompt_style[:120] + "..." if len(prompt_style) > 120 else prompt_style
        self.lbl_preview_estilo.configure(text=preview_text)

    # ========================================================================
    # PASO 6: RESULTADOS
    # ========================================================================

    def _crear_paso_6(self):
        """Paso 6: Resultados y gestión de fallos."""
        self.paso6_frame = ctk.CTkFrame(self.steps_container, fg_color="transparent")

        # Título
        ctk.CTkLabel(
            self.paso6_frame,
            text="Prompts Generados",
            font=FONTS["subtitle"],
            text_color=COLORS["text"]
        ).pack(pady=(20, 10))

        # Estado
        self.lbl_estado_gen = ctk.CTkLabel(
            self.paso6_frame,
            text="Generando...",
            font=FONTS["body"],
            text_color=COLORS["yellow"]
        )
        self.lbl_estado_gen.pack(pady=(0, 15))

        # Lista de escenas
        self.escenas_scroll = ctk.CTkScrollableFrame(
            self.paso6_frame,
            fg_color=COLORS["bg_medium"],
            corner_radius=10,
            height=350
        )
        self.escenas_scroll.pack(fill="x", padx=20, pady=10)

        # Resumen
        self.resumen_frame = ctk.CTkFrame(self.paso6_frame, fg_color=COLORS["bg_card"], corner_radius=10)
        self.resumen_frame.pack(fill="x", padx=20, pady=10)

        resumen_inner = ctk.CTkFrame(self.resumen_frame, fg_color="transparent")
        resumen_inner.pack(padx=15, pady=15, fill="x")

        self.lbl_resumen = ctk.CTkLabel(
            resumen_inner,
            text="Resumen: --",
            font=FONTS["body"],
            text_color=COLORS["text"]
        )
        self.lbl_resumen.pack(anchor="w")

        # Botones de acción
        acciones_frame = ctk.CTkFrame(self.paso6_frame, fg_color="transparent")
        acciones_frame.pack(pady=20)

        ctk.CTkButton(
            acciones_frame,
            text="← Volver a editar",
            font=FONTS["body"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=10,
            height=45,
            width=150,
            command=lambda: self._mostrar_paso(3)
        ).pack(side="left", padx=5)

        self.btn_reintentar = ctk.CTkButton(
            acciones_frame,
            text="🔄 Reintentar fallidos",
            font=FONTS["body"],
            fg_color=COLORS["orange"],
            hover_color="#fb923c",
            corner_radius=10,
            height=45,
            width=180,
            command=self._reintentar_fallidos,
            state="disabled"
        )
        self.btn_reintentar.pack(side="left", padx=5)

        ctk.CTkButton(
            acciones_frame,
            text="📥 Exportar JSON",
            font=FONTS["body"],
            fg_color=COLORS["cyan"],
            hover_color="#0ea5e9",
            text_color=COLORS["bg_dark"],
            corner_radius=10,
            height=45,
            width=150,
            command=self._exportar_json
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            acciones_frame,
            text="🎬 Ir a Browser Bot",
            font=FONTS["body_bold"],
            fg_color=COLORS["green"],
            hover_color="#16a34a",
            corner_radius=10,
            height=45,
            width=180,
            command=self._ir_a_browser_bot
        ).pack(side="left", padx=5)

    # ========================================================================
    # GENERACIÓN DE PROMPTS
    # ========================================================================

    def _generar_prompts(self):
        """Genera los prompts usando IA."""
        self._mostrar_paso(6)
        self.lbl_estado_gen.configure(text="⏳ Generando prompts...", text_color=COLORS["yellow"])

        # Limpiar lista anterior
        for widget in self.escenas_scroll.winfo_children():
            widget.destroy()

        self.escenas_generadas = []
        self.escenas_fallidas = []

        # Obtener configuración
        n_clips = self.num_clips.get()
        estilo_prompt = self.estilo.get()  # Ahora contiene el prompt completo del estilo
        categoria = self.categoria_estilo.get()
        estilo_especifico = self.estilo_especifico.get()
        plataforma = self.plataforma.get()
        plataforma_info = PLATAFORMAS.get(plataforma, PLATAFORMAS["youtube"])

        # Crear objeto de estilo compatible
        estilo_info = {
            "nombre": estilo_especifico,
            "prompt_style": estilo_prompt,
            "categoria": categoria
        }

        def generar_thread():
            try:
                # Dividir guion en frases
                frases = re.split(r'[.!?]+', self.guion_text)
                frases = [f.strip() for f in frases if f.strip() and len(f.strip()) > 5]

                # ═══════════════════════════════════════════════════════════════
                # DISTRIBUCION EQUITATIVA POR PALABRAS (no por frases)
                # ═══════════════════════════════════════════════════════════════

                # Calcular palabras por frase
                frases_con_palabras = [(f, len(f.split())) for f in frases]
                total_palabras = sum(p for _, p in frases_con_palabras)
                palabras_por_escena = max(10, total_palabras // n_clips)

                escenas_texto = []
                escena_actual = []
                palabras_escena_actual = 0

                for frase, num_palabras in frases_con_palabras:
                    # Si agregar esta frase excede el limite Y ya tenemos contenido
                    if palabras_escena_actual + num_palabras > palabras_por_escena * 1.3 and escena_actual:
                        # Guardar escena actual y empezar nueva
                        escenas_texto.append(" ".join(escena_actual))
                        escena_actual = [frase]
                        palabras_escena_actual = num_palabras
                    else:
                        # Agregar frase a escena actual
                        escena_actual.append(frase)
                        palabras_escena_actual += num_palabras

                # No olvidar la ultima escena
                if escena_actual:
                    escenas_texto.append(" ".join(escena_actual))

                # Ajustar si tenemos menos escenas que clips pedidos
                while len(escenas_texto) < n_clips and len(escenas_texto) > 0:
                    # Buscar la escena mas larga y dividirla
                    idx_mas_larga = max(range(len(escenas_texto)), key=lambda i: len(escenas_texto[i].split()))
                    escena_larga = escenas_texto[idx_mas_larga]
                    
                    # v2.0 - Buscar punto de corte NATURAL (comas, conjunciones)
                    # Intentar dividir por puntos naturales primero
                    puntos_corte_naturales = [", ", ". ", " y ", " pero ", " aunque ", " mientras "]
                    dividido = False
                    
                    for separador in puntos_corte_naturales:
                        if separador in escena_larga:
                            # Encontrar el separador más cercano a la mitad
                            partes = escena_larga.split(separador)
                            if len(partes) >= 2:
                                # Calcular mitad ideal
                                total_chars = len(escena_larga)
                                mitad_chars = total_chars // 2
                                
                                # Buscar la división más cercana a la mitad
                                mejor_idx = 0
                                mejor_dist = float('inf')
                                chars_acumulados = 0
                                
                                for idx, parte in enumerate(partes[:-1]):
                                    chars_acumulados += len(parte) + len(separador)
                                    dist = abs(chars_acumulados - mitad_chars)
                                    if dist < mejor_dist:
                                        mejor_dist = dist
                                        mejor_idx = idx
                                
                                # Dividir en ese punto
                                primera_mitad = separador.join(partes[:mejor_idx+1])
                                segunda_mitad = separador.join(partes[mejor_idx+1:])
                                
                                if primera_mitad.strip() and segunda_mitad.strip():
                                    escenas_texto[idx_mas_larga] = primera_mitad.strip()
                                    escenas_texto.insert(idx_mas_larga + 1, segunda_mitad.strip())
                                    dividido = True
                                    break
                    
                    # Si no encontró punto natural, dividir por mitad de palabras (fallback)
                    if not dividido:
                        palabras = escena_larga.split()
                        mitad = len(palabras) // 2
                        escenas_texto[idx_mas_larga] = " ".join(palabras[:mitad])
                        escenas_texto.insert(idx_mas_larga + 1, " ".join(palabras[mitad:]))

                # Ajustar si tenemos mas escenas que clips pedidos
                while len(escenas_texto) > n_clips:
                    # Buscar las dos escenas mas cortas consecutivas y combinarlas
                    min_combined = float('inf')
                    idx_combinar = 0
                    for i in range(len(escenas_texto) - 1):
                        combined_len = len(escenas_texto[i].split()) + len(escenas_texto[i+1].split())
                        if combined_len < min_combined:
                            min_combined = combined_len
                            idx_combinar = i
                    escenas_texto[idx_combinar] = escenas_texto[idx_combinar] + " " + escenas_texto[idx_combinar + 1]
                    escenas_texto.pop(idx_combinar + 1)

                # Log de distribucion para debug
                logger.info(f"Distribucion de escenas ({n_clips} clips, {total_palabras} palabras total):")
                for i, txt in enumerate(escenas_texto):
                    logger.info(f"  Escena {i+1}: {len(txt.split())} palabras")

                # Helper para actualizar UI de forma segura
                def safe_update_ui(widget_name, **kwargs):
                    def update():
                        try:
                            widget = getattr(self, widget_name, None)
                            if widget and widget.winfo_exists():
                                widget.configure(**kwargs)
                        except Exception:
                            pass
                    return update

                # Generar prompt para cada escena
                for i, texto_es in enumerate(escenas_texto):
                    escena_num = i + 1

                    # Actualizar UI de forma segura
                    self.root.after(0, safe_update_ui('lbl_estado_gen',
                        text=f"⏳ Generando escena {escena_num}/{len(escenas_texto)}..."
                    ))

                    # Llamar a IA para generar prompt en inglés con contexto cinematográfico
                    # IMPORTANTE: Pasamos el guion COMPLETO para que la IA tenga contexto narrativo
                    prompt_en = self._generar_prompt_ia(
                        texto_es, estilo_info, plataforma_info,
                        escena_num=escena_num, total_escenas=len(escenas_texto),
                        guion_completo=self.guion_text
                    )

                    if prompt_en:
                        # Limpiar nombres censurados
                        prompt_en = self._limpiar_nombres(prompt_en)

                        escena = {
                            "index": escena_num,
                            "text_es": texto_es,
                            "prompt_en": prompt_en,
                            "video_prompt": prompt_en,
                            "status": "pending",
                            "error_reason": None
                        }
                        self.escenas_generadas.append(escena)

                        # Añadir a la UI
                        self.root.after(0, lambda e=escena: self._añadir_escena_ui(e, "success"))
                    else:
                        escena = {
                            "index": escena_num,
                            "text_es": texto_es,
                            "prompt_en": "",
                            "status": "error",
                            "error_reason": "Error generando prompt"
                        }
                        self.escenas_fallidas.append(escena)
                        self.root.after(0, lambda e=escena: self._añadir_escena_ui(e, "error"))

                # Finalizar
                self.root.after(0, self._finalizar_generacion)

            except Exception as ex:
                error_msg = str(ex)
                def mostrar_error(msg=error_msg):
                    try:
                        if hasattr(self, 'lbl_estado_gen') and self.lbl_estado_gen.winfo_exists():
                            self.lbl_estado_gen.configure(text=f"❌ Error: {msg}", text_color=COLORS["red"])
                    except Exception:
                        pass
                self.root.after(0, mostrar_error)

        threading.Thread(target=generar_thread, daemon=True).start()

    def _generar_prompt_ia(self, texto_es, estilo_info, plataforma_info, escena_num=1, total_escenas=1, guion_completo=""):
        """Llama a la IA para generar un prompt cinematográfico.
        
        v5.0 - ROUTING MODULAR: Detecta provider y llama al módulo correspondiente
        
        Args:
            texto_es: Segmento actual del guion para este clip
            estilo_info: Información del estilo visual
            plataforma_info: Info de la plataforma (aspect ratio, etc)
            escena_num: Número de escena actual (1-indexed)
            total_escenas: Total de escenas/clips
            guion_completo: El guion COMPLETO para contexto narrativo
        """
        try:
            # Detectar provider
            provider = self.provider.get() if hasattr(self, 'provider') else "veo3"
            print(f"[DEBUG] Provider seleccionado para routing: {provider}")
            
            # Obtener CHARACTER DNA
            character_dna = ""
            if hasattr(self, 'txt_dna'):
                character_dna = self.txt_dna.get("1.0", "end").strip()
            if not character_dna and hasattr(self, 'character_dna'):
                character_dna = self.character_dna.get()

            print(f"[DEBUG] CHARACTER DNA obtenido: {character_dna[:100]}..." if character_dna else "[DEBUG] CHARACTER DNA vacío")

            # ROUTING: Llamar al módulo correspondiente
            if provider == "sora2":
                print("[DEBUG] Routing a módulo prompts_sora.py")
                try:
                    from modules.prompts_sora import generar_prompt_sora_single
                    
                    # Preparar datos para SORA
                    resultado = generar_prompt_sora_single(
                        texto_es=texto_es,
                        estilo_info=estilo_info,
                        plataforma_info=plataforma_info,
                        escena_num=escena_num,
                        total_escenas=total_escenas,
                        guion_completo=guion_completo,
                        character_dna=character_dna,
                        ip_detectada=self.ip_detectada if hasattr(self, 'ip_detectada') else None
                    )
                    print(f"[DEBUG] Prompt SORA generado: {len(resultado)} caracteres")
                    return resultado
                except ImportError as ie:
                    print(f"[ERROR] No se pudo importar prompts_sora.py: {ie}")
                    return f"[ERROR] Módulo SORA no disponible: {ie}"
                except Exception as e:
                    print(f"[ERROR] Error ejecutando prompts_sora: {e}")
                    import traceback
                    traceback.print_exc()
                    return f"[ERROR SORA] {str(e)[:100]}"
            
            else:  # VEO 3
                print("[DEBUG] Routing a módulo prompts_veo.py")
                try:
                    from modules.prompts_veo import generar_prompt_veo_single
                    
                    # Obtener universo (prioridad: variable > ip_detectada)
                    universo_val = ""
                    if hasattr(self, 'universo') and self.universo.get():
                        universo_val = self.universo.get()
                    elif hasattr(self, 'ip_detectada') and self.ip_detectada:
                        universo_val = self.ip_detectada.get('nombre', '')
                    
                    # Preparar datos para VEO
                    resultado = generar_prompt_veo_single(
                        texto_es=texto_es,
                        estilo_info=estilo_info,
                        plataforma_info=plataforma_info,
                        escena_num=escena_num,
                        total_escenas=total_escenas,
                        guion_completo=guion_completo,
                        character_dna=character_dna,
                        ip_detectada=self.ip_detectada if hasattr(self, 'ip_detectada') else None,
                        universo=universo_val
                    )
                    print(f"[DEBUG] Prompt VEO generado: {len(resultado)} caracteres{' - Universo: ' + universo_val if universo_val else ''}")
                    return resultado
                        
                except ImportError as ie:
                    print(f"[ERROR] No se pudo importar prompts_veo.py: {ie}")
                    return f"[ERROR] Módulo VEO no disponible: {ie}"
                except Exception as e:
                    print(f"[ERROR] Error ejecutando prompts_veo: {e}")
                    import traceback
                    traceback.print_exc()
                    return f"[ERROR VEO] {str(e)[:100]}"

        except Exception as e:
            print(f"[ERROR] Excepción en routing: {e}")
            import traceback
            traceback.print_exc()
            return f"[ERROR: {str(e)[:50]}] Texto original: {texto_es[:150]}..."
        
        # FALLBACK ANTIGUO (mantener por compatibilidad temporal)
        # Este código SOLO se ejecuta si los imports fallan
        try:
            # Seleccionar POV apropiado según posición en la historia
            pov = self._seleccionar_pov(escena_num, total_escenas)

            # Seleccionar iluminación según IP o por defecto
            iluminacion = "heroico"
            if hasattr(self, 'ip_detectada') and self.ip_detectada:
                iluminacion = self.ip_detectada.get("iluminacion", "heroico")

            ilum_prompt = ILUMINACION_NARRATIVA.get(iluminacion, ILUMINACION_NARRATIVA.get("heroico", "heroic lighting"))

            # Intentar con API
            api_key = None
            api_url = None
            model = None

            if not STANDALONE:
                api_key = get_claude_key()
                if api_key:
                    api_url = "https://api.anthropic.com/v1/messages"
                    model = "claude-sonnet-4-20250514"
                else:
                    api_key = get_deepseek_key()
                    if api_key:
                        api_url = "https://api.deepseek.com/v1/chat/completions"
                        model = "deepseek-chat"

            if not api_key:
                # SIN API KEY = ERROR, no usar fallback roto
                print("[ERROR] No hay API key de Claude ni DeepSeek configurada")
                print("[ERROR] Ve a Ajustes y configura tu API key")
                return f"[ERROR] API key no configurada - Ve a Ajustes para configurar Claude o DeepSeek. Texto original: {texto_es[:100]}..."

            # Construir prompt completo
            dna_context = f"\nCHARACTER DNA:\n{character_dna}\n" if character_dna else ""

            # Detectar provider para ajustar instrucciones
            provider = self.provider.get() if hasattr(self, 'provider') else "veo3"
            print(f"[DEBUG] Provider seleccionado (fallback): {provider}")  # DEBUG

            if provider == "sora2":
                # =================================================================
                # SORA 2: Traducción LITERAL del guion - v2.0
                # =================================================================

                # 1. ANALIZAR CONCEPTOS del guion (determina estructura)
                analisis = self._analizar_conceptos_escena(texto_es)
                num_conceptos = analisis["num_conceptos"]
                timing_desc = analisis["timing_descripcion"]

                # 2. CONSTRUIR STYLE DNA
                style_dna = self._construir_style_dna(estilo_info)

                # 3. CHARACTER DNA + LOCATIONS (separar si hay LOCATION:)
                full_dna = character_dna.strip() if character_dna else ""
                if not full_dna:
                    full_dna = self._construir_character_dna_fallback(guion_completo)
                
                # Separar CHARACTER_DNA de LOCATION
                char_dna = ""
                location_dna = ""
                if full_dna:
                    lineas_char = [l for l in full_dna.split('\n') if 'CHARACTER_DNA:' in l]
                    lineas_loc = [l for l in full_dna.split('\n') if 'LOCATION:' in l]
                    char_dna = '\n'.join(lineas_char) if lineas_char else full_dna
                    location_dna = '\n'.join(lineas_loc) if lineas_loc else ""

                # 4. EXTRAER conceptos visuales obligatorios del texto
                conceptos_visuales = self._extraer_conceptos_visuales(texto_es)

                # 5. CONTEXTO: incluir guion completo para coherencia narrativa
                contexto_guion = ""
                if guion_completo and len(guion_completo) > 50:
                    # Dar contexto resumido del guion completo
                    contexto_guion = f"""
FULL SCRIPT CONTEXT (for narrative coherence):
This is clip {escena_num} of {total_escenas}. The complete narration is about:
"{guion_completo[:500]}{'...' if len(guion_completo) > 500 else ''}"
"""

                # 6. PROMPT v4.1 - OUTPUT LIMPIO (RESTAURADO)
                user_prompt = f"""Create video prompt for SORA 2 - Clip {escena_num}/{total_escenas} (10s)

NARRATION (Spanish): "{texto_es}"

AVAILABLE STYLE DNA:
{style_dna}

AVAILABLE CHARACTER DNA:
{char_dna if char_dna else "(none)"}

AVAILABLE LOCATION DNA:
{location_dna if location_dna else "(none)"}

═══════════════════════════════════════════════════════════════
INTERNAL PROCESS (do NOT show these steps in your output):

1. Translate Spanish words to English (reloj→watch, desván→attic, etc.)
2. Search translated words in CHARACTER/LOCATION DNA lists above
3. IF FOUND → copy COMPLETE description EXACTLY
4. IF NOT FOUND → DO NOT INVENT, skip that element

═══════════════════════════════════════════════════════════════
OUTPUT FORMAT (write ONLY this, nothing else):

STYLE DNA:
[Copy complete style DNA including palette from above]

CHARACTERS/OBJECTS IN THIS SCENE:
[List ONLY elements mentioned in narration, with COMPLETE descriptions from DNA]

Scene: [Describe setting using LOCATION DNA if place mentioned]

[0-3s]: [Specific action]
[3-7s]: [Specific action]
[7-10s]: [Specific action]

Camera: [Movement]
SFX: [Sounds]
NO TALKING, NO LIP SYNC, NO TEXT

═══════════════════════════════════════════════════════════════
RULES:
- Start with "STYLE DNA:" (complete with palette)
- Use ONLY elements from DNA lists that are mentioned in narration
- Copy descriptions EXACTLY (not generic versions)
- DO NOT invent elements not in DNA
- DO NOT show your translation/search process
- DO NOT write "STEP 1", "STEP 2", etc.
- DO NOT write "LEGO ASSEMBLY" or similar headers

Target: 200-250 words. This is clip {escena_num}/{total_escenas} - maintain consistency."""
            else:
                # VEO 3: Clips de 5 segundos - escenas simples y directas
                user_prompt = f"""Genera UN prompt en ingles para video {plataforma_info['aspect']} con esta escena:

TEXTO NARRATIVO: {texto_es}
{dna_context}
ESTILO VISUAL: {estilo_info['prompt_style']}
ENCUADRE/POV: {pov}
ILUMINACION: {ilum_prompt}

REGLAS:
1. Combina todos los elementos en UN prompt fluido
2. Incluye accion, ambiente, iluminacion
3. NO uses nombres de personas famosas reales
4. Usa el CHARACTER DNA para describir personajes
5. IMPORTANTE: Los personajes NO HABLAN - son escenas visuales con voz en off
6. Maximo 120 palabras
7. Termina con: NO TALKING, NO LIP SYNC, NO TEXT, NO LETTERS

Responde SOLO con el prompt en ingles."""

            # v3.1: 800 tokens para SORA2 (incluye DNA completo para consistencia)
            max_tokens = 800 if provider == "sora2" else 400

            # Seleccionar system prompt segun provider
            system_prompt = SYSTEM_PROMPT_SORA2 if provider == "sora2" else SYSTEM_PROMPT_PROMPTS

            if "anthropic" in api_url:
                headers = {
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json"
                }
                data = {
                    "model": model,
                    "max_tokens": max_tokens,
                    "system": system_prompt,
                    "messages": [{"role": "user", "content": user_prompt}]
                }
            else:
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
                data = {
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "max_tokens": max_tokens
                }

            response = requests.post(api_url, headers=headers, json=data, timeout=30)

            if response.status_code == 200:
                result = response.json()
                if "anthropic" in api_url:
                    return result["content"][0]["text"].strip()
                else:
                    return result["choices"][0]["message"]["content"].strip()
            else:
                # API falló - NO usar fallback roto, mostrar error
                error_msg = f"API Error {response.status_code}"
                try:
                    error_detail = response.json()
                    if "error" in error_detail:
                        error_msg = error_detail["error"].get("message", error_msg)
                except:
                    pass
                print(f"[ERROR] API respondió con error: {error_msg}")
                return f"[ERROR API: {error_msg}] Texto original: {texto_es[:150]}..."

        except Exception as e:
            # Excepción - NO usar fallback roto, mostrar error claro
            print(f"[ERROR] Excepción generando prompt: {e}")
            return f"[ERROR: {str(e)[:50]}] Texto original: {texto_es[:150]}..."

    def _seleccionar_pov(self, escena_num: int, total: int) -> str:
        """Selecciona el POV cinematográfico según la posición en la historia."""
        if not POVS_CINEMATOGRAFICOS:
            return "medium shot, cinematic framing"

        porcentaje = escena_num / total if total > 0 else 0.5

        # Lógica narrativa para POVs
        if escena_num == 1:
            pov_key = "establishing"  # Inicio: plano general
        elif porcentaje < 0.3:
            pov_key = "wide"  # Primer tercio: planos abiertos
        elif porcentaje < 0.6:
            pov_key = "medium"  # Desarrollo: planos medios
        elif porcentaje < 0.8:
            pov_key = "close_up"  # Clímax: primeros planos
        elif escena_num == total:
            pov_key = "wide"  # Final: vuelta a plano general
        else:
            pov_key = "cowboy"  # Transición

        pov_data = POVS_CINEMATOGRAFICOS.get(pov_key, {})
        return pov_data.get("prompt", "medium shot, character framing")

    def _generar_prompt_basico(self, texto_es, estilo_info, pov="", ilum="", character_dna=""):
        """Genera un prompt basico sin IA pero con tecnicas cinematograficas.
        Para SORA 2: SIEMPRE incluye STYLE DNA y CHARACTER DNA obligatorios.
        IMPORTANTE: Traduce LITERALMENTE el guion, no usa plantillas genéricas."""
        provider = self.provider.get() if hasattr(self, 'provider') else "veo3"

        texto_limpio = texto_es[:150].replace('\n', ' ').strip()

        if provider == "sora2":
            # =================================================================
            # SORA 2: Prompt estructurado con DNA OBLIGATORIO
            # =================================================================

            # 1. STYLE DNA - OBLIGATORIO
            style_dna = self._construir_style_dna(estilo_info)

            # 2. CHARACTER DNA - OBLIGATORIO (usar fallback si vacio)
            char_dna = character_dna.strip() if character_dna else ""
            if not char_dna:
                # Usar texto_es como aproximación del guión para detectar género
                char_dna = self._construir_character_dna_fallback(texto_es)

            # 3. Analizar conceptos para determinar estructura
            analisis = self._analizar_conceptos_escena(texto_es)
            num_conceptos = analisis["num_conceptos"]

            # 4. EXTRAER Y TRADUCIR ACCIONES DEL GUION (NO plantillas genéricas)
            actions = self._extraer_acciones_guion(texto_es, num_conceptos)

            # 5. Construir prompt completo estructurado
            prompt = f"""NO MUSIC, NO VOICE, ONLY SFX SOUNDS

{style_dna}

{char_dna}

Scene: {self._traducir_escena_basico(texto_limpio)}

Cinematography:
Camera shot: {pov if pov else 'medium shot, character framing'}
Camera movement: slow dolly in with subtle arc
Lighting: {ilum if ilum else 'cinematic dramatic lighting, rim light'}
Mood: engaging, dynamic, cinematic

Actions (in order from script):
{actions}

SFX: footsteps, impacts, ambient sounds, wind

NO TALKING, NO LIP SYNC, NO TEXT, NO LETTERS"""

            return prompt

        else:
            # VEO 3: Prompt simple y directo
            partes = []

            if pov:
                partes.append(pov)

            # Extraer descripcion de personaje del DNA si existe
            char_desc = ""
            if character_dna and "CHARACTER_DNA:" in character_dna:
                try:
                    dna_line = character_dna.split('\n')[0]
                    dna_content = dna_line.split('CHARACTER_DNA:')[1].strip()
                    parts = [p.strip() for p in dna_content.split(',')[1:5]]
                    if parts:
                        char_desc = f"a {' '.join(parts)} person"
                except:
                    pass

            if char_desc:
                partes.append(char_desc)

            partes.append(f"in a scene: {texto_limpio}")
            partes.append(estilo_info.get('prompt_style', 'cinematic'))

            if ilum:
                partes.append(ilum)

            partes.append("high quality, NO TALKING, NO LIP SYNC, NO TEXT, NO LETTERS")

            return ", ".join(partes)

    def _limpiar_nombres(self, texto):
        """Limpia nombres censurados del texto."""
        texto_limpio = texto
        for nombre in VEO_CENSORED_NAMES:
            pattern = re.compile(re.escape(nombre), re.IGNORECASE)
            texto_limpio = pattern.sub("a person", texto_limpio)
        return texto_limpio

    def _añadir_escena_ui(self, escena, status):
        """Añade una escena a la lista UI."""
        # Proteger contra widgets destruidos
        try:
            if not hasattr(self, 'escenas_scroll') or not self.escenas_scroll.winfo_exists():
                return
        except Exception:
            return

        frame = ctk.CTkFrame(
            self.escenas_scroll,
            fg_color=COLORS["bg_card"],
            corner_radius=8
        )
        frame.pack(fill="x", pady=3, padx=5)

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=10, pady=8)

        # Icono de estado
        if status == "success":
            icono = "✅"
            color = COLORS["green"]
        else:
            icono = "❌"
            color = COLORS["red"]

        ctk.CTkLabel(
            inner,
            text=icono,
            font=FONTS["body"]
        ).pack(side="left", padx=(0, 10))

        # Número y texto
        texto_frame = ctk.CTkFrame(inner, fg_color="transparent")
        texto_frame.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            texto_frame,
            text=f"Escena {escena['index']}:",
            font=FONTS["body_bold"],
            text_color=color
        ).pack(anchor="w")

        texto_preview = escena['text_es'][:80] + "..." if len(escena['text_es']) > 80 else escena['text_es']
        ctk.CTkLabel(
            texto_frame,
            text=texto_preview,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w")

        if escena.get('error_reason'):
            ctk.CTkLabel(
                texto_frame,
                text=f"Error: {escena['error_reason']}",
                font=FONTS["tiny"],
                text_color=COLORS["red"]
            ).pack(anchor="w")

        # Botones
        btns = ctk.CTkFrame(inner, fg_color="transparent")
        btns.pack(side="right")

        ctk.CTkButton(
            btns,
            text="Ver",
            font=FONTS["tiny"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=5,
            height=25,
            width=50,
            command=lambda e=escena: self._ver_escena(e)
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            btns,
            text="Editar",
            font=FONTS["tiny"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=5,
            height=25,
            width=50,
            command=lambda e=escena: self._editar_escena(e)
        ).pack(side="left", padx=2)

    def _finalizar_generacion(self):
        """Finaliza el proceso de generación."""
        # Proteger contra widgets destruidos
        try:
            if not hasattr(self, 'lbl_estado_gen') or not self.lbl_estado_gen.winfo_exists():
                return
        except Exception:
            return

        total = len(self.escenas_generadas) + len(self.escenas_fallidas)
        exitosos = len(self.escenas_generadas)
        fallidos = len(self.escenas_fallidas)

        try:
            if fallidos == 0:
                self.lbl_estado_gen.configure(
                    text=f"✅ {exitosos} prompts generados correctamente",
                    text_color=COLORS["green"]
                )
                # Notificar por Telegram
                telegram_notify("Prompts", f"{exitosos} prompts generados correctamente")
            else:
                self.lbl_estado_gen.configure(
                    text=f"⚠️ {exitosos} generados, {fallidos} fallidos",
                    text_color=COLORS["orange"]
                )
                if hasattr(self, 'btn_reintentar') and self.btn_reintentar.winfo_exists():
                    self.btn_reintentar.configure(state="normal")
                # Notificar con advertencia
                telegram_notify("Prompts", f"{exitosos} generados, {fallidos} fallidos - revisa errores")
        except Exception:
            pass  # Widget destruido, ignorar

        categoria = getattr(self, 'categoria_estilo', tk.StringVar(value="anime")).get()
        estilo_esp = getattr(self, 'estilo_especifico', tk.StringVar(value="shinkai")).get()
        cat_info = CATEGORIAS_ESTILOS.get(categoria, CATEGORIAS_ESTILOS["anime"])

        self.lbl_resumen.configure(
            text=f"📊 Resumen: {exitosos}/{total} escenas listas | " +
                 f"Plataforma: {PLATAFORMAS[self.plataforma.get()]['nombre']} | " +
                 f"Estilo: {cat_info['nombre']} > {estilo_esp.replace('_', ' ').title()}"
        )

        # Guardar en shared_data
        if not STANDALONE and self.escenas_generadas:
            json_data = {
                "escenas": self.escenas_generadas,
                "config": {
                    "plataforma": self.plataforma.get(),
                    "aspect_ratio": PLATAFORMAS[self.plataforma.get()]["aspect"],
                    "estilo": self.estilo.get(),
                    "duracion_estimada": self.duracion_estimada.get()
                }
            }
            set_current_prompts(json_data)

    def _ver_escena(self, escena):
        """Muestra el prompt completo de una escena."""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title(f"Escena {escena['index']}")
        dialog.geometry("600x400")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.attributes("-topmost", True)

        ctk.CTkLabel(
            dialog,
            text=f"Escena {escena['index']}",
            font=FONTS["subtitle"],
            text_color=COLORS["cyan"]
        ).pack(pady=(20, 10))

        ctk.CTkLabel(
            dialog,
            text="Texto original (español):",
            font=FONTS["body_bold"],
            text_color=COLORS["text"]
        ).pack(anchor="w", padx=20)

        txt_es = ctk.CTkTextbox(dialog, height=80, font=FONTS["body"], fg_color=COLORS["bg_input"])
        txt_es.pack(fill="x", padx=20, pady=5)
        txt_es.insert("1.0", escena.get('text_es', ''))
        txt_es.configure(state="disabled")

        ctk.CTkLabel(
            dialog,
            text="Prompt (inglés):",
            font=FONTS["body_bold"],
            text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(10, 0))

        txt_en = ctk.CTkTextbox(dialog, height=120, font=FONTS["mono"], fg_color=COLORS["bg_input"])
        txt_en.pack(fill="x", padx=20, pady=5)
        txt_en.insert("1.0", escena.get('prompt_en', escena.get('video_prompt', '')))
        txt_en.configure(state="disabled")

        ctk.CTkButton(
            dialog,
            text="Cerrar",
            font=FONTS["body"],
            fg_color=COLORS["bg_light"],
            command=dialog.destroy
        ).pack(pady=20)

    def _editar_escena(self, escena):
        """Permite editar el prompt de una escena."""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title(f"Editar Escena {escena['index']}")
        dialog.geometry("600x450")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.attributes("-topmost", True)

        ctk.CTkLabel(
            dialog,
            text=f"Editar Escena {escena['index']}",
            font=FONTS["subtitle"],
            text_color=COLORS["cyan"]
        ).pack(pady=(20, 10))

        ctk.CTkLabel(
            dialog,
            text="Texto original:",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", padx=20)

        ctk.CTkLabel(
            dialog,
            text=escena.get('text_es', '')[:100] + "...",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", padx=20, pady=(0, 10))

        ctk.CTkLabel(
            dialog,
            text="Prompt (editable):",
            font=FONTS["body_bold"],
            text_color=COLORS["text"]
        ).pack(anchor="w", padx=20)

        txt_prompt = ctk.CTkTextbox(dialog, height=150, font=FONTS["mono"], fg_color=COLORS["bg_input"])
        txt_prompt.pack(fill="x", padx=20, pady=5)
        txt_prompt.insert("1.0", escena.get('prompt_en', escena.get('video_prompt', '')))

        def guardar():
            nuevo_prompt = txt_prompt.get("1.0", "end").strip()
            escena['prompt_en'] = nuevo_prompt
            escena['video_prompt'] = nuevo_prompt
            escena['status'] = 'pending'
            escena['error_reason'] = None

            # Mover de fallidas a generadas si estaba en fallidas
            if escena in self.escenas_fallidas:
                self.escenas_fallidas.remove(escena)
                self.escenas_generadas.append(escena)

            messagebox.showinfo("Guardado", "Prompt actualizado correctamente")
            dialog.destroy()

            # Refrescar lista
            self._refrescar_lista_escenas()

        btns = ctk.CTkFrame(dialog, fg_color="transparent")
        btns.pack(pady=20)

        ctk.CTkButton(
            btns,
            text="Cancelar",
            font=FONTS["body"],
            fg_color=COLORS["bg_light"],
            command=dialog.destroy
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            btns,
            text="💾 Guardar",
            font=FONTS["body_bold"],
            fg_color=COLORS["green"],
            command=guardar
        ).pack(side="left", padx=10)

    def _refrescar_lista_escenas(self):
        """Refresca la lista de escenas en la UI."""
        for widget in self.escenas_scroll.winfo_children():
            widget.destroy()

        for escena in self.escenas_generadas:
            self._añadir_escena_ui(escena, "success")

        for escena in self.escenas_fallidas:
            self._añadir_escena_ui(escena, "error")

        self._finalizar_generacion()

    def _reintentar_fallidos(self):
        """Reintenta generar los prompts fallidos."""
        if not self.escenas_fallidas:
            return

        self.lbl_estado_gen.configure(
            text="⏳ Reintentando fallidos...",
            text_color=COLORS["yellow"]
        )

        estilo_info = {
            "nombre": self.estilo_especifico.get(),
            "prompt_style": self.estilo.get(),
            "categoria": self.categoria_estilo.get()
        }
        plataforma_info = PLATAFORMAS.get(self.plataforma.get(), PLATAFORMAS["youtube"])

        def reintentar_thread():
            fallidas_copia = self.escenas_fallidas.copy()
            self.escenas_fallidas = []

            for escena in fallidas_copia:
                # Pasar guion completo para contexto narrativo
                prompt_en = self._generar_prompt_ia(
                    escena['text_es'], estilo_info, plataforma_info,
                    guion_completo=self.guion_text
                )

                if prompt_en:
                    prompt_en = self._limpiar_nombres(prompt_en)
                    escena['prompt_en'] = prompt_en
                    escena['video_prompt'] = prompt_en
                    escena['status'] = 'pending'
                    escena['error_reason'] = None
                    self.escenas_generadas.append(escena)
                else:
                    self.escenas_fallidas.append(escena)

            self.root.after(0, self._refrescar_lista_escenas)

        threading.Thread(target=reintentar_thread, daemon=True).start()

    def _exportar_json(self):
        """Exporta las escenas a JSON."""
        if not self.escenas_generadas:
            messagebox.showwarning("Aviso", "No hay escenas para exportar")
            return

        # Crear directorio del proyecto
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        proyecto_nombre = f"proyecto_{timestamp}"
        proyecto_dir = Path.home() / "STUDIA_Projects" / proyecto_nombre
        proyecto_dir.mkdir(parents=True, exist_ok=True)

        # Obtener DNA para incluir en el JSON - LEER DEL CAMPO DE TEXTO
        character_dna = ""
        if hasattr(self, 'txt_dna'):
            character_dna = self.txt_dna.get("1.0", "end").strip()
        if not character_dna and hasattr(self, 'character_dna'):
            character_dna = self.character_dna.get()
        estilo_info = {"prompt_style": self.estilo.get()}
        style_dna = self._construir_style_dna(estilo_info) if self.provider.get() == "sora2" else ""

        json_data = {
            "proyecto": proyecto_nombre,
            "fecha": datetime.now().isoformat(),
            "config": {
                "tipo": self.tipo_contenido.get(),
                "provider": self.provider.get(),  # veo3 o sora2
                "plataforma": self.plataforma.get(),
                "aspect_ratio": PLATAFORMAS[self.plataforma.get()]["aspect"],
                "estilo": self.estilo.get(),
                "duracion_estimada": self.duracion_estimada.get(),
                "num_clips": self.num_clips.get(),
                "clip_duration": 10 if self.provider.get() == "sora2" else 5  # segundos por clip
            },
            "dna": {
                "style_dna": style_dna,
                "character_dna": character_dna,
                "nota": "SORA 2: Este DNA debe estar presente en TODOS los prompts para consistencia visual"
            } if self.provider.get() == "sora2" else {},
            "guion_original": self.guion_text,
            "escenas": self.escenas_generadas
        }

        json_path = proyecto_dir / "prompts.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)

        messagebox.showinfo(
            "Exportado",
            f"JSON guardado en:\n{json_path}\n\nProyecto: {proyecto_nombre}"
        )

        # Abrir carpeta
        import subprocess
        subprocess.Popen(f'explorer "{proyecto_dir}"', shell=True)

    def _ir_a_browser_bot(self):
        """Guarda los prompts y dirige a Browser Bot."""
        if not self.escenas_generadas:
            messagebox.showwarning("Aviso", "Primero genera los prompts")
            return

        # Guardar en shared_data para que Browser Bot los cargue
        if not STANDALONE:
            json_data = {
                "escenas": self.escenas_generadas,
                "config": {
                    "provider": self.provider.get(),
                    "plataforma": self.plataforma.get(),
                    "aspect_ratio": PLATAFORMAS[self.plataforma.get()]["aspect"],
                    "estilo": self.estilo.get(),
                    "clip_duration": 10 if self.provider.get() == "sora2" else 5
                }
            }
            set_current_prompts(json_data)

        messagebox.showinfo(
            "Listo",
            f"✅ {len(self.escenas_generadas)} prompts guardados.\n\n"
            "Ve al módulo Browser Bot y haz clic en\n"
            "'CARGAR DE PROMPTS' para comenzar."
        )


# ============================================================================
# FUNCIONES DE ENTRADA
# ============================================================================

def crear_modulo(parent_frame, root):
    """Crea el módulo embebido."""
    return PromptsVideoGenerator(root, embedded=True, parent_frame=parent_frame)


def abrir_modulo(parent=None, embedded=False, parent_frame=None):
    """Función de entrada para el launcher."""
    if embedded and parent_frame:
        return PromptsVideoGenerator(parent, embedded=True, parent_frame=parent_frame)
    elif parent:
        return PromptsVideoGenerator(parent, embedded=False)
    else:
        main()


def main():
    """Punto de entrada standalone."""
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title("STUD.I.A - Generador de Prompts")
    root.geometry("1000x700")
    root.configure(fg_color=COLORS["bg_dark"])

    app = PromptsVideoGenerator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
