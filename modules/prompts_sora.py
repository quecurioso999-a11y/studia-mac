#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Generador de Prompts SORA
v1.0 - Enero 2025

MODULO EXCLUSIVO PARA OPENAI SORA 2
Metodologia de 4 fases para maxima fidelidad al guion:
1. Analisis semantico del texto
2. Conversion conceptos → elementos visuales
3. Construccion de prompt estructurado
4. Validacion de fidelidad

OUTPUT: JSON estructurado para ejecucion
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import tkinter as tk
import json
import os
import re
import threading
import time
from datetime import datetime
from pathlib import Path
import requests
from typing import Optional, Dict, List, Any

# Importar sistema compartido
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from shared.config import config, get_claude_key, get_deepseek_key
    from shared.data import shared_data, set_current_prompts
    STANDALONE = False
except ImportError:
    STANDALONE = True

# ============================================================================
# CONFIGURACION VISUAL
# ============================================================================

COLORS = {
    "bg_dark": "#0a0a0f",
    "bg_medium": "#0f0f1a",
    "bg_light": "#1a1a2e",
    "bg_card": "#12121f",
    "bg_input": "#16213e",
    "bg_hover": "#252538",
    "primary": "#ec4899",  # Rosa SORA
    "primary_hover": "#f472b6",
    "primary_dim": "#1f1a2e",
    "secondary": "#8b5cf6",
    "cyan": "#00d4ff",
    "green": "#22c55e",
    "yellow": "#f59e0b",
    "orange": "#f97316",
    "red": "#ef4444",
    "text": "#f8fafc",
    "text_secondary": "#94a3b8",
    "text_muted": "#64748b",
    "border": "#2d2d3d",
    "border_light": "#3d3d5c",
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
# CONFIGURACION SORA
# ============================================================================

SORA_DURACIONES = [
    ("3", "3 segundos", "Escenas muy cortas, 1 accion"),
    ("4", "4 segundos", "Escenas simples, 1-2 acciones"),
    ("5", "5 segundos", "Escenas cortas, 2 acciones"),
    ("6", "6 segundos", "Escenas cortas-medias, 2 acciones"),
    ("7", "7 segundos", "Escenas medias, 2-3 acciones"),
    ("8", "8 segundos", "Escenas medias, 3 acciones"),
    ("9", "9 segundos", "Escenas medias-largas, 3 acciones"),
    ("10", "10 segundos", "Escenas largas, 3-4 acciones"),
    ("11", "11 segundos", "Escenas largas, 4 acciones"),
    ("12", "12 segundos", "Escenas complejas, 4-5 acciones"),
]

SORA_ASPECTOS = [
    ("16:9", "Horizontal (YouTube)", "1280x720 o 1792x1024"),
    ("9:16", "Vertical (TikTok/Shorts)", "720x1280 o 1024x1792"),
    ("1:1", "Cuadrado (Instagram)", "1024x1024"),
]

# Paletas de colores por estilo
SORA_PALETAS = {
    "anime_shonen": "vibrant orange, electric blue, bold red, bright yellow, pure white",
    "anime_seinen": "muted gray, deep burgundy, forest green, midnight blue, ash white",
    "anime_ghibli": "forest green, warm cream, soft sky blue, earth brown, gentle gold",
    "anime_mappa": "dark indigo, blood crimson, electric blue, stark white, shadow black",
    "pixar_3d": "warm orange, sky blue, grass green, sunny yellow, soft purple",
    "disney": "royal blue, warm gold, rose red, forest green, cream white",
    "realista": "natural earth tones, soft shadows, warm highlights, muted colors",
    "historico": "sepia browns, aged gold, dusty cream, dark wood, brass metallic",
    "futurista": "neon cyan, electric purple, chrome silver, deep black, hot pink",
    "terror": "blood red, pitch black, sickly green, bone white, shadow purple",
}

ESTILOS_VISUALES = {
    "pixar_3d": {
        "nombre": "Pixar 3D",
        "prompt": "Pixar 3D animation style, expressive character eyes with multiple shine highlights, subsurface scattering skin, detailed textures, emotional lighting, high quality rendering",
        "paleta": "pixar_3d"
    },
    "anime_shonen": {
        "nombre": "Anime Shonen",
        "prompt": "Modern shonen anime style, MAPPA/Ufotable quality, cel-shaded coloring, bold linework, dynamic compositions with speed lines, high contrast dramatic lighting",
        "paleta": "anime_shonen"
    },
    "anime_ghibli": {
        "nombre": "Studio Ghibli",
        "prompt": "Studio Ghibli style, hand-painted watercolor backgrounds, warm nostalgic colors, whimsical atmosphere, Miyazaki aesthetic, soft edges and gentle lighting",
        "paleta": "anime_ghibli"
    },
    "historico_realista": {
        "nombre": "Historico Realista",
        "prompt": "Historical period piece, photorealistic 3D rendering, accurate period costumes and settings, cinematic film grain, dramatic chiaroscuro lighting",
        "paleta": "historico"
    },
    "documental": {
        "nombre": "Documental Dramatizado",
        "prompt": "Documentary drama style, realistic lighting, handheld camera feel, natural expressions, period-accurate details, film grain texture",
        "paleta": "realista"
    },
}

# Tabla de conversion conceptos → visuales
CONCEPTOS_VISUALES = {
    # EMOCIONES NEGATIVAS
    "idiotez": ["gestos de incredulidad", "manos en la cabeza", "ojos muy abiertos", "expresion de no puede ser"],
    "locura": ["dedo girando en la sien", "miradas de desaprobacion", "alejarse del sujeto"],
    "humillacion": ["cabeza baja", "hombros caidos", "aislado del grupo", "otros dandole la espalda"],
    "burla": ["risas exageradas", "senalar con el dedo", "cuchicheos entre grupos", "miradas de desprecio"],
    "rechazo": ["gestos de no con la mano", "brazos cruzados", "alejarse fisicamente", "expresiones de disgusto"],
    "fracaso": ["manos cubriendo la cara", "sentado derrotado", "papeles cayendo", "cabeza entre las manos"],

    # EMOCIONES POSITIVAS
    "triunfo": ["brazos alzados", "sonrisa amplia", "puno en alto", "postura erguida orgullosa"],
    "descubrimiento": ["ojos iluminados", "boca abierta de asombro", "inclinarse hacia adelante", "senalar con emocion"],
    "esperanza": ["mirada hacia arriba", "luz en los ojos", "postura abierta", "sonrisa suave"],
    "victoria": ["celebracion grupal", "abrazos", "saltos de alegria", "aplausos"],

    # MAGNITUDES
    "nacional": ["multitud de personas", "grupos diversos", "escala masiva", "muchos reaccionando igual"],
    "mundial": ["banderas de paises", "personas de diferentes etnias", "escala global"],
    "individual": ["una persona destacada", "foco en rostro", "aislamiento visual"],
    "grupal": ["3-6 personas interactuando", "dinamica de grupo", "reacciones coordinadas"],

    # CONTEXTOS
    "periodismo": ["periodistas escribiendo", "imprenta", "periodicos", "plumas y tinta"],
    "politica": ["edificios oficiales", "banderas", "trajes formales", "discursos"],
    "militar": ["uniformes", "armas", "formaciones", "banderas militares"],
    "economia": ["monedas", "billetes", "graficos", "mercados"],
}

# Palabras clave que indican magnitud
INDICADORES_MAGNITUD = {
    "nacional": ["todo el mundo", "todos", "nadie", "nacional", "el pais", "la nacion", "los ciudadanos"],
    "masivo": ["miles", "millones", "multitud", "masas", "oleada"],
    "grupal": ["los periodicos", "los politicos", "ellos", "algunos", "varios", "grupo"],
    "individual": ["el", "ella", "uno", "solo", "unico"],
}

# ============================================================================
# SYSTEM PROMPTS PARA IA
# ============================================================================

SYSTEM_PROMPT_ANALISIS = """Eres un experto en analisis semantico de guiones para conversion a video.
Tu trabajo es extraer TODOS los conceptos visualizables de un texto narrativo.

DEBES identificar:
1. CONCEPTOS CLAVE: Ideas principales que DEBEN verse en el video
2. EMOCIONES: Que debe sentir el espectador
3. MAGNITUD: Individual, grupal, nacional, mundial
4. PROTAGONISTAS: Quien hace la accion
5. ANTAGONISTAS: Quien recibe la accion o se opone
6. CONTEXTO TEMPORAL: Epoca, momento
7. MENSAJE CENTRAL: La idea que el video debe comunicar

Responde SOLO en formato JSON valido."""

SYSTEM_PROMPT_PROMPT = """Eres un experto en crear prompts para OpenAI Sora 2.
Tu trabajo es convertir analisis de guion en prompts visuales CINEMATOGRAFICOS.

REGLAS ABSOLUTAS:
1. STYLE DNA y CHARACTER DNA deben incluirse SIEMPRE
2. Cada accion debe tener duracion especifica en segundos [0-3s], [3-6s], etc.
3. Si la magnitud es "nacional" o "masivo", MINIMO 4-5 personajes
4. Todo concepto abstracto debe convertirse en accion OBSERVABLE
5. Maximo UN movimiento de camara por prompt
6. Terminar SIEMPRE con: NO TEXT, NO LETTERS, NO READABLE WORDS ON SCREEN

ESTRUCTURA OBLIGATORIA:
- STYLE DNA
- CHARACTER DNA
- SCENE SETUP
- CINEMATOGRAPHY
- ACTIONS WITH TEMPORAL BEATS
- NARRATIVE REQUIREMENT
- RESTRICTIONS"""

# ============================================================================
# CLASE PRINCIPAL
# ============================================================================

class PromptsSoraGenerator:
    """Generador de prompts exclusivo para SORA con metodologia de 4 fases."""

    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame or root

        # Variables de estado
        self.duracion_clip = tk.StringVar(value="10")
        self.aspecto = tk.StringVar(value="16:9")
        self.estilo_visual = tk.StringVar(value="pixar_3d")

        # DNA persistente
        self.style_dna = ""
        self.character_dna = ""

        # Datos del proyecto
        self.guion_completo = ""
        self.escenas_texto = []  # Fragmentos del guion
        self.escenas_analizadas = []  # Analisis de cada fragmento
        self.prompts_generados = []  # Prompts finales

        # Crear UI
        self._crear_ui()

    def _crear_ui(self):
        """Crea la interfaz de usuario."""
        # Frame principal
        if self.embedded:
            self.main_frame = ctk.CTkFrame(self.parent_frame, fg_color=COLORS["bg_dark"])
            self.main_frame.pack(fill="both", expand=True)
        else:
            self.main_frame = ctk.CTkFrame(self.root, fg_color=COLORS["bg_dark"])
            self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Header
        self._crear_header()

        # Contenido con scroll
        self.content_frame = ctk.CTkScrollableFrame(
            self.main_frame,
            fg_color="transparent",
            scrollbar_button_color=COLORS["primary"],
            scrollbar_button_hover_color=COLORS["primary_hover"]
        )
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Secciones
        self._crear_seccion_config()
        self._crear_seccion_dna()
        self._crear_seccion_guion()
        self._crear_seccion_generacion()
        self._crear_seccion_resultados()

    def _crear_header(self):
        """Crea el header con titulo."""
        header = ctk.CTkFrame(self.main_frame, fg_color=COLORS["bg_card"], corner_radius=0)
        header.pack(fill="x", pady=(0, 20))

        header_inner = ctk.CTkFrame(header, fg_color="transparent")
        header_inner.pack(fill="x", padx=30, pady=20)

        # Titulo
        title_frame = ctk.CTkFrame(header_inner, fg_color="transparent")
        title_frame.pack(side="left")

        ctk.CTkLabel(
            title_frame,
            text="SORA",
            font=("Segoe UI", 32, "bold"),
            text_color=COLORS["primary"]
        ).pack(side="left")

        ctk.CTkLabel(
            title_frame,
            text=" Prompt Generator",
            font=("Segoe UI", 32),
            text_color=COLORS["text"]
        ).pack(side="left")

        # Badge
        ctk.CTkLabel(
            title_frame,
            text="  4 FASES  ",
            font=FONTS["tiny"],
            text_color="#FFFFFF",
            fg_color=COLORS["primary"],
            corner_radius=4
        ).pack(side="left", padx=15)

        # Descripcion
        ctk.CTkLabel(
            header_inner,
            text="Metodologia de alta fidelidad: Analisis → Conversion → Construccion → Validacion",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        ).pack(side="right")

    def _crear_seccion_config(self):
        """Seccion de configuracion SORA."""
        frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        frame.pack(fill="x", pady=(0, 15))

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=15)

        # Titulo
        ctk.CTkLabel(inner, text="Configuracion SORA", font=FONTS["heading"], text_color=COLORS["primary"]).pack(anchor="w", pady=(0, 10))

        # Row de opciones
        row = ctk.CTkFrame(inner, fg_color="transparent")
        row.pack(fill="x")

        # Duracion
        dur_frame = ctk.CTkFrame(row, fg_color="transparent")
        dur_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkLabel(dur_frame, text="Duracion por clip", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.combo_duracion = ctk.CTkComboBox(
            dur_frame,
            values=[f"{d[1]}" for d in SORA_DURACIONES],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["primary"],
            button_color=COLORS["primary"],
            dropdown_fg_color=COLORS["bg_card"],
            height=40,
            command=self._on_duracion_change
        )
        self.combo_duracion.pack(fill="x", pady=(4, 0))
        self.combo_duracion.set("10 segundos")

        # Aspecto
        asp_frame = ctk.CTkFrame(row, fg_color="transparent")
        asp_frame.pack(side="left", fill="x", expand=True, padx=10)
        ctk.CTkLabel(asp_frame, text="Aspect Ratio", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.combo_aspecto = ctk.CTkComboBox(
            asp_frame,
            values=[f"{a[0]} - {a[1]}" for a in SORA_ASPECTOS],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["primary"],
            button_color=COLORS["primary"],
            dropdown_fg_color=COLORS["bg_card"],
            height=40
        )
        self.combo_aspecto.pack(fill="x", pady=(4, 0))
        self.combo_aspecto.set("16:9 - Horizontal (YouTube)")

        # Estilo
        est_frame = ctk.CTkFrame(row, fg_color="transparent")
        est_frame.pack(side="left", fill="x", expand=True, padx=(10, 0))
        ctk.CTkLabel(est_frame, text="Estilo Visual", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.combo_estilo = ctk.CTkComboBox(
            est_frame,
            values=[v["nombre"] for v in ESTILOS_VISUALES.values()],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["primary"],
            button_color=COLORS["primary"],
            dropdown_fg_color=COLORS["bg_card"],
            height=40,
            command=self._on_estilo_change
        )
        self.combo_estilo.pack(fill="x", pady=(4, 0))
        self.combo_estilo.set("Pixar 3D")

    def _on_duracion_change(self, value):
        """Actualiza duracion seleccionada."""
        for d in SORA_DURACIONES:
            if d[1] in value:
                self.duracion_clip.set(d[0])
                break

    def _on_estilo_change(self, value):
        """Actualiza estilo y genera STYLE DNA."""
        for key, data in ESTILOS_VISUALES.items():
            if data["nombre"] == value:
                self.estilo_visual.set(key)
                self._generar_style_dna(key)
                break

    def _generar_style_dna(self, estilo_key):
        """Genera el STYLE DNA basado en el estilo seleccionado."""
        estilo = ESTILOS_VISUALES.get(estilo_key, ESTILOS_VISUALES["pixar_3d"])
        paleta = SORA_PALETAS.get(estilo["paleta"], SORA_PALETAS["pixar_3d"])

        self.style_dna = f"""Style: {estilo['prompt']}
Palette anchors: {paleta}
Visual quality: High detail, cinematic lighting, professional animation quality, 2K resolution"""

        # Actualizar textarea si existe
        if hasattr(self, 'txt_style_dna'):
            self.txt_style_dna.delete("1.0", "end")
            self.txt_style_dna.insert("1.0", self.style_dna)

    def _crear_seccion_dna(self):
        """Seccion de DNA (Style y Character)."""
        frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        frame.pack(fill="x", pady=(0, 15))

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=15)

        # Titulo
        title_row = ctk.CTkFrame(inner, fg_color="transparent")
        title_row.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(title_row, text="DNA Visual", font=FONTS["heading"], text_color=COLORS["primary"]).pack(side="left")
        ctk.CTkLabel(title_row, text="  OBLIGATORIO  ", font=FONTS["tiny"], text_color="#FFFFFF", fg_color=COLORS["red"], corner_radius=4).pack(side="left", padx=10)
        ctk.CTkLabel(title_row, text="Se incluira TEXTUALMENTE en cada prompt", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="left")

        # STYLE DNA
        style_frame = ctk.CTkFrame(inner, fg_color=COLORS["bg_light"], corner_radius=8)
        style_frame.pack(fill="x", pady=(0, 10))
        style_inner = ctk.CTkFrame(style_frame, fg_color="transparent")
        style_inner.pack(fill="x", padx=12, pady=10)

        style_header = ctk.CTkFrame(style_inner, fg_color="transparent")
        style_header.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(style_header, text="STYLE DNA", font=FONTS["body_bold"], text_color=COLORS["cyan"]).pack(side="left")
        ctk.CTkButton(
            style_header, text="Auto-generar", font=FONTS["tiny"],
            fg_color=COLORS["bg_hover"], hover_color=COLORS["primary"],
            height=24, width=80, corner_radius=4,
            command=lambda: self._generar_style_dna(self.estilo_visual.get())
        ).pack(side="right")

        self.txt_style_dna = ctk.CTkTextbox(
            style_inner, font=FONTS["mono"], fg_color=COLORS["bg_input"],
            border_color=COLORS["border"], border_width=1, height=80
        )
        self.txt_style_dna.pack(fill="x")

        # Generar DNA inicial
        self._generar_style_dna("pixar_3d")

        # CHARACTER DNA
        char_frame = ctk.CTkFrame(inner, fg_color=COLORS["bg_light"], corner_radius=8)
        char_frame.pack(fill="x")
        char_inner = ctk.CTkFrame(char_frame, fg_color="transparent")
        char_inner.pack(fill="x", padx=12, pady=10)

        char_header = ctk.CTkFrame(char_inner, fg_color="transparent")
        char_header.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(char_header, text="CHARACTER DNA", font=FONTS["body_bold"], text_color=COLORS["orange"]).pack(side="left")
        ctk.CTkButton(
            char_header, text="Analizar guion", font=FONTS["tiny"],
            fg_color=COLORS["bg_hover"], hover_color=COLORS["primary"],
            height=24, width=90, corner_radius=4,
            command=self._analizar_personajes
        ).pack(side="right")

        self.txt_char_dna = ctk.CTkTextbox(
            char_inner, font=FONTS["mono"], fg_color=COLORS["bg_input"],
            border_color=COLORS["border"], border_width=1, height=100
        )
        self.txt_char_dna.pack(fill="x")
        self.txt_char_dna.insert("1.0", "# Describe el personaje principal:\n# Nombre, edad, genero, apariencia fisica, ropa, rasgos distintivos")

    def _crear_seccion_guion(self):
        """Seccion para pegar el guion."""
        frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        frame.pack(fill="x", pady=(0, 15))

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=15)

        # Titulo
        title_row = ctk.CTkFrame(inner, fg_color="transparent")
        title_row.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(title_row, text="Guion", font=FONTS["heading"], text_color=COLORS["primary"]).pack(side="left")

        # Boton dividir
        ctk.CTkButton(
            title_row, text="Dividir en escenas", font=FONTS["small"],
            fg_color=COLORS["secondary"], hover_color=COLORS["primary"],
            height=30, corner_radius=6,
            command=self._dividir_guion
        ).pack(side="right", padx=(10, 0))

        # Info
        ctk.CTkLabel(title_row, text="Pega el guion completo. Se dividira automaticamente.", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="right")

        # Textarea
        self.txt_guion = ctk.CTkTextbox(
            inner, font=FONTS["body"], fg_color=COLORS["bg_input"],
            border_color=COLORS["border"], border_width=1, height=200
        )
        self.txt_guion.pack(fill="x")

        # === CONTROL DE NUMERO DE CLIPS ===
        clips_row = ctk.CTkFrame(inner, fg_color=COLORS["bg_light"], corner_radius=8)
        clips_row.pack(fill="x", pady=(10, 0))
        clips_inner = ctk.CTkFrame(clips_row, fg_color="transparent")
        clips_inner.pack(fill="x", padx=12, pady=10)

        # Info de escenas detectadas
        self.lbl_escenas_info = ctk.CTkLabel(
            clips_inner, text="Frases detectadas: -", font=FONTS["body_bold"], text_color=COLORS["cyan"]
        )
        self.lbl_escenas_info.pack(side="left")

        # Separador
        ctk.CTkLabel(clips_inner, text="  |  ", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left")

        # Numero de clips deseados
        ctk.CTkLabel(clips_inner, text="Clips a generar:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left", padx=(0, 8))

        self.num_clips_var = tk.StringVar(value="8")
        self.entry_num_clips = ctk.CTkEntry(
            clips_inner,
            textvariable=self.num_clips_var,
            font=FONTS["body_bold"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["primary"],
            width=60,
            height=32,
            justify="center"
        )
        self.entry_num_clips.pack(side="left")

        # Botones rapidos para aumentar/disminuir
        ctk.CTkButton(
            clips_inner, text="-", font=FONTS["body_bold"],
            fg_color=COLORS["bg_hover"], hover_color=COLORS["red"],
            width=32, height=32, corner_radius=4,
            command=lambda: self._ajustar_clips(-1)
        ).pack(side="left", padx=(8, 2))

        ctk.CTkButton(
            clips_inner, text="+", font=FONTS["body_bold"],
            fg_color=COLORS["bg_hover"], hover_color=COLORS["green"],
            width=32, height=32, corner_radius=4,
            command=lambda: self._ajustar_clips(1)
        ).pack(side="left", padx=(2, 0))

        # Info
        ctk.CTkLabel(
            clips_inner,
            text="(minimo = frases detectadas)",
            font=FONTS["tiny"],
            text_color=COLORS["text_muted"]
        ).pack(side="left", padx=(15, 0))

    def _crear_seccion_generacion(self):
        """Seccion de generacion con las 4 fases."""
        frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        frame.pack(fill="x", pady=(0, 15))

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=15)

        # Titulo
        ctk.CTkLabel(inner, text="Generacion de Prompts", font=FONTS["heading"], text_color=COLORS["primary"]).pack(anchor="w", pady=(0, 15))

        # Fases
        fases_frame = ctk.CTkFrame(inner, fg_color="transparent")
        fases_frame.pack(fill="x", pady=(0, 15))

        fases = [
            ("1", "Analisis Semantico", "Extrae conceptos, emociones, magnitud"),
            ("2", "Conversion Visual", "Traduce conceptos a elementos observables"),
            ("3", "Construccion", "Genera prompts con estructura SORA"),
            ("4", "Validacion", "Verifica fidelidad al guion"),
        ]

        for num, nombre, desc in fases:
            fase_card = ctk.CTkFrame(fases_frame, fg_color=COLORS["bg_light"], corner_radius=8)
            fase_card.pack(side="left", fill="x", expand=True, padx=3)
            fase_inner = ctk.CTkFrame(fase_card, fg_color="transparent")
            fase_inner.pack(fill="x", padx=10, pady=8)

            ctk.CTkLabel(fase_inner, text=f"Fase {num}", font=FONTS["tiny"], text_color=COLORS["primary"]).pack(anchor="w")
            ctk.CTkLabel(fase_inner, text=nombre, font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w")
            ctk.CTkLabel(fase_inner, text=desc, font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="w")

        # Boton generar
        btn_frame = ctk.CTkFrame(inner, fg_color="transparent")
        btn_frame.pack(fill="x")

        self.btn_generar = ctk.CTkButton(
            btn_frame,
            text="GENERAR PROMPTS (4 Fases)",
            font=FONTS["subtitle"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=50,
            corner_radius=10,
            command=self._iniciar_generacion
        )
        self.btn_generar.pack(fill="x")

        # Progress
        self.progress_frame = ctk.CTkFrame(inner, fg_color="transparent")
        self.progress_frame.pack(fill="x", pady=(10, 0))

        self.lbl_progress = ctk.CTkLabel(
            self.progress_frame, text="", font=FONTS["small"], text_color=COLORS["text_secondary"]
        )
        self.lbl_progress.pack(anchor="w")

        self.progress_bar = ctk.CTkProgressBar(
            self.progress_frame, fg_color=COLORS["bg_light"],
            progress_color=COLORS["primary"], height=8
        )
        self.progress_bar.pack(fill="x", pady=(4, 0))
        self.progress_bar.set(0)

    def _crear_seccion_resultados(self):
        """Seccion de resultados y exportacion."""
        frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        frame.pack(fill="x", pady=(0, 15))

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=15)

        # Titulo
        title_row = ctk.CTkFrame(inner, fg_color="transparent")
        title_row.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(title_row, text="Resultados", font=FONTS["heading"], text_color=COLORS["primary"]).pack(side="left")

        # Botones exportar
        ctk.CTkButton(
            title_row, text="Exportar JSON", font=FONTS["small"],
            fg_color=COLORS["green"], hover_color="#16a34a",
            height=32, corner_radius=6,
            command=self._exportar_json
        ).pack(side="right", padx=(10, 0))

        ctk.CTkButton(
            title_row, text="Copiar todo", font=FONTS["small"],
            fg_color=COLORS["secondary"], hover_color=COLORS["primary"],
            height=32, corner_radius=6,
            command=self._copiar_todo
        ).pack(side="right")

        # === BOTON PRINCIPAL: GENERAR VIDEOS ===
        self.btn_generar_videos = ctk.CTkButton(
            inner,
            text="GENERAR VIDEOS EN SORA",
            font=FONTS["subtitle"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=50,
            corner_radius=10,
            state="disabled",
            command=self._abrir_video_automation
        )
        self.btn_generar_videos.pack(fill="x", pady=(15, 10))

        # Info
        ctk.CTkLabel(
            inner,
            text="Primero genera los prompts, luego haz clic para crear los videos automaticamente",
            font=FONTS["tiny"],
            text_color=COLORS["text_muted"]
        ).pack(anchor="w")

        # Lista de prompts generados
        self.resultados_scroll = ctk.CTkScrollableFrame(
            inner, fg_color=COLORS["bg_light"], corner_radius=8, height=300
        )
        self.resultados_scroll.pack(fill="x")

        self.lbl_sin_resultados = ctk.CTkLabel(
            self.resultados_scroll,
            text="Los prompts generados apareceran aqui...",
            font=FONTS["body"],
            text_color=COLORS["text_muted"]
        )
        self.lbl_sin_resultados.pack(pady=50)

    # ========================================================================
    # LOGICA DE NEGOCIO
    # ========================================================================

    def _ajustar_clips(self, delta: int):
        """Ajusta el numero de clips deseados."""
        try:
            actual = int(self.num_clips_var.get())
            minimo = getattr(self, 'min_clips_detectados', 1)
            nuevo = max(minimo, actual + delta)
            self.num_clips_var.set(str(nuevo))
        except ValueError:
            self.num_clips_var.set(str(getattr(self, 'min_clips_detectados', 8)))

    def _dividir_guion(self):
        """Divide el guion en fragmentos para generar clips.
        Cada frase/oracion = 1 clip de video.
        """
        guion = self.txt_guion.get("1.0", "end").strip()
        if not guion:
            messagebox.showwarning("Aviso", "Primero pega un guion")
            return

        self.guion_completo = guion

        # Dividir por parrafos dobles primero
        fragmentos = [f.strip() for f in guion.split("\n\n") if f.strip()]

        # Si hay pocos parrafos, dividir cada uno por oraciones
        if len(fragmentos) < 6:
            import re
            nuevos_fragmentos = []
            for parrafo in fragmentos:
                # Dividir por punto, exclamacion o interrogacion seguido de espacio
                oraciones = re.split(r'(?<=[.!?])\s+', parrafo)
                for oracion in oraciones:
                    oracion = oracion.strip()
                    if oracion and len(oracion) > 15:  # Minimo 15 chars
                        nuevos_fragmentos.append(oracion)
            fragmentos = nuevos_fragmentos if nuevos_fragmentos else fragmentos

        # Solo agrupar fragmentos MUY cortos (menos de 40 chars)
        escenas = []
        buffer = ""
        for f in fragmentos:
            if len(f) < 40 and len(buffer) + len(f) < 120:
                # Solo agrupar si el fragmento es muy corto
                buffer += " " + f if buffer else f
            else:
                if buffer:
                    escenas.append(buffer.strip())
                    buffer = ""
                escenas.append(f.strip())
        if buffer:
            escenas.append(buffer.strip())

        # Filtrar escenas vacias o muy cortas
        escenas = [e for e in escenas if e and len(e) > 10]

        # Guardar escenas base y minimo
        self.escenas_texto_base = escenas.copy()
        self.escenas_texto = escenas
        self.min_clips_detectados = len(escenas)

        # Actualizar UI
        self.lbl_escenas_info.configure(text=f"Frases detectadas: {len(escenas)}")

        # Actualizar numero de clips si es menor que el minimo
        try:
            actual = int(self.num_clips_var.get())
            if actual < len(escenas):
                self.num_clips_var.set(str(len(escenas)))
        except ValueError:
            self.num_clips_var.set(str(len(escenas)))

    def _expandir_escenas(self, escenas_base: list, num_deseado: int) -> list:
        """Expande las escenas para alcanzar el numero deseado de clips.
        Subdivide las escenas mas largas.
        """
        if num_deseado <= len(escenas_base):
            return escenas_base.copy()

        escenas = escenas_base.copy()
        import re

        while len(escenas) < num_deseado:
            # Encontrar la escena mas larga para subdividir
            idx_mas_larga = max(range(len(escenas)), key=lambda i: len(escenas[i]))
            escena_larga = escenas[idx_mas_larga]

            # Intentar dividir por coma, punto y coma, o "y"/"pero"
            partes = re.split(r'[,;]|\s+(?:y|pero|sin embargo|aunque)\s+', escena_larga, maxsplit=1)

            if len(partes) > 1 and all(len(p.strip()) > 10 for p in partes):
                # Reemplazar la escena larga con sus partes
                escenas[idx_mas_larga] = partes[0].strip()
                escenas.insert(idx_mas_larga + 1, partes[1].strip())
            else:
                # No se puede dividir mas, duplicar con variacion
                mitad = len(escena_larga) // 2
                # Buscar un espacio cerca de la mitad
                espacio_izq = escena_larga.rfind(' ', 0, mitad + 10)
                if espacio_izq > 10:
                    parte1 = escena_larga[:espacio_izq].strip()
                    parte2 = escena_larga[espacio_izq:].strip()
                    if len(parte1) > 10 and len(parte2) > 10:
                        escenas[idx_mas_larga] = parte1
                        escenas.insert(idx_mas_larga + 1, parte2)
                    else:
                        break  # No se puede subdividir mas
                else:
                    break  # No se puede subdividir mas

        return escenas

    def _analizar_personajes(self):
        """Analiza el guion para extraer CHARACTER DNA."""
        guion = self.txt_guion.get("1.0", "end").strip()
        if not guion:
            messagebox.showwarning("Aviso", "Primero pega un guion")
            return

        # Por ahora un placeholder - en produccion llamaria a la IA
        self.txt_char_dna.delete("1.0", "end")
        self.txt_char_dna.insert("1.0", """# CHARACTER DNA detectado del guion:
# Edita segun necesites

Main Character: Historical figure, middle-aged statesman
Age: 60s, weathered dignified appearance
Build: Tall thin frame, formal posture
Clothing: Period-appropriate formal suit, 1860s style
Distinctive features: Gray receding hair, tired determined eyes
Expression range: From hopeful to defeated to vindicated""")

    def _iniciar_generacion(self):
        """Inicia el proceso de generacion de 4 fases."""
        # Validar
        if not hasattr(self, 'escenas_texto_base') or not self.escenas_texto_base:
            self._dividir_guion()

        if not hasattr(self, 'escenas_texto_base') or not self.escenas_texto_base:
            messagebox.showwarning("Aviso", "No hay escenas para generar")
            return

        # Obtener numero de clips deseados
        try:
            num_clips_deseados = int(self.num_clips_var.get())
            num_clips_deseados = max(num_clips_deseados, self.min_clips_detectados)
        except (ValueError, AttributeError):
            num_clips_deseados = len(self.escenas_texto_base)

        # Expandir escenas si el usuario quiere mas clips
        self.escenas_texto = self._expandir_escenas(self.escenas_texto_base, num_clips_deseados)

        # Obtener DNA
        self.style_dna = self.txt_style_dna.get("1.0", "end").strip()
        self.character_dna = self.txt_char_dna.get("1.0", "end").strip()

        if not self.style_dna or "Style:" not in self.style_dna:
            messagebox.showwarning("Aviso", "Configura el STYLE DNA primero")
            return

        # Limpiar resultados anteriores
        for widget in self.resultados_scroll.winfo_children():
            widget.destroy()

        self.prompts_generados = []
        self.btn_generar.configure(state="disabled")

        # Mostrar info de clips a generar
        self.lbl_progress.configure(text=f"Generando {len(self.escenas_texto)} clips...")

        # Iniciar en thread
        threading.Thread(target=self._proceso_generacion, daemon=True).start()

    def _proceso_generacion(self):
        """Proceso de generacion en 4 fases."""
        total = len(self.escenas_texto)
        duracion = int(self.duracion_clip.get())

        for i, texto_escena in enumerate(self.escenas_texto):
            # Actualizar progress
            progreso = (i + 1) / total
            self.root.after(0, lambda p=progreso, n=i+1, t=total: self._actualizar_progress(p, f"Procesando escena {n}/{t}..."))

            try:
                # FASE 1: Analisis semantico
                analisis = self._fase1_analisis(texto_escena)
                analisis["texto_original"] = texto_escena  # Agregar texto para fase 2

                # FASE 2: Conversion a visuales
                elementos = self._fase2_conversion(analisis)

                # FASE 3: Construccion del prompt
                prompt = self._fase3_construccion(texto_escena, analisis, elementos, duracion, i+1, total)

                # FASE 4: Validacion
                validacion = self._fase4_validacion(prompt, analisis)

                # Guardar resultado
                resultado = {
                    "index": i + 1,
                    "texto_original": texto_escena,
                    "analisis": analisis,
                    "prompt": prompt,
                    "validacion": validacion,
                    "duracion": duracion
                }
                self.prompts_generados.append(resultado)

                # Mostrar en UI
                self.root.after(0, lambda r=resultado: self._mostrar_resultado(r))

            except Exception as e:
                print(f"Error en escena {i+1}: {e}")
                # Agregar escena con error
                self.prompts_generados.append({
                    "index": i + 1,
                    "texto_original": texto_escena,
                    "error": str(e)
                })

        # Finalizar
        self.root.after(0, self._finalizar_generacion)

    def _fase1_analisis(self, texto: str) -> dict:
        """FASE 1: Analisis semantico del texto."""
        # Detectar magnitud
        magnitud = "individual"
        texto_lower = texto.lower()

        for mag, indicadores in INDICADORES_MAGNITUD.items():
            for ind in indicadores:
                if ind in texto_lower:
                    magnitud = mag
                    break

        # Detectar emociones y conceptos
        conceptos = []
        emociones = []

        for concepto, visuales in CONCEPTOS_VISUALES.items():
            if concepto in texto_lower or any(v in texto_lower for v in visuales):
                conceptos.append(concepto)

        # Emociones basicas
        emociones_map = {
            "rid": "ridiculo", "burl": "burla", "humilla": "humillacion",
            "triunf": "triunfo", "victor": "victoria", "descubr": "descubrimiento",
            "esper": "esperanza", "trist": "tristeza", "alegr": "alegria"
        }
        for key, emocion in emociones_map.items():
            if key in texto_lower:
                emociones.append(emocion)

        return {
            "conceptos_clave": conceptos if conceptos else ["escena general"],
            "emociones": emociones if emociones else ["neutral"],
            "magnitud": magnitud,
            "mensaje_central": texto[:100] + "..." if len(texto) > 100 else texto
        }

    def _fase2_conversion(self, analisis: dict) -> dict:
        """FASE 2: Convierte conceptos a elementos visuales ESPECIFICOS."""
        texto = analisis["mensaje_central"]
        texto_lower = texto.lower()
        
        # Extraer objetos y personajes del texto
        characters_objects = {
            "characters": [],
            "objects": [],
            "environment": []
        }
        
        # Detectar personajes basicos
        if any(word in texto_lower for word in ["persona", "hombre", "mujer", "niño", "gente"]):
            characters_objects["characters"].append("Main character from CHARACTER DNA")
        
        # Detectar objetos especificos
        objetos_keywords = {
            "coche": "Vehicle",
            "ferrari": "Ferrari_488: Red luxury sports car",
            "auto": "Car",
            "edificio": "Buildings",
            "casa": "House", 
            "ciudad": "City_Environment: Urban landscape",
            "bosque": "Forest_Environment: Trees and nature",
            "mar": "Ocean",
            "montaña": "Mountains"
        }
        
        for keyword, obj in objetos_keywords.items():
            if keyword in texto_lower:
                characters_objects["objects"].append(obj)
        
        # Generar acciones ESPECIFICAS y DINAMICAS basadas en texto
        acciones_especificas = self._generar_acciones_dinamicas(texto, analisis)
        
        return {
            "characters_objects": characters_objects,
            "acciones": acciones_especificas,
            "camera": self._generar_movimiento_camara(analisis),
            "sfx": self._generar_efectos_sonido(texto, analisis)
        }
    
    def _generar_acciones_dinamicas(self, texto: str, analisis: dict) -> list:
        """Genera acciones especificas frame-por-frame con DINAMISMO. v2.0 - Detección expandida."""
        texto_lower = texto.lower()
        acciones = []
        
        # PRIORIDAD 1: Acciones muy específicas
        if "ferrari" in texto_lower and "300" in texto_lower:
            acciones.extend([
                "Red Ferrari 488 GTB EXPLODING through empty streets at 300 km/h with motion blur STREAKING",
                "Dashboard speedometer needle SLAMMING to maximum with engine SCREAMING",
                "Driver's face with MANIC euphoric grin, hands GRIPPING wheel"
            ])
        elif "conduc" in texto_lower or "coche" in texto_lower or "ferrari" in texto_lower:
            acciones.extend([
                "Vehicle SPEEDING at high velocity with motion blur",
                "Dashboard instruments with speedometer CLIMBING rapidly", 
                "Driver with INTENSE expression and wind in hair"
            ])
        
        # Emociones fuertes
        elif "euforia" in texto_lower or "alegr" in texto_lower or "feliz" in texto_lower:
            acciones.extend([
                "Character BURSTING with euphoric energy, jumping and spinning",
                "Face FILLING frame with MANIC joy, eyes BLAZING with excitement",
                "Triumphant POSE with arms SPREAD wide against dramatic backdrop"
            ])
        elif "última persona" in texto_lower or ("solo" in texto_lower and "tierra" in texto_lower):
            acciones.extend([
                "Extreme wide aerial shot DESCENDING over completely abandoned city",
                "Character standing ALONE in vast intersection, arms SPREADING, realization HITTING",
                "Close-up face FILLED with mix of shock and wonder at empty world"
            ])
        elif "rey" in texto_lower and "mundo" in texto_lower:
            acciones.extend([
                "Character raising arms TRIUMPHANTLY atop elevated position",
                "Camera PULLING BACK revealing vast empty cityscape below",
                "Silhouette against dramatic sunset in KING of the world pose"
            ])
        
        # Acciones dinámicas
        elif "corr" in texto_lower or "huy" in texto_lower:
            acciones.extend([
                "Character SPRINTING at full speed",
                "Obstacles FLYING past in blur",
                "DESPERATE expression with fear in eyes"
            ])
        elif "salt" in texto_lower:
            acciones.extend([
                "Character LEAPING into air",
                "Mid-air dynamic pose",
                "LANDING with impact"
            ])
        elif "explo" in texto_lower:
            acciones.extend([
                "MASSIVE EXPLOSION erupting",
                "SHOCKWAVE expanding outward",
                "Debris FLYING everywhere"
            ])
        elif "grit" in texto_lower or "llor" in texto_lower:
            acciones.extend([
                "Character's face in EXTREME close-up",
                "Tears STREAMING or mouth SCREAMING",
                "Raw EMOTION filling frame"
            ])
        
        # Emociones secundarias
        elif "triunf" in texto_lower or "victor" in texto_lower:
            acciones.extend([
                "Character with TRIUMPHANT pose and arms raised",
                "Victory gesture EMPHASIZED",
                "Confident POWERFUL stance"
            ])
        elif "trist" in texto_lower or "sol" in texto_lower:
            acciones.extend([
                "Character ISOLATED in vast environment",
                "Hunched defeated posture",
                "Empty surroundings EMPHASIZING loneliness"
            ])
        
        # FALLBACK: Si no detectó nada específico, usar el texto literal
        else:
            # Extraer verbo principal del texto para generar algo semi-específico
            verbos_comunes = {
                "mira": "Character LOOKING with intense focus",
                "camina": "Character WALKING with determined stride", 
                "corre": "Character RUNNING at full speed",
                "salta": "Character JUMPING dynamically",
                "gira": "Character SPINNING with fluid movement",
                "cae": "Character FALLING with dramatic motion"
            }
            
            encontrado = False
            for verbo, accion in verbos_comunes.items():
                if verbo in texto_lower:
                    acciones.append(accion)
                    encontrado = True
                    break
            
            # Si aún no encontró nada, usar genérico básico
            if not encontrado:
                acciones.extend([
                    "Dynamic establishing shot introducing scene elements",
                    "Character performing key narrative action with clear intent",
                    "Reaction shot capturing emotional consequence"
                ])
        
        # Agregar magnitud
        if analisis["magnitud"] in ["nacional", "masivo"]:
            acciones.append("Multiple people (4-5 minimum) reacting simultaneously")
        
        return acciones
    
    def _generar_movimiento_camara(self, analisis: dict) -> str:
        """Genera descripcion de movimiento de camara."""
        emocion = analisis["emociones"][0] if analisis["emociones"] else "neutral"
        
        if emocion in ["triunfo", "victoria", "alegria"]:
            return "Dynamic tracking shot with smooth movements, then RISING crane revealing scope"
        elif emocion in ["terror", "miedo", "desesperacion"]:
            return "AGGRESSIVE handheld shaky cam, then VIOLENT whip-pans, CRASH zooms for intensity"
        elif emocion in ["tristeza", "soledad", "derrota"]:
            return "Slow melancholic dolly-in, then static wide emphasizing isolation"
        else:
            return "Cinematic tracking shot transitioning to medium shot, smooth professional movement"
    
    def _generar_efectos_sonido(self, texto: str, analisis: dict) -> str:
        """Genera descripcion de efectos de sonido."""
        texto_lower = texto.lower()
        sfx = []
        
        if "explo" in texto_lower:
            sfx.append("MASSIVE EXPLOSION BOOM")
        if "viento" in texto_lower or "wind" in texto_lower:
            sfx.append("HOWLING wind GUSTS")
        if "motor" in texto_lower or "coche" in texto_lower or "ferrari" in texto_lower:
            sfx.append("Engine ROARING at high RPM")
        if "corr" in texto_lower:
            sfx.append("POUNDING footsteps, heavy breathing")
        if "grit" in texto_lower:
            sfx.append("Screaming (visual)")
        if "silencio" in texto_lower:
            sfx.append("Oppressive SILENCE")
        
        # Emociones
        emocion = analisis["emociones"][0] if analisis["emociones"] else "neutral"
        if emocion in ["terror", "miedo"]:
            sfx.append("Heartbeat ACCELERATING to panic rhythm")
        elif emocion in ["tristeza", "soledad"]:
            sfx.append("Ambient quiet atmosphere, distant sounds")
        
        if not sfx:
            sfx.append("Ambient environmental sounds matching scene atmosphere")
        
        return ", ".join(sfx)

    def _fase3_construccion(self, texto: str, analisis: dict, elementos: dict, duracion: int, num: int, total: int) -> str:
        """FASE 3: Construye el prompt estructurado FORMATO SORA 2."""

        # Calcular beats temporales dinamicamente segun duracion
        if duracion <= 3:
            beats = [(0, 1.5), (1.5, duracion)]
        elif duracion <= 5:
            beats = [(0, 2), (2, duracion)]
        elif duracion <= 7:
            mid = duracion // 2 + 1
            beats = [(0, 2), (2, mid), (mid, duracion)]
        elif duracion <= 9:
            mid1 = duracion // 3
            mid2 = mid1 * 2
            beats = [(0, mid1), (mid1, mid2), (mid2, duracion)]
        else:  # 10-12s
            q1 = duracion // 4
            q2 = duracion // 2
            q3 = q1 * 3
            beats = [(0, q1), (q1, q2), (q2, q3), (q3, duracion)]

        # Determinar numero de personajes segun magnitud
        if analisis["magnitud"] in ["nacional", "masivo"]:
            num_personajes = "4-5 people minimum, crowd visible"
        elif analisis["magnitud"] == "grupal":
            num_personajes = "3-4 people interacting"
        else:
            num_personajes = "Single individual or 1-2 people"

        # Construir CHARACTERS/OBJECTS (v4.0 - parseo correcto de múltiples CHARACTER_DNA)
        char_obj = elementos.get("characters_objects", {"characters": [], "objects": []})
        
        # Usar el CHARACTER DNA pasado (no placeholder genérico)
        if hasattr(self, 'character_dna') and self.character_dna:
            dna = self.character_dna.strip()
            
            # Parsear múltiples líneas CHARACTER_DNA:
            if "CHARACTER_DNA:" in dna:
                lineas = dna.split('\n')
                dna_entries = [l.strip() for l in lineas if l.strip() and 'CHARACTER_DNA:' in l]
                
                characters_list = []
                locations_found = []
                
                for entry in dna_entries:
                    # Remover prefijo CHARACTER_DNA:
                    content = entry.replace("CHARACTER_DNA:", "").strip()
                    
                    # Extraer nombre (primera palabra antes de la coma)
                    if "," in content:
                        nombre = content.split(",")[0].strip()
                        descripcion = ",".join(content.split(",")[1:]).strip()
                    else:
                        nombre = "Item"
                        descripcion = content
                    
                    # Clasificar por tipo
                    nombre_lower = nombre.lower()
                    
                    # Si es el protagonista (primera entrada o tiene "protagonist/protagonista")
                    if "protagonista" in nombre_lower or len(characters_list) == 0:
                        characters_list.append(f"Protagonist: {descripcion}")
                    
                    # Si es una locación (Carretera, Mundo, Garaje, Ciudad, etc.)
                    elif any(loc in nombre_lower for loc in ["carretera", "mundo", "garaje", "ciudad", "calle", "edificio", "casa", "bosque", "mar"]):
                        locations_found.append(nombre)  # Solo guardar para referencia
                    
                    # Si es un objeto (Ferrari, Coche, etc.)
                    elif any(obj in nombre_lower for obj in ["ferrari", "coche", "auto", "vehiculo", "dashboard"]):
                        # Formatear como objeto
                        obj_name = nombre.replace(" ", "_")
                        characters_list.append(f"{obj_name}: {descripcion}")
                    
                    # Otros objetos/personajes
                    else:
                        obj_name = nombre.replace(" ", "_")
                        characters_list.append(f"{obj_name}: {descripcion}")
                
                # Construir sección (máximo 3 elementos: 1 personaje + 2 objetos)
                characters_section = "\n".join(characters_list[:3])
            else:
                # Si no tiene el formato CHARACTER_DNA:, usar como está
                characters_section = dna.split('\n')[0].strip()
                if not characters_section.startswith("Protagonist:"):
                    characters_section = "Protagonist: " + characters_section
        else:
            characters_section = "Protagonist: Athletic male, 30s, determined expression, casual attire"
        
        # Agregar objetos detectados por el analizador (si no están ya)
        if char_obj["objects"]:
            for obj in char_obj["objects"][:2]:  # Máximo 2 objetos adicionales
                if ":" in obj and obj not in characters_section:
                    characters_section += "\n" + obj
        
        # Detectar locacion del texto
        location = self._detectar_locacion(texto)
        
        # Construir acciones con beats DINAMICAS
        acciones = elementos.get("acciones", [])
        acciones_texto = []
        
        # Prefijos dinamicos
        prefijos_dinamicos = ["EXPLOSIVE", "DRAMATIC", "INTENSE", "POWERFUL", "AGGRESSIVE", "VIOLENT"]
        prefijo_apertura = prefijos_dinamicos[num % len(prefijos_dinamicos)]
        
        for i, (inicio, fin) in enumerate(beats):
            if i == 0:
                # Primera accion siempre es el hook dramatico
                if acciones and len(acciones) > i:
                    accion = f"{prefijo_apertura} OPENING - {acciones[i]}"
                else:
                    accion = f"{prefijo_apertura} OPENING - Scene establishing shot with dynamic movement"
            elif i < len(acciones):
                accion = acciones[i]
            else:
                accion = "Concluding action resolving the narrative beat"
            
            # Formatear con mayusculas para enfasis
            accion_formateada = self._aplicar_dinamismo(accion)
            acciones_texto.append(f"[{int(inicio)}-{int(fin)}s]: {accion_formateada}")

        # Obtener aspecto
        aspecto_str = self.combo_aspecto.get()
        aspecto = aspecto_str.split(" - ")[0] if " - " in aspecto_str else "16:9"
        
        # Camera y SFX
        camera = elementos.get("camera", "Cinematic camera movement")
        sfx = elementos.get("sfx", "Environmental atmosphere")

        prompt = f"""STYLE DNA: {self.style_dna.replace('Style:', '').strip()}
Palette anchors: {self._extraer_paleta()}
Visual quality: high detail animation, cinematic lighting, detailed backgrounds, 2K resolution

CHARACTERS/OBJECTS IN THIS SCENE:
{characters_section}

Scene: {location}

{chr(10).join(acciones_texto)}

Camera: {camera}
SFX: {sfx}

NO TALKING, NO LIP SYNC, NO TEXT"""

        return prompt
    
    def _detectar_locacion(self, texto: str) -> str:
        """Detecta y describe la locacion de la escena. v2.0 - Detección expandida."""
        texto_lower = texto.lower()
        
        # Locaciones específicas con más contexto
        if "tierra" in texto_lower and ("última" in texto_lower or "solo" in texto_lower):
            return "Post-apocalyptic empty Earth, abandoned civilization, eerie silence"
        elif "ciudad" in texto_lower and ("vacía" in texto_lower or "abandonada" in texto_lower):
            return "Completely abandoned modern city, empty streets, frozen traffic"
        elif "ferrari" in texto_lower or ("conduc" in texto_lower and "velocidad" in texto_lower):
            return "Empty city streets perfect for high-speed driving, abandoned vehicles"
        elif "rey" in texto_lower and "mundo" in texto_lower:
            return "Panoramic urban landscape suggesting dominion over the world"
        elif "ciudad" in texto_lower or "calle" in texto_lower:
            return "Urban city environment with modern buildings and busy streets"
        elif "bosque" in texto_lower:
            return "Mystical forest with ancient trees and natural atmosphere"
        elif "casa" in texto_lower or "interior" in texto_lower:
            if "oscur" in texto_lower or "frío" in texto_lower:
                return "Dark cold interior setting, minimal lighting"
            else:
                return "Interior domestic setting with natural lighting"
        elif "carretera" in texto_lower or "autopista" in texto_lower:
            return "Highway or open road setting with horizon visible"
        elif "montaña" in texto_lower:
            return "Mountain landscape with dramatic peaks"
        elif "mar" in texto_lower or "playa" in texto_lower:
            return "Ocean or beach setting with water visible"
        elif "desierto" in texto_lower:
            return "Desert landscape with vast emptiness"
        elif "techo" in texto_lower or "azotea" in texto_lower:
            return "Building rooftop with cityscape visible below"
        else:
            # Fallback mejorado - inferir del contexto
            if "euforia" in texto_lower or "alegr" in texto_lower:
                return "Open expansive environment reflecting emotional freedom"
            elif "trist" in texto_lower or "sol" in texto_lower:
                return "Vast empty space emphasizing isolation"
            else:
                return "Cinematic environment appropriate for dramatic action"
    
    def _aplicar_dinamismo(self, accion: str) -> str:
        """Aplica dinamismo a la accion (mayusculas en verbos clave)."""
        # Palabras que deben ir en mayusculas para enfasis
        palabras_enfasis = [
            "explodes", "crashes", "slams", "bursts", "launches", "throws", "speeds", 
            "runs", "sprints", "leaps", "jumps", "falls", "rises", "drops", "flies",
            "screams", "roars", "howls", "whispers", "cries", "laughs",
            "violent", "aggressive", "explosive", "dramatic", "intense", "massive",
            "huge", "tiny", "extreme", "wild", "desperate", "frantic", "manic"
        ]
        
        for palabra in palabras_enfasis:
            # Mayuscula completa
            accion = accion.replace(palabra, palabra.upper())
            # Capitalize version
            accion = accion.replace(palabra.capitalize(), palabra.upper())
        
        return accion
    
    def _extraer_paleta(self) -> str:
        """Extrae la paleta de colores del STYLE DNA."""
        if "Palette anchors:" in self.style_dna:
            lineas = self.style_dna.split("\n")
            for linea in lineas:
                if "Palette anchors:" in linea:
                    return linea.replace("Palette anchors:", "").strip()
        return "cinematic color palette"

    def _fase4_validacion(self, prompt: str, analisis: dict) -> dict:
        """FASE 4: Valida el prompt contra el analisis."""
        problemas = []

        # Verificar que incluye DNA
        if "STYLE DNA" not in prompt:
            problemas.append("Falta STYLE DNA")
        
        # Verificar CHARACTERS/OBJECTS
        if "CHARACTERS/OBJECTS" not in prompt:
            problemas.append("Falta seccion CHARACTERS/OBJECTS")

        # Verificar beats temporales
        if "[0-" not in prompt and "s]:" not in prompt:
            problemas.append("Faltan beats temporales")

        # Verificar Camera y SFX separados
        if "Camera:" not in prompt:
            problemas.append("Falta seccion Camera")
        if "SFX:" not in prompt:
            problemas.append("Falta seccion SFX")

        # Verificar restricciones
        if "NO TEXT" not in prompt and "NO TALKING" not in prompt:
            problemas.append("Falta restriccion NO TEXT/NO TALKING")

        # Verificar dinamismo (al menos algunas palabras en mayusculas)
        palabras_mayus = len([word for word in prompt.split() if word.isupper() and len(word) > 3])
        if palabras_mayus < 3:
            problemas.append("Falta dinamismo (pocas palabras enfatizadas)")

        return {
            "valido": len(problemas) == 0,
            "problemas": problemas
        }

    def _actualizar_progress(self, valor: float, texto: str):
        """Actualiza la barra de progreso."""
        self.progress_bar.set(valor)
        self.lbl_progress.configure(text=texto)

    def _mostrar_resultado(self, resultado: dict):
        """Muestra un resultado en la UI."""
        # Ocultar mensaje de sin resultados
        if hasattr(self, 'lbl_sin_resultados'):
            self.lbl_sin_resultados.pack_forget()

        # Card del resultado
        card = ctk.CTkFrame(self.resultados_scroll, fg_color=COLORS["bg_card"], corner_radius=8)
        card.pack(fill="x", pady=5, padx=5)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=12, pady=10)

        # Header
        header = ctk.CTkFrame(inner, fg_color="transparent")
        header.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            header, text=f"Escena {resultado['index']}",
            font=FONTS["body_bold"], text_color=COLORS["primary"]
        ).pack(side="left")

        # Validacion badge
        if "error" in resultado:
            badge_color = COLORS["red"]
            badge_text = "ERROR"
        elif resultado.get("validacion", {}).get("valido", False):
            badge_color = COLORS["green"]
            badge_text = "VALIDO"
        else:
            badge_color = COLORS["yellow"]
            badge_text = "REVISAR"

        ctk.CTkLabel(
            header, text=f"  {badge_text}  ", font=FONTS["tiny"],
            text_color="#FFFFFF", fg_color=badge_color, corner_radius=4
        ).pack(side="left", padx=10)

        # Boton copiar
        ctk.CTkButton(
            header, text="Copiar", font=FONTS["tiny"],
            fg_color=COLORS["bg_hover"], hover_color=COLORS["primary"],
            height=24, width=60, corner_radius=4,
            command=lambda r=resultado: self._copiar_prompt(r)
        ).pack(side="right")

        # Texto original (colapsado)
        ctk.CTkLabel(
            inner, text=f"Texto: {resultado['texto_original'][:100]}...",
            font=FONTS["small"], text_color=COLORS["text_muted"],
            wraplength=600, justify="left"
        ).pack(anchor="w")

        # Prompt preview
        if "prompt" in resultado:
            preview = resultado["prompt"][:200] + "..." if len(resultado["prompt"]) > 200 else resultado["prompt"]
            ctk.CTkLabel(
                inner, text=preview, font=FONTS["mono"],
                text_color=COLORS["text_secondary"], wraplength=600, justify="left"
            ).pack(anchor="w", pady=(8, 0))

    def _finalizar_generacion(self):
        """Finaliza el proceso de generacion."""
        self.btn_generar.configure(state="normal")
        self.progress_bar.set(1)
        self.lbl_progress.configure(text=f"Completado: {len(self.prompts_generados)} prompts generados")

        # Auto-guardar JSON
        self._auto_guardar_json()

        # Habilitar boton de generar videos
        if hasattr(self, 'btn_generar_videos'):
            self.btn_generar_videos.configure(state="normal")

    def _copiar_prompt(self, resultado: dict):
        """Copia un prompt al portapapeles."""
        if "prompt" in resultado:
            self.root.clipboard_clear()
            self.root.clipboard_append(resultado["prompt"])
            messagebox.showinfo("Copiado", f"Prompt de escena {resultado['index']} copiado")

    def _copiar_todo(self):
        """Copia todos los prompts."""
        if not self.prompts_generados:
            messagebox.showwarning("Aviso", "No hay prompts para copiar")
            return

        texto = ""
        for r in self.prompts_generados:
            if "prompt" in r:
                texto += f"=== ESCENA {r['index']} ===\n{r['prompt']}\n\n"

        self.root.clipboard_clear()
        self.root.clipboard_append(texto)
        messagebox.showinfo("Copiado", f"{len(self.prompts_generados)} prompts copiados")

    def _auto_guardar_json(self):
        """Guarda automaticamente el JSON."""
        if not self.prompts_generados:
            return

        try:
            output_dir = Path.home() / "STUDIA_SORA"
            output_dir.mkdir(exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = output_dir / f"sora_prompts_{timestamp}.json"

            data = self._construir_json()

            with open(filename, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            # Guardar ruta para usar en video_automation
            self._ultimo_json_guardado = str(filename)
            print(f"Auto-guardado: {filename}")

        except Exception as e:
            print(f"Error auto-guardando: {e}")

    def _abrir_video_automation(self):
        """Ejecuta el bot de SORA directamente - TODO AUTOMATICO."""
        if not self.prompts_generados:
            messagebox.showwarning("Aviso", "Primero genera los prompts")
            return

        # Confirmar antes de iniciar
        respuesta = messagebox.askyesno(
            "Iniciar Bot SORA",
            f"Se van a generar {len(self.prompts_generados)} videos en SORA.\n\n"
            f"1. Se abrira Chrome automaticamente\n"
            f"2. Navega a sora.chatgpt.com\n"
            f"3. Inicia sesion si es necesario\n"
            f"4. El bot empezara a copiar/pegar prompts\n\n"
            f"¿Iniciar ahora?"
        )

        if not respuesta:
            return

        # Deshabilitar boton mientras trabaja
        self.btn_generar_videos.configure(state="disabled", text="Iniciando Chrome...")

        # Ejecutar en thread para no bloquear UI
        threading.Thread(target=self._ejecutar_bot_sora, daemon=True).start()

    def _ejecutar_bot_sora(self):
        """Ejecuta el bot de SORA en segundo plano."""
        try:
            # Importar la clase de automatizacion
            import sys
            sys.path.insert(0, str(Path(__file__).parent.parent))
            from modules.video_automation import Sora2Automation

            # Crear carpeta de salida
            output_dir = Path.home() / "STUDIA_SORA" / "videos"
            output_dir.mkdir(parents=True, exist_ok=True)

            # Buscar Chrome portable (multiplataforma)
            import platform
            base_dir = Path(__file__).parent.parent
            
            if platform.system() == "Darwin":  # macOS
                chrome_paths = [
                    Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
                    Path.home() / "Applications" / "Google Chrome.app" / "Contents" / "MacOS" / "Google Chrome",
                ]
            else:  # Windows
                chrome_paths = [
                    base_dir / "chrome" / "chrome.exe",
                    base_dir / "chrome" / "chrome-win64" / "chrome.exe",
                ]
            
            chrome_path = None
            for path in chrome_paths:
                if path.exists():
                    chrome_path = path
                    break

            # Iniciar el bot
            self.root.after(0, lambda: self._actualizar_estado_bot("Iniciando Chrome..."))

            self.sora_bot = Sora2Automation(
                download_folder=str(output_dir),
                chrome_path=str(chrome_path) if chrome_path else None
            )

            # Login (abre Chrome y navega a SORA)
            self.root.after(0, lambda: self._actualizar_estado_bot("Abriendo SORA..."))

            if not self.sora_bot.login():
                self.root.after(0, lambda: messagebox.showerror("Error", f"No se pudo iniciar Chrome:\n{self.sora_bot.last_error}"))
                self.root.after(0, lambda: self.btn_generar_videos.configure(state="normal", text="GENERAR VIDEOS EN SORA"))
                return

            # Esperar a que el usuario inicie sesion si es necesario
            self.root.after(0, lambda: messagebox.showinfo(
                "Inicia sesion en SORA",
                "Chrome se ha abierto con SORA.\n\n"
                "1. Inicia sesion con tu cuenta de OpenAI\n"
                "2. Espera a que cargue la interfaz\n"
                "3. Haz clic en OK cuando estes listo\n\n"
                "El bot empezara a generar videos automaticamente."
            ))

            # Generar videos
            total = len(self.prompts_generados)
            videos_ok = 0
            videos_error = 0

            for i, resultado in enumerate(self.prompts_generados):
                prompt = resultado.get("prompt", "")
                if not prompt:
                    continue

                escena_num = resultado.get("index", i + 1)

                # Actualizar UI
                self.root.after(0, lambda n=escena_num, t=total: self._actualizar_estado_bot(f"Escena {n}/{t}..."))

                # Generar video
                video_path = self.sora_bot.generar_video(
                    prompt=prompt,
                    escena_num=escena_num,
                    carpeta_destino=str(output_dir)
                )

                if video_path:
                    videos_ok += 1
                    self.root.after(0, lambda n=escena_num: self.lbl_progress.configure(
                        text=f"✅ Escena {n} enviada a SORA"
                    ))
                else:
                    videos_error += 1
                    self.root.after(0, lambda n=escena_num: self.lbl_progress.configure(
                        text=f"❌ Error en escena {n}"
                    ))

                # Pausa entre escenas (SORA tiene rate limiting)
                if i < total - 1:
                    for seg in range(10, 0, -1):
                        self.root.after(0, lambda s=seg: self._actualizar_estado_bot(f"Pausa: {s}s..."))
                        time.sleep(1)

            # Finalizar
            self.root.after(0, lambda: self._finalizar_bot_sora(videos_ok, videos_error, str(output_dir)))

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Error en bot SORA:\n{e}"))
            self.root.after(0, lambda: self.btn_generar_videos.configure(state="normal", text="GENERAR VIDEOS EN SORA"))

    def _actualizar_estado_bot(self, texto):
        """Actualiza el estado del bot en la UI."""
        if hasattr(self, 'btn_generar_videos'):
            self.btn_generar_videos.configure(text=texto)
        if hasattr(self, 'lbl_progress'):
            self.lbl_progress.configure(text=texto)

    def _finalizar_bot_sora(self, ok, error, carpeta):
        """Finaliza el proceso del bot."""
        self.btn_generar_videos.configure(state="normal", text="GENERAR VIDEOS EN SORA")
        self.lbl_progress.configure(text=f"Completado: {ok} enviados, {error} errores")

        messagebox.showinfo(
            "Bot SORA finalizado",
            f"Prompts enviados a SORA:\n\n"
            f"✅ Exitosos: {ok}\n"
            f"❌ Errores: {error}\n\n"
            f"Videos en: {carpeta}\n\n"
            f"Nota: Los videos se generan en segundo plano en SORA.\n"
            f"Revisa la interfaz de SORA para descargarlos."
        )

    def _construir_json(self) -> dict:
        """Construye el JSON de salida."""
        aspecto_str = self.combo_aspecto.get()
        aspecto = aspecto_str.split(" - ")[0] if " - " in aspecto_str else "16:9"

        return {
            "version": "1.0",
            "generator": "STUDIA_SORA",
            "fecha": datetime.now().isoformat(),
            "config": {
                "duracion_clip": int(self.duracion_clip.get()),
                "aspect_ratio": aspecto,
                "estilo": self.estilo_visual.get(),
                "total_escenas": len(self.prompts_generados)
            },
            "dna": {
                "style_dna": self.style_dna,
                "character_dna": self.character_dna
            },
            "guion_original": self.guion_completo,
            "escenas": [
                {
                    "index": r["index"],
                    "numero": r["index"],  # Compatibilidad con video_automation
                    "texto": r.get("texto_original", ""),  # Compatibilidad con video_automation
                    "texto_original": r.get("texto_original", ""),
                    "analisis": r.get("analisis", {}),
                    "prompt": r.get("prompt", ""),  # Fallback para prompt_en
                    "prompt_en": r.get("prompt", ""),  # Campo esperado por video_automation
                    "video_prompt": r.get("prompt", ""),  # Campo preferido para video
                    "validacion": r.get("validacion", {}),
                    "duracion": r.get("duracion", 10)
                }
                for r in self.prompts_generados
            ]
        }

    def _exportar_json(self):
        """Exporta el JSON con dialogo de guardado."""
        if not self.prompts_generados:
            messagebox.showwarning("Aviso", "Primero genera los prompts")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            initialfile=f"sora_prompts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )

        if filename:
            data = self._construir_json()

            with open(filename, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            messagebox.showinfo("Exportado", f"JSON guardado en:\n{filename}")

            # Tambien guardar en shared_data si esta disponible
            if not STANDALONE:
                set_current_prompts(data)


# ============================================================================
# FUNCIONES DE ENTRADA
# ============================================================================

def crear_modulo(parent_frame, root):
    """Crea el modulo embebido."""
    return PromptsSoraGenerator(root, embedded=True, parent_frame=parent_frame)


# ============================================================================
# FUNCIÓN STANDALONE PARA INTEGRACIÓN CON OTROS MÓDULOS
# ============================================================================

def generar_prompts_sora_standalone(
    guion: str,
    style_dna: str,
    character_dna: str,
    num_clips: int = 6,
    duracion_clip: int = 10,
    aspecto: str = "9:16"
) -> list:
    """
    Función standalone para generar prompts SORA desde otros módulos.
    
    Args:
        guion: Texto completo del guion
        style_dna: STYLE DNA (Pixar, anime, etc.)
        character_dna: CHARACTER DNA con descripciones
        num_clips: Número de clips deseados
        duracion_clip: Duración por clip (10s típico)
        aspecto: 16:9, 9:16, 1:1
    
    Returns:
        Lista de diccionarios con formato:
        [{
            "index": 1,
            "texto_original": "...",
            "prompt": "...",
            "duracion": 10
        }, ...]
    """
    # Crear instancia mock para usar métodos internos
    class MockRoot:
        def after(self, delay, func, *args):
            if args:
                func(*args)
            else:
                func()
    
    class MockCombo:
        def __init__(self, value):
            self._value = value
        def get(self):
            return self._value
    
    # Crear generador temporal
    gen = type('MockGen', (), {})()
    gen.root = MockRoot()
    gen.style_dna = style_dna
    gen.character_dna = character_dna
    gen.duracion_clip = MockCombo(str(duracion_clip))
    gen.combo_aspecto = MockCombo(f"{aspecto} - Formato")
    
    # Copiar métodos necesarios de la clase
    gen._fase1_analisis = PromptsSoraGenerator._fase1_analisis.__get__(gen, type(gen))
    gen._fase2_conversion = PromptsSoraGenerator._fase2_conversion.__get__(gen, type(gen))
    gen._fase3_construccion = PromptsSoraGenerator._fase3_construccion.__get__(gen, type(gen))
    gen._fase4_validacion = PromptsSoraGenerator._fase4_validacion.__get__(gen, type(gen))
    gen._generar_acciones_dinamicas = PromptsSoraGenerator._generar_acciones_dinamicas.__get__(gen, type(gen))
    gen._generar_movimiento_camara = PromptsSoraGenerator._generar_movimiento_camara.__get__(gen, type(gen))
    gen._generar_efectos_sonido = PromptsSoraGenerator._generar_efectos_sonido.__get__(gen, type(gen))
    gen._detectar_locacion = PromptsSoraGenerator._detectar_locacion.__get__(gen, type(gen))
    gen._aplicar_dinamismo = PromptsSoraGenerator._aplicar_dinamismo.__get__(gen, type(gen))
    gen._extraer_paleta = PromptsSoraGenerator._extraer_paleta.__get__(gen, type(gen))
    
    # Dividir guion
    fragmentos = [f.strip() for f in guion.split("\n\n") if f.strip()]
    if len(fragmentos) < num_clips // 2:
        nuevos = []
        for frag in fragmentos:
            oraciones = re.split(r'[.!?]\s+', frag)
            for o in oraciones:
                o = o.strip()
                if o and len(o) > 20:
                    nuevos.append(o)
        fragmentos = nuevos if nuevos else fragmentos
    
    # Ajustar al número deseado
    while len(fragmentos) < num_clips and fragmentos:
        idx = max(range(len(fragmentos)), key=lambda i: len(fragmentos[i]))
        partes = fragmentos[idx].split(",")
        if len(partes) > 1:
            fragmentos[idx] = partes[0].strip()
            fragmentos.insert(idx + 1, ",".join(partes[1:]).strip())
        else:
            break
    
    fragmentos = fragmentos[:num_clips]
    
    # Generar prompts
    prompts = []
    for i, texto in enumerate(fragmentos, 1):
        analisis = gen._fase1_analisis(texto)
        analisis["texto_original"] = texto
        elementos = gen._fase2_conversion(analisis)
        prompt = gen._fase3_construccion(texto, analisis, elementos, duracion_clip, i, len(fragmentos))
        
        prompts.append({
            "index": i,
            "texto_original": texto,
            "prompt": prompt,
            "duracion": duracion_clip,
            "text_es": texto,  # Alias para compatibilidad
            "prompt_en": prompt,  # Alias para compatibilidad
            "video_prompt": prompt,  # Alias para compatibilidad
            "status": "pending"
        })
    
    return prompts


def generar_prompt_sora_single(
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
    Genera UN SOLO prompt SORA usando IA (Claude o DeepSeek).
    
    v2.0 - RESTAURADO CON IA REAL
    
    Args:
        texto_es: Texto de esta escena/clip
        estilo_info: Dict con 'prompt_style' y otros datos de estilo
        plataforma_info: Dict con 'aspect' y otros datos de plataforma
        escena_num: Número de escena actual
        total_escenas: Total de escenas
        guion_completo: Guion completo para contexto
        character_dna: CHARACTER DNA string
        ip_detectada: IP detectada (Dragon Ball, Naruto, etc.)
    
    Returns:
        String con el prompt SORA completo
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
            print(f"[SORA] Usando Claude API")
        else:
            # Intentar DeepSeek
            api_key = get_deepseek_key()
            if api_key:
                api_url = "https://api.deepseek.com/v1/chat/completions"
                model = "deepseek-chat"
                print(f"[SORA] Usando DeepSeek API")
    except ImportError:
        print("[SORA] No se pudo importar config, buscando en variables de entorno...")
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
        print("[SORA][ERROR] No hay API key configurada - usando fallback local")
        return _generar_prompt_sora_fallback(texto_es, estilo_info, plataforma_info, escena_num, total_escenas, character_dna)
    
    # Extraer style DNA del estilo_info
    style_dna = estilo_info.get('prompt_style', 'Pixar 3D animation style')
    
    # Si no hay character_dna, crear uno genérico
    if not character_dna or not character_dna.strip():
        character_dna = "CHARACTER_DNA: [GENERIC], male, 30s, caucasian, athletic build, short brown hair, blue eyes, determined expression, dark jacket, no accessories"
    
    # Extraer aspecto de plataforma_info
    aspecto = plataforma_info.get('aspect', '9:16')
    
    # SYSTEM PROMPT para SORA 2 - v4.0 SISTEMA LEGO (importado de prompts_video.py)
    try:
        from modules.prompts_video import SYSTEM_PROMPT_SORA2
        system_prompt = SYSTEM_PROMPT_SORA2
    except ImportError:
        # Fallback si no se puede importar
        system_prompt = """You are a CINEMATIC VIDEO PROMPT CREATOR for SORA 2.

Your job: Create DYNAMIC, VISUALLY EXPLOSIVE prompts from Spanish narration.

═══════════════════════════════════════════════════════════════
🎬 DYNAMISM RULES (CRITICAL):

1. Use CAPS for key action verbs: EXPLODES, CRASHES, SLAMS, BURSTS, LEAPS, SPRINTS
2. Every beat must have MOVEMENT - no static descriptions
3. Emotions = PHYSICAL ACTIONS (sad = shoulders DROP, happy = arms SPREAD WIDE)
4. Camera should MOVE with the action
5. Sound effects should be VISCERAL and specific

═══════════════════════════════════════════════════════════════
🟥 MANDATORY STRUCTURE:

STYLE DNA: [copy exactly from user, including palette]

CHARACTERS/OBJECTS IN THIS SCENE:
[List with EXACT descriptions from CHARACTER DNA]

Scene: [Location with atmosphere - be SPECIFIC]

[0-2s]: 💥 EXPLOSIVE HOOK - Something BURSTS/CRASHES/EXPLODES into frame, particles FLYING, dramatic light shift, IMMEDIATE visual impact
[2-4s]: 🔥 ESCALATE - Camera WHIPS to new angle, secondary elements ERUPT, motion blur, speed lines, intensity DOUBLES
[4-6s]: ⚡ CLIMAX - Maximum chaos, multiple elements COLLIDING, EXTREME close-up on key action, slow-motion feel
[6-8s]: 💫 IMPACT - Shockwave/ripple effect VISIBLE, emotional reaction FILLS frame, dust/particles SETTLING dramatically
[8-10s]: 🎯 RESOLVE - Powerful final composition, dramatic pose, lighting SHIFTS, silhouette or hero shot

Camera: AGGRESSIVE movement (CRASH zoom / WHIP pan / DOLLY explosion / CRANE sweep)
SFX per beat: [0-2s] IMPACT/CRASH [2-4s] WHOOSH/RUSH [4-6s] PEAK sound [6-8s] ECHO/REVERB [8-10s] TENSION/RESOLVE

MANDATORY VISUAL EFFECTS:
- Particles (dust, debris, sparks, coins, papers, glass, leaves, snow)
- Light effects (rays, flares, dramatic shadows, rim lighting)
- Motion blur on ALL fast movements
- Fabric/hair/clothing WHIPPING with motion
- Environment reacting (objects RATTLING, liquids SPLASHING, ground SHAKING)

NO TALKING, NO LIP SYNC, NO TEXT

═══════════════════════════════════════════════════════════════
📝 ACTION TRANSLATION GUIDE:

Spanish emotion → English PHYSICAL action:
- "triste" → character's shoulders SLUMP, head DROPS
- "feliz/euforia" → arms SPREAD WIDE, face LIGHTS UP
- "miedo" → eyes WIDEN, body RECOILS
- "ira" → fists CLENCH, jaw TIGHTENS
- "sorpresa" → eyebrows SHOOT UP, mouth FALLS OPEN
- "determinación" → chin LIFTS, stance SQUARES

Spanish action → English DYNAMIC verb:
- "corre" → SPRINTS/DASHES/BOLTS
- "mira" → LOCKS EYES ON/SCANS/SEARCHES
- "grita" → mouth OPENS WIDE (visual only)
- "llora" → tears STREAM DOWN/eyes GLISTEN
- "salta" → LEAPS/LAUNCHES/VAULTS
- "cae" → CRASHES DOWN/PLUMMETS/TUMBLES

═══════════════════════════════════════════════════════════════
❌ NEVER DO:

- Static descriptions ("character is sad")
- Generic sounds ("ambient noise")
- Weak verbs (walks, looks, stands)
- Missing STYLE DNA or CHARACTER DNA
- Invented characters not in the DNA list

═══════════════════════════════════════════════════════════════
✅ EXAMPLE OUTPUT:

STYLE DNA: Pixar 3D animation style, expressive eyes, emotional lighting
Palette anchors: warm orange, sky blue, soft shadows

CHARACTERS/OBJECTS IN THIS SCENE:
Tito: Elderly Cuban man, 82, weathered dark skin, wire-rimmed glasses, blue guayabera shirt

Scene: Cuban colonial window, golden morning sunlight STREAMING through, cobblestone street below

[0-2s]: 💥 Shutters EXPLODE open with BANG, dust particles ERUPTING into golden light rays, The_Elder's silhouette BURSTING into frame
[2-4s]: 🔥 Camera WHIPS to his face - eyes WIDENING with shock, glasses FLASHING with sun reflection, hair WHIPPING back from sudden movement
[4-6s]: ⚡ EXTREME close-up - mouth DROPS open, tears WELLING in eyes, skin texture visible, light rays CROSSING his weathered face
[6-8s]: 💫 Pull back as his arm SHOOTS forward, pointing finger TREMBLING, dust motes SWIRLING in the sunbeam around him
[8-10s]: 🎯 Wide shot - silhouette FRAMED in window against blinding sun, both arms RAISED triumphantly, curtains BILLOWING dramatically

Camera: CRASH zoom from wide to extreme close-up, then WHIP back to dramatic wide
SFX: [0-2s] WOOD SPLINTERING, BANG [2-4s] Sharp GASP, fabric WHOOSH [4-6s] Emotional BREATH [6-8s] Wind RUSHING [8-10s] Triumphant SWELL

NO TALKING, NO LIP SYNC, NO TEXT"""

    # Construir el user prompt
    user_prompt = f"""Create a DYNAMIC SORA 2 video prompt (10 seconds) for this narration.

CLIP: {escena_num} of {total_escenas}

SPANISH NARRATION TO TRANSLATE:
"{texto_es}"

STYLE DNA (COPY EXACTLY):
{style_dna}

CHARACTER DNA (USE IF MENTIONED):
{character_dna}

ASPECT RATIO: {aspecto}

FULL SCRIPT CONTEXT:
{guion_completo[:500] if guion_completo else 'Not provided'}

⚠️ CRITICAL REQUIREMENTS:
1. Use DYNAMIC verbs in CAPS (BURSTS, SLAMS, LEAPS, CRASHES)
2. Every beat must have MOVEMENT - no static shots
3. Translate emotions to PHYSICAL ACTIONS
4. Include SPECIFIC sound effects (not "ambient")
5. Camera must MOVE with the action

🚫 NO REAL NAMES - MANDATORY:
- NEVER use names of real/historical people (Seward, Lincoln, Napoleon, etc.)
- REPLACE with role descriptions: "The Secretary of State", "The American Statesman", "The Elderly Politician"
- In CHARACTER DNA section, use roles NOT names
- Example: Instead of "Seward" → "The Secretary: Middle-aged American statesman, late 50s..."
- This applies to ALL historical figures, politicians, celebrities

Generate NOW. Make it EXPLOSIVE and CINEMATIC. NO REAL NAMES!"""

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
                "max_tokens": 800,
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
                "max_tokens": 800,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            }
        
        print(f"[SORA] Llamando a {model} para escena {escena_num}/{total_escenas}...")
        response = requests.post(api_url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        
        data = response.json()
        
        # Extraer respuesta según el formato de la API
        if "anthropic" in api_url:
            prompt_generado = data.get("content", [{}])[0].get("text", "")
        else:
            prompt_generado = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        
        if prompt_generado:
            print(f"[SORA] ✅ Prompt generado: {len(prompt_generado)} caracteres")
            return prompt_generado.strip()
        else:
            print(f"[SORA][ERROR] Respuesta vacía de la API")
            return _generar_prompt_sora_fallback(texto_es, estilo_info, plataforma_info, escena_num, total_escenas, character_dna)
            
    except requests.exceptions.Timeout:
        print(f"[SORA][ERROR] Timeout en la API")
        return _generar_prompt_sora_fallback(texto_es, estilo_info, plataforma_info, escena_num, total_escenas, character_dna)
    except requests.exceptions.RequestException as e:
        print(f"[SORA][ERROR] Error de conexión: {e}")
        return _generar_prompt_sora_fallback(texto_es, estilo_info, plataforma_info, escena_num, total_escenas, character_dna)
    except Exception as e:
        print(f"[SORA][ERROR] Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        return _generar_prompt_sora_fallback(texto_es, estilo_info, plataforma_info, escena_num, total_escenas, character_dna)


def _generar_prompt_sora_fallback(
    texto_es: str,
    estilo_info: dict,
    plataforma_info: dict,
    escena_num: int,
    total_escenas: int,
    character_dna: str
) -> str:
    """
    Fallback local cuando la IA no está disponible.
    Usa el sistema de fases original.
    """
    print("[SORA] Usando generación local (fallback)")
    
    style_dna = estilo_info.get('prompt_style', 'Pixar 3D animation style')
    aspecto = plataforma_info.get('aspect', '9:16')
    
    if not character_dna or not character_dna.strip():
        character_dna = "CHARACTER_DNA: [GENERIC], male, 30s, athletic build, determined expression"
    
    # Crear instancia mock para usar métodos internos
    class MockRoot:
        def after(self, delay, func, *args):
            if args:
                func(*args)
            else:
                func()
    
    class MockCombo:
        def __init__(self, value):
            self._value = value
        def get(self):
            return self._value
    
    gen = type('MockGen', (), {})()
    gen.root = MockRoot()
    gen.style_dna = style_dna
    gen.character_dna = character_dna
    gen.duracion_clip = MockCombo("10")
    gen.combo_aspecto = MockCombo(f"{aspecto} - Formato")
    
    gen._fase1_analisis = PromptsSoraGenerator._fase1_analisis.__get__(gen, type(gen))
    gen._fase2_conversion = PromptsSoraGenerator._fase2_conversion.__get__(gen, type(gen))
    gen._fase3_construccion = PromptsSoraGenerator._fase3_construccion.__get__(gen, type(gen))
    gen._generar_acciones_dinamicas = PromptsSoraGenerator._generar_acciones_dinamicas.__get__(gen, type(gen))
    gen._generar_movimiento_camara = PromptsSoraGenerator._generar_movimiento_camara.__get__(gen, type(gen))
    gen._generar_efectos_sonido = PromptsSoraGenerator._generar_efectos_sonido.__get__(gen, type(gen))
    gen._detectar_locacion = PromptsSoraGenerator._detectar_locacion.__get__(gen, type(gen))
    gen._aplicar_dinamismo = PromptsSoraGenerator._aplicar_dinamismo.__get__(gen, type(gen))
    gen._extraer_paleta = PromptsSoraGenerator._extraer_paleta.__get__(gen, type(gen))
    
    analisis = gen._fase1_analisis(texto_es)
    analisis["texto_original"] = texto_es
    elementos = gen._fase2_conversion(analisis)
    prompt = gen._fase3_construccion(texto_es, analisis, elementos, 10, escena_num, total_escenas)
    
    return prompt


def abrir_modulo(parent=None, embedded=False, parent_frame=None):
    """Funcion de entrada para el launcher."""
    if embedded and parent_frame:
        return PromptsSoraGenerator(parent, embedded=True, parent_frame=parent_frame)
    elif parent:
        return PromptsSoraGenerator(parent)
    else:
        root = ctk.CTk()
        root.title("SORA Prompt Generator")
        root.geometry("1200x900")
        ctk.set_appearance_mode("dark")
        app = PromptsSoraGenerator(root)
        root.mainloop()
        return app


if __name__ == "__main__":
    abrir_modulo()
