#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Módulo de Audio v2.0.0
Generación de voces con IA: Edge TTS (Gratis), Fish.audio (Pro), ElevenLabs (Premium)

TRES NIVELES DE TTS:
🆓 Edge TTS: Gratuito, 400+ voces, 140+ idiomas (Microsoft)
🎯 Fish.audio: Calidad pro, bajo costo, clonación de voz
👑 ElevenLabs: Premium, máxima calidad, industria estándar

ESTILO VISUAL: Alto contraste + Guía visual (como thumbnails.py)
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from datetime import datetime
import threading
import json
import os
import sys
import asyncio
import traceback

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN VISUAL - ALTO CONTRASTE + GUÍA VISUAL (estilo thumbnails.py)
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    # Fondos - Más diferenciados
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f12",
    "bg_light": "#18181b",
    "bg_card": "#1e1e23",
    "bg_card_alt": "#252530",
    "bg_input": "#0c0c0f",
    "bg_hover": "#2d2d35",
    
    # Acento principal - Azul vibrante
    "primary": "#3B82F6",
    "primary_hover": "#60A5FA",
    "primary_dim": "#1e3a5f",
    
    # Colores de estado - MUY VIBRANTES
    "success": "#10B981",
    "success_light": "#34D399",
    "success_dim": "#064e3b",
    "warning": "#F59E0B",
    "warning_light": "#FBBF24",
    "warning_dim": "#78350f",
    "error": "#EF4444",
    "error_light": "#F87171",
    "info": "#06B6D4",
    "info_light": "#22D3EE",
    "info_dim": "#164e63",
    "purple": "#8B5CF6",
    "purple_light": "#A78BFA",
    "purple_dim": "#4c1d95",
    "pink": "#EC4899",
    "pink_dim": "#4a1942",
    "pink_light": "#F472B6",
    "orange": "#F97316",
    "orange_dim": "#7c2d12",
    "yellow": "#FBBF24",
    "cyan": "#22D3EE",
    "green": "#10B981",
    
    # Textos - MÁXIMO CONTRASTE
    "text": "#FFFFFF",
    "text_bright": "#FFFFFF",
    "text_secondary": "#F1F5F9",
    "text_muted": "#CBD5E1",
    "text_dim": "#94A3B8",
    "text_placeholder": "#64748B",
    
    # Bordes - Más visibles
    "border": "#3f3f46",
    "border_light": "#52525b",
    "border_accent": "#4f46e5",
}

# Fuentes - GRANDES Y LEGIBLES
FONTS = {
    "title": ("Segoe UI", 26, "bold"),
    "subtitle": ("Segoe UI", 18, "bold"),
    "heading": ("Segoe UI", 15, "bold"),
    "body": ("Segoe UI", 14),
    "body_bold": ("Segoe UI", 14, "bold"),
    "small": ("Segoe UI", 13),
    "tiny": ("Segoe UI", 12),
    "mono": ("Consolas", 13),
    "mono_small": ("Consolas", 12),
}

VERSION = "2.0.0"

# ═══════════════════════════════════════════════════════════════════════════════
# IMPORTS STUD.I.A
# ═══════════════════════════════════════════════════════════════════════════════

sys.path.insert(0, str(Path(__file__).parent.parent))

# Sistema de logging
try:
    from shared.logger import get_logger
    logger = get_logger("audio")
except ImportError:
    import logging
    logger = logging.getLogger(__name__)

try:
    from shared.config import config
    STANDALONE = False
except ImportError:
    try:
        from config import config
        STANDALONE = False
    except ImportError:
        STANDALONE = True
        class MinimalConfig:
            def get_api_key(self, key): return ""
            def set_api_key(self, key, value): pass
            elevenlabs_key = ""
            fish_audio_key = ""
        config = MinimalConfig()

# Cache de modelos para evitar recargas
try:
    from shared.model_cache import ModelCache, get_cached_model
except ImportError:
    # Fallback si no existe
    class ModelCache:
        _cache = {}
        @classmethod
        def get(cls, name, loader, size=None):
            if name not in cls._cache:
                cls._cache[name] = loader()
            return cls._cache[name]
        @classmethod
        def clear(cls, name=None):
            if name:
                cls._cache.pop(name, None)
            else:
                cls._cache.clear()
    def get_cached_model(name, loader, size=None):
        return ModelCache.get(name, loader, size)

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

# ═══════════════════════════════════════════════════════════════════════════════
# VOCES PREDEFINIDAS - EDGE TTS (Microsoft)
# ═══════════════════════════════════════════════════════════════════════════════

# VOCES VERIFICADAS - Edge TTS (Enero 2025) - 322 voces disponibles
EDGE_TTS_VOICES = {
    # ═══════════════════════════════════════════════════════════════════════════
    # ESPANOL - Todos los paises (22 paises, 44 voces)
    # ═══════════════════════════════════════════════════════════════════════════
    "Espanol (Espana)": [
        ("es-ES-AlvaroNeural", "Alvaro", "Masculina, profesional"),
        ("es-ES-ElviraNeural", "Elvira", "Femenina, calida"),
        ("es-ES-XimenaNeural", "Ximena", "Femenina, clara"),
    ],
    "Espanol (Mexico)": [
        ("es-MX-DaliaNeural", "Dalia", "Femenina, calida"),
        ("es-MX-JorgeNeural", "Jorge", "Masculina, profesional"),
    ],
    "Espanol (Argentina)": [
        ("es-AR-ElenaNeural", "Elena", "Femenina, portena"),
        ("es-AR-TomasNeural", "Tomas", "Masculina, porteno"),
    ],
    "Espanol (Colombia)": [
        ("es-CO-GonzaloNeural", "Gonzalo", "Masculina, costeno"),
        ("es-CO-SalomeNeural", "Salome", "Femenina, paisa"),
    ],
    "Espanol (Chile)": [
        ("es-CL-CatalinaNeural", "Catalina", "Femenina, chilena"),
        ("es-CL-LorenzoNeural", "Lorenzo", "Masculina, chileno"),
    ],
    "Espanol (Peru)": [
        ("es-PE-AlexNeural", "Alex", "Masculina, limeno"),
        ("es-PE-CamilaNeural", "Camila", "Femenina, limena"),
    ],
    "Espanol (EEUU)": [
        ("es-US-AlonsoNeural", "Alonso", "Masculina, latino USA"),
        ("es-US-PalomaNeural", "Paloma", "Femenina, latina USA"),
    ],
    "Espanol (Venezuela)": [
        ("es-VE-PaolaNeural", "Paola", "Femenina, venezolana"),
        ("es-VE-SebastianNeural", "Sebastian", "Masculina, venezolano"),
    ],
    "Espanol (Ecuador)": [
        ("es-EC-AndreaNeural", "Andrea", "Femenina, ecuatoriana"),
        ("es-EC-LuisNeural", "Luis", "Masculina, ecuatoriano"),
    ],
    "Espanol (Bolivia)": [
        ("es-BO-MarceloNeural", "Marcelo", "Masculina, boliviano"),
        ("es-BO-SofiaNeural", "Sofia", "Femenina, boliviana"),
    ],
    "Espanol (Costa Rica)": [
        ("es-CR-JuanNeural", "Juan", "Masculina, costarricense"),
        ("es-CR-MariaNeural", "Maria", "Femenina, costarricense"),
    ],
    "Espanol (Cuba)": [
        ("es-CU-BelkysNeural", "Belkys", "Femenina, cubana"),
        ("es-CU-ManuelNeural", "Manuel", "Masculina, cubano"),
    ],
    "Espanol (Dominicana)": [
        ("es-DO-EmilioNeural", "Emilio", "Masculina, dominicano"),
        ("es-DO-RamonaNeural", "Ramona", "Femenina, dominicana"),
    ],
    "Espanol (Guatemala)": [
        ("es-GT-AndresNeural", "Andres", "Masculina, guatemalteco"),
        ("es-GT-MartaNeural", "Marta", "Femenina, guatemalteca"),
    ],
    "Espanol (Honduras)": [
        ("es-HN-CarlosNeural", "Carlos", "Masculina, hondureno"),
        ("es-HN-KarlaNeural", "Karla", "Femenina, hondurena"),
    ],
    "Espanol (Nicaragua)": [
        ("es-NI-FedericoNeural", "Federico", "Masculina, nicaraguense"),
        ("es-NI-YolandaNeural", "Yolanda", "Femenina, nicaraguense"),
    ],
    "Espanol (Panama)": [
        ("es-PA-MargaritaNeural", "Margarita", "Femenina, panamena"),
        ("es-PA-RobertoNeural", "Roberto", "Masculina, panameno"),
    ],
    "Espanol (Puerto Rico)": [
        ("es-PR-KarinaNeural", "Karina", "Femenina, boricua"),
        ("es-PR-VictorNeural", "Victor", "Masculina, boricua"),
    ],
    "Espanol (Paraguay)": [
        ("es-PY-MarioNeural", "Mario", "Masculina, paraguayo"),
        ("es-PY-TaniaNeural", "Tania", "Femenina, paraguaya"),
    ],
    "Espanol (El Salvador)": [
        ("es-SV-LorenaNeural", "Lorena", "Femenina, salvadorena"),
        ("es-SV-RodrigoNeural", "Rodrigo", "Masculina, salvadoreno"),
    ],
    "Espanol (Uruguay)": [
        ("es-UY-MateoNeural", "Mateo", "Masculina, uruguayo"),
        ("es-UY-ValentinaNeural", "Valentina", "Femenina, uruguaya"),
    ],
    "Espanol (Guinea Ecuatorial)": [
        ("es-GQ-JavierNeural", "Javier", "Masculina, ecuatoguineano"),
        ("es-GQ-TeresaNeural", "Teresa", "Femenina, ecuatoguineana"),
    ],
    # ═══════════════════════════════════════════════════════════════════════════
    # INGLES - Multiples variantes
    # ═══════════════════════════════════════════════════════════════════════════
    "English (US)": [
        ("en-US-JennyNeural", "Jenny", "Female, friendly"),
        ("en-US-GuyNeural", "Guy", "Male, professional"),
        ("en-US-AriaNeural", "Aria", "Female, expressive"),
        ("en-US-AnaNeural", "Ana", "Female, young"),
        ("en-US-AndrewNeural", "Andrew", "Male, casual"),
        ("en-US-AvaNeural", "Ava", "Female, warm"),
        ("en-US-BrianNeural", "Brian", "Male, narrator"),
        ("en-US-ChristopherNeural", "Christopher", "Male, formal"),
        ("en-US-EmmaNeural", "Emma", "Female, clear"),
        ("en-US-EricNeural", "Eric", "Male, young"),
        ("en-US-MichelleNeural", "Michelle", "Female, professional"),
        ("en-US-RogerNeural", "Roger", "Male, mature"),
        ("en-US-SteffanNeural", "Steffan", "Male, accent"),
    ],
    "English (UK)": [
        ("en-GB-SoniaNeural", "Sonia", "Female, British"),
        ("en-GB-RyanNeural", "Ryan", "Male, British"),
        ("en-GB-LibbyNeural", "Libby", "Female, young"),
        ("en-GB-MaisieNeural", "Maisie", "Female, casual"),
        ("en-GB-ThomasNeural", "Thomas", "Male, narrator"),
    ],
    "English (Australia)": [
        ("en-AU-NatashaNeural", "Natasha", "Female, Australian"),
        ("en-AU-WilliamNeural", "William", "Male, Australian"),
    ],
    "English (Canada)": [
        ("en-CA-ClaraNeural", "Clara", "Female, Canadian"),
        ("en-CA-LiamNeural", "Liam", "Male, Canadian"),
    ],
    "English (Ireland)": [
        ("en-IE-ConnorNeural", "Connor", "Male, Irish"),
        ("en-IE-EmilyNeural", "Emily", "Female, Irish"),
    ],
    "English (India)": [
        ("en-IN-NeerjaNeural", "Neerja", "Female, Indian"),
        ("en-IN-PrabhatNeural", "Prabhat", "Male, Indian"),
    ],
    "English (New Zealand)": [
        ("en-NZ-MitchellNeural", "Mitchell", "Male, Kiwi"),
        ("en-NZ-MollyNeural", "Molly", "Female, Kiwi"),
    ],
    "English (South Africa)": [
        ("en-ZA-LeahNeural", "Leah", "Female, South African"),
        ("en-ZA-LukeNeural", "Luke", "Male, South African"),
    ],
    # ═══════════════════════════════════════════════════════════════════════════
    # OTROS IDIOMAS PRINCIPALES
    # ═══════════════════════════════════════════════════════════════════════════
    "Francais (France)": [
        ("fr-FR-DeniseNeural", "Denise", "Feminine, professionnelle"),
        ("fr-FR-HenriNeural", "Henri", "Masculine, narrateur"),
        ("fr-FR-EloiseNeural", "Eloise", "Feminine, jeune"),
        ("fr-FR-RemyMultilingualNeural", "Remy", "Masculine, multilingual"),
        ("fr-FR-VivienneMultilingualNeural", "Vivienne", "Feminine, multilingual"),
    ],
    "Francais (Canada)": [
        ("fr-CA-SylvieNeural", "Sylvie", "Feminine, quebecoise"),
        ("fr-CA-JeanNeural", "Jean", "Masculine, quebecois"),
        ("fr-CA-AntoineNeural", "Antoine", "Masculine, casual"),
        ("fr-CA-ThierryNeural", "Thierry", "Masculine, narrateur"),
    ],
    "Portugues (Brasil)": [
        ("pt-BR-FranciscaNeural", "Francisca", "Feminina, profissional"),
        ("pt-BR-AntonioNeural", "Antonio", "Masculina, narrador"),
        ("pt-BR-ThalitaNeural", "Thalita", "Feminina, jovem"),
    ],
    "Portugues (Portugal)": [
        ("pt-PT-RaquelNeural", "Raquel", "Feminina, portuguesa"),
        ("pt-PT-DuarteNeural", "Duarte", "Masculina, portugues"),
    ],
    "Italiano": [
        ("it-IT-ElsaNeural", "Elsa", "Femminile, professionale"),
        ("it-IT-DiegoNeural", "Diego", "Maschile, narratore"),
        ("it-IT-IsabellaNeural", "Isabella", "Femminile, calda"),
        ("it-IT-GiuseppeNeural", "Giuseppe", "Maschile, formale"),
    ],
    "Deutsch (Germany)": [
        ("de-DE-KatjaNeural", "Katja", "Weiblich, professionell"),
        ("de-DE-ConradNeural", "Conrad", "Mannlich, Erzahler"),
        ("de-DE-AmalaNeural", "Amala", "Weiblich, warm"),
    ],
    "Deutsch (Austria)": [
        ("de-AT-IngridNeural", "Ingrid", "Weiblich, Osterreich"),
        ("de-AT-JonasNeural", "Jonas", "Mannlich, Osterreich"),
    ],
    "Deutsch (Switzerland)": [
        ("de-CH-JanNeural", "Jan", "Mannlich, Schweiz"),
        ("de-CH-LeniNeural", "Leni", "Weiblich, Schweiz"),
    ],
    # ═══════════════════════════════════════════════════════════════════════════
    # IDIOMAS ASIATICOS
    # ═══════════════════════════════════════════════════════════════════════════
    "Japanese": [
        ("ja-JP-NanamiNeural", "Nanami", "Female, professional"),
        ("ja-JP-KeitaNeural", "Keita", "Male, narrator"),
    ],
    "Korean": [
        ("ko-KR-SunHiNeural", "SunHi", "Female, professional"),
        ("ko-KR-InJoonNeural", "InJoon", "Male, narrator"),
        ("ko-KR-HyunsuNeural", "Hyunsu", "Male, casual"),
    ],
    "Chinese (Mandarin)": [
        ("zh-CN-XiaoxiaoNeural", "Xiaoxiao", "Female, professional"),
        ("zh-CN-YunxiNeural", "Yunxi", "Male, narrator"),
        ("zh-CN-YunjianNeural", "Yunjian", "Male, news"),
        ("zh-CN-XiaoyiNeural", "Xiaoyi", "Female, lively"),
        ("zh-CN-YunyangNeural", "Yunyang", "Male, customer service"),
    ],
    "Chinese (Taiwan)": [
        ("zh-TW-HsiaoChenNeural", "HsiaoChen", "Female, Taiwanese"),
        ("zh-TW-YunJheNeural", "YunJhe", "Male, Taiwanese"),
        ("zh-TW-HsiaoYuNeural", "HsiaoYu", "Female, casual"),
    ],
    "Chinese (Cantonese)": [
        ("zh-HK-HiuGaaiNeural", "HiuGaai", "Female, Hong Kong"),
        ("zh-HK-WanLungNeural", "WanLung", "Male, Hong Kong"),
        ("zh-HK-HiuMaanNeural", "HiuMaan", "Female, casual"),
    ],
    "Hindi": [
        ("hi-IN-SwaraNeural", "Swara", "Female, Indian"),
        ("hi-IN-MadhurNeural", "Madhur", "Male, Indian"),
    ],
    "Thai": [
        ("th-TH-PremwadeeNeural", "Premwadee", "Female, Thai"),
        ("th-TH-NiwatNeural", "Niwat", "Male, Thai"),
    ],
    "Vietnamese": [
        ("vi-VN-HoaiMyNeural", "HoaiMy", "Female, Vietnamese"),
        ("vi-VN-NamMinhNeural", "NamMinh", "Male, Vietnamese"),
    ],
    "Indonesian": [
        ("id-ID-GadisNeural", "Gadis", "Female, Indonesian"),
        ("id-ID-ArdiNeural", "Ardi", "Male, Indonesian"),
    ],
    "Filipino": [
        ("fil-PH-AngeloNeural", "Angelo", "Male, Filipino"),
        ("fil-PH-BlessicaNeural", "Blessica", "Female, Filipino"),
    ],
    # ═══════════════════════════════════════════════════════════════════════════
    # OTROS IDIOMAS EUROPEOS
    # ═══════════════════════════════════════════════════════════════════════════
    "Russian": [
        ("ru-RU-DmitryNeural", "Dmitry", "Male, Russian"),
        ("ru-RU-SvetlanaNeural", "Svetlana", "Female, Russian"),
    ],
    "Polish": [
        ("pl-PL-MarekNeural", "Marek", "Male, Polish"),
        ("pl-PL-ZofiaNeural", "Zofia", "Female, Polish"),
    ],
    "Dutch": [
        ("nl-NL-ColetteNeural", "Colette", "Female, Dutch"),
        ("nl-NL-MaartenNeural", "Maarten", "Male, Dutch"),
        ("nl-NL-FennaNeural", "Fenna", "Female, casual"),
    ],
    "Swedish": [
        ("sv-SE-SofieNeural", "Sofie", "Female, Swedish"),
        ("sv-SE-MattiasNeural", "Mattias", "Male, Swedish"),
    ],
    "Norwegian": [
        ("nb-NO-PernilleNeural", "Pernille", "Female, Norwegian"),
        ("nb-NO-FinnNeural", "Finn", "Male, Norwegian"),
    ],
    "Danish": [
        ("da-DK-ChristelNeural", "Christel", "Female, Danish"),
        ("da-DK-JeppeNeural", "Jeppe", "Male, Danish"),
    ],
    "Finnish": [
        ("fi-FI-NooraNeural", "Noora", "Female, Finnish"),
        ("fi-FI-HarriNeural", "Harri", "Male, Finnish"),
    ],
    "Greek": [
        ("el-GR-AthinaNeural", "Athina", "Female, Greek"),
        ("el-GR-NestorasNeural", "Nestoras", "Male, Greek"),
    ],
    "Turkish": [
        ("tr-TR-EmelNeural", "Emel", "Female, Turkish"),
        ("tr-TR-AhmetNeural", "Ahmet", "Male, Turkish"),
    ],
    "Czech": [
        ("cs-CZ-VlastaNeural", "Vlasta", "Female, Czech"),
        ("cs-CZ-AntoninNeural", "Antonin", "Male, Czech"),
    ],
    "Romanian": [
        ("ro-RO-AlinaNeural", "Alina", "Female, Romanian"),
        ("ro-RO-EmilNeural", "Emil", "Male, Romanian"),
    ],
    "Hungarian": [
        ("hu-HU-NoemiNeural", "Noemi", "Female, Hungarian"),
        ("hu-HU-TamasNeural", "Tamas", "Male, Hungarian"),
    ],
    "Ukrainian": [
        ("uk-UA-PolinaNeural", "Polina", "Female, Ukrainian"),
        ("uk-UA-OstapNeural", "Ostap", "Male, Ukrainian"),
    ],
    # ═══════════════════════════════════════════════════════════════════════════
    # ARABE Y OTRAS
    # ═══════════════════════════════════════════════════════════════════════════
    "Arabic (Saudi)": [
        ("ar-SA-ZariyahNeural", "Zariyah", "Female, Saudi"),
        ("ar-SA-HamedNeural", "Hamed", "Male, Saudi"),
    ],
    "Arabic (Egypt)": [
        ("ar-EG-SalmaNeural", "Salma", "Female, Egyptian"),
        ("ar-EG-ShakirNeural", "Shakir", "Male, Egyptian"),
    ],
    "Hebrew": [
        ("he-IL-HilaNeural", "Hila", "Female, Israeli"),
        ("he-IL-AvriNeural", "Avri", "Male, Israeli"),
    ],
    "Persian": [
        ("fa-IR-DilaraNeural", "Dilara", "Female, Persian"),
        ("fa-IR-FaridNeural", "Farid", "Male, Persian"),
    ],
    "Catalan": [
        ("ca-ES-JoanaNeural", "Joana", "Femenina, catalana"),
        ("ca-ES-EnricNeural", "Enric", "Masculina, catalan"),
    ],
    "Galician": [
        ("gl-ES-SabelaNeural", "Sabela", "Femenina, gallega"),
        ("gl-ES-RoiNeural", "Roi", "Masculina, gallego"),
    ],
}

# ═══════════════════════════════════════════════════════════════════════════════
# PIPER TTS - Voces en español (Local, CPU, GRATIS)
# ═══════════════════════════════════════════════════════════════════════════════

PIPER_VOICES_ES = {
    "es_ES": [
        {"id": "es_ES-mls_10246-low", "name": "MLS 10246", "gender": "Femenino", "quality": "low", "size_mb": 15},
        {"id": "es_ES-mls_9972-low", "name": "MLS 9972", "gender": "Masculino", "quality": "low", "size_mb": 15},
        {"id": "es_ES-davefx-medium", "name": "DaveFX", "gender": "Masculino", "quality": "medium", "size_mb": 30},
    ],
    "es_MX": [
        {"id": "es_MX-ald-medium", "name": "ALD", "gender": "Masculino", "quality": "medium", "size_mb": 30},
        {"id": "es_MX-claude-high", "name": "Claude", "gender": "Masculino", "quality": "high", "size_mb": 60},
    ],
}

# ElevenLabs voces (actualizado 2026 - voces gratuitas y populares)
ELEVENLABS_VOICES = [
    # Voces gratuitas populares
    ("pNInz6obpgDQGcFmaJgB", "Adam", "Masculina, seria, profesional"),
    ("EXAVITQu4vr4xnSDxMaL", "Bella", "Femenina, calida, conversacional"),
    ("onwK4e9ZLuTAKqWW03F9", "Daniel", "Masculina, profunda, narraciones"),
    ("jBpfuIE2acCO8z3wKNLl", "Emily", "Femenina, joven, energetica"),
    ("N2lVS1w4EtoT3dr4eOWO", "Callum", "Masculina, britanica, elegante"),
    ("XB0fDUnXU5powFXDhCwa", "Charlotte", "Femenina, suave, ASMR"),
    ("ErXwobaYiN019PkySvjV", "Antoni", "Masculina, expresiva, calida"),
    ("MF3mGyEYCl7XYWbV9V6O", "Elli", "Femenina, joven, clara"),
    # Voces adicionales populares
    ("21m00Tcm4TlvDq8ikWAM", "Rachel", "Femenina, americana, clara"),
    ("AZnzlk1XvdvUeBnXmlld", "Domi", "Femenina, fuerte, directa"),
    ("CYw3kZ02Hs0563khs1Fj", "Dave", "Masculina, britanica, casual"),
    ("D38z5RcWu1voky8WS1ja", "Fin", "Masculina, irlandesa, amigable"),
    ("IKne3meq5aSn9XLyUdCD", "Charlie", "Masculina, australiana, casual"),
    ("JBFqnCBsd6RMkjVDRZzb", "George", "Masculina, britanica, narraciones"),
    ("ThT5KcBeYPX3keUQqHPh", "Dorothy", "Femenina, britanica, agradable"),
    ("VR6AewLTigWG4xSOukaG", "Arnold", "Masculina, americana, narraciones"),
    ("flq6f7yk4E4fJM5XTYuZ", "Michael", "Masculina, americana, casual"),
    ("pqHfZKP75CvOlQylNhV4", "Bill", "Masculina, americana, documental"),
    ("t0jbNlBVZ17f02VDIeMI", "Jessie", "Masculina, americana, videojuegos"),
    ("yoZ06aMxZJJ28mfd3POQ", "Sam", "Masculina, americana, dinamica"),
]

# ElevenLabs modelos disponibles
ELEVENLABS_MODELS = [
    ("eleven_multilingual_v2", "Multilingual v2 (Recomendado)", "29 idiomas, mejor calidad"),
    ("eleven_turbo_v2_5", "Turbo v2.5 (Rapido)", "Baja latencia, ingles optimizado"),
    ("eleven_flash_v2_5", "Flash v2.5 (Ultra rapido)", "Minima latencia, streaming"),
    ("eleven_monolingual_v1", "Monolingual v1 (Ingles)", "Solo ingles, legacy"),
]

# Fish.audio modelos (actualizado 2026)
FISH_AUDIO_MODELS = [
    ("speech-1.6", "Speech 1.6 (Nuevo)", "Mejor calidad, expresivo"),
    ("speech-1.5", "Speech 1.5", "Estable, multilingue"),
    ("speech-1", "Speech 1.0 (Clasico)", "Version original"),
]

# Fish.audio voces predefinidas (reference_id publicos)
# Nota: Estos son IDs de voces publicas de fish.audio/discover
FISH_AUDIO_VOICES = [
    ("", "Sin voz (clonar)", "Usa tu propio audio de referencia"),
    ("e58b0d7efca34eb38d5c4985e378abcb", "Narrator (EN)", "Masculina, narracion profesional"),
    ("7f92f8afb8ec43bf81429cc1c9199cb1", "Storyteller (EN)", "Masculina, cuentacuentos"),
    ("a0e99b7de60f4e5cb055c4ec3df72f46", "Luna (ES)", "Femenina, espanol neutral"),
    ("bf6ebf8f7eb94c5f8e8c82b7ee5f7f8b", "Sofia (ES)", "Femenina, espanol latino"),
    ("d4f56b8f9a7d4e5c8b2c9e1f3a5d7b9c", "Carlos (ES)", "Masculina, espanol latino"),
]

# Fish Audio emociones (solo modelos V3/Speech 1.5+)
FISH_AUDIO_EMOTIONS = [
    ("auto", "Auto (Detectar)"),
    ("happy", "Feliz"),
    ("sad", "Triste"),
    ("angry", "Enfadado"),
    ("fearful", "Asustado"),
    ("surprised", "Sorprendido"),
    ("calm", "Calmado"),
    ("excited", "Emocionado"),
]

# Qwen3-TTS modelos y voces
QWEN3_MODELS = [
    ("0.6B", "0.6B (Rapido)", "2-3GB VRAM, velocidad optima"),
    ("1.7B", "1.7B (Calidad)", "4-5GB VRAM, maxima calidad"),
]

