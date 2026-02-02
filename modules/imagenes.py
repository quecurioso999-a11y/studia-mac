#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║           🖼️ GENERADOR DE IMÁGENES - STUD.I.A ULTIMATE                        ║
║                                                                               ║
║  OPCIONES:                                                                    ║
║  1. GenAIPro API (genaipro.vn) - Acceso a Google Imagen/VEO                  ║
║  2. Replicate API - Flux/NanoBanana                                          ║
║  3. Exportar para Extensiones (Grok/VEO Automation)                          ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import time
import threading
import requests
import queue
from pathlib import Path
from datetime import datetime
from typing import Optional, Callable

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox

# Importar sistema compartido
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from shared.config import config
    from shared.data import shared_data, get_current_prompts, set_current_prompts
    STANDALONE = False
except ImportError:
    STANDALONE = True

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN
# ═══════════════════════════════════════════════════════════════════════════════

# GenAIPro API (proxy a Google Imagen/VEO)
GENAIPRO_BASE_URL = "https://genaipro.vn/api/v1"

# Replicate API
REPLICATE_BASE_URL = "https://api.replicate.com/v1"

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN VISUAL
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    "bg_dark": "#0d0d12",
    "bg_medium": "#13131a",
    "bg_light": "#1a1a24",
    "bg_card": "#1e1e2a",
    "bg_input": "#16162a",
    "bg_hover": "#252535",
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
    "text_secondary": "#cbd5e1",
    "text_muted": "#64748b",
    "border": "#2d2d3a",
    "border_light": "#3d3d4a",
}

FONTS = {
    "title": ("Segoe UI", 20, "bold"),
    "subtitle": ("Segoe UI", 14, "bold"),
    "body": ("Segoe UI", 12),
    "small": ("Segoe UI", 11),
    "tiny": ("Segoe UI", 10),
}

# ═══════════════════════════════════════════════════════════════════════════════
# APIS DISPONIBLES
# ═══════════════════════════════════════════════════════════════════════════════

APIS_INFO = {
    # GenAIPro (Google Imagen)
    "genaipro": {
        "nombre": "🌟 GenAIPro (Google Imagen)",
        "precio": "~créditos",
        "icon": "🌟",
        "descripcion": "Google Imagen vía genaipro.vn",
        "provider": "genaipro"
    },
    # Replicate
    "flux-schnell": {
        "nombre": "⚡ Flux Schnell",
        "model": "black-forest-labs/flux-schnell",
        "precio": "$0.003/img",
        "icon": "⚡",
        "descripcion": "Súper rápido y barato",
        "provider": "replicate"
    },
    "flux-dev": {
        "nombre": "🎨 Flux Dev",
        "model": "black-forest-labs/flux-dev",
        "precio": "$0.025/img",
        "icon": "🎨",
        "descripcion": "Alta calidad",
        "provider": "replicate"
    },
}

ASPECT_RATIOS = {
    "9:16": {"genaipro": "IMAGE_ASPECT_RATIO_PORTRAIT", "replicate": "9:16", "desc": "📱 Vertical (TikTok/Reels)"},
    "16:9": {"genaipro": "IMAGE_ASPECT_RATIO_LANDSCAPE", "replicate": "16:9", "desc": "🖥️ Horizontal (YouTube)"},
    "1:1": {"genaipro": "IMAGE_ASPECT_RATIO_SQUARE", "replicate": "1:1", "desc": "⬛ Cuadrado (Instagram)"},
}

# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class GeneradorImagenesGUI:
    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame or root
        
        if not embedded:
            ctk.set_appearance_mode("dark")
            self.root.title("🖼️ Generador de Imágenes - STUD.I.A")
            self.root.geometry("950x900")
            self.root.configure(fg_color=COLORS["bg_dark"])
        
        # Variables
        self.json_path = tk.StringVar()
        self.genaipro_key = tk.StringVar()
        self.replicate_key = tk.StringVar()
        self.output_folder = tk.StringVar(value="")
        self.api_type = tk.StringVar(value="genaipro")
        self.aspect_ratio = tk.StringVar(value="9:16")
        self.start_from = tk.IntVar(value=1)
        self.end_at = tk.StringVar(value="")
        self.skip_existing = tk.BooleanVar(value=True)
        self.padding = tk.IntVar(value=3)
        
        self.running = False
        self.stop_requested = False
        self.json_data = None
        self.stats = {"generadas": 0, "saltadas": 0, "errores": 0}
        self.log_queue = queue.Queue()
        
        # Cargar keys guardadas
        self._load_saved_keys()
        
        # Suscribirse a prompts
        if not STANDALONE:
            try:
                shared_data.subscribe("prompts_ready", self._on_prompts_received)
            except:
                pass
        
        self.crear_interfaz()
        self.check_logs()
    
    def _load_saved_keys(self):
        """Carga API keys guardadas."""
        config_file = Path(__file__).parent.parent / "output" / "config.json"
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    data = json.load(f)
                    self.genaipro_key.set(data.get("genaipro_key", ""))
                    self.replicate_key.set(data.get("replicate_key", ""))
            except:
                pass
    
    def _save_keys(self):
        """Guarda API keys."""
        config_file = Path(__file__).parent.parent / "output" / "config.json"
        config_file.parent.mkdir(exist_ok=True)
        
        data = {}
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    data = json.load(f)
            except:
                pass
        
        data["genaipro_key"] = self.genaipro_key.get()
        data["replicate_key"] = self.replicate_key.get()
        
        with open(config_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def _on_prompts_received(self, prompts_json):
        if prompts_json:
            self.json_data = prompts_json
            n = len(prompts_json.get("escenas", []))
            self.add_log(f"✅ JSON recibido desde Prompts: {n} escenas")
    
    def crear_interfaz(self):
        """Crea la interfaz visual."""
        container = self.parent_frame if self.embedded else self.root
        
        main_frame = ctk.CTkScrollableFrame(
            container,
            fg_color=COLORS["bg_dark"],
            scrollbar_button_color=COLORS["bg_hover"]
        )
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # ═══════════════════════════════════════════════════════════════
        # HEADER
        # ═══════════════════════════════════════════════════════════════
        header = ctk.CTkFrame(main_frame, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            header,
            text="🖼️  Generador de Imágenes",
            font=FONTS["title"],
            text_color=COLORS["text"]
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            header,
            text="GenAIPro (Google) • Replicate (Flux) • Exportar para Grok/VEO",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(5, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # TABS: API vs EXPORTAR
        # ═══════════════════════════════════════════════════════════════
        tabs = ctk.CTkTabview(main_frame, fg_color=COLORS["bg_card"])
        tabs.pack(fill="both", expand=True)
        
        tab_api = tabs.add("🔌 Generar con API")
        tab_export = tabs.add("📤 Exportar para Extensiones")
        
        # ═══════════════════════════════════════════════════════════════
        # TAB 1: GENERAR CON API
        # ═══════════════════════════════════════════════════════════════
        self._crear_tab_api(tab_api)
        
        # ═══════════════════════════════════════════════════════════════
        # TAB 2: EXPORTAR PARA EXTENSIONES
        # ═══════════════════════════════════════════════════════════════
        self._crear_tab_export(tab_export)
    
    def _crear_tab_api(self, parent):
        """Crea la pestaña de generación con API."""
        # JSON
        json_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_light"], corner_radius=12)
        json_frame.pack(fill="x", padx=15, pady=(15, 10))
        json_inner = ctk.CTkFrame(json_frame, fg_color="transparent")
        json_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(json_inner, text="📁 Archivo JSON de Prompts", font=FONTS["subtitle"], text_color=COLORS["cyan"]).pack(anchor="w")
        
        json_row = ctk.CTkFrame(json_inner, fg_color="transparent")
        json_row.pack(fill="x", pady=(8, 0))
        
        if not STANDALONE:
            ctk.CTkButton(
                json_row, text="📥 Cargar de Prompts", font=FONTS["small"],
                fg_color=COLORS["cyan"], hover_color="#00b8e6", text_color=COLORS["bg_dark"],
                height=36, command=self._cargar_json_de_modulo
            ).pack(side="left", padx=(0, 10))
        
        ctk.CTkEntry(
            json_row, textvariable=self.json_path, height=36, font=FONTS["small"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border"], corner_radius=8,
            placeholder_text="Selecciona archivo JSON..."
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(
            json_row, text="📄 Examinar", font=FONTS["small"],
            fg_color=COLORS["bg_hover"], hover_color=COLORS["border"],
            height=36, command=self._seleccionar_json
        ).pack(side="right")
        
        # API KEYS
        keys_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_light"], corner_radius=12)
        keys_frame.pack(fill="x", padx=15, pady=(0, 10))
        keys_inner = ctk.CTkFrame(keys_frame, fg_color="transparent")
        keys_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(keys_inner, text="🔑 API Keys", font=FONTS["subtitle"], text_color=COLORS["yellow"]).pack(anchor="w")
        
        # GenAIPro key
        key1_row = ctk.CTkFrame(keys_inner, fg_color="transparent")
        key1_row.pack(fill="x", pady=(8, 5))
        ctk.CTkLabel(key1_row, text="GenAIPro:", font=FONTS["body"], text_color=COLORS["text"], width=100).pack(side="left")
        ctk.CTkEntry(
            key1_row, textvariable=self.genaipro_key, show="•", height=36, font=FONTS["small"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border"], corner_radius=8
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(
            key1_row, text="Test", font=FONTS["small"], width=60, height=36,
            fg_color=COLORS["green"], hover_color="#16a34a",
            command=self._test_genaipro
        ).pack(side="right")
        
        # Replicate key
        key2_row = ctk.CTkFrame(keys_inner, fg_color="transparent")
        key2_row.pack(fill="x", pady=(0, 5))
        ctk.CTkLabel(key2_row, text="Replicate:", font=FONTS["body"], text_color=COLORS["text"], width=100).pack(side="left")
        ctk.CTkEntry(
            key2_row, textvariable=self.replicate_key, show="•", height=36, font=FONTS["small"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border"], corner_radius=8
        ).pack(side="left", fill="x", expand=True)
        
        # MODELO
        model_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_light"], corner_radius=12)
        model_frame.pack(fill="x", padx=15, pady=(0, 10))
        model_inner = ctk.CTkFrame(model_frame, fg_color="transparent")
        model_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(model_inner, text="🤖 Modelo/API", font=FONTS["subtitle"], text_color=COLORS["primary"]).pack(anchor="w")
        
        models_row = ctk.CTkFrame(model_inner, fg_color="transparent")
        models_row.pack(fill="x", pady=(8, 0))
        
        for api_id, info in APIS_INFO.items():
            ctk.CTkRadioButton(
                models_row, text=info["nombre"], variable=self.api_type, value=api_id,
                font=FONTS["body"], text_color=COLORS["text"],
                fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"]
            ).pack(side="left", padx=(0, 20))
        
        # ASPECT RATIO
        ratio_row = ctk.CTkFrame(model_inner, fg_color="transparent")
        ratio_row.pack(fill="x", pady=(10, 0))
        
        ctk.CTkLabel(ratio_row, text="📐 Aspecto:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left")
        
        for ratio, data in ASPECT_RATIOS.items():
            ctk.CTkRadioButton(
                ratio_row, text=data["desc"], variable=self.aspect_ratio, value=ratio,
                font=FONTS["small"], text_color=COLORS["text"],
                fg_color=COLORS["secondary"], hover_color=COLORS["primary_hover"]
            ).pack(side="left", padx=(15, 0))
        
        # CONFIGURACIÓN
        config_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_light"], corner_radius=12)
        config_frame.pack(fill="x", padx=15, pady=(0, 10))
        config_inner = ctk.CTkFrame(config_frame, fg_color="transparent")
        config_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(config_inner, text="⚙️ Configuración", font=FONTS["subtitle"], text_color=COLORS["orange"]).pack(anchor="w")
        
        # Carpeta salida
        out_row = ctk.CTkFrame(config_inner, fg_color="transparent")
        out_row.pack(fill="x", pady=(8, 5))
        ctk.CTkLabel(out_row, text="Carpeta salida:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left")
        ctk.CTkEntry(
            out_row, textvariable=self.output_folder, height=36, font=FONTS["small"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border"], corner_radius=8
        ).pack(side="left", fill="x", expand=True, padx=10)
        ctk.CTkButton(
            out_row, text="📂", font=FONTS["body"], width=40, height=36,
            fg_color=COLORS["bg_hover"], hover_color=COLORS["border"],
            command=self._seleccionar_carpeta
        ).pack(side="right")
        
        # Rango
        range_row = ctk.CTkFrame(config_inner, fg_color="transparent")
        range_row.pack(fill="x", pady=(0, 5))
        
        ctk.CTkLabel(range_row, text="Desde:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left")
        ctk.CTkEntry(range_row, textvariable=self.start_from, width=60, height=36, fg_color=COLORS["bg_input"], border_color=COLORS["border"]).pack(side="left", padx=5)
        
        ctk.CTkLabel(range_row, text="Hasta:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left", padx=(15, 0))
        ctk.CTkEntry(range_row, textvariable=self.end_at, width=60, height=36, fg_color=COLORS["bg_input"], border_color=COLORS["border"], placeholder_text="fin").pack(side="left", padx=5)
        
        ctk.CTkCheckBox(
            range_row, text="Saltar existentes", variable=self.skip_existing,
            font=FONTS["body"], text_color=COLORS["text"],
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"]
        ).pack(side="left", padx=(20, 0))
        
        # PROGRESO
        progress_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_light"], corner_radius=12)
        progress_frame.pack(fill="x", padx=15, pady=(0, 10))
        progress_inner = ctk.CTkFrame(progress_frame, fg_color="transparent")
        progress_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(progress_inner, text="📊 Progreso", font=FONTS["subtitle"], text_color=COLORS["green"]).pack(anchor="w")
        
        self.progress = ctk.CTkProgressBar(progress_inner, height=12, corner_radius=6, fg_color=COLORS["bg_input"], progress_color=COLORS["cyan"])
        self.progress.pack(fill="x", pady=(8, 5))
        self.progress.set(0)
        
        self.lbl_progreso = ctk.CTkLabel(progress_inner, text="✨ Listo para generar", font=FONTS["body"], text_color=COLORS["green"])
        self.lbl_progreso.pack(anchor="w")
        
        # Log
        self.log_text = tk.Text(
            progress_inner, height=6, bg=COLORS["bg_input"], fg=COLORS["text"],
            font=("Consolas", 10), borderwidth=0, highlightthickness=0, wrap="word"
        )
        self.log_text.pack(fill="x", pady=(10, 0))
        self.log_text.insert("end", "🖼️ Generador listo\n")
        self.log_text.config(state="disabled")
        
        # BOTONES
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(fill="x", padx=15, pady=(5, 15))
        
        self.btn_iniciar = ctk.CTkButton(
            btn_frame, text="▶  INICIAR GENERACIÓN", font=("Segoe UI", 14, "bold"),
            fg_color=COLORS["green"], hover_color="#16a34a", height=50, corner_radius=12,
            command=self._iniciar_generacion
        )
        self.btn_iniciar.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.btn_detener = ctk.CTkButton(
            btn_frame, text="⏹ Detener", font=FONTS["body"],
            fg_color=COLORS["red"], hover_color="#dc2626", height=50, width=120,
            corner_radius=12, state="disabled", command=self._detener_generacion
        )
        self.btn_detener.pack(side="right")
    
    def _crear_tab_export(self, parent):
        """Crea la pestaña de exportar para extensiones."""
        # Info
        info_frame = ctk.CTkFrame(parent, fg_color="#1e3a5f", corner_radius=12)
        info_frame.pack(fill="x", padx=15, pady=15)
        info_inner = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            info_inner,
            text="📤 Exportar Prompts para Extensiones de Automatización",
            font=FONTS["subtitle"],
            text_color=COLORS["cyan"]
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            info_inner,
            text="""Exporta los prompts en formato .txt para usar con:

• Grok Automation (Chrome Extension) → grok.com/imagine
• VEO Automation (Chrome Extension) → Google VEO3

Las extensiones automatizan: pegar prompt → generar → descargar
¡Gratis y sin límites de API!""",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
            justify="left"
        ).pack(anchor="w", pady=(8, 0))
        
        # Links
        links_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_light"], corner_radius=12)
        links_frame.pack(fill="x", padx=15, pady=(0, 15))
        links_inner = ctk.CTkFrame(links_frame, fg_color="transparent")
        links_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(links_inner, text="🔗 Instalar Extensiones:", font=FONTS["subtitle"], text_color=COLORS["yellow"]).pack(anchor="w")
        
        ctk.CTkLabel(
            links_inner,
            text="Grok: chrome.google.com/webstore → buscar 'Grok Automation'\nVEO: chrome.google.com/webstore → buscar 'VEO Automation'",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            justify="left"
        ).pack(anchor="w", pady=(5, 0))
        
        # JSON source
        json_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_light"], corner_radius=12)
        json_frame.pack(fill="x", padx=15, pady=(0, 15))
        json_inner = ctk.CTkFrame(json_frame, fg_color="transparent")
        json_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(json_inner, text="📁 Fuente de Prompts", font=FONTS["subtitle"], text_color=COLORS["primary"]).pack(anchor="w")
        
        json_row = ctk.CTkFrame(json_inner, fg_color="transparent")
        json_row.pack(fill="x", pady=(8, 0))
        
        if not STANDALONE:
            ctk.CTkButton(
                json_row, text="📥 Cargar de Prompts", font=FONTS["small"],
                fg_color=COLORS["cyan"], hover_color="#00b8e6", text_color=COLORS["bg_dark"],
                height=36, command=self._cargar_json_de_modulo
            ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            json_row, text="📄 Cargar JSON", font=FONTS["small"],
            fg_color=COLORS["bg_hover"], hover_color=COLORS["border"],
            height=36, command=self._seleccionar_json
        ).pack(side="left")
        
        self.export_status = ctk.CTkLabel(
            json_inner, text="⏳ Carga un JSON para exportar", font=FONTS["body"], text_color=COLORS["text_muted"]
        )
        self.export_status.pack(anchor="w", pady=(10, 0))
        
        # Opciones de exportación
        opts_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_light"], corner_radius=12)
        opts_frame.pack(fill="x", padx=15, pady=(0, 15))
        opts_inner = ctk.CTkFrame(opts_frame, fg_color="transparent")
        opts_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(opts_inner, text="⚙️ Formato de Exportación", font=FONTS["subtitle"], text_color=COLORS["orange"]).pack(anchor="w")
        
        self.export_format = tk.StringVar(value="grok")
        
        formats_row = ctk.CTkFrame(opts_inner, fg_color="transparent")
        formats_row.pack(fill="x", pady=(8, 0))
        
        ctk.CTkRadioButton(
            formats_row, text="🤖 Grok (un prompt por línea, separados por línea vacía)",
            variable=self.export_format, value="grok",
            font=FONTS["body"], text_color=COLORS["text"],
            fg_color=COLORS["primary"]
        ).pack(anchor="w", pady=3)
        
        ctk.CTkRadioButton(
            formats_row, text="🎬 VEO (mismo formato, compatible)",
            variable=self.export_format, value="veo",
            font=FONTS["body"], text_color=COLORS["text"],
            fg_color=COLORS["primary"]
        ).pack(anchor="w", pady=3)
        
        # Botones de exportación
        export_btns = ctk.CTkFrame(parent, fg_color="transparent")
        export_btns.pack(fill="x", padx=15, pady=(0, 15))
        
        ctk.CTkButton(
            export_btns,
            text="📤  EXPORTAR PROMPTS (.txt)",
            font=("Segoe UI", 14, "bold"),
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=50,
            corner_radius=12,
            command=self._exportar_prompts
        ).pack(fill="x", pady=(0, 10))
        
        ctk.CTkButton(
            export_btns,
            text="📋  COPIAR AL PORTAPAPELES",
            font=FONTS["body"],
            fg_color=COLORS["secondary"],
            hover_color=COLORS["primary"],
            height=40,
            corner_radius=10,
            command=self._copiar_prompts
        ).pack(fill="x")
        
        # Preview
        preview_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_light"], corner_radius=12)
        preview_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        preview_inner = ctk.CTkFrame(preview_frame, fg_color="transparent")
        preview_inner.pack(fill="both", expand=True, padx=15, pady=12)
        
        ctk.CTkLabel(preview_inner, text="👁️ Vista Previa", font=FONTS["subtitle"], text_color=COLORS["green"]).pack(anchor="w")
        
        self.preview_text = ctk.CTkTextbox(
            preview_inner, height=200, font=("Consolas", 11),
            fg_color=COLORS["bg_input"], border_color=COLORS["border"],
            border_width=1, corner_radius=8
        )
        self.preview_text.pack(fill="both", expand=True, pady=(8, 0))
        self.preview_text.insert("1.0", "Los prompts aparecerán aquí al cargar un JSON...")

    # ═══════════════════════════════════════════════════════════════════════════
    # MÉTODOS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_log(self, msg):
        self.log_queue.put(msg)
    
    def check_logs(self):
        while not self.log_queue.empty():
            msg = self.log_queue.get()
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.log_text.config(state="normal")
            self.log_text.insert("end", f"[{timestamp}] {msg}\n")
            self.log_text.see("end")
            self.log_text.config(state="disabled")
        self.root.after(100, self.check_logs)
    
    def _cargar_json_de_modulo(self):
        if STANDALONE:
            messagebox.showinfo("Info", "Solo disponible en STUD.I.A ULTIMATE")
            return
        try:
            prompts = get_current_prompts()
            if prompts:
                self.json_data = prompts
                n = len(prompts.get("escenas", []))
                self.add_log(f"✅ JSON cargado: {n} escenas")
                self._actualizar_preview()
                if hasattr(self, 'export_status'):
                    self.export_status.configure(text=f"✅ {n} prompts cargados")
            else:
                messagebox.showinfo("Info", "No hay prompts. Genera primero en el módulo Prompts.")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def _seleccionar_json(self):
        filepath = filedialog.askopenfilename(
            title="Seleccionar JSON",
            filetypes=[("JSON", "*.json"), ("Todos", "*.*")]
        )
        if filepath:
            self.json_path.set(filepath)
            self.output_folder.set(str(Path(filepath).parent / "imagenes_generadas"))
            self._cargar_json(filepath)
    
    def _cargar_json(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                self.json_data = json.load(f)
            n = len(self.json_data.get("escenas", self.json_data.get("scenes", [])))
            self.add_log(f"✅ JSON cargado: {n} escenas")
            self._actualizar_preview()
            if hasattr(self, 'export_status'):
                self.export_status.configure(text=f"✅ {n} prompts cargados")
        except Exception as e:
            self.add_log(f"❌ Error: {e}")
    
    def _actualizar_preview(self):
        """Actualiza la vista previa de prompts."""
        if not self.json_data:
            return
        
        escenas = self.json_data.get("escenas", self.json_data.get("scenes", []))
        prompts = []
        
        for i, escena in enumerate(escenas[:10], 1):  # Max 10 para preview
            prompt = escena.get("prompt_en", escena.get("prompt", ""))
            if prompt:
                prompts.append(f"--- Escena {i} ---\n{prompt}")
        
        if len(escenas) > 10:
            prompts.append(f"\n... y {len(escenas) - 10} prompts más")
        
        self.preview_text.delete("1.0", "end")
        self.preview_text.insert("1.0", "\n\n".join(prompts))
    
    def _seleccionar_carpeta(self):
        folder = filedialog.askdirectory(title="Carpeta de salida")
        if folder:
            self.output_folder.set(folder)
    
    def _test_genaipro(self):
        """Test conexión GenAIPro."""
        key = self.genaipro_key.get().strip()
        if not key:
            messagebox.showwarning("Aviso", "Introduce la API key de GenAIPro")
            return
        
        try:
            r = requests.get(
                f"{GENAIPRO_BASE_URL}/veo/me",
                headers={"Authorization": f"Bearer {key}"},
                timeout=10
            )
            if r.status_code == 200:
                data = r.json()
                credits = data.get('available_quota', '?')
                total = data.get('total_quota', '?')
                messagebox.showinfo("✅ Conexión OK", f"Créditos: {credits}/{total}")
                self._save_keys()
            else:
                messagebox.showerror("Error", f"Error {r.status_code}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def _exportar_prompts(self):
        """Exporta prompts a archivo .txt."""
        if not self.json_data:
            messagebox.showwarning("Aviso", "Primero carga un JSON")
            return
        
        escenas = self.json_data.get("escenas", self.json_data.get("scenes", []))
        if not escenas:
            messagebox.showwarning("Aviso", "No hay prompts en el JSON")
            return
        
        # Construir contenido
        prompts = []
        for escena in escenas:
            prompt = escena.get("prompt_en", escena.get("prompt", ""))
            if prompt:
                prompts.append(prompt)
        
        # Formato: un prompt por bloque, separados por línea vacía
        content = "\n\n".join(prompts)
        
        # Guardar
        filepath = filedialog.asksaveasfilename(
            title="Guardar prompts",
            defaultextension=".txt",
            filetypes=[("Text", "*.txt")],
            initialfile=f"prompts_{self.export_format.get()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        
        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            messagebox.showinfo("✅ Exportado", f"Guardado: {filepath}\n\n{len(prompts)} prompts listos para importar en la extensión.")
    
    def _copiar_prompts(self):
        """Copia prompts al portapapeles."""
        if not self.json_data:
            messagebox.showwarning("Aviso", "Primero carga un JSON")
            return
        
        escenas = self.json_data.get("escenas", self.json_data.get("scenes", []))
        prompts = []
        for escena in escenas:
            prompt = escena.get("prompt_en", escena.get("prompt", ""))
            if prompt:
                prompts.append(prompt)
        
        content = "\n\n".join(prompts)
        
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        messagebox.showinfo("✅ Copiado", f"{len(prompts)} prompts copiados al portapapeles.\n\nPégalos en la extensión Grok/VEO Automation.")
    
    def _iniciar_generacion(self):
        """Inicia generación con API."""
        if not self.json_data:
            messagebox.showwarning("Aviso", "Primero carga un JSON")
            return
        
        api_type = self.api_type.get()
        
        if api_type == "genaipro" and not self.genaipro_key.get().strip():
            messagebox.showwarning("Aviso", "Introduce la API key de GenAIPro")
            return
        
        if api_type in ["flux-schnell", "flux-dev"] and not self.replicate_key.get().strip():
            messagebox.showwarning("Aviso", "Introduce la API key de Replicate")
            return
        
        if not self.output_folder.get().strip():
            messagebox.showwarning("Aviso", "Selecciona carpeta de salida")
            return
        
        self._save_keys()
        
        self.running = True
        self.stop_requested = False
        self.btn_iniciar.configure(state="disabled", text="⏳ Generando...")
        self.btn_detener.configure(state="normal")
        
        thread = threading.Thread(target=self._generar_imagenes_thread, daemon=True)
        thread.start()
    
    def _detener_generacion(self):
        self.stop_requested = True
        self.add_log("⏹ Deteniendo...")
    
    def _generar_imagenes_thread(self):
        """Thread de generación."""
        try:
            escenas = self.json_data.get("escenas", self.json_data.get("scenes", []))
            output_dir = Path(self.output_folder.get())
            output_dir.mkdir(parents=True, exist_ok=True)
            
            start = self.start_from.get() - 1
            end = int(self.end_at.get()) if self.end_at.get().strip() else len(escenas)
            escenas_filtradas = escenas[start:end]
            
            total = len(escenas_filtradas)
            api_type = self.api_type.get()
            
            self.add_log(f"🚀 Generando {total} imágenes con {api_type}")
            self.stats = {"generadas": 0, "saltadas": 0, "errores": 0}
            
            for i, escena in enumerate(escenas_filtradas):
                if self.stop_requested:
                    break
                
                idx = start + i + 1
                filename = f"{str(idx).zfill(self.padding.get())}.png"
                filepath = output_dir / filename
                
                if self.skip_existing.get() and filepath.exists():
                    self.stats["saltadas"] += 1
                    continue
                
                prompt = escena.get("prompt_en", escena.get("prompt", ""))
                if not prompt:
                    self.stats["errores"] += 1
                    continue
                
                self.lbl_progreso.configure(text=f"Generando {idx}/{start + total}...")
                self.progress.set((i + 1) / total)
                
                try:
                    if api_type == "genaipro":
                        image_url = self._generar_genaipro(prompt)
                    else:
                        image_url = self._generar_replicate(prompt, api_type)
                    
                    if image_url:
                        self._descargar_imagen(image_url, filepath)
                        self.stats["generadas"] += 1
                        self.add_log(f"✅ {idx}: {filename}")
                    else:
                        self.stats["errores"] += 1
                        self.add_log(f"❌ {idx}: sin URL")
                        
                except Exception as e:
                    self.stats["errores"] += 1
                    self.add_log(f"❌ {idx}: {str(e)[:50]}")
                
                time.sleep(1)
            
            self.add_log("═" * 30)
            self.add_log(f"✅ Generadas: {self.stats['generadas']}")
            self.add_log(f"⏭ Saltadas: {self.stats['saltadas']}")
            self.add_log(f"❌ Errores: {self.stats['errores']}")
            self.lbl_progreso.configure(text="✅ Completado")
            
        except Exception as e:
            self.add_log(f"❌ Error: {e}")
        finally:
            self.running = False
            self.root.after(0, lambda: self.btn_iniciar.configure(state="normal", text="▶  INICIAR GENERACIÓN"))
            self.root.after(0, lambda: self.btn_detener.configure(state="disabled"))
    
    def _generar_genaipro(self, prompt):
        """Genera imagen con GenAIPro API."""
        key = self.genaipro_key.get().strip()
        aspect = ASPECT_RATIOS[self.aspect_ratio.get()]["genaipro"]
        
        response = requests.post(
            f"{GENAIPRO_BASE_URL}/veo/create-image",
            headers={"Authorization": f"Bearer {key}"},
            data={
                "prompt": prompt[:1000],
                "aspect_ratio": aspect,
                "number_of_images": "1"
            },
            timeout=180
        )
        
        # Parsear respuesta streaming
        for line in response.text.split('\n'):
            if 'file_urls' in line and 'data:' in line:
                try:
                    data = json.loads(line.split('data:')[1])
                    if data.get('file_urls'):
                        return data['file_urls'][0]
                except:
                    pass
            if 'error' in line and 'data:' in line:
                try:
                    data = json.loads(line.split('data:')[1])
                    raise Exception(data.get('error', 'Error desconocido'))
                except json.JSONDecodeError:
                    pass
        
        return None
    
    def _generar_replicate(self, prompt, model_id):
        """Genera imagen con Replicate API."""
        key = self.replicate_key.get().strip()
        model = APIS_INFO[model_id]["model"]
        
        headers = {
            "Authorization": f"Token {key}",
            "Content-Type": "application/json"
        }
        
        response = requests.post(
            f"{REPLICATE_BASE_URL}/predictions",
            headers=headers,
            json={
                "version": model,
                "input": {
                    "prompt": prompt,
                    "aspect_ratio": self.aspect_ratio.get()
                }
            },
            timeout=30
        )
        
        if response.status_code != 201:
            raise Exception(f"API error: {response.status_code}")
        
        prediction = response.json()
        prediction_id = prediction.get("id")
        
        # Poll for result
        for _ in range(60):
            time.sleep(2)
            
            status_response = requests.get(
                f"{REPLICATE_BASE_URL}/predictions/{prediction_id}",
                headers=headers
            )
            
            result = status_response.json()
            status = result.get("status")
            
            if status == "succeeded":
                output = result.get("output")
                if isinstance(output, list) and output:
                    return output[0]
                return output
            elif status == "failed":
                raise Exception(result.get("error", "Generation failed"))
        
        raise Exception("Timeout")
    
    def _descargar_imagen(self, url, filepath):
        """Descarga imagen desde URL."""
        response = requests.get(url, timeout=60)
        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                f.write(response.content)
        else:
            raise Exception(f"Download failed: {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# STANDALONE
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title("🖼️ Generador de Imágenes - STUD.I.A")
    root.geometry("950x900")
    root.configure(fg_color=COLORS["bg_dark"])
    GeneradorImagenesGUI(root, embedded=False)
    root.mainloop()


if __name__ == "__main__":
    main()
