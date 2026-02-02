#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Suite de Creacion con IA Automatizada
Generador de Prompts Cinematograficos para Imagen/Video
v6.0 - Enero 2025
MODULO STUD.I.A ULTIMATE

CAMBIOS v6.0:
- UI completamente rediseñada con CustomTkinter
- Sistema de tabs explicativos (Empezar, Guion, Estilo, Generar, Resultado)
- Header visual con flujo de 5 pasos
- Guia integrada para principiantes
- Toda la logica tecnica preservada de v5.0
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox, scrolledtext
import tkinter as tk
from tkinter import ttk
import json
import os
import re
import threading
from datetime import datetime
from pathlib import Path
import requests
from typing import Optional, Dict, List, Any, Callable

# Importar sistema compartido
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from shared.config import config, get_claude_key, get_deepseek_key, get_elevenlabs_key
    from shared.data import shared_data, get_current_guion, set_current_prompts
    from shared.theme import THEME, FONTS
    STANDALONE = False
except ImportError:
    STANDALONE = True
    THEME = {
        "bg_dark": "#0f0f1a", "bg_medium": "#12121a", "bg_light": "#1a1a2e",
        "bg_input": "#16213e", "accent_cyan": "#00d4ff", "accent_purple": "#8b5cf6",
        "text_primary": "#ffffff", "text_secondary": "#888888",
    }

# Callback para comunicar con otros modulos
on_prompts_completado: Optional[Callable[[Dict], None]] = None

# ============================================================================
# CONFIGURACION VISUAL - COLORES Y FUENTES
# ============================================================================

VERSION = "6.0"
APP_TITLE = f"STUD.I.A - Generador Cinematografico v{VERSION}"

COLORS = {
    "bg_dark": "#0a0a0f",
    "bg_medium": "#0f0f1a",
    "bg_light": "#1a1a2e",
    "bg_card": "#12121f",
    "bg_input": "#16213e",
    "primary": "#8b5cf6",
    "primary_hover": "#7c3aed",
    "secondary": "#6366f1",
    "accent_cyan": "#00d4ff",
    "accent_pink": "#ec4899",
    "success": "#22c55e",
    "success_dark": "#166534",
    "warning": "#f59e0b",
    "error": "#ef4444",
    "text_primary": "#f8fafc",
    "text_secondary": "#94a3b8",
    "text_muted": "#64748b",
    "border": "#2d2d3d",
    "border_light": "#3d3d5c",
    "step_1": "#00d4ff",
    "step_2": "#22c55e",
    "step_3": "#f59e0b",
    "step_4": "#8b5cf6",
    "step_5": "#ec4899",
}

FONTS = {
    "title": ("Segoe UI", 28, "bold"),
    "subtitle": ("Segoe UI", 18, "bold"),
    "heading": ("Segoe UI", 16, "bold"),
    "body": ("Segoe UI", 13),
    "body_bold": ("Segoe UI", 13, "bold"),
    "small": ("Segoe UI", 11),
    "small_bold": ("Segoe UI", 11, "bold"),
    "mono": ("Consolas", 11),
    "mono_small": ("Consolas", 10),
}

# ============================================================================
# NOMBRES DE PERSONAS FAMOSAS CENSURADOS POR VEO 3
# ============================================================================

VEO_CENSORED_NAMES = [
    "elon musk", "mark zuckerberg", "jeff bezos", "bill gates", "steve jobs",
    "jan koum", "brian acton", "larry page", "sergey brin", "tim cook",
    "sundar pichai", "satya nadella", "jack dorsey", "evan spiegel", "reid hoffman",
    "peter thiel", "sam altman", "jensen huang", "lisa su", "andy jassy",
    "donald trump", "joe biden", "barack obama", "hillary clinton", "kamala harris",
    "nancy pelosi", "bernie sanders", "alexandria ocasio-cortez", "aoc", "ron desantis",
    "vladimir putin", "xi jinping", "emmanuel macron", "boris johnson", "angela merkel",
    "narendra modi", "jair bolsonaro", "justin trudeau", "volodymyr zelensky",
    "taylor swift", "beyonce", "kim kardashian", "kylie jenner", "kanye west",
    "drake", "rihanna", "selena gomez", "ariana grande", "justin bieber",
    "cristiano ronaldo", "lionel messi", "lebron james", "michael jordan",
    "mike tyson", "muhammad ali", "floyd mayweather", "conor mcgregor",
    "tom hanks", "leonardo dicaprio", "brad pitt", "angelina jolie", "johnny depp",
    "will smith", "dwayne johnson", "the rock", "ryan reynolds", "keanu reeves",
    "sylvester stallone", "stallone", "arnold schwarzenegger", "schwarzenegger",
    "tom cruise", "robert downey", "chris hemsworth", "chris evans", "scarlett johansson",
    "jennifer lawrence", "margot robbie", "zendaya", "timothee chalamet",
    "morgan freeman", "samuel jackson", "denzel washington", "al pacino", "robert de niro",
    "clint eastwood", "harrison ford", "bruce willis", "nicolas cage", "jim carrey",
    "adam sandler", "ben stiller", "seth rogen", "jonah hill", "jason statham",
    "vin diesel", "paul walker", "jackie chan", "jet li", "chuck norris",
    "steve irwin", "princess diana", "michael jackson", "kobe bryant",
    "mrbeast", "pewdiepie", "logan paul", "jake paul", "david dobrik",
    "markiplier", "jacksepticeye", "ninja", "pokimane",
    "amancio ortega", "florentino perez",
    "rocky balboa", "rambo", "terminator", "iron man", "tony stark",
]

def validar_nombres_censurados(texto: str) -> list:
    texto_lower = texto.lower()
    encontrados = []
    for nombre in VEO_CENSORED_NAMES:
        if nombre in texto_lower:
            encontrados.append(nombre)
    return encontrados

def limpiar_nombres_censurados(texto: str) -> str:
    texto_limpio = texto
    for nombre in VEO_CENSORED_NAMES:
        pattern = re.compile(re.escape(nombre), re.IGNORECASE)
        texto_limpio = pattern.sub("", texto_limpio)
    texto_limpio = re.sub(r'\s+', ' ', texto_limpio)
    texto_limpio = re.sub(r',\s*,', ',', texto_limpio)
    return texto_limpio.strip()

# ============================================================================
# BIBLIOTECA DE TECNICAS CINEMATOGRAFICAS
# ============================================================================

POVS_CINEMATOGRAFICOS = {
    "establishing": {
        "name": "Establishing Shot / Wide Shot",
        "prompt": "extreme wide shot, establishing shot, aerial view, bird's eye perspective",
        "uso": "Inicio de escena, contexto, ubicacion",
        "efecto": "Escala, aislamiento, contexto geografico"
    },
    "wide": {
        "name": "Wide Shot / Full Body",
        "prompt": "wide shot, full body shot, character in environment",
        "uso": "Introducir personaje en escenario",
        "efecto": "Contexto completo, relacion personaje-ambiente"
    },
    "medium": {
        "name": "Medium Shot",
        "prompt": "medium shot, waist up, character interaction",
        "uso": "Dialogo, accion principal",
        "efecto": "Balance entre expresion y contexto"
    },
    "cowboy": {
        "name": "Cowboy Shot / American Shot",
        "prompt": "cowboy shot, mid-thigh up, action ready stance",
        "uso": "Pre-accion, tension, confrontacion",
        "efecto": "Preparacion para accion, autoridad"
    },
    "close_up": {
        "name": "Close-Up",
        "prompt": "close-up shot, face and shoulders, emotional portrait",
        "uso": "Momento emocional, reaccion",
        "efecto": "Intimidad, conexion emocional"
    },
    "extreme_close_up": {
        "name": "Extreme Close-Up",
        "prompt": "extreme close-up, detailed facial features, intense emotion",
        "uso": "Climax emocional, revelacion",
        "efecto": "Maxima intensidad emocional"
    },
    "low_angle": {
        "name": "Low Angle Shot",
        "prompt": "low angle shot, looking up, heroic perspective, dramatic angle from below",
        "uso": "Poder, heroismo, amenaza",
        "efecto": "Engrandece al sujeto, intimidacion"
    },
    "high_angle": {
        "name": "High Angle Shot",
        "prompt": "high angle shot, looking down, vulnerable perspective",
        "uso": "Vulnerabilidad, inferioridad",
        "efecto": "Reduce al sujeto, debilidad"
    },
    "dutch_angle": {
        "name": "Dutch Angle / Canted Angle",
        "prompt": "dutch angle, tilted frame, disorienting perspective",
        "uso": "Tension, inestabilidad, locura",
        "efecto": "Desorientacion, inquietud visual"
    },
    "over_shoulder": {
        "name": "Over-the-Shoulder",
        "prompt": "over-the-shoulder shot, POV interaction, dialogue framing",
        "uso": "Dialogo, confrontacion, revelacion",
        "efecto": "Subjetividad, tension interpersonal"
    },
    "pov": {
        "name": "POV Shot",
        "prompt": "first person POV, subjective camera, through character's eyes",
        "uso": "Inmersion, suspenso",
        "efecto": "Identificacion con personaje"
    },
    "tracking": {
        "name": "Tracking Shot",
        "prompt": "tracking shot, following movement, dynamic camera",
        "uso": "Seguir accion, energia",
        "efecto": "Dinamismo, continuidad"
    }
}

ILUMINACION_NARRATIVA = {
    "epico": "epic dramatic lighting, golden hour, volumetric light rays, god rays, cinematic",
    "heroico": "heroic lighting, rim light, backlighting, strong contrast, inspiring mood",
    "accion": "high contrast action lighting, dynamic shadows, intense highlights, motion blur lighting",
    "misterioso": "mysterious low-key lighting, deep shadows, single light source, noir atmosphere",
    "romantico": "soft romantic lighting, warm golden tones, diffused light, dreamy glow",
    "melancolico": "melancholic blue hour lighting, overcast, muted colors, soft shadows",
    "villain": "villain dramatic lighting, underlighting, red accents, ominous shadows",
    "neutro": "neutral balanced lighting, soft fill light, natural daylight, even exposure"
}