QWEN3_VOICES = [
    ("Vivian", "Vivian", "Femenina, clara"),
    ("Serena", "Serena", "Femenina, suave"),
    ("Uncle_Fu", "Uncle Fu", "Masculina, madura"),
    ("Dylan", "Dylan", "Masculina, joven"),
    ("Eric", "Eric", "Masculina, profesional"),
    ("Ryan", "Ryan", "Masculina, neutra"),
    ("Aiden", "Aiden", "Masculina, energetica"),
    ("Ono_Anna", "Ono Anna", "Femenina, japonesa"),
    ("Sohee", "Sohee", "Femenina, coreana"),
]

QWEN3_LANGUAGES = [
    ("Spanish", "Espanol"),
    ("English", "Ingles"),
    ("Chinese", "Chino"),
    ("Japanese", "Japones"),
    ("Korean", "Coreano"),
    ("German", "Aleman"),
    ("French", "Frances"),
    ("Russian", "Ruso"),
    ("Portuguese", "Portugues"),
    ("Italian", "Italiano"),
]

QWEN3_MODES = [
    ("predefined", "🎤 Voz Predefinida", "Usa una de las 9 voces incluidas"),
    ("design", "🎨 Disenar Voz", "Describe la voz que quieres con texto"),
    ("clone", "🎭 Clonar Voz", "Clona cualquier voz con 3-10 seg de audio"),
]

# ═══════════════════════════════════════════════════════════════════════════════
# KOKORO TTS - Modelo ligero que funciona en CPU
# ═══════════════════════════════════════════════════════════════════════════════

KOKORO_VOICES = [
    # Voces en ingles americano
    ("af_heart", "Heart", "Femenina, calida, americana"),
    ("af_bella", "Bella", "Femenina, dulce, americana"),
    ("af_nicole", "Nicole", "Femenina, profesional, americana"),
    ("af_sarah", "Sarah", "Femenina, clara, americana"),
    ("af_sky", "Sky", "Femenina, joven, americana"),
    ("am_adam", "Adam", "Masculina, profesional, americano"),
    ("am_michael", "Michael", "Masculina, madura, americano"),
    # Voces en ingles britanico
    ("bf_emma", "Emma (UK)", "Femenina, britanica"),
    ("bf_isabella", "Isabella (UK)", "Femenina, elegante, britanica"),
    ("bm_george", "George (UK)", "Masculina, britanico"),
    ("bm_lewis", "Lewis (UK)", "Masculina, joven, britanico"),
    # Voces en espanol - Latinoamerica
    ("ef_dora", "Dora", "Femenina, espanola/latina"),
    ("em_alex", "Alex", "Masculina, espanol/latino"),
    ("em_santa", "Santa", "Masculina, madura, espanol"),
    # Voces en japones
    ("jf_alpha", "Alpha (JP)", "Femenina, japonesa"),
    ("jf_gongitsune", "Gongitsune (JP)", "Femenina, suave, japonesa"),
    ("jm_kumo", "Kumo (JP)", "Masculina, japones"),
    # Voces en chino
    ("zf_xiaobei", "Xiaobei (CN)", "Femenina, china"),
    ("zf_xiaoni", "Xiaoni (CN)", "Femenina, joven, china"),
    ("zm_yunjian", "Yunjian (CN)", "Masculina, chino"),
    # Voces en coreano
    ("kf_sarah", "Sarah (KR)", "Femenina, coreana"),
    ("km_chul", "Chul (KR)", "Masculina, coreano"),
    # Voces en frances
    ("ff_sonia", "Sonia (FR)", "Femenina, francesa"),
    ("fm_antoine", "Antoine (FR)", "Masculina, frances"),
    # Voces en italiano
    ("if_sara", "Sara (IT)", "Femenina, italiana"),
    ("im_nicola", "Nicola (IT)", "Masculina, italiano"),
    # Voces en portugues brasileno
    ("pf_dora", "Dora (BR)", "Femenina, brasilena"),
    ("pm_alex", "Alex (BR)", "Masculina, brasileno"),
    # Voces en hindi
    ("hf_alpha", "Alpha (HI)", "Femenina, hindi"),
    ("hm_omega", "Omega (HI)", "Masculina, hindi"),
]

KOKORO_LANGUAGES = {
    "en-us": "Ingles (US)",
    "en-gb": "Ingles (UK)",
    "es": "Espanol",
    "ja": "Japones",
    "zh": "Chino",
    "ko": "Coreano",
    "fr": "Frances",
    "it": "Italiano",
    "pt-br": "Portugues (BR)",
    "hi": "Hindi",
}

# ═══════════════════════════════════════════════════════════════════════════════
# CHATTERBOX TTS - Alta calidad con emociones (Resemble AI)
# ═══════════════════════════════════════════════════════════════════════════════

# Voces disponibles en Chatterbox (default + clonacion)
CHATTERBOX_VOICES = [
    ("default", "Voz Default", "Voz neutra integrada en el modelo"),
    ("custom", "Voz Personalizada", "Clonar voz desde audio de referencia"),
]

CHATTERBOX_EMOTIONS = [
    ("neutral", "Neutral", "Tono normal, sin emocion especifica"),
    ("happy", "Feliz", "Alegre, entusiasta"),
    ("sad", "Triste", "Melancolico, apagado"),
    ("angry", "Enfadado", "Intenso, agresivo"),
    ("surprised", "Sorprendido", "Asombrado, incredulo"),
    ("fearful", "Asustado", "Nervioso, temeroso"),
    ("disgusted", "Disgustado", "Desagrado, rechazo"),
]

CHATTERBOX_TAGS = {
    "[laugh]": "Risa",
    "[sigh]": "Suspiro",
    "[cough]": "Tos",
    "[gasp]": "Jadeo",
    "[groan]": "Quejido",
    "[yawn]": "Bostezo",
}


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES AUXILIARES
# ═══════════════════════════════════════════════════════════════════════════════

def _verificar_conexion_internet(host: str, port: int = 443, timeout: int = 5) -> None:
    """
    Verifica la conexión a internet intentando conectar a un host específico.

    Args:
        host: Hostname del servidor a verificar (ej: "api.fish.audio")
        port: Puerto para la conexión (default: 443 para HTTPS)
        timeout: Tiempo de espera en segundos (default: 5)

    Raises:
        ValueError: Si no hay conexión a internet
    """
    import socket
    try:
        socket.create_connection((host, port), timeout=timeout)
    except (socket.timeout, OSError):
        raise ValueError(
            "No hay conexion a internet\n\n"
            f"Se requiere conexion a internet para conectar con {host}.\n"
            "Verifica tu conexion e intenta de nuevo."
        )


# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class AudioGeneratorGUI:
    """Módulo de generación de audio con IA - Estilo thumbnails.py."""

    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame

        # Estado (thread-safe con lock)
        self._state_lock = threading.Lock()
        self.audio_generado = None
        self.archivo_audio = None
        self.voz_clonar_path = None
        self.placeholder_text = "Escribe o pega aquí el texto que quieres convertir a voz..."
        self._generando = False  # Flag para evitar generaciones simultáneas

        # Estado Qwen3-TTS
        self._qwen3_model = None
        self._qwen3_model_loaded = False
        self._qwen3_model_size = None
        self._qwen3_model_type = None  # "base" o "customvoice"
        self._qwen3_ref_audio_path = None
        
        # Crear interfaz
        if embedded and parent_frame:
            self.frame_principal = ctk.CTkFrame(parent_frame, fg_color=COLORS["bg_dark"])
            self.frame_principal.pack(fill="both", expand=True)
        else:
            self.frame_principal = ctk.CTkFrame(root, fg_color=COLORS["bg_dark"])
            self.frame_principal.pack(fill="both", expand=True)
        
        self._crear_interfaz()
    
    def _crear_interfaz(self):
        """Crea la interfaz principal con estilo thumbnails.py."""
        # Scroll principal
        self.scroll = ctk.CTkScrollableFrame(
            self.frame_principal,
            fg_color=COLORS["bg_dark"],
            scrollbar_button_color=COLORS["bg_hover"]
        )
        self.scroll.pack(fill="both", expand=True, padx=30, pady=20)
        
        # Header
        self._crear_header()
        
        # Tabs de motores
        self._crear_tabs()
        
        # Área de texto
        self._crear_area_texto()
        
        # Controles de generación
        self._crear_controles()
        
        # Seccion de procesamiento por lotes (batch)
        self._crear_seccion_batch()

        # Área de resultado
        self._crear_area_resultado()
    
    def _crear_header(self):
        """Header con título, versión y flujo de trabajo - estilo thumbnails.py."""
        header = ctk.CTkFrame(self.scroll, fg_color="transparent", height=80)
        header.pack(fill="x", pady=(0, 20))
        header.pack_propagate(False)
        
        # Lado izquierdo: Icono + Título + Badge versión
        left_frame = ctk.CTkFrame(header, fg_color="transparent")
        left_frame.pack(side="left", fill="y")
        
        # Icono en cuadrado de color
        icon_bg = ctk.CTkFrame(left_frame, width=56, height=56, corner_radius=14, fg_color=COLORS["success"])
        icon_bg.pack(side="left", padx=(0, 16))
        icon_bg.pack_propagate(False)
        ctk.CTkLabel(icon_bg, text="🔊", font=("Segoe UI", 26)).place(relx=0.5, rely=0.5, anchor="center")
        
        # Título y badge
        title_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        title_frame.pack(side="left", fill="y", pady=5)
        
        title_row = ctk.CTkFrame(title_frame, fg_color="transparent")
        title_row.pack(anchor="w")
        
        ctk.CTkLabel(
            title_row,
            text="Generador de Audio",
            font=FONTS["title"],
            text_color=COLORS["text"]
        ).pack(side="left")
        
        # Badge versión
        version_badge = ctk.CTkFrame(title_row, fg_color=COLORS["success_dim"], corner_radius=6)
        version_badge.pack(side="left", padx=(12, 0))
        ctk.CTkLabel(
            version_badge,
            text=f"v{VERSION}",
            font=FONTS["tiny"],
            text_color=COLORS["success"]
        ).pack(padx=10, pady=4)
        
        # Subtítulo
        ctk.CTkLabel(
            title_frame,
            text="Convierte texto en voz natural con IA",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(4, 0))
        
        # Lado derecho: Flujo de trabajo
        flow_frame = ctk.CTkFrame(header, fg_color=COLORS["bg_card"], corner_radius=12)
        flow_frame.pack(side="right", pady=10)
        flow_inner = ctk.CTkFrame(flow_frame, fg_color="transparent")
        flow_inner.pack(padx=20, pady=12)
        
        steps = [
            ("1", "Texto", COLORS["info"]),
            ("2", "Motor", COLORS["purple"]),
            ("3", "Generar", COLORS["success"])
        ]
        
        for i, (num, label, color) in enumerate(steps):
            step_frame = ctk.CTkFrame(flow_inner, fg_color="transparent")
            step_frame.pack(side="left", padx=(0, 15) if i < 2 else 0)
            
            # Círculo con número
            circle = ctk.CTkFrame(step_frame, width=32, height=32, corner_radius=16, fg_color=color)
            circle.pack(side="left", padx=(0, 8))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=num, font=FONTS["body_bold"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
            
            ctk.CTkLabel(step_frame, text=label, font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
            
            if i < 2:
                ctk.CTkLabel(flow_inner, text="→", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=8)
    
    def _crear_seccion(self, parent, numero, titulo, descripcion, color=None):
        """Crea una sección/card con número de paso - estilo thumbnails.py."""
        color = color or COLORS["primary"]
        
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        
        # Header de la card
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 12))
        
        # Número en círculo con color vibrante
        if numero:
            circle = ctk.CTkFrame(header, width=42, height=42, corner_radius=21, fg_color=color)
            circle.pack(side="left", padx=(0, 16))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=str(numero), font=("Segoe UI", 18, "bold"), text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
        
        # Título y descripción - TEXTO BLANCO BRILLANTE
        text_frame = ctk.CTkFrame(header, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(text_frame, text=titulo, font=FONTS["subtitle"], text_color="#FFFFFF", anchor="w").pack(fill="x")
        if descripcion:
            ctk.CTkLabel(text_frame, text=descripcion, font=FONTS["body"], text_color=COLORS["text_secondary"], anchor="w").pack(fill="x", pady=(6, 0))
        
        return card
    
    def _crear_tip(self, parent, texto, tipo="info"):
        """Crea un tip/aviso visual MUY VISIBLE - estilo thumbnails.py."""
        colores = {
            "info": (COLORS["info_light"], COLORS["info_dim"]),
            "success": (COLORS["success_light"], COLORS["success_dim"]),
            "warning": (COLORS["warning_light"], COLORS["warning_dim"]),
            "error": (COLORS["error_light"], "#3b1515"),
        }
        fg, bg = colores.get(tipo, colores["info"])
        
        tip_frame = ctk.CTkFrame(parent, fg_color=bg, corner_radius=12, border_width=1, border_color=fg)
        ctk.CTkLabel(
            tip_frame,
            text=f"💡 {texto}",
            font=FONTS["body"],
            text_color=fg,
            wraplength=700
        ).pack(padx=20, pady=14, anchor="w")
        
        return tip_frame
    
    def _crear_tabs(self):
        """Crea las pestañas de motores TTS con estilo mejorado."""
        # Card contenedor
        card = self._crear_seccion(
            self.scroll, "1", 
            "Selecciona el motor de voz",
            "Elige entre la opción gratuita o las APIs premium",
            COLORS["purple"]
        )
        card.pack(fill="x", pady=(0, 16))
        
        tabs_inner = ctk.CTkFrame(card, fg_color="transparent")
        tabs_inner.pack(fill="x", padx=24, pady=(0, 20))
        
        # Botones de tabs
        tabs_row = ctk.CTkFrame(tabs_inner, fg_color="transparent")
        tabs_row.pack(fill="x")
        
        self.tab_buttons = {}
        self.current_tab = "edge"
        
        tabs_data = [
            ("edge", "🆓 Edge TTS", COLORS["success"], "GRATIS", "RECOMENDADO • 400+ voces • Microsoft"),
            # ("piper", "🎯 Piper TTS", COLORS["green"], "CPU/GRATIS", "ESPAÑOL • Sin GPU • NO DISPONIBLE"),
            ("kokoro", "🎵 Kokoro", COLORS["cyan"], "CPU", "Solo INGLES • Rapido • Sin GPU"),
            ("chatterbox", "🎭 Chatterbox", COLORS["pink"], "8GB GPU", "INGLES + Emociones [laugh] [sigh]"),
            ("fish", "🎯 Fish.audio", COLORS["info"], "~$0.015/min", "Multi-idioma • Clonacion de voz"),
            ("qwen3", "🤖 Qwen3 TTS", COLORS["orange"], "8GB GPU", "ESPAÑOL OK • 49 voces • Clonacion"),
            ("elevenlabs", "👑 ElevenLabs", COLORS["purple"], "PREMIUM", "MEJOR CALIDAD • Multi-idioma"),
        ]
        
        for tab_id, label, color, precio, desc in tabs_data:
            btn_frame = ctk.CTkFrame(tabs_row, fg_color="transparent")
            btn_frame.pack(side="left", padx=(0, 12), fill="x", expand=True)
            
            # Botón principal
            btn = ctk.CTkButton(
                btn_frame,
                text=label,
                font=FONTS["body_bold"],
                fg_color=color if tab_id == self.current_tab else COLORS["bg_card_alt"],
                hover_color=color,
                text_color=COLORS["text"],
                height=54,
                corner_radius=12,
                border_width=2 if tab_id == self.current_tab else 0,
                border_color=color,
                command=lambda t=tab_id: self._cambiar_tab(t)
            )
            btn.pack(fill="x")
            
            # Badge de precio
            precio_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
            precio_frame.pack(fill="x", pady=(6, 0))
            
            badge_color = COLORS["success_dim"] if "GRATIS" in precio else COLORS["bg_card_alt"]
            text_color = COLORS["success_light"] if "GRATIS" in precio else COLORS["text_muted"]
            
            ctk.CTkLabel(
                precio_frame,
                text=f"  {precio}  ",
                font=FONTS["tiny"],
                text_color=text_color,
                fg_color=badge_color,
                corner_radius=4
            ).pack(side="left")
            
            # Descripción
            ctk.CTkLabel(
                btn_frame,
                text=desc,
                font=FONTS["tiny"],
                text_color=COLORS["text_dim"]
            ).pack(pady=(4, 0))
            
            self.tab_buttons[tab_id] = {"button": btn, "color": color}
        
        # Contenedor de contenido de tabs
        self.tab_content = ctk.CTkFrame(tabs_inner, fg_color="transparent")
        self.tab_content.pack(fill="x", pady=(16, 0))
        
        # Mostrar tab inicial
        self._mostrar_tab_edge()
    
    def _cambiar_tab(self, tab_id):
        """Cambia entre tabs."""
        self.current_tab = tab_id
        
        # Actualizar botones
        for tid, data in self.tab_buttons.items():
            if tid == tab_id:
                data["button"].configure(fg_color=data["color"], border_width=2, border_color=data["color"])
            else:
                data["button"].configure(fg_color=COLORS["bg_card_alt"], border_width=0)
        
        # Limpiar contenido
        for widget in self.tab_content.winfo_children():
            widget.destroy()
        
        # Mostrar nuevo contenido
        if tab_id == "edge":
            self._mostrar_tab_edge()
        elif tab_id == "piper":
            self._mostrar_tab_piper()
        elif tab_id == "kokoro":
            self._mostrar_tab_kokoro()
        elif tab_id == "chatterbox":
            self._mostrar_tab_chatterbox()
        elif tab_id == "fish":
            self._mostrar_tab_fish()
        elif tab_id == "qwen3":
            self._mostrar_tab_qwen3()
        elif tab_id == "elevenlabs":
            self._mostrar_tab_elevenlabs()
        
        # Actualizar estimación de costo
        self._actualizar_contador()
    
    def _mostrar_tab_edge(self):
        """Contenido de la pestaña Edge TTS (gratis)."""
        # Estado - Siempre listo
        status_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["success_dim"], corner_radius=12, border_width=1, border_color=COLORS["success"])
        status_frame.pack(fill="x", pady=(0, 15))
        
        status_inner = ctk.CTkFrame(status_frame, fg_color="transparent")
        status_inner.pack(fill="x", padx=18, pady=15)
        
        ctk.CTkLabel(
            status_inner,
            text="✅ RECOMENDADO PARA ESPAÑOL",
            font=FONTS["body_bold"],
            text_color=COLORS["success_light"]
        ).pack(side="left")

        ctk.CTkLabel(
            status_inner,
            text="  GRATIS • MEJOR CALIDAD  ",
            font=FONTS["tiny"],
            text_color="#FFFFFF",
            fg_color=COLORS["success"],
            corner_radius=4
        ).pack(side="left", padx=10)

        # Info sobre Edge TTS
        info_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["border"])
        info_frame.pack(fill="x", pady=(0, 15))

        info_inner = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_inner.pack(fill="x", padx=18, pady=15)

        ctk.CTkLabel(
            info_inner,
            text="⭐ MEJOR OPCION PARA CONTENIDO EN ESPAÑOL",
            font=FONTS["body_bold"],
            text_color=COLORS["warning"]
        ).pack(anchor="w")

        info_text = """• Voces ESPAÑOLAS de alta calidad: Alvaro, Elvira, Jorge, Dalia...
• 22 paises hispanohablantes con acentos locales
• 400+ voces en 140+ idiomas
• 100% GRATIS sin limites de uso
• Requiere internet (API Microsoft)
• Uso comercial permitido"""
        
        ctk.CTkLabel(
            info_inner,
            text=info_text,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            justify="left"
        ).pack(anchor="w", pady=(8, 0))
        
        # Comparativa visual
        comparativa = ctk.CTkFrame(self.tab_content, fg_color="transparent")
        comparativa.pack(fill="x", pady=(0, 15))
        
        # Edge TTS vs otros - Verde (bueno)
        vs_frame = ctk.CTkFrame(comparativa, fg_color=COLORS["success_dim"], corner_radius=10, border_width=1, border_color=COLORS["success"])
        vs_frame.pack(fill="x")
        ctk.CTkLabel(
            vs_frame,
            text="✅ Edge TTS: GRATIS  vs  Kokoro: URLs rotas  vs  APIs de pago: $0.02-0.30/min",
            font=FONTS["small"],
            text_color=COLORS["success_light"]
        ).pack(padx=16, pady=12)
        
        # Selector de idioma y voz
        voice_frame = ctk.CTkFrame(self.tab_content, fg_color="transparent")
        voice_frame.pack(fill="x")
        
        # Idioma
        lang_frame = ctk.CTkFrame(voice_frame, fg_color="transparent")
        lang_frame.pack(side="left", fill="x", expand=True, padx=(0, 12))
        
        ctk.CTkLabel(
            lang_frame,
            text="Idioma",
            font=FONTS["body_bold"],
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(0, 6))
        
        self.combo_idioma_edge = ctk.CTkComboBox(
            lang_frame,
            values=list(EDGE_TTS_VOICES.keys()),
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["success"],
            border_width=2,
            button_color=COLORS["success"],
            button_hover_color=COLORS["success_light"],
            dropdown_fg_color=COLORS["bg_card"],
            height=48,
            corner_radius=10,
            command=self._actualizar_voces_edge
        )
        self.combo_idioma_edge.pack(fill="x")
        self.combo_idioma_edge.set("Espanol (Espana)")
        
        # Voz
        voz_frame = ctk.CTkFrame(voice_frame, fg_color="transparent")
        voz_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(
            voz_frame,
            text="Voz",
            font=FONTS["body_bold"],
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(0, 6))
        
        voces_iniciales = EDGE_TTS_VOICES["Espanol (Espana)"]
        self.combo_voz_edge = ctk.CTkComboBox(
            voz_frame,
            values=[f"{v[1]} - {v[2]}" for v in voces_iniciales],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["success"],
            border_width=2,
            button_color=COLORS["success"],
            button_hover_color=COLORS["success_light"],
            dropdown_fg_color=COLORS["bg_card"],
            height=48,
            corner_radius=10
        )
        self.combo_voz_edge.pack(fill="x")
        self.combo_voz_edge.set(f"{voces_iniciales[0][1]} - {voces_iniciales[0][2]}")
    
    def _actualizar_voces_edge(self, idioma):
        """Actualiza las voces disponibles según el idioma."""
        voces = EDGE_TTS_VOICES.get(idioma, EDGE_TTS_VOICES["Espanol (Espana)"])
        self.combo_voz_edge.configure(values=[f"{v[1]} - {v[2]}" for v in voces])
        if voces:
            self.combo_voz_edge.set(f"{voces[0][1]} - {voces[0][2]}")

    def _mostrar_tab_kokoro(self):
        """Contenido de la pestana Kokoro TTS (CPU, ligero)."""
        # Status
        status_frame = ctk.CTkFrame(
            self.tab_content,
            fg_color=COLORS["info_dim"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["cyan"]
        )
        status_frame.pack(fill="x", pady=(0, 15))

        status_inner = ctk.CTkFrame(status_frame, fg_color="transparent")
        status_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(
            status_inner,
            text="🎵 Kokoro TTS - OPTIMIZADO PARA INGLES",
            font=FONTS["body_bold"],
            text_color=COLORS["cyan"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            status_inner,
            text="⚠️ Español experimental • Funciona en CPU • Apache 2.0",
            font=FONTS["small"],
            text_color=COLORS["warning"]
        ).pack(anchor="w", pady=(4, 0))

        # Info
        info_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        info_frame.pack(fill="x", pady=(0, 15))
        info_inner = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(
            info_inner,
            text="ℹ️ Cuando usar Kokoro",
            font=FONTS["body_bold"],
            text_color=COLORS["text"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            info_inner,
            text="USAR PARA:\n• Contenido en INGLES (voces americanas/britanicas)\n• Ordenadores SIN GPU potente\n• Generacion rapida en CPU\n\nNO USAR PARA:\n• Contenido en ESPAÑOL (usar Edge TTS o Qwen3)\n• Voces emocionales (usar Chatterbox)",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            justify="left"
        ).pack(anchor="w", pady=(8, 0))

        # Selector de idioma
        lang_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        lang_frame.pack(fill="x", pady=(0, 10))
        lang_inner = ctk.CTkFrame(lang_frame, fg_color="transparent")
        lang_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(lang_inner, text="🌍 Idioma:", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        idiomas_kokoro = list(KOKORO_LANGUAGES.values())
        self.combo_idioma_kokoro = ctk.CTkComboBox(
            lang_inner,
            values=idiomas_kokoro,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["cyan"],
            border_width=2,
            button_color=COLORS["cyan"],
            dropdown_fg_color=COLORS["bg_card"],
            height=44,
            corner_radius=10,
            command=self._actualizar_voces_kokoro
        )
        self.combo_idioma_kokoro.pack(fill="x", pady=(8, 0))
        self.combo_idioma_kokoro.set("Espanol")

        # Selector de voz
        voz_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        voz_frame.pack(fill="x", pady=(0, 10))
        voz_inner = ctk.CTkFrame(voz_frame, fg_color="transparent")
        voz_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(voz_inner, text="🎤 Voz:", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        # Filtrar voces espanol
        voces_es = [v for v in KOKORO_VOICES if v[0].startswith("e")]
        self.combo_voz_kokoro = ctk.CTkComboBox(
            voz_inner,
            values=[f"{v[1]} - {v[2]}" for v in voces_es] if voces_es else ["Dora - Femenina"],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["cyan"],
            border_width=2,
            button_color=COLORS["cyan"],
            dropdown_fg_color=COLORS["bg_card"],
            height=44,
            corner_radius=10
        )
        self.combo_voz_kokoro.pack(fill="x", pady=(8, 0))
        if voces_es:
            self.combo_voz_kokoro.set(f"{voces_es[0][1]} - {voces_es[0][2]}")

        # Velocidad
        speed_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        speed_frame.pack(fill="x")
        speed_inner = ctk.CTkFrame(speed_frame, fg_color="transparent")
        speed_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(speed_inner, text="⚡ Velocidad:", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        self.slider_speed_kokoro = ctk.CTkSlider(
            speed_inner,
            from_=0.5,
            to=2.0,
            number_of_steps=30,
            fg_color=COLORS["bg_input"],
            progress_color=COLORS["cyan"],
            button_color=COLORS["cyan"],
            button_hover_color=COLORS["info_light"]
        )
        self.slider_speed_kokoro.pack(fill="x", pady=(8, 0))
        self.slider_speed_kokoro.set(1.0)

        self.lbl_speed_kokoro = ctk.CTkLabel(speed_inner, text="1.0x", font=FONTS["small"], text_color=COLORS["text_muted"])
        self.lbl_speed_kokoro.pack(anchor="e")
        self.slider_speed_kokoro.configure(command=lambda v: self.lbl_speed_kokoro.configure(text=f"{v:.1f}x"))

    def _actualizar_voces_kokoro(self, idioma):
        """Actualiza las voces de Kokoro segun el idioma."""
        # Mapear idioma a prefijo de voz
        prefijos = {
            "Ingles (US)": "a",
            "Ingles (UK)": "b",
            "Espanol": "e",
            "Japones": "j",
            "Chino": "z",
            "Coreano": "k",
            "Frances": "f",
            "Italiano": "i",
            "Portugues (BR)": "p",
            "Hindi": "h",
        }
        prefijo = prefijos.get(idioma, "a")
        voces = [v for v in KOKORO_VOICES if v[0].startswith(prefijo)]
        if not voces:
            voces = KOKORO_VOICES[:5]  # Fallback
        self.combo_voz_kokoro.configure(values=[f"{v[1]} - {v[2]}" for v in voces])
        self.combo_voz_kokoro.set(f"{voces[0][1]} - {voces[0][2]}")

    def _mostrar_tab_chatterbox(self):
        """Contenido de la pestana Chatterbox TTS (alta calidad con emociones)."""
        # Status
        status_frame = ctk.CTkFrame(
            self.tab_content,
            fg_color=COLORS["pink_dim"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["pink"]
        )
        status_frame.pack(fill="x", pady=(0, 15))

        status_inner = ctk.CTkFrame(status_frame, fg_color="transparent")
        status_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(
            status_inner,
            text="🎭 Chatterbox TTS - Emociones y efectos",
            font=FONTS["body_bold"],
            text_color=COLORS["pink"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            status_inner,
            text="✅ MIT License • 8GB VRAM • Tags emocionales [laugh] [sigh]",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(4, 0))

        # Info
        info_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        info_frame.pack(fill="x", pady=(0, 15))
        info_inner = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(
            info_inner,
            text="ℹ️ Cuando usar Chatterbox",
            font=FONTS["body_bold"],
            text_color=COLORS["text"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            info_inner,
            text="USAR PARA:\n• Contenido en INGLES con EMOCIONES\n• Efectos: [laugh] risa, [sigh] suspiro, [cough] tos\n• Clonacion de voz desde audio\n\nNO USAR PARA:\n• Español (usar Edge TTS o Qwen3)\n• Sin GPU 8GB+ (usar Edge TTS)",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            justify="left"
        ).pack(anchor="w", pady=(8, 0))

        # Voz
        voz_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        voz_frame.pack(fill="x", pady=(0, 10))
        voz_inner = ctk.CTkFrame(voz_frame, fg_color="transparent")
        voz_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(voz_inner, text="🎤 Voz:", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        self.combo_voz_chatterbox = ctk.CTkComboBox(
            voz_inner,
            values=[f"{v[1]} - {v[2]}" for v in CHATTERBOX_VOICES],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["pink"],
            border_width=2,
            button_color=COLORS["pink"],
            dropdown_fg_color=COLORS["bg_card"],
            height=44,
            corner_radius=10,
            command=self._on_chatterbox_voz_change
        )
        self.combo_voz_chatterbox.pack(fill="x", pady=(8, 0))
        self.combo_voz_chatterbox.set(f"{CHATTERBOX_VOICES[0][1]} - {CHATTERBOX_VOICES[0][2]}")

        # Frame para audio de referencia (clonacion)
        self.frame_ref_chatterbox = ctk.CTkFrame(voz_inner, fg_color="transparent")
        self.frame_ref_chatterbox.pack(fill="x", pady=(10, 0))
        self.frame_ref_chatterbox.pack_forget()  # Oculto por defecto

        ctk.CTkLabel(
            self.frame_ref_chatterbox,
            text="Audio de referencia (5-15 seg, voz clara):",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        ).pack(anchor="w")

        ref_btn_frame = ctk.CTkFrame(self.frame_ref_chatterbox, fg_color="transparent")
        ref_btn_frame.pack(fill="x", pady=(5, 0))

        self.btn_ref_chatterbox = ctk.CTkButton(
            ref_btn_frame,
            text="📁 Seleccionar audio",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["pink_dim"],
            height=36,
            corner_radius=8,
            command=self._seleccionar_ref_chatterbox
        )
        self.btn_ref_chatterbox.pack(side="left")

        self.lbl_ref_chatterbox = ctk.CTkLabel(
            ref_btn_frame,
            text="Sin archivo",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        )
        self.lbl_ref_chatterbox.pack(side="left", padx=(10, 0))

        self._chatterbox_ref_path = None

        # Emocion
        emo_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        emo_frame.pack(fill="x", pady=(0, 10))
        emo_inner = ctk.CTkFrame(emo_frame, fg_color="transparent")
        emo_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(emo_inner, text="🎭 Emocion:", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        self.combo_emocion_chatterbox = ctk.CTkComboBox(
            emo_inner,
            values=[f"{e[1]} - {e[2]}" for e in CHATTERBOX_EMOTIONS],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["pink"],
            border_width=2,
            button_color=COLORS["pink"],
            dropdown_fg_color=COLORS["bg_card"],
            height=44,
            corner_radius=10
        )
        self.combo_emocion_chatterbox.pack(fill="x", pady=(8, 0))
        self.combo_emocion_chatterbox.set(f"{CHATTERBOX_EMOTIONS[0][1]} - {CHATTERBOX_EMOTIONS[0][2]}")

        # Tags de efectos
        tags_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        tags_frame.pack(fill="x", pady=(0, 10))
        tags_inner = ctk.CTkFrame(tags_frame, fg_color="transparent")
        tags_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(tags_inner, text="🏷️ Tags de efectos (incluir en el texto):", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        tags_text = "  ".join([f"{tag} = {desc}" for tag, desc in CHATTERBOX_TAGS.items()])
        ctk.CTkLabel(
            tags_inner,
            text=tags_text,
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            wraplength=400
        ).pack(anchor="w", pady=(8, 0))

        # Exageracion emocional
        exag_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        exag_frame.pack(fill="x")
        exag_inner = ctk.CTkFrame(exag_frame, fg_color="transparent")
        exag_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(exag_inner, text="😤 Exageracion emocional:", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        self.slider_exag_chatterbox = ctk.CTkSlider(
            exag_inner,
            from_=0.0,
            to=1.0,
            number_of_steps=20,
            fg_color=COLORS["bg_input"],
            progress_color=COLORS["pink"],
            button_color=COLORS["pink"],
            button_hover_color=COLORS["pink_light"]
        )
        self.slider_exag_chatterbox.pack(fill="x", pady=(8, 0))
        self.slider_exag_chatterbox.set(0.5)

        self.lbl_exag_chatterbox = ctk.CTkLabel(exag_inner, text="0.5 (medio)", font=FONTS["small"], text_color=COLORS["text_muted"])
        self.lbl_exag_chatterbox.pack(anchor="e")
        self.slider_exag_chatterbox.configure(command=lambda v: self.lbl_exag_chatterbox.configure(text=f"{v:.1f} ({'bajo' if v < 0.3 else 'medio' if v < 0.7 else 'alto'})"))

    def _on_chatterbox_voz_change(self, seleccion):
        """Muestra/oculta opciones de clonacion segun la voz seleccionada."""
        if not hasattr(self, 'frame_ref_chatterbox'):
            return
        if "Personalizada" in seleccion:
            self.frame_ref_chatterbox.pack(fill="x", pady=(10, 0))
        else:
            self.frame_ref_chatterbox.pack_forget()
            self._chatterbox_ref_path = None
            if hasattr(self, 'lbl_ref_chatterbox'):
                self.lbl_ref_chatterbox.configure(text="Sin archivo")

    def _seleccionar_ref_chatterbox(self):
        """Selecciona audio de referencia para clonacion."""
        archivo = filedialog.askopenfilename(
            title="Seleccionar audio de referencia",
            filetypes=[
                ("Audio", "*.wav *.mp3 *.flac *.ogg *.m4a"),
                ("WAV", "*.wav"),
                ("MP3", "*.mp3"),
                ("Todos", "*.*")
            ]
        )
        if archivo:
            self._chatterbox_ref_path = archivo
            nombre = Path(archivo).name
            if len(nombre) > 30:
                nombre = nombre[:27] + "..."
            self.lbl_ref_chatterbox.configure(text=nombre, text_color=COLORS["success"])

    def _mostrar_tab_fish(self):
        """Contenido de la pestaña Fish.audio."""
        # Estado de API key
        fish_key = config.get_api_key("fish_audio") if not STANDALONE else ""
        tiene_key = bool(fish_key)
        
        status_frame = ctk.CTkFrame(
            self.tab_content,
            fg_color=COLORS["success_dim"] if tiene_key else COLORS["warning_dim"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["success"] if tiene_key else COLORS["warning"]
        )
        status_frame.pack(fill="x", pady=(0, 15))
        
        status_inner = ctk.CTkFrame(status_frame, fg_color="transparent")
        status_inner.pack(fill="x", padx=18, pady=15)
        
        if tiene_key:
            ctk.CTkLabel(
                status_inner,
                text="✅ API Key configurada",
                font=FONTS["body_bold"],
                text_color=COLORS["success_light"]
            ).pack(side="left")
            
            ctk.CTkLabel(
                status_inner,
                text=f"  {fish_key[:8]}...{fish_key[-4:]}  ",
                font=FONTS["mono"],
                text_color=COLORS["text_muted"]
            ).pack(side="left", padx=10)
        else:
            ctk.CTkLabel(
                status_inner,
                text="⚠️ API Key no configurada",
                font=FONTS["body_bold"],
                text_color=COLORS["warning_light"]
            ).pack(side="left")
            
            ctk.CTkLabel(
                status_inner,
                text="Configúrala en Ajustes → APIs Multimedia",
                font=FONTS["small"],
                text_color=COLORS["text_muted"]
            ).pack(side="left", padx=15)
        
        # Info sobre Fish.audio
        info_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["border"])
        info_frame.pack(fill="x", pady=(0, 15))
        
        info_inner = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_inner.pack(fill="x", padx=18, pady=15)
        
        header_row = ctk.CTkFrame(info_inner, fg_color="transparent")
        header_row.pack(fill="x")
        
        ctk.CTkLabel(
            header_row,
            text="🎯 Sobre Fish.audio",
            font=FONTS["body_bold"],
            text_color=COLORS["info_light"]
        ).pack(side="left")
        
        ctk.CTkLabel(
            header_row,
            text="  #1 TTS ARENA  ",
            font=FONTS["tiny"],
            text_color="#FFFFFF",
            fg_color=COLORS["info"],
            corner_radius=4
        ).pack(side="left", padx=10)
        
        info_text = """• Ranked #1 en TTS Arena - mejor calidad/precio del mercado
• Soporta clonación de voz con solo unos segundos de audio
• Marcadores de emoción: (happy), (sad), (angry), (excited)
• 13+ idiomas incluyendo español, inglés, alemán, japonés
• Precio: ~$0.015/minuto (mejor que Minimax, más barato que ElevenLabs)
• Tier gratuito disponible para probar"""
        
        ctk.CTkLabel(
            info_inner,
            text=info_text,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            justify="left"
        ).pack(anchor="w", pady=(8, 0))
        
        # Botón obtener API key
        ctk.CTkButton(
            info_inner,
            text="🔑 Obtener API Key gratis →",
            font=FONTS["small"],
            fg_color=COLORS["info"],
            hover_color=COLORS["info_light"],
            height=38,
            corner_radius=8,
            command=lambda: self._abrir_url("https://fish.audio")
        ).pack(anchor="w", pady=(12, 0))
        
        # Fila: Modelo + Voz predefinida
        model_voice_row = ctk.CTkFrame(self.tab_content, fg_color="transparent")
        model_voice_row.pack(fill="x", pady=(0, 10))

        # Modelo
        model_frame = ctk.CTkFrame(model_voice_row, fg_color="transparent")
        model_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))

        ctk.CTkLabel(
            model_frame,
            text="Modelo",
            font=FONTS["body_bold"],
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(0, 6))

        self.combo_modelo_fish = ctk.CTkComboBox(
            model_frame,
            values=[f"{m[1]}" for m in FISH_AUDIO_MODELS],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["info"],
            border_width=2,
            button_color=COLORS["info"],
            button_hover_color=COLORS["info_light"],
            dropdown_fg_color=COLORS["bg_card"],
            height=48,
            corner_radius=10
        )
        self.combo_modelo_fish.pack(fill="x")
        self.combo_modelo_fish.set("Speech 1.6 (Nuevo)")

        # Voz predefinida
        voice_frame = ctk.CTkFrame(model_voice_row, fg_color="transparent")
        voice_frame.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            voice_frame,
            text="Voz predefinida",
            font=FONTS["body_bold"],
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(0, 6))

        self.combo_voz_fish = ctk.CTkComboBox(
            voice_frame,
            values=[f"{v[1]} - {v[2]}" for v in FISH_AUDIO_VOICES],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["info"],
            border_width=2,
            button_color=COLORS["info"],
            button_hover_color=COLORS["info_light"],
            dropdown_fg_color=COLORS["bg_card"],
            height=48,
            corner_radius=10
        )
        self.combo_voz_fish.pack(fill="x")
        self.combo_voz_fish.set("Sin voz (clonar) - Usa tu propio audio de referencia")

        # Opciones adicionales de Fish Audio
        fish_options_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["border"])
        fish_options_frame.pack(fill="x", pady=(10, 0))

        fish_options_inner = ctk.CTkFrame(fish_options_frame, fg_color="transparent")
        fish_options_inner.pack(fill="x", padx=18, pady=15)

        ctk.CTkLabel(fish_options_inner, text="Opciones avanzadas", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w", pady=(0, 10))

        # Fila 1: Speed y Volume
        row1 = ctk.CTkFrame(fish_options_inner, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 10))

        # Speed (0.5 - 2.0)
        speed_f = ctk.CTkFrame(row1, fg_color="transparent")
        speed_f.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(speed_f, text="Velocidad", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        self.combo_fish_speed = ctk.CTkComboBox(
            speed_f,
            values=["0.5x (Lento)", "0.75x", "1.0x (Normal)", "1.25x", "1.5x", "2.0x (Rapido)"],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["info"],
            dropdown_fg_color=COLORS["bg_card"],
            height=40,
            width=140,
            corner_radius=8
        )
        self.combo_fish_speed.pack(pady=(4, 0))
        self.combo_fish_speed.set("1.0x (Normal)")

        # Volume (-20 a +20)
        vol_f = ctk.CTkFrame(row1, fg_color="transparent")
        vol_f.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(vol_f, text="Volumen", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        self.combo_fish_volume = ctk.CTkComboBox(
            vol_f,
            values=["-20 (Bajo)", "-10", "0 (Normal)", "+10", "+20 (Alto)"],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["info"],
            dropdown_fg_color=COLORS["bg_card"],
            height=40,
            width=130,
            corner_radius=8
        )
        self.combo_fish_volume.pack(pady=(4, 0))
        self.combo_fish_volume.set("0 (Normal)")

        # Latency
        lat_f = ctk.CTkFrame(row1, fg_color="transparent")
        lat_f.pack(side="left")
        ctk.CTkLabel(lat_f, text="Latencia", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        self.combo_fish_latency = ctk.CTkComboBox(
            lat_f,
            values=["normal", "balanced (rapido)"],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["info"],
            dropdown_fg_color=COLORS["bg_card"],
            height=40,
            width=150,
            corner_radius=8
        )
        self.combo_fish_latency.pack(pady=(4, 0))
        self.combo_fish_latency.set("normal")

        # Fila 2: Emotion y Format
        row2 = ctk.CTkFrame(fish_options_inner, fg_color="transparent")
        row2.pack(fill="x")

        # Emotion (solo V3)
        emo_f = ctk.CTkFrame(row2, fg_color="transparent")
        emo_f.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(emo_f, text="Emocion (V3)", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        self.combo_fish_emotion = ctk.CTkComboBox(
            emo_f,
            values=[f"{e[1]}" for e in FISH_AUDIO_EMOTIONS],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["info"],
            dropdown_fg_color=COLORS["bg_card"],
            height=40,
            width=140,
            corner_radius=8
        )
        self.combo_fish_emotion.pack(pady=(4, 0))
        self.combo_fish_emotion.set("Auto (Detectar)")

        # Format
        fmt_f = ctk.CTkFrame(row2, fg_color="transparent")
        fmt_f.pack(side="left")
        ctk.CTkLabel(fmt_f, text="Formato", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        self.combo_fish_format = ctk.CTkComboBox(
            fmt_f,
            values=["mp3", "wav", "pcm"],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["info"],
            dropdown_fg_color=COLORS["bg_card"],
            height=40,
            width=100,
            corner_radius=8
        )
        self.combo_fish_format.pack(pady=(4, 0))
        self.combo_fish_format.set("mp3")

        # Voz clonada (opcional)
        clone_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["purple"])
        clone_frame.pack(fill="x", pady=(10, 0))
        
        clone_inner = ctk.CTkFrame(clone_frame, fg_color="transparent")
        clone_inner.pack(fill="x", padx=18, pady=15)
        
        clone_header = ctk.CTkFrame(clone_inner, fg_color="transparent")
        clone_header.pack(fill="x")
        
        ctk.CTkLabel(
            clone_header,
            text="🎭 Clonación de voz (opcional)",
            font=FONTS["body_bold"],
            text_color="#FFFFFF"
        ).pack(side="left")
        
        ctk.CTkLabel(
            clone_header,
            text="  PRO  ",
            font=FONTS["tiny"],
            text_color="#FFFFFF",
            fg_color=COLORS["purple"],
            corner_radius=4
        ).pack(side="left", padx=10)
        
        ctk.CTkLabel(
            clone_inner,
            text="Sube un archivo de audio (10-30 segundos, voz clara) para clonar esa voz",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(6, 12))
        
        clone_btn_row = ctk.CTkFrame(clone_inner, fg_color="transparent")
        clone_btn_row.pack(fill="x")
        
        ctk.CTkButton(
            clone_btn_row,
            text="📁 Seleccionar archivo de voz",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["border_light"],
            height=42,
            corner_radius=10,
            command=self._seleccionar_voz_clonar
        ).pack(side="left")
        
        self.lbl_voz_clonada_fish = ctk.CTkLabel(
            clone_btn_row,
            text="Ningún archivo seleccionado",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        )
        self.lbl_voz_clonada_fish.pack(side="left", padx=15)
        
        self.btn_limpiar_voz = ctk.CTkButton(
            clone_btn_row,
            text="✕",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["error"],
            width=42,
            height=42,
            corner_radius=10,
            command=self._limpiar_voz_clonar
        )

    def _mostrar_tab_qwen3(self):
        """Contenido de la pestana Qwen3-TTS (local) - UI mejorada."""
        import sys

        # === VERIFICAR SI ONNXRUNTIME ESTA INSTALADO ===
        onnxruntime_ok = False
        try:
            import onnxruntime
            onnxruntime_ok = True
        except ImportError:
            pass

        if not onnxruntime_ok:
            # onnxruntime no instalado - mostrar instrucciones
            error_frame = ctk.CTkFrame(self.tab_content, fg_color="#3b1515", corner_radius=12, border_width=2, border_color=COLORS["error"])
            error_frame.pack(fill="x", pady=(0, 12))

            error_inner = ctk.CTkFrame(error_frame, fg_color="transparent")
            error_inner.pack(fill="x", padx=18, pady=15)

            py_version = sys.version_info
            ctk.CTkLabel(
                error_inner,
                text="❌ Falta 'onnxruntime' para Qwen3-TTS",
                font=FONTS["body_bold"],
                text_color=COLORS["error_light"]
            ).pack(anchor="w")

            # Instrucciones segun version de Python
            if py_version.major == 3 and py_version.minor >= 14:
                install_cmd = "pip install --pre --index-url https://aiinfra.pkgs.visualstudio.com/PublicPackages/_packaging/ORT-Nightly/pypi/simple/ onnxruntime --no-deps"
                info_text = "Para Python 3.14+ usa el nightly build:"
            else:
                install_cmd = "pip install onnxruntime"
                info_text = "Instala onnxruntime:"

            ctk.CTkLabel(
                error_inner,
                text=info_text,
                font=FONTS["small"],
                text_color=COLORS["text_secondary"],
                justify="left"
            ).pack(anchor="w", pady=(8, 0))

            # Comando a copiar
            cmd_frame = ctk.CTkFrame(error_inner, fg_color=COLORS["bg_input"], corner_radius=6)
            cmd_frame.pack(fill="x", pady=(8, 8))

            ctk.CTkLabel(
                cmd_frame,
                text=install_cmd,
                font=("Consolas", 9),
                text_color=COLORS["cyan"],
                wraplength=450
            ).pack(side="left", padx=10, pady=8, fill="x", expand=True)

            def copiar_e_instalar():
                try:
                    toplevel = self.root.winfo_toplevel()
                    toplevel.clipboard_clear()
                    toplevel.clipboard_append(install_cmd)
                    toplevel.update()
                    messagebox.showinfo("Copiado", "Comando copiado. Pegalo en CMD y ejecuta.")
                except Exception as e:
                    logger.error(f"Error copiando: {e}")

            ctk.CTkButton(
                cmd_frame,
                text="Copiar",
                font=FONTS["small"],
                fg_color=COLORS["info"],
                hover_color=COLORS["info_light"],
                width=70,
                height=28,
                corner_radius=6,
                command=copiar_e_instalar
            ).pack(side="right", padx=8, pady=6)

            ctk.CTkButton(
                error_inner,
                text="Usar Edge TTS (Gratis)",
                font=FONTS["body_bold"],
                fg_color=COLORS["success"],
                hover_color=COLORS["success_light"],
                height=40,
                corner_radius=10,
                command=lambda: self._cambiar_tab("edge")
            ).pack(anchor="w", pady=(12, 0))

            return  # No mostrar mas opciones de Qwen3

        # Estado del modelo
        qwen3_loaded = getattr(self, '_qwen3_model_loaded', False)
        has_cuda = self._check_cuda_available()

        # Status frame
        if qwen3_loaded:
            status_color = COLORS["success_dim"]
            border_color = COLORS["success"]
            status_text = "✅ Modelo Qwen3-TTS cargado"
            status_badge = "LISTO"
        elif has_cuda:
            status_color = COLORS["info_dim"]
            border_color = COLORS["info"]
            status_text = "🎮 GPU detectada - Listo para usar"
            status_badge = "GPU OK"
        else:
            status_color = COLORS["warning_dim"]
            border_color = COLORS["warning"]
            status_text = "⚠️ Sin GPU - Usara CPU (lento)"
            status_badge = "CPU"

        status_frame = ctk.CTkFrame(self.tab_content, fg_color=status_color, corner_radius=12, border_width=1, border_color=border_color)
        status_frame.pack(fill="x", pady=(0, 12))

        status_inner = ctk.CTkFrame(status_frame, fg_color="transparent")
        status_inner.pack(fill="x", padx=18, pady=12)

        ctk.CTkLabel(status_inner, text=status_text, font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")

        badge_color = COLORS["success"] if qwen3_loaded else (COLORS["info"] if has_cuda else COLORS["warning"])
        ctk.CTkLabel(status_inner, text=f"  {status_badge}  ", font=FONTS["tiny"], text_color="#FFFFFF", fg_color=badge_color, corner_radius=4).pack(side="left", padx=10)

        if qwen3_loaded:
            ctk.CTkButton(status_inner, text="🗑️ Liberar memoria", font=FONTS["small"], fg_color=COLORS["error"], hover_color=COLORS["error_light"], height=32, corner_radius=8, command=self._qwen3_unload_model).pack(side="right")

        # === AVISO DE CUDA SI NO ESTA DISPONIBLE ===
        if not has_cuda:
            cuda_help = ctk.CTkFrame(self.tab_content, fg_color="#1a1a2e", corner_radius=10, border_width=1, border_color=COLORS["warning"])
            cuda_help.pack(fill="x", pady=(0, 12))

            cuda_inner = ctk.CTkFrame(cuda_help, fg_color="transparent")
            cuda_inner.pack(fill="x", padx=15, pady=12)

            ctk.CTkLabel(
                cuda_inner,
                text="⚡ ¿Quieres generacion 10x mas rapida?",
                font=FONTS["body_bold"],
                text_color=COLORS["warning"]
            ).pack(anchor="w")

            ctk.CTkLabel(
                cuda_inner,
                text="Tienes GPU NVIDIA pero PyTorch esta en modo CPU.\nInstala la version CUDA para usar tu GPU:",
                font=FONTS["small"],
                text_color=COLORS["text_secondary"],
                justify="left"
            ).pack(anchor="w", pady=(4, 8))

            # Comando a copiar
            cmd_frame = ctk.CTkFrame(cuda_inner, fg_color=COLORS["bg_input"], corner_radius=6)
            cmd_frame.pack(fill="x", pady=(0, 8))

            cuda_cmd = "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121"
            cmd_label = ctk.CTkLabel(
                cmd_frame,
                text=cuda_cmd,
                font=("Consolas", 10),
                text_color=COLORS["cyan"],
                wraplength=450
            )
            cmd_label.pack(side="left", padx=10, pady=8, fill="x", expand=True)

            def copiar_cmd_cuda():
                try:
                    # Obtener ventana raiz correcta
                    toplevel = self.frame_principal.winfo_toplevel()
                    toplevel.clipboard_clear()
                    toplevel.clipboard_append(cuda_cmd)
                    toplevel.update()  # Necesario para que el clipboard persista
                    messagebox.showinfo("Copiado", "Comando copiado al portapapeles.\n\n1. Cierra STUDIA\n2. Abre CMD como administrador\n3. Pega el comando y ejecuta\n4. Reinicia STUDIA")
                except Exception as e:
                    # Fallback: copiar usando pyperclip si esta disponible
                    try:
                        import pyperclip
                        pyperclip.copy(cuda_cmd)
                        messagebox.showinfo("Copiado", "Comando copiado al portapapeles.")
                    except:
                        messagebox.showerror("Error", f"No se pudo copiar. Copia manualmente:\n\n{cuda_cmd}")

            def instalar_cuda_auto():
                """Instala PyTorch CUDA automaticamente."""
                import subprocess
                import sys
                respuesta = messagebox.askyesno(
                    "Instalar PyTorch CUDA",
                    "Esto instalara PyTorch con soporte CUDA.\n\n"
                    "El proceso puede tardar 5-10 minutos.\n"
                    "STUDIA puede parecer congelado durante la instalacion.\n\n"
                    "¿Continuar?"
                )
                if respuesta:
                    try:
                        # Desinstalar torch CPU primero
                        subprocess.run([sys.executable, "-m", "pip", "uninstall", "torch", "torchvision", "torchaudio", "-y"],
                                      capture_output=True, timeout=120)

                        # Instalar torch CUDA
                        result = subprocess.run(
                            [sys.executable, "-m", "pip", "install", "torch", "torchvision", "torchaudio",
                             "--index-url", "https://download.pytorch.org/whl/cu121"],
                            capture_output=True, text=True, timeout=600
                        )

                        if result.returncode == 0:
                            messagebox.showinfo("Exito", "PyTorch CUDA instalado.\n\nReinicia STUDIA para aplicar los cambios.")
                        else:
                            messagebox.showerror("Error", f"Error instalando:\n{result.stderr[:500]}")
                    except subprocess.TimeoutExpired:
                        messagebox.showerror("Timeout", "La instalacion tardo demasiado.\nIntenta manualmente en CMD.")
                    except Exception as e:
                        messagebox.showerror("Error", f"Error: {str(e)}")

            btn_row = ctk.CTkFrame(cmd_frame, fg_color="transparent")
            btn_row.pack(side="right", padx=4, pady=4)

            ctk.CTkButton(
                btn_row,
                text="📋 Copiar",
                font=FONTS["tiny"],
                fg_color=COLORS["warning"],
                hover_color=COLORS["orange"],
                width=70,
                height=28,
                corner_radius=6,
                command=copiar_cmd_cuda
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                btn_row,
                text="⚡ Instalar Auto",
                font=FONTS["tiny"],
                fg_color=COLORS["success"],
                hover_color=COLORS["success_light"],
                width=90,
                height=28,
                corner_radius=6,
                command=instalar_cuda_auto
            ).pack(side="left", padx=2)

            ctk.CTkLabel(
                cuda_inner,
                text="Requisitos: GPU NVIDIA con 4GB+ VRAM, drivers actualizados",
                font=FONTS["tiny"],
                text_color=COLORS["text_muted"]
            ).pack(anchor="w")

        # === FILA 1: Modelo + Idioma ===
        row1 = ctk.CTkFrame(self.tab_content, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 10))

        # Modelo
        model_frame = ctk.CTkFrame(row1, fg_color="transparent")
        model_frame.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkLabel(model_frame, text="Modelo", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w", pady=(0, 4))
        self.combo_modelo_qwen3 = ctk.CTkComboBox(model_frame, values=[m[1] for m in QWEN3_MODELS], font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["orange"], border_width=2, button_color=COLORS["orange"], button_hover_color=COLORS["warning_light"], dropdown_fg_color=COLORS["bg_card"], height=44, corner_radius=10)
        self.combo_modelo_qwen3.pack(fill="x")
        self.combo_modelo_qwen3.set("0.6B (Rapido)")

        # Idioma
        lang_frame = ctk.CTkFrame(row1, fg_color="transparent")
        lang_frame.pack(side="left", fill="x", expand=True, padx=(8, 0))
        ctk.CTkLabel(lang_frame, text="Idioma", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w", pady=(0, 4))
        self.combo_idioma_qwen3 = ctk.CTkComboBox(lang_frame, values=[f"{l[1]}" for l in QWEN3_LANGUAGES], font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["orange"], border_width=2, button_color=COLORS["orange"], button_hover_color=COLORS["warning_light"], dropdown_fg_color=COLORS["bg_card"], height=44, corner_radius=10)
        self.combo_idioma_qwen3.pack(fill="x")
        self.combo_idioma_qwen3.set("Espanol")

        # === MODO DE VOZ (Tabs) ===
        mode_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["border"])
        mode_frame.pack(fill="x", pady=(5, 10))

        mode_inner = ctk.CTkFrame(mode_frame, fg_color="transparent")
        mode_inner.pack(fill="x", padx=15, pady=12)

        ctk.CTkLabel(mode_inner, text="Modo de voz", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w", pady=(0, 8))

        # Botones de modo
        mode_btns = ctk.CTkFrame(mode_inner, fg_color="transparent")
        mode_btns.pack(fill="x", pady=(0, 10))

        self.qwen3_mode_buttons = {}
        self.qwen3_current_mode = "predefined"

        for mode_id, mode_label, mode_desc in QWEN3_MODES:
            btn = ctk.CTkButton(
                mode_btns,
                text=mode_label,
                font=FONTS["small"],
                fg_color=COLORS["orange"] if mode_id == "predefined" else COLORS["bg_hover"],
                hover_color=COLORS["orange"],
                text_color=COLORS["text"],
                height=38,
                corner_radius=8,
                command=lambda m=mode_id: self._qwen3_cambiar_modo(m)
            )
            btn.pack(side="left", padx=(0, 8), fill="x", expand=True)
            self.qwen3_mode_buttons[mode_id] = btn

        # === CONTENEDOR DE OPCIONES POR MODO ===
        self.qwen3_mode_content = ctk.CTkFrame(mode_inner, fg_color="transparent")
        self.qwen3_mode_content.pack(fill="x")

        # Inicializar contenido del modo
        self._qwen3_mostrar_modo_predefined()

        # === INSTRUCCIONES (opcional) ===
        instruct_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["border"])
        instruct_frame.pack(fill="x", pady=(10, 0))

        instruct_inner = ctk.CTkFrame(instruct_frame, fg_color="transparent")
        instruct_inner.pack(fill="x", padx=15, pady=12)

        instruct_header = ctk.CTkFrame(instruct_inner, fg_color="transparent")
        instruct_header.pack(fill="x")
        ctk.CTkLabel(instruct_header, text="Instrucciones de estilo (opcional)", font=FONTS["body_bold"], text_color="#FFFFFF").pack(side="left")
        ctk.CTkLabel(instruct_header, text="  MEJORA LA VOZ  ", font=FONTS["tiny"], text_color="#FFFFFF", fg_color=COLORS["info"], corner_radius=4).pack(side="left", padx=8)

        self.entry_qwen3_instruct = ctk.CTkEntry(
            instruct_inner,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["info"],
            border_width=2,
            height=42,
            placeholder_text="Escribe como quieres que suene la voz..."
        )
        self.entry_qwen3_instruct.pack(fill="x", pady=(8, 0))

        # Ejemplos clickeables
        ejemplos_frame = ctk.CTkFrame(instruct_inner, fg_color="transparent")
        ejemplos_frame.pack(fill="x", pady=(8, 0))
        ctk.CTkLabel(ejemplos_frame, text="Ejemplos (clic para usar):", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(side="left")

        ejemplos_estilo = [
            "habla con emocion",
            "tono serio y profesional",
            "voz suave y calmada",
            "rapido y energico",
            "susurrando",
            "como narrando una historia"
        ]
        for ej in ejemplos_estilo:
            ctk.CTkButton(
                ejemplos_frame,
                text=ej,
                font=FONTS["tiny"],
                fg_color=COLORS["bg_hover"],
                hover_color=COLORS["info_dim"],
                text_color=COLORS["text_muted"],
                height=24,
                corner_radius=6,
                command=lambda e=ej: self._qwen3_set_instruct(e)
            ).pack(side="left", padx=3)

    def _qwen3_set_instruct(self, texto):
        """Pone un ejemplo de instruccion."""
        if hasattr(self, 'entry_qwen3_instruct'):
            self.entry_qwen3_instruct.delete(0, "end")
            self.entry_qwen3_instruct.insert(0, texto)

    def _qwen3_cambiar_modo(self, modo):
        """Cambia el modo de voz de Qwen3."""
        self.qwen3_current_mode = modo

        # Actualizar botones
        for m_id, btn in self.qwen3_mode_buttons.items():
            if m_id == modo:
                btn.configure(fg_color=COLORS["orange"])
            else:
                btn.configure(fg_color=COLORS["bg_hover"])

        # IMPORTANTE: VoiceDesign SOLO existe para 1.7B - forzar en UI
        if modo == "design" and hasattr(self, 'combo_modelo_qwen3'):
            self.combo_modelo_qwen3.set("1.7B (Calidad)")

        # Limpiar contenido
        for widget in self.qwen3_mode_content.winfo_children():
            widget.destroy()

        # Mostrar contenido del modo
        if modo == "predefined":
            self._qwen3_mostrar_modo_predefined()
        elif modo == "design":
            self._qwen3_mostrar_modo_design()
        elif modo == "clone":
            self._qwen3_mostrar_modo_clone()

    def _qwen3_mostrar_modo_predefined(self):
        """Muestra opciones para voz predefinida."""
        frame = ctk.CTkFrame(self.qwen3_mode_content, fg_color="transparent")
        frame.pack(fill="x", pady=(8, 0))

        ctk.CTkLabel(frame, text="Selecciona una de las 9 voces premium:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 6))

        self.combo_voz_qwen3 = ctk.CTkComboBox(
            frame,
            values=[f"{v[1]} - {v[2]}" for v in QWEN3_VOICES],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["orange"],
            border_width=2,
            button_color=COLORS["orange"],
            button_hover_color=COLORS["warning_light"],
            dropdown_fg_color=COLORS["bg_card"],
            height=44,
            corner_radius=10
        )
        self.combo_voz_qwen3.pack(fill="x")
        self.combo_voz_qwen3.set(f"{QWEN3_VOICES[5][1]} - {QWEN3_VOICES[5][2]}")

    def _qwen3_mostrar_modo_design(self):
        """Muestra opciones para disenar voz con descripcion - Estilo ElevenLabs."""
        frame = ctk.CTkFrame(self.qwen3_mode_content, fg_color="transparent")
        frame.pack(fill="x", pady=(8, 0))

        # Info del modo VoiceDesign
        info_vd = ctk.CTkFrame(frame, fg_color=COLORS["pink_dim"], corner_radius=8, border_width=1, border_color=COLORS["pink"])
        info_vd.pack(fill="x", pady=(0, 10))
        info_vd_inner = ctk.CTkFrame(info_vd, fg_color="transparent")
        info_vd_inner.pack(fill="x", padx=12, pady=8)
        ctk.CTkLabel(info_vd_inner, text="🎨 Modo VoiceDesign", font=FONTS["body_bold"], text_color=COLORS["pink"]).pack(anchor="w")
        ctk.CTkLabel(info_vd_inner, text="Crea voces unicas describiendo personalidad, tono y emocion.\nUsa modelo 1.7B-VoiceDesign automaticamente.", font=FONTS["tiny"], text_color=COLORS["text_secondary"], justify="left").pack(anchor="w")

        ctk.CTkLabel(frame, text="Describe la voz (en ingles funciona mejor):", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 6))

        self.entry_qwen3_voice_design = ctk.CTkEntry(
            frame,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["pink"],
            border_width=2,
            height=44,
            placeholder_text="Ej: A warm female voice, calm and reassuring, like a therapist..."
        )
        self.entry_qwen3_voice_design.pack(fill="x")

        # Ejemplos mejorados estilo ElevenLabs - EMOCIONES Y PERSONALIDAD
        ejemplos_frame = ctk.CTkFrame(frame, fg_color="transparent")
        ejemplos_frame.pack(fill="x", pady=(8, 0))
        ctk.CTkLabel(ejemplos_frame, text="Presets:", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(anchor="w", pady=(0, 4))

        # Fila 1 de ejemplos
        row1 = ctk.CTkFrame(ejemplos_frame, fg_color="transparent")
        row1.pack(fill="x", pady=2)

        ejemplos_row1 = [
            ("🎙️ Narrador Pro", "A deep, resonant male voice, professional narrator style, calm and authoritative"),
            ("😊 Alegre", "Young cheerful female voice, excited and enthusiastic, bright tone"),
            ("😢 Triste", "Soft sad voice, tearful and emotional, speaking slowly with pauses"),
        ]

        for emoji_label, desc in ejemplos_row1:
            ctk.CTkButton(
                row1, text=emoji_label, font=FONTS["tiny"],
                fg_color=COLORS["bg_hover"], hover_color=COLORS["pink"],
                height=28, corner_radius=6, width=100,
                command=lambda d=desc: self._qwen3_set_voice_design(d)
            ).pack(side="left", padx=2)

        # Fila 2 de ejemplos
        row2 = ctk.CTkFrame(ejemplos_frame, fg_color="transparent")
        row2.pack(fill="x", pady=2)

        ejemplos_row2 = [
            ("😠 Enfadado", "Angry frustrated voice, intense and aggressive, speaking fast"),
            ("🧘 Calmado", "Calm soothing voice, relaxing and peaceful, meditation guide style"),
            ("🎭 Misterioso", "Deep mysterious male voice, enigmatic whisper, thriller narrator"),
        ]

        for emoji_label, desc in ejemplos_row2:
            ctk.CTkButton(
                row2, text=emoji_label, font=FONTS["tiny"],
                fg_color=COLORS["bg_hover"], hover_color=COLORS["pink"],
                height=28, corner_radius=6, width=100,
                command=lambda d=desc: self._qwen3_set_voice_design(d)
            ).pack(side="left", padx=2)

        # Tips para mejor calidad
        tips = ctk.CTkFrame(frame, fg_color="transparent")
        tips.pack(fill="x", pady=(10, 0))
        ctk.CTkLabel(tips, text="Tips calidad:", font=FONTS["tiny"], text_color=COLORS["warning"]).pack(anchor="w")
        ctk.CTkLabel(tips, text="• Describe personalidad + emocion + estilo de habla\n• Ingles da mejores resultados\n• No uses descripciones muy largas (1-2 frases)", font=FONTS["tiny"], text_color=COLORS["text_dim"], justify="left").pack(anchor="w")

    def _qwen3_set_voice_design(self, texto):
        """Establece el texto de diseno de voz."""
        if hasattr(self, 'entry_qwen3_voice_design'):
            self.entry_qwen3_voice_design.delete(0, "end")
            self.entry_qwen3_voice_design.insert(0, texto)

    def _qwen3_mostrar_modo_clone(self):
        """Muestra opciones para clonar voz."""
        frame = ctk.CTkFrame(self.qwen3_mode_content, fg_color="transparent")
        frame.pack(fill="x", pady=(8, 0))

        # Modo de calidad
        quality_frame = ctk.CTkFrame(frame, fg_color=COLORS["bg_card_alt"], corner_radius=8)
        quality_frame.pack(fill="x", pady=(0, 10))
        quality_inner = ctk.CTkFrame(quality_frame, fg_color="transparent")
        quality_inner.pack(fill="x", padx=12, pady=10)

        quality_header = ctk.CTkFrame(quality_inner, fg_color="transparent")
        quality_header.pack(fill="x")

        self.qwen3_hq_clone = ctk.CTkCheckBox(
            quality_header,
            text="👑 Clonacion de MAXIMA CALIDAD",
            font=FONTS["body_bold"],
            text_color=COLORS["warning_light"],
            fg_color=COLORS["warning"],
            hover_color=COLORS["orange"],
            border_color=COLORS["border_light"]
        )
        self.qwen3_hq_clone.pack(side="left")
        self.qwen3_hq_clone.select()  # Activado por defecto

        ctk.CTkLabel(quality_header, text="  RECOMENDADO  ", font=FONTS["tiny"], text_color="#FFFFFF", fg_color=COLORS["warning"], corner_radius=4).pack(side="left", padx=8)

        hq_info = ctk.CTkFrame(quality_inner, fg_color="transparent")
        hq_info.pack(fill="x", pady=(6, 0))
        ctk.CTkLabel(hq_info, text="• Usa modelo 1.7B (mejor calidad)\n• Preserva prosodia y entonacion\n• Audio recomendado: 10-30 seg, voz clara, sin musica", font=FONTS["tiny"], text_color=COLORS["text_dim"], justify="left").pack(anchor="w")

        # Instrucciones claras
        info_box = ctk.CTkFrame(frame, fg_color=COLORS["purple_dim"], corner_radius=10, border_width=1, border_color=COLORS["purple"])
        info_box.pack(fill="x", pady=(0, 12))
        info_inner = ctk.CTkFrame(info_box, fg_color="transparent")
        info_inner.pack(fill="x", padx=12, pady=10)

        ctk.CTkLabel(info_inner, text="🎭 Como clonar una voz:", font=FONTS["body_bold"], text_color=COLORS["purple_light"]).pack(anchor="w")
        ctk.CTkLabel(info_inner, text="1. Sube audio de 10-30 seg con voz clara (sin musica de fondo)\n2. Escribe EXACTAMENTE lo que dice el audio (mejora calidad)\n3. Dale a GENERAR AUDIO abajo y usara esa voz\n4. Guarda la voz para usarla siempre sin repetir pasos", font=FONTS["small"], text_color=COLORS["text_secondary"], justify="left").pack(anchor="w", pady=(4, 0))

        # PASO 1: Audio de referencia
        step1 = ctk.CTkFrame(frame, fg_color=COLORS["bg_card_alt"], corner_radius=8)
        step1.pack(fill="x", pady=(0, 8))
        step1_inner = ctk.CTkFrame(step1, fg_color="transparent")
        step1_inner.pack(fill="x", padx=12, pady=10)

        step1_header = ctk.CTkFrame(step1_inner, fg_color="transparent")
        step1_header.pack(fill="x")
        ctk.CTkLabel(step1_header, text="1", font=FONTS["body_bold"], text_color="#FFFFFF", fg_color=COLORS["purple"], width=24, height=24, corner_radius=12).pack(side="left")
        ctk.CTkLabel(step1_header, text="  Selecciona audio de referencia", font=FONTS["body_bold"], text_color="#FFFFFF").pack(side="left")

        audio_row = ctk.CTkFrame(step1_inner, fg_color="transparent")
        audio_row.pack(fill="x", pady=(8, 0))

        ctk.CTkButton(audio_row, text="📁 Seleccionar audio", font=FONTS["body"], fg_color=COLORS["purple"], hover_color=COLORS["purple_light"], height=38, corner_radius=8, command=self._qwen3_seleccionar_audio_ref).pack(side="left")

        self.lbl_qwen3_ref_audio = ctk.CTkLabel(audio_row, text="Ningun archivo seleccionado", font=FONTS["small"], text_color=COLORS["text_muted"])
        self.lbl_qwen3_ref_audio.pack(side="left", padx=12)

        # PASO 2: Transcripcion
        step2 = ctk.CTkFrame(frame, fg_color=COLORS["bg_card_alt"], corner_radius=8)
        step2.pack(fill="x", pady=(0, 8))
        step2_inner = ctk.CTkFrame(step2, fg_color="transparent")
        step2_inner.pack(fill="x", padx=12, pady=10)

        step2_header = ctk.CTkFrame(step2_inner, fg_color="transparent")
        step2_header.pack(fill="x")
        ctk.CTkLabel(step2_header, text="2", font=FONTS["body_bold"], text_color="#FFFFFF", fg_color=COLORS["purple"], width=24, height=24, corner_radius=12).pack(side="left")
        ctk.CTkLabel(step2_header, text="  Escribe lo que dice el audio", font=FONTS["body_bold"], text_color="#FFFFFF").pack(side="left")

        self.entry_qwen3_ref_text = ctk.CTkEntry(step2_inner, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["purple"], border_width=2, height=40, placeholder_text="Escribe exactamente lo que se dice en el audio...")
        self.entry_qwen3_ref_text.pack(fill="x", pady=(8, 0))

        # PASO 3: Generar (informativo)
        step3 = ctk.CTkFrame(frame, fg_color=COLORS["success_dim"], corner_radius=8, border_width=1, border_color=COLORS["success"])
        step3.pack(fill="x", pady=(0, 10))
        step3_inner = ctk.CTkFrame(step3, fg_color="transparent")
        step3_inner.pack(fill="x", padx=12, pady=10)

        step3_header = ctk.CTkFrame(step3_inner, fg_color="transparent")
        step3_header.pack(fill="x")
        ctk.CTkLabel(step3_header, text="3", font=FONTS["body_bold"], text_color="#FFFFFF", fg_color=COLORS["success"], width=24, height=24, corner_radius=12).pack(side="left")
        ctk.CTkLabel(step3_header, text="  Escribe tu texto arriba y dale a GENERAR AUDIO", font=FONTS["body_bold"], text_color=COLORS["success_light"]).pack(side="left")

        # Voces guardadas
        saved_frame = ctk.CTkFrame(frame, fg_color=COLORS["bg_card_alt"], corner_radius=8)
        saved_frame.pack(fill="x")
        saved_inner = ctk.CTkFrame(saved_frame, fg_color="transparent")
        saved_inner.pack(fill="x", padx=12, pady=10)

        saved_header = ctk.CTkFrame(saved_inner, fg_color="transparent")
        saved_header.pack(fill="x")
        ctk.CTkLabel(saved_header, text="💾 Mis voces guardadas", font=FONTS["body_bold"], text_color="#FFFFFF").pack(side="left")
        ctk.CTkButton(saved_header, text="+ Guardar voz actual", font=FONTS["tiny"], fg_color=COLORS["success"], hover_color=COLORS["success_light"], height=26, corner_radius=6, command=self._qwen3_guardar_voz).pack(side="right")

        ctk.CTkLabel(saved_inner, text="Guarda tu voz clonada para usarla siempre sin repetir los pasos", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(anchor="w", pady=(4, 0))

        self.qwen3_saved_voices_frame = ctk.CTkFrame(saved_inner, fg_color="transparent")
        self.qwen3_saved_voices_frame.pack(fill="x", pady=(6, 0))
        self._qwen3_actualizar_voces_guardadas()

    def _qwen3_guardar_voz(self):
        """Guarda la voz clonada actual."""
        ref_audio = getattr(self, '_qwen3_ref_audio_path', None)
        ref_text = self.entry_qwen3_ref_text.get() if hasattr(self, 'entry_qwen3_ref_text') else ""

        if not ref_audio:
            messagebox.showwarning("Falta audio", "Primero selecciona un audio de referencia.")
            return
        if not ref_text.strip():
            messagebox.showwarning("Falta texto", "Escribe la transcripcion del audio.")
            return

        # Pedir nombre
        from tkinter import simpledialog
        nombre = simpledialog.askstring("Guardar voz", "Nombre para esta voz:", parent=self.root)
        if not nombre:
            return

        # Guardar en archivo JSON
        voices_file = Path.home() / ".studia" / "qwen3_voices.json"
        voices_file.parent.mkdir(exist_ok=True)

        try:
            if voices_file.exists():
                with open(voices_file, "r", encoding="utf-8") as f:
                    voices = json.load(f)
            else:
                voices = {}

            voices[nombre] = {
                "audio_path": str(ref_audio),
                "ref_text": ref_text,
                "created": datetime.now().isoformat()
            }

            with open(voices_file, "w", encoding="utf-8") as f:
                json.dump(voices, f, indent=2, ensure_ascii=False)

            messagebox.showinfo("Voz guardada", f"Voz '{nombre}' guardada correctamente.")
            self._qwen3_actualizar_voces_guardadas()

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar la voz:\n{e}")

    def _qwen3_actualizar_voces_guardadas(self):
        """Actualiza la lista de voces guardadas."""
        if not hasattr(self, 'qwen3_saved_voices_frame'):
            return

        # Limpiar
        for widget in self.qwen3_saved_voices_frame.winfo_children():
            widget.destroy()

        # Cargar voces
        voices_file = Path.home() / ".studia" / "qwen3_voices.json"
        if not voices_file.exists():
            ctk.CTkLabel(self.qwen3_saved_voices_frame, text="No hay voces guardadas", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(anchor="w")
            return

        try:
            with open(voices_file, "r", encoding="utf-8") as f:
                voices = json.load(f)

            if not voices:
                ctk.CTkLabel(self.qwen3_saved_voices_frame, text="No hay voces guardadas", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(anchor="w")
                return

            for nombre, data in voices.items():
                row = ctk.CTkFrame(self.qwen3_saved_voices_frame, fg_color="transparent")
                row.pack(fill="x", pady=2)

                ctk.CTkButton(
                    row,
                    text=f"🎤 {nombre}",
                    font=FONTS["small"],
                    fg_color=COLORS["bg_hover"],
                    hover_color=COLORS["purple_dim"],
                    height=32,
                    anchor="w",
                    command=lambda d=data: self._qwen3_cargar_voz_guardada(d)
                ).pack(side="left", fill="x", expand=True)

                ctk.CTkButton(
                    row,
                    text="🗑",
                    font=FONTS["small"],
                    fg_color=COLORS["bg_hover"],
                    hover_color=COLORS["error"],
                    width=32,
                    height=32,
                    command=lambda n=nombre: self._qwen3_eliminar_voz_guardada(n)
                ).pack(side="right", padx=(4, 0))

        except Exception as e:
            logger.error(f"Error cargando voces: {e}")

    def _qwen3_cargar_voz_guardada(self, data):
        """Carga una voz guardada."""
        self._qwen3_ref_audio_path = data.get("audio_path")
        if hasattr(self, 'entry_qwen3_ref_text'):
            self.entry_qwen3_ref_text.delete(0, "end")
            self.entry_qwen3_ref_text.insert(0, data.get("ref_text", ""))
        if hasattr(self, 'lbl_qwen3_ref_audio'):
            nombre = Path(self._qwen3_ref_audio_path).name if self._qwen3_ref_audio_path else "Ninguno"
            self.lbl_qwen3_ref_audio.configure(text=nombre[:30], text_color=COLORS["success_light"])
        messagebox.showinfo("Voz cargada", "Voz cargada. Ahora puedes generar audio.")

    def _qwen3_eliminar_voz_guardada(self, nombre):
        """Elimina una voz guardada."""
        if not messagebox.askyesno("Eliminar voz", f"Eliminar la voz '{nombre}'?"):
            return

        voices_file = Path.home() / ".studia" / "qwen3_voices.json"
        try:
            with open(voices_file, "r", encoding="utf-8") as f:
                voices = json.load(f)
            del voices[nombre]
            with open(voices_file, "w", encoding="utf-8") as f:
                json.dump(voices, f, indent=2, ensure_ascii=False)
            self._qwen3_actualizar_voces_guardadas()
        except Exception as e:
            logger.error(f"Error eliminando voz: {e}")

    def _check_cuda_available(self):
        """Verifica si CUDA esta disponible."""
        try:
            import torch
            return torch.cuda.is_available()
        except ImportError:
            return False

    def _qwen3_seleccionar_audio_ref(self):
        """Selecciona archivo de audio de referencia para clonacion."""
        archivo = filedialog.askopenfilename(
            title="Seleccionar audio de referencia",
            filetypes=[
                ("Audio", "*.wav *.mp3 *.flac *.ogg *.m4a"),
                ("WAV", "*.wav"),
                ("MP3", "*.mp3"),
                ("Todos", "*.*")
            ]
        )
        if archivo:
            self._qwen3_ref_audio_path = archivo
            nombre = Path(archivo).name
            if len(nombre) > 40:
                nombre = nombre[:37] + "..."
            self.lbl_qwen3_ref_audio.configure(
                text=nombre,
                text_color=COLORS["success_light"]
            )

    def _qwen3_unload_model(self):
        """Libera el modelo Qwen3 de la memoria."""
        try:
            if hasattr(self, '_qwen3_model') and self._qwen3_model is not None:
                del self._qwen3_model
                self._qwen3_model = None
                self._qwen3_model_loaded = False

                import torch
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()

                messagebox.showinfo("Memoria liberada", "El modelo Qwen3-TTS se ha descargado de la memoria.")
                # Refrescar tab
                self._cambiar_tab("qwen3")
        except Exception as e:
            logger.error(f"Error liberando modelo Qwen3: {e}")
            messagebox.showerror("Error", f"No se pudo liberar la memoria:\n{e}")

    def _mostrar_tab_elevenlabs(self):
        """Contenido de la pestaña ElevenLabs."""
        # Estado de API key
        eleven_key = config.elevenlabs_key if not STANDALONE else ""
        tiene_key = bool(eleven_key)
        
        status_frame = ctk.CTkFrame(
            self.tab_content,
            fg_color=COLORS["success_dim"] if tiene_key else COLORS["warning_dim"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["success"] if tiene_key else COLORS["warning"]
        )
        status_frame.pack(fill="x", pady=(0, 15))
        
        status_inner = ctk.CTkFrame(status_frame, fg_color="transparent")
        status_inner.pack(fill="x", padx=18, pady=15)
        
        if tiene_key:
            ctk.CTkLabel(
                status_inner,
                text="✅ API Key configurada",
                font=FONTS["body_bold"],
                text_color=COLORS["success_light"]
            ).pack(side="left")
            
            ctk.CTkLabel(
                status_inner,
                text=f"  {eleven_key[:8]}...{eleven_key[-4:]}  ",
                font=FONTS["mono"],
                text_color=COLORS["text_muted"]
            ).pack(side="left", padx=10)
        else:
            ctk.CTkLabel(
                status_inner,
                text="⚠️ API Key no configurada",
                font=FONTS["body_bold"],
                text_color=COLORS["warning_light"]
            ).pack(side="left")
            
            ctk.CTkLabel(
                status_inner,
                text="Configúrala en Ajustes → APIs Multimedia → ElevenLabs",
                font=FONTS["small"],
                text_color=COLORS["text_muted"]
            ).pack(side="left", padx=15)
        
        # Info sobre ElevenLabs
        info_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["border"])
        info_frame.pack(fill="x", pady=(0, 15))
        
        info_inner = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_inner.pack(fill="x", padx=18, pady=15)
        
        header_row = ctk.CTkFrame(info_inner, fg_color="transparent")
        header_row.pack(fill="x")
        
        ctk.CTkLabel(
            header_row,
            text="👑 ElevenLabs Premium",
            font=FONTS["body_bold"],
            text_color=COLORS["purple_light"]
        ).pack(side="left")
        
        ctk.CTkLabel(
            header_row,
            text="  MEJOR CALIDAD  ",
            font=FONTS["tiny"],
            text_color="#000000",
            fg_color=COLORS["yellow"],
            corner_radius=4
        ).pack(side="left", padx=10)
        
        info_text = """• El estándar de la industria en calidad de voz IA
• 81.97% precisión de pronunciación (vs 77.30% OpenAI)
• 29 idiomas con voces nativas de alta calidad
• Clonación de voz profesional
• Control de emociones y estilos
• Tier gratuito: 10,000 caracteres/mes (~10 minutos)"""
        
        ctk.CTkLabel(
            info_inner,
            text=info_text,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            justify="left"
        ).pack(anchor="w", pady=(8, 0))
        
        # Botón obtener API key
        ctk.CTkButton(
            info_inner,
            text="🔑 Obtener API Key →",
            font=FONTS["small"],
            fg_color=COLORS["purple"],
            hover_color=COLORS["purple_light"],
            height=38,
            corner_radius=8,
            command=lambda: self._abrir_url("https://elevenlabs.io")
        ).pack(anchor="w", pady=(12, 0))
        
        # Fila: Modelo + Voz
        model_voice_row = ctk.CTkFrame(self.tab_content, fg_color="transparent")
        model_voice_row.pack(fill="x", pady=(0, 15))

        # Selector de modelo
        model_frame = ctk.CTkFrame(model_voice_row, fg_color="transparent")
        model_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))

        ctk.CTkLabel(
            model_frame,
            text="Modelo",
            font=FONTS["body_bold"],
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(0, 6))

        self.combo_modelo_elevenlabs = ctk.CTkComboBox(
            model_frame,
            values=[f"{m[1]}" for m in ELEVENLABS_MODELS],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["purple"],
            border_width=2,
            button_color=COLORS["purple"],
            button_hover_color=COLORS["purple_light"],
            dropdown_fg_color=COLORS["bg_card"],
            height=48,
            corner_radius=10
        )
        self.combo_modelo_elevenlabs.pack(fill="x")
        self.combo_modelo_elevenlabs.set("Multilingual v2 (Recomendado)")

        # Selector de voz
        voz_frame = ctk.CTkFrame(model_voice_row, fg_color="transparent")
        voz_frame.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            voz_frame,
            text="Voz",
            font=FONTS["body_bold"],
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(0, 6))

        self.combo_voz_elevenlabs = ctk.CTkComboBox(
            voz_frame,
            values=[f"{v[1]} - {v[2]}" for v in ELEVENLABS_VOICES],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["purple"],
            border_width=2,
            button_color=COLORS["purple"],
            button_hover_color=COLORS["purple_light"],
            dropdown_fg_color=COLORS["bg_card"],
            height=48,
            corner_radius=10
        )
        self.combo_voz_elevenlabs.pack(fill="x")
        self.combo_voz_elevenlabs.set(f"{ELEVENLABS_VOICES[0][1]} - {ELEVENLABS_VOICES[0][2]}")
        
        # Sliders de control
        controls_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        controls_frame.pack(fill="x")
        
        controls_inner = ctk.CTkFrame(controls_frame, fg_color="transparent")
        controls_inner.pack(fill="x", padx=18, pady=15)
        
        ctk.CTkLabel(
            controls_inner,
            text="🎛️ Ajustes de voz",
            font=FONTS["body_bold"],
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(0, 12))
        
        # Estabilidad
        stab_frame = ctk.CTkFrame(controls_inner, fg_color="transparent")
        stab_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(stab_frame, text="Estabilidad", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        self.slider_estabilidad = ctk.CTkSlider(
            stab_frame,
            from_=0, to=1,
            fg_color=COLORS["bg_input"],
            progress_color=COLORS["purple"],
            button_color=COLORS["purple"],
            button_hover_color=COLORS["purple_light"]
        )
        self.slider_estabilidad.set(0.5)
        self.slider_estabilidad.pack(fill="x", pady=(4, 0))
        
        # Claridad
        clar_frame = ctk.CTkFrame(controls_inner, fg_color="transparent")
        clar_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(clar_frame, text="Claridad + Similitud", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        self.slider_claridad = ctk.CTkSlider(
            clar_frame,
            from_=0, to=1,
            fg_color=COLORS["bg_input"],
            progress_color=COLORS["purple"],
            button_color=COLORS["purple"],
            button_hover_color=COLORS["purple_light"]
        )
        self.slider_claridad.set(0.75)
        self.slider_claridad.pack(fill="x", pady=(4, 0))

        # Speed (velocidad) - ElevenLabs soporta 0.7 a 1.2
        speed_frame = ctk.CTkFrame(controls_inner, fg_color="transparent")
        speed_frame.pack(fill="x")

        ctk.CTkLabel(speed_frame, text="Velocidad (0.7 - 1.2)", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        self.slider_speed_eleven = ctk.CTkSlider(
            speed_frame,
            from_=0.7, to=1.2,
            fg_color=COLORS["bg_input"],
            progress_color=COLORS["purple"],
            button_color=COLORS["purple"],
            button_hover_color=COLORS["purple_light"]
        )
        self.slider_speed_eleven.set(1.0)
        self.slider_speed_eleven.pack(fill="x", pady=(4, 0))
    
    def _crear_area_texto(self):
        """Área de entrada de texto con estilo mejorado."""
        card = self._crear_seccion(
            self.scroll, "2",
            "Texto a convertir",
            "Escribe o pega el texto que quieres convertir en audio",
            COLORS["info"]
        )
        card.pack(fill="x", pady=(0, 16))
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=24, pady=(0, 20))
        
        # Contador de caracteres
        counter_row = ctk.CTkFrame(content, fg_color="transparent")
        counter_row.pack(fill="x", pady=(0, 8))
        
        self.lbl_caracteres = ctk.CTkLabel(
            counter_row,
            text="0 caracteres",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        )
        self.lbl_caracteres.pack(side="right")
        
        # Área de texto
        self.text_entrada = ctk.CTkTextbox(
            content,
            height=140,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["info"],
            border_width=2,
            text_color=COLORS["text_muted"],
            corner_radius=12
        )
        self.text_entrada.pack(fill="x")
        self.text_entrada.insert("1.0", self.placeholder_text)
        self.text_entrada.bind("<FocusIn>", self._limpiar_placeholder)
        self.text_entrada.bind("<FocusOut>", self._restaurar_placeholder)
        self.text_entrada.bind("<KeyRelease>", self._actualizar_contador)

        # Evitar propagación de scroll al contenedor padre (CTkScrollableFrame)
        def _on_mousewheel_textarea(event):
            """Captura el scroll de la rueda del ratón dentro del textarea."""
            try:
                widget = self.text_entrada._textbox
                if event.delta:  # Windows/macOS
                    widget.yview_scroll(int(-1 * (event.delta / 120)), "units")
                elif event.num == 4:  # Linux scroll up
                    widget.yview_scroll(-3, "units")
                elif event.num == 5:  # Linux scroll down
                    widget.yview_scroll(3, "units")
            except Exception:
                # Error al procesar scroll del mouse - ignorar silenciosamente
                pass
            return "break"  # Detener propagación al padre

        # Bindings para Windows/macOS
        self.text_entrada.bind("<MouseWheel>", _on_mousewheel_textarea)
        try:
            self.text_entrada._textbox.bind("<MouseWheel>", _on_mousewheel_textarea)
        except Exception:
            # Error al enlazar evento de scroll - widget puede no soportarlo
            pass

        # Bindings para Linux
        self.text_entrada.bind("<Button-4>", _on_mousewheel_textarea)
        self.text_entrada.bind("<Button-5>", _on_mousewheel_textarea)
        try:
            self.text_entrada._textbox.bind("<Button-4>", _on_mousewheel_textarea)
            self.text_entrada._textbox.bind("<Button-5>", _on_mousewheel_textarea)
        except Exception:
            # Error al enlazar eventos de scroll Linux - plataforma puede no soportarlo
            pass

        # Botones de acción
        btn_row = ctk.CTkFrame(content, fg_color="transparent")
        btn_row.pack(fill="x", pady=(12, 0))
        
        ctk.CTkButton(
            btn_row,
            text="📋 Pegar",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["border_light"],
            height=40,
            width=100,
            corner_radius=10,
            command=self._pegar_texto
        ).pack(side="left", padx=(0, 8))
        
        ctk.CTkButton(
            btn_row,
            text="🗑️ Limpiar",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["border_light"],
            height=40,
            width=100,
            corner_radius=10,
            command=self._limpiar_texto
        ).pack(side="left")
        
        # Estimación
        self.lbl_estimacion = ctk.CTkLabel(
            btn_row,
            text="",
            font=FONTS["body_bold"],
            text_color=COLORS["text_muted"]
        )
        self.lbl_estimacion.pack(side="right")
    
    def _crear_controles(self):
        """Controles de generación."""
        card = self._crear_seccion(
            self.scroll, "3",
            "Generar audio",
            "Haz clic para convertir tu texto en voz",
            COLORS["success"]
        )
        card.pack(fill="x", pady=(0, 16))
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=24, pady=(0, 20))
        
        # Opciones de velocidad y formato
        options_row = ctk.CTkFrame(content, fg_color="transparent")
        options_row.pack(fill="x", pady=(0, 16))
        
        # Velocidad
        speed_frame = ctk.CTkFrame(options_row, fg_color="transparent")
        speed_frame.pack(side="left", padx=(0, 20))
        
        ctk.CTkLabel(speed_frame, text="Velocidad", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        self.combo_velocidad = ctk.CTkComboBox(
            speed_frame,
            values=["0.5x (Lento)", "0.75x", "1.0x (Normal)", "1.25x", "1.5x (Rapido)", "2.0x"],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            button_color=COLORS["success"],
            dropdown_fg_color=COLORS["bg_card"],
            height=42,
            width=160,
            corner_radius=10
        )
        self.combo_velocidad.pack(pady=(4, 0))
        self.combo_velocidad.set("1.0x (Normal)")
        
        # Formato
        format_frame = ctk.CTkFrame(options_row, fg_color="transparent")
        format_frame.pack(side="left", padx=(0, 20))

        ctk.CTkLabel(format_frame, text="Formato", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        self.combo_formato = ctk.CTkComboBox(
            format_frame,
            values=["MP3 (Comprimido)", "WAV (Alta calidad)"],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            button_color=COLORS["success"],
            dropdown_fg_color=COLORS["bg_card"],
            height=42,
            width=180,
            corner_radius=10
        )
        self.combo_formato.pack(pady=(4, 0))
        self.combo_formato.set("WAV (Alta calidad)")

        # Pitch (tono)
        pitch_frame = ctk.CTkFrame(options_row, fg_color="transparent")
        pitch_frame.pack(side="left", padx=(0, 20))

        ctk.CTkLabel(pitch_frame, text="Tono (Pitch)", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        self.combo_pitch = ctk.CTkComboBox(
            pitch_frame,
            values=["-50Hz (Grave)", "-25Hz", "0Hz (Normal)", "+25Hz", "+50Hz (Agudo)"],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            button_color=COLORS["success"],
            dropdown_fg_color=COLORS["bg_card"],
            height=42,
            width=150,
            corner_radius=10
        )
        self.combo_pitch.pack(pady=(4, 0))
        self.combo_pitch.set("0Hz (Normal)")

        # Volume
        volume_frame = ctk.CTkFrame(options_row, fg_color="transparent")
        volume_frame.pack(side="left")

        ctk.CTkLabel(volume_frame, text="Volumen", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        self.combo_volume = ctk.CTkComboBox(
            volume_frame,
            values=["-50% (Bajo)", "-25%", "0% (Normal)", "+25%", "+50% (Alto)"],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            button_color=COLORS["success"],
            dropdown_fg_color=COLORS["bg_card"],
            height=42,
            width=140,
            corner_radius=10
        )
        self.combo_volume.pack(pady=(4, 0))
        self.combo_volume.set("0% (Normal)")

        # ═══════════════════════════════════════════════════════════════════════
        # SECCION DE PRESETS / FAVORITOS
        # ═══════════════════════════════════════════════════════════════════════
        presets_frame = ctk.CTkFrame(content, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["border"])
        presets_frame.pack(fill="x", pady=(16, 16))

        presets_inner = ctk.CTkFrame(presets_frame, fg_color="transparent")
        presets_inner.pack(fill="x", padx=18, pady=15)

        # Header de presets
        presets_header = ctk.CTkFrame(presets_inner, fg_color="transparent")
        presets_header.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            presets_header,
            text="Presets / Favoritos",
            font=FONTS["body_bold"],
            text_color=COLORS["text"]
        ).pack(side="left")

        ctk.CTkLabel(
            presets_header,
            text="  Guarda tus configuraciones favoritas  ",
            font=FONTS["tiny"],
            text_color=COLORS["text_dim"]
        ).pack(side="left", padx=10)

        # Fila de controles de presets
        presets_controls = ctk.CTkFrame(presets_inner, fg_color="transparent")
        presets_controls.pack(fill="x")

        # Dropdown para cargar presets
        preset_load_frame = ctk.CTkFrame(presets_controls, fg_color="transparent")
        preset_load_frame.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(
            preset_load_frame,
            text="Cargar Preset",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w")

        # Cargar lista inicial de presets
        presets_existentes = self._cargar_presets_desde_archivo()
        nombres_presets = ["Seleccionar preset..."] + list(presets_existentes.keys())

        self.combo_presets = ctk.CTkComboBox(
            preset_load_frame,
            values=nombres_presets,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["primary"],
            border_width=2,
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            height=42,
            width=200,
            corner_radius=10,
            command=self._cargar_preset_seleccionado
        )
        self.combo_presets.pack(pady=(4, 0))
        self.combo_presets.set("Seleccionar preset...")

        # Botones de guardar y eliminar
        preset_btn_frame = ctk.CTkFrame(presets_controls, fg_color="transparent")
        preset_btn_frame.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(
            preset_btn_frame,
            text="Acciones",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w")

        btn_actions = ctk.CTkFrame(preset_btn_frame, fg_color="transparent")
        btn_actions.pack(pady=(4, 0))

        ctk.CTkButton(
            btn_actions,
            text="Guardar",
            font=FONTS["small"],
            fg_color=COLORS["success"],
            hover_color=COLORS["success_light"],
            height=42,
            width=90,
            corner_radius=10,
            command=self._guardar_preset
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            btn_actions,
            text="Eliminar",
            font=FONTS["small"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["error"],
            height=42,
            width=90,
            corner_radius=10,
            command=self._eliminar_preset
        ).pack(side="left")

        # Label de estado
        self.lbl_preset_status = ctk.CTkLabel(
            presets_controls,
            text="",
            font=FONTS["small"],
            text_color=COLORS["success"]
        )
        self.lbl_preset_status.pack(side="left", padx=15)

        # Botón grande de generar
        self.btn_generar = ctk.CTkButton(
            content,
            text="🎙️  GENERAR AUDIO",
            font=("Segoe UI", 16, "bold"),
            fg_color=COLORS["success"],
            hover_color=COLORS["success_light"],
            height=56,
            corner_radius=14,
            command=self._generar_audio
        )
        self.btn_generar.pack(fill="x")
    
    def _crear_area_resultado(self):
        """Área de resultado del audio generado."""
        card = ctk.CTkFrame(self.scroll, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        card.pack(fill="x", pady=(0, 20))
        
        # Header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 12))
        
        ctk.CTkLabel(
            header,
            text="🎵 Resultado",
            font=FONTS["subtitle"],
            text_color="#FFFFFF"
        ).pack(side="left")
        
        # Contenido del resultado
        self.result_content = ctk.CTkFrame(card, fg_color="transparent")
        self.result_content.pack(fill="x", padx=24, pady=(0, 20))
        
        # Placeholder inicial
        placeholder = ctk.CTkFrame(self.result_content, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        placeholder.pack(fill="x")
        
        ctk.CTkLabel(
            placeholder,
            text="El audio generado aparecerá aquí",
            font=FONTS["body"],
            text_color=COLORS["text_muted"]
        ).pack(pady=40)
    
    def _mostrar_resultado_audio(self, archivo_path):
        """Muestra el resultado del audio generado."""
        # Limpiar contenido anterior
        for widget in self.result_content.winfo_children():
            widget.destroy()
        
        # Frame de éxito
        success_frame = ctk.CTkFrame(self.result_content, fg_color=COLORS["success_dim"], corner_radius=12, border_width=1, border_color=COLORS["success"])
        success_frame.pack(fill="x", pady=(0, 15))
        
        success_inner = ctk.CTkFrame(success_frame, fg_color="transparent")
        success_inner.pack(fill="x", padx=18, pady=15)
        
        ctk.CTkLabel(
            success_inner,
            text="✅ Audio generado correctamente",
            font=FONTS["body_bold"],
            text_color=COLORS["success_light"]
        ).pack(side="left")
        
        # Info del archivo
        file_frame = ctk.CTkFrame(self.result_content, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        file_frame.pack(fill="x", pady=(0, 15))
        
        file_inner = ctk.CTkFrame(file_frame, fg_color="transparent")
        file_inner.pack(fill="x", padx=18, pady=15)
        
        ctk.CTkLabel(
            file_inner,
            text="📁 Archivo:",
            font=FONTS["body_bold"],
            text_color="#FFFFFF"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            file_inner,
            text=archivo_path,
            font=FONTS["mono_small"],
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(4, 0))
        
        # Botones de acción
        btn_row = ctk.CTkFrame(self.result_content, fg_color="transparent")
        btn_row.pack(fill="x")
        
        ctk.CTkButton(
            btn_row,
            text="▶️ Reproducir",
            font=FONTS["body_bold"],
            fg_color=COLORS["success"],
            hover_color=COLORS["success_light"],
            height=46,
            corner_radius=10,
            command=lambda: self._reproducir_audio(archivo_path)
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            btn_row,
            text="💾 Guardar como...",
            font=FONTS["body"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=46,
            corner_radius=10,
            command=lambda: self._guardar_audio_como(archivo_path)
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            btn_row,
            text="📁 Abrir carpeta",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["border_light"],
            height=46,
            corner_radius=10,
            command=lambda: self._abrir_carpeta(archivo_path)
        ).pack(side="left")
        
        ctk.CTkButton(
            btn_row,
            text="🔄 Regenerar",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["border_light"],
            height=46,
            corner_radius=10,
            command=self._generar_audio
        ).pack(side="right")

    def _crear_seccion_batch(self):
        """Crea la seccion de procesamiento por lotes (batch)."""
        # Card contenedor
        card = ctk.CTkFrame(self.scroll, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        card.pack(fill="x", pady=(0, 16))

        # Header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 12))

        # Icono en circulo naranja
        circle = ctk.CTkFrame(header, width=42, height=42, corner_radius=21, fg_color=COLORS["orange"])
        circle.pack(side="left", padx=(0, 16))
        circle.pack_propagate(False)
        ctk.CTkLabel(circle, text="B", font=("Segoe UI", 18, "bold"), text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")

        # Titulo y descripcion
        text_frame = ctk.CTkFrame(header, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)

        title_row = ctk.CTkFrame(text_frame, fg_color="transparent")
        title_row.pack(fill="x")

        ctk.CTkLabel(title_row, text="Batch Processing", font=FONTS["subtitle"], text_color="#FFFFFF", anchor="w").pack(side="left")

        # Badge PRO
        ctk.CTkLabel(
            title_row,
            text="  LOTES  ",
            font=FONTS["tiny"],
            text_color="#FFFFFF",
            fg_color=COLORS["orange"],
            corner_radius=4
        ).pack(side="left", padx=10)

        ctk.CTkLabel(text_frame, text="Genera multiples audios de una sola vez", font=FONTS["body"], text_color=COLORS["text_secondary"], anchor="w").pack(fill="x", pady=(6, 0))

        # Contenido principal del batch
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=24, pady=(0, 20))

        # Instrucciones
        tip_frame = ctk.CTkFrame(content, fg_color=COLORS["info_dim"], corner_radius=12, border_width=1, border_color=COLORS["info"])
        tip_frame.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(
            tip_frame,
            text="Pega multiples textos separados por lineas vacias o por '---'. Cada bloque generara un archivo de audio.",
            font=FONTS["small"],
            text_color=COLORS["info_light"],
            wraplength=700
        ).pack(padx=20, pady=14, anchor="w")

        # Contador de textos
        counter_row = ctk.CTkFrame(content, fg_color="transparent")
        counter_row.pack(fill="x", pady=(0, 8))

        self.lbl_batch_counter = ctk.CTkLabel(
            counter_row,
            text="0 textos detectados",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        )
        self.lbl_batch_counter.pack(side="right")

        # Area de texto para batch
        self.text_batch = ctk.CTkTextbox(
            content,
            height=180,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["orange"],
            border_width=2,
            text_color=COLORS["text_muted"],
            corner_radius=12
        )
        self.text_batch.pack(fill="x")
        self.batch_placeholder = "Texto 1 aqui...\n\n---\n\nTexto 2 aqui...\n\n---\n\nTexto 3 aqui..."
        self.text_batch.insert("1.0", self.batch_placeholder)
        self.text_batch.bind("<FocusIn>", self._limpiar_placeholder_batch)
        self.text_batch.bind("<FocusOut>", self._restaurar_placeholder_batch)
        self.text_batch.bind("<KeyRelease>", self._actualizar_contador_batch)

        # Evitar propagacion de scroll al contenedor padre
        def _on_mousewheel_batch(event):
            try:
                widget = self.text_batch._textbox
                if event.delta:
                    widget.yview_scroll(int(-1 * (event.delta / 120)), "units")
                elif event.num == 4:
                    widget.yview_scroll(-3, "units")
                elif event.num == 5:
                    widget.yview_scroll(3, "units")
            except Exception:
                pass
            return "break"

        self.text_batch.bind("<MouseWheel>", _on_mousewheel_batch)
        try:
            self.text_batch._textbox.bind("<MouseWheel>", _on_mousewheel_batch)
        except Exception:
            pass
        self.text_batch.bind("<Button-4>", _on_mousewheel_batch)
        self.text_batch.bind("<Button-5>", _on_mousewheel_batch)

        # Botones de accion
        btn_row = ctk.CTkFrame(content, fg_color="transparent")
        btn_row.pack(fill="x", pady=(12, 0))

        ctk.CTkButton(
            btn_row,
            text="Pegar",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["border_light"],
            height=40,
            width=100,
            corner_radius=10,
            command=self._pegar_texto_batch
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_row,
            text="Limpiar",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["border_light"],
            height=40,
            width=100,
            corner_radius=10,
            command=self._limpiar_texto_batch
        ).pack(side="left")

        # Boton de procesar lote
        self.btn_batch = ctk.CTkButton(
            content,
            text="PROCESAR LOTE",
            font=("Segoe UI", 16, "bold"),
            fg_color=COLORS["orange"],
            hover_color="#FB923C",
            height=56,
            corner_radius=14,
            command=self._iniciar_batch_processing
        )
        self.btn_batch.pack(fill="x", pady=(16, 0))

        # Frame de progreso (oculto inicialmente)
        self.batch_progress_frame = ctk.CTkFrame(content, fg_color=COLORS["bg_card_alt"], corner_radius=12)

        progress_inner = ctk.CTkFrame(self.batch_progress_frame, fg_color="transparent")
        progress_inner.pack(fill="x", padx=18, pady=15)

        self.lbl_batch_progress = ctk.CTkLabel(
            progress_inner,
            text="Procesando: 0/0",
            font=FONTS["body_bold"],
            text_color=COLORS["orange"]
        )
        self.lbl_batch_progress.pack(anchor="w")

        self.lbl_batch_current = ctk.CTkLabel(
            progress_inner,
            text="",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        )
        self.lbl_batch_current.pack(anchor="w", pady=(4, 0))

        self.progress_bar_batch = ctk.CTkProgressBar(
            progress_inner,
            fg_color=COLORS["bg_input"],
            progress_color=COLORS["orange"],
            height=12,
            corner_radius=6
        )
        self.progress_bar_batch.pack(fill="x", pady=(10, 0))
        self.progress_bar_batch.set(0)

        # Boton cancelar
        self.btn_cancel_batch = ctk.CTkButton(
            progress_inner,
            text="Cancelar",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["error"],
            height=36,
            width=100,
            corner_radius=8,
            command=self._cancelar_batch
        )
        self.btn_cancel_batch.pack(anchor="w", pady=(10, 0))

        # Frame de resultados batch (oculto inicialmente)
        self.batch_results_frame = ctk.CTkFrame(content, fg_color="transparent")

        # Estado de batch
        self._batch_running = False
        self._batch_cancelled = False
        self._batch_lock = threading.Lock()

    def _limpiar_placeholder_batch(self, event=None):
        """Limpia el placeholder del batch cuando se hace focus."""
        texto = self.text_batch.get("1.0", "end").strip()
        if texto == self.batch_placeholder:
            self.text_batch.delete("1.0", "end")
            self.text_batch.configure(text_color=COLORS["text"])

    def _restaurar_placeholder_batch(self, event=None):
        """Restaura el placeholder del batch si esta vacio."""
        texto = self.text_batch.get("1.0", "end").strip()
        if not texto:
            self.text_batch.insert("1.0", self.batch_placeholder)
            self.text_batch.configure(text_color=COLORS["text_muted"])

    def _actualizar_contador_batch(self, event=None):
        """Actualiza el contador de textos en el batch."""
        textos = self._parsear_textos_batch()
        count = len(textos)
        self.lbl_batch_counter.configure(text=f"{count} texto{'s' if count != 1 else ''} detectado{'s' if count != 1 else ''}")

    def _parsear_textos_batch(self):
        """Parsea los textos del batch, separados por lineas vacias o '---'."""
        texto_raw = self.text_batch.get("1.0", "end").strip()

        if not texto_raw or texto_raw == self.batch_placeholder:
            return []

        # Separar por '---' primero
        bloques = texto_raw.split("---")

        textos = []
        for bloque in bloques:
            # Separar tambien por doble linea vacia
            sub_bloques = bloque.split("\n\n")
            for sub in sub_bloques:
                texto_limpio = sub.strip()
                if texto_limpio:
                    textos.append(texto_limpio)

        return textos

    def _pegar_texto_batch(self):
        """Pega texto del portapapeles en el area de batch."""
        def _do_paste():
            try:
                texto = self.root.clipboard_get()
                if texto:
                    self._limpiar_placeholder_batch()
                    self.text_batch.delete("1.0", "end")
                    self.text_batch.insert("1.0", texto)
                    self.text_batch.configure(text_color=COLORS["text"])
                    self._actualizar_contador_batch()
            except tk.TclError:
                messagebox.showinfo("Portapapeles", "El portapapeles esta vacio o no contiene texto.")
            except Exception as e:
                logger.error(f"Error al pegar en batch: {e}")
                messagebox.showerror("Error", f"No se pudo pegar el texto:\n{e}")

        self.root.after(0, _do_paste)

    def _limpiar_texto_batch(self):
        """Limpia el area de texto batch."""
        self.text_batch.delete("1.0", "end")
        self._restaurar_placeholder_batch()
        self._actualizar_contador_batch()

    def _iniciar_batch_processing(self):
        """Inicia el procesamiento por lotes."""
        with self._batch_lock:
            if self._batch_running:
                return
            self._batch_running = True
            self._batch_cancelled = False

        textos = self._parsear_textos_batch()

        if not textos:
            messagebox.showwarning("Aviso", "No hay textos para procesar.\n\nPega multiples textos separados por lineas vacias o '---'")
            with self._batch_lock:
                self._batch_running = False
            return

        # Solicitar carpeta de destino
        output_dir = filedialog.askdirectory(
            title="Selecciona la carpeta donde guardar los audios",
            initialdir=str(Path.home() / "STUDIA_Audio")
        )

        if not output_dir:
            with self._batch_lock:
                self._batch_running = False
            return

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Mostrar UI de progreso
        self.btn_batch.pack_forget()
        self.batch_progress_frame.pack(fill="x", pady=(16, 0))
        self.batch_results_frame.pack_forget()

        # Limpiar resultados anteriores
        for widget in self.batch_results_frame.winfo_children():
            widget.destroy()

        # Iniciar thread de procesamiento
        thread = threading.Thread(
            target=self._batch_processing_thread,
            args=(textos, output_dir),
            daemon=True
        )
        thread.start()

    def _batch_processing_thread(self, textos, output_dir):
        """Thread que procesa el lote de textos."""
        total = len(textos)
        exitosos = []
        errores = []

        for i, texto in enumerate(textos, 1):
            # Verificar cancelacion
            with self._batch_lock:
                if self._batch_cancelled:
                    break

            # Actualizar UI
            preview = texto[:50] + "..." if len(texto) > 50 else texto
            preview = preview.replace("\n", " ")
            self.root.after(0, lambda idx=i, t=total, p=preview: self._actualizar_progreso_batch(idx, t, p))

            try:
                # Generar audio segun el motor actual
                if self.current_tab == "edge":
                    archivo = self._generar_edge_tts_batch(texto, output_dir, i)
                elif self.current_tab == "fish":
                    archivo = self._generar_fish_batch(texto, output_dir, i)
                elif self.current_tab == "qwen3":
                    archivo = self._generar_qwen3_batch(texto, output_dir, i)
                elif self.current_tab == "elevenlabs":
                    archivo = self._generar_elevenlabs_batch(texto, output_dir, i)
                else:
                    raise ValueError("Motor no soportado")

                exitosos.append((i, texto[:30], archivo))

            except Exception as e:
                error_msg = str(e)
                errores.append((i, texto[:30], error_msg))
                logger.error(f"Error en batch item {i}: {error_msg}")

        # Finalizar
        self.root.after(0, lambda: self._batch_completado(exitosos, errores, output_dir))

    def _generar_edge_tts_batch(self, texto, output_dir, index):
        """Genera audio con Edge TTS para batch."""
        try:
            import edge_tts
        except ImportError:
            raise ValueError("edge-tts no esta instalado")

        # Obtener configuracion
        idioma = self.combo_idioma_edge.get()
        voz_seleccion = self.combo_voz_edge.get()

        voice_id = "es-ES-AlvaroNeural"
        for vid, nombre, desc in EDGE_TTS_VOICES.get(idioma, []):
            if nombre in voz_seleccion:
                voice_id = vid
                break

        velocidad_str = self.combo_velocidad.get()
        rate_map = {
            "0.5x (Lento)": "-50%",
            "0.75x": "-25%",
            "1.0x (Normal)": "+0%",
            "1.25x": "+25%",
            "1.5x (Rapido)": "+50%",
            "2.0x": "+100%"
        }
        rate = rate_map.get(velocidad_str, "+0%")

        # Pitch (tono)
        pitch_str = self.combo_pitch.get() if hasattr(self, 'combo_pitch') else "0Hz (Normal)"
        pitch_map = {
            "-50Hz (Grave)": "-50Hz",
            "-25Hz": "-25Hz",
            "0Hz (Normal)": "+0Hz",
            "+25Hz": "+25Hz",
            "+50Hz (Agudo)": "+50Hz"
        }
        pitch = pitch_map.get(pitch_str, "+0Hz")

        # Volume
        volume_str = self.combo_volume.get() if hasattr(self, 'combo_volume') else "0% (Normal)"
        volume_map = {
            "-50% (Bajo)": "-50%",
            "-25%": "-25%",
            "0% (Normal)": "+0%",
            "+25%": "+25%",
            "+50% (Alto)": "+50%"
        }
        volume = volume_map.get(volume_str, "+0%")

        quiere_wav = "WAV" in self.combo_formato.get()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_mp3 = output_dir / f"batch_{index:03d}_{timestamp}.mp3"
        final_output = output_dir / f"batch_{index:03d}_{timestamp}.{'wav' if quiere_wav else 'mp3'}"

        generation_error = None

        async def _generate():
            nonlocal generation_error
            try:
                communicate = edge_tts.Communicate(texto, voice_id, rate=rate, pitch=pitch, volume=volume)
                await communicate.save(str(temp_mp3))
            except Exception as e:
                generation_error = str(e)

        try:
            asyncio.run(_generate())
        except RuntimeError:
            loop = asyncio.new_event_loop()
            try:
                loop.run_until_complete(_generate())
            finally:
                loop.close()

        if generation_error:
            raise ValueError(f"Error de Edge TTS: {generation_error}")

        if not temp_mp3.exists():
            raise ValueError("Edge TTS no genero el archivo")

        if temp_mp3.stat().st_size < 1000:
            temp_mp3.unlink()
            raise ValueError("Archivo vacio generado")

        if quiere_wav:
            try:
                from pydub import AudioSegment
                audio = AudioSegment.from_mp3(str(temp_mp3))
                audio.export(str(final_output), format="wav")
                temp_mp3.unlink()
            except ImportError:
                final_output = temp_mp3
            except Exception:
                final_output = temp_mp3
        else:
            final_output = temp_mp3

        return str(final_output)

    def _generar_fish_batch(self, texto, output_dir, index):
        """Genera audio con Fish.audio para batch."""
        import requests
        import base64

        api_key = config.get_api_key("fish_audio") if not STANDALONE else ""
        if not api_key:
            raise ValueError("API Key de Fish.audio no configurada")

        url = "https://api.fish.audio/v1/tts"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        # Obtener modelo seleccionado
        modelo_seleccion = self.combo_modelo_fish.get()
        model_id = "v3-hd"  # Default
        for mid, nombre, desc in FISH_AUDIO_MODELS:
            if nombre in modelo_seleccion:
                model_id = mid
                break

        # Obtener opciones avanzadas
        speed_str = self.combo_fish_speed.get() if hasattr(self, 'combo_fish_speed') else "1.0x (Normal)"
        speed_map = {"0.5x (Lento)": 0.5, "0.75x": 0.75, "1.0x (Normal)": 1.0, "1.25x": 1.25, "1.5x": 1.5, "2.0x (Rapido)": 2.0}
        speed = speed_map.get(speed_str, 1.0)

        vol_str = self.combo_fish_volume.get() if hasattr(self, 'combo_fish_volume') else "0 (Normal)"
        vol_map = {"-20 (Bajo)": -20, "-10": -10, "0 (Normal)": 0, "+10": 10, "+20 (Alto)": 20}
        volume = vol_map.get(vol_str, 0)

        latency = "balanced" if "balanced" in (self.combo_fish_latency.get() if hasattr(self, 'combo_fish_latency') else "normal") else "normal"

        emotion_str = self.combo_fish_emotion.get() if hasattr(self, 'combo_fish_emotion') else "Auto (Detectar)"
        emotion_map = {"Auto (Detectar)": "auto", "Feliz": "happy", "Triste": "sad", "Enfadado": "angry", "Asustado": "fearful", "Sorprendido": "surprised", "Calmado": "calm", "Emocionado": "excited"}
        emotion = emotion_map.get(emotion_str, "auto")

        format_out = self.combo_fish_format.get() if hasattr(self, 'combo_fish_format') else "mp3"

        payload = {
            "text": texto,
            "version": model_id,
            "format": format_out,
            "mp3_bitrate": 128,
            "normalize": True,
            "latency": latency,
            "speed": speed,
            "volume": volume
        }

        # Emotion solo para V3
        if "v3" in model_id:
            payload["emotion"] = emotion

        if self.voz_clonar_path and os.path.exists(self.voz_clonar_path):
            with open(self.voz_clonar_path, "rb") as f:
                audio_bytes = f.read()
            payload["reference_audio"] = base64.b64encode(audio_bytes).decode()

        response = requests.post(url, headers=headers, json=payload, timeout=120)

        if response.status_code != 200:
            raise ValueError(f"Error Fish.audio ({response.status_code})")

        if not response.content:
            raise ValueError("Respuesta vacia de Fish.audio")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"batch_{index:03d}_{timestamp}.{format_out}"

        with open(output_file, "wb") as f:
            f.write(response.content)

        return str(output_file)

    def _generar_qwen3_batch(self, texto, output_dir, index):
        """Genera audio con Qwen3-TTS para batch - Soporta 3 modos."""
        # Auto-instalar dependencias si faltan
        self._qwen3_verificar_dependencias()

        import torch
        import soundfile as sf
        from qwen_tts import Qwen3TTSModel

        # Obtener configuracion
        modelo_str = self.combo_modelo_qwen3.get()
        model_size = "0.6B" if "0.6B" in modelo_str else "1.7B"
        mode = getattr(self, 'qwen3_current_mode', 'predefined')

        # Forzar modelo 1.7B para clonacion de maxima calidad
        if mode == "clone" and hasattr(self, 'qwen3_hq_clone') and self.qwen3_hq_clone.get():
            model_size = "1.7B"
            logger.info("Modo MAXIMA CALIDAD activado - usando modelo 1.7B")

        # Obtener idioma
        idioma_str = self.combo_idioma_qwen3.get() if hasattr(self, 'combo_idioma_qwen3') else "Espanol"
        language = "Spanish"
        for lang_id, lang_name in QWEN3_LANGUAGES:
            if lang_name in idioma_str:
                language = lang_id
                break

        # Instrucciones opcionales
        instruct = None
        if hasattr(self, 'entry_qwen3_instruct'):
            instruct_text = self.entry_qwen3_instruct.get().strip()
            if instruct_text:
                instruct = instruct_text

        # Determinar modelo - CADA MODO REQUIERE MODELO DIFERENTE
        # Base = SOLO para clonacion (generate_voice_clone)
        # CustomVoice = voces predefinidas (generate_custom_voice)
        # VoiceDesign = crear voz desde descripcion (generate_voice_design) - SOLO 1.7B
        if mode == "clone":
            model_name = f"Qwen/Qwen3-TTS-12Hz-{model_size}-Base"
            model_type = "base"
        elif mode == "design":
            # VoiceDesign SOLO existe en 1.7B
            model_name = "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign"
            model_type = "voicedesign"
            model_size = "1.7B"
        else:  # predefined
            model_name = f"Qwen/Qwen3-TTS-12Hz-{model_size}-CustomVoice"
            model_type = "customvoice"

        # Cargar modelo si necesario
        current_type = getattr(self, '_qwen3_model_type', None)
        if not getattr(self, '_qwen3_model_loaded', False) or getattr(self, '_qwen3_model_size', None) != model_size or current_type != model_type:
            if hasattr(self, '_qwen3_model') and self._qwen3_model is not None:
                del self._qwen3_model
                self._qwen3_model = None
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()

            # Intentar GPU, fallback a CPU si falla
            device = "cpu"
            dtype = torch.float32

            if torch.cuda.is_available():
                try:
                    test_tensor = torch.zeros(1, device="cuda:0")
                    del test_tensor
                    device = "cuda:0"
                    dtype = torch.bfloat16
                except Exception:
                    device = "cpu"
                    dtype = torch.float32

            self._qwen3_model = Qwen3TTSModel.from_pretrained(model_name, device_map=device, dtype=dtype)
            self._qwen3_model_loaded = True
            self._qwen3_model_size = model_size
            self._qwen3_model_type = model_type

        # Generar segun modo
        if mode == "clone":
            ref_audio = getattr(self, '_qwen3_ref_audio_path', None)
            ref_text = self.entry_qwen3_ref_text.get() if hasattr(self, 'entry_qwen3_ref_text') else ""
            if not ref_audio or not ref_text.strip():
                raise ValueError("Configura audio y transcripcion para clonacion")

            voice_prompt = self._qwen3_model.create_voice_clone_prompt(ref_audio=ref_audio, ref_text=ref_text)
            wavs, sr = self._qwen3_model.generate_voice_clone(text=texto, language=language, voice_clone_prompt=voice_prompt)

        elif mode == "design":
            voice_desc = self.entry_qwen3_voice_design.get().strip() if hasattr(self, 'entry_qwen3_voice_design') else ""
            if not voice_desc:
                raise ValueError("Escribe una descripcion de voz para el modo Design")
            wavs, sr = self._qwen3_model.generate_voice_design(text=texto, instruct=voice_desc, language=language)

        else:  # predefined
            voz_seleccion = self.combo_voz_qwen3.get() if hasattr(self, 'combo_voz_qwen3') else "Ryan"
            voice_id = "Ryan"
            for vid, nombre, desc in QWEN3_VOICES:
                if nombre in voz_seleccion:
                    voice_id = vid
                    break
            wavs, sr = self._qwen3_model.generate_custom_voice(text=texto, language=language, speaker=voice_id, instruct=instruct)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"batch_{index:03d}_{timestamp}.wav"
        sf.write(str(output_file), wavs[0], sr)

        return str(output_file)

    def _generar_elevenlabs_batch(self, texto, output_dir, index):
        """Genera audio con ElevenLabs para batch."""
        import requests

        api_key = config.elevenlabs_key if not STANDALONE else ""
        if not api_key:
            raise ValueError("API Key de ElevenLabs no configurada")

        voz_seleccion = self.combo_voz_elevenlabs.get()
        voice_id = ELEVENLABS_VOICES[0][0]

        for vid, nombre, desc in ELEVENLABS_VOICES:
            if nombre in voz_seleccion:
                voice_id = vid
                break

        stability = self.slider_estabilidad.get()
        similarity = self.slider_claridad.get()
        speed = self.slider_speed_eleven.get() if hasattr(self, 'slider_speed_eleven') else 1.0

        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        headers = {
            "xi-api-key": api_key,
            "Content-Type": "application/json"
        }

        payload = {
            "text": texto,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": stability,
                "similarity_boost": similarity,
                "speed": speed
            }
        }

        response = requests.post(url, headers=headers, json=payload, timeout=120)

        if response.status_code != 200:
            raise ValueError(f"Error ElevenLabs ({response.status_code})")

        if not response.content:
            raise ValueError("Respuesta vacia de ElevenLabs")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"batch_{index:03d}_{timestamp}.mp3"

        with open(output_file, "wb") as f:
            f.write(response.content)

        return str(output_file)

    def _actualizar_progreso_batch(self, current, total, preview):
        """Actualiza la UI de progreso del batch."""
        self.lbl_batch_progress.configure(text=f"Procesando: {current}/{total}")
        self.lbl_batch_current.configure(text=f"Texto {current}: {preview}")
        self.progress_bar_batch.set(current / total)

    def _cancelar_batch(self):
        """Cancela el procesamiento batch."""
        with self._batch_lock:
            self._batch_cancelled = True

    def _batch_completado(self, exitosos, errores, output_dir):
        """Callback cuando el batch termina."""
        with self._batch_lock:
            self._batch_running = False

        # Ocultar progreso y mostrar boton
        self.batch_progress_frame.pack_forget()
        self.btn_batch.pack(fill="x", pady=(16, 0))

        # Mostrar resultados
        self.batch_results_frame.pack(fill="x", pady=(16, 0))

        # Limpiar resultados anteriores
        for widget in self.batch_results_frame.winfo_children():
            widget.destroy()

        # Resumen
        total = len(exitosos) + len(errores)
        was_cancelled = self._batch_cancelled

        if was_cancelled:
            summary_color = COLORS["warning"]
            summary_bg = COLORS["warning_dim"]
            summary_text = f"Proceso cancelado: {len(exitosos)}/{total} audios generados"
            summary_icon = "!!"
        elif len(errores) == 0:
            summary_color = COLORS["success"]
            summary_bg = COLORS["success_dim"]
            summary_text = f"Completado: {len(exitosos)} audios generados correctamente"
            summary_icon = "[OK]"
        elif len(exitosos) == 0:
            summary_color = COLORS["error"]
            summary_bg = "#3b1515"
            summary_text = f"Fallido: Ningun audio generado ({len(errores)} errores)"
            summary_icon = "[X]"
        else:
            summary_color = COLORS["warning"]
            summary_bg = COLORS["warning_dim"]
            summary_text = f"Parcial: {len(exitosos)} exitosos, {len(errores)} errores"
            summary_icon = "[!]"

        summary_frame = ctk.CTkFrame(self.batch_results_frame, fg_color=summary_bg, corner_radius=12, border_width=1, border_color=summary_color)
        summary_frame.pack(fill="x", pady=(0, 10))

        summary_inner = ctk.CTkFrame(summary_frame, fg_color="transparent")
        summary_inner.pack(fill="x", padx=18, pady=15)

        ctk.CTkLabel(
            summary_inner,
            text=f"{summary_icon} {summary_text}",
            font=FONTS["body_bold"],
            text_color=summary_color
        ).pack(anchor="w")

        # Boton para abrir carpeta
        if exitosos:
            ctk.CTkButton(
                summary_inner,
                text="Abrir carpeta de salida",
                font=FONTS["body"],
                fg_color=COLORS["bg_hover"],
                hover_color=COLORS["border_light"],
                height=36,
                corner_radius=8,
                command=lambda: self._abrir_carpeta(str(output_dir / "placeholder.txt"))
            ).pack(anchor="w", pady=(10, 0))

        # Mostrar errores si los hay
        if errores:
            errors_frame = ctk.CTkFrame(self.batch_results_frame, fg_color="#3b1515", corner_radius=12, border_width=1, border_color=COLORS["error"])
            errors_frame.pack(fill="x")

            errors_inner = ctk.CTkFrame(errors_frame, fg_color="transparent")
            errors_inner.pack(fill="x", padx=18, pady=15)

            ctk.CTkLabel(
                errors_inner,
                text=f"Errores ({len(errores)}):",
                font=FONTS["body_bold"],
                text_color=COLORS["error_light"]
            ).pack(anchor="w")

            for idx, preview, error in errores[:5]:  # Mostrar max 5 errores
                error_text = f"#{idx} '{preview}...': {error[:60]}"
                ctk.CTkLabel(
                    errors_inner,
                    text=error_text,
                    font=FONTS["small"],
                    text_color=COLORS["text_secondary"],
                    wraplength=600
                ).pack(anchor="w", pady=(4, 0))

            if len(errores) > 5:
                ctk.CTkLabel(
                    errors_inner,
                    text=f"... y {len(errores) - 5} errores mas",
                    font=FONTS["small"],
                    text_color=COLORS["text_muted"]
                ).pack(anchor="w", pady=(4, 0))

    # ═══════════════════════════════════════════════════════════════════════════
    # FUNCIONES DE GENERACIÓN
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _generar_audio(self):
        """Genera el audio según el motor seleccionado."""
        # Prevenir múltiples clics (thread-safe)
        with self._state_lock:
            if self._generando:
                return
            self._generando = True

        # Deshabilitar botón INMEDIATAMENTE antes de cualquier otra operación
        self.btn_generar.configure(state="disabled", text="⏳ Generando...")

        texto = self.text_entrada.get("1.0", "end").strip()

        if not texto or texto == self.placeholder_text:
            messagebox.showwarning("Aviso", "Escribe un texto para convertir a voz")
            # Restaurar estado
            with self._state_lock:
                self._generando = False
            self.btn_generar.configure(state="normal", text="🎙️  GENERAR AUDIO")
            return

        # Validar longitud (límite razonable para APIs)
        MAX_CHARS = 5000
        if len(texto) > MAX_CHARS:
            messagebox.showwarning(
                "Texto muy largo",
                f"El texto tiene {len(texto):,} caracteres.\n\n"
                f"Límite recomendado: {MAX_CHARS:,} caracteres.\n"
                "Textos muy largos pueden fallar o ser costosos."
            )

        # Actualizar resultado
        for widget in self.result_content.winfo_children():
            widget.destroy()
        ctk.CTkLabel(
            self.result_content,
            text="⏳ Generando audio, espera...",
            font=FONTS["body"],
            text_color=COLORS["info"]
        ).pack(pady=40)

        # Ejecutar en thread
        thread = threading.Thread(target=self._generar_audio_thread, args=(texto,), daemon=True)
        thread.start()
    
    def _generar_audio_thread(self, texto):
        """Thread de generación de audio."""
        # Crear tarea en cola global
        motor_names = {
            "edge": "Edge TTS",
            "piper": "Piper TTS",
            "kokoro": "Kokoro TTS",
            "fish": "Fish.audio",
            "qwen3": "Qwen3 TTS",
            "elevenlabs": "ElevenLabs",
            "chatterbox": "Chatterbox"
        }
        motor_name = motor_names.get(self.current_tab, self.current_tab)
        task_id = task_add("audio", f"Generando audio con {motor_name}", chars=len(texto))

        try:
            task_update(task_id, progress=10, status=f"Iniciando {motor_name}...")

            if self.current_tab == "edge":
                archivo = self._generar_edge_tts(texto)
            elif self.current_tab == "piper":
                archivo = self._generar_piper(texto)
            elif self.current_tab == "kokoro":
                archivo = self._generar_kokoro(texto)
            elif self.current_tab == "fish":
                archivo = self._generar_fish(texto)
            elif self.current_tab == "qwen3":
                archivo = self._generar_qwen3(texto)
            elif self.current_tab == "elevenlabs":
                archivo = self._generar_elevenlabs(texto)
            elif self.current_tab == "chatterbox":
                archivo = self._generar_chatterbox(texto)
            else:
                raise ValueError("Motor no soportado")

            # Marcar tarea como completada
            task_complete(task_id, archivo)

            # Actualizar UI en thread principal
            self.root.after(0, lambda: self._generacion_completada(archivo))

        except Exception as e:
            error_msg = str(e)
            task_fail(task_id, error_msg)
            self.root.after(0, lambda err=error_msg: self._generacion_error(err))
    
    def _generacion_completada(self, archivo_path):
        """Callback cuando la generación termina."""
        with self._state_lock:
            self._generando = False
            self.archivo_audio = archivo_path
        try:
            if hasattr(self, 'btn_generar') and self.btn_generar.winfo_exists():
                self.btn_generar.configure(state="normal", text="🎙️  GENERAR AUDIO")
            self._mostrar_resultado_audio(archivo_path)
            # Notificar por Telegram
            telegram_notify("Audio", f"Archivo: {Path(archivo_path).name}", archivo_path)
        except Exception:
            pass  # Widget destruido, ignorar

    def _generacion_error(self, error):
        """Callback cuando hay error."""
        with self._state_lock:
            self._generando = False
        try:
            if hasattr(self, 'btn_generar') and self.btn_generar.winfo_exists():
                self.btn_generar.configure(state="normal", text="🎙️  GENERAR AUDIO")
            # Notificar error por Telegram
            telegram_error("Audio", str(error)[:200])
        except Exception:
            pass  # Widget destruido, ignorar

        # Mostrar error - con proteccion contra widgets destruidos
        try:
            if not hasattr(self, 'result_content') or not self.result_content.winfo_exists():
                logger.error(f"Error audio (UI no disponible): {error}")
                return

            for widget in self.result_content.winfo_children():
                widget.destroy()

            error_frame = ctk.CTkFrame(self.result_content, fg_color="#3b1515", corner_radius=12, border_width=1, border_color=COLORS["error"])
            error_frame.pack(fill="x")

            error_inner = ctk.CTkFrame(error_frame, fg_color="transparent")
            error_inner.pack(fill="x", padx=18, pady=15)

            ctk.CTkLabel(
                error_inner,
                text="❌ Error generando audio",
                font=FONTS["body_bold"],
                text_color=COLORS["error_light"]
            ).pack(anchor="w")

            ctk.CTkLabel(
                error_inner,
                text=error,
                font=FONTS["small"],
                text_color=COLORS["text_secondary"],
                wraplength=600,
                justify="left"
            ).pack(anchor="w", pady=(10, 0))
        except Exception as ex:
            logger.error(f"Error audio: {error} (UI error: {ex})")
    
    def _generar_edge_tts(self, texto):
        """Genera audio con Edge TTS (Microsoft) - GRATIS."""
        try:
            import edge_tts
        except ImportError:
            raise ValueError("edge-tts no esta instalado.\n\nEjecuta: pip install edge-tts")

        # Verificar conexion a internet (Edge TTS requiere conexion)
        import socket
        try:
            socket.create_connection(("speech.platform.bing.com", 443), timeout=5)
        except (socket.timeout, OSError):
            raise ValueError(
                "No hay conexion a internet\n\n"
                "Edge TTS requiere conexion a internet para funcionar.\n"
                "Verifica tu conexion e intenta de nuevo."
            )

        # Obtener idioma y voz seleccionados
        idioma = self.combo_idioma_edge.get()
        voz_seleccion = self.combo_voz_edge.get()

        # Buscar ID de voz
        voice_id = "es-ES-AlvaroNeural"  # Default
        for vid, nombre, desc in EDGE_TTS_VOICES.get(idioma, []):
            if nombre in voz_seleccion:
                voice_id = vid
                break

        # Obtener velocidad
        velocidad_str = self.combo_velocidad.get()
        rate_map = {
            "0.5x (Lento)": "-50%",
            "0.75x": "-25%",
            "1.0x (Normal)": "+0%",
            "1.25x": "+25%",
            "1.5x (Rapido)": "+50%",
            "2.0x": "+100%"
        }
        rate = rate_map.get(velocidad_str, "+0%")

        # Pitch (tono)
        pitch_str = self.combo_pitch.get() if hasattr(self, 'combo_pitch') else "0Hz (Normal)"
        pitch_map = {
            "-50Hz (Grave)": "-50Hz",
            "-25Hz": "-25Hz",
            "0Hz (Normal)": "+0Hz",
            "+25Hz": "+25Hz",
            "+50Hz (Agudo)": "+50Hz"
        }
        pitch = pitch_map.get(pitch_str, "+0Hz")

        # Volume
        volume_str = self.combo_volume.get() if hasattr(self, 'combo_volume') else "0% (Normal)"
        volume_map = {
            "-50% (Bajo)": "-50%",
            "-25%": "-25%",
            "0% (Normal)": "+0%",
            "+25%": "+25%",
            "+50% (Alto)": "+50%"
        }
        volume = volume_map.get(volume_str, "+0%")

        # Determinar formato deseado
        quiere_wav = "WAV" in self.combo_formato.get()

        # Crear carpeta de salida
        output_dir = Path.home() / "STUDIA_Audio"
        output_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Edge TTS siempre genera MP3, luego convertimos si es necesario
        temp_mp3 = output_dir / f"edge_{timestamp}.mp3"
        final_output = output_dir / f"edge_{timestamp}.{'wav' if quiere_wav else 'mp3'}"

        # Variable para capturar errores del async
        generation_error = None

        # Generar con asyncio
        async def _generate():
            nonlocal generation_error
            try:
                communicate = edge_tts.Communicate(texto, voice_id, rate=rate, pitch=pitch, volume=volume)
                await communicate.save(str(temp_mp3))
            except Exception as e:
                generation_error = str(e)

        # Ejecutar con manejo correcto del event loop
        try:
            asyncio.run(_generate())
        except RuntimeError:
            # Fallback para cuando ya hay un event loop corriendo
            loop = asyncio.new_event_loop()
            try:
                loop.run_until_complete(_generate())
            finally:
                loop.close()

        # Verificar si hubo error en la generacion
        if generation_error:
            raise ValueError(f"Error de Edge TTS: {generation_error}")

        # Verificar que el archivo se creo
        if not temp_mp3.exists():
            raise ValueError("Edge TTS no genero el archivo de audio. Verifica tu conexion a internet.")

        # Verificar que el archivo tiene contenido
        if temp_mp3.stat().st_size < 1000:
            temp_mp3.unlink()
            raise ValueError("Edge TTS genero un archivo vacio. Intenta con otro texto o voz.")

        # Convertir a WAV si es necesario
        if quiere_wav:
            try:
                # Intentar usar pydub para convertir
                from pydub import AudioSegment
                audio = AudioSegment.from_mp3(str(temp_mp3))
                audio.export(str(final_output), format="wav")
                temp_mp3.unlink()  # Eliminar MP3 temporal
            except ImportError:
                # Si pydub no esta instalado, mantener como MP3
                final_output = temp_mp3
                logger.warning("pydub no instalado, guardando como MP3 en lugar de WAV")
            except Exception as e:
                # Si falla la conversion, mantener como MP3
                final_output = temp_mp3
                logger.error(f"Error convirtiendo a WAV: {e}, guardando como MP3")
        else:
            final_output = temp_mp3

        return str(final_output)

    def _generar_kokoro(self, texto):
        """Genera audio con Kokoro TTS (local, CPU) - Ligero y rapido."""
        # Auto-instalar kokoro-onnx (mas compatible que kokoro completo)
        try:
            from kokoro_onnx import Kokoro
        except ImportError:
            logger.info("Instalando kokoro-onnx...")
            import subprocess
            try:
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", "kokoro-onnx", "soundfile", "-q"],
                    timeout=300
                )
                from kokoro_onnx import Kokoro
            except Exception as e:
                raise ValueError(
                    "No se pudo instalar Kokoro TTS\n\n"
                    "Instalacion manual:\n"
                    "pip install kokoro-onnx soundfile\n\n"
                    f"Error: {e}\n\n"
                    "Alternativa: Usa Edge TTS (no requiere instalacion)"
                )

        import soundfile as sf
        import requests

        # Obtener voz seleccionada
        voz_seleccion = self.combo_voz_kokoro.get() if hasattr(self, 'combo_voz_kokoro') else "Dora - Femenina"

        # Buscar ID de voz
        voice_id = "ef_dora"  # Default espanol
        for vid, nombre, desc in KOKORO_VOICES:
            if nombre in voz_seleccion:
                voice_id = vid
                break

        # Obtener velocidad
        speed = self.slider_speed_kokoro.get() if hasattr(self, 'slider_speed_kokoro') else 1.0

        # Crear carpeta de salida
        output_dir = Path.home() / "STUDIA_Audio"
        output_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"kokoro_{timestamp}.wav"

        # Directorio para modelos Kokoro
        models_dir = Path.home() / "studia_ai_models" / "kokoro"
        models_dir.mkdir(parents=True, exist_ok=True)

        try:
            # Cargar modelo desde cache
            def load_kokoro():
                logger.info("Descargando modelo Kokoro (primera vez puede tardar)...")

                # URLs de GitHub releases
                base_url = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
                model_file = models_dir / "kokoro-v1.0.onnx"
                voices_file = models_dir / "voices-v1.0.bin"

                # Descargar modelo si no existe
                if not model_file.exists():
                    logger.info("Descargando kokoro-v1.0.onnx (~80MB)...")
                    resp = requests.get(f"{base_url}/kokoro-v1.0.onnx", stream=True, timeout=300)
                    resp.raise_for_status()
                    with open(model_file, 'wb') as f:
                        for chunk in resp.iter_content(chunk_size=8192):
                            f.write(chunk)

                # Descargar voces si no existe
                if not voices_file.exists():
                    logger.info("Descargando voices-v1.0.bin...")
                    resp = requests.get(f"{base_url}/voices-v1.0.bin", stream=True, timeout=300)
                    resp.raise_for_status()
                    with open(voices_file, 'wb') as f:
                        for chunk in resp.iter_content(chunk_size=8192):
                            f.write(chunk)

                return Kokoro(str(model_file), str(voices_file))

            # Usar cache de modelos
            kokoro_model = ModelCache.get("kokoro_onnx", load_kokoro, 0.3)

            # Generar audio
            logger.info(f"Generando audio Kokoro: voz={voice_id}, speed={speed}")

            # Kokoro-onnx genera directamente samples y sample_rate
            samples, sample_rate = kokoro_model.create(texto, voice=voice_id, speed=speed)

            if samples is None or len(samples) == 0:
                raise ValueError("Kokoro no genero audio")

            # Guardar audio
            sf.write(str(output_file), samples, sample_rate)

            logger.info(f"Audio Kokoro guardado: {output_file}")
            return str(output_file)

        except Exception as e:
            logger.error(f"Error Kokoro: {e}")
            raise ValueError(f"Error generando audio con Kokoro:\n{e}\n\nSi el error persiste, usa Edge TTS como alternativa.")

    def _generar_chatterbox(self, texto):
        """Genera audio con Chatterbox TTS (Resemble AI) - Alta calidad con emociones."""
        # Auto-instalar si falta
        try:
            from chatterbox.tts import ChatterboxTTS
        except ImportError:
            logger.info("Instalando chatterbox-tts...")
            import subprocess

            # Intentar instalacion normal primero
            try:
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", "chatterbox-tts", "-q"],
                    timeout=300
                )
            except subprocess.CalledProcessError:
                # Si falla, intentar desde GitHub
                logger.info("Instalacion pip fallo, intentando desde GitHub...")
                try:
                    subprocess.check_call(
                        [sys.executable, "-m", "pip", "install",
                         "git+https://github.com/resemble-ai/chatterbox.git", "-q"],
                        timeout=600
                    )
                except subprocess.CalledProcessError:
                    raise ValueError(
                        "No se pudo instalar Chatterbox TTS\n\n"
                        "Instalacion manual:\n"
                        "1. Abre terminal/CMD\n"
                        "2. Ejecuta: pip install chatterbox-tts\n"
                        "3. Si falla, instala desde GitHub:\n"
                        "   pip install git+https://github.com/resemble-ai/chatterbox.git\n\n"
                        "Alternativas: Kokoro TTS o Edge TTS"
                    )

            try:
                from chatterbox.tts import ChatterboxTTS
            except ImportError:
                raise ValueError(
                    "Chatterbox instalado pero no importable\n\n"
                    "Posible problema de dependencias.\n"
                    "Alternativas: Kokoro TTS o Edge TTS"
                )

        import torch
        import torchaudio

        # Verificar GPU
        if not torch.cuda.is_available():
            raise ValueError(
                "Chatterbox requiere GPU con CUDA\n\n"
                "Tu sistema no tiene GPU compatible o CUDA no esta instalado.\n"
                "Alternativas:\n"
                "• Usa Kokoro TTS (funciona en CPU)\n"
                "• Usa Edge TTS (no requiere GPU)"
            )

        # Verificar VRAM (minimo 8GB)
        vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        if vram_gb < 7.5:
            raise ValueError(
                f"Chatterbox requiere 8GB+ VRAM\n\n"
                f"Tu GPU tiene {vram_gb:.1f}GB.\n"
                "Alternativas:\n"
                "• Usa Kokoro TTS (funciona en CPU)\n"
                "• Usa Edge TTS (no requiere GPU)"
            )

        # Obtener voz seleccionada
        voz_seleccion = self.combo_voz_chatterbox.get() if hasattr(self, 'combo_voz_chatterbox') else "Default"
        usar_clonacion = "Personalizada" in voz_seleccion

        # Obtener audio de referencia si se usa clonacion
        ref_audio_path = None
        if usar_clonacion:
            ref_audio_path = getattr(self, '_chatterbox_ref_path', None)
            if not ref_audio_path or not Path(ref_audio_path).exists():
                raise ValueError(
                    "Voz personalizada requiere audio de referencia\n\n"
                    "Selecciona un archivo de audio (5-15 segundos)\n"
                    "con la voz que quieres clonar."
                )

        # Obtener emocion seleccionada
        emo_seleccion = self.combo_emocion_chatterbox.get() if hasattr(self, 'combo_emocion_chatterbox') else "Neutral"
        emotion = "neutral"
        for eid, nombre, desc in CHATTERBOX_EMOTIONS:
            if nombre in emo_seleccion:
                emotion = eid
                break

        # Obtener exageracion
        exaggeration = self.slider_exag_chatterbox.get() if hasattr(self, 'slider_exag_chatterbox') else 0.5

        # Crear carpeta de salida
        output_dir = Path.home() / "STUDIA_Audio"
        output_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"chatterbox_{timestamp}.wav"

        try:
            # Cargar modelo desde cache
            def load_chatterbox():
                logger.info("Cargando modelo Chatterbox (puede tardar)...")
                device = "cuda"
                model = ChatterboxTTS.from_pretrained(device=device)
                return model

            # Usar cache de modelos
            model = ModelCache.get("chatterbox", load_chatterbox, 8.0)

            # Generar audio
            logger.info(f"Generando audio Chatterbox: clonacion={usar_clonacion}, exag={exaggeration}")

            # Generar con o sin clonacion
            if usar_clonacion and ref_audio_path:
                wav = model.generate(
                    texto,
                    audio_prompt_path=ref_audio_path,
                    exaggeration=exaggeration,
                )
            else:
                wav = model.generate(
                    texto,
                    exaggeration=exaggeration,
                )

            # Guardar audio
            torchaudio.save(str(output_file), wav.cpu(), model.sr)

            logger.info(f"Audio Chatterbox guardado: {output_file}")
            return str(output_file)

        except Exception as e:
            logger.error(f"Error Chatterbox: {e}")
            raise ValueError(
                f"Error generando audio con Chatterbox:\n{e}\n\n"
                "Posibles causas:\n"
                "• GPU sin memoria suficiente\n"
                "• CUDA no instalado correctamente\n"
                "\nAlternativas: Kokoro TTS o Edge TTS"
            )

    def _generar_fish(self, texto):
        """Genera audio con Fish.audio API."""
        import requests
        import base64
        
        api_key = config.get_api_key("fish_audio") if not STANDALONE else ""
        if not api_key:
            raise ValueError("API Key de Fish.audio no configurada.\n\nVe a Ajustes → APIs Multimedia y añade tu key.\n\nObtén una gratis en: https://fish.audio")

        # Verificar conexion a internet
        _verificar_conexion_internet("api.fish.audio", 443, 5)

        # Preparar request
        url = "https://api.fish.audio/v1/tts"
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Obtener modelo seleccionado
        modelo_seleccion = self.combo_modelo_fish.get()
        model_id = "v3-hd"  # Default
        for mid, nombre, desc in FISH_AUDIO_MODELS:
            if nombre in modelo_seleccion:
                model_id = mid
                break

        # Obtener opciones avanzadas
        speed_str = self.combo_fish_speed.get() if hasattr(self, 'combo_fish_speed') else "1.0x (Normal)"
        speed_map = {"0.5x (Lento)": 0.5, "0.75x": 0.75, "1.0x (Normal)": 1.0, "1.25x": 1.25, "1.5x": 1.5, "2.0x (Rapido)": 2.0}
        speed = speed_map.get(speed_str, 1.0)

        vol_str = self.combo_fish_volume.get() if hasattr(self, 'combo_fish_volume') else "0 (Normal)"
        vol_map = {"-20 (Bajo)": -20, "-10": -10, "0 (Normal)": 0, "+10": 10, "+20 (Alto)": 20}
        volume = vol_map.get(vol_str, 0)

        latency = "balanced" if "balanced" in (self.combo_fish_latency.get() if hasattr(self, 'combo_fish_latency') else "normal") else "normal"

        emotion_str = self.combo_fish_emotion.get() if hasattr(self, 'combo_fish_emotion') else "Auto (Detectar)"
        emotion_map = {"Auto (Detectar)": "auto", "Feliz": "happy", "Triste": "sad", "Enfadado": "angry", "Asustado": "fearful", "Sorprendido": "surprised", "Calmado": "calm", "Emocionado": "excited"}
        emotion = emotion_map.get(emotion_str, "auto")

        format_out = self.combo_fish_format.get() if hasattr(self, 'combo_fish_format') else "mp3"

        payload = {
            "text": texto,
            "version": model_id,
            "format": format_out,
            "mp3_bitrate": 128,
            "normalize": True,
            "latency": latency,
            "speed": speed,
            "volume": volume
        }

        # Emotion solo para modelos speech-1.5+
        if "speech-1" in model_id or "v3" in model_id:
            payload["emotion"] = emotion

        # Obtener voz predefinida (reference_id) si se selecciono
        voz_seleccion = self.combo_voz_fish.get() if hasattr(self, 'combo_voz_fish') else ""
        reference_id = None
        for vid, nombre, desc in FISH_AUDIO_VOICES:
            if nombre in voz_seleccion and vid:  # vid no vacio = voz predefinida
                reference_id = vid
                break

        # Prioridad: 1) Voz predefinida, 2) Voz clonada manual
        if reference_id:
            payload["reference_id"] = reference_id
        elif self.voz_clonar_path and os.path.exists(self.voz_clonar_path):
            with open(self.voz_clonar_path, "rb") as f:
                audio_bytes = f.read()
            payload["reference_audio"] = base64.b64encode(audio_bytes).decode()

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=120)
        except requests.exceptions.Timeout:
            raise ValueError("Timeout: La API de Fish.audio tardó demasiado en responder.\nIntenta con un texto más corto.")
        except requests.exceptions.ConnectionError:
            raise ValueError("Error de conexión: No se pudo conectar a Fish.audio.\nVerifica tu conexión a internet.")

        if response.status_code != 200:
            try:
                error_detail = response.json()
                error_msg = error_detail.get("message", str(error_detail))
            except (json.JSONDecodeError, ValueError):
                error_msg = response.text[:500] if response.text else "Error desconocido"
            raise ValueError(f"Error de Fish.audio API ({response.status_code}):\n{error_msg}")

        # Validar que hay contenido
        if not response.content:
            raise ValueError("Fish.audio devolvió una respuesta vacía")

        # Guardar
        output_dir = Path.home() / "STUDIA_Audio"
        output_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"fish_{timestamp}.{format_out}"
        
        with open(output_file, "wb") as f:
            f.write(response.content)

        return str(output_file)

    def _qwen3_verificar_dependencias(self):
        """Verifica e instala dependencias de Qwen3-TTS automaticamente."""
        import subprocess
        import sys
        from tkinter import messagebox

        # Verificar requisitos del sistema primero
        sistema_ok, sistema_msg = self._qwen3_verificar_sistema()
        if not sistema_ok:
            raise ValueError(sistema_msg)

        py_version = sys.version_info

        # === VERIFICAR ONNXRUNTIME PRIMERO (especial para Python 3.14+) ===
        try:
            import onnxruntime
        except ImportError:
            logger.info("Instalando onnxruntime...")
            if hasattr(self, 'btn_generar'):
                self.btn_generar.configure(text="Instalando onnxruntime...")
                self.root.update()

            if py_version.major == 3 and py_version.minor >= 14:
                # Python 3.14+ requiere nightly build
                # Primero instalar dependencias
                subprocess.run([sys.executable, "-m", "pip", "install", "-q",
                    "flatbuffers", "numpy", "packaging", "protobuf", "sympy", "coloredlogs"],
                    capture_output=True, timeout=300)
                # Luego onnxruntime nightly
                result = subprocess.run([
                    sys.executable, "-m", "pip", "install", "--pre",
                    "--index-url", "https://aiinfra.pkgs.visualstudio.com/PublicPackages/_packaging/ORT-Nightly/pypi/simple/",
                    "onnxruntime", "--no-deps"
                ], capture_output=True, text=True, timeout=300)
            else:
                result = subprocess.run([sys.executable, "-m", "pip", "install", "-U", "onnxruntime"],
                    capture_output=True, text=True, timeout=300)

            if result.returncode != 0:
                logger.error(f"Error instalando onnxruntime: {result.stderr}")
                raise ValueError("No se pudo instalar onnxruntime. Usa Edge TTS como alternativa.")

        paquetes_necesarios = [
            ("torch", "torch"),
            ("soundfile", "soundfile"),
            ("qwen_tts", "qwen-tts"),
        ]

        faltantes = []
        for nombre_import, nombre_pip in paquetes_necesarios:
            try:
                __import__(nombre_import)
            except ImportError:
                faltantes.append(nombre_pip)

        if not faltantes:
            return True  # Todo instalado

        # Mostrar mensaje informativo (instalacion automatica)
        messagebox.showinfo(
            "Instalando Qwen3-TTS",
            f"Instalando dependencias automaticamente:\n\n{', '.join(faltantes)}\n\n"
            f"Esto puede tardar unos minutos.\n"
            f"La ventana puede parecer congelada - es normal.\n\n"
            f"Haz clic en OK para comenzar."
        )

        # Instalar con feedback y captura completa de errores
        total_paquetes = len(faltantes)
        for idx, paquete in enumerate(faltantes, 1):
            logger.info(f"Instalando {paquete} ({idx}/{total_paquetes})...")
            try:
                # Actualizar UI con progreso
                if hasattr(self, 'btn_generar'):
                    self.btn_generar.configure(text=f"Instalando {paquete} ({idx}/{total_paquetes})...")
                    self.root.update()

                # Ejecutar pip con captura completa de salida
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "install", "-U", paquete],
                    capture_output=True,
                    text=True,
                    timeout=600  # 10 minutos maximo
                )

                if result.returncode != 0:
                    error_detail = result.stderr or result.stdout or "Error desconocido"
                    logger.error(f"Error instalando {paquete}: {error_detail}")

                    # Mensajes de error especificos
                    if "Microsoft Visual C++" in error_detail:
                        raise ValueError(
                            f"Error instalando {paquete}:\n\n"
                            f"Necesitas instalar Microsoft Visual C++ Build Tools.\n\n"
                            f"1. Ve a: https://visualstudio.microsoft.com/visual-cpp-build-tools/\n"
                            f"2. Descarga e instala 'Build Tools for Visual Studio'\n"
                            f"3. Reinicia el PC y vuelve a intentar\n\n"
                            f"O usa Edge TTS como alternativa (sin instalacion)"
                        )
                    elif "CUDA" in error_detail or "cuda" in error_detail:
                        raise ValueError(
                            f"Error instalando {paquete}:\n\n"
                            f"Problema con CUDA/GPU.\n\n"
                            f"Opciones:\n"
                            f"1. Instala PyTorch CPU: pip install torch --index-url https://download.pytorch.org/whl/cpu\n"
                            f"2. Usa Edge TTS (gratis, sin GPU)\n\n"
                            f"Error: {error_detail[:300]}"
                        )
                    else:
                        raise ValueError(
                            f"Error instalando {paquete}:\n\n"
                            f"{error_detail[:500]}\n\n"
                            f"Intenta manualmente en CMD:\n"
                            f"pip install -U {paquete}\n\n"
                            f"O usa Edge TTS como alternativa"
                        )

                logger.info(f"Instalado: {paquete}")

            except subprocess.TimeoutExpired:
                raise ValueError(
                    f"Timeout instalando {paquete}.\n\n"
                    f"La instalacion tardo demasiado.\n"
                    f"Intenta manualmente en CMD:\n"
                    f"pip install -U {paquete}"
                )
            except subprocess.CalledProcessError as e:
                raise ValueError(f"Error instalando {paquete}.\n\nIntenta manualmente:\npip install -U {paquete}")

        # Restaurar boton
        if hasattr(self, 'btn_generar'):
            self.btn_generar.configure(text="Generar Audio")

        messagebox.showinfo("Instalacion completada", "Qwen3-TTS instalado correctamente.\n\nAhora puedes generar audio.")
        return True

    def _qwen3_verificar_sistema(self):
        """Verifica requisitos del sistema para Qwen3-TTS."""
        import platform
        import sys

        # Verificar que onnxruntime este instalado
        try:
            import onnxruntime
        except ImportError:
            py_version = sys.version_info
            if py_version.major == 3 and py_version.minor >= 14:
                install_hint = "pip install --pre --index-url https://aiinfra.pkgs.visualstudio.com/PublicPackages/_packaging/ORT-Nightly/pypi/simple/ onnxruntime --no-deps"
            else:
                install_hint = "pip install onnxruntime"
            return False, (
                f"Falta 'onnxruntime' para Qwen3-TTS.\n\n"
                f"Instala con:\n{install_hint}\n\n"
                f"O usa Edge TTS como alternativa (gratis)"
            )

        # Verificar sistema operativo
        sistema = platform.system()

        # Verificar memoria RAM disponible
        try:
            import psutil
            ram_gb = psutil.virtual_memory().total / (1024**3)
            if ram_gb < 6:
                return False, (
                    f"RAM insuficiente: {ram_gb:.1f}GB detectados.\n\n"
                    f"Qwen3-TTS necesita minimo 8GB de RAM.\n\n"
                    f"ALTERNATIVA: Usa Edge TTS (funciona con cualquier PC)"
                )
        except ImportError:
            pass  # psutil no instalado, continuar sin verificar

        # Verificar Python version
        import sys
        py_version = sys.version_info
        if py_version.major < 3 or (py_version.major == 3 and py_version.minor < 9):
            return False, (
                f"Python {py_version.major}.{py_version.minor} detectado.\n\n"
                f"Qwen3-TTS necesita Python 3.9 o superior.\n\n"
                f"ALTERNATIVA: Usa Edge TTS (compatible con tu version)"
            )

        return True, "Sistema compatible"

    def _generar_qwen3(self, texto):
        """Genera audio con Qwen3-TTS (local) - Soporta 3 modos."""
        # Auto-instalar dependencias si faltan
        self._qwen3_verificar_dependencias()

        import torch
        import soundfile as sf
        from qwen_tts import Qwen3TTSModel

        # Obtener configuracion
        modelo_str = self.combo_modelo_qwen3.get()
        model_size = "0.6B" if "0.6B" in modelo_str else "1.7B"
        mode = getattr(self, 'qwen3_current_mode', 'predefined')

        # Forzar modelo 1.7B para clonacion de maxima calidad
        if mode == "clone" and hasattr(self, 'qwen3_hq_clone') and self.qwen3_hq_clone.get():
            model_size = "1.7B"
            logger.info("Modo MAXIMA CALIDAD activado - usando modelo 1.7B")

        # Obtener idioma
        idioma_str = self.combo_idioma_qwen3.get() if hasattr(self, 'combo_idioma_qwen3') else "Espanol"
        language = "Spanish"
        for lang_id, lang_name in QWEN3_LANGUAGES:
            if lang_name in idioma_str:
                language = lang_id
                break

        # Obtener instrucciones opcionales
        instruct = None
        if hasattr(self, 'entry_qwen3_instruct'):
            instruct_text = self.entry_qwen3_instruct.get().strip()
            if instruct_text:
                instruct = instruct_text

        # Determinar tipo de modelo segun modo
        # IMPORTANTE: Cada modo requiere un modelo DIFERENTE
        # - Base = SOLO para clonacion de voz (generate_voice_clone)
        # - CustomVoice = voces predefinidas (generate_custom_voice)
        # - VoiceDesign = crear voz desde descripcion (generate_voice_design) - SOLO 1.7B
        if mode == "clone":
            model_name = f"Qwen/Qwen3-TTS-12Hz-{model_size}-Base"
            model_type = "base"
        elif mode == "design":
            # VoiceDesign SOLO existe en 1.7B
            model_name = "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign"
            model_type = "voicedesign"
            model_size = "1.7B"  # Forzar 1.7B para design
        else:  # predefined
            model_name = f"Qwen/Qwen3-TTS-12Hz-{model_size}-CustomVoice"
            model_type = "customvoice"

        # Cargar modelo si no esta cargado o cambio el tipo
        current_type = getattr(self, '_qwen3_model_type', None)
        needs_reload = (
            not getattr(self, '_qwen3_model_loaded', False) or
            getattr(self, '_qwen3_model_size', None) != model_size or
            current_type != model_type
        )

        if needs_reload:
            try:
                # Verificar si el modelo ya esta en cache de HuggingFace
                from pathlib import Path
                cache_dir = Path.home() / ".cache" / "huggingface" / "hub"

                # Nombre del cache segun tipo de modelo
                if model_type == "base":
                    cache_suffix = "Base"
                elif model_type == "voicedesign":
                    cache_suffix = "VoiceDesign"
                else:
                    cache_suffix = "CustomVoice"
                model_cache_name = f"models--Qwen--Qwen3-TTS-12Hz-{model_size}-{cache_suffix}"
                model_cached = (cache_dir / model_cache_name).exists()

                # Solo mostrar pop-up si es primera descarga real
                if not model_cached:
                    self.root.after(0, lambda: messagebox.showinfo(
                        "Descargando modelo",
                        f"Primera vez usando Qwen3-TTS modo {mode}.\n\nDescargando modelo {model_size}-{cache_suffix}...\nEsto puede tardar unos minutos.\n\n(Solo ocurre la primera vez)"
                    ))

                # Usar cache de modelos para evitar recargas
                cache_key = f"qwen3_tts_{model_size}_{model_type}"

                # Determinar device y dtype
                device = "cpu"
                dtype = torch.float32
                if torch.cuda.is_available():
                    try:
                        test_tensor = torch.zeros(1, device="cuda:0")
                        del test_tensor
                        device = "cuda:0"
                        dtype = torch.bfloat16
                        logger.info("CUDA disponible - usando GPU")
                    except Exception as cuda_error:
                        logger.warning(f"CUDA fallo: {cuda_error}, usando CPU")

                # Loader para el cache
                def load_qwen3_model():
                    logger.info(f"Cargando modelo Qwen3-TTS {model_name} en {device}...")
                    return Qwen3TTSModel.from_pretrained(
                        model_name,
                        device_map=device,
                        dtype=dtype,
                    )

                # Tamano estimado segun modelo
                size_gb = 1.5 if "0.6B" in model_size else 3.5

                # Obtener modelo del cache (o cargar si no existe)
                self._qwen3_model = ModelCache.get(cache_key, load_qwen3_model, size_gb)
                self._qwen3_model_loaded = True
                self._qwen3_model_size = model_size
                self._qwen3_model_type = model_type
                logger.info(f"Modelo Qwen3-TTS listo (cache: {cache_key})")

            except Exception as e:
                logger.error(f"Error cargando modelo Qwen3-TTS: {e}")
                raise ValueError(f"Error cargando modelo Qwen3-TTS:\n{e}\n\nVerifica que tienes suficiente RAM disponible.")

        # Generar audio segun el modo
        try:
            if mode == "clone":
                # Clonacion de voz
                ref_audio = getattr(self, '_qwen3_ref_audio_path', None)
                ref_text = self.entry_qwen3_ref_text.get() if hasattr(self, 'entry_qwen3_ref_text') else ""

                if not ref_audio:
                    raise ValueError("Selecciona un archivo de audio de referencia para clonar la voz.")
                if not ref_text.strip():
                    raise ValueError("Escribe la transcripcion del audio de referencia.")

                voice_prompt = self._qwen3_model.create_voice_clone_prompt(
                    ref_audio=ref_audio,
                    ref_text=ref_text,
                )

                wavs, sr = self._qwen3_model.generate_voice_clone(
                    text=texto,
                    language=language,
                    voice_clone_prompt=voice_prompt,
                )

            elif mode == "design":
                # Disenar voz con descripcion
                voice_desc = ""
                if hasattr(self, 'entry_qwen3_voice_design'):
                    voice_desc = self.entry_qwen3_voice_design.get().strip()

                if not voice_desc:
                    raise ValueError("Escribe una descripcion de la voz que quieres.\n\nEjemplo: 'una voz femenina madura y gentil'")

                wavs, sr = self._qwen3_model.generate_voice_design(
                    text=texto,
                    instruct=voice_desc,
                    language=language,
                )

            else:  # predefined
                # Voz predefinida
                voz_seleccion = self.combo_voz_qwen3.get() if hasattr(self, 'combo_voz_qwen3') else "Ryan"
                voice_id = "Ryan"
                for vid, nombre, desc in QWEN3_VOICES:
                    if nombre in voz_seleccion:
                        voice_id = vid
                        break

                wavs, sr = self._qwen3_model.generate_custom_voice(
                    text=texto,
                    language=language,
                    speaker=voice_id,
                    instruct=instruct,
                )

            # Guardar
            output_dir = Path.home() / "STUDIA_Audio"
            output_dir.mkdir(exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = output_dir / f"qwen3_{timestamp}.wav"

            sf.write(str(output_file), wavs[0], sr)

            return str(output_file)

        except Exception as e:
            logger.error(f"Error generando audio Qwen3: {e}")
            raise ValueError(f"Error generando audio:\n{e}")

    def _generar_elevenlabs(self, texto):
        """Genera audio con ElevenLabs API."""
        import requests

        api_key = config.elevenlabs_key if not STANDALONE else ""
        if not api_key:
            raise ValueError("API Key de ElevenLabs no configurada.\n\nVe a Ajustes → APIs Multimedia → ElevenLabs")

        # Verificar conexion a internet
        _verificar_conexion_internet("api.elevenlabs.io", 443, 5)

        # Obtener voz seleccionada
        voz_seleccion = self.combo_voz_elevenlabs.get()
        voice_id = ELEVENLABS_VOICES[0][0]  # Default
        
        for vid, nombre, desc in ELEVENLABS_VOICES:
            if nombre in voz_seleccion:
                voice_id = vid
                break
        
        # Parámetros
        stability = self.slider_estabilidad.get()
        similarity = self.slider_claridad.get()
        speed = self.slider_speed_eleven.get() if hasattr(self, 'slider_speed_eleven') else 1.0

        # Obtener modelo seleccionado
        modelo_seleccion = self.combo_modelo_elevenlabs.get() if hasattr(self, 'combo_modelo_elevenlabs') else "Multilingual v2 (Recomendado)"
        model_id = "eleven_multilingual_v2"  # Default
        for mid, nombre, desc in ELEVENLABS_MODELS:
            if nombre in modelo_seleccion:
                model_id = mid
                break

        # Llamar API
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        headers = {
            "xi-api-key": api_key,
            "Content-Type": "application/json"
        }

        payload = {
            "text": texto,
            "model_id": model_id,
            "voice_settings": {
                "stability": stability,
                "similarity_boost": similarity,
                "speed": speed
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=120)
        except requests.exceptions.Timeout:
            raise ValueError("Timeout: La API de ElevenLabs tardó demasiado en responder.\nIntenta con un texto más corto.")
        except requests.exceptions.ConnectionError:
            raise ValueError("Error de conexión: No se pudo conectar a ElevenLabs.\nVerifica tu conexión a internet.")

        if response.status_code != 200:
            try:
                error_detail = response.json()
                if isinstance(error_detail, dict):
                    error_msg = error_detail.get("detail", {})
                    if isinstance(error_msg, dict):
                        error_msg = error_msg.get("message", str(error_detail))
                    elif not isinstance(error_msg, str):
                        # Si no es dict ni str, convertir a string
                        error_msg = str(error_detail)
                else:
                    error_msg = str(error_detail)
            except (json.JSONDecodeError, ValueError):
                error_msg = response.text[:500] if response.text else "Error desconocido"
            raise ValueError(f"Error de ElevenLabs API ({response.status_code}):\n{error_msg}")

        # Validar que hay contenido
        if not response.content:
            raise ValueError("ElevenLabs devolvió una respuesta vacía")

        # Guardar
        output_dir = Path.home() / "STUDIA_Audio"
        output_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"elevenlabs_{timestamp}.mp3"

        with open(output_file, "wb") as f:
            f.write(response.content)

        return str(output_file)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # FUNCIONES AUXILIARES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _reproducir_audio(self, archivo_path):
        """Reproduce el audio generado."""
        try:
            import subprocess
            import platform
            
            sistema = platform.system()
            
            if sistema == "Windows":
                os.startfile(archivo_path)
            elif sistema == "Darwin":
                subprocess.run(["open", archivo_path])
            else:
                subprocess.run(["xdg-open", archivo_path])
                
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo reproducir:\n{e}")
    
    def _guardar_audio_como(self, archivo_path):
        """Guarda el audio en ubicación personalizada."""
        extension = Path(archivo_path).suffix
        
        nuevo_path = filedialog.asksaveasfilename(
            defaultextension=extension,
            filetypes=[
                ("Audio WAV", "*.wav"),
                ("Audio MP3", "*.mp3"),
                ("Todos los archivos", "*.*")
            ],
            initialfile=Path(archivo_path).name
        )
        
        if nuevo_path:
            import shutil
            shutil.copy2(archivo_path, nuevo_path)
            messagebox.showinfo("Guardado", f"Audio guardado en:\n{nuevo_path}")
    
    def _abrir_carpeta(self, archivo_path):
        """Abre la carpeta que contiene el archivo."""
        try:
            import subprocess
            import platform
            
            carpeta = Path(archivo_path).parent
            sistema = platform.system()
            
            if sistema == "Windows":
                os.startfile(carpeta)
            elif sistema == "Darwin":
                subprocess.run(["open", carpeta])
            else:
                subprocess.run(["xdg-open", carpeta])
                
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la carpeta:\n{e}")
    
    def _abrir_url(self, url):
        """Abre una URL en el navegador."""
        import webbrowser
        webbrowser.open(url)
    
    def _seleccionar_voz_clonar(self):
        """Selecciona archivo de audio para clonar voz."""
        archivo = filedialog.askopenfilename(
            title="Seleccionar audio de referencia (10-30 seg)",
            filetypes=[
                ("Audio", "*.mp3 *.wav *.m4a *.ogg *.flac"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if archivo:
            self.voz_clonar_path = archivo
            nombre = Path(archivo).name
            if hasattr(self, 'lbl_voz_clonada_fish'):
                self.lbl_voz_clonada_fish.configure(text=f"✅ {nombre}", text_color=COLORS["success"])
                self.btn_limpiar_voz.pack(side="left", padx=(10, 0))
    
    def _limpiar_voz_clonar(self):
        """Limpia la voz de referencia."""
        self.voz_clonar_path = None
        if hasattr(self, 'lbl_voz_clonada_fish'):
            self.lbl_voz_clonada_fish.configure(text="Ningún archivo seleccionado", text_color=COLORS["text_muted"])
            self.btn_limpiar_voz.pack_forget()
    
    def _actualizar_contador(self, event=None):
        """Actualiza el contador de caracteres."""
        texto = self.text_entrada.get("1.0", "end").strip()
        if texto == self.placeholder_text:
            texto = ""
        
        chars = len(texto)
        self.lbl_caracteres.configure(text=f"{chars:,} caracteres")
        
        # Estimación de duración y costo
        if chars > 0:
            # Aproximadamente 150 palabras por minuto, 5 caracteres por palabra
            duracion_min = chars / (150 * 5)
            duracion_seg = duracion_min * 60
            
            if self.current_tab == "edge":
                self.lbl_estimacion.configure(
                    text=f"~{duracion_seg:.0f}s • 💚 Gratis",
                    text_color=COLORS["success"]
                )
            elif self.current_tab == "fish":
                costo = duracion_min * 0.015
                self.lbl_estimacion.configure(
                    text=f"~{duracion_seg:.0f}s • ~${costo:.3f}",
                    text_color=COLORS["info"]
                )
            elif self.current_tab == "qwen3":
                self.lbl_estimacion.configure(
                    text=f"~{duracion_seg:.0f}s • 🤖 Local",
                    text_color=COLORS["orange"]
                )
            elif self.current_tab == "elevenlabs":
                costo = duracion_min * 0.30
                self.lbl_estimacion.configure(
                    text=f"~{duracion_seg:.0f}s • ~${costo:.3f}",
                    text_color=COLORS["purple"]
                )
        else:
            self.lbl_estimacion.configure(text="", text_color=COLORS["text_muted"])
    
    def _limpiar_placeholder(self, event=None):
        """Limpia el placeholder cuando se hace focus."""
        texto = self.text_entrada.get("1.0", "end").strip()
        if texto == self.placeholder_text:
            self.text_entrada.delete("1.0", "end")
            self.text_entrada.configure(text_color=COLORS["text"])
    
    def _restaurar_placeholder(self, event=None):
        """Restaura el placeholder si está vacío."""
        texto = self.text_entrada.get("1.0", "end").strip()
        if not texto:
            self.text_entrada.insert("1.0", self.placeholder_text)
            self.text_entrada.configure(text_color=COLORS["text_muted"])
    
    def _pegar_texto(self):
        """Pega texto del portapapeles (thread-safe)."""
        def _do_paste():
            try:
                texto = self.root.clipboard_get()
                if texto:
                    self._limpiar_placeholder()
                    self.text_entrada.delete("1.0", "end")
                    self.text_entrada.insert("1.0", texto)
                    self.text_entrada.configure(text_color=COLORS["text"])
                    self._actualizar_contador()
            except tk.TclError:
                # Portapapeles vacío o no accesible
                messagebox.showinfo("Portapapeles", "El portapapeles está vacío o no contiene texto.")
            except Exception as e:
                logger.error(f"Error al pegar: {e}")
                traceback.print_exc()
                messagebox.showerror("Error", f"No se pudo pegar el texto:\n{e}")

        # Ejecutar en el thread principal para evitar problemas con clipboard
        self.root.after(0, _do_paste)
    
    def _limpiar_texto(self):
        """Limpia el área de texto."""
        self.text_entrada.delete("1.0", "end")
        self._restaurar_placeholder()
        self._actualizar_contador()

    # ═══════════════════════════════════════════════════════════════════════════
    # SISTEMA DE PRESETS / FAVORITOS
    # ═══════════════════════════════════════════════════════════════════════════

    def _get_presets_file_path(self):
        """Obtiene la ruta del archivo de presets."""
        studia_dir = Path.home() / ".studia"
        studia_dir.mkdir(exist_ok=True)
        return studia_dir / "audio_presets.json"

    def _cargar_presets_desde_archivo(self):
        """Carga los presets desde el archivo JSON. Retorna dict vacio si no existe o hay error."""
        presets_file = self._get_presets_file_path()

        if not presets_file.exists():
            return {}

        try:
            with open(presets_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                # Validar que es un diccionario
                if not isinstance(data, dict):
                    logger.warning("Archivo de presets corrupto, reiniciando...")
                    return {}
                return data
        except json.JSONDecodeError as e:
            logger.error(f"Error JSON en presets: {e}")
            return {}
        except Exception as e:
            logger.error(f"Error cargando presets: {e}")
            return {}

    def _guardar_presets_en_archivo(self, presets):
        """Guarda los presets en el archivo JSON."""
        presets_file = self._get_presets_file_path()

        try:
            with open(presets_file, "w", encoding="utf-8") as f:
                json.dump(presets, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Error guardando presets: {e}")
            messagebox.showerror("Error", f"No se pudo guardar el preset:\n{e}")
            return False

    def _obtener_config_actual(self):
        """Obtiene la configuracion actual de voz como diccionario."""
        config_data = {
            "motor": self.current_tab,
            "velocidad": self.combo_velocidad.get(),
            "formato": self.combo_formato.get(),
        }

        # Configuracion especifica por motor
        if self.current_tab == "edge":
            config_data["edge_idioma"] = self.combo_idioma_edge.get()
            config_data["edge_voz"] = self.combo_voz_edge.get()
        elif self.current_tab == "fish":
            config_data["fish_modelo"] = self.combo_modelo_fish.get()
        elif self.current_tab == "qwen3":
            try:
                config_data["qwen3_modelo"] = self.combo_modelo_qwen3.get() if hasattr(self, 'combo_modelo_qwen3') else "0.6B (Rapido)"
                config_data["qwen3_idioma"] = self.combo_idioma_qwen3.get() if hasattr(self, 'combo_idioma_qwen3') else "Espanol"
                config_data["qwen3_mode"] = getattr(self, 'qwen3_current_mode', 'predefined')
                # Solo guardar voz si existe y el widget sigue vivo
                if hasattr(self, 'combo_voz_qwen3') and self.combo_voz_qwen3.winfo_exists():
                    config_data["qwen3_voz"] = self.combo_voz_qwen3.get()
            except Exception:
                pass  # Widget destruido, ignorar
        elif self.current_tab == "elevenlabs":
            config_data["elevenlabs_voz"] = self.combo_voz_elevenlabs.get()
            config_data["elevenlabs_estabilidad"] = self.slider_estabilidad.get()
            config_data["elevenlabs_claridad"] = self.slider_claridad.get()

        return config_data

    def _aplicar_config_preset(self, config_data):
        """Aplica una configuracion de preset a la interfaz."""
        try:
            # Cambiar al motor correcto
            motor = config_data.get("motor", "edge")
            if motor != self.current_tab:
                self._cambiar_tab(motor)

            # Velocidad y formato
            if "velocidad" in config_data:
                self.combo_velocidad.set(config_data["velocidad"])
            if "formato" in config_data:
                self.combo_formato.set(config_data["formato"])

            # Configuracion especifica por motor
            if motor == "edge":
                if "edge_idioma" in config_data:
                    self.combo_idioma_edge.set(config_data["edge_idioma"])
                    self._actualizar_voces_edge(config_data["edge_idioma"])
                if "edge_voz" in config_data:
                    self.combo_voz_edge.set(config_data["edge_voz"])
            elif motor == "fish":
                if "fish_modelo" in config_data:
                    self.combo_modelo_fish.set(config_data["fish_modelo"])
            elif motor == "qwen3":
                if "qwen3_modelo" in config_data and hasattr(self, 'combo_modelo_qwen3'):
                    self.combo_modelo_qwen3.set(config_data["qwen3_modelo"])
                if "qwen3_idioma" in config_data and hasattr(self, 'combo_idioma_qwen3'):
                    self.combo_idioma_qwen3.set(config_data["qwen3_idioma"])
                if "qwen3_mode" in config_data:
                    self._qwen3_cambiar_modo(config_data["qwen3_mode"])
                if "qwen3_voz" in config_data and hasattr(self, 'combo_voz_qwen3'):
                    self.combo_voz_qwen3.set(config_data["qwen3_voz"])
            elif motor == "elevenlabs":
                if "elevenlabs_voz" in config_data:
                    self.combo_voz_elevenlabs.set(config_data["elevenlabs_voz"])
                if "elevenlabs_estabilidad" in config_data:
                    self.slider_estabilidad.set(config_data["elevenlabs_estabilidad"])
                if "elevenlabs_claridad" in config_data:
                    self.slider_claridad.set(config_data["elevenlabs_claridad"])

            return True
        except Exception as e:
            logger.error(f"Error aplicando preset: {e}")
            return False

    def _guardar_preset(self):
        """Abre dialogo para guardar el preset actual."""
        # Crear ventana de dialogo
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Guardar Preset")
        dialog.geometry("400x200")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        # Centrar ventana
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 400) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 200) // 2
        dialog.geometry(f"+{x}+{y}")

        # Contenido
        ctk.CTkLabel(
            dialog,
            text="Nombre del Preset",
            font=FONTS["subtitle"],
            text_color=COLORS["text"]
        ).pack(pady=(30, 10))

        entry_nombre = ctk.CTkEntry(
            dialog,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["primary"],
            border_width=2,
            height=42,
            width=300,
            placeholder_text="Ej: Mi voz favorita"
        )
        entry_nombre.pack(pady=10)
        entry_nombre.focus()

        def _do_guardar():
            nombre = entry_nombre.get().strip()
            if not nombre:
                messagebox.showwarning("Aviso", "Escribe un nombre para el preset")
                return

            # Cargar presets existentes
            presets = self._cargar_presets_desde_archivo()

            # Verificar si ya existe
            if nombre in presets:
                if not messagebox.askyesno("Confirmar", f"Ya existe un preset llamado '{nombre}'.\n¿Deseas reemplazarlo?"):
                    return

            # Guardar nuevo preset
            presets[nombre] = self._obtener_config_actual()

            if self._guardar_presets_en_archivo(presets):
                messagebox.showinfo("Guardado", f"Preset '{nombre}' guardado correctamente")
                self._actualizar_lista_presets()
                dialog.destroy()

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)

        ctk.CTkButton(
            btn_frame,
            text="Cancelar",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["border_light"],
            width=120,
            height=40,
            corner_radius=10,
            command=dialog.destroy
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_frame,
            text="Guardar",
            font=FONTS["body_bold"],
            fg_color=COLORS["success"],
            hover_color=COLORS["success_light"],
            width=120,
            height=40,
            corner_radius=10,
            command=_do_guardar
        ).pack(side="left")

        # Enter para guardar
        entry_nombre.bind("<Return>", lambda e: _do_guardar())

    def _cargar_preset_seleccionado(self, nombre_preset):
        """Carga un preset seleccionado del dropdown."""
        if not nombre_preset or nombre_preset == "Seleccionar preset...":
            return

        presets = self._cargar_presets_desde_archivo()

        if nombre_preset not in presets:
            messagebox.showwarning("Aviso", f"El preset '{nombre_preset}' no existe")
            self._actualizar_lista_presets()
            return

        config_data = presets[nombre_preset]

        if self._aplicar_config_preset(config_data):
            # Mostrar feedback visual
            self.lbl_preset_status.configure(
                text=f"Preset '{nombre_preset}' cargado",
                text_color=COLORS["success"]
            )
            # Limpiar mensaje despues de 3 segundos
            self.root.after(3000, lambda: self.lbl_preset_status.configure(text=""))

    def _eliminar_preset(self):
        """Elimina el preset seleccionado actualmente."""
        nombre_preset = self.combo_presets.get()

        if not nombre_preset or nombre_preset == "Seleccionar preset...":
            messagebox.showwarning("Aviso", "Selecciona un preset para eliminar")
            return

        if not messagebox.askyesno("Confirmar", f"¿Eliminar el preset '{nombre_preset}'?"):
            return

        presets = self._cargar_presets_desde_archivo()

        if nombre_preset in presets:
            del presets[nombre_preset]
            if self._guardar_presets_en_archivo(presets):
                messagebox.showinfo("Eliminado", f"Preset '{nombre_preset}' eliminado")
                self._actualizar_lista_presets()

    def _actualizar_lista_presets(self):
        """Actualiza la lista de presets en el dropdown."""
        presets = self._cargar_presets_desde_archivo()
        nombres = list(presets.keys())

        if nombres:
            valores = ["Seleccionar preset..."] + nombres
        else:
            valores = ["Seleccionar preset..."]

        self.combo_presets.configure(values=valores)
        self.combo_presets.set("Seleccionar preset...")

    # ═══════════════════════════════════════════════════════════════════════════════
    # PIPER TTS - Funciones completas
    # ═══════════════════════════════════════════════════════════════════════════════
    
    def _mostrar_tab_piper(self):
        """Contenido de la pestaña Piper TTS (RECOMENDADO)."""
        
        # Status - Verde brillante (GRATIS y funciona)
        status_frame = ctk.CTkFrame(
            self.tab_content,
            fg_color=COLORS["success_dim"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["success"]
        )
        status_frame.pack(fill="x", pady=(0, 15))
        
        status_inner = ctk.CTkFrame(status_frame, fg_color="transparent")
        status_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            status_inner,
            text="🎯 Piper TTS - RECOMENDADO PARA ESPAÑOL (GRATIS + CPU)",
            font=FONTS["body_bold"],
            text_color=COLORS["success_light"]
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            status_inner,
            text="✅ Sin costos • ✅ No necesita GPU • ✅ Calidad profesional • ✅ Rápido",
            font=FONTS["small"],
            text_color=COLORS["success"]
        ).pack(anchor="w", pady=(4, 0))
        
        # Info destacada
        info_frame = ctk.CTkFrame(
            self.tab_content,
            fg_color=COLORS["bg_card_alt"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"]
        )
        info_frame.pack(fill="x", pady=(0, 15))
        
        info_inner = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            info_inner,
            text="📌 Cuándo usar Piper",
            font=FONTS["body_bold"],
            text_color=COLORS["text"]
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            info_inner,
            text="USAR PARA:\n• Contenido en ESPAÑOL (voces españolas y mexicanas)\n• Producción sin costos de API\n• Ordenadores SIN GPU potente\n• Generación rápida local",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            justify="left"
        ).pack(anchor="w", pady=(6, 0))
        
        # Selector de región/idioma
        lang_frame = ctk.CTkFrame(
            self.tab_content,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"]
        )
        lang_frame.pack(fill="x", pady=(0, 10))
        
        lang_inner = ctk.CTkFrame(lang_frame, fg_color="transparent")
        lang_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            lang_inner,
            text="🌍 Región:",
            font=FONTS["body"],
            text_color=COLORS["text"]
        ).pack(anchor="w")
        
        idiomas_piper = ["España (es-ES)", "México (es-MX)"]
        self.combo_idioma_piper = ctk.CTkComboBox(
            lang_inner,
            values=idiomas_piper,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_hover_color=COLORS["bg_hover"],
            height=44,
            corner_radius=10,
            command=self._actualizar_voces_piper
        )
        self.combo_idioma_piper.pack(fill="x", pady=(8, 0))
        self.combo_idioma_piper.set("España (es-ES)")
        
        # Selector de voz
        voz_frame = ctk.CTkFrame(
            self.tab_content,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"]
        )
        voz_frame.pack(fill="x", pady=(0, 10))
        
        voz_inner = ctk.CTkFrame(voz_frame, fg_color="transparent")
        voz_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            voz_inner,
            text="🎤 Voz:",
            font=FONTS["body"],
            text_color=COLORS["text"]
        ).pack(anchor="w")
        
        # Filtrar voces españolas por defecto
        voces_es = PIPER_VOICES_ES["es_ES"]
        voces_display = [
            f"{v['name']} - {v['gender']} ({v['quality'].upper()}, {v['size_mb']}MB)"
            for v in voces_es
        ]
        
        self.combo_voz_piper = ctk.CTkComboBox(
            voz_inner,
            values=voces_display,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_hover_color=COLORS["bg_hover"],
            height=44,
            corner_radius=10
        )
        self.combo_voz_piper.pack(fill="x", pady=(8, 0))
        if voces_display:
            self.combo_voz_piper.set(voces_display[0])
        
        # Info de descarga
        info_desc = ctk.CTkLabel(
            voz_inner,
            text="💡 El modelo se descarga automáticamente la primera vez (15-60MB según calidad)",
            font=FONTS["tiny"],
            text_color=COLORS["text_dim"],
            wraplength=600,
            justify="left"
        )
        info_desc.pack(anchor="w", pady=(6, 0))
        
        # Velocidad
        speed_frame = ctk.CTkFrame(
            self.tab_content,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"]
        )
        speed_frame.pack(fill="x", pady=(0, 10))
        
        speed_inner = ctk.CTkFrame(speed_frame, fg_color="transparent")
        speed_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            speed_inner,
            text="⚡ Velocidad:",
            font=FONTS["body"],
            text_color=COLORS["text"]
        ).pack(anchor="w")
        
        self.slider_speed_piper = ctk.CTkSlider(
            speed_inner,
            from_=0.5,
            to=2.0,
            number_of_steps=30,
            fg_color=COLORS["bg_light"],
            progress_color=COLORS["primary"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"]
        )
        self.slider_speed_piper.pack(fill="x", pady=(8, 0))
        self.slider_speed_piper.set(1.0)
        
        self.lbl_speed_piper = ctk.CTkLabel(
            speed_inner,
            text="1.0x",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        )
        self.lbl_speed_piper.pack(anchor="e")
        self.slider_speed_piper.configure(
            command=lambda v: self.lbl_speed_piper.configure(text=f"{v:.1f}x")
        )

    def _actualizar_voces_piper(self, region):
        """Actualiza las voces de Piper según la región."""
        region_map = {
            "España (es-ES)": "es_ES",
            "México (es-MX)": "es_MX",
        }
        
        region_code = region_map.get(region, "es_ES")
        voces = PIPER_VOICES_ES.get(region_code, PIPER_VOICES_ES["es_ES"])
        
        voces_display = [
            f"{v['name']} - {v['gender']} ({v['quality'].upper()}, {v['size_mb']}MB)"
            for v in voces
        ]
        
        self.combo_voz_piper.configure(values=voces_display)
        if voces_display:
            self.combo_voz_piper.set(voces_display[0])

    def _generar_piper(self, texto):
        """Genera audio con Piper TTS (local, CPU, gratis)."""
        try:
            from piper import PiperVoice
        except ImportError:
            logger.info("Instalando piper-tts...")
            import subprocess
            import sys
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", "piper-tts", "requests", "-q"
            ])
            from piper import PiperVoice
        
        import wave
        import io
        from pathlib import Path
        
        # Obtener configuración
        region_text = self.combo_idioma_piper.get() if hasattr(self, 'combo_idioma_piper') else "España (es-ES)"
        voz_text = self.combo_voz_piper.get() if hasattr(self, 'combo_voz_piper') else ""
        velocidad = self.slider_speed_piper.get() if hasattr(self, 'slider_speed_piper') else 1.0
        
        # Mapear región
        region_map = {
            "España (es-ES)": "es_ES",
            "México (es-MX)": "es_MX",
        }
        region_code = region_map.get(region_text, "es_ES")
        
        # Encontrar voz ID
        voces = PIPER_VOICES_ES[region_code]
        voz_id = voces[0]["id"]  # Default
        
        for v in voces:
            if v["name"] in voz_text:
                voz_id = v["id"]
                break
        
        logger.info(f"Generando con Piper TTS: voz={voz_id}, velocidad={velocidad}")
        
        # Directorio de modelos
        models_dir = Path.home() / ".studia" / "piper_models"
        models_dir.mkdir(parents=True, exist_ok=True)
        
        # Descargar modelo si no existe
        model_path = models_dir / f"{voz_id}.onnx"
        config_path = models_dir / f"{voz_id}.onnx.json"
        
        if not model_path.exists():
            logger.info(f"Descargando modelo Piper {voz_id} (primera vez)...")
            # URL base de HuggingFace
            base_url = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{region_code.lower().replace('_', '/')}/{voz_id}"
            
            import requests
            
            # Descargar modelo .onnx
            model_url = f"{base_url}.onnx"
            response = requests.get(model_url, stream=True)
            response.raise_for_status()
            
            with open(model_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # Descargar config .json
            config_url = f"{base_url}.onnx.json"
            response = requests.get(config_url)
            response.raise_for_status()
            
            with open(config_path, 'wb') as f:
                f.write(response.content)
            
            logger.info("Modelo descargado correctamente")
        
        # Generar audio
        logger.info("Sintetizando audio...")
        
        # Usar piper para generar
        voice = PiperVoice.load(str(model_path), config_file=str(config_path))
        
        # Generar WAV en memoria
        wav_bytes = io.BytesIO()
        voice.synthesize(texto, wav_bytes, length_scale=1.0/velocidad)
        
        # Guardar archivo
        output_path = self._get_output_path(".wav")
        with open(output_path, 'wb') as f:
            f.write(wav_bytes.getvalue())
        
        logger.info(f"Audio generado: {output_path}")
        return str(output_path)


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA STUD.I.A
# ═══════════════════════════════════════════════════════════════════════════════

def crear_modulo(parent_frame, root):
    """Crea el módulo embebido en STUD.I.A."""
    return AudioGeneratorGUI(root, embedded=True, parent_frame=parent_frame)


def main():
    """Punto de entrada standalone."""
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title(f"STUD.I.A Audio Generator v{VERSION}")
    root.geometry("1200x900")
    root.configure(fg_color=COLORS["bg_dark"])
    
    app = AudioGeneratorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
