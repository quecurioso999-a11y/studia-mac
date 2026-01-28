#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Analizador de Virales v2.0
Ingeniería inversa de videos virales: extrae su fórmula para replicarla en tu nicho.

ESTILO VISUAL: Alto contraste + Guia visual paso a paso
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

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACION VISUAL - ALTO CONTRASTE + GUIA VISUAL
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    # Fondos - Mas diferenciados
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f12",
    "bg_light": "#18181b",
    "bg_card": "#1e1e23",
    "bg_card_alt": "#252530",
    "bg_input": "#0c0c0f",
    "bg_hover": "#2d2d35",
    
    # Acento principal - Rojo (identidad del modulo)
    "primary": "#EF4444",
    "primary_hover": "#F87171",
    "primary_light": "#F87171",
    "primary_dim": "#7f1d1d",
    
    # Colores de estado - MUY VIBRANTES para que destaquen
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
    
    # Textos - MAXIMO CONTRASTE
    "text": "#FFFFFF",
    "text_bright": "#FFFFFF",
    "text_secondary": "#F1F5F9",
    "text_muted": "#CBD5E1",
    "text_dim": "#94A3B8",
    "text_placeholder": "#64748B",
    
    # Bordes - Mas visibles
    "border": "#3f3f46",
    "border_light": "#52525b",
    "border_accent": "#EF4444",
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
}

VERSION = "2.0"

