#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Analizador de Virales v3.0 (Unificado)
Combina: Análisis IA + Extracción técnica (Whisper, colores, escenas, movimiento)

FLUJO:
1. Cargar video
2. Extracción técnica automática (frames, audio, transcripción Whisper)
3. Contexto del usuario (nicho)
4. Análisis IA enriquecido
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import os
import base64
import json
import threading
from pathlib import Path
from datetime import datetime
import sys

sys.path.insert(0, str(Path(__file__).parent))

try:
    import requests
    REQUESTS_OK = True
except ImportError:
    REQUESTS_OK = False

try:
    from shared.config import config
except ImportError:
    try:
        from config import config
    except ImportError:
        class MinimalConfig:
            def get_api_key(self, key): return ""
        config = MinimalConfig()

try:
    from shared.api_client import call_claude_api, call_deepseek_api
except ImportError:
    call_claude_api = None
    call_deepseek_api = None

# Verificar si Whisper está disponible
WHISPER_AVAILABLE = False
try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    pass

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACION VISUAL
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f12",
    "bg_light": "#18181b",
    "bg_card": "#1e1e23",
    "bg_card_alt": "#252530",
    "bg_input": "#0c0c0f",
    "bg_hover": "#2d2d35",
    "primary": "#EF4444",
    "primary_hover": "#F87171",
    "primary_light": "#F87171",
    "primary_dim": "#7f1d1d",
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
    "cyan": "#06B6D4",
    "green": "#10B981",
    "orange": "#F59E0B",
    "yellow": "#FBBF24",
    "text": "#FFFFFF",
    "text_bright": "#FFFFFF",
    "text_secondary": "#F1F5F9",
    "text_muted": "#CBD5E1",
    "text_dim": "#94A3B8",
    "text_placeholder": "#64748B",
    "border": "#3f3f46",
    "border_light": "#52525b",
    "border_accent": "#EF4444",
}

FONTS = {
    "title": ("Segoe UI", 26, "bold"),
    "subtitle": ("Segoe UI", 18, "bold"),
    "heading": ("Segoe UI", 15, "bold"),
    "body": ("Segoe UI", 14),
    "body_bold": ("Segoe UI", 14, "bold"),
    "small": ("Segoe UI", 13),
    "tiny": ("Segoe UI", 12),
    "mono": ("Consolas", 13),
}

VERSION = "3.0"

# ═══════════════════════════════════════════════════════════════════════════════
# SYSTEM PROMPT PARA ANÁLISIS (INTERNO - NO VISIBLE AL CLIENTE)
# ═══════════════════════════════════════════════════════════════════════════════

SYSTEM_PROMPT = """Eres un experto en ingeniería inversa de contenido viral. Tu trabajo es DECONSTRUIR videos virales y extraer su FÓRMULA EXACTA replicable.

## DATOS DEL ESTUDIO 62B VIEWS (323K videos analizados):
- Títulos 5-6 palabras = ÓPTIMO (+35% views)
- ≤30 caracteres = +60% vs títulos largos
- Sentimiento negativo = +22% views
- Pregunta en título = +38% engagement

## SISTEMA 7 FICHAS (estudio 3.3B views):
1. HOOK (0-3s): ¿Captura atención inmediata?
2. RETENTION: ¿Pattern interrupts cada 8-15s?
3. ENGAGEMENT: ¿Genera comentarios y debate?
4. LOOP: ¿El final conecta con el inicio?
5. FORMATO: ¿Duración correcta para el contenido?
6. ORIGINALIDAD: ¿Ángulo único vs competencia?
7. ESTRUCTURA: ¿Narrativa clara con arco?

## ESTRUCTURAS NARRATIVAS VIRALES:
- PAS: Problema → Agitar → Solución
- AIDA: Atención → Interés → Deseo → Acción
- RANKING: Lista con build-up hacia #1
- CONTRASTE: Antes/Después, Expectativa/Realidad
- MISTERIO: Pregunta → Pistas → Revelación

Analiza en profundidad y proporciona una plantilla REPLICABLE y ACCIONABLE."""

# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class AnalizadorViralesGUI:
    def __init__(self, master, embedded=False, parent_frame=None):
        self.master = master
        self.embedded = embedded
        self.parent_frame = parent_frame

        # Estado del video
        self.video_path = None
        self.video_duration = 0
        self.frames_extraidos = []
        self.frames_base64 = []

        # Datos técnicos extraídos
        self.transcripcion_whisper = ""
        self.colores_dominantes = []
        self.num_escenas = 0
        self.datos_tecnicos = {}

        # Estado de procesos
        self.analizando = False
        self.extrayendo = False
        self.cancelado = False

        if not embedded:
            ctk.set_appearance_mode("dark")
            self.master.title(f"STUD.I.A - Analizador de Virales v{VERSION}")
            self.master.geometry("1200x950")
            self.master.configure(fg_color=COLORS["bg_dark"])

        self.crear_ui()

    # ═══════════════════════════════════════════════════════════════════════════
    # HELPERS VISUALES
    # ═══════════════════════════════════════════════════════════════════════════

    def _crear_seccion(self, parent, numero, titulo, descripcion, color=None):
        """Crea una seccion/card con numero de paso."""
        color = color or COLORS["primary"]

        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])

        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 12))

        if numero:
            circle = ctk.CTkFrame(header, width=42, height=42, corner_radius=21, fg_color=color)
            circle.pack(side="left", padx=(0, 16))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=str(numero), font=("Segoe UI", 18, "bold"), text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")

        text_frame = ctk.CTkFrame(header, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(text_frame, text=titulo, font=FONTS["subtitle"], text_color="#FFFFFF", anchor="w").pack(fill="x")
        if descripcion:
            ctk.CTkLabel(text_frame, text=descripcion, font=FONTS["body"], text_color=COLORS["text_secondary"], anchor="w").pack(fill="x", pady=(6, 0))

        return card

    def _crear_boton_accion(self, parent, texto, comando, principal=True, icono=None, color=None, width=200):
        """Crea un boton de accion."""
        if principal:
            btn = ctk.CTkButton(
                parent,
                text=f"{icono}  {texto}" if icono else texto,
                font=FONTS["body_bold"],
                fg_color=color or COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                corner_radius=12,
                height=48,
                width=width,
                command=comando
            )
        else:
            btn = ctk.CTkButton(
                parent,
                text=f"{icono}  {texto}" if icono else texto,
                font=FONTS["body"],
                fg_color=COLORS["bg_card_alt"],
                hover_color=COLORS["bg_hover"],
                text_color="#FFFFFF",
                border_width=1,
                border_color=COLORS["border_light"],
                corner_radius=12,
                height=48,
                width=width,
                command=comando
            )
        return btn

    # ═══════════════════════════════════════════════════════════════════════════
    # INTERFAZ PRINCIPAL
    # ═══════════════════════════════════════════════════════════════════════════

    def crear_ui(self):
        """Crea la interfaz unificada."""
        if self.embedded and self.parent_frame:
            container = self.parent_frame
            for widget in container.winfo_children():
                widget.destroy()
        else:
            container = self.master

        main = ctk.CTkFrame(container, fg_color=COLORS["bg_dark"])
        main.pack(fill="both", expand=True)

        # ═══════════════════════════════════════════════════════════════════════
        # HEADER
        # ═══════════════════════════════════════════════════════════════════════

        header = ctk.CTkFrame(main, fg_color="transparent", height=80)
        header.pack(fill="x", padx=30, pady=(25, 15))
        header.pack_propagate(False)

        icon_frame = ctk.CTkFrame(header, fg_color=COLORS["primary"], width=56, height=56, corner_radius=14)
        icon_frame.pack(side="left")
        icon_frame.pack_propagate(False)
        ctk.CTkLabel(icon_frame, text="🔬", font=("Segoe UI", 28)).place(relx=0.5, rely=0.5, anchor="center")

        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", padx=20, fill="y")

        title_row = ctk.CTkFrame(title_frame, fg_color="transparent")
        title_row.pack(anchor="w")

        ctk.CTkLabel(title_row, text="Analizador de Virales", font=FONTS["title"], text_color=COLORS["text"]).pack(side="left")

        version_badge = ctk.CTkFrame(title_row, fg_color=COLORS["primary_dim"], corner_radius=6)
        version_badge.pack(side="left", padx=(15, 0))
        ctk.CTkLabel(version_badge, text=f"v{VERSION}", font=FONTS["tiny"], text_color=COLORS["primary_light"]).pack(padx=10, pady=4)

        ctk.CTkLabel(title_frame, text="Extrae la formula de cualquier video viral con IA + analisis tecnico", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 0))

        # Indicador de flujo
        flow_frame = ctk.CTkFrame(header, fg_color=COLORS["bg_card"], corner_radius=12)
        flow_frame.pack(side="right", pady=10)
        flow_inner = ctk.CTkFrame(flow_frame, fg_color="transparent")
        flow_inner.pack(padx=20, pady=12)

        steps = [("1", "Video", COLORS["info"]), ("2", "Extraer", COLORS["purple"]), ("3", "Analizar", COLORS["success"])]

        for i, (num, label, color) in enumerate(steps):
            step_frame = ctk.CTkFrame(flow_inner, fg_color="transparent")
            step_frame.pack(side="left", padx=(0, 20) if i < 2 else 0)

            circle = ctk.CTkFrame(step_frame, width=32, height=32, corner_radius=16, fg_color=color)
            circle.pack(side="left", padx=(0, 8))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=num, font=FONTS["body_bold"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")

            ctk.CTkLabel(step_frame, text=label, font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")

            if i < 2:
                ctk.CTkLabel(flow_inner, text="→", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=10)

        # ═══════════════════════════════════════════════════════════════════════
        # CONTENIDO SCROLLEABLE
        # ═══════════════════════════════════════════════════════════════════════

        self.scroll = ctk.CTkScrollableFrame(main, fg_color=COLORS["bg_dark"], scrollbar_button_color=COLORS["bg_hover"], scrollbar_button_hover_color=COLORS["border_light"])
        self.scroll.pack(fill="both", expand=True, padx=30, pady=(0, 25))

        # ═══════════════════════════════════════════════════════════════════════
        # PASO 1: CARGAR VIDEO
        # ═══════════════════════════════════════════════════════════════════════

        paso1 = self._crear_seccion(self.scroll, 1, "Cargar Video", "Selecciona el video viral que quieres analizar", COLORS["info"])
        paso1.pack(fill="x", pady=(0, 16))

        paso1_content = ctk.CTkFrame(paso1, fg_color="transparent")
        paso1_content.pack(fill="x", padx=24, pady=(0, 24))

        ruta_frame = ctk.CTkFrame(paso1_content, fg_color="transparent")
        ruta_frame.pack(fill="x", pady=(0, 12))

        import platform
        placeholder_ruta = "Ruta del video (C:\\...\\video.mp4)" if platform.system() == "Windows" else "Ruta del video (/ruta/al/video.mp4)"

        self.input_ruta = ctk.CTkEntry(ruta_frame, placeholder_text=placeholder_ruta, height=48, fg_color=COLORS["bg_input"], border_color=COLORS["border"], border_width=2, text_color=COLORS["text"], corner_radius=12)
        self.input_ruta.pack(side="left", fill="x", expand=True, padx=(0, 12))

        self._crear_boton_accion(ruta_frame, "Seleccionar Video", self.seleccionar_video, principal=True, icono="📂", color=COLORS["info"], width=200).pack(side="left")

        self.video_info_label = ctk.CTkLabel(paso1_content, text="⏳ Ningun video seleccionado", font=FONTS["body"], text_color=COLORS["text_muted"])
        self.video_info_label.pack(anchor="w", pady=(0, 14))

        # ═══════════════════════════════════════════════════════════════════════
        # PASO 2: EXTRACCION TECNICA
        # ═══════════════════════════════════════════════════════════════════════

        paso2 = self._crear_seccion(self.scroll, 2, "Extraccion Tecnica", "Extrae frames, audio y transcripcion automatica", COLORS["purple"])
        paso2.pack(fill="x", pady=(0, 16))

        paso2_content = ctk.CTkFrame(paso2, fg_color="transparent")
        paso2_content.pack(fill="x", padx=24, pady=(0, 24))

        # Opciones de extracción
        opciones_frame = ctk.CTkFrame(paso2_content, fg_color=COLORS["bg_card_alt"], corner_radius=14)
        opciones_frame.pack(fill="x", pady=(0, 12))
        opciones_inner = ctk.CTkFrame(opciones_frame, fg_color="transparent")
        opciones_inner.pack(fill="x", padx=18, pady=16)

        # Fila 1: Frames
        row1 = ctk.CTkFrame(opciones_inner, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(row1, text="📸 Frames:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
        self.combo_frames = ctk.CTkComboBox(row1, values=["5 frames", "10 frames", "15 frames", "20 frames"], width=130, height=38, fg_color=COLORS["bg_input"], border_color=COLORS["purple"], border_width=2)
        self.combo_frames.set("10 frames")
        self.combo_frames.pack(side="left", padx=12)

        # Fila 2: Whisper
        row2 = ctk.CTkFrame(opciones_inner, fg_color="transparent")
        row2.pack(fill="x", pady=(0, 10))

        whisper_status = "disponible" if WHISPER_AVAILABLE else "no instalado"
        whisper_color = COLORS["success_light"] if WHISPER_AVAILABLE else COLORS["warning_light"]

        ctk.CTkLabel(row2, text="🎤 Whisper:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
        ctk.CTkLabel(row2, text=f"({whisper_status})", font=FONTS["small"], text_color=whisper_color).pack(side="left", padx=(5, 15))

        self.combo_whisper = ctk.CTkComboBox(row2, values=["tiny", "base", "small", "medium"], width=100, height=38, fg_color=COLORS["bg_input"], border_color=COLORS["purple"], border_width=2, state="normal" if WHISPER_AVAILABLE else "disabled")
        self.combo_whisper.set("base")
        self.combo_whisper.pack(side="left", padx=(0, 15))

        ctk.CTkLabel(row2, text="Idioma:", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left")
        self.combo_idioma = ctk.CTkComboBox(row2, values=["es", "en", "pt", "fr", "de", "it", "ja"], width=80, height=38, fg_color=COLORS["bg_input"], border_color=COLORS["purple"], border_width=2, state="normal" if WHISPER_AVAILABLE else "disabled")
        self.combo_idioma.set("es")
        self.combo_idioma.pack(side="left", padx=8)

        # Botón extraer
        extract_row = ctk.CTkFrame(paso2_content, fg_color="transparent")
        extract_row.pack(fill="x")

        self.btn_extraer = ctk.CTkButton(
            extract_row,
            text="⚡  EXTRAER DATOS",
            fg_color=COLORS["purple"],
            hover_color=COLORS["purple_light"],
            text_color="#FFFFFF",
            width=200,
            height=52,
            corner_radius=12,
            font=("Segoe UI", 15, "bold"),
            command=self.extraer_todo
        )
        self.btn_extraer.pack(side="left")

        self.extract_status = ctk.CTkLabel(extract_row, text="", font=FONTS["body"], text_color=COLORS["text_muted"])
        self.extract_status.pack(side="left", padx=15)

        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(paso2_content, height=8, corner_radius=4, fg_color=COLORS["bg_input"], progress_color=COLORS["purple"])
        self.progress_bar.pack(fill="x", pady=(12, 0))
        self.progress_bar.set(0)

        # Resumen de extracción
        self.extract_summary = ctk.CTkFrame(paso2_content, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        self.extract_summary.pack(fill="x", pady=(12, 0))
        self.extract_summary.pack_forget()  # Oculto inicialmente

        # ═══════════════════════════════════════════════════════════════════════
        # PASO 3: CONTEXTO Y ANÁLISIS
        # ═══════════════════════════════════════════════════════════════════════

        paso3 = self._crear_seccion(self.scroll, 3, "Analizar con IA", "La IA analiza todo y genera la formula viral", COLORS["success"])
        paso3.pack(fill="x", pady=(0, 16))

        paso3_content = ctk.CTkFrame(paso3, fg_color="transparent")
        paso3_content.pack(fill="x", padx=24, pady=(0, 24))

        # Nicho
        nicho_frame = ctk.CTkFrame(paso3_content, fg_color="transparent")
        nicho_frame.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(nicho_frame, text="Tu nicho para adaptar el analisis *", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.input_nicho = ctk.CTkEntry(nicho_frame, placeholder_text="Ej: Deportes, Anime, Tecnologia, Fitness...", height=44, fg_color=COLORS["bg_input"], border_color=COLORS["success"], border_width=2, text_color=COLORS["text"], corner_radius=10)
        self.input_nicho.pack(fill="x", pady=(5, 0))

        # Ejemplos de nicho
        nicho_ejemplos = ctk.CTkFrame(nicho_frame, fg_color="transparent")
        nicho_ejemplos.pack(anchor="w", pady=(6, 0))
        ctk.CTkLabel(nicho_ejemplos, text="Ejemplos:", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="left")
        for ejemplo in ["Anime", "Futbol", "Gaming", "Fitness", "Cocina", "Tech"]:
            btn = ctk.CTkButton(nicho_ejemplos, text=ejemplo, fg_color=COLORS["bg_card_alt"], hover_color=COLORS["success_dim"], text_color=COLORS["text_muted"], font=FONTS["tiny"], height=24, corner_radius=4, command=lambda e=ejemplo: self._set_nicho(e))
            btn.pack(side="left", padx=(6, 0))

        # Transcripción (editable - muestra la de Whisper o manual)
        trans_frame = ctk.CTkFrame(paso3_content, fg_color="transparent")
        trans_frame.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(trans_frame, text="Transcripcion (auto-Whisper o manual)", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.input_transcripcion = ctk.CTkTextbox(trans_frame, height=80, fg_color=COLORS["bg_input"], border_color=COLORS["border"], border_width=2, text_color=COLORS["text"], corner_radius=10)
        self.input_transcripcion.pack(fill="x", pady=(5, 0))

        # API y botón analizar
        controles = ctk.CTkFrame(paso3_content, fg_color="transparent")
        controles.pack(fill="x")

        ctk.CTkLabel(controles, text="API:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")

        self.combo_api = ctk.CTkComboBox(controles, values=["Claude (analiza imagenes)", "DeepSeek (solo texto)"], width=220, height=48, fg_color=COLORS["bg_input"], border_color=COLORS["success"], border_width=2)
        self.combo_api.set("Claude (analiza imagenes)")
        self.combo_api.pack(side="left", padx=12)

        self.btn_analizar = ctk.CTkButton(
            controles,
            text="🔬  ANALIZAR VIDEO",
            fg_color=COLORS["success"],
            hover_color=COLORS["success_light"],
            text_color="#FFFFFF",
            width=200,
            height=52,
            corner_radius=12,
            font=("Segoe UI", 15, "bold"),
            command=self.analizar
        )
        self.btn_analizar.pack(side="left", padx=12)

        self._crear_boton_accion(controles, "Copiar Prompt", self.copiar_prompt, principal=True, icono="📋", color=COLORS["orange"], width=160).pack(side="left", padx=(0, 12))

        self.status_label = ctk.CTkLabel(controles, text="", font=FONTS["body_bold"], text_color=COLORS["text_muted"])
        self.status_label.pack(side="left", padx=15)

        # ═══════════════════════════════════════════════════════════════════════
        # RESULTADO
        # ═══════════════════════════════════════════════════════════════════════

        resultado_card = self._crear_seccion(self.scroll, None, "📊 Resultado del Analisis", "Formula extraida y plantilla adaptada a tu nicho", COLORS["primary"])
        resultado_card.pack(fill="x", pady=(0, 16))

        resultado_content = ctk.CTkFrame(resultado_card, fg_color="transparent")
        resultado_content.pack(fill="x", padx=24, pady=(0, 24))

        btns_frame = ctk.CTkFrame(resultado_content, fg_color="transparent")
        btns_frame.pack(fill="x", pady=(0, 12))

        self._crear_boton_accion(btns_frame, "Copiar", self.copiar_resultado, principal=True, icono="📋", color=COLORS["success"], width=120).pack(side="left", padx=(0, 10))
        self._crear_boton_accion(btns_frame, "Guardar", self.guardar_resultado, principal=False, icono="💾", width=120).pack(side="left", padx=(0, 10))
        self._crear_boton_accion(btns_frame, "Pegar", self.pegar_resultado, principal=False, icono="📥", width=120).pack(side="left")

        self.resultado_text = ctk.CTkTextbox(resultado_content, height=350, fg_color=COLORS["bg_input"], border_color=COLORS["primary"], border_width=2, text_color=COLORS["text"], corner_radius=12, font=FONTS["body"])
        self.resultado_text.pack(fill="x")

        placeholder = """El analisis aparecera aqui...

📌 FLUJO DE TRABAJO:
1. Selecciona un video viral
2. Click en "EXTRAER DATOS" (frames + transcripcion automatica)
3. Escribe tu nicho (ej: "Anime")
4. Click en "ANALIZAR VIDEO"

📌 ALTERNATIVA SIN API:
1. Click en "Copiar Prompt"
2. Ve a claude.ai y sube los frames de temp_frames/
3. Pega el prompt y copia la respuesta aqui
"""
        self.resultado_text.insert("1.0", placeholder)

    # ═══════════════════════════════════════════════════════════════════════════
    # MÉTODOS FUNCIONALES
    # ═══════════════════════════════════════════════════════════════════════════

    def _set_nicho(self, nicho: str):
        """Rellena el campo nicho con un ejemplo."""
        self.input_nicho.delete(0, "end")
        self.input_nicho.insert(0, nicho)

    def seleccionar_video(self):
        """Abre diálogo para seleccionar video."""
        ruta = filedialog.askopenfilename(
            title="Seleccionar video viral",
            filetypes=[("Videos", "*.mp4 *.mkv *.avi *.mov *.webm"), ("Todos", "*.*")]
        )

        if ruta:
            self.video_path = ruta
            self.input_ruta.delete(0, "end")
            self.input_ruta.insert(0, ruta)

            try:
                result = subprocess.run(
                    ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', ruta],
                    capture_output=True, text=True, timeout=10
                )
                self.video_duration = float(result.stdout.strip())
                mins, secs = int(self.video_duration // 60), int(self.video_duration % 60)
                self.video_info_label.configure(text=f"✅ {Path(ruta).name} • Duracion: {mins}:{secs:02d}", text_color=COLORS["success_light"])
            except Exception:
                self.video_info_label.configure(text=f"⚠️ {Path(ruta).name} • Duracion desconocida", text_color=COLORS["warning_light"])
                self.video_duration = 60

    def extraer_todo(self):
        """Extrae frames y transcripción en un solo proceso."""
        if not self.video_path:
            messagebox.showwarning("Aviso", "Primero selecciona un video")
            return

        if self.extrayendo:
            return

        self.extrayendo = True
        self.btn_extraer.configure(state="disabled", text="⏳ Extrayendo...")
        self.extract_status.configure(text="Iniciando extraccion...", text_color=COLORS["warning_light"])
        self.progress_bar.set(0)

        def proceso():
            try:
                # 1. Extraer frames (40% del progreso)
                self.master.after(0, lambda: self.extract_status.configure(text="📸 Extrayendo frames..."))
                self.master.after(0, lambda: self.progress_bar.set(0.1))

                self._extraer_frames()

                self.master.after(0, lambda: self.progress_bar.set(0.4))

                # 2. Transcribir con Whisper si está disponible (50% del progreso)
                if WHISPER_AVAILABLE:
                    self.master.after(0, lambda: self.extract_status.configure(text="🎤 Transcribiendo con Whisper..."))
                    self._transcribir_whisper()

                self.master.after(0, lambda: self.progress_bar.set(0.9))

                # 3. Finalizar
                self.master.after(0, lambda: self.progress_bar.set(1.0))
                self.master.after(0, self._mostrar_resumen_extraccion)

            except Exception as e:
                self.master.after(0, lambda: self.extract_status.configure(text=f"❌ Error: {str(e)[:50]}", text_color=COLORS["error_light"]))
                self.master.after(0, lambda: messagebox.showerror("Error", f"Error durante extraccion:\n{str(e)}"))

            finally:
                self.extrayendo = False
                self.master.after(0, lambda: self.btn_extraer.configure(state="normal", text="⚡  EXTRAER DATOS"))

        thread = threading.Thread(target=proceso, daemon=True)
        thread.start()

    def _extraer_frames(self):
        """Extrae frames del video."""
        num_frames = int(self.combo_frames.get().split()[0])
        self.frames_extraidos = []
        self.frames_base64 = []

        temp_dir = Path("temp_frames")
        temp_dir.mkdir(exist_ok=True)

        for f in temp_dir.glob("*.jpg"):
            f.unlink()

        intervalo = self.video_duration / num_frames

        for i in range(num_frames):
            ts = intervalo * i
            out = temp_dir / f"frame_{i:02d}.jpg"

            subprocess.run(
                ['ffmpeg', '-y', '-ss', str(ts), '-i', self.video_path, '-vframes', '1', '-q:v', '2', str(out)],
                capture_output=True, timeout=30
            )

            if out.exists():
                self.frames_extraidos.append({'path': str(out), 'timestamp': ts, 'index': i})
                with open(out, 'rb') as f:
                    self.frames_base64.append({
                        'base64': base64.standard_b64encode(f.read()).decode('utf-8'),
                        'timestamp': ts,
                        'index': i
                    })

    def _transcribir_whisper(self):
        """Transcribe el audio con Whisper."""
        if not WHISPER_AVAILABLE:
            return

        try:
            # Extraer audio
            temp_audio = Path("temp_frames") / "audio.wav"
            subprocess.run(
                ['ffmpeg', '-y', '-i', self.video_path, '-vn', '-acodec', 'pcm_s16le', '-ar', '16000', '-ac', '1', str(temp_audio)],
                capture_output=True, timeout=60
            )

            if not temp_audio.exists():
                return

            # Transcribir
            modelo = self.combo_whisper.get()
            idioma = self.combo_idioma.get()

            model = whisper.load_model(modelo)
            result = model.transcribe(str(temp_audio), language=idioma)

            self.transcripcion_whisper = result.get("text", "")

            # Mostrar en el campo de transcripción
            def update_trans():
                self.input_transcripcion.delete("1.0", "end")
                self.input_transcripcion.insert("1.0", self.transcripcion_whisper)
            self.master.after(0, update_trans)

            # Limpiar audio temporal
            temp_audio.unlink()

        except Exception as e:
            print(f"Error en Whisper: {e}")

    def _mostrar_resumen_extraccion(self):
        """Muestra resumen de la extracción."""
        # Mostrar frame de resumen
        for widget in self.extract_summary.winfo_children():
            widget.destroy()

        inner = ctk.CTkFrame(self.extract_summary, fg_color="transparent")
        inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(inner, text="✅ Extraccion completada", font=FONTS["body_bold"], text_color=COLORS["success_light"]).pack(anchor="w")

        resumen = f"📸 {len(self.frames_extraidos)} frames extraidos"
        if self.transcripcion_whisper:
            palabras = len(self.transcripcion_whisper.split())
            resumen += f"  •  🎤 {palabras} palabras transcritas"
        else:
            resumen += "  •  🎤 Sin transcripcion (escribe manualmente)"

        ctk.CTkLabel(inner, text=resumen, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 0))

        self.extract_summary.pack(fill="x", pady=(12, 0))
        self.extract_status.configure(text="✅ Listo para analizar", text_color=COLORS["success_light"])

    def construir_prompt(self):
        """Construye el prompt para el análisis."""
        nicho = self.input_nicho.get() or "GENERAL"
        transcripcion = self.input_transcripcion.get("1.0", "end").strip()

        prompt = f"""🔬 ANÁLISIS DE VIDEO VIRAL

📊 DATOS DEL VIDEO:
• Duración: {self.video_duration:.1f} segundos
• Frames analizados: {len(self.frames_base64)}
• NICHO DESTINO: {nicho.upper()}

⏱️ TIMESTAMPS DE LOS FRAMES:
"""
        for f in self.frames_base64:
            mins, secs = int(f['timestamp'] // 60), int(f['timestamp'] % 60)
            prompt += f"• Frame {f['index']+1}: {mins}:{secs:02d} ({f['timestamp']:.1f}s)\n"

        if transcripcion:
            prompt += f"\n📝 TRANSCRIPCIÓN DEL AUDIO:\n{transcripcion}\n"

        prompt += f"""

═══════════════════════════════════════════════════════════════════════
🎯 NECESITO QUE ANALICES Y ME DES:
═══════════════════════════════════════════════════════════════════════

1️⃣ **DECONSTRUCCIÓN VISUAL:**
   - ¿Qué pasa en cada frame clave?
   - ¿Dónde están los cambios visuales importantes?
   - ¿Cómo mantiene la atención segundo a segundo?

2️⃣ **FÓRMULA DEL VIDEO:**
   Formato: [ELEMENTO A] + [ELEMENTO B] + [ELEMENTO C] = VIRAL
   Explica cada elemento y por qué funciona.

3️⃣ **ANÁLISIS ESTRUCTURAL:**
   □ Hook (0-3s): ¿Funciona? ¿Por qué?
   □ Retención: ¿Hay cambios visuales frecuentes?
   □ Engagement: ¿Genera comentarios/debate?
   □ Loop: ¿El final conecta con el inicio?
   □ Formato: ¿La duración es correcta?
   □ Originalidad: ¿Tiene un ángulo único?
   □ Estructura narrativa: ¿Tiene un arco claro?

4️⃣ **PLANTILLA PARA {nicho.upper()}:**
   - Título adaptado (5-7 palabras, con gancho)
   - Hook adaptado (primeros 3 segundos)
   - Guión visual completo paso a paso
   - Descripción de thumbnail

5️⃣ **5 VARIACIONES:**
   Para cada una dame:
   - Título
   - Hook
   - Ángulo único
   - Por qué funcionaría

═══════════════════════════════════════════════════════════════════════
Sé MUY específico y accionable. Quiero una plantilla que pueda usar HOY.
═══════════════════════════════════════════════════════════════════════"""

        return prompt

    def copiar_prompt(self):
        """Copia el prompt al portapapeles."""
        if not self.frames_extraidos:
            messagebox.showwarning("Aviso", "Primero extrae los datos del video")
            return

        prompt = self.construir_prompt()
        try:
            self.master.clipboard_clear()
            self.master.clipboard_append(prompt)
            messagebox.showinfo("Prompt Copiado", f"""✅ Prompt copiado al portapapeles.

📌 SIGUIENTE PASO:
1. Ve a claude.ai
2. Sube los {len(self.frames_extraidos)} frames de la carpeta 'temp_frames'
3. Pega el prompt
4. Cuando tengas la respuesta, vuelve aqui y usa "Pegar"

📂 Carpeta de frames: temp_frames/""")
        except:
            pass

    def analizar(self):
        """Ejecuta el análisis con IA."""
        if self.analizando:
            return

        if not self.frames_base64:
            messagebox.showwarning("Aviso", "Primero extrae los datos del video")
            return

        nicho = self.input_nicho.get().strip()
        if not nicho or len(nicho) < 3:
            messagebox.showwarning("Nicho requerido", "Escribe tu nicho (minimo 3 caracteres).\n\nEjemplos: Anime, Fitness, Gaming...")
            return

        api_seleccionada = self.combo_api.get()

        if "Claude" in api_seleccionada:
            api_key = config.get_api_key("claude")
            provider = "claude"
        else:
            api_key = config.get_api_key("deepseek")
            provider = "deepseek"

        if not api_key:
            messagebox.showwarning("API no configurada", f"Configura la API de {'Claude' if provider == 'claude' else 'DeepSeek'} en Ajustes.\n\nAlternativa: Usa 'Copiar Prompt' y ve a claude.ai manualmente.")
            return

        self.analizando = True
        self.cancelado = False
        self.btn_analizar.configure(state="disabled", text="⏳ Analizando...")
        self.status_label.configure(text="🔬 Enviando a la IA...", text_color=COLORS["warning_light"])

        def proceso():
            try:
                if self.cancelado:
                    return

                prompt = self.construir_prompt()

                if provider == "claude":
                    self.master.after(0, lambda: self.status_label.configure(text="🖼️ Enviando a Claude..."))
                    resultado = self.llamar_claude(api_key, prompt)
                else:
                    self.master.after(0, lambda: self.status_label.configure(text="💬 Enviando a DeepSeek..."))
                    resultado = self.llamar_deepseek(api_key, prompt)

                if self.cancelado:
                    return

                self.master.after(0, lambda: self.mostrar_resultado(resultado))
                self.master.after(0, lambda: self.status_label.configure(text="✅ Analisis completado", text_color=COLORS["success_light"]))

            except Exception as e:
                if self.cancelado:
                    return
                self.master.after(0, lambda: self.status_label.configure(text="❌ Error", text_color=COLORS["error_light"]))
                self.master.after(0, lambda: messagebox.showerror("Error", f"Error al analizar:\n{str(e)}"))

            finally:
                self.analizando = False
                self.master.after(0, lambda: self.btn_analizar.configure(state="normal", text="🔬  ANALIZAR VIDEO"))

        thread = threading.Thread(target=proceso, daemon=True)
        thread.start()

    def llamar_claude(self, api_key, prompt):
        """Llama a Claude con imágenes."""
        content = []

        for f in self.frames_base64:
            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/jpeg",
                    "data": f['base64']
                }
            })

        content.append({"type": "text", "text": prompt})

        if call_claude_api:
            text, _, _ = call_claude_api(
                api_key=api_key,
                messages=[{"role": "user", "content": content}],
                system=SYSTEM_PROMPT,
                max_tokens=8000,
                timeout=180
            )
            return text
        else:
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json"
                },
                json={
                    "model": "claude-sonnet-4-20250514",
                    "max_tokens": 8000,
                    "system": SYSTEM_PROMPT,
                    "messages": [{"role": "user", "content": content}]
                },
                timeout=180
            )

            if response.status_code == 200:
                return response.json()['content'][0]['text']
            else:
                raise Exception(f"Error API Claude ({response.status_code})")

    def llamar_deepseek(self, api_key, prompt):
        """Llama a DeepSeek (solo texto)."""
        if call_deepseek_api:
            text, _, _ = call_deepseek_api(
                api_key=api_key,
                messages=[{"role": "user", "content": prompt}],
                system=SYSTEM_PROMPT,
                max_tokens=8000,
                timeout=180
            )
            return text
        else:
            response = requests.post(
                "https://api.deepseek.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": 8000
                },
                timeout=180
            )

            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            else:
                raise Exception(f"Error API DeepSeek: {response.status_code}")

    def mostrar_resultado(self, resultado):
        """Muestra el resultado en el textbox."""
        self.resultado_text.delete("1.0", "end")
        self.resultado_text.insert("1.0", resultado)

    def copiar_resultado(self):
        """Copia el resultado."""
        texto = self.resultado_text.get("1.0", "end").strip()
        if texto and not texto.startswith("El analisis"):
            try:
                self.master.clipboard_clear()
                self.master.clipboard_append(texto)
                messagebox.showinfo("Copiado", "✅ Analisis copiado al portapapeles")
            except:
                pass
        else:
            messagebox.showwarning("Aviso", "No hay analisis para copiar")

    def pegar_resultado(self):
        """Pega desde el portapapeles."""
        try:
            texto = self.master.clipboard_get()
            if texto:
                self.resultado_text.delete("1.0", "end")
                self.resultado_text.insert("1.0", texto)
                messagebox.showinfo("Pegado", "✅ Contenido pegado correctamente")
        except:
            messagebox.showwarning("Aviso", "No hay texto en el portapapeles")

    def guardar_resultado(self):
        """Guarda el análisis en JSON."""
        texto = self.resultado_text.get("1.0", "end").strip()
        if not texto or texto.startswith("El analisis"):
            messagebox.showwarning("Aviso", "No hay analisis para guardar")
            return

        data = {
            'fecha': datetime.now().isoformat(),
            'video': os.path.basename(self.video_path) if self.video_path else '',
            'duracion': self.video_duration,
            'nicho': self.input_nicho.get() or '',
            'transcripcion': self.input_transcripcion.get("1.0", "end").strip(),
            'analisis': texto,
        }

        analisis_dir = Path("analisis_virales")
        analisis_dir.mkdir(exist_ok=True)

        filename = analisis_dir / f"analisis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        messagebox.showinfo("Guardado", f"✅ Analisis guardado en:\n{filename}")


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA STUD.I.A
# ═══════════════════════════════════════════════════════════════════════════════

def crear_modulo(parent_frame, root):
    """Crea el modulo embebido en STUD.I.A."""
    return AnalizadorViralesGUI(root, embedded=True, parent_frame=parent_frame)


# ═══════════════════════════════════════════════════════════════════════════════
# STANDALONE
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title(f"STUD.I.A - Analizador de Virales v{VERSION}")
    root.geometry("1200x950")
    root.configure(fg_color=COLORS["bg_dark"])
    AnalizadorViralesGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
