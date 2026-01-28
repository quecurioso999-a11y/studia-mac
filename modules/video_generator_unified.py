#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
STUD.I.A ULTIMATE - MÓDULO UNIFICADO DE VIDEO v2.0
3 Opciones: Veo 3 (Manual) | LTX-2 RunPod (Cloud) | LTX-2 Local (GPU)
═══════════════════════════════════════════════════════════════════════════════

Ofrece al usuario la mejor opción según su situación:
- Veo 3 (G2G): Máxima calidad, mínimo coste, proceso manual
- RunPod Cloud: Automático, sin GPU local, pago por uso
- LTX-2 Local: Gratis si tienes GPU potente (24GB+ VRAM)
"""

import os
import sys
import gc
import json
import webbrowser
import threading
import tkinter as tk
from tkinter import messagebox, filedialog
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable, List, Dict

# Sistema de logging
try:
    from shared.logger import get_logger
    logger = get_logger("video")
except ImportError:
    import logging
    logger = logging.getLogger(__name__)

# Intentar importar customtkinter
try:
    import customtkinter as ctk
    HAS_CTK = True
except ImportError:
    HAS_CTK = False

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN
# ═══════════════════════════════════════════════════════════════════════════════

CONFIG_DIR = Path.home() / ".studia"
CONFIG_FILE = CONFIG_DIR / "video_config.json"
MODELS_DIR = Path.home() / "studia_ai_models" / "ltx2"
OUTPUT_DIR = Path.home() / "STUDIA_Videos"

# URLs
G2G_URL = "https://g2g.com"
RUNPOD_SIGNUP_URL = "https://runpod.io/?ref=studia"
RUNPOD_DOCS_URL = "https://docs.runpod.io/serverless/overview"

VERSION = "2.0.0"

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN VISUAL - ALTO CONTRASTE + GUÍA VISUAL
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


# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN PERSISTENTE
# ═══════════════════════════════════════════════════════════════════════════════

def cargar_config() -> dict:
    """Carga la configuración guardada."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    try:
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except:
        pass
    return {
        "runpod_api_key": "",
        "runpod_endpoint_id": "",
        "ultima_opcion": "veo3",
        "output_dir": str(OUTPUT_DIR),
    }