ESTILOS_ANIME = {
    "shinkai": "Makoto Shinkai style, photorealistic backgrounds, detailed clouds and sky, soft lighting, emotional atmosphere, Your Name aesthetic",
    "ghibli": "Studio Ghibli style, hand-painted backgrounds, warm colors, whimsical atmosphere, Miyazaki aesthetic, soft edges",
    "trigger": "Studio Trigger style, dynamic poses, exaggerated expressions, bold colors, action lines, Kill la Kill energy",
    "ufotable": "Ufotable style, fluid animation quality, dramatic lighting, detailed effects, Demon Slayer aesthetic",
    "kyoani": "Kyoto Animation style, beautiful character designs, soft lighting, emotional expressions, detailed backgrounds",
    "mappa": "MAPPA style, dynamic action, detailed character designs, modern anime aesthetic, Attack on Titan quality",
    "pierrot": "Studio Pierrot style, classic shonen aesthetic, expressive characters, Naruto/Bleach style",
    "toei": "Toei Animation style, classic anime, vibrant colors, Dragon Ball aesthetic",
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

ESTILOS_CORPORATIVO = {
    "infographic": "infographic style, clean design, data visualization, professional colors, modern layout",
    "flat_design": "flat design style, minimal shadows, bold colors, geometric shapes, modern UI aesthetic",
    "isometric": "isometric illustration, 3D perspective, clean vectors, tech startup aesthetic, modern design",
    "corporate": "corporate illustration, professional style, business aesthetic, clean lines, neutral colors",
    "tech_modern": "modern tech illustration, gradient colors, abstract shapes, startup aesthetic, innovative feel",
    "minimalist": "minimalist design, clean composition, limited color palette, negative space, elegant simplicity"
}

ESTILOS_SOCIAL = {
    "instagram": "Instagram aesthetic, vibrant colors, lifestyle photography style, aspirational, trendy",
    "tiktok_viral": "TikTok viral style, eye-catching, bold text-friendly composition, dynamic, attention-grabbing",
    "youtube_thumb": "YouTube thumbnail style, expressive faces, bold colors, high contrast, clickable aesthetic",
    "meme_format": "meme format, impact font ready, reaction image style, viral potential, shareable",
    "aesthetic_vaporwave": "vaporwave aesthetic, pink and blue gradient, retro 80s, glitch effects, nostalgic",
    "dark_academia": "dark academia aesthetic, vintage books, warm lighting, scholarly atmosphere, moody"
}

ESTILOS_JUEGOS = {
    "fortnite": "Fortnite game style, cel-shaded 3D, vibrant saturated colors, battle royale aesthetic",
    "minecraft": "Minecraft style, voxel art, blocky 3D, pixel textures, cubic world",
    "roblox": "Roblox game style, blocky 3D characters, colorful plastic aesthetic",
    "gta": "GTA V style, realistic 3D, urban crime aesthetic, Los Santos vibe",
    "valorant": "Valorant style, stylized tactical shooter, cel-shaded characters",
    "league": "League of Legends splash art style, detailed fantasy characters, magical effects",
    "among_us": "Among Us style, simple bean characters, flat colors, spaceship interior",
    "fnaf": "Five Nights at Freddy's style, animatronic horror, dark pizzeria aesthetic",
    "genshin": "Genshin Impact style, anime-inspired open world, elemental magic effects",
    "pokemon": "Pokemon style, creature design, vibrant anime colors, battle-ready poses",
    "sonic": "Sonic the Hedgehog style, fast motion blur, blue energy trails",
    "mario": "Super Mario style, Nintendo aesthetic, bright primary colors"
}

ESTILOS_TODOS = {
    "anime": ESTILOS_ANIME,
    "cuentos": ESTILOS_CUENTOS,
    "animacion": ESTILOS_ANIMACION,
    "realismo": ESTILOS_REALISMO,
    "arte_digital": ESTILOS_ARTE_DIGITAL,
    "artistico": ESTILOS_ARTISTICOS,
    "corporativo": ESTILOS_CORPORATIVO,
    "social": ESTILOS_SOCIAL,
    "juegos": ESTILOS_JUEGOS
}

COMPOSICION = {
    "rule_of_thirds": "rule of thirds composition, off-center subject placement",
    "centered": "centered symmetrical composition, formal framing",
    "diagonal": "dynamic diagonal composition, leading lines",
    "frame_in_frame": "frame within frame composition, doorway framing",
    "negative_space": "negative space composition, minimalist framing, isolated subject",
    "depth_layers": "depth layering, foreground midground background, deep staging",
    "triangular": "triangular composition, pyramid arrangement"
}

CALIDAD_BASE = "masterpiece, best quality, highly detailed, 2K resolution, sharp focus, cinematic lighting"
NEGATIVE_PROMPT = "poorly drawn face, fused face, cloned face, mutated face, deformed eyes, cross-eyed, asymmetrical face, extra limbs, missing fingers, bad anatomy, blurry, low quality, watermark, text, signature"

ASPECT_RATIOS = {
    "16:9": {
        "name": "Horizontal (16:9)",
        "prompt": "16:9 aspect ratio, widescreen, horizontal composition",
        "uso": "YouTube, TV, Presentaciones",
        "resolucion": "1920x1080 / 2560x1440 / 3840x2160"
    },
    "9:16": {
        "name": "Vertical (9:16)",
        "prompt": "9:16 aspect ratio, vertical composition, portrait orientation",
        "uso": "TikTok, Reels, Stories, Shorts",
        "resolucion": "1080x1920"
    },
    "1:1": {
        "name": "Cuadrado (1:1)",
        "prompt": "1:1 aspect ratio, square composition",
        "uso": "Instagram Posts, Thumbnails",
        "resolucion": "1080x1080 / 1024x1024"
    },
    "4:3": {
        "name": "Clasico (4:3)",
        "prompt": "4:3 aspect ratio, classic composition",
        "uso": "Presentaciones, iPad, Retro",
        "resolucion": "1440x1080 / 2048x1536"
    },
    "21:9": {
        "name": "Ultrawide (21:9)",
        "prompt": "21:9 aspect ratio, ultrawide cinematic composition, anamorphic",
        "uso": "Cine, Banners, Headers",
        "resolucion": "2560x1080 / 3440x1440"
    }
}

SORA_GRID_FORMATS = {
    "1x1": {"name": "1x1 Single (1 prompt)", "paneles": 1, "filas": 1, "columnas": 1, "orientacion": "cuadrado", "uso": "Un prompt por escena", "resolucion": "1024x1024"},
    "1x1_h": {"name": "1x1 Horizontal (1 prompt)", "paneles": 1, "filas": 1, "columnas": 1, "orientacion": "horizontal", "uso": "YouTube, horizontal", "resolucion": "1280x720"},
    "1x1_v": {"name": "1x1 Vertical (1 prompt)", "paneles": 1, "filas": 1, "columnas": 1, "orientacion": "vertical", "uso": "TikTok, Shorts", "resolucion": "720x1280"},
    "2x2": {"name": "2x2 Grid (4 paneles)", "paneles": 4, "filas": 2, "columnas": 2, "orientacion": "horizontal", "uso": "YouTube, historias cortas", "resolucion": "1280x720"},
    "2x3": {"name": "2x3 Grid (6 paneles)", "paneles": 6, "filas": 2, "columnas": 3, "orientacion": "horizontal", "uso": "Narrativas medias", "resolucion": "1280x720"},
    "3x3": {"name": "3x3 Grid (9 paneles)", "paneles": 9, "filas": 3, "columnas": 3, "orientacion": "horizontal", "uso": "Narrativas largas", "resolucion": "1280x720"},
    "1x4": {"name": "1x4 Grid Vertical (4 paneles)", "paneles": 4, "filas": 4, "columnas": 1, "orientacion": "vertical", "uso": "Shorts, TikTok, Reels", "resolucion": "720x1280"},
    "1x6": {"name": "1x6 Grid Vertical (6 paneles)", "paneles": 6, "filas": 6, "columnas": 1, "orientacion": "vertical", "uso": "Shorts largos", "resolucion": "720x1280"}
}

SORA_DURACIONES = {
    "5": {"label": "5 segundos", "uso": "Para 2-3 paneles"},
    "10": {"label": "10 segundos", "uso": "Recomendado para 4 paneles"},
    "15": {"label": "15 segundos", "uso": "Para 5-6 paneles"},
    "20": {"label": "20 segundos", "uso": "Maximo recomendado"},
}

SORA_ESTRUCTURA_2x2 = {
    1: {"nombre": "Establishing", "shot": "wide establishing shot", "narrativa": "Setup/Introduccion"},
    2: {"nombre": "Development", "shot": "medium shot", "narrativa": "Desarrollo/Accion"},
    3: {"nombre": "Climax", "shot": "close-up dramatic", "narrativa": "Climax/Punto alto"},
    4: {"nombre": "Resolution", "shot": "emotional close-up", "narrativa": "Resolucion/Final"},
}

SORA_ESTRUCTURA_2x3 = {
    1: {"nombre": "Opening", "shot": "extreme wide shot", "narrativa": "Mundo/Contexto"},
    2: {"nombre": "Introduction", "shot": "wide shot", "narrativa": "Presentacion personaje"},
    3: {"nombre": "Inciting", "shot": "medium shot", "narrativa": "Incidente inicial"},
    4: {"nombre": "Rising", "shot": "cowboy shot", "narrativa": "Tension creciente"},
    5: {"nombre": "Climax", "shot": "close-up", "narrativa": "Momento cumbre"},
    6: {"nombre": "Resolution", "shot": "wide pull-back", "narrativa": "Cierre"},
}

SORA_ESTRUCTURA_3x3 = {
    1: {"nombre": "World", "shot": "extreme wide establishing", "narrativa": "World building"},
    2: {"nombre": "Character", "shot": "wide shot", "narrativa": "Character intro"},
    3: {"nombre": "Inciting", "shot": "medium shot", "narrativa": "Inciting incident"},
    4: {"nombre": "Rising 1", "shot": "cowboy shot", "narrativa": "Rising tension"},
    5: {"nombre": "Confrontation", "shot": "over-shoulder", "narrativa": "Confrontation"},
    6: {"nombre": "Complication", "shot": "dutch angle", "narrativa": "Complications"},
    7: {"nombre": "Climax", "shot": "low angle heroic", "narrativa": "Climax"},
    8: {"nombre": "Emotion", "shot": "emotional close-up", "narrativa": "Peak emotion"},
    9: {"nombre": "Resolution", "shot": "extreme close-up", "narrativa": "Final impact"},
}

SORA_ESTRUCTURA_1x4 = {
    1: {"nombre": "Hook", "shot": "medium shot", "narrativa": "Gancho - captar atencion"},
    2: {"nombre": "Setup", "shot": "wide shot", "narrativa": "Contexto - mostrar situacion"},
    3: {"nombre": "Payoff", "shot": "dynamic shot", "narrativa": "Momento clave - accion principal"},
    4: {"nombre": "Reaction", "shot": "close-up", "narrativa": "Reaccion - impacto emocional"},
}

SORA_ESTRUCTURA_1x6 = {
    1: {"nombre": "Hook", "shot": "medium shot", "narrativa": "Gancho viral - atrapar viewer"},
    2: {"nombre": "Context", "shot": "wide shot", "narrativa": "Establecer mundo/situacion"},
    3: {"nombre": "Build", "shot": "medium shot", "narrativa": "Construccion - desarrollar"},
    4: {"nombre": "Tension", "shot": "close-up", "narrativa": "Tension - momento critico"},
    5: {"nombre": "Climax", "shot": "dynamic shot", "narrativa": "Climax - accion maxima"},
    6: {"nombre": "Payoff", "shot": "close-up", "narrativa": "Payoff - reaccion final"},
}

SORA_ESTRUCTURA_1x1 = {
    1: {"nombre": "Single", "shot": "dynamic shot", "narrativa": "Escena unica completa"},
}

SORA_VERBOS_ACCION = [
    "WALKS", "RUNS", "SITS", "STANDS", "LOOKS", "TURNS", "REACHES", "HOLDS",
    "OPENS", "CLOSES", "DISCOVERS", "JUMPS", "SPINS", "FALLS", "RISES", 
    "SMILES", "GASPS", "NODS", "WAVES", "GRABS", "DROPS", "PICKS UP",
    "STEPS", "LEANS", "POINTS", "PUSHES", "PULLS", "ENTERS", "EXITS"
]

GRID_2X2 = [
    {"pos": 1, "pov": "wide", "rol": "Establishing/Context", "desc": "Plano general estableciendo contexto"},
    {"pos": 2, "pov": "medium", "rol": "Character/Action", "desc": "Plano medio con accion principal"},
    {"pos": 3, "pov": "close_up", "rol": "Emotion/Detail", "desc": "Primer plano emocional"},
    {"pos": 4, "pov": "low_angle", "rol": "Dramatic/Impact", "desc": "Angulo dramatico de impacto"}
]

GRID_3X3 = [
    {"pos": 1, "pov": "establishing", "rol": "World Building", "desc": "Establecer el mundo/ubicacion"},
    {"pos": 2, "pov": "wide", "rol": "Character Introduction", "desc": "Introducir personaje en ambiente"},
    {"pos": 3, "pov": "medium", "rol": "Inciting Incident", "desc": "Evento que inicia la accion"},
    {"pos": 4, "pov": "cowboy", "rol": "Rising Action", "desc": "Tension creciente, preparacion"},
    {"pos": 5, "pov": "over_shoulder", "rol": "Midpoint/Confrontation", "desc": "Punto medio, confrontacion"},
    {"pos": 6, "pov": "dutch_angle", "rol": "Complications", "desc": "Complicaciones, inestabilidad"},
    {"pos": 7, "pov": "low_angle", "rol": "Climax", "desc": "Climax, momento heroico/dramatico"},
    {"pos": 8, "pov": "close_up", "rol": "Emotional Peak", "desc": "Pico emocional, reaccion"},
    {"pos": 9, "pov": "extreme_close_up", "rol": "Resolution/Impact", "desc": "Resolucion, impacto final"}
]

IP_DETECTION = {
    "dragon_ball": {"nombre": "Dragon Ball", "keywords": ["goku", "vegeta", "saiyan", "kamehameha", "dragon ball", "piccolo", "frieza", "cell", "buu", "super saiyan", "krillin", "gohan"], "estilo": "dragonball", "categoria": "anime", "iluminacion": "epico"},
    "naruto": {"nombre": "Naruto", "keywords": ["naruto", "sasuke", "sakura", "kakashi", "ninja", "hokage", "sharingan", "rasengan", "konoha", "akatsuki", "jutsu", "chakra"], "estilo": "naruto", "categoria": "anime", "iluminacion": "heroico"},
    "one_piece": {"nombre": "One Piece", "keywords": ["luffy", "zoro", "nami", "pirata", "one piece", "straw hat", "grand line", "devil fruit", "marine", "shanks"], "estilo": "onepiece", "categoria": "anime", "iluminacion": "epico"},
    "pokemon": {"nombre": "Pokemon", "keywords": ["pikachu", "pokemon", "ash", "pokeball", "gym leader", "trainer", "evolve", "charizard", "mewtwo"], "estilo": "pokemon", "categoria": "juegos", "iluminacion": "heroico"},
    "minecraft": {"nombre": "Minecraft", "keywords": ["minecraft", "steve", "creeper", "enderman", "nether", "diamond", "pickaxe", "crafting", "blocky"], "estilo": "minecraft", "categoria": "juegos", "iluminacion": "neutro"},
    "fortnite": {"nombre": "Fortnite", "keywords": ["fortnite", "battle royale", "victory royale", "tilted", "loot", "emote", "skin"], "estilo": "fortnite", "categoria": "juegos", "iluminacion": "accion"}
}

# ============================================================================
# CONTEXTO DETALLADO DE UNIVERSOS/IPs - Para análisis con IA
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

SYSTEM_PROMPT_ANALISIS = """Eres un experto analizador de guiones para generacion de contenido visual con IA (VEO 3, Sora, etc).
Tu objetivo es crear un CHARACTER BIBLE detallado que garantice CONSISTENCIA VISUAL entre escenas.

REGLA CRITICA: NUNCA uses nombres reales de personas famosas (celebridades, empresarios, politicos).
VEO 3 CENSURA cualquier prompt con nombres reales.
En su lugar, usa DESCRIPCIONES FISICAS DETALLADAS sin mencionar el nombre real.

ANALIZA EL GUION Y EXTRAE:

## 1. CHARACTER DNA (para cada personaje principal, max 4):
Genera UNA LINEA en ingles con este formato:
CHARACTER_DNA: [Nombre], [gender], [age], [ethnicity], [build], [hair], [eyes], [features], [clothing], [accessories]

## 2. ESCENARIOS con descripcion visual EN INGLES

## 3. ESTILO VISUAL detectado o recomendado

## 4. TONO EMOCIONAL general

Responde en formato estructurado con los CHARACTER DNA listos para copiar."""

SYSTEM_PROMPT_JSON = """Eres un director de fotografia y artista de storyboard experto en anime y cine.
Tu trabajo es convertir texto narrativo en prompts visuales CINEMATOGRAFICOS de alta calidad.

REGLAS ABSOLUTAS:
1. MAXIMO 2 PERSONAJES POR IMAGEN
2. Usar POVs cinematograficos apropiados
3. Incluir iluminacion narrativa
4. Mantener consistencia visual
5. Prompts en INGLES
6. Terminar con: NO TEXT NO LETTERS

RESPONDE SOLO CON JSON VALIDO."""

VEO_CAMERA_MOVEMENTS = {
    "static": "static shot, fixed camera, locked-off shot",
    "pan_left": "slow pan left, revealing the scene",
    "pan_right": "slow pan right, following subject",
    "tilt_up": "slow tilt up, heroic reveal",
    "tilt_down": "gentle tilt down, intimate moment",
    "tracking": "smooth tracking shot, following subject movement",
    "dolly_in": "slow dolly in, focusing on details",
    "dolly_out": "dolly out, revealing wider context",
    "orbit": "slow orbit shot, 180-degree arc around subject",
    "crane_up": "crane shot rising, establishing scale",
    "push_in": "subtle push in, building tension",
    "pull_back": "slow pull back, revealing surprise"
}

SORA_GUIA_TEXTO = """
# 🎬 GUÍA SORA - TÉCNICAS QUE FUNCIONAN

## 📌 LA VERDAD SOBRE SORA Y GRIDS

Sora NO tiene un "sistema de grids" oficial. La técnica consiste en:
1. Subir una imagen con múltiples paneles (storyboard)
2. Usar "Numbered Scene Prompting" para guiar la animación
3. Sora interpreta visualmente el grid + sigue tu descripción

## ⚠️ REGLA DE ORO: MÁXIMO 4 PANELES

| Paneles | Resultado | Recomendación |
|---------|-----------|---------------|
| 4 | ✅ Sora sigue todas las escenas | USAR SIEMPRE |
| 6 | ⚠️ A veces ignora 1-2 escenas | Solo si necesario |
| 8+ | ❌ Sora ignora o confunde escenas | EVITAR |

## ✅ TÉCNICA QUE FUNCIONA: NUMBERED SCENE PROMPTING

El prompt debe empezar SIEMPRE con:
"Animate this storyboard following numbered sequence:"

Luego cada escena con este formato EXACTO:
SCENE #1 (2.5s): [shot type] - [SUJETO] [VERBO ACCIÓN] [contexto]

### Ejemplo completo:
Animate this storyboard following numbered sequence:

SCENE #1 (2.5s): Medium shot - Maya LOOKS at camera, GASPS in surprise
SCENE #2 (2.5s): Wide shot - Maya TURNS and RUNS toward the door
SCENE #3 (2.5s): Dynamic shot - Maya OPENS the door, light FLOODS in
SCENE #4 (2.5s): Close-up - Maya SMILES with tears, REACHES forward

Smooth transitions between all scenes.
Visual anchor: Maya wears blue hoodie, silver necklace throughout

## 🎯 VERBOS DE ACCIÓN (OBLIGATORIOS)

Sin verbo de acción = Sora CONGELA la escena

✅ USAR: WALKS, RUNS, SITS, STANDS, LOOKS, TURNS, REACHES, HOLDS, 
OPENS, DISCOVERS, JUMPS, SPINS, FALLS, RISES, SMILES, GASPS, NODS

❌ EVITAR: Descripciones sin acción como "está sentada", "parece triste"

## 🔧 ERRORES COMUNES Y SOLUCIONES

### "Sora solo anima algunas escenas"
- CAUSA: Más de 4-6 paneles
- SOLUCIÓN: Reducir a 4 paneles (2x2 o 1x4)

### "El video se congela en la última escena"
- CAUSA: Falta de verbo de acción
- SOLUCIÓN: Añadir VERBO en MAYÚSCULAS a cada SCENE

### "Sora hace movimientos random"
- CAUSA: Demasiadas acciones por escena (3+)
- SOLUCIÓN: Máximo 1-2 acciones por SCENE

### "Los personajes cambian entre escenas"
- CAUSA: Falta de ancla visual
- SOLUCIÓN: Añadir "Visual anchor: [elemento constante]" al final

## 📱 FORMATO VERTICAL (Shorts/TikTok)

Para vertical 9:16, usar grid 1x4:
- Panel 1 (arriba): Hook/Gancho
- Panel 2: Setup/Contexto  
- Panel 3: Payoff/Acción
- Panel 4 (abajo): Reaction/Cierre

Resolución: 720x1280

## 🖥️ FORMATO HORIZONTAL (YouTube)

Para horizontal 16:9, usar grid 2x2:
- Top-left: Establishing
- Top-right: Development
- Bottom-left: Climax
- Bottom-right: Resolution

Resolución: 1280x720

## 💡 TIPS PRO

1. Genera 3-5 veces - Sora es inconsistente, elige el mejor resultado
2. Clips cortos > largos - Mejor 2 clips de 5s que 1 de 10s
3. Usa Remix - Para ajustes menores sin regenerar todo
4. Last-frame continuation - Exporta último frame como inicio del siguiente clip
5. Frases cortas - Oraciones largas confunden a Sora

## 🔗 ANCLAS VISUALES EFECTIVAS

Para consistencia de personaje, añadir al final:
"Visual anchor: [ropa] + [accesorio] + [rasgo físico] throughout"

Ejemplos:
- "blue hoodie, silver necklace, curly black hair"
- "red jacket, round glasses, beard"
- "yellow dress, flower hairpin, freckles"

## 📋 WORKFLOW RECOMENDADO

1. Escribir guión en STUD.I.A
2. Generar prompts (grid + sora)
3. Crear grid en Nano Banana Pro con prompt_grid
4. Subir grid a Sora con prompt_sora
5. Generar 3-5 variaciones
6. Elegir mejor resultado o usar Remix
7. Si necesitas más duración: last-frame continuation
"""



# ============================================================================
# APLICACION PRINCIPAL
# ============================================================================

class STUDIAApp:
    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame or root
        
        if not embedded:
            self.root.title(APP_TITLE)
            self.root.geometry("1400x950")
            self.root.configure(bg=COLORS["bg_dark"])
            ctk.set_appearance_mode("dark")
            ctk.set_default_color_theme("dark-blue")
        
        self.config_file = Path.home() / ".studia_config.json"
        
        # Variables de control
        self.api_ia = tk.StringVar(value="claude")
        self.api_audio = tk.StringVar(value="edge_tts")
        self.formato_imagen = tk.StringVar(value="1:1")
        self.densidad = tk.IntVar(value=1)
        self.estilo_anime = tk.StringVar(value="shonen")
        self.categoria_estilo = tk.StringVar(value="anime")
        self.mood_iluminacion = tk.StringVar(value="epico")
        self.aspect_ratio = tk.StringVar(value="16:9")
        
        # Variables SORA
        self.sora_grid_format = tk.StringVar(value="2x2")
        self.sora_duracion = tk.StringVar(value="10")
        self.sora_resolucion = tk.StringVar(value="1280x720")
        self.sora_incluir_acciones = tk.BooleanVar(value=True)
        self.sora_formato_scene = tk.BooleanVar(value=True)
        self.sora_timestamps = tk.BooleanVar(value=True)
        self.sora_ancla_visual = tk.StringVar(value="")
        
        # Variables VEO 3.1
        self.character_dna_var = tk.StringVar(value="")
        self.style_dna_var = tk.StringVar(value="")
        self.universo_var = tk.StringVar(value="")  # Universo/franquicia de los personajes
        self.sin_dialogo = tk.BooleanVar(value=True)
        self.sin_musica = tk.BooleanVar(value=True)
        self.permitir_nombres_reales = tk.BooleanVar(value=False)
        
        # API Keys
        self.claude_api_key = tk.StringVar()
        self.deepseek_api_key = tk.StringVar()
        self.elevenlabs_api_key = tk.StringVar()
        self.elevenlabs_voice_id = tk.StringVar(value="21m00Tcm4TlvDq8ikWAM")
        self.fish_api_key = tk.StringVar()
        
        self.carpeta_salida = tk.StringVar(value=str(Path.home() / "STUDIA_Projects"))
        self.proyecto_actual = None
        self.json_data = None
        self.metadata_text = None
        self.ultimo_json_imagenes = None
        self._auto_instance = None
        
        # Datos del guion
        self.frases_guion = []
        self.personajes_detectados = {}
        self.escenarios_detectados = {}
        self.ip_detectada_data = None
        self.all_character_dnas = []
        
        self._cargar_config()
        self._crear_ui()
        
        if not STANDALONE:
            shared_data.subscribe("guion_ready", self._on_guion_received)
    
    def _on_guion_received(self, guion_text):
        if guion_text and hasattr(self, 'txt_guion'):
            self.txt_guion.delete("1.0", "end")
            self.txt_guion.insert("1.0", guion_text)
            self.log("[OK] Guion recibido desde modulo de Guiones")
            self._actualizar_stats()
    
    # ========================================================================
    # UI HELPERS
    # ========================================================================
    
    def _crear_seccion(self, parent, titulo, icono="", color=None):
        color = color or COLORS["primary"]
        frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=12)
        frame.pack(fill="x", padx=15, pady=8)
        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(12, 8))
        ctk.CTkLabel(header, text=f"{icono} {titulo}", font=FONTS["heading"], text_color=color).pack(side="left")
        content = ctk.CTkFrame(frame, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=(0, 12))
        return content
    
    def _crear_tip(self, parent, texto, icono="💡"):
        tip_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_light"], corner_radius=8)
        tip_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(tip_frame, text=f"{icono} {texto}", font=FONTS["small"], text_color=COLORS["text_secondary"], wraplength=700, justify="left").pack(padx=12, pady=8, anchor="w")
        return tip_frame
    
    def _crear_boton_accion(self, parent, texto, comando, color="primary", icono="", ancho=200):
        color_map = {
            "primary": (COLORS["primary"], COLORS["primary_hover"]),
            "success": (COLORS["success"], COLORS["success_dark"]),
            "warning": (COLORS["warning"], "#d97706"),
            "error": (COLORS["error"], "#dc2626"),
            "cyan": (COLORS["accent_cyan"], "#0ea5e9"),
            "pink": (COLORS["accent_pink"], "#db2777"),
        }
        fg, hover = color_map.get(color, color_map["primary"])
        btn = ctk.CTkButton(parent, text=f"{icono} {texto}" if icono else texto, command=comando, font=FONTS["body_bold"], fg_color=fg, hover_color=hover, height=40, width=ancho, corner_radius=8)
        return btn
    
    def _crear_card_info(self, parent, titulo, items, color=None):
        color = color or COLORS["primary"]
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_light"], corner_radius=10)
        card.pack(fill="x", pady=8)
        ctk.CTkLabel(card, text=titulo, font=FONTS["body_bold"], text_color=color).pack(anchor="w", padx=15, pady=(12, 8))
        for item in items:
            item_frame = ctk.CTkFrame(card, fg_color="transparent")
            item_frame.pack(fill="x", padx=15, pady=2)
            if isinstance(item, tuple):
                icono, texto = item
                ctk.CTkLabel(item_frame, text=f"{icono}  {texto}", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
            else:
                ctk.CTkLabel(item_frame, text=f"• {item}", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        ctk.CTkFrame(card, fg_color="transparent", height=8).pack()
        return card
    
    # ========================================================================
    # UI PRINCIPAL
    # ========================================================================
    
    def _crear_ui(self):
        container = self.parent_frame if self.embedded else self.root
        self.main_frame = ctk.CTkFrame(container, fg_color=COLORS["bg_dark"])
        self.main_frame.pack(fill="both", expand=True)
        self._crear_header()
        
        self.tabview = ctk.CTkTabview(self.main_frame, fg_color=COLORS["bg_medium"], segmented_button_fg_color=COLORS["bg_light"], segmented_button_selected_color=COLORS["primary"], segmented_button_unselected_color=COLORS["bg_card"], text_color=COLORS["text_primary"])
        self.tabview.pack(fill="both", expand=True, padx=15, pady=(5, 15))
        
        self.tab_empezar = self.tabview.add("🚀 Empezar")
        self.tab_guion = self.tabview.add("📝 Guion")
        self.tab_estilo = self.tabview.add("🎨 Estilo")
        self.tab_generar = self.tabview.add("⚙️ Generar")
        self.tab_resultado = self.tabview.add("📊 Resultado")
        
        self._crear_tab_empezar()
        self._crear_tab_guion()
        self._crear_tab_estilo()
        self._crear_tab_generar()
        self._crear_tab_resultado()
    
    def _crear_header(self):
        header = ctk.CTkFrame(self.main_frame, fg_color=COLORS["bg_card"], height=100)
        header.pack(fill="x", padx=15, pady=(15, 5))
        header.pack_propagate(False)
        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=20, pady=15)
        
        title_frame = ctk.CTkFrame(header_content, fg_color="transparent")
        title_frame.pack(side="left")
        ctk.CTkLabel(title_frame, text="🎬 PROMPTS CINEMATOGRAFICOS", font=FONTS["title"], text_color=COLORS["primary"]).pack(anchor="w")
        ctk.CTkLabel(title_frame, text=f"v{VERSION} • Guion → Prompts IA (Sora, VEO, Midjourney)", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        
        flow_frame = ctk.CTkFrame(header_content, fg_color="transparent")
        flow_frame.pack(side="right")
        pasos = [("1", "Guion", COLORS["step_1"]), ("2", "Estilo", COLORS["step_2"]), ("3", "Formato", COLORS["step_3"]), ("4", "Generar", COLORS["step_4"]), ("5", "Resultado", COLORS["step_5"])]
        for i, (num, texto, color) in enumerate(pasos):
            paso_frame = ctk.CTkFrame(flow_frame, fg_color="transparent")
            paso_frame.pack(side="left", padx=5)
            circle = ctk.CTkFrame(paso_frame, fg_color=color, width=28, height=28, corner_radius=14)
            circle.pack()
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=num, font=("Segoe UI", 12, "bold"), text_color="#000000" if color in [COLORS["step_1"], COLORS["step_2"], COLORS["step_3"]] else "#ffffff").place(relx=0.5, rely=0.5, anchor="center")
            ctk.CTkLabel(paso_frame, text=texto, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(pady=(2, 0))
            if i < len(pasos) - 1:
                ctk.CTkLabel(flow_frame, text="→", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=3)
    
    def _crear_tab_empezar(self):
        scroll = ctk.CTkScrollableFrame(self.tab_empezar, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        welcome = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        welcome.pack(fill="x", pady=10)
        ctk.CTkLabel(welcome, text="🎬 Bienvenido al Generador de Prompts Cinematograficos", font=FONTS["subtitle"], text_color=COLORS["text_primary"]).pack(pady=(20, 10))
        ctk.CTkLabel(welcome, text="Transforma tu guion en prompts visuales profesionales para IA\n(Sora, VEO 3, Midjourney, Flux, etc.)", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(pady=(0, 20))
        
        self._crear_card_info(scroll, "📋 ¿Que necesitas?", [("📄", "Tu guion o texto narrativo"), ("🎨", "Elegir estilo visual (anime, realismo, etc.)"), ("🔑", "API Key de Claude o DeepSeek (Configuracion)")], COLORS["step_1"])
        self._crear_card_info(scroll, "🖼️ Formatos de Salida", [("1️⃣", "1:1 - Un prompt por escena (imagenes simples)"), ("4️⃣", "Grid 2x2 - 4 angulos por escena (storyboard)"), ("🎥", "SORA Grid - Optimizado para video IA")], COLORS["step_3"])
        self._crear_card_info(scroll, "🎨 Estilos Populares", [("🇯🇵", "Anime: Shinkai, Ghibli, MAPPA, Shonen..."), ("📷", "Realismo: Cinematico, Fotografico, Documental..."), ("🎮", "Juegos: Fortnite, Minecraft, Pokemon, GTA..."), ("📚", "Cuentos: Acuarela, Disney, Pixar 3D...")], COLORS["step_2"])
        self._crear_card_info(scroll, "🎯 Consistencia Visual (VEO 3.1)", [("🧬", "CHARACTER DNA: Descripcion detallada del personaje"), ("🎨", "STYLE DNA: Estilo artistico consistente"), ("⚠️", "VEO 3 censura nombres de famosos - usa descripciones")], COLORS["success"])
        
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x", pady=20)
        btn = self._crear_boton_accion(btn_frame, "EMPEZAR A CREAR", lambda: self.tabview.set("📝 Guion"), color="success", icono="🚀", ancho=300)
        btn.pack()
    
    def _crear_tab_guion(self):
        scroll = ctk.CTkScrollableFrame(self.tab_guion, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        content = self._crear_seccion(scroll, "Cargar Guion", "📄", COLORS["step_1"])
        btn_frame = ctk.CTkFrame(content, fg_color="transparent")
        btn_frame.pack(fill="x", pady=5)
        
        if not STANDALONE or self.embedded:
            btn_modulo = self._crear_boton_accion(btn_frame, "Desde Modulo Guiones", self.cargar_guion_de_modulo, color="cyan", icono="📥", ancho=180)
            btn_modulo.pack(side="left", padx=5)
        
        btn_archivo = self._crear_boton_accion(btn_frame, "Cargar .txt", self._cargar_guion, color="primary", icono="📂", ancho=140)
        btn_archivo.pack(side="left", padx=5)
        btn_limpiar = self._crear_boton_accion(btn_frame, "Limpiar", self._limpiar_guion, color="error", icono="🗑️", ancho=100)
        btn_limpiar.pack(side="left", padx=5)
        
        self.lbl_stats = ctk.CTkLabel(btn_frame, text="Caracteres: 0 | Frases: 0 | Bloques: 0", font=FONTS["small_bold"], text_color=COLORS["success"])
        self.lbl_stats.pack(side="right", padx=10)
        
        self.txt_guion = ctk.CTkTextbox(content, height=250, font=FONTS["mono"], fg_color=COLORS["bg_input"], text_color=COLORS["text_primary"], border_color=COLORS["border"], border_width=1)
        self.txt_guion.pack(fill="x", pady=10)
        self.txt_guion.bind("<KeyRelease>", self._actualizar_stats)
        self._crear_tip(content, "Pega tu guion aqui. Cada frase/oracion se convertira en una escena visual.")
        
        content2 = self._crear_seccion(scroll, "Analisis de Personajes", "🔍", COLORS["step_4"])
        btn_analizar = self._crear_boton_accion(content2, "ANALIZAR GUION", self._analizar_guion, color="success", icono="🔬", ancho=200)
        btn_analizar.pack(anchor="w", pady=5)
        
        self.lbl_estado_analisis = ctk.CTkLabel(content2, text="", font=FONTS["small"], text_color=COLORS["text_secondary"])
        self.lbl_estado_analisis.pack(anchor="w", pady=2)
        
        self.frame_ip = ctk.CTkFrame(content2, fg_color="transparent")
        self.frame_ip.pack(fill="x", pady=5)
        self.lbl_ip_detectada = ctk.CTkLabel(self.frame_ip, text="", font=FONTS["body_bold"], text_color=COLORS["success"])
        self.lbl_ip_detectada.pack(side="left")
        self.btn_aplicar_ip = ctk.CTkButton(self.frame_ip, text="Aplicar Estilo", command=self._aplicar_ip_detectada, font=FONTS["small_bold"], fg_color=COLORS["secondary"], width=120, height=30)
        
        self.txt_analisis = ctk.CTkTextbox(content2, height=150, font=FONTS["mono_small"], fg_color=COLORS["bg_input"], text_color=COLORS["text_secondary"])
        self.txt_analisis.pack(fill="x", pady=5)
        self._crear_tip(content2, "El analisis extrae CHARACTER DNA automaticamente para consistencia visual en VEO 3.1")
        
        nav_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        nav_frame.pack(fill="x", pady=15)
        btn_next = self._crear_boton_accion(nav_frame, "Siguiente: Estilo →", lambda: self.tabview.set("🎨 Estilo"), color="primary", ancho=200)
        btn_next.pack(side="right")
    
    def _crear_tab_estilo(self):
        scroll = ctk.CTkScrollableFrame(self.tab_estilo, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        content = self._crear_seccion(scroll, "Categoria de Estilo", "🎨", COLORS["step_2"])
        categorias = [("🇯🇵 Anime", "anime"), ("📚 Cuentos", "cuentos"), ("🎬 Animacion", "animacion"), ("📷 Realismo", "realismo"), ("🎮 Juegos", "juegos"), ("💻 Arte Digital", "arte_digital"), ("🖼️ Arte Clasico", "artistico"), ("💼 Corporativo", "corporativo"), ("📱 Social", "social")]
        cat_frame = ctk.CTkFrame(content, fg_color="transparent")
        cat_frame.pack(fill="x", pady=5)
        row1 = ctk.CTkFrame(cat_frame, fg_color="transparent")
        row1.pack(fill="x", pady=2)
        for texto, valor in categorias[:5]:
            ctk.CTkRadioButton(row1, text=texto, variable=self.categoria_estilo, value=valor, font=FONTS["small"], command=self._actualizar_estilos).pack(side="left", padx=8)
        row2 = ctk.CTkFrame(cat_frame, fg_color="transparent")
        row2.pack(fill="x", pady=2)
        for texto, valor in categorias[5:]:
            ctk.CTkRadioButton(row2, text=texto, variable=self.categoria_estilo, value=valor, font=FONTS["small"], command=self._actualizar_estilos).pack(side="left", padx=8)
        
        content2 = self._crear_seccion(scroll, "Estilo Especifico", "✨", COLORS["primary"])
        self.frame_estilos = ctk.CTkFrame(content2, fg_color="transparent")
        self.frame_estilos.pack(fill="x", pady=5)
        self.frame_estilos_2 = ctk.CTkFrame(content2, fg_color="transparent")
        self.frame_estilos_2.pack(fill="x", pady=2)
        
        content3 = self._crear_seccion(scroll, "Iluminacion Narrativa", "💡", COLORS["warning"])
        moods = [("Epico", "epico"), ("Heroico", "heroico"), ("Accion", "accion"), ("Misterioso", "misterioso"), ("Romantico", "romantico"), ("Melancolico", "melancolico"), ("Villain", "villain"), ("Neutro", "neutro")]
        mood_frame = ctk.CTkFrame(content3, fg_color="transparent")
        mood_frame.pack(fill="x", pady=5)
        row1 = ctk.CTkFrame(mood_frame, fg_color="transparent")
        row1.pack(fill="x", pady=2)
        for texto, valor in moods[:4]:
            ctk.CTkRadioButton(row1, text=texto, variable=self.mood_iluminacion, value=valor, font=FONTS["small"], command=self._auto_update_style_dna).pack(side="left", padx=10)
        row2 = ctk.CTkFrame(mood_frame, fg_color="transparent")
        row2.pack(fill="x", pady=2)
        for texto, valor in moods[4:]:
            ctk.CTkRadioButton(row2, text=texto, variable=self.mood_iluminacion, value=valor, font=FONTS["small"], command=self._auto_update_style_dna).pack(side="left", padx=10)
        
        content4 = self._crear_seccion(scroll, "Consistencia Visual (VEO 3.1)", "🎯", COLORS["success"])
        dna_frame = ctk.CTkFrame(content4, fg_color="transparent")
        dna_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(dna_frame, text="CHARACTER DNA:", font=FONTS["small_bold"], text_color=COLORS["success"]).pack(anchor="w")
        self.entry_character_dna = ctk.CTkEntry(dna_frame, textvariable=self.character_dna_var, font=FONTS["mono_small"], fg_color="#0a2a1a", text_color=COLORS["success"], border_color=COLORS["success"], height=35)
        self.entry_character_dna.pack(fill="x", pady=2)
        ctk.CTkLabel(dna_frame, text="Ej: Maria, young Hispanic woman, 17yo, long black hair, brown eyes, hospital scrubs", font=("Segoe UI", 10), text_color=COLORS["text_muted"]).pack(anchor="w")
        
        # Universo/Franquicia de los personajes
        universo_frame = ctk.CTkFrame(content4, fg_color="transparent")
        universo_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(universo_frame, text="UNIVERSO/FRANQUICIA:", font=FONTS["small_bold"], text_color=COLORS["warning"]).pack(anchor="w")
        universo_row = ctk.CTkFrame(universo_frame, fg_color="transparent")
        universo_row.pack(fill="x", pady=2)
        self.entry_universo = ctk.CTkEntry(universo_row, textvariable=self.universo_var, font=FONTS["mono_small"], fg_color="#2a1a0a", text_color=COLORS["warning"], border_color=COLORS["warning"], height=35, width=300, placeholder_text="Ej: Naruto, Dragon Ball, One Piece...")
        self.entry_universo.pack(side="left", padx=(0, 10))
        # Botones rapidos de universos comunes
        for univ in ["Naruto", "Dragon Ball", "One Piece", "Pokemon"]:
            ctk.CTkButton(universo_row, text=univ, command=lambda u=univ: self.universo_var.set(u), font=("Segoe UI", 10), fg_color=COLORS["bg_light"], hover_color=COLORS["warning"], width=70, height=28).pack(side="left", padx=2)
        ctk.CTkLabel(universo_frame, text="💡 Indica el universo/franquicia para que la IA entienda el contexto de los DNAs", font=("Segoe UI", 10), text_color=COLORS["text_muted"]).pack(anchor="w")
        
        style_frame = ctk.CTkFrame(content4, fg_color="transparent")
        style_frame.pack(fill="x", pady=10)
        style_header = ctk.CTkFrame(style_frame, fg_color="transparent")
        style_header.pack(fill="x")
        ctk.CTkLabel(style_header, text="STYLE DNA:", font=FONTS["small_bold"], text_color=COLORS["primary"]).pack(side="left")
        ctk.CTkButton(style_header, text="📋 Copiar de arriba", command=self._copiar_estilo_a_dna, font=FONTS["small"], fg_color=COLORS["secondary"], width=140, height=28).pack(side="right")
        self.entry_style_dna = ctk.CTkEntry(style_frame, textvariable=self.style_dna_var, font=FONTS["mono_small"], fg_color="#1a0a2a", text_color=COLORS["primary"], border_color=COLORS["primary"], height=35)
        self.entry_style_dna.pack(fill="x", pady=2)
        
        audio_frame = ctk.CTkFrame(content4, fg_color="transparent")
        audio_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(audio_frame, text="Opciones de Audio (VEO 3.1):", font=FONTS["small_bold"], text_color=COLORS["text_primary"]).pack(anchor="w")
        checks_frame = ctk.CTkFrame(audio_frame, fg_color="transparent")
        checks_frame.pack(fill="x", pady=5)
        ctk.CTkCheckBox(checks_frame, text="Sin dialogo/habla", variable=self.sin_dialogo, font=FONTS["small"], text_color=COLORS["error"]).pack(side="left", padx=10)
        ctk.CTkCheckBox(checks_frame, text="Sin musica", variable=self.sin_musica, font=FONTS["small"], text_color=COLORS["primary"]).pack(side="left", padx=10)
        ctk.CTkLabel(checks_frame, text="(Recomendado para voiceover)", font=("Segoe UI", 10), text_color=COLORS["text_muted"]).pack(side="left", padx=10)
        
        # Opcion de nombres reales (VEO 3 censura nombres)
        nombres_frame = ctk.CTkFrame(content4, fg_color="transparent")
        nombres_frame.pack(fill="x", pady=10)
        ctk.CTkCheckBox(nombres_frame, text="Permitir nombres reales de famosos", variable=self.permitir_nombres_reales, font=FONTS["small"], text_color=COLORS["success"], command=self._actualizar_modo_nombres).pack(side="left", padx=10)
        self.lbl_modo_nombres = ctk.CTkLabel(nombres_frame, text="Modo: Descripciones fisicas (compatible VEO 3)", font=FONTS["small"], text_color=COLORS["text_secondary"])
        self.lbl_modo_nombres.pack(side="left", padx=10)
        
        self._actualizar_estilos()
        
        nav_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        nav_frame.pack(fill="x", pady=15)
        btn_next = self._crear_boton_accion(nav_frame, "Siguiente: Generar →", lambda: self.tabview.set("⚙️ Generar"), color="primary", ancho=200)
        btn_next.pack(side="right")
    
    def _crear_tab_generar(self):
        scroll = ctk.CTkScrollableFrame(self.tab_generar, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        content = self._crear_seccion(scroll, "Orientacion", "📐", COLORS["step_3"])
        orient_frame = ctk.CTkFrame(content, fg_color="transparent")
        orient_frame.pack(fill="x", pady=5)
        ctk.CTkRadioButton(orient_frame, text="Horizontal 16:9 (YouTube)", variable=self.aspect_ratio, value="16:9", font=FONTS["body"], command=self._actualizar_stats).pack(side="left", padx=15)
        ctk.CTkRadioButton(orient_frame, text="Vertical 9:16 (TikTok/Shorts)", variable=self.aspect_ratio, value="9:16", font=FONTS["body"], command=self._actualizar_stats).pack(side="left", padx=15)
        
        content2 = self._crear_seccion(scroll, "Formato de Prompts", "🖼️", COLORS["primary"])
        fmt_frame = ctk.CTkFrame(content2, fg_color="transparent")
        fmt_frame.pack(fill="x", pady=5)
        ctk.CTkRadioButton(fmt_frame, text="1:1 VEO 3 (Browser Bot)", variable=self.formato_imagen, value="1:1", font=FONTS["body"], command=self._on_formato_change).pack(side="left", padx=10)
        ctk.CTkRadioButton(fmt_frame, text="Grid 2x2 (Imagenes)", variable=self.formato_imagen, value="grid_2x2", font=FONTS["body"], command=self._on_formato_change).pack(side="left", padx=10)
        ctk.CTkRadioButton(fmt_frame, text="SORA (Manual)", variable=self.formato_imagen, value="sora", font=FONTS["body"], command=self._on_formato_change).pack(side="left", padx=10)

        # Nota explicativa
        self.lbl_formato_nota = ctk.CTkLabel(content2, text="💡 1:1 VEO 3 = Para Browser Bot automatico | SORA = Para usar manualmente", font=FONTS["small"], text_color=COLORS["text_muted"])
        self.lbl_formato_nota.pack(anchor="w", pady=(0, 5))
        
        self.frame_densidad = ctk.CTkFrame(content2, fg_color="transparent")
        self.frame_densidad.pack(fill="x", pady=8)
        ctk.CTkLabel(self.frame_densidad, text="Densidad:", font=FONTS["small_bold"], text_color=COLORS["text_primary"]).pack(side="left", padx=(0, 10))
        ctk.CTkRadioButton(self.frame_densidad, text="1 frase = 1 bloque", variable=self.densidad, value=1, font=FONTS["small"], command=self._actualizar_stats).pack(side="left", padx=5)
        ctk.CTkRadioButton(self.frame_densidad, text="2 frases = 1 bloque", variable=self.densidad, value=2, font=FONTS["small"], command=self._actualizar_stats).pack(side="left", padx=5)
        ctk.CTkRadioButton(self.frame_densidad, text="3 frases = 1 bloque", variable=self.densidad, value=3, font=FONTS["small"], command=self._actualizar_stats).pack(side="left", padx=5)
        
        self.frame_sora = ctk.CTkFrame(content2, fg_color=COLORS["bg_light"], corner_radius=10)
        self._crear_config_sora()
        
        self.lbl_estimacion = ctk.CTkLabel(content2, text="", font=FONTS["body_bold"], text_color=COLORS["primary"])
        self.lbl_estimacion.pack(fill="x", pady=10)
        
        content3 = self._crear_seccion(scroll, "Configuracion de APIs", "🔑", COLORS["text_muted"])
        ia_frame = ctk.CTkFrame(content3, fg_color="transparent")
        ia_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(ia_frame, text="IA:", font=FONTS["small_bold"], width=80).pack(side="left")
        ctk.CTkRadioButton(ia_frame, text="Claude", variable=self.api_ia, value="claude", font=FONTS["small"]).pack(side="left", padx=10)
        ctk.CTkRadioButton(ia_frame, text="DeepSeek", variable=self.api_ia, value="deepseek", font=FONTS["small"]).pack(side="left", padx=10)
        
        keys_frame = ctk.CTkFrame(content3, fg_color="transparent")
        keys_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(keys_frame, text="Claude:", font=FONTS["small"], width=70).pack(side="left")
        ctk.CTkEntry(keys_frame, textvariable=self.claude_api_key, show="*", width=250, font=FONTS["small"], height=30).pack(side="left", padx=5)
        ctk.CTkLabel(keys_frame, text="DeepSeek:", font=FONTS["small"], width=70).pack(side="left", padx=(15, 0))
        ctk.CTkEntry(keys_frame, textvariable=self.deepseek_api_key, show="*", width=250, font=FONTS["small"], height=30).pack(side="left", padx=5)
        
        out_frame = ctk.CTkFrame(content3, fg_color="transparent")
        out_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(out_frame, text="Carpeta:", font=FONTS["small"], width=70).pack(side="left")
        ctk.CTkEntry(out_frame, textvariable=self.carpeta_salida, width=400, font=FONTS["small"], height=30).pack(side="left", padx=5)
        ctk.CTkButton(out_frame, text="📁", command=self._seleccionar_carpeta, width=40, height=30).pack(side="left", padx=5)
        ctk.CTkButton(out_frame, text="Guardar Config", command=self._guardar_config, font=FONTS["small"], fg_color=COLORS["success"], width=120, height=30).pack(side="left", padx=10)
        
        content4 = self._crear_seccion(scroll, "Generar Prompts", "⚡", COLORS["success"])
        gen_frame = ctk.CTkFrame(content4, fg_color="transparent")
        gen_frame.pack(fill="x", pady=10)
        btn_generar = self._crear_boton_accion(gen_frame, "GENERAR JSON", self._generar_json, color="success", icono="🚀", ancho=200)
        btn_generar.pack(side="left", padx=5)
        
        if not STANDALONE or self.embedded:
            btn_img = self._crear_boton_accion(gen_frame, "SOLO IMAGENES", self.enviar_a_imagenes, color="cyan", icono="🖼️", ancho=160)
            btn_img.pack(side="left", padx=5)
            btn_video = self._crear_boton_accion(gen_frame, "SOLO VIDEO", self.enviar_a_video_auto, color="error", icono="🎬", ancho=140)
            btn_video.pack(side="left", padx=5)
        
        self.lbl_estado_json = ctk.CTkLabel(gen_frame, text="", font=FONTS["small"], text_color=COLORS["text_secondary"])
        self.lbl_estado_json.pack(side="left", padx=20)
        
        self._on_formato_change()
    
    def _crear_config_sora(self):
        ctk.CTkLabel(self.frame_sora, text="⚙️ CONFIGURACION SORA VIDEO", font=FONTS["body_bold"], text_color=COLORS["accent_pink"]).pack(anchor="w", padx=15, pady=(12, 8))

        # 1:1 Single options
        single_frame = ctk.CTkFrame(self.frame_sora, fg_color="transparent")
        single_frame.pack(fill="x", padx=15, pady=3)
        ctk.CTkLabel(single_frame, text="1:1 Simple:", font=FONTS["small_bold"], width=80).pack(side="left")
        for texto, valor in [("Cuadrado", "1x1"), ("Horizontal", "1x1_h"), ("Vertical", "1x1_v")]:
            ctk.CTkRadioButton(single_frame, text=texto, variable=self.sora_grid_format, value=valor, font=FONTS["small"], command=self._on_grid_change).pack(side="left", padx=8)
        ctk.CTkLabel(single_frame, text="(1 prompt/escena)", font=("Segoe UI", 10), text_color=COLORS["text_muted"]).pack(side="left", padx=10)

        h_frame = ctk.CTkFrame(self.frame_sora, fg_color="transparent")
        h_frame.pack(fill="x", padx=15, pady=3)
        ctk.CTkLabel(h_frame, text="Horizontal:", font=FONTS["small_bold"], width=80).pack(side="left")
        for texto, valor in [("2×2 (4p)", "2x2"), ("2×3 (6p)", "2x3"), ("3×3 (9p)", "3x3")]:
            ctk.CTkRadioButton(h_frame, text=texto, variable=self.sora_grid_format, value=valor, font=FONTS["small"], command=self._on_grid_change).pack(side="left", padx=8)

        v_frame = ctk.CTkFrame(self.frame_sora, fg_color="transparent")
        v_frame.pack(fill="x", padx=15, pady=3)
        ctk.CTkLabel(v_frame, text="Vertical:", font=FONTS["small_bold"], width=80).pack(side="left")
        for texto, valor in [("1×4 (4p)", "1x4"), ("1×6 (6p)", "1x6")]:
            ctk.CTkRadioButton(v_frame, text=texto, variable=self.sora_grid_format, value=valor, font=FONTS["small"], command=self._on_grid_change).pack(side="left", padx=8)
        ctk.CTkLabel(v_frame, text="(Shorts/TikTok)", font=("Segoe UI", 10), text_color=COLORS["text_muted"]).pack(side="left", padx=10)

        # Densidad para SORA
        self.frame_densidad_sora = ctk.CTkFrame(self.frame_sora, fg_color="transparent")
        self.frame_densidad_sora.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(self.frame_densidad_sora, text="Densidad:", font=FONTS["small_bold"], width=80).pack(side="left")
        self.sora_densidad = tk.IntVar(value=1)
        ctk.CTkRadioButton(self.frame_densidad_sora, text="1 frase = 1 prompt", variable=self.sora_densidad, value=1, font=FONTS["small"], command=self._actualizar_stats).pack(side="left", padx=5)
        ctk.CTkRadioButton(self.frame_densidad_sora, text="2 frases = 1 prompt", variable=self.sora_densidad, value=2, font=FONTS["small"], command=self._actualizar_stats).pack(side="left", padx=5)
        ctk.CTkRadioButton(self.frame_densidad_sora, text="3 frases = 1 prompt", variable=self.sora_densidad, value=3, font=FONTS["small"], command=self._actualizar_stats).pack(side="left", padx=5)
        
        bd_frame = ctk.CTkFrame(self.frame_sora, fg_color="transparent")
        bd_frame.pack(fill="x", padx=15, pady=8)
        ctk.CTkLabel(bd_frame, text="Bloques:", font=FONTS["small_bold"], width=60).pack(side="left")
        self.spin_bloques_sora = ctk.CTkEntry(bd_frame, width=50, height=30, font=FONTS["body_bold"])
        self.spin_bloques_sora.pack(side="left", padx=5)
        self.spin_bloques_sora.insert(0, "3")
        ctk.CTkLabel(bd_frame, text="Duracion:", font=FONTS["small_bold"], width=70).pack(side="left", padx=(20, 5))
        for dur in ["5", "10", "15", "20"]:
            ctk.CTkRadioButton(bd_frame, text=f"{dur}s", variable=self.sora_duracion, value=dur, font=FONTS["small"], command=self._actualizar_stats).pack(side="left", padx=5)
        
        self.lbl_sora_calc = ctk.CTkLabel(self.frame_sora, text="= 12 prompts | ~30s video | 3 grids", font=FONTS["small_bold"], text_color=COLORS["primary"])
        self.lbl_sora_calc.pack(anchor="w", padx=15, pady=5)
        
        ancla_frame = ctk.CTkFrame(self.frame_sora, fg_color="transparent")
        ancla_frame.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(ancla_frame, text="Ancla Visual:", font=FONTS["small_bold"], width=80).pack(side="left")
        ctk.CTkEntry(ancla_frame, textvariable=self.sora_ancla_visual, width=300, font=FONTS["small"], placeholder_text="ej: blue backpack, red scarf").pack(side="left", padx=5)
        
        opts_frame = ctk.CTkFrame(self.frame_sora, fg_color="transparent")
        opts_frame.pack(fill="x", padx=15, pady=(5, 12))
        ctk.CTkCheckBox(opts_frame, text="Verbos de accion", variable=self.sora_incluir_acciones, font=FONTS["small"]).pack(side="left", padx=10)
        ctk.CTkCheckBox(opts_frame, text="Formato SCENE #N", variable=self.sora_formato_scene, font=FONTS["small"]).pack(side="left", padx=10)
        ctk.CTkCheckBox(opts_frame, text="Timestamps", variable=self.sora_timestamps, font=FONTS["small"]).pack(side="left", padx=10)
    
    def _crear_tab_resultado(self):
        scroll = ctk.CTkScrollableFrame(self.tab_resultado, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        content = self._crear_seccion(scroll, "JSON Generado", "📄", COLORS["step_5"])
        btn_frame = ctk.CTkFrame(content, fg_color="transparent")
        btn_frame.pack(fill="x", pady=5)
        btn_guardar = self._crear_boton_accion(btn_frame, "Guardar JSON", self._guardar_todo, color="primary", icono="💾", ancho=140)
        btn_guardar.pack(side="left", padx=5)
        btn_cargar = self._crear_boton_accion(btn_frame, "Cargar JSON", self._cargar_json, color="cyan", icono="📂", ancho=130)
        btn_cargar.pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="📋 Ver Prompts", command=self._ver_prompts_sora, font=FONTS["small_bold"], fg_color=COLORS["accent_pink"], width=120, height=35).pack(side="left", padx=5)
        
        self.lbl_validacion = ctk.CTkLabel(content, text="", font=FONTS["small_bold"], text_color=COLORS["success"])
        self.lbl_validacion.pack(anchor="w", pady=5)
        
        self.txt_json_preview = ctk.CTkTextbox(content, height=300, font=FONTS["mono_small"], fg_color=COLORS["bg_input"], text_color=COLORS["success"])
        self.txt_json_preview.pack(fill="x", pady=5)
        
        content2 = self._crear_seccion(scroll, "Audio", "🔊", COLORS["warning"])
        audio_frame = ctk.CTkFrame(content2, fg_color="transparent")
        audio_frame.pack(fill="x", pady=5)
        ctk.CTkRadioButton(audio_frame, text="Edge TTS (Gratis)", variable=self.api_audio, value="edge_tts", font=FONTS["small"]).pack(side="left", padx=10)
        ctk.CTkRadioButton(audio_frame, text="ElevenLabs", variable=self.api_audio, value="elevenlabs", font=FONTS["small"]).pack(side="left", padx=10)
        ctk.CTkRadioButton(audio_frame, text="Fish Audio", variable=self.api_audio, value="fish", font=FONTS["small"]).pack(side="left", padx=10)

        # Selector de voz Edge TTS
        voice_frame = ctk.CTkFrame(content2, fg_color="transparent")
        voice_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(voice_frame, text="Voz Edge TTS:", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(side="left", padx=(0, 10))
        self.edge_voice = tk.StringVar(value="es-ES-AlvaroNeural")
        edge_voices = [
            ("Alvaro (ES)", "es-ES-AlvaroNeural"),
            ("Elena (ES)", "es-ES-ElviraNeural"),
            ("Jorge (MX)", "es-MX-JorgeNeural"),
            ("Dalia (MX)", "es-MX-DaliaNeural"),
            ("Gonzalo (AR)", "es-AR-TomasNeural"),
            ("Elena (AR)", "es-AR-ElenaNeural"),
        ]
        self.combo_edge_voice = ctk.CTkComboBox(voice_frame, values=[v[0] for v in edge_voices], width=150, font=FONTS["small"])
        self.combo_edge_voice.pack(side="left", padx=5)
        self.combo_edge_voice.set("Alvaro (ES)")
        self._edge_voice_map = {v[0]: v[1] for v in edge_voices}

        btn_frame_audio = ctk.CTkFrame(content2, fg_color="transparent")
        btn_frame_audio.pack(fill="x", pady=5)
        btn_audio = self._crear_boton_accion(btn_frame_audio, "Generar Audios", self._generar_todos_audios, color="warning", icono="🔊", ancho=160)
        btn_audio.pack(side="left", padx=20)
        self.lbl_estado_audio = ctk.CTkLabel(audio_frame, text="", font=FONTS["small"], text_color=COLORS["text_secondary"])
        self.lbl_estado_audio.pack(side="left", padx=10)
        
        self.progress_audio = ctk.CTkProgressBar(content2, width=500, height=15)
        self.progress_audio.pack(fill="x", pady=8)
        self.progress_audio.set(0)
        
        content3 = self._crear_seccion(scroll, "Log de Actividad", "📝", COLORS["text_muted"])
        self.txt_log = ctk.CTkTextbox(content3, height=150, font=FONTS["mono_small"], fg_color="#0a0a0f", text_color="#00ff00")
        self.txt_log.pack(fill="x", pady=5)

    
    # ========================================================================
    # FUNCIONES AUXILIARES
    # ========================================================================
    
    def log(self, msg: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        if hasattr(self, 'txt_log'):
            self.txt_log.insert("end", f"[{timestamp}] {msg}\n")
            self.txt_log.see("end")
        self.root.update_idletasks()
    
    def _seleccionar_carpeta(self):
        carpeta = filedialog.askdirectory()
        if carpeta:
            self.carpeta_salida.set(carpeta)
            self.log(f"Carpeta seleccionada: {carpeta}")
    
    def _cargar_guion(self):
        archivo = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if archivo:
            try:
                with open(archivo, 'r', encoding='utf-8') as f:
                    contenido = f.read()
                self.txt_guion.delete("1.0", "end")
                self.txt_guion.insert("1.0", contenido)
                self._contar_frases()
                self.log(f"[OK] Guion cargado: {archivo}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar: {e}")
    
    def _limpiar_guion(self):
        self.txt_guion.delete("1.0", "end")
        self.frases_guion = []
        self._actualizar_stats()
    
    def _dividir_en_frases(self, texto: str) -> List[str]:
        texto = texto.strip()
        parrafos = [p.strip() for p in texto.split('\n') if p.strip()]
        frases = []
        for parrafo in parrafos:
            subfrases = re.split(r'(?<=[.!?])\s+', parrafo)
            for sf in subfrases:
                sf = sf.strip()
                if sf:
                    frases.append(sf)
        return frases
    
    def _contar_frases(self):
        texto = self.txt_guion.get("1.0", "end").strip()
        self.frases_guion = self._dividir_en_frases(texto)
        self._actualizar_stats()
    
    def _actualizar_stats(self, event=None):
        texto = self.txt_guion.get("1.0", "end").strip()
        chars = len(texto)
        if not self.frases_guion:
            self.frases_guion = self._dividir_en_frases(texto)
        n_frases = len(self.frases_guion)
        formato = self.formato_imagen.get()
        densidad = self.densidad.get()

        if formato == "sora":
            grid_format = self.sora_grid_format.get()
            grid_info = SORA_GRID_FORMATS.get(grid_format, SORA_GRID_FORMATS["2x2"])
            paneles = grid_info["paneles"]
            duracion = int(self.sora_duracion.get())

            # Para formatos 1x1, usar densidad de SORA
            if grid_format.startswith("1x1"):
                sora_densidad = self.sora_densidad.get() if hasattr(self, 'sora_densidad') else 1
                n_bloques = max(1, (n_frases + sora_densidad - 1) // sora_densidad) if n_frases > 0 else 0
                n_prompts = n_bloques
                duracion_total = n_bloques * duracion
                formato_desc = f"{n_bloques} prompts (densidad: {sora_densidad})"
            else:
                # Para grids multi-panel, usar numero de bloques manual
                try:
                    n_bloques = int(self.spin_bloques_sora.get())
                except:
                    n_bloques = 3
                n_prompts = n_bloques * paneles
                duracion_total = n_bloques * duracion
                formato_desc = f"{n_bloques} grids × {paneles} = {n_prompts} prompts"

            if hasattr(self, 'lbl_sora_calc'):
                self.lbl_sora_calc.configure(text=f"= {n_prompts} prompts | ~{duracion_total}s video | {n_bloques} bloques")
            duracion_str = f"~{duracion_total}s video"
        else:
            n_bloques = max(1, (n_frases + densidad - 1) // densidad) if n_frases > 0 else 0
            if formato == "grid_2x2":
                n_prompts = n_bloques * 4
                formato_desc = f"{n_bloques} grids × 4 = {n_prompts} prompts"
                palabras = len(texto.split())
                minutos_estimados = palabras / 150 if palabras > 0 else 0
                duracion_str = f"~{minutos_estimados:.1f} min audio"
            else:
                # Modo 1:1 VEO 3 - cada clip ~5-8 segundos
                n_prompts = n_bloques
                formato_desc = f"{n_bloques} clips VEO 3"
                # Estimar duracion: palabras/150 = minutos de audio, o clips * 6s promedio
                palabras = len(texto.split())
                segundos_audio = (palabras / 150) * 60 if palabras > 0 else 0
                segundos_video = n_bloques * 6  # ~6s promedio por clip VEO 3
                duracion_str = f"~{int(segundos_audio)}s audio | ~{segundos_video}s video"

        if hasattr(self, 'lbl_stats'):
            self.lbl_stats.configure(text=f"Caracteres: {chars:,} | Frases: {n_frases} | Bloques: {n_bloques}")
        if hasattr(self, 'lbl_estimacion'):
            self.lbl_estimacion.configure(text=f"📊 {formato_desc} | {duracion_str} | {self.aspect_ratio.get()} | {self.categoria_estilo.get().title()}")
    
    def _on_formato_change(self):
        formato = self.formato_imagen.get()
        if formato == "sora":
            self.frame_densidad.pack_forget()
            self.frame_sora.pack(fill="x", pady=8)
        else:
            self.frame_sora.pack_forget()
            self.frame_densidad.pack(fill="x", pady=8)
        self._actualizar_stats()
    
    def _on_grid_change(self):
        grid_format = self.sora_grid_format.get()
        grid_info = SORA_GRID_FORMATS.get(grid_format, {})
        orientacion = grid_info.get("orientacion", "horizontal")
        if orientacion == "vertical":
            self.sora_resolucion.set("720x1280")
        elif orientacion == "cuadrado":
            self.sora_resolucion.set("1024x1024")
        else:
            self.sora_resolucion.set("1280x720")
        self._actualizar_stats()
    
    def _actualizar_estilos(self):
        for widget in self.frame_estilos.winfo_children():
            widget.destroy()
        for widget in self.frame_estilos_2.winfo_children():
            widget.destroy()
        categoria = self.categoria_estilo.get()
        estilos_dict = ESTILOS_TODOS.get(categoria, ESTILOS_ANIME)
        nombres_estilos = {
            "shinkai": "Shinkai", "ghibli": "Ghibli", "trigger": "Trigger", "ufotable": "Ufotable",
            "kyoani": "KyoAni", "mappa": "MAPPA", "pierrot": "Pierrot", "toei": "Toei",
            "shonen": "Shonen", "seinen": "Seinen", "retro90s": "90s Retro", "chibi": "Chibi",
            "watercolor": "Acuarela", "disney_classic": "Disney", "pixar_3d": "Pixar 3D",
            "cartoon_simple": "Cartoon", "fairytale": "Cuento", "popup_book": "Pop-up",
            "dreamworks": "DreamWorks", "cartoon_network": "CN",
            "photorealistic": "Fotorrealista", "cinematic": "Cinematico", "portrait_photo": "Retrato",
            "concept_art": "Concept Art", "fantasy_art": "Fantasia", "sci_fi": "Sci-Fi",
            "oil_painting": "Oleo", "impressionist": "Impresionista", "pop_art": "Pop Art",
            "infographic": "Infografia", "flat_design": "Flat", "isometric": "Isometrico",
            "instagram": "Instagram", "tiktok_viral": "TikTok", "youtube_thumb": "YouTube",
            "fortnite": "Fortnite", "minecraft": "Minecraft", "roblox": "Roblox", "gta": "GTA",
            "valorant": "Valorant", "league": "LoL", "pokemon": "Pokemon", "genshin": "Genshin"
        }
        estilos = list(estilos_dict.keys())
        for estilo in estilos[:6]:
            nombre = nombres_estilos.get(estilo, estilo.title())
            ctk.CTkRadioButton(self.frame_estilos, text=nombre, variable=self.estilo_anime, value=estilo, font=FONTS["small"], command=self._auto_update_style_dna).pack(side="left", padx=5)
        for estilo in estilos[6:]:
            nombre = nombres_estilos.get(estilo, estilo.title())
            ctk.CTkRadioButton(self.frame_estilos_2, text=nombre, variable=self.estilo_anime, value=estilo, font=FONTS["small"], command=self._auto_update_style_dna).pack(side="left", padx=5)
        if estilos:
            self.estilo_anime.set(estilos[0])
        self.root.after(100, self._copiar_estilo_a_dna)
    
    def _auto_update_style_dna(self):
        self.root.after(50, self._copiar_estilo_a_dna)
    
    def _copiar_estilo_a_dna(self):
        categoria = self.categoria_estilo.get()
        estilo = self.estilo_anime.get()
        iluminacion = self.mood_iluminacion.get()
        estilos_categoria = ESTILOS_TODOS.get(categoria, ESTILOS_ANIME)
        style_base = estilos_categoria.get(estilo, f"{estilo} style, high quality")
        if len(style_base) > 100:
            style_base = style_base[:style_base[:100].rfind(',')] if ',' in style_base[:100] else style_base[:100]
        lighting = ILUMINACION_NARRATIVA.get(iluminacion, "cinematic lighting")
        if len(lighting) > 60:
            lighting = lighting[:lighting[:60].rfind(',')] if ',' in lighting[:60] else lighting[:60]
        style_dna = f"{style_base}, {lighting}"
        self.style_dna_var.set(style_dna)
    
    def _auto_extraer_character_dna(self, analisis_text):
        lines = analisis_text.split('\n')
        found_dnas = []
        for line in lines:
            if 'CHARACTER_DNA:' in line or 'CHARACTER DNA:' in line:
                if ':' in line:
                    dna = line.split(':', 1)[1].strip()
                    dna = dna.replace('**', '').replace('*', '').strip()
                    if dna and len(dna) > 20:
                        found_dnas.append(dna)
        if not found_dnas:
            for line in lines:
                line_lower = line.lower()
                if any(attr in line_lower for attr in ['hair', 'eyes', 'wearing', 'year old', 'skin', 'build']):
                    clean_line = line.strip().lstrip('-*').strip()
                    if len(clean_line) > 20:
                        found_dnas.append(clean_line)
        if found_dnas:
            if len(found_dnas) > 1:
                self.all_character_dnas = found_dnas
                combined = " | ".join(found_dnas[:4])
                self.character_dna_var.set(combined)
                self.log(f"[OK] {len(found_dnas)} CHARACTER DNAs extraidos")
            else:
                self.character_dna_var.set(found_dnas[0])
                self.log(f"[OK] CHARACTER DNA extraido: {found_dnas[0][:50]}...")
    
    def cargar_guion_de_modulo(self):
        if STANDALONE:
            messagebox.showinfo("Info", "Solo disponible en STUD.I.A ULTIMATE")
            return
        guion = get_current_guion()
        if guion:
            self.txt_guion.delete("1.0", "end")
            self.txt_guion.insert("1.0", guion)
            self._contar_frases()
            self.log("[OK] Guion cargado desde modulo")
        else:
            messagebox.showinfo("Info", "No hay guion disponible")
    
    # ========================================================================
    # CONFIGURACION
    # ========================================================================
    
    def _cargar_config(self):
        try:
            if not STANDALONE:
                claude_key = get_claude_key()
                deepseek_key = get_deepseek_key()
                elevenlabs_key = get_elevenlabs_key()
                if claude_key:
                    self.claude_api_key.set(claude_key)
                if deepseek_key:
                    self.deepseek_api_key.set(deepseek_key)
                if elevenlabs_key:
                    self.elevenlabs_api_key.set(elevenlabs_key)
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    cfg = json.load(f)
                if not self.claude_api_key.get():
                    self.claude_api_key.set(cfg.get("claude_api_key", ""))
                if not self.deepseek_api_key.get():
                    self.deepseek_api_key.set(cfg.get("deepseek_api_key", ""))
                if not self.elevenlabs_api_key.get():
                    self.elevenlabs_api_key.set(cfg.get("elevenlabs_api_key", ""))
                self.fish_api_key.set(cfg.get("fish_api_key", ""))
                self.carpeta_salida.set(cfg.get("carpeta_salida", str(Path.home() / "STUDIA_Projects")))
                self.api_ia.set(cfg.get("api_ia", "claude"))
                self.estilo_anime.set(cfg.get("estilo_anime", "shonen"))
                self.categoria_estilo.set(cfg.get("categoria_estilo", "anime"))
                self.mood_iluminacion.set(cfg.get("mood_iluminacion", "epico"))
        except Exception as e:
            print(f"Error cargando config: {e}")
    
    def _guardar_config(self):
        try:
            cfg = {
                "claude_api_key": self.claude_api_key.get(),
                "deepseek_api_key": self.deepseek_api_key.get(),
                "elevenlabs_api_key": self.elevenlabs_api_key.get(),
                "elevenlabs_voice_id": self.elevenlabs_voice_id.get(),
                "fish_api_key": self.fish_api_key.get(),
                "carpeta_salida": self.carpeta_salida.get(),
                "api_ia": self.api_ia.get(),
                "api_audio": self.api_audio.get(),
                "estilo_anime": self.estilo_anime.get(),
                "categoria_estilo": self.categoria_estilo.get(),
                "mood_iluminacion": self.mood_iluminacion.get()
            }
            with open(self.config_file, 'w') as f:
                json.dump(cfg, f, indent=2)
            self.log("[OK] Configuracion guardada")
            if not STANDALONE:
                config.claude_api_key = self.claude_api_key.get()
                config.deepseek_api_key = self.deepseek_api_key.get()
                config.save()
        except Exception as e:
            self.log(f"Error guardando config: {e}")

    
    # ========================================================================
    # LLAMADAS API
    # ========================================================================
    
    def _llamar_api_ia(self, system_prompt: str, user_prompt: str, max_tokens: int = 16000) -> Optional[str]:
        api = self.api_ia.get()
        if api == "claude":
            return self._llamar_claude(system_prompt, user_prompt, max_tokens)
        else:
            return self._llamar_deepseek(system_prompt, user_prompt, max_tokens)
    
    def _llamar_claude(self, system_prompt: str, user_prompt: str, max_tokens: int) -> Optional[str]:
        api_key = self.claude_api_key.get().strip()
        if not api_key:
            messagebox.showerror("Error", "Falta API Key de Claude")
            return None
        try:
            headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
            data = {"model": "claude-sonnet-4-20250514", "max_tokens": max_tokens, "system": system_prompt, "messages": [{"role": "user", "content": user_prompt}]}
            response = requests.post("https://api.anthropic.com/v1/messages", headers=headers, json=data, timeout=600)
            if response.status_code == 200:
                return response.json()["content"][0]["text"]
            else:
                self.log(f"Error Claude: {response.status_code}")
                return None
        except Exception as e:
            self.log(f"Error: {e}")
            return None
    
    def _llamar_deepseek(self, system_prompt: str, user_prompt: str, max_tokens: int) -> Optional[str]:
        api_key = self.deepseek_api_key.get().strip()
        if not api_key:
            messagebox.showerror("Error", "Falta API Key de DeepSeek")
            return None
        try:
            headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
            data = {"model": "deepseek-chat", "messages": [{"role": "system", "content": system_prompt[:6000]}, {"role": "user", "content": user_prompt}], "max_tokens": min(max_tokens, 8000), "temperature": 0.7}
            response = requests.post("https://api.deepseek.com/v1/chat/completions", headers=headers, json=data, timeout=300)
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"]
            else:
                self.log(f"Error DeepSeek: {response.status_code}")
                return None
        except Exception as e:
            self.log(f"Error: {e}")
            return None
    
    # ========================================================================
    # ANALISIS Y DETECCION
    # ========================================================================
    
    def _detectar_ip(self, texto: str) -> Optional[Dict]:
        texto_lower = texto.lower()
        mejor_match = None
        mejor_score = 0
        for ip_key, ip_data in IP_DETECTION.items():
            keywords = ip_data["keywords"]
            score = sum(1 for kw in keywords if kw.lower() in texto_lower)
            # Reducido a 1 keyword para detectar mejor (antes era 3)
            if score >= 1 and score > mejor_score:
                mejor_score = score
                mejor_match = {"key": ip_key, "nombre": ip_data["nombre"], "estilo": ip_data["estilo"], "categoria": ip_data["categoria"], "iluminacion": ip_data["iluminacion"], "score": score, "keywords_found": [kw for kw in keywords if kw.lower() in texto_lower]}
        return mejor_match
    
    def _aplicar_ip_detectada(self):
        if not self.ip_detectada_data:
            return
        ip = self.ip_detectada_data
        self.categoria_estilo.set(ip["categoria"])
        self._actualizar_estilos()
        self.estilo_anime.set(ip["estilo"])
        self.mood_iluminacion.set(ip["iluminacion"])
        # Auto-rellenar el universo
        self.universo_var.set(ip["nombre"])
        self._actualizar_stats()
        self.lbl_ip_detectada.configure(text=f"✅ {ip['nombre']} APLICADO", text_color=COLORS["success"])
        self.btn_aplicar_ip.pack_forget()
        self.log(f"[OK] Estilo aplicado: {ip['nombre']}")
        self.log(f"[OK] Universo configurado: {ip['nombre']}")
    
    def _analizar_guion(self):
        guion = self.txt_guion.get("1.0", "end").strip()
        if not guion:
            messagebox.showwarning("Aviso", "Primero introduce un guion")
            return
        self.lbl_estado_analisis.configure(text="⏳ Analizando...", text_color=COLORS["primary"])
        self.lbl_ip_detectada.configure(text="")
        self.btn_aplicar_ip.pack_forget()
        self.log("Analizando guion...")
        
        ip_detectada = self._detectar_ip(guion)
        if ip_detectada:
            self.ip_detectada_data = ip_detectada
            self.lbl_ip_detectada.configure(text=f"🎯 IP DETECTADA: {ip_detectada['nombre']} ({ip_detectada['score']} coincidencias)", text_color=COLORS["primary"])
            self.btn_aplicar_ip.pack(side="left", padx=10)
            self.log(f"🎯 IP detectada: {ip_detectada['nombre']}")
        else:
            self.ip_detectada_data = None
            self.lbl_ip_detectada.configure(text="No se detecto IP especifica", text_color=COLORS["text_muted"])
        
        def thread_func():
            try:
                ip_context = ""
                if ip_detectada:
                    ip_key = ip_detectada.get('key', '').lower()
                    ip_nombre = ip_detectada.get('nombre', '')
                    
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
- Si el guion menciona un personaje conocido, usa sus características visuales canónicas
- Incluye los rasgos distintivos del universo en cada CHARACTER DNA
- Los personajes deben verse como en el anime/manga/juego original
═══════════════════════════════════════════════════════════════════════════════
"""
                    else:
                        ip_context = f"""
IMPORTANTE: Este guion esta basado en el universo de {ip_nombre}.
Los CHARACTER DNA deben describir a los personajes con el estilo visual de {ip_nombre}.
Incluye detalles visuales caracteristicos de la franquicia (vestimenta, accesorios, rasgos distintivos del anime/serie).
"""
                prompt = f"""Analiza este guion y extrae:
1. CHARACTER DNA (para cada personaje principal, max 4):
   Formato: CHARACTER_DNA: [Nombre], [gender], [age], [ethnicity], [build], [hair], [eyes], [features], [clothing], [accessories]
   IMPORTANTE: Describe los personajes con sus rasgos visuales caracteristicos de la franquicia.
2. ESCENARIOS con descripcion visual EN INGLES
3. ESTILO VISUAL detectado
4. TONO EMOCIONAL
{ip_context}
GUION:
---
{guion}
---"""
                resultado = self._llamar_api_ia(SYSTEM_PROMPT_ANALISIS, prompt)
                if resultado:
                    self.metadata_text = resultado
                    self.txt_analisis.delete("1.0", "end")
                    self.txt_analisis.insert("1.0", resultado)
                    self.lbl_estado_analisis.configure(text="✅ Analisis completado", text_color=COLORS["success"])
                    self.log("[OK] Analisis completado")
                    if not self.character_dna_var.get().strip():
                        self._auto_extraer_character_dna(resultado)
                else:
                    self.lbl_estado_analisis.configure(text="❌ Error", text_color=COLORS["error"])
            except Exception as e:
                self.log(f"Error: {e}")
                self.lbl_estado_analisis.configure(text="❌ Error", text_color=COLORS["error"])
        threading.Thread(target=thread_func, daemon=True).start()

    
    # ========================================================================
    # GENERACION JSON - FUNCION PRINCIPAL
    # ========================================================================
    
    def _generar_json(self):
        """Generar JSON cinematografico con POVs, iluminacion y estilos"""
        guion = self.txt_guion.get("1.0", "end").strip()
        if not guion:
            messagebox.showwarning("Aviso", "Primero introduce un guion")
            return
        if not self.frases_guion:
            self._contar_frases()
        
        formato = self.formato_imagen.get()
        densidad = self.densidad.get()
        estilo = self.estilo_anime.get()
        categoria = self.categoria_estilo.get()
        mood = self.mood_iluminacion.get()
        aspect = self.aspect_ratio.get()
        n_frases = len(self.frases_guion)
        
        # Calcular bloques segun formato
        if formato == "sora":
            grid_format = self.sora_grid_format.get()
            grid_info = SORA_GRID_FORMATS.get(grid_format, SORA_GRID_FORMATS["2x2"])
            paneles = grid_info["paneles"]

            # Para formatos 1x1, usar densidad
            if grid_format.startswith("1x1"):
                sora_densidad = self.sora_densidad.get() if hasattr(self, 'sora_densidad') else 1
                n_bloques_esperados = max(1, (n_frases + sora_densidad - 1) // sora_densidad)
                self.log(f"Modo SORA {grid_format}: {n_bloques_esperados} prompts (densidad: {sora_densidad})")
            else:
                try:
                    n_bloques_esperados = int(self.spin_bloques_sora.get())
                except:
                    n_bloques_esperados = 3
                self.log(f"Modo SORA {grid_format}: {n_bloques_esperados} bloques x {paneles} = {n_bloques_esperados * paneles} prompts")
            self.log(f"Opciones: Acciones={self.sora_incluir_acciones.get()}, SCENE#={self.sora_formato_scene.get()}, Timestamps={self.sora_timestamps.get()}")
        elif formato == "grid_2x2":
            paneles = 4
            n_bloques_esperados = max(1, (n_frases + densidad - 1) // densidad)
            self.log(f"Modo Grid 2x2: {n_bloques_esperados} bloques - 4 paneles = {n_bloques_esperados * 4} prompts")
        else:
            paneles = 1
            n_bloques_esperados = max(1, (n_frases + densidad - 1) // densidad)
            self.log(f"Modo 1:1: {n_bloques_esperados} bloques (de {n_frases} frases)")
        
        LOTE_MAX = 10 if formato in ["sora", "grid_2x2"] else 20
        n_lotes = max(1, (n_bloques_esperados + LOTE_MAX - 1) // LOTE_MAX)
        
        self.lbl_estado_json.configure(text=f"⏳ {n_bloques_esperados} bloques en {n_lotes} lote(s)...", text_color=COLORS["primary"])
        self.log(f"🚀 Generando JSON: {n_frases} frases -> {n_bloques_esperados} bloques ({formato})")
        self.log(f"Categoria: {categoria.upper()} | Estilo: {estilo} | Luz: {mood} | Ratio: {aspect}")
        
        # Obtener configuracion de estilo, iluminacion y aspect ratio
        estilos_categoria = ESTILOS_TODOS.get(categoria, ESTILOS_ANIME)
        estilo_prompt = estilos_categoria.get(estilo, list(estilos_categoria.values())[0])
        iluminacion_prompt = ILUMINACION_NARRATIVA.get(mood, ILUMINACION_NARRATIVA["epico"])
        aspect_data = ASPECT_RATIOS.get(aspect, ASPECT_RATIOS["16:9"])
        aspect_prompt = aspect_data["prompt"]
        
        # Configuracion SORA adicional
        sora_resolucion = self.sora_resolucion.get() if formato == "sora" else ""
        sora_ancla = self.sora_ancla_visual.get().strip() if formato == "sora" else ""
        sora_duracion = int(self.sora_duracion.get()) if formato == "sora" else 0
        
        def thread_func():
            try:
                todas_escenas = []
                
                # Obtener metadata si existe
                metadata_context = ""
                if self.metadata_text:
                    metadata_context = f"""
PERSONAJES Y ESCENARIOS DETECTADOS (usar descripciones EXACTAS):
{self.metadata_text}

"""
                
                # Agrupar frases segun MODO
                bloques_texto = []
                
                if formato == "sora":
                    grid_format = self.sora_grid_format.get()

                    # Para formatos 1x1, dividir por densidad (como modo 1:1)
                    if grid_format.startswith("1x1"):
                        sora_densidad = self.sora_densidad.get() if hasattr(self, 'sora_densidad') else 1
                        for i in range(0, n_frases, sora_densidad):
                            grupo = self.frases_guion[i:i+sora_densidad]
                            bloques_texto.append(" ".join(grupo))
                        self.log(f"MODO SORA 1x1: Guion dividido en {len(bloques_texto)} bloques (densidad: {sora_densidad})")
                    else:
                        # MODO SORA GRID: Dividir TODO el guion en N bloques iguales
                        texto_completo = " ".join(self.frases_guion)
                        palabras = texto_completo.split()
                        palabras_por_bloque = max(1, len(palabras) // n_bloques_esperados)

                        for i in range(n_bloques_esperados):
                            inicio_palabras = i * palabras_por_bloque
                            if i == n_bloques_esperados - 1:
                                bloque = " ".join(palabras[inicio_palabras:])
                            else:
                                bloque = " ".join(palabras[inicio_palabras:inicio_palabras + palabras_por_bloque])
                            if bloque.strip():
                                bloques_texto.append(bloque)

                        self.log(f"MODO SORA GRID: Guion dividido en {len(bloques_texto)} bloques iguales")
                else:
                    # MODO 1:1: Dividir por densidad de frases
                    for i in range(0, n_frases, densidad):
                        grupo = self.frases_guion[i:i+densidad]
                        bloques_texto.append(" ".join(grupo))
                
                # Recalcular lotes basado en bloques reales
                n_bloques_reales = len(bloques_texto)
                n_lotes_real = max(1, (n_bloques_reales + LOTE_MAX - 1) // LOTE_MAX)
                
                # Procesar por lotes
                for lote_num in range(n_lotes_real):
                    inicio = lote_num * LOTE_MAX
                    fin = min((lote_num + 1) * LOTE_MAX, len(bloques_texto))
                    bloques_lote = bloques_texto[inicio:fin]
                    
                    if not bloques_lote:
                        continue
                    
                    self.lbl_estado_json.configure(text=f"⏳ Lote {lote_num+1}/{n_lotes_real} ({len(bloques_lote)} bloques)...", text_color=COLORS["primary"])
                    self.log(f"Procesando lote {lote_num+1}/{n_lotes_real}: bloques {inicio+1} a {fin}")
                    self.root.update_idletasks()
                    
                    # Preparar guion numerado
                    guion_lote = ""
                    for i, texto in enumerate(bloques_lote):
                        idx_global = inicio + i + 1
                        guion_lote += f"[{idx_global}] {texto}\n"
                    
                    # Instrucciones segun formato
                    if formato == "1:1":
                        formato_instruccion = """Genera 1 prompt_en por bloque.
Estructura: masterpiece, best quality, highly detailed, 2K resolution, [ESTILO], [POV apropiado], [PERSONAJES max 2], [ACCION], [ESCENARIO], [ILUMINACION], NO TEXT NO LETTERS"""
                    
                    elif formato == "grid_2x2":
                        formato_instruccion = """Genera 4 prompts por bloque organizados como GRID 2x2 para crear una secuencia visual narrativa.

FORMATO DE SALIDA REQUERIDO:
{
  "index": [numero del bloque],
  "text_es": "[texto original del guion]",
  "prompt_grid": "[PROMPT COMBINADO PARA GENERAR GRID 2x2]",
  "prompts": {
    "top_left": "[PROMPT PANEL SUPERIOR IZQUIERDO]",
    "top_right": "[PROMPT PANEL SUPERIOR DERECHO]",
    "bottom_left": "[PROMPT PANEL INFERIOR IZQUIERDO]",
    "bottom_right": "[PROMPT PANEL INFERIOR DERECHO]"
  }
}

ESTRUCTURA NARRATIVA 2x2:
- Top-left (1): Establecimiento / Setup - Presenta el contexto inicial
- Top-right (2): Desarrollo - Avanza la accion o introduce tension
- Bottom-left (3): Climax - Momento culminante o transformacion
- Bottom-right (4): Resolucion - Cierre o consecuencia

INSTRUCCIONES PARA prompt_grid (prompt combinado):
Formato: "2x2 grid, 4 panels arranged in 2 rows: Top-left: [escena1], Top-right: [escena2], Bottom-left: [escena3], Bottom-right: [escena4]. [ESTILO], consistent character design, coherent lighting"

CADA PROMPT INDIVIDUAL DEBE:
- Empezar con: masterpiece, best quality, highly detailed, 2K resolution
- Incluir el estilo visual indicado
- Usar POV/angulo apropiado segun la narrativa del panel
- Maximo 2 personajes por panel
- Mantener consistencia visual entre los 4 paneles (mismos personajes, mismo escenario)
- Terminar con: NO TEXT NO LETTERS"""
                    
                    elif formato == "sora":
                        # INSTRUCCIONES OPTIMIZADAS PARA SORA + NANO BANANA PRO
                        grid_format = self.sora_grid_format.get()
                        grid_info = SORA_GRID_FORMATS[grid_format]
                        filas = grid_info["filas"]
                        columnas = grid_info["columnas"]
                        orientacion = grid_info.get("orientacion", "horizontal")

                        # === MODO 1x1 SORA - Un prompt por escena ===
                        if grid_format.startswith("1x1"):
                            if orientacion == "vertical":
                                orient_note = "VERTICAL (9:16) - Para Shorts/TikTok/Reels"
                            elif orientacion == "cuadrado":
                                orient_note = "CUADRADO (1:1) - Para Instagram/Posts"
                            else:
                                orient_note = "HORIZONTAL (16:9) - Para YouTube"

                            formato_instruccion = f"""Genera 1 prompt_en por bloque para VIDEO SORA.

FORMATO: {orient_note}

REGLAS CRITICAS PARA SORA:
- Cada prompt DEBE tener UN VERBO DE ACCION en MAYUSCULAS
- SIN VERBO = VIDEO ESTATICO (Sora no animara)
- Maximo 1-2 acciones por prompt
- NO usar terminos de camara como "panning", "tracking", "zooming"
- Frases CORTAS - oraciones largas confunden a Sora

VERBOS DE ACCION OBLIGATORIOS:
WALKS, RUNS, SITS, STANDS, LOOKS, TURNS, REACHES, HOLDS, OPENS,
DISCOVERS, JUMPS, SPINS, FALLS, RISES, SMILES, GASPS, NODS, WAVES

FORMATO DE SALIDA:
{{
  "index": [numero del bloque],
  "text_es": "[texto original del guion]",
  "prompt_en": "[PROMPT EN INGLES PARA SORA]",
  "video_prompt": "[MISMO PROMPT OPTIMIZADO PARA VIDEO]"
}}

ESTRUCTURA DEL PROMPT:
[shot type], [SUJETO] [VERBO ACCION] [contexto], [ESTILO], [detalles visuales], NO TEXT NO LETTERS

EJEMPLO:
"Medium shot, young woman with blue backpack DISCOVERS a glowing door in dark alley, cinematic lighting, detailed textures, emotional expression, NO TEXT NO LETTERS"

- Todo en INGLES
- Terminar con: NO TEXT NO LETTERS"""

                        # === MODO GRID SORA - Multi-panel ===
                        else:
                            # Obtener estructura narrativa segun grid
                            if grid_format == "2x2":
                                estructura = SORA_ESTRUCTURA_2x2
                                posiciones = "Top-left, Top-right, Bottom-left, Bottom-right"
                            elif grid_format == "2x3":
                                estructura = SORA_ESTRUCTURA_2x3
                                posiciones = "Top-left, Top-center, Top-right, Bottom-left, Bottom-center, Bottom-right"
                            elif grid_format == "1x4":
                                estructura = SORA_ESTRUCTURA_1x4
                                posiciones = "Top, Upper-middle, Lower-middle, Bottom (vertical flow)"
                            elif grid_format == "1x6":
                                estructura = SORA_ESTRUCTURA_1x6
                                posiciones = "1-Top, 2, 3, 4, 5, 6-Bottom (vertical flow)"
                            else:  # 3x3
                                estructura = SORA_ESTRUCTURA_3x3
                                posiciones = "9 panels in reading order"

                            # Nota de orientacion para el prompt
                            if orientacion == "vertical":
                                orient_note = "VERTICAL (9:16) - Para Shorts/TikTok/Reels - Flujo de arriba hacia abajo"
                            else:
                                orient_note = "HORIZONTAL (16:9) - Para YouTube - Flujo de lectura estandar"

                            # Construir instrucciones de estructura
                            estructura_texto = ""
                            for num, info in estructura.items():
                                estructura_texto += f"Panel {num}: {info['narrativa']} - {info['shot']}\n"

                            # Opciones de ancla visual
                            ancla_texto = ""
                            if sora_ancla:
                                ancla_texto = f"\nANCLA VISUAL (incluir en TODOS los paneles): {sora_ancla}"

                            tiempo_por_panel = sora_duracion // paneles

                            # INSTRUCCIONES ESPECIFICAS SEGUN ORIENTACION
                            if orientacion == "vertical":
                                # === FORMATO VERTICAL (Shorts) - MAS ESTRICTO ===
                                formato_instruccion = f"""GENERA DOS PROMPTS POR BLOQUE para SHORTS/TIKTOK (vertical 9:16):

FORMATO VERTICAL - Sora anima de ARRIBA hacia ABAJO

TECNICA QUE FUNCIONA CON SORA (basada en investigacion):
- Numbered scene prompting con "SCENE #N"
- Cada escena DEBE tener VERBO DE ACCION en MAYUSCULAS
- Maximo 1-2 movimientos por escena (NO mas)
- NO usar terminos de camara como "panning", "tracking", "zooming"
- Sora interpreta el grid visualmente + tu descripcion de movimiento

ESTRUCTURA NARRATIVA ({grid_format} = {paneles} paneles):
{estructura_texto}
{ancla_texto}

FORMATO DE SALIDA REQUERIDO:
{{
  "index": [numero del bloque],
  "text_es": "[texto original del guion]",
  "prompt_grid": "[PROMPT PARA NANO BANANA PRO]",
  "prompt_sora": "[PROMPT NUMBERED SCENES PARA SORA]"
}}

INSTRUCCIONES PARA prompt_grid (Nano Banana Pro):
Formato: "{filas}x{columnas} vertical grid, {paneles} panels stacked top to bottom: Panel 1 (top): [escena], Panel 2: [escena], Panel 3: [escena], Panel 4 (bottom): [escena]. [ESTILO], consistent character, [ANCLA]"

INSTRUCCIONES PARA prompt_sora (CRITICO - FORMATO EXACTO):
EL PROMPT SORA DEBE EMPEZAR EXACTAMENTE ASI:
"Animate this storyboard following numbered sequence:"

FORMATO OBLIGATORIO POR ESCENA:
SCENE #N ({tiempo_por_panel}s): [shot type] - [SUJETO] [VERBO ACCION] [contexto breve]

VERBOS DE ACCION OBLIGATORIOS (en MAYUSCULAS):
WALKS, RUNS, SITS, STANDS, LOOKS, TURNS, REACHES, HOLDS, OPENS, 
DISCOVERS, JUMPS, SPINS, FALLS, RISES, SMILES, GASPS, NODS, WAVES

SIN VERBO = SORA CONGELA LA ESCENA
MAS DE 2 ACCIONES = SORA SE CONFUNDE

TERMINAR SIEMPRE CON:
"Smooth transitions between all scenes.
Visual anchor: [elemento constante]"

EJEMPLO COMPLETO DE prompt_sora PARA 1x4 VERTICAL:
"Animate this storyboard following numbered sequence:

SCENE #1 ({tiempo_por_panel}s): Medium shot - Maya LOOKS at camera, GASPS in surprise
SCENE #2 ({tiempo_por_panel}s): Wide shot - Maya TURNS and RUNS toward the door
SCENE #3 ({tiempo_por_panel}s): Dynamic shot - Maya OPENS the door, light FLOODS in
SCENE #4 ({tiempo_por_panel}s): Close-up - Maya SMILES with tears, REACHES forward

Smooth transitions between all scenes.
Visual anchor: Maya wears blue hoodie, silver necklace throughout"

REGLAS ANTI-FALLOS DE SORA:
1. MAXIMO {paneles} PANELES - mas paneles = Sora ignora escenas
2. UN VERBO DE ACCION POR ESCENA MINIMO - sin verbo = video estatico
3. NO describir camara - Sora maneja camara mejor implicitamente
4. CONSISTENCIA VISUAL - mismo personaje, misma ropa, mismo estilo
5. FRASES CORTAS - oraciones largas confunden a Sora
6. Todo en INGLES"""

                            else:
                                # === FORMATO HORIZONTAL (YouTube) - MANTENER ACTUAL ===
                                formato_instruccion = f"""GENERA DOS PROMPTS POR BLOQUE para storytelling VISUAL (sin voz):

IMPORTANTE: Debes convertir el texto narrativo en ESCENAS VISUALES que cuenten la historia por si solas.
El espectador debe ENTENDER la historia solo viendo las imagenes, sin necesidad de audio.

{orient_note}

ESTRUCTURA NARRATIVA ({grid_format} = {paneles} paneles):
{estructura_texto}
{ancla_texto}

FORMATO DE SALIDA REQUERIDO:
Para cada bloque genera un JSON con esta estructura EXACTA:

{{
  "index": [numero del bloque],
  "text_es": "[texto original del guion]",
  "prompt_grid": "[PROMPT PARA NANO BANANA PRO - genera la imagen grid]",
  "prompt_sora": "[PROMPTS SCENE PARA SORA - todos los paneles juntos]"
}}

INSTRUCCIONES PARA prompt_grid (Nano Banana Pro):
Estructura: "{filas}x{columnas} grid, {paneles} panels showing story sequence: [DESCRIPCION DE CADA PANEL EN ORDEN]. [ESTILO], consistent character design, [ANCLA VISUAL]"

Posiciones: {posiciones}

Ejemplo 2x2:
"2x2 grid, 4 panels showing story sequence: Top-left: shy girl sits alone watching others, Top-right: girl discovers glowing shoes, Bottom-left: girl dancing joyfully, Bottom-right: girl bowing on stage. Anime style, consistent character, blue dress throughout"

INSTRUCCIONES PARA prompt_sora (Escenas con ACCION):
Formato por escena: "SCENE #N ({tiempo_por_panel}s): [shot type] - [sujeto] [VERBO ACCION] [descripcion], [detalles visuales]"

VERBOS OBLIGATORIOS: WALKS, RUNS, SITS, STANDS, LOOKS, DISCOVERS, OPENS, HOLDS, REACHES, TURNS, JUMPS, DANCES, SMILES, CRIES, FALLS, RISES, etc.

SIN VERBO DE ACCION = VIDEO ESTATICO (Sora no animara la escena)

Incluir al final:
"Cinematography: smooth flowing transitions between scenes
Visual anchor: [elemento consistente en todas las escenas]"

Ejemplo completo de prompt_sora:
"SCENE #1 (2.5s): Wide shot - Shy Maya SITS alone in corner, WATCHING others dance, sad expression
SCENE #2 (2.5s): Medium shot - Maya OPENS chest, eyes WIDEN, DISCOVERS glowing shoes
SCENE #3 (2.5s): Dynamic shot - Maya SPINS and LEAPS gracefully, shoes GLOWING
SCENE #4 (2.5s): Low angle - Maya BOWS on stage, crowd APPLAUDS, confident smile
Cinematography: smooth flowing transitions
Visual anchor: Maya wears blue dress, brown ponytail throughout"

REGLAS CRITICAS:
1. STORYTELLING VISUAL: La historia debe entenderse SIN audio
2. MAXIMO 2 personajes detallados por panel
3. Cada panel debe tener ACCION visible (no poses estaticas)
4. Mantener consistencia visual entre paneles (ropa, accesorios, estilo)
5. Progresion narrativa clara: inicio -> desarrollo -> climax -> resolucion
6. Los prompts deben estar en INGLES"""

                    else:  # Fallback
                        formato_instruccion = """Genera prompts cinematograficos segun el formato indicado."""

                    # Ajustar reglas segun formato
                    if formato == "sora":
                        grid_format = self.sora_grid_format.get()
                        if grid_format.startswith("1x1"):
                            # SORA 1x1 - Similar a modo 1:1
                            reglas_finales = """
RESPONDE SOLO JSON VALIDO con esta estructura para modo SORA 1x1:
{"escenas": [
  {
    "index": 1,
    "text_es": "[texto original]",
    "prompt_en": "[prompt en ingles con VERBO DE ACCION]",
    "video_prompt": "[mismo prompt optimizado para video]"
  }
]}"""
                        else:
                            # SORA Grid multi-panel
                            reglas_finales = f"""
RESPONDE SOLO JSON VALIDO con esta estructura para modo SORA:
{{"escenas": [
  {{
    "index": 1,
    "text_es": "[texto original]",
    "prompt_grid": "[prompt para Nano Banana Pro - grid {grid_format}]",
    "prompt_sora": "[4 o 6 SCENE prompts juntos para Sora]"
  }}
]}}"""
                    else:
                        reglas_finales = """
REGLAS CRITICAS:
1. NUNCA mas de 2 personajes detallados por prompt
2. SIEMPRE incluir el estilo, la iluminacion Y el aspect ratio configurados
3. text_es = texto EXACTO sin modificar
4. Todos los prompts terminan con: NO TEXT NO LETTERS
5. Usar POVs variados y apropiados narrativamente

RESPONDE SOLO JSON VALIDO:
{{"escenas": [...]}}"""

                    # Obtener CHARACTER DNA, STYLE DNA, UNIVERSO y opciones de audio
                    character_dna = ""
                    style_dna = ""
                    universo = ""
                    audio_terminators = ""
                    
                    if hasattr(self, 'character_dna_var'):
                        character_dna = self.character_dna_var.get().strip()
                    if hasattr(self, 'style_dna_var'):
                        style_dna = self.style_dna_var.get().strip()
                    if hasattr(self, 'universo_var'):
                        universo = self.universo_var.get().strip()
                    # Usar universo detectado automaticamente si no hay manual
                    if not universo and self.ip_detectada_data:
                        universo = self.ip_detectada_data.get("nombre", "")
                    if hasattr(self, 'sin_dialogo') and self.sin_dialogo.get():
                        audio_terminators += "Silent scene, no dialogue, no speech, no talking, no lip movement. "
                    if hasattr(self, 'sin_musica') and self.sin_musica.get():
                        audio_terminators += "Ambient sounds only, no music, no vocals. "
                    audio_terminators += "No text, no subtitles, no watermark, no logo."
                    
                    # Instrucciones de CHARACTER DNA (si existe)
                    dna_instrucciones = ""
                    
                    # CONTEXTO DEL UNIVERSO (si existe)
                    if universo:
                        dna_instrucciones += f"""
UNIVERSO/FRANQUICIA: {universo}
IMPORTANTE: Los CHARACTER DNAs describen personajes del universo de {universo}.
Usa el estilo visual y estetica caracteristica de {universo} para estos personajes.
"""
                    
                    if character_dna:
                        universo_context = f" (del universo de {universo})" if universo else ""
                        dna_instrucciones += f"""
PERSONAJE PRINCIPAL{universo_context} (usar MISMA descripcion en todos los prompts):
{character_dna}
"""
                    
                    # Instrucciones de STYLE DNA (si existe)
                    if style_dna:
                        dna_instrucciones += f"""
ESTILO VISUAL (primera linea de cada prompt):
{style_dna}
"""

                    prompt = f"""{metadata_context}LOTE {lote_num+1}/{n_lotes_real} - BLOQUES {inicio+1} A {fin}
{dna_instrucciones}
CONFIGURACION CINEMATOGRAFICA:
- Estilo base: {estilo_prompt}
- Iluminacion: {iluminacion_prompt}
- Aspect Ratio: {aspect_prompt}
- MAXIMO 2 PERSONAJES por imagen (grupos = "silhouettes in background")
- Formato: {formato}
- TERMINADORES: {audio_terminators}

TEXTOS A CONVERTIR EN ESCENAS VISUALES:
---
{guion_lote}
---

{formato_instruccion}
{reglas_finales}"""

                    resultado = self._llamar_api_ia(SYSTEM_PROMPT_JSON, prompt, max_tokens=16000)
                    
                    if resultado:
                        try:
                            json_match = re.search(r'\{[\s\S]*\}', resultado)
                            if json_match:
                                lote_data = json.loads(json_match.group())
                                escenas_lote = lote_data.get("escenas", [])
                                todas_escenas.extend(escenas_lote)
                                self.log(f"[OK] Lote {lote_num+1}: {len(escenas_lote)} bloques obtenidos")
                            else:
                                self.log(f"Lote {lote_num+1}: No se encontro JSON valido")
                        except json.JSONDecodeError as e:
                            self.log(f"Lote {lote_num+1}: Error parseando JSON - {e}")
                    else:
                        self.log(f"Lote {lote_num+1}: Error en API")
                        
                    # Pausa entre lotes
                    if lote_num < n_lotes_real - 1:
                        import time
                        time.sleep(2)
                
                # Combinar todo
                if todas_escenas:
                    todas_escenas.sort(key=lambda x: x.get("index", 0))
                    
                    # Agregar metadata de configuracion
                    config_data = {
                        "version": VERSION,
                        "formato": formato,
                        "categoria": categoria,
                        "estilo": estilo,
                        "iluminacion": mood,
                        "aspect_ratio": aspect,
                        "resolucion_recomendada": aspect_data["resolucion"],
                        "uso_recomendado": aspect_data["uso"],
                        "calidad": "2K, highly detailed",
                        "max_personajes": 2,
                        "total_bloques": len(todas_escenas),
                        "fecha": datetime.now().isoformat(),
                        "universo": universo if universo else None,
                        "character_dna": character_dna if character_dna else None,
                        "style_dna": style_dna if style_dna else None
                    }
                    
                    # Anadir config SORA si es modo sora
                    if formato == "sora":
                        config_data["sora"] = {
                            "grid_format": self.sora_grid_format.get(),
                            "paneles_por_grid": paneles,
                            "duracion_video": sora_duracion,
                            "resolucion_sora": sora_resolucion,
                            "ancla_visual": sora_ancla,
                            "incluir_acciones": self.sora_incluir_acciones.get(),
                            "formato_scene": self.sora_formato_scene.get(),
                            "timestamps": self.sora_timestamps.get(),
                            "total_prompts": len(todas_escenas) * paneles
                        }
                    elif formato == "grid_2x2":
                        config_data["grid_2x2"] = {
                            "grid_format": "2x2",
                            "paneles_por_grid": 4,
                            "total_prompts": len(todas_escenas) * 4
                        }
                    
                    self.json_data = {
                        "config": config_data,
                        "escenas": todas_escenas
                    }
                    n_escenas = len(todas_escenas)
                    
                    # GUARDADO AUTOMATICO
                    try:
                        carpeta = Path(self.carpeta_salida.get())
                        carpeta.mkdir(parents=True, exist_ok=True)
                        
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        json_path = carpeta / f"prompts_{formato}_{timestamp}.json"
                        
                        with open(json_path, 'w', encoding='utf-8') as f:
                            json.dump(self.json_data, f, ensure_ascii=False, indent=2)
                        
                        # Tambien guardar el guion
                        guion_path = carpeta / f"guion_{timestamp}.txt"
                        with open(guion_path, 'w', encoding='utf-8') as f:
                            f.write(guion)
                        
                        self.log(f"GUARDADO AUTOMATICO:")
                        self.log(f"  {json_path.name}")
                        self.log(f"  {guion_path.name}")
                        self.proyecto_actual = carpeta
                    except Exception as e:
                        self.log(f"Error en guardado automatico: {e}")
                    
                    # Mostrar preview
                    self.txt_json_preview.delete("1.0", "end")
                    preview = json.dumps(self.json_data, indent=2, ensure_ascii=False)
                    self.txt_json_preview.insert("1.0", preview[:10000] + ("\n..." if len(preview) > 10000 else ""))
                    
                    # Validacion
                    porcentaje = (n_escenas / n_bloques_esperados) * 100
                    if porcentaje >= 90:
                        self.lbl_validacion.configure(
                            text=f"✅ VALIDACION OK: {n_escenas}/{n_bloques_esperados} bloques ({porcentaje:.0f}%) | Formato: {formato}",
                            text_color=COLORS["success"]
                        )
                    else:
                        self.lbl_validacion.configure(
                            text=f"⚠️ FALTAN BLOQUES: {n_escenas}/{n_bloques_esperados} ({porcentaje:.0f}%)",
                            text_color=COLORS["error"]
                        )
                    
                    self.lbl_estado_json.configure(text=f"✅ {n_escenas} bloques cinematograficos", text_color=COLORS["success"])
                    self.log(f"[OK] JSON CINEMATOGRAFICO COMPLETO: {n_escenas}/{n_bloques_esperados} bloques")
                    self.tabview.set("📊 Resultado")
                else:
                    self.lbl_estado_json.configure(text="❌ No se generaron bloques", text_color=COLORS["error"])
                    
            except Exception as e:
                self.log(f"Error: {e}")
                import traceback
                self.log(traceback.format_exc())
                self.lbl_estado_json.configure(text="❌ Error", text_color=COLORS["error"])
                
        threading.Thread(target=thread_func, daemon=True).start()

    
    # ========================================================================
    # GUARDADO Y CARGA
    # ========================================================================
    
    def _guardar_todo(self):
        if not self.json_data:
            messagebox.showwarning("Aviso", "Primero genera el JSON")
            return
        
        # Validar nombres censurados
        if not self.permitir_nombres_reales.get():
            nombres_encontrados = set()
            if hasattr(self, 'character_dna_var'):
                nombres_en_dna = validar_nombres_censurados(self.character_dna_var.get())
                nombres_encontrados.update(nombres_en_dna)
            for escena in self.json_data.get("escenas", []):
                for key in ["prompt_en", "video_prompt", "character_dna", "prompt_grid"]:
                    texto = escena.get(key, "")
                    if texto:
                        nombres = validar_nombres_censurados(texto)
                        nombres_encontrados.update(nombres)
            if nombres_encontrados:
                nombres_lista = ", ".join(sorted(nombres_encontrados))
                self.log(f"⚠️ NOMBRES CENSURADOS: {nombres_lista}")
                respuesta = messagebox.askyesno("⚠️ ADVERTENCIA VEO 3", f"Nombres detectados que VEO 3 censura:\n\n{nombres_lista}\n\n¿Continuar?")
                if not respuesta:
                    return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        carpeta = Path(self.carpeta_salida.get()) / f"STUDIA_{timestamp}"
        carpeta.mkdir(parents=True, exist_ok=True)
        self.proyecto_actual = carpeta
        
        json_path = carpeta / "prompts.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(self.json_data, f, indent=2, ensure_ascii=False)
        self.log(f"[OK] JSON: {json_path}")

        # Compartir con Browser Bot (Auto Video)
        try:
            set_current_prompts(self.json_data)
            self.log("[OK] JSON disponible en Browser Bot (usa 'CARGAR DE PROMPTS')")
        except:
            pass
        
        if self.metadata_text:
            meta_path = carpeta / "metadata.txt"
            with open(meta_path, 'w', encoding='utf-8') as f:
                f.write("=" * 60 + "\nMETADATA - PERSONAJES Y ESCENARIOS\n" + "=" * 60 + "\n\n")
                f.write(self.metadata_text)
            self.log(f"[OK] Metadata: {meta_path}")
        
        guion = self.txt_guion.get("1.0", "end").strip()
        if guion:
            guion_path = carpeta / "guion_original.txt"
            with open(guion_path, 'w', encoding='utf-8') as f:
                f.write(guion)
            self.log(f"[OK] Guion: {guion_path}")
        
        self._guardar_guia_referencia(carpeta)
        messagebox.showinfo("Guardado", f"Archivos en:\n{carpeta}")
    
    def _guardar_guia_referencia(self, carpeta: Path):
        guia_path = carpeta / "GUIA_CINEMATOGRAFICA.md"
        with open(guia_path, 'w', encoding='utf-8') as f:
            f.write(f"# Guia Cinematografica STUD.I.A v{VERSION}\n\n")
            f.write("## POVs\n\n| POV | Prompt | Uso |\n|-----|--------|-----|\n")
            for key, data in POVS_CINEMATOGRAFICOS.items():
                f.write(f"| {data['name']} | `{data['prompt'][:50]}...` | {data['uso']} |\n")
            f.write("\n## Iluminacion\n\n")
            for mood, prompt in ILUMINACION_NARRATIVA.items():
                f.write(f"- **{mood}**: `{prompt[:60]}...`\n")
        self.log(f"[OK] Guia: {guia_path}")
    
    def _cargar_json(self):
        archivo = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if archivo:
            try:
                with open(archivo, 'r', encoding='utf-8') as f:
                    self.json_data = json.load(f)
                self.proyecto_actual = Path(archivo).parent
                self.txt_json_preview.delete("1.0", "end")
                preview = json.dumps(self.json_data, indent=2, ensure_ascii=False)
                self.txt_json_preview.insert("1.0", preview[:8000])
                n_escenas = len(self.json_data.get("escenas", []))
                config = self.json_data.get("config", {})
                self.lbl_validacion.configure(text=f"✅ Cargado: {n_escenas} escenas | {config.get('formato', '?')}", text_color=COLORS["success"])
                self.log(f"[OK] JSON cargado: {archivo}")
            except Exception as e:
                messagebox.showerror("Error", f"Error cargando: {e}")
    
    # ========================================================================
    # ENVIO A IMAGENES/VIDEO
    # ========================================================================
    
    def enviar_a_imagenes(self):
        """Envia el JSON de prompts al sistema de automatizacion de imagenes (SOLO IMAGENES)."""
        if not self.json_data:
            try:
                preview_text = self.txt_json_preview.get("1.0", "end").strip()
                if preview_text.startswith("{"):
                    self.json_data = json.loads(preview_text)
                    self.log("JSON cargado desde preview")
            except:
                pass
        if not self.json_data:
            messagebox.showwarning("Aviso", "Primero genera los prompts")
            return
        
        escenas = self.json_data.get("escenas", [])
        self.log(f"JSON tiene {len(escenas)} escenas")
        
        if not escenas:
            messagebox.showwarning("Aviso", "No hay escenas")
            return
        
        style_dna = self.style_dna_var.get().strip() if hasattr(self, 'style_dna_var') else ""
        character_dna = self.character_dna_var.get().strip() if hasattr(self, 'character_dna_var') else ""
        
        image_data = {"config": self.json_data.get("config", {}).copy(), "escenas": []}
        image_data["config"]["tipo"] = "imagen"
        
        for escena in escenas:
            prompt_base = escena.get("prompt_en", "") or escena.get("video_prompt", "") or escena.get("prompt", "")
            if not prompt_base:
                self.log(f"  Escena {escena.get('index', '?')} sin prompt, saltando")
                continue
            
            full_prompt = prompt_base.strip()
            full_prompt = re.sub(r'Ambient sounds?:?[^.]*\.?', '', full_prompt, flags=re.IGNORECASE)
            full_prompt = re.sub(r'No music[^.]*\.?', '', full_prompt, flags=re.IGNORECASE).strip()
            
            if "NO TEXT" not in full_prompt.upper():
                full_prompt += " NO TEXT, NO WATERMARK."
            
            image_escena = {
                "index": escena.get("index", 1),
                "text_es": escena.get("text_es", ""),
                "prompt_en": full_prompt,
                "video_prompt": escena.get("video_prompt", prompt_base),
                "character_dna": character_dna,
                "style_dna": style_dna
            }
            image_data["escenas"].append(image_escena)
            self.log(f"  [OK] Escena {image_escena['index']} ({len(full_prompt)} chars)")
        
        if not image_data["escenas"]:
            self.log("No se procesaron escenas")
            messagebox.showerror("Error", "No se pudieron procesar las escenas.\n\nAsegurate de:\n1. Generar el guion primero\n2. Hacer clic en 'GENERAR JSON'\n3. Luego 'SOLO IMAGENES'")
            return
        
        try:
            carpeta = Path(self.carpeta_salida.get())
            carpeta.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            json_path = carpeta / f"image_prompts_{timestamp}.json"
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(image_data, f, ensure_ascii=False, indent=2)
            self.log(f"JSON guardado: {json_path}")
            self.ultimo_json_imagenes = str(json_path)
        except Exception as e:
            self.log(f"Error guardando JSON: {e}")
            messagebox.showerror("Error", f"No se pudo guardar el JSON: {e}")
            return
        
        if not STANDALONE:
            set_current_prompts(image_data)
            shared_data.emit("image_prompts_ready", image_data)
        
        self.log(f"✅ {len(image_data['escenas'])} prompts de imagen generados")
        
        # Preguntar si quiere lanzar automatizacion
        respuesta = messagebox.askyesno(
            "Generar Imagenes",
            f"✅ {len(image_data['escenas'])} prompts guardados\n\n"
            f"📁 {json_path}\n\n"
            "¿Abrir Chrome y generar las imagenes?\n\n"
            "Modo: SOLO IMAGENES (sin video)"
        )
        
        if respuesta:
            self._lanzar_image_automation(str(json_path), solo_imagenes=True)
    
    def enviar_a_video_auto(self):
        """Envia el JSON de prompts al modulo de Video Auto optimizado para VEO 3.1."""
        if not self.json_data:
            messagebox.showwarning("Aviso", "Primero genera los prompts")
            return
        
        # Movimientos de camara optimizados para VEO 3.1 (segun guia oficial de Google)
        veo_camera_by_shot = {
            "establishing": "slow pan right, revealing the scene, (thats where the camera is)",
            "wide": "static shot, subtle camera drift",
            "medium": "slow dolly in, focusing on subject",
            "close_up": "very slow push in, intimate",
            "extreme_close_up": "static shot, locked focus",
            "tracking": "smooth tracking shot, following subject movement",
            "low_angle": "slow tilt up, heroic reveal",
            "high_angle": "gentle crane down, vulnerability",
            "dutch": "static shot, locked angle",
            "over_shoulder": "static shot with shallow depth of field",
            "pov": "handheld camera movement, first person"
        }
        
        # TERMINADORES COMPLETOS para VEO 3.1
        veo_terminators = "Silent scene, no dialogue, no speech, no talking, no lip movement. Ambient sounds only, no music, no vocals. No text, no subtitles, no watermark, no logo."
        
        # Crear copia con prompts optimizados para VEO 3.1
        video_data = {
            "config": self.json_data.get("config", {}).copy(),
            "escenas": []
        }
        video_data["config"]["tipo"] = "video"
        video_data["config"]["modelo_recomendado"] = "VEO 3.1"
        video_data["config"]["consistency_mode"] = "character_dna"
        
        escenas = self.json_data.get("escenas", [])
        
        # Obtener CHARACTER DNA y STYLE DNA de las variables de UI (no del JSON)
        character_dna = self.character_dna_var.get().strip() if hasattr(self, 'character_dna_var') else ""
        style_dna = self.style_dna_var.get().strip() if hasattr(self, 'style_dna_var') else ""
        
        for i, escena in enumerate(escenas):
            pov = escena.get("pov_usado", "medium").lower()
            
            # Seleccionar movimiento de camara apropiado
            camera = veo_camera_by_shot.get("medium", "slow dolly in")
            for shot_type, cam_move in veo_camera_by_shot.items():
                if shot_type in pov:
                    camera = cam_move
                    break
            
            # Obtener prompt base
            prompt_base = escena.get("prompt_en", "") or escena.get("video_prompt", "")
            
            # Construir video_prompt con STYLE DNA + CHARACTER DNA AL INICIO
            video_prompt_parts = []
            
            # 1. STYLE DNA primero (garantiza consistencia visual)
            if style_dna:
                video_prompt_parts.append(style_dna)
            
            # 2. CHARACTER DNA (solo si no esta ya en el prompt)
            if character_dna and character_dna.lower() not in prompt_base.lower():
                video_prompt_parts.append(character_dna)
            
            # 3. Prompt base
            video_prompt_parts.append(prompt_base)
            
            # 4. Movimiento de camara
            video_prompt_parts.append(camera)
            
            # 5. Terminadores
            video_prompt_parts.append(veo_terminators)
            
            video_prompt = ". ".join(video_prompt_parts)
            
            video_escena = {
                "index": escena.get("index", i + 1),
                "numero": escena.get("index", i + 1),
                "text_es": escena.get("text_es", ""),
                "texto_es": escena.get("text_es", ""),
                "prompt_en": prompt_base,
                "video_prompt": video_prompt,
                "character_dna": character_dna,
                "style_dna": style_dna,
                "camera_movement": camera,
                "pov_usado": pov,
                "duracion_sugerida": "8s"
            }
            video_data["escenas"].append(video_escena)
        
        # GUARDAR JSON AUTOMATICAMENTE
        try:
            carpeta = Path(self.carpeta_salida.get())
            carpeta.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            json_path = carpeta / f"video_prompts_{timestamp}.json"
            
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(video_data, f, ensure_ascii=False, indent=2)
            
            self.log(f"JSON guardado: {json_path}")
        except Exception as e:
            self.log(f"Error guardando JSON: {e}")
        
        if not STANDALONE:
            set_current_prompts(video_data)
            shared_data.emit("video_prompts_ready", video_data)
            shared_data.log_action("prompts", "enviar_a_video", f"{len(escenas)} escenas VEO 3.1")
        
        self.log(f"🎥 {len(escenas)} prompts VEO 3.1 generados")
        self.log(f"   [OK] Sin dialogo/habla")
        self.log(f"   [OK] Sin musica")
        if style_dna:
            self.log(f"   [OK] STYLE DNA: {style_dna[:50]}...")
        if character_dna:
            self.log(f"   [OK] CHARACTER DNA: {character_dna[:50]}...")
        messagebox.showinfo("Enviado", f"✅ {len(escenas)} prompts VEO 3.1\n\n| STYLE DNA aplicado a todos\n| CHARACTER DNA aplicado\n| Sin dialogo ni musica\n| JSON guardado\n\nVe a Video Auto para generarlos.")
        
        n = len(video_data["escenas"])
        self.log(f"✅ {n} prompts VEO 3.1")
        messagebox.showinfo("Listo", f"{n} prompts VEO 3.1\n\n✅ Sin dialogo/musica\n✅ STYLE + CHARACTER DNA")
    
    # ========================================================================
    # VER PROMPTS
    # ========================================================================
    
    def _ver_prompts_sora(self):
        if not self.json_data:
            messagebox.showwarning("Aviso", "Primero genera el JSON")
            return
        
        window = ctk.CTkToplevel(self.root)
        window.title("📋 Prompts para Video")
        window.geometry("950x650")
        
        escenas = self.json_data.get("escenas", [])
        config = self.json_data.get("config", {})
        
        ctk.CTkLabel(window, text=f"Formato: {config.get('formato', '?')} | {len(escenas)} escenas", font=FONTS["body_bold"]).pack(pady=10)
        
        btn_frame = ctk.CTkFrame(window, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=5)
        ctk.CTkButton(btn_frame, text="📋 Copiar Todo", command=self._copiar_todos_prompts, font=FONTS["small_bold"], width=120).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="💾 Exportar TXT", command=self._exportar_prompts_txt, font=FONTS["small_bold"], width=120).pack(side="left", padx=5)
        
        text = ctk.CTkTextbox(window, font=FONTS["mono_small"])
        text.pack(fill="both", expand=True, padx=20, pady=10)
        
        for escena in escenas:
            idx = escena.get("index", "?")
            content = f"\n{'='*60}\nESCENA {idx}\n{'='*60}\n\n📝 TEXTO:\n{escena.get('text_es', '')}\n\n🎬 VIDEO PROMPT:\n{escena.get('video_prompt', escena.get('prompt_en', ''))}\n\n"
            text.insert("end", content)
    
    def _copiar_todos_prompts(self):
        if not self.json_data:
            return
        texto = ""
        for escena in self.json_data.get("escenas", []):
            idx = escena.get("index", "?")
            texto += f"\n{'='*60}\nBLOQUE {idx}\n{'='*60}\n\nGUION:\n{escena.get('text_es', '')}\n\nPROMPT:\n{escena.get('video_prompt', escena.get('prompt_en', ''))}\n\n"
        self.root.clipboard_clear()
        self.root.clipboard_append(texto)
        self.log(f"Copiados {len(self.json_data.get('escenas', []))} bloques")
        messagebox.showinfo("Copiado", "Prompts copiados al portapapeles")
    
    def _exportar_prompts_txt(self):
        if not self.json_data:
            return
        archivo = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")], initialfilename="prompts.txt")
        if not archivo:
            return
        config = self.json_data.get("config", {})
        escenas = self.json_data.get("escenas", [])
        contenido = f"# PROMPTS STUD.I.A v{VERSION}\n# Fecha: {config.get('fecha', '')}\n# Formato: {config.get('formato', '?')} | Bloques: {len(escenas)}\n{'='*70}\n\n"
        for escena in escenas:
            idx = escena.get("index", "?")
            contenido += f"\n{'='*70}\nBLOQUE {idx}\n{'='*70}\n\n[GUION]\n{escena.get('text_es', '')}\n\n[VIDEO PROMPT]\n{escena.get('video_prompt', escena.get('prompt_en', ''))}\n\n"
        try:
            with open(archivo, 'w', encoding='utf-8') as f:
                f.write(contenido)
            self.log(f"[OK] Exportado: {archivo}")
            messagebox.showinfo("Exportado", f"Prompts exportados a:\n{archivo}")
        except Exception as e:
            messagebox.showerror("Error", f"Error: {e}")
    
    # ========================================================================
    # AUDIO
    # ========================================================================
    
    def _generar_audio_edge_tts(self, texto: str, output_path: str) -> bool:
        """Genera audio con Edge TTS (Microsoft) - GRATIS"""
        try:
            import edge_tts
            import asyncio

            # Obtener voz seleccionada
            voice_name = self.combo_edge_voice.get() if hasattr(self, 'combo_edge_voice') else "Alvaro (ES)"
            voice = self._edge_voice_map.get(voice_name, "es-ES-AlvaroNeural") if hasattr(self, '_edge_voice_map') else "es-ES-AlvaroNeural"

            async def generate():
                communicate = edge_tts.Communicate(texto, voice)
                await communicate.save(output_path)

            # Ejecutar async
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(generate())
            loop.close()
            return True
        except ImportError:
            self.log("Error: edge_tts no instalado. Ejecuta: pip install edge-tts")
            return False
        except Exception as e:
            self.log(f"Error Edge TTS: {e}")
            return False

    def _generar_audio_elevenlabs(self, texto: str, output_path: str) -> bool:
        api_key = self.elevenlabs_api_key.get().strip()
        voice_id = self.elevenlabs_voice_id.get().strip()
        if not api_key:
            return False
        try:
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
            headers = {"xi-api-key": api_key, "Content-Type": "application/json"}
            data = {"text": texto, "model_id": "eleven_multilingual_v2", "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}
            response = requests.post(url, headers=headers, json=data, timeout=60)
            if response.status_code == 200:
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                return True
            return False
        except:
            return False
    
    def _generar_audio_fish(self, texto: str, output_path: str) -> bool:
        api_key = self.fish_api_key.get().strip()
        if not api_key:
            return False
        try:
            url = "https://api.fish.audio/v1/tts"
            headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
            data = {"text": texto, "reference_id": "default", "format": "mp3"}
            response = requests.post(url, headers=headers, json=data, timeout=60)
            if response.status_code == 200:
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                return True
            return False
        except:
            return False
    
    def _generar_todos_audios(self):
        if not self.json_data:
            messagebox.showwarning("Aviso", "Primero genera o carga un JSON")
            return
        if not self.proyecto_actual:
            self._guardar_todo()
        if not self.proyecto_actual:
            return
        
        escenas = self.json_data.get("escenas", [])
        total = len(escenas)
        self.lbl_estado_audio.configure(text=f"0/{total}", text_color=COLORS["primary"])
        self.progress_audio.set(0)
        
        def thread_func():
            carpeta_audio = self.proyecto_actual / "audios"
            carpeta_audio.mkdir(exist_ok=True)
            api = self.api_audio.get()
            exitos = 0
            for i, escena in enumerate(escenas):
                texto = escena.get("text_es", "")
                if not texto:
                    continue
                num = str(escena.get("index", i+1)).zfill(3)
                output = str(carpeta_audio / f"audio_{num}.mp3")
                if api == "edge_tts":
                    success = self._generar_audio_edge_tts(texto, output)
                elif api == "elevenlabs":
                    success = self._generar_audio_elevenlabs(texto, output)
                else:
                    success = self._generar_audio_fish(texto, output)
                if success:
                    exitos += 1
                    self.log(f"[OK] Audio {num}")
                else:
                    self.log(f"Error audio {num}")
                self.progress_audio.set((i + 1) / total)
                self.lbl_estado_audio.configure(text=f"{i+1}/{total}")
                self.root.update_idletasks()
            self.lbl_estado_audio.configure(text=f"✅ {exitos}/{total}", text_color=COLORS["success"])
            self.log(f"[OK] Audios: {exitos}/{total}")
        
        threading.Thread(target=thread_func, daemon=True).start()


    # ========================================================================
    # FUNCIONES DE AUTOMATIZACION
    # ========================================================================
    
    def _lanzar_image_automation(self, json_path, solo_imagenes=True):
        """Lanza el sistema de automatizacion de imagenes/videos"""
        import subprocess
        def run_automation():
            try:
                from . import image_automation
                crear_nueva = True
                if hasattr(self, '_auto_instance') and self._auto_instance is not None:
                    try:
                        if self._auto_instance.driver:
                            _ = self._auto_instance.driver.current_url
                            crear_nueva = False
                            self.log("Reutilizando Chrome existente...")
                    except:
                        self._auto_instance = None
                        crear_nueva = True
                if crear_nueva:
                    self.log("Creando nueva instancia de Chrome...")
                    self._auto_instance = image_automation.ImageVideoAutomation()
                auto = self._auto_instance
                if not auto.cargar_prompts(json_path):
                    self.log("Error cargando prompts")
                    return
                if not auto.iniciar_chrome():
                    self.log("Error iniciando Chrome")
                    return
                try:
                    current = auto.driver.current_url
                    if "labs.google" not in current:
                        auto.navegar(image_automation.GOOGLE_FLOW_URL)
                except:
                    auto.navegar(image_automation.GOOGLE_FLOW_URL)
                if solo_imagenes:
                    auto.esperar_login("Navega al tab 'Images' y haz login")
                    auto.procesar_imagenes(calidad="1K", delay=5)
                    self.log("Imagenes generadas!")
                    self.log(f"Carpeta: {auto.images_folder}")
                else:
                    auto.esperar_login("Haz login. Empezaremos en tab 'Images'")
                    self._procesar_imagen_video_secuencial(auto)
                self.log("\nProceso terminado. Chrome sigue abierto.")
            except Exception as e:
                self.log(f"Error: {e}")
                import traceback
                traceback.print_exc()
                self._auto_instance = None
        threading.Thread(target=run_automation, daemon=True).start()
    
    def _simplificar_character_dna(self, character_dna):
        """Simplifica CHARACTER DNA para prompts de imagen (max 300 chars)"""
        if not character_dna:
            return ""
        characters = character_dna.split("|")
        simplified = []
        for char in characters[:2]:
            char = char.strip()
            if not char:
                continue
            parts = char.split(",")
            if len(parts) >= 3:
                short = ", ".join([p.strip() for p in parts[:6]])
                simplified.append(short)
            else:
                simplified.append(char[:150])
        result = " | ".join(simplified)
        return result[:300] if len(result) > 300 else result
    
    def _simplificar_escena(self, scene_desc):
        """Simplifica descripcion de escena para imagenes (max 500 chars)"""
        if not scene_desc:
            return ""
        if len(scene_desc) <= 500:
            return scene_desc
        truncated = scene_desc[:500]
        last_period = truncated.rfind('.')
        if last_period > 300:
            return truncated[:last_period + 1]
        last_comma = truncated.rfind(',')
        if last_comma > 300:
            return truncated[:last_comma]
        return truncated
    
    def _procesar_imagen_video_secuencial(self, auto):
        """Procesa escena por escena: genera imagenes con consistencia"""
        escenas = auto.prompts_data.get("escenas", [])
        total = len(escenas)
        auto.log(f"\n{'='*60}")
        auto.log(f"MODO IMAGE-TO-VIDEO: {total} escenas")
        auto.log(f"{'='*60}")
        print("\n>>> Asegurate de estar en tab 'Images'. ENTER para comenzar...")
        input()
        auto.procesar_imagenes(calidad="1K", delay=5)
        auto.log(f"\n{'='*60}")
        auto.log("IMAGENES GENERADAS")
        auto.log(f"{'='*60}")
        auto.log("AHORA: Descarga cada imagen y animala en tab 'Videos'")
        auto.log(f"Las imagenes estan en: {auto.images_folder}")
    
    def enviar_a_imagen_video(self):
        """Flujo completo: Para cada escena -> Imagen -> Video"""
        if not self.json_data:
            try:
                preview_text = self.txt_json_preview.get("1.0", "end").strip()
                if preview_text.startswith("{"):
                    self.json_data = json.loads(preview_text)
            except:
                pass
        if not self.json_data:
            messagebox.showwarning("Aviso", "Primero genera los prompts")
            return
        escenas = self.json_data.get("escenas", [])
        if not escenas:
            messagebox.showwarning("Aviso", "No hay escenas")
            return
        style_dna = self.style_dna_var.get().strip()
        character_dna = self.character_dna_var.get().strip()
        full_data = {"config": self.json_data.get("config", {}).copy(), "escenas": []}
        full_data["config"]["tipo"] = "imagen_video"
        for escena in escenas:
            prompt_base = escena.get("prompt_en", "")
            video_prompt = escena.get("video_prompt", prompt_base)
            if not prompt_base:
                continue
            img_parts = []
            if style_dna:
                img_parts.append(style_dna[:200])
            if character_dna:
                img_parts.append(self._simplificar_character_dna(character_dna))
            img_parts.append(self._simplificar_escena(prompt_base))
            img_prompt = ". ".join(img_parts) + ". NO TEXT, NO WATERMARK."
            if len(img_prompt) > 1200:
                img_prompt = img_prompt[:1197] + "..."
            full_escena = {"index": escena.get("index", 1), "text_es": escena.get("text_es", ""), "prompt_en": img_prompt, "video_prompt": video_prompt, "character_dna": character_dna, "style_dna": style_dna}
            full_data["escenas"].append(full_escena)
        try:
            carpeta = Path(self.carpeta_salida.get())
            carpeta.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            json_path = carpeta / f"imagen_video_prompts_{timestamp}.json"
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(full_data, f, ensure_ascii=False, indent=2)
            self.log(f"[OK] JSON: {json_path}")
        except Exception as e:
            self.log(f"Error: {e}")
            return
        self.log(f"✅ {len(full_data['escenas'])} escenas imagen+video")
        respuesta = messagebox.askyesno("Image-to-Video", f"{len(full_data['escenas'])} escenas\n\n¿Iniciar proceso?")
        if respuesta:
            self._lanzar_image_automation(str(json_path), solo_imagenes=False)
    
    def _copiar_al_portapapeles(self, texto):
        """Copiar texto al portapapeles"""
        self.root.clipboard_clear()
        self.root.clipboard_append(texto)
        self.log("Copiado al portapapeles")
    
    def _guardar_json_automatico(self, data, prefijo="prompts"):
        """Guarda el JSON automaticamente"""
        try:
            carpeta = Path(self.carpeta_salida.get())
            carpeta.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            json_path = carpeta / f"{prefijo}_{timestamp}.json"
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            self.log(f"Guardado: {json_path.name}")
            return json_path
        except Exception as e:
            self.log(f"Error: {e}")
            return None
    
    def _mostrar_presets_estilo(self):
        """Muestra ventana con presets de estilo"""
        window = ctk.CTkToplevel(self.root)
        window.title("🎨 Presets de Estilo")
        window.geometry("700x500")
        ctk.CTkLabel(window, text="Haz clic en un estilo para copiarlo", font=FONTS["body_bold"]).pack(pady=10)
        scroll = ctk.CTkScrollableFrame(window)
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        STYLE_PRESETS = {
            "🇯🇵 Anime Shinkai": "cinematic anime style, photorealistic backgrounds, soft lighting, vibrant sky colors",
            "🏯 Studio Ghibli": "hand-painted anime style, warm earthy colors, soft edges, whimsical atmosphere",
            "⚔️ MAPPA Action": "modern anime style, dynamic action poses, sharp linework, high contrast lighting",
            "✨ Ufotable": "fluid anime style, dramatic lighting effects, CGI-enhanced backgrounds, vibrant colors",
            "🎮 Pixar 3D": "Pixar 3D animation, subsurface scattering skin, expressive eyes, detailed textures",
            "🏰 Disney 2D": "Classic Disney 2D animation, fluid movement, expressive characters, warm palette",
            "📚 Watercolor": "Children's book watercolor, soft edges, gentle colors, storybook aesthetic",
            "🎬 Cinematic": "cinematic still, film grain, anamorphic lens, movie scene, 35mm film",
            "📷 Photorealistic": "photorealistic, ultra detailed, 8K, realistic lighting, photograph quality",
        }
        def copiar_preset(estilo):
            self.style_dna_var.set(estilo)
            self.log(f"[OK] Estilo copiado")
            window.destroy()
        for nombre, estilo in STYLE_PRESETS.items():
            frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_light"])
            frame.pack(fill="x", pady=3, padx=5)
            ctk.CTkLabel(frame, text=nombre, font=FONTS["body_bold"], width=150).pack(side="left", padx=10, pady=8)
            ctk.CTkLabel(frame, text=estilo[:50] + "...", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(side="left", padx=5)
            ctk.CTkButton(frame, text="Usar", command=lambda e=estilo: copiar_preset(e), width=60, height=28).pack(side="right", padx=10)
    
    def _mostrar_guia_sora(self):
        """Mostrar ventana con la guía completa de SORA"""
        window = ctk.CTkToplevel(self.root)
        window.title("📖 Guía Completa de SORA - STUD.I.A")
        window.geometry("850x650")
        
        ctk.CTkLabel(window, text="🎬 GUÍA SORA - Técnicas que Funcionan", font=FONTS["subtitle"], text_color=COLORS["primary"]).pack(pady=15)
        
        text = ctk.CTkTextbox(window, font=FONTS["mono_small"], fg_color=COLORS["bg_input"], text_color=COLORS["text_primary"])
        text.pack(fill="both", expand=True, padx=20, pady=10)
        text.insert("1.0", SORA_GUIA_TEXTO)
        text.configure(state="disabled")
        
        ctk.CTkButton(window, text="Cerrar", command=window.destroy, fg_color=COLORS["error"], width=120).pack(pady=15)
    
    def _actualizar_modo_nombres(self):
        """Actualiza el indicador cuando cambia el checkbox de nombres reales"""
        if hasattr(self, 'lbl_modo_nombres'):
            if self.permitir_nombres_reales.get():
                self.lbl_modo_nombres.configure(text="Modo: NOMBRES REALES (solo Flux/SDXL, NO VEO 3)", text_color=COLORS["success"])
                self.log("Modo NOMBRES REALES activado - La IA usará nombres de famosos")
            else:
                self.lbl_modo_nombres.configure(text="Modo: Descripciones físicas (compatible VEO 3)", text_color=COLORS["text_secondary"])
                self.log("Modo DESCRIPCIONES activado - Sin nombres reales (compatible VEO 3)")
    
    def _copiar_dna_analisis(self):
        """Copia el CHARACTER DNA del análisis al campo de entrada"""
        if self.metadata_text:
            lines = self.metadata_text.split('\n')
            for line in lines:
                if any(key in line.lower() for key in ['personaje', 'character', 'protagonista', 'main']):
                    idx = lines.index(line)
                    for next_line in lines[idx:idx+5]:
                        if any(attr in next_line.lower() for attr in ['hair', 'eyes', 'wearing', 'year', 'old']):
                            self.character_dna_var.set(next_line.strip())
                            self.log("[OK] CHARACTER DNA copiado del análisis")
                            return
            self.log("⚠️ No se encontró CHARACTER DNA en el análisis. Defínelo manualmente.")
        else:
            messagebox.showinfo("Info", "Primero analiza el guión para extraer CHARACTER DNA")
    
    def _copiar_todos_prompts_sora(self):
        """Copiar todos los prompts SORA al portapapeles (alias)"""
        self._copiar_todos_prompts()
    
    def _exportar_prompts_sora_txt(self):
        """Exportar prompts SORA a TXT (alias)"""
        self._exportar_prompts_txt()
    
    def _regenerar_audio_individual(self):
        """Regenerar audio de una escena específica"""
        if not self.json_data or not self.proyecto_actual:
            messagebox.showwarning("Aviso", "Primero genera los audios")
            return
        try:
            idx = 0  # Por defecto regenerar el primero
            escenas = self.json_data.get("escenas", [])
            if 0 <= idx < len(escenas):
                escena = escenas[idx]
                texto = escena.get("text_es", "")
                num = str(escena.get("index", idx+1)).zfill(3)
                carpeta_audio = self.proyecto_actual / "audios"
                output = str(carpeta_audio / f"audio_{num}.mp3")
                api = self.api_audio.get()
                if api == "edge_tts":
                    success = self._generar_audio_edge_tts(texto, output)
                elif api == "elevenlabs":
                    success = self._generar_audio_elevenlabs(texto, output)
                else:
                    success = self._generar_audio_fish(texto, output)
                if success:
                    self.log(f"[OK] Audio {num} regenerado")
                else:
                    self.log(f"Error regenerando audio {num}")
        except Exception as e:
            self.log(f"Error: {e}")


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")
    root = ctk.CTk()
    app = STUDIAApp(root, embedded=False)
    root.mainloop()