# ═══════════════════════════════════════════════════════════════════════════════
# SYSTEM PROMPT PARA ANÁLISIS (SIN CAMBIOS - PARTE TECNICA)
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
        
        self.video_path = None
        self.video_duration = 0
        self.frames_extraidos = []
        self.frames_base64 = []
        self.analizando = False
        self.cancelado = False
        
        if not embedded:
            ctk.set_appearance_mode("dark")
            self.master.title(f"STUD.I.A - Analizador de Virales v{VERSION}")
            self.master.geometry("1200x950")
            self.master.configure(fg_color=COLORS["bg_dark"])
        
        self.crear_ui()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # HELPERS VISUALES (estilo thumbnails.py)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_seccion(self, parent, numero, titulo, descripcion, color=None):
        """Crea una seccion/card con numero de paso - ALTO CONTRASTE."""
        color = color or COLORS["primary"]
        
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        
        # Header de la card
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 12))
        
        # Numero en circulo con color vibrante
        if numero:
            circle = ctk.CTkFrame(header, width=42, height=42, corner_radius=21, fg_color=color)
            circle.pack(side="left", padx=(0, 16))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=str(numero), font=("Segoe UI", 18, "bold"), text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
        
        # Titulo y descripcion - TEXTO BLANCO BRILLANTE
        text_frame = ctk.CTkFrame(header, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(text_frame, text=titulo, font=FONTS["subtitle"], text_color="#FFFFFF", anchor="w").pack(fill="x")
        if descripcion:
            ctk.CTkLabel(text_frame, text=descripcion, font=FONTS["body"], text_color=COLORS["text_secondary"], anchor="w").pack(fill="x", pady=(6, 0))
        
        return card
    
    def _crear_boton_accion(self, parent, texto, comando, principal=True, icono=None, color=None, width=200):
        """Crea un boton de accion GRANDE y VISIBLE."""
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
    
    def _crear_tip(self, parent, texto, tipo="info"):
        """Crea un tip/aviso visual MUY VISIBLE."""
        colores = {
            "info": (COLORS["info_light"], COLORS["info_dim"]),
            "success": (COLORS["success_light"], COLORS["success_dim"]),
            "warning": (COLORS["warning_light"], COLORS["warning_dim"]),
            "error": (COLORS["error_light"], COLORS["primary_dim"]),
        }
        fg, bg = colores.get(tipo, colores["info"])
        
        tip_frame = ctk.CTkFrame(parent, fg_color=bg, corner_radius=12, border_width=1, border_color=fg)
        ctk.CTkLabel(
            tip_frame, 
            text=f"💡 {texto}", 
            font=FONTS["body"], 
            text_color=fg,
            wraplength=800
        ).pack(padx=20, pady=14, anchor="w")
        
        return tip_frame
    
    # ═══════════════════════════════════════════════════════════════════════════
    # INTERFAZ PRINCIPAL
    # ═══════════════════════════════════════════════════════════════════════════
    
    def crear_ui(self):
        """Crea la interfaz con estilo ALTO CONTRASTE."""
        if self.embedded and self.parent_frame:
            container = self.parent_frame
            for widget in container.winfo_children():
                widget.destroy()
        else:
            container = self.master
        
        main = ctk.CTkFrame(container, fg_color=COLORS["bg_dark"])
        main.pack(fill="both", expand=True)
        
        # ═══════════════════════════════════════════════════════════════════════
        # HEADER CON TITULO Y BADGE DE VERSION
        # ═══════════════════════════════════════════════════════════════════════
        
        header = ctk.CTkFrame(main, fg_color="transparent", height=80)
        header.pack(fill="x", padx=30, pady=(25, 15))
        header.pack_propagate(False)
        
        # Icono del modulo
        icon_frame = ctk.CTkFrame(header, fg_color=COLORS["primary"], width=56, height=56, corner_radius=14)
        icon_frame.pack(side="left")
        icon_frame.pack_propagate(False)
        ctk.CTkLabel(icon_frame, text="🔬", font=("Segoe UI", 28)).place(relx=0.5, rely=0.5, anchor="center")
        
        # Titulo y subtitulo
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", padx=20, fill="y")
        
        title_row = ctk.CTkFrame(title_frame, fg_color="transparent")
        title_row.pack(anchor="w")
        
        ctk.CTkLabel(
            title_row, 
            text="Analizador de Virales", 
            font=FONTS["title"], 
            text_color=COLORS["text"]
        ).pack(side="left")
        
        # Badge de version
        version_badge = ctk.CTkFrame(title_row, fg_color=COLORS["primary_dim"], corner_radius=6)
        version_badge.pack(side="left", padx=(15, 0))
        ctk.CTkLabel(
            version_badge, 
            text=f"v{VERSION}", 
            font=FONTS["tiny"], 
            text_color=COLORS["primary_light"]
        ).pack(padx=10, pady=4)
        
        ctk.CTkLabel(
            title_frame, 
            text="Ingenieria inversa: extrae la formula de cualquier video viral", 
            font=FONTS["body"], 
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(4, 0))
        
        # Indicador de flujo - LADO DERECHO
        flow_frame = ctk.CTkFrame(header, fg_color=COLORS["bg_card"], corner_radius=12)
        flow_frame.pack(side="right", pady=10)
        flow_inner = ctk.CTkFrame(flow_frame, fg_color="transparent")
        flow_inner.pack(padx=20, pady=12)
        
        steps = [
            ("1", "Video", COLORS["info"]), 
            ("2", "Info", COLORS["purple"]), 
            ("3", "Analizar", COLORS["success"])
        ]
        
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
        
        self.scroll = ctk.CTkScrollableFrame(
            main, 
            fg_color=COLORS["bg_dark"], 
            scrollbar_button_color=COLORS["bg_hover"],
            scrollbar_button_hover_color=COLORS["border_light"]
        )
        self.scroll.pack(fill="both", expand=True, padx=30, pady=(0, 25))
        
        # ═══════════════════════════════════════════════════════════════════════
        # SECCION: ¿QUE HACE?
        # ═══════════════════════════════════════════════════════════════════════
        
        info_card = self._crear_seccion(
            self.scroll, 
            None, 
            "🎯 ¿Que hace esta herramienta?", 
            "Analiza cualquier video viral y extrae su ADN para replicarlo",
            COLORS["info"]
        )
        info_card.pack(fill="x", pady=(0, 20))
        
        info_content = ctk.CTkFrame(info_card, fg_color="transparent")
        info_content.pack(fill="x", padx=24, pady=(0, 24))
        
        # Grid de capacidades
        caps = [
            ("🔍", "Deconstruccion visual", "Que pasa en cada segundo del video", COLORS["info"]),
            ("📊", "Formula del exito", "Por que funciona y que lo hace viral", COLORS["purple"]),
            ("📝", "Plantilla adaptada", "Guion listo para tu nicho", COLORS["success"]),
            ("💡", "5 variaciones", "Ideas basadas en la misma formula", COLORS["warning"]),
        ]
        
        for icono, titulo, desc, color in caps:
            cap_row = ctk.CTkFrame(info_content, fg_color=COLORS["bg_card_alt"], corner_radius=12)
            cap_row.pack(fill="x", pady=5)
            cap_inner = ctk.CTkFrame(cap_row, fg_color="transparent")
            cap_inner.pack(fill="x", padx=16, pady=12)
            
            icon_badge = ctk.CTkFrame(cap_inner, fg_color=color, width=36, height=36, corner_radius=8)
            icon_badge.pack(side="left")
            icon_badge.pack_propagate(False)
            ctk.CTkLabel(icon_badge, text=icono, font=("Segoe UI", 16)).place(relx=0.5, rely=0.5, anchor="center")
            
            text_frame = ctk.CTkFrame(cap_inner, fg_color="transparent")
            text_frame.pack(side="left", padx=16, fill="x", expand=True)
            ctk.CTkLabel(text_frame, text=titulo, font=FONTS["body_bold"], text_color="#FFFFFF", anchor="w").pack(fill="x")
            ctk.CTkLabel(text_frame, text=desc, font=FONTS["small"], text_color=COLORS["text_muted"], anchor="w").pack(fill="x")
        
        # Guía para usuarios novatos
        guia_novatos = ctk.CTkFrame(info_content, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["info"])
        guia_novatos.pack(fill="x", pady=(10, 0))
        guia_inner = ctk.CTkFrame(guia_novatos, fg_color="transparent")
        guia_inner.pack(fill="x", padx=16, pady=14)

        ctk.CTkLabel(guia_inner, text="📥 ¿Como descargar videos de YouTube/TikTok?", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(anchor="w")

        metodos = [
            ("YouTube", "Usa yt-dlp o ve a ssyoutube.com"),
            ("TikTok", "Usa snaptik.app o tikmate.online"),
            ("Instagram", "Usa igram.io o saveig.app"),
        ]
        for plat, metodo in metodos:
            met_frame = ctk.CTkFrame(guia_inner, fg_color="transparent")
            met_frame.pack(fill="x", pady=1)
            ctk.CTkLabel(met_frame, text=f"• {plat}:", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="left")
            ctk.CTkLabel(met_frame, text=f" {metodo}", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(side="left")

        ctk.CTkLabel(guia_inner, text="", font=FONTS["tiny"]).pack()  # Espaciador
        ctk.CTkLabel(guia_inner, text="⚙️ ¿No tienes FFmpeg?", font=FONTS["body_bold"], text_color=COLORS["warning_light"]).pack(anchor="w")
        ctk.CTkLabel(guia_inner, text="Windows: winget install ffmpeg  |  Mac: brew install ffmpeg", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(anchor="w")
        
        # ═══════════════════════════════════════════════════════════════════════
        # PASO 1: CARGAR VIDEO
        # ═══════════════════════════════════════════════════════════════════════
        
        paso1 = self._crear_seccion(
            self.scroll, 
            1, 
            "Cargar Video", 
            "Selecciona el video viral que quieres analizar",
            COLORS["info"]
        )
        paso1.pack(fill="x", pady=(0, 16))
        
        paso1_content = ctk.CTkFrame(paso1, fg_color="transparent")
        paso1_content.pack(fill="x", padx=24, pady=(0, 24))
        
        # Input de ruta
        ruta_frame = ctk.CTkFrame(paso1_content, fg_color="transparent")
        ruta_frame.pack(fill="x", pady=(0, 12))
        
        # Placeholder adaptado al sistema operativo
        import platform
        if platform.system() == "Windows":
            placeholder_ruta = "Ruta del video (C:\\...\\video.mp4)"
        else:
            placeholder_ruta = "Ruta del video (/ruta/al/video.mp4)"

        self.input_ruta = ctk.CTkEntry(
            ruta_frame,
            placeholder_text=placeholder_ruta,
            height=48,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=2,
            text_color=COLORS["text"],
            corner_radius=12
        )
        self.input_ruta.pack(side="left", fill="x", expand=True, padx=(0, 12))
        
        self._crear_boton_accion(
            ruta_frame, "Seleccionar Video", self.seleccionar_video, 
            principal=True, icono="📂", color=COLORS["info"], width=200
        ).pack(side="left")
        
        # Info del video
        self.video_info_label = ctk.CTkLabel(
            paso1_content, 
            text="⏳ Ningun video seleccionado", 
            font=FONTS["body"], 
            text_color=COLORS["text_muted"]
        )
        self.video_info_label.pack(anchor="w", pady=(0, 14))
        
        # Extraccion de frames
        frames_card = ctk.CTkFrame(paso1_content, fg_color=COLORS["bg_card_alt"], corner_radius=14, border_width=1, border_color=COLORS["border"])
        frames_card.pack(fill="x")
        frames_inner = ctk.CTkFrame(frames_card, fg_color="transparent")
        frames_inner.pack(fill="x", padx=18, pady=16)
        
        ctk.CTkLabel(frames_inner, text="📸 Extraer Frames", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(frames_inner, text="La IA analizara estos fotogramas para entender el video", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 14))
        
        frames_row = ctk.CTkFrame(frames_inner, fg_color="transparent")
        frames_row.pack(fill="x")
        
        ctk.CTkLabel(frames_row, text="Cantidad:", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(side="left")
        
        self.combo_frames = ctk.CTkComboBox(
            frames_row, 
            values=["5 frames", "10 frames", "15 frames", "20 frames"], 
            width=130, 
            height=42, 
            fg_color=COLORS["bg_input"], 
            border_color=COLORS["info"],
            border_width=2,
            button_color=COLORS["info"], 
            dropdown_fg_color=COLORS["bg_card"], 
            corner_radius=10
        )
        self.combo_frames.set("10 frames")
        self.combo_frames.pack(side="left", padx=12)
        
        self._crear_boton_accion(
            frames_row, "Extraer", self.extraer_frames, 
            principal=True, icono="📸", color=COLORS["purple"], width=130
        ).pack(side="left", padx=(0, 10))
        
        self._crear_boton_accion(
            frames_row, "Ver Carpeta", self.abrir_carpeta_frames, 
            principal=False, icono="📂", width=140
        ).pack(side="left")
        
        self.frames_status = ctk.CTkLabel(frames_row, text="", font=FONTS["body"], text_color=COLORS["text_muted"])
        self.frames_status.pack(side="left", padx=15)
        
        # ═══════════════════════════════════════════════════════════════════════
        # PASO 2: INFORMACIÓN DEL VIDEO
        # ═══════════════════════════════════════════════════════════════════════
        
        paso2 = self._crear_seccion(
            self.scroll, 
            2, 
            "Informacion del Video", 
            "Anade contexto para un mejor analisis (opcional)",
            COLORS["purple"]
        )
        paso2.pack(fill="x", pady=(0, 16))
        
        paso2_content = ctk.CTkFrame(paso2, fg_color="transparent")
        paso2_content.pack(fill="x", padx=24, pady=(0, 24))
        
        # Fila 1: URL y Views
        row1 = ctk.CTkFrame(paso2_content, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 12))
        
        url_frame = ctk.CTkFrame(row1, fg_color="transparent")
        url_frame.pack(side="left", fill="x", expand=True, padx=(0, 12))
        ctk.CTkLabel(url_frame, text="URL del video original", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.input_url = ctk.CTkEntry(
            url_frame, 
            placeholder_text="https://youtube.com/watch?v=... o https://tiktok.com/...", 
            height=44, 
            fg_color=COLORS["bg_input"], 
            border_color=COLORS["border"],
            border_width=2,
            text_color=COLORS["text"], 
            corner_radius=10
        )
        self.input_url.pack(fill="x", pady=(5, 0))
        
        views_frame = ctk.CTkFrame(row1, fg_color="transparent")
        views_frame.pack(side="left")
        ctk.CTkLabel(views_frame, text="Views", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.input_views = ctk.CTkEntry(
            views_frame, 
            placeholder_text="1.2M", 
            width=110, 
            height=44, 
            fg_color=COLORS["bg_input"], 
            border_color=COLORS["border"],
            border_width=2,
            text_color=COLORS["text"], 
            corner_radius=10
        )
        self.input_views.pack(pady=(5, 0))
        
        # Nicho
        nicho_frame = ctk.CTkFrame(paso2_content, fg_color="transparent")
        nicho_frame.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(nicho_frame, text="Tu nicho para adaptar el analisis *", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.input_nicho = ctk.CTkEntry(
            nicho_frame,
            placeholder_text="Ej: Deportes, Anime, Tecnologia, Fitness, Cocina...",
            height=44,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["purple"],
            border_width=2,
            text_color=COLORS["text"],
            corner_radius=10
        )
        self.input_nicho.pack(fill="x", pady=(5, 0))

        # Ejemplos clickeables de nicho
        nicho_ejemplos = ctk.CTkFrame(nicho_frame, fg_color="transparent")
        nicho_ejemplos.pack(anchor="w", pady=(6, 0))
        ctk.CTkLabel(nicho_ejemplos, text="Ejemplos:", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="left")
        for ejemplo in ["Anime", "Futbol", "Gaming", "Fitness", "Cocina", "Tech"]:
            btn = ctk.CTkButton(
                nicho_ejemplos,
                text=ejemplo,
                fg_color=COLORS["bg_card_alt"],
                hover_color=COLORS["purple_dim"],
                text_color=COLORS["text_muted"],
                font=FONTS["tiny"],
                height=24,
                corner_radius=4,
                command=lambda e=ejemplo: self._set_nicho(e)
            )
            btn.pack(side="left", padx=(6, 0))
        
        # Transcripcion
        trans_frame = ctk.CTkFrame(paso2_content, fg_color="transparent")
        trans_frame.pack(fill="x")
        ctk.CTkLabel(trans_frame, text="Transcripcion / Texto del audio (mejora mucho el analisis)", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.input_transcripcion = ctk.CTkTextbox(
            trans_frame, 
            height=90, 
            fg_color=COLORS["bg_input"], 
            border_color=COLORS["border"],
            border_width=2,
            text_color=COLORS["text"], 
            corner_radius=10
        )
        self.input_transcripcion.pack(fill="x", pady=(5, 0))
        
        # ═══════════════════════════════════════════════════════════════════════
        # PASO 3: ANALIZAR
        # ═══════════════════════════════════════════════════════════════════════
        
        paso3 = self._crear_seccion(
            self.scroll, 
            3, 
            "Analizar con IA", 
            "La IA extraera la formula del video",
            COLORS["success"]
        )
        paso3.pack(fill="x", pady=(0, 16))
        
        paso3_content = ctk.CTkFrame(paso3, fg_color="transparent")
        paso3_content.pack(fill="x", padx=24, pady=(0, 24))
        
        # Info APIs
        api_info = ctk.CTkFrame(paso3_content, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["border"])
        api_info.pack(fill="x", pady=(0, 16))
        api_info_inner = ctk.CTkFrame(api_info, fg_color="transparent")
        api_info_inner.pack(fill="x", padx=16, pady=14)
        
        ctk.CTkLabel(api_info_inner, text="🧠 Claude (recomendado): Analiza las IMAGENES del video + texto", font=FONTS["body"], text_color=COLORS["info_light"]).pack(anchor="w")
        ctk.CTkLabel(api_info_inner, text="💬 DeepSeek: Solo analiza texto (mas barato pero menos preciso)", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 0))
        
        # Controles
        controles = ctk.CTkFrame(paso3_content, fg_color="transparent")
        controles.pack(fill="x")
        
        ctk.CTkLabel(controles, text="API:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
        
        self.combo_api = ctk.CTkComboBox(
            controles, 
            values=["Claude (analiza imagenes)", "DeepSeek (solo texto)"], 
            width=220, 
            height=48, 
            fg_color=COLORS["bg_input"], 
            border_color=COLORS["success"],
            border_width=2,
            button_color=COLORS["success"], 
            dropdown_fg_color=COLORS["bg_card"], 
            corner_radius=10
        )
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
        
        self._crear_boton_accion(
            controles, "Copiar Prompt", self.copiar_prompt, 
            principal=True, icono="📋", color=COLORS["orange"], width=160
        ).pack(side="left", padx=(0, 12))
        
        self.status_label = ctk.CTkLabel(controles, text="", font=FONTS["body_bold"], text_color=COLORS["text_muted"])
        self.status_label.pack(side="left", padx=15)
        
        # ═══════════════════════════════════════════════════════════════════════
        # RESULTADO
        # ═══════════════════════════════════════════════════════════════════════
        
        resultado_card = self._crear_seccion(
            self.scroll, 
            None, 
            "📊 Resultado del Analisis", 
            "Formula extraida y plantilla adaptada a tu nicho",
            COLORS["primary"]
        )
        resultado_card.pack(fill="x", pady=(0, 16))
        
        resultado_content = ctk.CTkFrame(resultado_card, fg_color="transparent")
        resultado_content.pack(fill="x", padx=24, pady=(0, 24))
        
        # Botones
        btns_frame = ctk.CTkFrame(resultado_content, fg_color="transparent")
        btns_frame.pack(fill="x", pady=(0, 12))
        
        self._crear_boton_accion(
            btns_frame, "Copiar", self.copiar_resultado, 
            principal=True, icono="📋", color=COLORS["success"], width=120
        ).pack(side="left", padx=(0, 10))
        
        self._crear_boton_accion(
            btns_frame, "Guardar", self.guardar_resultado, 
            principal=False, icono="💾", width=120
        ).pack(side="left", padx=(0, 10))
        
        self._crear_boton_accion(
            btns_frame, "Pegar", self.pegar_resultado, 
            principal=False, icono="📥", width=120
        ).pack(side="left")
        
        # Textbox resultado
        self.resultado_text = ctk.CTkTextbox(
            resultado_content, 
            height=350, 
            fg_color=COLORS["bg_input"], 
            border_color=COLORS["primary"],
            border_width=2,
            text_color=COLORS["text"], 
            corner_radius=12, 
            font=FONTS["body"]
        )
        self.resultado_text.pack(fill="x")
        
        placeholder = """El analisis aparecera aqui...

📌 FLUJO DE TRABAJO:
1. Selecciona un video viral que quieras "copiar"
2. Extrae los frames (10 es un buen numero)
3. Escribe tu nicho (ej: "Deportes")
4. Click en "ANALIZAR VIDEO"

📌 ALTERNATIVA SIN API:
1. Click en "Copiar Prompt"
2. Ve a claude.ai
3. Sube los frames de la carpeta temp_frames
4. Pega el prompt
5. Copia la respuesta y pegala aqui con "Pegar"
"""
        self.resultado_text.insert("1.0", placeholder)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # MÉTODOS FUNCIONALES (SIN CAMBIOS - PARTE TECNICA INTACTA)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _set_nicho(self, nicho: str):
        """Rellena el campo nicho con un ejemplo."""
        self.input_nicho.delete(0, "end")
        self.input_nicho.insert(0, nicho)

    def _cancelar_analisis(self):
        """Cancela el análisis actual."""
        self.cancelado = True
        self.status_label.configure(text="⚠️ Cancelado por el usuario", text_color=COLORS["warning_light"])
        self.analizando = False
        self.btn_analizar.configure(state="normal", text="🔬  ANALIZAR VIDEO")
        if hasattr(self, 'btn_cancelar'):
            self.btn_cancelar.pack_forget()
        if hasattr(self, 'timeout_id'):
            try:
                self.master.after_cancel(self.timeout_id)
            except Exception:
                pass

    def _mostrar_aviso_timeout(self):
        """Muestra aviso si el análisis está tardando mucho."""
        if self.analizando:
            self.status_label.configure(
                text="⏳ Tardando más de lo normal... Claude está procesando las imágenes. Puedes cancelar si lo deseas.",
                text_color=COLORS["warning_light"]
            )

    def _formatear_error(self, error: str) -> str:
        """Convierte errores tecnicos en mensajes amigables."""
        error_lower = error.lower()

        if "timeout" in error_lower or "timed out" in error_lower:
            return "La conexion tardo demasiado.\n\nPosibles causas:\n- Muchas imagenes enviadas\n- Internet lento\n- Servidores saturados\n\nIntenta con menos frames o mas tarde."

        if "401" in error or ("invalid" in error_lower and "key" in error_lower):
            return "API Key invalida o expirada.\n\nVe a Ajustes y verifica que tu API key este correcta."

        if "429" in error or "rate limit" in error_lower:
            return "Limite de uso alcanzado.\n\nHas hecho muchas peticiones. Espera unos minutos."

        if "500" in error or "502" in error or "503" in error:
            return "Error en los servidores de la API.\n\nNo es tu culpa. Intenta de nuevo en unos minutos."

        if "connection" in error_lower or "network" in error_lower:
            return "Error de conexion.\n\nVerifica tu internet e intenta de nuevo."

        if "too large" in error_lower or "payload" in error_lower:
            return "Las imagenes son demasiado grandes.\n\nIntenta con menos frames (5 en vez de 10)."

        return f"{error}\n\nSi el problema persiste, usa 'Copiar Prompt' y ve a claude.ai manualmente."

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
            except Exception as e:
                self.video_info_label.configure(text=f"⚠️ {Path(ruta).name} • Duracion desconocida (¿FFmpeg instalado?)", text_color=COLORS["warning_light"])
                self.video_duration = 60
    
    def extraer_frames(self):
        """Extrae frames del video con FFmpeg."""
        if not self.video_path:
            messagebox.showwarning("Aviso", "Primero selecciona un video")
            return
        
        num_frames = int(self.combo_frames.get().split()[0])
        self.frames_extraidos = []
        self.frames_base64 = []
        
        self.frames_status.configure(text="⏳ Extrayendo frames...", text_color=COLORS["warning_light"])
        self.master.update()
        
        temp_dir = Path("temp_frames")
        temp_dir.mkdir(exist_ok=True)
        
        for f in temp_dir.glob("*.jpg"):
            f.unlink()
        
        try:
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
            
            self.frames_status.configure(text=f"✅ {len(self.frames_extraidos)} frames extraidos", text_color=COLORS["success_light"])
        except Exception as e:
            self.frames_status.configure(text=f"❌ Error: {str(e)[:40]}", text_color=COLORS["error_light"])
            messagebox.showerror("Error", f"No se pudieron extraer los frames.\n\n¿Tienes FFmpeg instalado?\n\nError: {str(e)}")
    
    def abrir_carpeta_frames(self):
        """Abre la carpeta de frames."""
        temp_dir = Path("temp_frames")
        temp_dir.mkdir(exist_ok=True)
        
        if os.name == 'nt':
            os.startfile(str(temp_dir.absolute()))
        else:
            subprocess.run(['xdg-open', str(temp_dir.absolute())])
    
    def construir_prompt(self):
        """Construye el prompt para el análisis."""
        nicho = self.input_nicho.get() or "GENERAL"
        transcripcion = self.input_transcripcion.get("1.0", "end").strip()
        url = self.input_url.get().strip()
        views = self.input_views.get().strip()
        
        prompt = f"""🔬 ANÁLISIS DE VIDEO VIRAL

📊 DATOS DEL VIDEO:
• Duración: {self.video_duration:.1f} segundos
• Frames analizados: {len(self.frames_base64)}
• URL: {url if url else 'No proporcionada'}
• Views: {views if views else 'No especificadas'}
• NICHO DESTINO: {nicho.upper()}

⏱️ TIMESTAMPS DE LOS FRAMES:
"""
        for f in self.frames_base64:
            mins, secs = int(f['timestamp'] // 60), int(f['timestamp'] % 60)
            prompt += f"• Frame {f['index']+1}: {mins}:{secs:02d} ({f['timestamp']:.1f}s)\n"
        
        if transcripcion:
            prompt += f"\n📝 TRANSCRIPCIÓN/AUDIO:\n{transcripcion}\n"
        
        prompt += f"""

═══════════════════════════════════════════════════════════════════════
🎯 NECESITO QUE ANALICES Y ME DES:
═══════════════════════════════════════════════════════════════════════

1️⃣ **DECONSTRUCCIÓN VISUAL:**
   - ¿Qué pasa en cada frame clave?
   - ¿Dónde están los pattern interrupts (cambios visuales)?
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
            messagebox.showwarning("Aviso", "Primero extrae los frames del video")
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
        # Detección de estado inconsistente
        if self.analizando:
            try:
                btn_state = str(self.btn_analizar.cget("state"))
                if btn_state == "normal":
                    self.analizando = False
                else:
                    return
            except Exception:
                return

        if not self.frames_base64:
            messagebox.showwarning("Aviso", "Primero extrae los frames del video")
            return

        # Validacion de URL del video (opcional pero si se proporciona debe ser valida)
        url = self.input_url.get().strip()
        if url:
            if not url.startswith("http://") and not url.startswith("https://"):
                messagebox.showwarning(
                    "URL invalida",
                    "La URL del video debe comenzar con http:// o https://\n\nEjemplo: https://youtube.com/watch?v=...\n\nSi no tienes la URL, deja el campo vacio."
                )
                return

        # Validacion de nicho no vacio
        nicho = self.input_nicho.get().strip()
        if not nicho:
            messagebox.showwarning(
                "Nicho requerido",
                "Escribe tu nicho para que el analisis este adaptado.\n\nEjemplos: Deportes, Anime, Tecnologia, Fitness, Cocina..."
            )
            return

        # Validacion de longitud minima del nicho
        if len(nicho) < 3:
            messagebox.showwarning(
                "Nicho muy corto",
                f"El nicho debe tener al menos 3 caracteres.\n\nActualmente tiene {len(nicho)} caracteres.\n\nEjemplos: Anime, Fitness, Gaming..."
            )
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

        # Mostrar botón cancelar
        if not hasattr(self, 'btn_cancelar') or not self.btn_cancelar.winfo_exists():
            self.btn_cancelar = ctk.CTkButton(
                self.status_label.master,
                text="✕ Cancelar",
                fg_color=COLORS["error"],
                hover_color=COLORS["error_light"],
                text_color="#FFFFFF",
                font=FONTS["small"],
                height=32,
                width=100,
                corner_radius=8,
                command=self._cancelar_analisis
            )
        self.btn_cancelar.pack(side="left", padx=(10, 0))

        # Timer para aviso si tarda mucho (60 segundos)
        self.timeout_id = self.master.after(60000, self._mostrar_aviso_timeout)

        def proceso():
            try:
                if self.cancelado:
                    return

                prompt = self.construir_prompt()

                if self.cancelado:
                    return

                if provider == "claude":
                    self.master.after(0, lambda: self.status_label.configure(text="🖼️ Enviando imagenes a Claude (puede tardar 1-2 min)..."))
                    resultado = self.llamar_claude(api_key, prompt)
                else:
                    self.master.after(0, lambda: self.status_label.configure(text="💬 Enviando texto a DeepSeek..."))
                    resultado = self.llamar_deepseek(api_key, prompt)

                if self.cancelado:
                    return

                self.master.after(0, lambda: self.mostrar_resultado(resultado))
                self.master.after(0, lambda: self.status_label.configure(text="✅ Analisis completado", text_color=COLORS["success_light"]))

            except Exception as e:
                if self.cancelado:
                    return
                error_msg = self._formatear_error(str(e))
                self.master.after(0, lambda: self.status_label.configure(text="❌ Error", text_color=COLORS["error_light"]))
                self.master.after(0, lambda em=error_msg: messagebox.showerror("Error", f"Error al analizar:\n\n{em}"))

            finally:
                self.analizando = False
                # Cancelar timeout
                if hasattr(self, 'timeout_id'):
                    try:
                        self.master.after_cancel(self.timeout_id)
                    except Exception:
                        pass
                # Ocultar botón cancelar
                def cleanup():
                    self.btn_analizar.configure(state="normal", text="🔬  ANALIZAR VIDEO")
                    if hasattr(self, 'btn_cancelar') and self.btn_cancelar.winfo_exists():
                        self.btn_cancelar.pack_forget()
                self.master.after(0, cleanup)

        thread = threading.Thread(target=proceso, daemon=True)
        thread.start()
    
    def llamar_claude(self, api_key, prompt):
        """Llama a Claude con imágenes usando el cliente centralizado."""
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
            # Fallback si no esta disponible el cliente centralizado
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
                error_msg = response.json().get('error', {}).get('message', 'Error desconocido')
                raise Exception(f"Error API Claude ({response.status_code}): {error_msg}")
    
    def llamar_deepseek(self, api_key, prompt):
        """Llama a DeepSeek (solo texto) usando el cliente centralizado."""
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
            # Fallback si no esta disponible el cliente centralizado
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
            'url': self.input_url.get() or '',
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