def guardar_config(config: dict):
    """Guarda la configuración."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        logger.error(f"Error guardando config: {e}")


# ═══════════════════════════════════════════════════════════════════════════════
# UTILIDADES GPU
# ═══════════════════════════════════════════════════════════════════════════════

def obtener_info_gpu() -> dict:
    """Obtiene información de la GPU."""
    try:
        import torch
        if torch.cuda.is_available():
            props = torch.cuda.get_device_properties(0)
            return {
                "nombre": props.name,
                "vram_gb": props.total_memory / (1024**3),
                "disponible": True,
                "cuda_version": torch.version.cuda
            }
    except:
        pass
    return {"nombre": "No detectada", "vram_gb": 0, "disponible": False, "cuda_version": None}


def verificar_requisitos_local() -> tuple:
    """Verifica si se puede usar generación local."""
    gpu = obtener_info_gpu()
    
    if not gpu["disponible"]:
        return False, "No se detectó GPU NVIDIA con CUDA"
    
    if gpu["vram_gb"] < 16:
        return False, f"VRAM insuficiente: {gpu['vram_gb']:.0f}GB (mínimo 16GB, recomendado 24GB)"
    
    # Verificar dependencias
    deps_faltantes = []
    for mod in ["torch", "diffusers", "transformers", "accelerate"]:
        try:
            __import__(mod)
        except ImportError:
            deps_faltantes.append(mod)
    
    if deps_faltantes:
        return False, f"Dependencias faltantes: {', '.join(deps_faltantes)}"
    
    return True, f"GPU: {gpu['nombre']} ({gpu['vram_gb']:.0f}GB)"


# ═══════════════════════════════════════════════════════════════════════════════
# VERIFICAR RUNPOD
# ═══════════════════════════════════════════════════════════════════════════════

def verificar_runpod_config(api_key: str, endpoint_id: str) -> tuple:
    """Verifica la configuración de RunPod."""
    if not api_key or not endpoint_id:
        return False, "API Key o Endpoint ID no configurados"
    
    try:
        import runpod
        runpod.api_key = api_key
        endpoint = runpod.Endpoint(endpoint_id)
        health = endpoint.health()
        return True, f"Conectado - Workers: {health.get('workers', {})}"
    except ImportError:
        return False, "Librería 'runpod' no instalada (pip install runpod)"
    except Exception as e:
        return False, f"Error de conexión: {str(e)[:50]}"


# ═══════════════════════════════════════════════════════════════════════════════
# INTERFAZ PRINCIPAL - CON CUSTOMTKINTER
# ═══════════════════════════════════════════════════════════════════════════════

class VideoGeneratorUnified:
    """Interfaz unificada para generacion de videos con guia visual completa."""

    def __init__(self, root=None, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame

        # Estado
        self.config = cargar_config()
        self.prompts: List[str] = []
        self.generating = False
        self.stop_flag = threading.Event()
        self.generation_thread: Optional[threading.Thread] = None
        self.stopping = False  # True mientras espera que el thread termine
        self.temp_files: List[Path] = []  # Archivos temporales para limpiar si se cancela

        # Verificar capacidades
        self.local_ok, self.local_msg = verificar_requisitos_local()
        self.runpod_ok, self.runpod_msg = verificar_runpod_config(
            self.config.get("runpod_api_key", ""),
            self.config.get("runpod_endpoint_id", "")
        )

        # Crear frame principal segun modo
        if embedded and parent_frame:
            # Modo embebido - dentro del launcher
            self.frame_principal = ctk.CTkFrame(parent_frame, fg_color=COLORS["bg_dark"]) if HAS_CTK else tk.Frame(parent_frame, bg=COLORS["bg_dark"])
            self.frame_principal.pack(fill="both", expand=True)
            self.toplevel = None
        else:
            # Modo ventana separada
            self.toplevel = ctk.CTkToplevel(root) if HAS_CTK else tk.Toplevel(root)
            self.toplevel.title(f"STUD.I.A - Auto Video v{VERSION}")
            self.toplevel.geometry("1100x850")
            if HAS_CTK:
                self.toplevel.configure(fg_color=COLORS["bg_dark"])
            else:
                self.toplevel.configure(bg=COLORS["bg_dark"])
            self.toplevel.resizable(True, True)

            # Centrar ventana
            self.toplevel.update_idletasks()
            x = (self.toplevel.winfo_screenwidth() - 1100) // 2
            y = (self.toplevel.winfo_screenheight() - 850) // 2
            self.toplevel.geometry(f"1100x850+{x}+{y}")

            self.frame_principal = ctk.CTkFrame(self.toplevel, fg_color=COLORS["bg_dark"]) if HAS_CTK else tk.Frame(self.toplevel, bg=COLORS["bg_dark"])
            self.frame_principal.pack(fill="both", expand=True)

        self._crear_interfaz()

    def _get_parent_window(self):
        """Obtiene la ventana parent correcta para dialogos y after()."""
        if self.embedded and self.parent_frame:
            # En modo embebido, usar el root
            return self.root
        elif self.toplevel:
            # En modo ventana separada, usar el toplevel
            return self.toplevel
        else:
            # Fallback al root
            return self.root
    
    def _crear_interfaz(self):
        """Crea la interfaz grafica con guia visual."""
        # Header con titulo y version
        header = ctk.CTkFrame(self.frame_principal, fg_color="transparent", height=70)
        header.pack(fill="x", padx=30, pady=(20, 10))
        header.pack_propagate(False)
        
        # Título grande y claro
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", fill="y")
        
        ctk.CTkLabel(
            title_frame, 
            text="🎬 Auto Video", 
            font=FONTS["title"], 
            text_color=COLORS["text"]
        ).pack(side="left", anchor="w")
        
        # Badge de versión
        version_badge = ctk.CTkFrame(title_frame, fg_color=COLORS["primary_dim"], corner_radius=6)
        version_badge.pack(side="left", padx=(15, 0), pady=8)
        ctk.CTkLabel(
            version_badge, 
            text=f"v{VERSION}", 
            font=FONTS["tiny"], 
            text_color=COLORS["primary"]
        ).pack(padx=10, pady=4)
        
        # Indicador de flujo con números grandes
        flow_frame = ctk.CTkFrame(header, fg_color=COLORS["bg_card"], corner_radius=12)
        flow_frame.pack(side="right", pady=10)
        flow_inner = ctk.CTkFrame(flow_frame, fg_color="transparent")
        flow_inner.pack(padx=20, pady=12)
        
        steps = [
            ("1", "Elegir Método", COLORS["info"]), 
            ("2", "Cargar Prompts", COLORS["warning"]), 
            ("3", "Generar", COLORS["success"])
        ]
        
        for i, (num, label, color) in enumerate(steps):
            step_frame = ctk.CTkFrame(flow_inner, fg_color="transparent")
            step_frame.pack(side="left", padx=(0, 20) if i < 2 else 0)
            
            # Círculo con número
            circle = ctk.CTkFrame(step_frame, width=32, height=32, corner_radius=16, fg_color=color)
            circle.pack(side="left", padx=(0, 8))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=num, font=FONTS["body_bold"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
            
            ctk.CTkLabel(step_frame, text=label, font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
            
            if i < 2:
                ctk.CTkLabel(flow_inner, text="→", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=10)
        
        # Tabview
        self.tabview = ctk.CTkTabview(
            self.frame_principal,
            fg_color=COLORS["bg_dark"],
            segmented_button_fg_color=COLORS["bg_medium"],
            segmented_button_selected_color=COLORS["primary"],
            segmented_button_selected_hover_color=COLORS["primary_hover"],
            segmented_button_unselected_color=COLORS["bg_light"],
            segmented_button_unselected_hover_color=COLORS["bg_hover"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"]
        )
        self.tabview.pack(fill="both", expand=True, padx=30, pady=(10, 20))
        
        # Tabs
        self.tabview.add("Empezar")
        self.tabview.add("Generar")
        
        self._crear_tab_empezar()
        self._crear_tab_generar()
    
    def _crear_seccion(self, parent, numero, titulo, descripcion, color=None):
        """Crea una sección/card con número de paso - ALTO CONTRASTE."""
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
    
    def _crear_boton_accion(self, parent, texto, comando, principal=True, icono=None, color=None):
        """Crea un botón de acción GRANDE y VISIBLE."""
        fg_color = color or (COLORS["primary"] if principal else COLORS["bg_light"])
        hover_color = COLORS["primary_hover"] if principal else COLORS["bg_hover"]
        
        btn = ctk.CTkButton(
            parent,
            text=f"{icono}  {texto}" if icono else texto,
            font=FONTS["body_bold"] if principal else FONTS["body"],
            fg_color=fg_color,
            hover_color=hover_color,
            border_width=0 if principal else 1,
            border_color=COLORS["border"],
            corner_radius=12,
            height=48,
            width=200 if principal else 160,
            command=comando
        )
        return btn
    
    def _crear_tip(self, parent, texto, tipo="info"):
        """Crea un tip/aviso visual MUY VISIBLE."""
        colores = {
            "info": (COLORS["info_light"], COLORS["info_dim"]),
            "success": (COLORS["success_light"], COLORS["success_dim"]),
            "warning": (COLORS["warning_light"], COLORS["warning_dim"]),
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
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB EMPEZAR - GUÍA COMPLETA PARA PRINCIPIANTES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_empezar(self):
        """Tab de inicio con guía clara y ALTO CONTRASTE."""
        tab = self.tabview.tab("Empezar")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título principal GRANDE
        ctk.CTkLabel(
            scroll, 
            text="🚀 ¿Primera vez? Sigue estos pasos", 
            font=("Segoe UI", 28, "bold"), 
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(10, 8))
        
        ctk.CTkLabel(
            scroll, 
            text="Este módulo genera vídeos con IA a partir de prompts cinematográficos. Tienes 3 opciones según tu situación.", 
            font=FONTS["body"], 
            text_color=COLORS["text_secondary"],
            wraplength=900
        ).pack(anchor="w", pady=(0, 24))
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 1: ¿Qué es y para qué sirve?
        # ═══════════════════════════════════════════════════════════════
        card1 = self._crear_seccion(
            scroll, None, 
            "🤔 ¿Qué es y para qué sirve?", 
            "Genera vídeos profesionales con IA para tus proyectos", 
            COLORS["info"]
        )
        card1.pack(fill="x", pady=(0, 16))
        
        content1 = ctk.CTkFrame(card1, fg_color="transparent")
        content1.pack(fill="x", padx=24, pady=(0, 24))
        
        ctk.CTkLabel(
            content1, 
            text="Auto Video toma tus prompts cinematográficos (del módulo Prompts) y genera vídeos reales con IA.", 
            font=FONTS["body"], 
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(0, 16))
        
        # Ejemplo visual
        ejemplo = ctk.CTkFrame(content1, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["info"])
        ejemplo.pack(fill="x", pady=(0, 16))
        ej_inner = ctk.CTkFrame(ejemplo, fg_color="transparent")
        ej_inner.pack(fill="x", padx=24, pady=20)
        
        ctk.CTkLabel(ej_inner, text="📝 FLUJO DE TRABAJO", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(anchor="w")
        ctk.CTkLabel(ej_inner, text="Módulo Prompts → Genera prompts cinematográficos → Auto Video → Vídeos listos", font=FONTS["heading"], text_color="#FFFFFF").pack(anchor="w", pady=(10, 16))
        
        flujo = [
            ("1️⃣", "Usas el módulo Prompts para crear prompts de escenas", COLORS["info_light"]),
            ("2️⃣", "Exportas el JSON con todos los prompts", COLORS["info_light"]),
            ("3️⃣", "Cargas el JSON aquí y eliges tu método de generación", COLORS["warning_light"]),
            ("4️⃣", "Generas los vídeos (manual o automático)", COLORS["success_light"]),
        ]
        
        for icono, texto, color in flujo:
            row = ctk.CTkFrame(ej_inner, fg_color="transparent")
            row.pack(fill="x", pady=4)
            ctk.CTkLabel(row, text=icono, font=FONTS["body_bold"], text_color=color, width=35).pack(side="left")
            ctk.CTkLabel(row, text=texto, font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(side="left")
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 2: Las 3 opciones explicadas
        # ═══════════════════════════════════════════════════════════════
        card2 = self._crear_seccion(
            scroll, None, 
            "⚡ Las 3 opciones de generación", 
            "Elige según tu presupuesto, tiempo y hardware", 
            COLORS["warning"]
        )
        card2.pack(fill="x", pady=(0, 16))
        
        content2 = ctk.CTkFrame(card2, fg_color="transparent")
        content2.pack(fill="x", padx=24, pady=(0, 24))
        
        # OPCIÓN 1: VEO 3
        opcion1 = ctk.CTkFrame(content2, fg_color=COLORS["success_dim"], corner_radius=12, border_width=2, border_color=COLORS["success"])
        opcion1.pack(fill="x", pady=8)
        op1_inner = ctk.CTkFrame(opcion1, fg_color="transparent")
        op1_inner.pack(fill="x", padx=20, pady=16)
        
        op1_header = ctk.CTkFrame(op1_inner, fg_color="transparent")
        op1_header.pack(fill="x")
        ctk.CTkLabel(op1_header, text="💰 OPCIÓN 1: VEO 3 (G2G)", font=FONTS["subtitle"], text_color=COLORS["success_light"]).pack(side="left")
        ctk.CTkLabel(op1_header, text="⭐ RECOMENDADO", font=FONTS["tiny"], text_color="#000", fg_color=COLORS["warning_light"], corner_radius=6).pack(side="left", padx=12)
        ctk.CTkLabel(op1_header, text="~$0.0025/vídeo", font=FONTS["body_bold"], text_color=COLORS["success_light"]).pack(side="right")
        
        ctk.CTkLabel(op1_inner, text="Calidad: ⭐⭐⭐⭐⭐ MÁXIMA | Proceso: Manual (copiar/pegar) | 2000 vídeos = $5", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(8, 0))
        
        detalles1 = ctk.CTkFrame(op1_inner, fg_color="transparent")
        detalles1.pack(fill="x", pady=(12, 0))
        
        for txt in ["✅ Mejor calidad del mercado", "✅ Más barato que cualquier opción", "⚠️ Proceso manual (copiar cada prompt)"]:
            color = COLORS["success_light"] if "✅" in txt else COLORS["warning_light"]
            ctk.CTkLabel(detalles1, text=txt, font=FONTS["small"], text_color=color).pack(anchor="w", pady=2)
        
        # OPCIÓN 2: RUNPOD
        opcion2 = ctk.CTkFrame(content2, fg_color=COLORS["purple_dim"], corner_radius=12, border_width=2, border_color=COLORS["purple"])
        opcion2.pack(fill="x", pady=8)
        op2_inner = ctk.CTkFrame(opcion2, fg_color="transparent")
        op2_inner.pack(fill="x", padx=20, pady=16)
        
        op2_header = ctk.CTkFrame(op2_inner, fg_color="transparent")
        op2_header.pack(fill="x")
        ctk.CTkLabel(op2_header, text="🤖 OPCIÓN 2: LTX-2 RUNPOD (Cloud)", font=FONTS["subtitle"], text_color=COLORS["purple_light"]).pack(side="left")
        ctk.CTkLabel(op2_header, text="100% AUTOMÁTICO", font=FONTS["tiny"], text_color="#000", fg_color=COLORS["info_light"], corner_radius=6).pack(side="left", padx=12)
        ctk.CTkLabel(op2_header, text="~$0.01-0.06/vídeo", font=FONTS["body_bold"], text_color=COLORS["purple_light"]).pack(side="right")
        
        ctk.CTkLabel(op2_inner, text="Calidad: ⭐⭐⭐⭐ Alta | Proceso: 100% Automático | Sin necesidad de GPU", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(8, 0))
        
        detalles2 = ctk.CTkFrame(op2_inner, fg_color="transparent")
        detalles2.pack(fill="x", pady=(12, 0))
        
        for txt in ["✅ Completamente automático", "✅ No necesitas GPU potente", "⚠️ Más caro que Veo 3", "⚠️ Requiere configurar cuenta RunPod"]:
            color = COLORS["success_light"] if "✅" in txt else COLORS["warning_light"]
            ctk.CTkLabel(detalles2, text=txt, font=FONTS["small"], text_color=color).pack(anchor="w", pady=2)
        
        # OPCIÓN 3: LOCAL
        opcion3 = ctk.CTkFrame(content2, fg_color=COLORS["info_dim"], corner_radius=12, border_width=2, border_color=COLORS["info"])
        opcion3.pack(fill="x", pady=8)
        op3_inner = ctk.CTkFrame(opcion3, fg_color="transparent")
        op3_inner.pack(fill="x", padx=20, pady=16)
        
        op3_header = ctk.CTkFrame(op3_inner, fg_color="transparent")
        op3_header.pack(fill="x")
        ctk.CTkLabel(op3_header, text="🖥️ OPCIÓN 3: LTX-2 LOCAL (Tu GPU)", font=FONTS["subtitle"], text_color=COLORS["info_light"]).pack(side="left")
        ctk.CTkLabel(op3_header, text="GRATIS", font=FONTS["tiny"], text_color="#000", fg_color=COLORS["success_light"], corner_radius=6).pack(side="left", padx=12)
        ctk.CTkLabel(op3_header, text="$0/vídeo", font=FONTS["body_bold"], text_color=COLORS["success_light"]).pack(side="right")
        
        ctk.CTkLabel(op3_inner, text="Calidad: ⭐⭐⭐⭐ Alta | Proceso: Automático | Requiere GPU NVIDIA 24GB+", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(8, 0))
        
        detalles3 = ctk.CTkFrame(op3_inner, fg_color="transparent")
        detalles3.pack(fill="x", pady=(12, 0))
        
        for txt in ["✅ Completamente GRATIS", "✅ Sin límites de uso", "❌ Requiere GPU muy potente (RTX 4090, A100)", "❌ Configuración técnica avanzada"]:
            color = COLORS["success_light"] if "✅" in txt else COLORS["error_light"]
            ctk.CTkLabel(detalles3, text=txt, font=FONTS["small"], text_color=color).pack(anchor="w", pady=2)
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 3: ¿Cuál elegir?
        # ═══════════════════════════════════════════════════════════════
        card3 = self._crear_seccion(
            scroll, None, 
            "🎯 ¿Cuál elegir según tu situación?", 
            "Guía rápida para decidir", 
            COLORS["success"]
        )
        card3.pack(fill="x", pady=(0, 16))
        
        content3 = ctk.CTkFrame(card3, fg_color="transparent")
        content3.pack(fill="x", padx=24, pady=(0, 24))
        
        recomendaciones = [
            ("💰 Quiero máxima calidad al menor coste", "→ VEO 3 (G2G)", COLORS["success"]),
            ("🤖 No quiero proceso manual, que sea automático", "→ RunPod Cloud", COLORS["purple"]),
            ("🆓 Tengo una RTX 4090 o mejor y quiero gratis", "→ LTX-2 Local", COLORS["info"]),
            ("🚀 Quiero empezar YA sin configurar nada", "→ VEO 3 (G2G)", COLORS["success"]),
        ]
        
        for situacion, recomendacion, color in recomendaciones:
            rec_frame = ctk.CTkFrame(content3, fg_color=COLORS["bg_card_alt"], corner_radius=10)
            rec_frame.pack(fill="x", pady=5)
            rec_inner = ctk.CTkFrame(rec_frame, fg_color="transparent")
            rec_inner.pack(fill="x", padx=16, pady=12)
            
            ctk.CTkLabel(rec_inner, text=situacion, font=FONTS["body"], text_color="#FFFFFF").pack(side="left")
            ctk.CTkLabel(rec_inner, text=recomendacion, font=FONTS["body_bold"], text_color=color).pack(side="right")
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 4: Flujo de trabajo detallado
        # ═══════════════════════════════════════════════════════════════
        card4 = self._crear_seccion(
            scroll, None, 
            "📋 Flujo de trabajo paso a paso", 
            "Cómo usar este módulo correctamente", 
            COLORS["primary"]
        )
        card4.pack(fill="x", pady=(0, 16))
        
        content4 = ctk.CTkFrame(card4, fg_color="transparent")
        content4.pack(fill="x", padx=24, pady=(0, 24))
        
        pasos_workflow = [
            ("1", "Prepara tus prompts", "Usa el módulo 'Prompts' para generar prompts cinematográficos en inglés", COLORS["info"]),
            ("2", "Exporta a JSON", "En Prompts, exporta todos los prompts a un archivo JSON", COLORS["info"]),
            ("3", "Ve a la pestaña 'Generar'", "Cambia a la pestaña de generación de este módulo", COLORS["warning"]),
            ("4", "Elige tu método", "Selecciona Veo 3, RunPod o Local según tu situación", COLORS["warning"]),
            ("5", "Carga el JSON", "Haz clic en 'Cargar JSON' y selecciona tu archivo de prompts", COLORS["purple"]),
            ("6", "Genera los vídeos", "Haz clic en el botón de acción según el método elegido", COLORS["success"]),
        ]
        
        for num, titulo_paso, desc, color in pasos_workflow:
            paso_frame = ctk.CTkFrame(content4, fg_color="transparent")
            paso_frame.pack(fill="x", pady=8)
            
            # Círculo con número
            circle = ctk.CTkFrame(paso_frame, width=38, height=38, corner_radius=19, fg_color=color)
            circle.pack(side="left", padx=(0, 16))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=num, font=FONTS["body_bold"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
            
            # Textos
            text_frame = ctk.CTkFrame(paso_frame, fg_color="transparent")
            text_frame.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(text_frame, text=titulo_paso, font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w")
            ctk.CTkLabel(text_frame, text=desc, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(2, 0))
        
        # Tip final
        self._crear_tip(content4, "Si es tu primera vez, empieza con Veo 3 (G2G) - es la opción más fácil y económica", "success").pack(fill="x", pady=(16, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 5: Tu estado actual
        # ═══════════════════════════════════════════════════════════════
        card5 = self._crear_seccion(
            scroll, None, 
            "📊 Tu estado actual", 
            "Qué opciones tienes disponibles ahora mismo", 
            COLORS["info"]
        )
        card5.pack(fill="x", pady=(0, 16))
        
        content5 = ctk.CTkFrame(card5, fg_color="transparent")
        content5.pack(fill="x", padx=24, pady=(0, 24))
        
        # Estado Veo 3
        estado_veo = ctk.CTkFrame(content5, fg_color=COLORS["bg_card_alt"], corner_radius=10)
        estado_veo.pack(fill="x", pady=5)
        ev_inner = ctk.CTkFrame(estado_veo, fg_color="transparent")
        ev_inner.pack(fill="x", padx=16, pady=12)
        ctk.CTkLabel(ev_inner, text="💰 VEO 3 (G2G)", font=FONTS["body_bold"], text_color="#FFFFFF").pack(side="left")
        ctk.CTkLabel(ev_inner, text="✅ Siempre disponible", font=FONTS["body"], text_color=COLORS["success_light"]).pack(side="right")
        
        # Estado RunPod
        estado_runpod = ctk.CTkFrame(content5, fg_color=COLORS["bg_card_alt"], corner_radius=10)
        estado_runpod.pack(fill="x", pady=5)
        er_inner = ctk.CTkFrame(estado_runpod, fg_color="transparent")
        er_inner.pack(fill="x", padx=16, pady=12)
        ctk.CTkLabel(er_inner, text="🤖 RunPod Cloud", font=FONTS["body_bold"], text_color="#FFFFFF").pack(side="left")
        runpod_color = COLORS["success_light"] if self.runpod_ok else COLORS["warning_light"]
        runpod_text = "✅ Configurado" if self.runpod_ok else "⚠️ No configurado"
        ctk.CTkLabel(er_inner, text=runpod_text, font=FONTS["body"], text_color=runpod_color).pack(side="right")
        
        # Estado Local
        estado_local = ctk.CTkFrame(content5, fg_color=COLORS["bg_card_alt"], corner_radius=10)
        estado_local.pack(fill="x", pady=5)
        el_inner = ctk.CTkFrame(estado_local, fg_color="transparent")
        el_inner.pack(fill="x", padx=16, pady=12)
        ctk.CTkLabel(el_inner, text="🖥️ LTX-2 Local", font=FONTS["body_bold"], text_color="#FFFFFF").pack(side="left")
        local_color = COLORS["success_light"] if self.local_ok else COLORS["error_light"]
        local_text = f"✅ {self.local_msg}" if self.local_ok else f"❌ {self.local_msg}"
        ctk.CTkLabel(el_inner, text=local_text, font=FONTS["body"], text_color=local_color).pack(side="right")
        
        # Botón para ir a generar
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(20, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="🚀  IR A GENERAR VÍDEOS",
            font=("Segoe UI", 16, "bold"),
            fg_color=COLORS["success"],
            hover_color=COLORS["success_light"],
            corner_radius=12,
            height=56,
            command=lambda: self.tabview.set("Generar")
        ).pack(pady=10)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB GENERAR - FUNCIONALIDAD PRINCIPAL
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_generar(self):
        """Tab principal de generación de vídeos."""
        tab = self.tabview.tab("Generar")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título
        ctk.CTkLabel(
            scroll, 
            text="🎬 Generar Vídeos", 
            font=("Segoe UI", 28, "bold"), 
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(10, 24))
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 1: Seleccionar método
        # ═══════════════════════════════════════════════════════════════
        card1 = self._crear_seccion(
            scroll, 1, 
            "Elige tu método de generación", 
            "Selecciona cómo quieres generar los vídeos", 
            COLORS["info"]
        )
        card1.pack(fill="x", pady=(0, 16))
        
        content1 = ctk.CTkFrame(card1, fg_color="transparent")
        content1.pack(fill="x", padx=24, pady=(0, 24))
        
        self.metodo_var = tk.StringVar(value=self.config.get("ultima_opcion", "veo3"))
        
        # Opciones de método
        metodos = [
            ("veo3", "💰 VEO 3 (G2G)", "Máxima calidad, mínimo coste, manual", "~$0.0025/vídeo", COLORS["success"], True),
            ("runpod", "🤖 LTX-2 RunPod", "100% automático, cloud", "~$0.01-0.06/vídeo", COLORS["purple"], True),
            ("local", "🖥️ LTX-2 Local", "Tu GPU, gratis", "GRATIS", COLORS["info"], self.local_ok),
        ]
        
        for value, titulo, desc, precio, color, enabled in metodos:
            opt_frame = ctk.CTkFrame(content1, fg_color=COLORS["bg_card_alt"], corner_radius=12)
            opt_frame.pack(fill="x", pady=5)
            opt_inner = ctk.CTkFrame(opt_frame, fg_color="transparent")
            opt_inner.pack(fill="x", padx=16, pady=14)
            
            # Radio button
            radio = ctk.CTkRadioButton(
                opt_inner,
                text="",
                variable=self.metodo_var,
                value=value,
                fg_color=color,
                hover_color=color,
                state="normal" if enabled else "disabled"
            )
            radio.pack(side="left", padx=(0, 12))
            
            # Textos
            text_frame = ctk.CTkFrame(opt_inner, fg_color="transparent")
            text_frame.pack(side="left", fill="x", expand=True)
            
            text_color = "#FFFFFF" if enabled else COLORS["text_muted"]
            ctk.CTkLabel(text_frame, text=titulo, font=FONTS["body_bold"], text_color=text_color).pack(anchor="w")
            ctk.CTkLabel(text_frame, text=desc, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
            
            # Precio
            ctk.CTkLabel(opt_inner, text=precio, font=FONTS["body_bold"], text_color=color if enabled else COLORS["text_muted"]).pack(side="right")
            
            # Estado para RunPod
            if value == "runpod":
                status_color = COLORS["success_light"] if self.runpod_ok else COLORS["warning_light"]
                status_text = "✓ Configurado" if self.runpod_ok else "⚠️ Configurar"
                status_btn = ctk.CTkButton(
                    opt_inner,
                    text=status_text,
                    font=FONTS["tiny"],
                    fg_color=status_color if self.runpod_ok else COLORS["warning_dim"],
                    hover_color=COLORS["bg_hover"],
                    corner_radius=8,
                    height=32,
                    width=100,
                    command=self._abrir_config_runpod
                )
                status_btn.pack(side="right", padx=(0, 12))
            
            # Estado para Local
            if value == "local" and not self.local_ok:
                ctk.CTkLabel(opt_inner, text=f"({self.local_msg})", font=FONTS["tiny"], text_color=COLORS["error_light"]).pack(side="right", padx=(0, 12))
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 2: Cargar prompts
        # ═══════════════════════════════════════════════════════════════
        card2 = self._crear_seccion(
            scroll, 2, 
            "Carga tus prompts cinematográficos", 
            "Importa el JSON del módulo Prompts o añade manualmente", 
            COLORS["warning"]
        )
        card2.pack(fill="x", pady=(0, 16))
        
        content2 = ctk.CTkFrame(card2, fg_color="transparent")
        content2.pack(fill="x", padx=24, pady=(0, 24))
        
        # Botones
        btn_frame = ctk.CTkFrame(content2, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 16))
        
        self._crear_boton_accion(btn_frame, "Cargar JSON", self._cargar_json, principal=True, icono="📂").pack(side="left", padx=(0, 12))
        self._crear_boton_accion(btn_frame, "Añadir Prompt", self._añadir_prompt, principal=False, icono="➕").pack(side="left", padx=(0, 12))
        
        ctk.CTkButton(
            btn_frame,
            text="🗑️ Limpiar",
            font=FONTS["body"],
            fg_color="transparent",
            hover_color=COLORS["bg_hover"],
            text_color=COLORS["text_muted"],
            corner_radius=10,
            height=48,
            command=self._limpiar_prompts
        ).pack(side="right")
        
        self.count_label = ctk.CTkLabel(btn_frame, text="0 prompts", font=FONTS["body_bold"], text_color=COLORS["text_muted"])
        self.count_label.pack(side="right", padx=20)
        
        # Lista de prompts
        list_frame = ctk.CTkFrame(content2, fg_color=COLORS["bg_input"], corner_radius=12, border_width=2, border_color=COLORS["border"])
        list_frame.pack(fill="x")
        
        self.prompts_listbox = tk.Listbox(
            list_frame,
            height=8,
            bg=COLORS["bg_input"],
            fg=COLORS["text"],
            selectbackground=COLORS["primary"],
            selectforeground="#ffffff",
            font=("Consolas", 12),
            borderwidth=0,
            highlightthickness=0,
            relief="flat"
        )
        self.prompts_listbox.pack(fill="both", expand=True, padx=12, pady=12)
        self.prompts_listbox.bind("<Double-1>", self._editar_prompt)
        
        self._crear_tip(content2, "Doble clic en un prompt para editarlo o eliminarlo", "info").pack(fill="x", pady=(16, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # PROGRESO Y ACCIONES
        # ═══════════════════════════════════════════════════════════════
        progress_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        progress_card.pack(fill="x", pady=(0, 16))
        
        progress_content = ctk.CTkFrame(progress_card, fg_color="transparent")
        progress_content.pack(fill="x", padx=24, pady=20)
        
        self.progress = ctk.CTkProgressBar(
            progress_content,
            height=16,
            corner_radius=8,
            fg_color=COLORS["bg_input"],
            progress_color=COLORS["success"]
        )
        self.progress.pack(fill="x", pady=(0, 12))
        self.progress.set(0)
        
        self.status_label = ctk.CTkLabel(
            progress_content,
            text="✨ Listo para generar",
            font=FONTS["body_bold"],
            text_color=COLORS["text"]
        )
        self.status_label.pack(anchor="w")
        
        # ═══════════════════════════════════════════════════════════════
        # BOTONES DE ACCIÓN
        # ═══════════════════════════════════════════════════════════════
        action_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        action_frame.pack(fill="x", pady=(0, 20))
        
        self.action_btn = ctk.CTkButton(
            action_frame,
            text="📋 COPIAR PROMPTS PARA G2G",
            font=("Segoe UI", 16, "bold"),
            fg_color=COLORS["success"],
            hover_color=COLORS["success_light"],
            corner_radius=12,
            height=56,
            command=self._iniciar_generacion
        )
        self.action_btn.pack(side="left", fill="x", expand=True, padx=(0, 12))
        
        self.stop_btn = ctk.CTkButton(
            action_frame,
            text="⏹️ Detener",
            font=FONTS["body_bold"],
            fg_color=COLORS["error"],
            hover_color=COLORS["error_light"],
            corner_radius=12,
            height=56,
            width=120,
            state="disabled",
            command=self._detener_generacion
        )
        self.stop_btn.pack(side="left", padx=(0, 12))
        
        ctk.CTkButton(
            action_frame,
            text="📁 Abrir Carpeta",
            font=FONTS["body_bold"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=12,
            height=56,
            width=140,
            command=self._abrir_carpeta
        ).pack(side="right")
        
        # Actualizar UI según método
        self.metodo_var.trace_add("write", self._on_metodo_change)
        self._on_metodo_change()
    
    def _on_metodo_change(self, *args):
        """Actualiza la UI cuando cambia el método seleccionado."""
        metodo = self.metodo_var.get()
        
        if metodo == "veo3":
            self.action_btn.configure(text="📋 COPIAR PROMPTS PARA G2G", fg_color=COLORS["success"])
        elif metodo == "runpod":
            if self.runpod_ok:
                self.action_btn.configure(text="🚀 GENERAR CON RUNPOD", fg_color=COLORS["purple"])
            else:
                self.action_btn.configure(text="⚙️ CONFIGURAR RUNPOD PRIMERO", fg_color=COLORS["warning"])
        elif metodo == "local":
            self.action_btn.configure(text="🎬 GENERAR EN LOCAL", fg_color=COLORS["info"])
        
        # Guardar preferencia
        self.config["ultima_opcion"] = metodo
        guardar_config(self.config)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # GESTIÓN DE PROMPTS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _cargar_json(self):
        """Carga prompts desde un archivo JSON."""
        path = filedialog.askopenfilename(
            title="Seleccionar JSON de prompts",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if not path:
            return
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Intentar extraer prompts de diferentes formatos
            nuevos_prompts = []
            
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, str):
                        nuevos_prompts.append(item)
                    elif isinstance(item, dict):
                        for key in ["video_prompt", "prompt_en", "prompt", "text"]:
                            if key in item and item[key]:
                                nuevos_prompts.append(item[key])
                                break
            elif isinstance(data, dict):
                if "escenas" in data:
                    for esc in data["escenas"]:
                        for key in ["video_prompt", "prompt_en", "prompt"]:
                            if key in esc and esc[key]:
                                nuevos_prompts.append(esc[key])
                                break
            
            if nuevos_prompts:
                self.prompts.extend(nuevos_prompts)
                self._actualizar_lista_prompts()
                self.status_label.configure(text=f"✓ Cargados {len(nuevos_prompts)} prompts")
            else:
                messagebox.showwarning("Aviso", "No se encontraron prompts en el JSON")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando JSON:\n{e}")
    
    def _añadir_prompt(self):
        """Abre diálogo para añadir un nuevo prompt."""
        parent = self._get_parent_window()
        dialog = ctk.CTkToplevel(parent)
        dialog.title("Añadir Prompt")
        dialog.geometry("650x280")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(parent)
        dialog.grab_set()
        
        # Centrar
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 650) // 2
        y = (dialog.winfo_screenheight() - 280) // 2
        dialog.geometry(f"650x280+{x}+{y}")
        
        ctk.CTkLabel(dialog, text="Escribe el prompt cinematográfico (en inglés):",
                    font=FONTS["body_bold"], text_color=COLORS["text"]).pack(pady=(20, 10), padx=20, anchor="w")
        
        text = ctk.CTkTextbox(dialog, height=120, fg_color=COLORS["bg_input"], 
                             text_color=COLORS["text"], font=FONTS["body"],
                             border_width=2, border_color=COLORS["border"], corner_radius=10)
        text.pack(fill="x", padx=20, pady=5)
        text.focus_set()
        
        def guardar():
            prompt = text.get("1.0", "end").strip()
            if prompt:
                self.prompts.append(prompt)
                self._actualizar_lista_prompts()
            dialog.destroy()
        
        ctk.CTkButton(dialog, text="✓ Añadir Prompt", command=guardar,
                     fg_color=COLORS["success"], hover_color=COLORS["success_light"],
                     font=FONTS["body_bold"], height=44, corner_radius=10).pack(pady=20)
    
    def _editar_prompt(self, event):
        """Edita el prompt seleccionado."""
        sel = self.prompts_listbox.curselection()
        if not sel:
            return

        idx = sel[0]
        prompt_actual = self.prompts[idx]

        parent = self._get_parent_window()
        dialog = ctk.CTkToplevel(parent)
        dialog.title("Editar Prompt")
        dialog.geometry("650x300")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(parent)
        dialog.grab_set()
        
        # Centrar
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 650) // 2
        y = (dialog.winfo_screenheight() - 300) // 2
        dialog.geometry(f"650x300+{x}+{y}")
        
        text = ctk.CTkTextbox(dialog, height=150, fg_color=COLORS["bg_input"],
                             text_color=COLORS["text"], font=FONTS["body"],
                             border_width=2, border_color=COLORS["border"], corner_radius=10)
        text.pack(fill="both", expand=True, padx=20, pady=20)
        text.insert("1.0", prompt_actual)
        text.focus_set()
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        def guardar():
            nuevo = text.get("1.0", "end").strip()
            if nuevo:
                self.prompts[idx] = nuevo
                self._actualizar_lista_prompts()
            dialog.destroy()
        
        def eliminar():
            self.prompts.pop(idx)
            self._actualizar_lista_prompts()
            dialog.destroy()
        
        ctk.CTkButton(btn_frame, text="✓ Guardar", command=guardar,
                     fg_color=COLORS["success"], hover_color=COLORS["success_light"],
                     font=FONTS["body_bold"], height=44, corner_radius=10).pack(side="left")
        
        ctk.CTkButton(btn_frame, text="🗑️ Eliminar", command=eliminar,
                     fg_color=COLORS["error"], hover_color=COLORS["error_light"],
                     font=FONTS["body_bold"], height=44, corner_radius=10).pack(side="right")
    
    def _limpiar_prompts(self):
        """Limpia todos los prompts."""
        if self.prompts and messagebox.askyesno("Confirmar", "¿Eliminar todos los prompts?"):
            self.prompts.clear()
            self._actualizar_lista_prompts()
    
    def _actualizar_lista_prompts(self):
        """Actualiza la lista visual de prompts."""
        self.prompts_listbox.delete(0, tk.END)
        for i, p in enumerate(self.prompts):
            display = f"  {i+1}. {p[:70]}..." if len(p) > 70 else f"  {i+1}. {p}"
            self.prompts_listbox.insert(tk.END, display)
        
        self.count_label.configure(text=f"{len(self.prompts)} prompts")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ACCIONES PRINCIPALES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _iniciar_generacion(self):
        """Inicia el proceso según el método seleccionado."""
        if not self.prompts:
            messagebox.showwarning("Aviso", "Añade al menos un prompt primero")
            return
        
        metodo = self.metodo_var.get()
        
        if metodo == "veo3":
            self._proceso_veo3()
        elif metodo == "runpod":
            if not self.runpod_ok:
                self._abrir_config_runpod()
            else:
                self._proceso_runpod()
        elif metodo == "local":
            self._proceso_local()
    
    def _proceso_veo3(self):
        """Proceso para Veo 3 (G2G) - Copiar prompts."""
        # Crear texto formateado
        texto = "=" * 50 + "\n"
        texto += "PROMPTS PARA VEO 3 (G2G)\n"
        texto += f"Generados por STUD.I.A - {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
        texto += "=" * 50 + "\n\n"
        
        for i, p in enumerate(self.prompts):
            texto += f"--- ESCENA {i+1} ---\n{p}\n\n"
        
        # Copiar al portapapeles
        parent = self._get_parent_window()
        parent.clipboard_clear()
        parent.clipboard_append(texto)

        # Mostrar diálogo
        dialog = ctk.CTkToplevel(parent)
        dialog.title("Prompts Copiados")
        dialog.geometry("550x400")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(parent)
        
        # Centrar
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 550) // 2
        y = (dialog.winfo_screenheight() - 400) // 2
        dialog.geometry(f"550x400+{x}+{y}")
        
        ctk.CTkLabel(dialog, text="✅ PROMPTS COPIADOS AL PORTAPAPELES",
                    font=FONTS["subtitle"], text_color=COLORS["success_light"]).pack(pady=30)
        
        ctk.CTkLabel(dialog, text=f"{len(self.prompts)} prompts listos para usar en G2G",
                    font=FONTS["body"], text_color=COLORS["text_secondary"]).pack()
        
        # Pasos
        pasos_frame = ctk.CTkFrame(dialog, fg_color=COLORS["bg_card"], corner_radius=12)
        pasos_frame.pack(fill="x", padx=30, pady=20)
        pasos_inner = ctk.CTkFrame(pasos_frame, fg_color="transparent")
        pasos_inner.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(pasos_inner, text="📋 Pasos siguientes:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 12))
        
        for paso in ["1. Ve a G2G.com y accede a Veo 3", "2. Pega cada prompt (Ctrl+V) uno por uno", "3. Genera y descarga cada vídeo", "4. ¡Listo! 2000 vídeos = $5 aprox."]:
            ctk.CTkLabel(pasos_inner, text=paso, font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=2)
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(btn_frame, text="🔗 Abrir G2G", font=FONTS["body_bold"],
                     fg_color=COLORS["success"], hover_color=COLORS["success_light"],
                     corner_radius=10, height=44,
                     command=lambda: webbrowser.open(G2G_URL)).pack(side="left", padx=5)
        
        ctk.CTkButton(btn_frame, text="Cerrar", font=FONTS["body_bold"],
                     fg_color=COLORS["bg_light"], hover_color=COLORS["bg_hover"],
                     corner_radius=10, height=44,
                     command=dialog.destroy).pack(side="left", padx=5)
    
    def _proceso_runpod(self):
        """Proceso para RunPod - Generación automática en cloud."""
        if self.generating or self.stopping:
            return

        self.generating = True
        self.stopping = False
        self.stop_flag.clear()
        self.temp_files.clear()
        self.action_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")

        self.generation_thread = threading.Thread(target=self._thread_runpod, daemon=True)
        self.generation_thread.start()
    
    def _thread_runpod(self):
        """Thread para generación con RunPod."""
        cancelled = False
        try:
            import runpod
            runpod.api_key = self.config["runpod_api_key"]
            endpoint = runpod.Endpoint(self.config["runpod_endpoint_id"])

            output_dir = Path(self.config.get("output_dir", OUTPUT_DIR))
            output_dir.mkdir(parents=True, exist_ok=True)

            total = len(self.prompts)
            completados = 0

            for i, prompt in enumerate(self.prompts):
                if self.stop_flag.is_set():
                    cancelled = True
                    break

                self._update_status(f"Generando vídeo {i+1}/{total}...")
                self._update_progress((i / total))

                # Registrar archivo temporal antes de empezar
                video_path = output_dir / f"video_{i+1:03d}.mp4"
                self.temp_files.append(video_path)

                try:
                    result = endpoint.run_sync({
                        "input": {
                            "prompt": prompt,
                            "num_frames": 121,
                            "width": 1280,
                            "height": 720,
                        }
                    }, timeout=300)

                    # Verificar cancelación después de operación larga
                    if self.stop_flag.is_set():
                        cancelled = True
                        break

                    if result and "output" in result:
                        import base64
                        video_data = result["output"].get("video")
                        if video_data:
                            with open(video_path, "wb") as f:
                                f.write(base64.b64decode(video_data))
                            # Archivo completado, quitar de temporales
                            if video_path in self.temp_files:
                                self.temp_files.remove(video_path)
                            completados += 1
                            self._update_status(f"✓ Vídeo {i+1} guardado")

                except Exception as e:
                    self._update_status(f"⚠️ Error vídeo {i+1}: {str(e)[:30]}")
                    # Limpiar archivo parcial si existe
                    if video_path.exists():
                        try:
                            video_path.unlink()
                        except:
                            pass
                    if video_path in self.temp_files:
                        self.temp_files.remove(video_path)

            if cancelled:
                self._limpiar_archivos_temporales()
                self._update_progress(0)
                self._update_status("⏹️ Generación cancelada")
            else:
                self._update_progress(1.0)
                self._update_status(f"✅ Completado: {completados}/{total} vídeos")

        except Exception as e:
            self._update_status(f"❌ Error: {e}")

        finally:
            self._finalizar_generacion()

    def _proceso_local(self):
        """Proceso para generación local con GPU."""
        if self.generating or self.stopping:
            return

        try:
            from video_generator import LTX2VideoGenerator, DURATIONS, RESOLUTIONS
        except ImportError:
            messagebox.showerror("Error", "Módulo video_generator.py no encontrado")
            return

        self.generating = True
        self.stopping = False
        self.stop_flag.clear()
        self.temp_files.clear()
        self.action_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")

        self.generation_thread = threading.Thread(target=self._thread_local, daemon=True)
        self.generation_thread.start()
    
    def _thread_local(self):
        """Thread para generación local."""
        cancelled = False
        generator = None
        try:
            from video_generator import LTX2VideoGenerator

            output_dir = Path(self.config.get("output_dir", OUTPUT_DIR))
            output_dir.mkdir(parents=True, exist_ok=True)

            generator = LTX2VideoGenerator(on_progress=self._update_status)

            self._update_status("Cargando modelo LTX-2...")
            if not generator.cargar_modelo("LTX-2 Estándar (24GB+)"):
                self._update_status("❌ Error cargando modelo")
                return

            total = len(self.prompts)
            completados = 0

            for i, prompt in enumerate(self.prompts):
                if self.stop_flag.is_set():
                    cancelled = True
                    break

                self._update_status(f"Generando vídeo {i+1}/{total}...")
                self._update_progress(i / total)

                # Registrar posible archivo temporal
                video_path = output_dir / f"video_{i+1:03d}.mp4"
                self.temp_files.append(video_path)

                path = generator.generar(
                    prompt=prompt,
                    negative_prompt="blurry, distorted, low quality",
                    width=1280, height=720,
                    num_frames=121,
                    fps=24, steps=40
                )

                # Verificar cancelación después de operación larga
                if self.stop_flag.is_set():
                    cancelled = True
                    # Limpiar el último archivo si existe y fue parcial
                    if video_path.exists() and not path:
                        try:
                            video_path.unlink()
                        except:
                            pass
                    break

                if path:
                    # Archivo completado, quitar de temporales
                    if video_path in self.temp_files:
                        self.temp_files.remove(video_path)
                    completados += 1
                    self._update_status(f"✓ Vídeo {i+1} guardado")
                else:
                    # Generación falló, limpiar
                    if video_path in self.temp_files:
                        self.temp_files.remove(video_path)

            if cancelled:
                self._limpiar_archivos_temporales()
                self._update_progress(0)
                self._update_status("⏹️ Generación cancelada")
            else:
                self._update_progress(1.0)
                self._update_status(f"✅ Completado: {completados}/{total} vídeos")

            # Descargar modelo para liberar memoria
            if generator:
                generator.descargar()

        except Exception as e:
            self._update_status(f"❌ Error: {e}")

        finally:
            # Asegurar limpieza del generador
            if generator:
                try:
                    generator.descargar()
                except:
                    pass
            self._finalizar_generacion()

    def _detener_generacion(self):
        """Detiene la generación en curso de forma limpia."""
        if not self.generating or self.stopping:
            return

        self.stopping = True
        self.stop_flag.set()
        self.stop_btn.configure(state="disabled", text="Deteniendo...")
        self.status_label.configure(text="⏳ Deteniendo... esperando que termine la operación actual")

        # Iniciar thread para esperar la terminación limpia
        threading.Thread(target=self._esperar_terminacion, daemon=True).start()

    def _esperar_terminacion(self):
        """Espera a que el thread de generación termine limpiamente."""
        if self.generation_thread and self.generation_thread.is_alive():
            # Esperar hasta 30 segundos a que termine
            self.generation_thread.join(timeout=30)

            # Si aún sigue vivo después de 30s, reportar
            if self.generation_thread.is_alive():
                self._update_status("⚠️ El proceso tardó demasiado, puede continuar en segundo plano")

        # Una vez terminado, actualizar UI
        parent = self._get_parent_window()
        parent.after(0, self._on_terminacion_completada)

    def _on_terminacion_completada(self):
        """Callback cuando el thread ha terminado completamente."""
        self.stopping = False
        self.generating = False
        self.generation_thread = None
        self.stop_btn.configure(state="disabled", text="⏹️ Detener")
        self.action_btn.configure(state="normal")
        # El status ya fue actualizado por el thread

    def _limpiar_archivos_temporales(self):
        """Limpia archivos temporales incompletos."""
        for temp_file in self.temp_files:
            try:
                if temp_file.exists():
                    temp_file.unlink()
                    logger.info(f"Archivo temporal eliminado: {temp_file}")
            except Exception as e:
                logger.warning(f"No se pudo eliminar archivo temporal {temp_file}: {e}")
        self.temp_files.clear()

    def _finalizar_generacion(self):
        """Finaliza el proceso de generación y actualiza la UI."""
        self.generating = False
        self.temp_files.clear()

        # Solo actualizar UI si no estamos en proceso de detención
        # (en ese caso _on_terminacion_completada lo hará)
        if not self.stopping:
            parent = self._get_parent_window()
            parent.after(0, lambda: self.action_btn.configure(state="normal"))
            parent.after(0, lambda: self.stop_btn.configure(state="disabled"))
    
    def _update_status(self, text):
        """Actualiza el texto de estado (thread-safe)."""
        parent = self._get_parent_window()
        parent.after(0, lambda: self.status_label.configure(text=text))

    def _update_progress(self, value):
        """Actualiza la barra de progreso (thread-safe)."""
        parent = self._get_parent_window()
        parent.after(0, lambda: self.progress.set(value))
    
    # ═══════════════════════════════════════════════════════════════════════════
    # CONFIGURACIÓN RUNPOD
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _abrir_config_runpod(self):
        """Abre el diálogo de configuración de RunPod."""
        parent = self._get_parent_window()
        dialog = ctk.CTkToplevel(parent)
        dialog.title("Configurar RunPod")
        dialog.geometry("600x550")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(parent)
        dialog.grab_set()
        
        # Centrar
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 600) // 2
        y = (dialog.winfo_screenheight() - 550) // 2
        dialog.geometry(f"600x550+{x}+{y}")
        
        # Título
        ctk.CTkLabel(dialog, text="🤖 CONFIGURAR RUNPOD", font=FONTS["subtitle"],
                    text_color=COLORS["purple_light"]).pack(pady=20)
        
        # Instrucciones
        instrucciones = ctk.CTkFrame(dialog, fg_color=COLORS["bg_card"], corner_radius=12)
        instrucciones.pack(fill="x", padx=25, pady=10)
        inst_inner = ctk.CTkFrame(instrucciones, fg_color="transparent")
        inst_inner.pack(fill="x", padx=20, pady=16)
        
        ctk.CTkLabel(inst_inner, text="📋 Instrucciones:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 10))
        
        pasos = [
            "1. Crea cuenta en RunPod.io (gratis)",
            "2. Añade mínimo $10 de créditos",
            "3. Ve a Serverless → Hub → busca 'ComfyUI LTX'",
            "4. Click 'Deploy' y espera 2-3 minutos",
            "5. Copia tu API Key (Settings → API Keys)",
            "6. Copia el Endpoint ID de tu endpoint"
        ]
        
        for paso in pasos:
            ctk.CTkLabel(inst_inner, text=paso, font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=2)
        
        ctk.CTkButton(inst_inner, text="🔗 Abrir RunPod", font=FONTS["body_bold"],
                     fg_color=COLORS["purple"], hover_color=COLORS["purple_light"],
                     corner_radius=10, height=40,
                     command=lambda: webbrowser.open(RUNPOD_SIGNUP_URL)).pack(pady=(15, 0))
        
        # Campos
        campos = ctk.CTkFrame(dialog, fg_color="transparent")
        campos.pack(fill="x", padx=25, pady=20)
        
        ctk.CTkLabel(campos, text="API Key:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w")
        api_entry = ctk.CTkEntry(campos, height=44, fg_color=COLORS["bg_input"],
                                border_color=COLORS["border"], text_color=COLORS["text"],
                                font=FONTS["body"], show="•", corner_radius=10)
        api_entry.pack(fill="x", pady=(5, 15))
        api_entry.insert(0, self.config.get("runpod_api_key", ""))
        
        ctk.CTkLabel(campos, text="Endpoint ID:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w")
        endpoint_entry = ctk.CTkEntry(campos, height=44, fg_color=COLORS["bg_input"],
                                     border_color=COLORS["border"], text_color=COLORS["text"],
                                     font=FONTS["body"], corner_radius=10)
        endpoint_entry.pack(fill="x", pady=5)
        endpoint_entry.insert(0, self.config.get("runpod_endpoint_id", ""))
        
        # Estado
        status_label = ctk.CTkLabel(dialog, text="", font=FONTS["body"], text_color=COLORS["text_secondary"])
        status_label.pack(pady=10)
        
        def verificar():
            api = api_entry.get().strip()
            endpoint = endpoint_entry.get().strip()
            
            if not api or not endpoint:
                status_label.configure(text="⚠️ Completa ambos campos", text_color=COLORS["warning_light"])
                return
            
            status_label.configure(text="Verificando conexión...", text_color=COLORS["text_secondary"])
            dialog.update()
            
            ok, msg = verificar_runpod_config(api, endpoint)
            
            if ok:
                status_label.configure(text=f"✅ {msg}", text_color=COLORS["success_light"])
            else:
                status_label.configure(text=f"❌ {msg}", text_color=COLORS["error_light"])
        
        def guardar():
            api = api_entry.get().strip()
            endpoint = endpoint_entry.get().strip()
            
            self.config["runpod_api_key"] = api
            self.config["runpod_endpoint_id"] = endpoint
            guardar_config(self.config)
            
            self.runpod_ok, self.runpod_msg = verificar_runpod_config(api, endpoint)
            self._on_metodo_change()
            
            dialog.destroy()
            messagebox.showinfo("Guardado", "Configuración de RunPod guardada")
        
        # Botones
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=15)
        
        ctk.CTkButton(btn_frame, text="🔍 Verificar", font=FONTS["body_bold"],
                     fg_color=COLORS["bg_light"], hover_color=COLORS["bg_hover"],
                     corner_radius=10, height=44,
                     command=verificar).pack(side="left", padx=5)
        
        ctk.CTkButton(btn_frame, text="💾 Guardar", font=FONTS["body_bold"],
                     fg_color=COLORS["success"], hover_color=COLORS["success_light"],
                     corner_radius=10, height=44,
                     command=guardar).pack(side="left", padx=5)
    
    def _abrir_carpeta(self):
        """Abre la carpeta de salida (sin shell injection)."""
        import subprocess
        output_dir = Path(self.config.get("output_dir", OUTPUT_DIR))
        output_dir.mkdir(parents=True, exist_ok=True)

        try:
            if sys.platform == "win32":
                os.startfile(output_dir)
            elif sys.platform == "darwin":
                subprocess.run(["open", str(output_dir)], check=False)
            else:
                subprocess.run(["xdg-open", str(output_dir)], check=False)
        except Exception as e:
            logger.error(f"Error abriendo carpeta: {e}")


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIÓN PARA EL LAUNCHER
# ═══════════════════════════════════════════════════════════════════════════════

def abrir_modulo(parent=None, embedded=False, parent_frame=None):
    """Abre el modulo desde el launcher de STUD.I.A."""
    return VideoGeneratorUnified(root=parent, embedded=embedded, parent_frame=parent_frame)


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.withdraw()
    app = VideoGeneratorUnified(root)
    app.protocol("WM_DELETE_WINDOW", lambda: (app.destroy(), root.destroy()))
    app.mainloop()
