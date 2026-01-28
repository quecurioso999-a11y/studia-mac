#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║           GENERADOR DE IMÁGENES - NANOBANANA PRO / FLUX                       ║
║                    Replicate API - MÓDULO STUD.I.A ULTIMATE                   ║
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
    from shared.config import config, get_replicate_key
    from shared.data import shared_data, get_current_prompts, set_current_prompts
    STANDALONE = False
except ImportError:
    STANDALONE = True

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
    "nanobanana-2k": {
        "nombre": "NanoBanana Pro 2K",
        "model": "google/nano-banana-pro",
        "precio": 0.15,
        "icon": "🍌",
        "descripcion": "$0.15/img - Alta calidad 2K"
    },
    "nanobanana-4k": {
        "nombre": "NanoBanana Pro 4K",
        "model": "google/nano-banana-pro",
        "precio": 0.30,
        "icon": "🍌",
        "descripcion": "$0.30/img - Ultra calidad 4K"
    },
    "flux-schnell": {
        "nombre": "Flux Schnell",
        "model": "black-forest-labs/flux-schnell",
        "precio": 0.003,
        "icon": "⚡",
        "descripcion": "$0.003/img - Súper rápido"
    },
    "flux-dev": {
        "nombre": "Flux Dev",
        "model": "black-forest-labs/flux-dev",
        "precio": 0.025,
        "icon": "🎨",
        "descripcion": "$0.025/img - Alta calidad"
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
# COMPONENTES UI REUTILIZABLES
# ═══════════════════════════════════════════════════════════════════════════════

class CTkCard(ctk.CTkFrame):
    """Card con estilo moderno."""
    def __init__(self, master, title=None, icon=None, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["bg_card"],
            corner_radius=15,
            border_width=1,
            border_color=COLORS["border"],
            **kwargs
        )
        
        if title:
            header = ctk.CTkFrame(self, fg_color="transparent")
            header.pack(fill="x", padx=20, pady=(15, 10))
            
            title_text = f"{icon}  {title}" if icon else title
            ctk.CTkLabel(
                header,
                text=title_text,
                font=FONTS["subtitle"],
                text_color=COLORS["cyan"]
            ).pack(side="left")


class StepIndicator(ctk.CTkFrame):
    """Indicador de paso numerado."""
    def __init__(self, master, number, title, description="", **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        circle = ctk.CTkFrame(self, width=32, height=32, corner_radius=16, fg_color=COLORS["primary"])
        circle.pack(side="left", padx=(0, 12))
        circle.pack_propagate(False)
        
        ctk.CTkLabel(circle, text=str(number), font=("Segoe UI", 13, "bold"), text_color="#ffffff").place(relx=0.5, rely=0.5, anchor="center")
        
        text_frame = ctk.CTkFrame(self, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(text_frame, text=title, font=FONTS["body"], text_color=COLORS["text"], anchor="w").pack(fill="x")
        
        if description:
            ctk.CTkLabel(text_frame, text=description, font=FONTS["tiny"], text_color=COLORS["text_muted"], anchor="w").pack(fill="x")


class ModelCard(ctk.CTkFrame):
    """Card para selección de modelo."""
    def __init__(self, master, api_id, info, variable, command, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_light"], corner_radius=10, **kwargs)
        
        self.variable = variable
        self.api_id = api_id
        self.command = command
        
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=12, pady=10)
        
        rb = ctk.CTkRadioButton(
            content,
            text=f"  {info['icon']}  {info['nombre']}",
            variable=variable,
            value=api_id,
            command=command,
            font=FONTS["body"],
            text_color=COLORS["text"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            border_color=COLORS["border_light"]
        )
        rb.pack(anchor="w")
        
        ctk.CTkLabel(
            content,
            text=f"     {info['descripcion']}",
            font=FONTS["tiny"],
            text_color=COLORS["text_muted"]
        ).pack(anchor="w")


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
            self.root.geometry("900x850")
            self.root.configure(fg_color=COLORS["bg_dark"])
        
        # Variables
        self.json_path = tk.StringVar()
        self.api_key = tk.StringVar()
        self.output_folder = tk.StringVar(value="")
        self.api_type = tk.StringVar(value="flux-schnell")  # Default más barato
        self.start_from = tk.IntVar(value=1)
        self.end_at = tk.StringVar(value="")
        self.skip_existing = tk.BooleanVar(value=True)
        self.padding = tk.IntVar(value=3)
        
        self.running = False
        self.stop_requested = False
        self.json_data = None
        self.json_config = {}
        self.stats = {"generadas": 0, "saltadas": 0, "errores": 0}
        self.log_queue = queue.Queue()
        self.key_visible = False
        
        # Cargar API key
        if not STANDALONE:
            try:
                key = get_replicate_key()
                if key:
                    self.api_key.set(key)
                shared_data.subscribe("prompts_ready", self._on_prompts_received)
            except:
                pass
        
        self.crear_interfaz()
        self.check_logs()
    
    def _on_prompts_received(self, prompts_json):
        if prompts_json:
            self.json_data = prompts_json
            n = len(prompts_json.get("escenas", []))
            self.add_log(f"✅ JSON recibido desde Prompts: {n} escenas")
            self.actualizar_coste()
    
    def cargar_json_de_modulo(self):
        if STANDALONE:
            messagebox.showinfo("Info", "Solo disponible en STUD.I.A ULTIMATE")
            return
        
        try:
            prompts = get_current_prompts()
            if prompts:
                self.json_data = prompts
                self.json_config = prompts.get("config", {})
                n = len(prompts.get("escenas", []))
                self.add_log(f"✅ JSON cargado desde módulo de Prompts: {n} escenas")
                self.actualizar_coste()
            else:
                messagebox.showinfo("Info", "No hay prompts disponibles.\nGenera prompts primero en el módulo Prompts.")
        except:
            messagebox.showinfo("Info", "Error cargando prompts del módulo.")
    
    def crear_interfaz(self):
        """Crea la interfaz visual moderna."""
        container = self.parent_frame if self.embedded else self.root
        
        main_frame = ctk.CTkScrollableFrame(
            container,
            fg_color=COLORS["bg_dark"],
            scrollbar_button_color=COLORS["bg_hover"],
            scrollbar_button_hover_color=COLORS["border_light"]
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
            text="NanoBanana Pro / Flux - Replicate API",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(5, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # CARD: CÓMO FUNCIONA
        # ═══════════════════════════════════════════════════════════════
        card_info = CTkCard(main_frame, title="¿CÓMO FUNCIONA?", icon="💡")
        card_info.pack(fill="x", pady=(0, 15))
        
        info_content = ctk.CTkFrame(card_info, fg_color="transparent")
        info_content.pack(fill="x", padx=20, pady=(0, 15))
        
        StepIndicator(info_content, 1, "Carga el JSON", "De Prompts o selecciona archivo").pack(fill="x", pady=5)
        StepIndicator(info_content, 2, "Configura API Key", "Obtén tu key en replicate.com").pack(fill="x", pady=5)
        StepIndicator(info_content, 3, "Elige modelo", "Flux Schnell = rápido y barato").pack(fill="x", pady=5)
        StepIndicator(info_content, 4, "Genera", "Las imágenes se guardan automáticamente").pack(fill="x", pady=5)
        
        # ═══════════════════════════════════════════════════════════════
        # CARD: ARCHIVO JSON
        # ═══════════════════════════════════════════════════════════════
        card_json = CTkCard(main_frame, title="ARCHIVO JSON", icon="📁")
        card_json.pack(fill="x", pady=(0, 15))
        
        json_content = ctk.CTkFrame(card_json, fg_color="transparent")
        json_content.pack(fill="x", padx=20, pady=(0, 15))
        
        json_row = ctk.CTkFrame(json_content, fg_color="transparent")
        json_row.pack(fill="x")
        
        if not STANDALONE:
            ctk.CTkButton(
                json_row,
                text="📥 Cargar de Prompts",
                font=FONTS["small"],
                fg_color=COLORS["cyan"],
                hover_color="#00b8e6",
                text_color=COLORS["bg_dark"],
                corner_radius=8,
                height=36,
                command=self.cargar_json_de_modulo
            ).pack(side="left", padx=(0, 10))
        
        ctk.CTkEntry(
            json_row,
            textvariable=self.json_path,
            height=36,
            font=FONTS["small"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            corner_radius=8,
            placeholder_text="Selecciona archivo JSON..."
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(
            json_row,
            text="📄 Examinar",
            font=FONTS["small"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=8,
            height=36,
            command=self.seleccionar_json
        ).pack(side="right")
        
        # ═══════════════════════════════════════════════════════════════
        # CARD: API KEY
        # ═══════════════════════════════════════════════════════════════
        card_api = CTkCard(main_frame, title="REPLICATE API KEY", icon="🔑")
        card_api.pack(fill="x", pady=(0, 15))
        
        api_content = ctk.CTkFrame(card_api, fg_color="transparent")
        api_content.pack(fill="x", padx=20, pady=(0, 15))
        
        api_row = ctk.CTkFrame(api_content, fg_color="transparent")
        api_row.pack(fill="x")
        
        self.entry_key = ctk.CTkEntry(
            api_row,
            textvariable=self.api_key,
            show="•",
            height=36,
            font=FONTS["small"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            corner_radius=8,
            placeholder_text="Tu API key de Replicate..."
        )
        self.entry_key.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(
            api_row,
            text="👁 Mostrar",
            font=FONTS["small"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=8,
            height=36,
            width=90,
            command=self.toggle_key
        ).pack(side="right")
        
        ctk.CTkLabel(
            api_content,
            text="💡 Obtén tu API key gratis en replicate.com",
            font=FONTS["tiny"],
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(8, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # CARD: MODELO
        # ═══════════════════════════════════════════════════════════════
        card_modelo = CTkCard(main_frame, title="MODELO DE IA", icon="🤖")
        card_modelo.pack(fill="x", pady=(0, 15))
        
        modelo_content = ctk.CTkFrame(card_modelo, fg_color="transparent")
        modelo_content.pack(fill="x", padx=20, pady=(0, 15))
        
        # Grid 2x2 de modelos
        models_grid = ctk.CTkFrame(modelo_content, fg_color="transparent")
        models_grid.pack(fill="x")
        models_grid.columnconfigure(0, weight=1)
        models_grid.columnconfigure(1, weight=1)
        
        for i, (api_id, info) in enumerate(APIS_INFO.items()):
            row = i // 2
            col = i % 2
            
            ModelCard(
                models_grid,
                api_id,
                info,
                self.api_type,
                self.actualizar_coste
            ).grid(row=row, column=col, padx=5, pady=5, sticky="ew")
        
        # Coste estimado
        self.lbl_coste = ctk.CTkLabel(
            modelo_content,
            text="💵 Selecciona un JSON para ver el coste estimado",
            font=FONTS["body"],
            text_color=COLORS["yellow"]
        )
        self.lbl_coste.pack(pady=(15, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # CARD: CONFIGURACIÓN
        # ═══════════════════════════════════════════════════════════════
        card_config = CTkCard(main_frame, title="CONFIGURACIÓN", icon="⚙️")
        card_config.pack(fill="x", pady=(0, 15))
        
        config_content = ctk.CTkFrame(card_config, fg_color="transparent")
        config_content.pack(fill="x", padx=20, pady=(0, 15))
        
        # Carpeta de salida
        output_row = ctk.CTkFrame(config_content, fg_color="transparent")
        output_row.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(output_row, text="Carpeta salida:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left")
        
        ctk.CTkEntry(
            output_row,
            textvariable=self.output_folder,
            height=36,
            font=FONTS["small"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            corner_radius=8
        ).pack(side="left", fill="x", expand=True, padx=10)
        
        ctk.CTkButton(
            output_row,
            text="📂 Examinar",
            font=FONTS["small"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=8,
            height=36,
            command=self.seleccionar_carpeta
        ).pack(side="right")
        
        # Rango de escenas
        range_row = ctk.CTkFrame(config_content, fg_color="transparent")
        range_row.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(range_row, text="Desde escena:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left")
        
        ctk.CTkEntry(
            range_row,
            textvariable=self.start_from,
            width=60,
            height=36,
            font=FONTS["small"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            corner_radius=8
        ).pack(side="left", padx=(5, 20))
        
        ctk.CTkLabel(range_row, text="Hasta:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left")
        
        ctk.CTkEntry(
            range_row,
            textvariable=self.end_at,
            width=60,
            height=36,
            font=FONTS["small"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            corner_radius=8,
            placeholder_text="todas"
        ).pack(side="left", padx=(5, 20))
        
        ctk.CTkLabel(range_row, text="Padding:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left")
        
        ctk.CTkEntry(
            range_row,
            textvariable=self.padding,
            width=50,
            height=36,
            font=FONTS["small"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            corner_radius=8
        ).pack(side="left", padx=(5, 0))
        
        ctk.CTkLabel(range_row, text="(3=001.png)", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="left", padx=5)
        
        # Opciones
        opts_row = ctk.CTkFrame(config_content, fg_color="transparent")
        opts_row.pack(fill="x")
        
        ctk.CTkCheckBox(
            opts_row,
            text="Saltar imágenes existentes",
            variable=self.skip_existing,
            font=FONTS["body"],
            text_color=COLORS["text"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            border_color=COLORS["border_light"]
        ).pack(side="left")
        
        # ═══════════════════════════════════════════════════════════════
        # CARD: PROGRESO Y LOG
        # ═══════════════════════════════════════════════════════════════
        card_progress = CTkCard(main_frame, title="PROGRESO", icon="📊")
        card_progress.pack(fill="x", pady=(0, 15))
        
        progress_content = ctk.CTkFrame(card_progress, fg_color="transparent")
        progress_content.pack(fill="x", padx=20, pady=(0, 15))
        
        self.progress = ctk.CTkProgressBar(
            progress_content,
            height=12,
            corner_radius=6,
            fg_color=COLORS["bg_input"],
            progress_color=COLORS["cyan"]
        )
        self.progress.pack(fill="x", pady=(0, 10))
        self.progress.set(0)
        
        self.lbl_progreso = ctk.CTkLabel(
            progress_content,
            text="✨ Listo para generar",
            font=FONTS["body"],
            text_color=COLORS["green"]
        )
        self.lbl_progreso.pack(anchor="w")
        
        # Log
        log_frame = ctk.CTkFrame(
            progress_content,
            fg_color=COLORS["bg_input"],
            corner_radius=10,
            border_width=1,
            border_color=COLORS["border"]
        )
        log_frame.pack(fill="x", pady=(10, 0))
        
        self.log_text = tk.Text(
            log_frame,
            height=8,
            bg=COLORS["bg_input"],
            fg=COLORS["text"],
            font=("Consolas", 10),
            borderwidth=0,
            highlightthickness=0,
            wrap="word"
        )
        self.log_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.log_text.insert("end", "🖼️ Generador de Imágenes listo\n")
        self.log_text.config(state="disabled")
        
        # ═══════════════════════════════════════════════════════════════
        # BOTONES
        # ═══════════════════════════════════════════════════════════════
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(5, 10))
        
        self.btn_iniciar = ctk.CTkButton(
            btn_frame,
            text="▶  INICIAR GENERACIÓN",
            font=("Segoe UI", 14, "bold"),
            fg_color=COLORS["green"],
            hover_color="#16a34a",
            corner_radius=12,
            height=50,
            command=self.iniciar_generacion
        )
        self.btn_iniciar.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.btn_detener = ctk.CTkButton(
            btn_frame,
            text="⏹ Detener",
            font=FONTS["body"],
            fg_color=COLORS["red"],
            hover_color="#dc2626",
            corner_radius=12,
            height=50,
            width=120,
            state="disabled",
            command=self.detener_generacion
        )
        self.btn_detener.pack(side="right")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # MÉTODOS DE UI
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_log(self, msg):
        """Añade mensaje al log."""
        self.log_queue.put(msg)
    
    def check_logs(self):
        """Procesa cola de logs."""
        while not self.log_queue.empty():
            msg = self.log_queue.get()
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.log_text.config(state="normal")
            self.log_text.insert("end", f"[{timestamp}] {msg}\n")
            self.log_text.see("end")
            self.log_text.config(state="disabled")
        
        self.root.after(100, self.check_logs)
    
    def toggle_key(self):
        self.key_visible = not self.key_visible
        self.entry_key.configure(show="" if self.key_visible else "•")
    
    def seleccionar_json(self):
        filepath = filedialog.askopenfilename(
            title="Seleccionar archivo JSON",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            self.json_path.set(filepath)
            self.output_folder.set(str(Path(filepath).parent / "imagenes_generadas"))
            self.cargar_json(filepath)
    
    def cargar_json(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                self.json_data = json.load(f)
            self.json_config = self.json_data.get("config", {})
            n = len(self.json_data.get("escenas", self.json_data.get("scenes", [])))
            self.add_log(f"✅ JSON cargado: {n} escenas")
            self.actualizar_coste()
        except Exception as e:
            self.add_log(f"❌ Error cargando JSON: {e}")
            messagebox.showerror("Error", f"Error cargando JSON:\n{e}")
    
    def seleccionar_carpeta(self):
        folder = filedialog.askdirectory(title="Seleccionar carpeta de salida")
        if folder:
            self.output_folder.set(folder)
    
    def actualizar_coste(self):
        if not self.json_data:
            self.lbl_coste.configure(text="💵 Selecciona un JSON para ver el coste estimado")
            return
        
        escenas = self.json_data.get("escenas", self.json_data.get("scenes", []))
        num_imgs = len(escenas)
        
        api_info = APIS_INFO.get(self.api_type.get(), {})
        precio = api_info.get("precio", 0.15)
        total_usd = num_imgs * precio
        total_eur = total_usd * 0.92
        
        self.lbl_coste.configure(
            text=f"💵 {num_imgs} imágenes × ${precio:.3f} = ${total_usd:.2f} USD (~{total_eur:.2f} EUR)"
        )
    
    # ═══════════════════════════════════════════════════════════════════════════
    # LÓGICA DE GENERACIÓN (SIN CAMBIOS - PARTE TÉCNICA INTACTA)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def iniciar_generacion(self):
        if not self.json_data:
            messagebox.showwarning("Aviso", "Primero carga un archivo JSON")
            return
        
        if not self.api_key.get().strip():
            messagebox.showwarning("Aviso", "Introduce tu API key de Replicate")
            return
        
        if not self.output_folder.get().strip():
            messagebox.showwarning("Aviso", "Selecciona una carpeta de salida")
            return
        
        self.running = True
        self.stop_requested = False
        self.btn_iniciar.configure(state="disabled", text="⏳ Generando...")
        self.btn_detener.configure(state="normal")
        
        thread = threading.Thread(target=self._generar_imagenes)
        thread.daemon = True
        thread.start()
    
    def detener_generacion(self):
        self.stop_requested = True
        self.add_log("⏹ Deteniendo generación...")
    
    def _generar_imagenes(self):
        try:
            escenas = self.json_data.get("escenas", self.json_data.get("scenes", []))
            output_dir = Path(self.output_folder.get())
            output_dir.mkdir(parents=True, exist_ok=True)
            
            start = self.start_from.get() - 1
            end = int(self.end_at.get()) if self.end_at.get().strip() else len(escenas)
            escenas_filtradas = escenas[start:end]
            
            total = len(escenas_filtradas)
            api_info = APIS_INFO.get(self.api_type.get(), {})
            model = api_info.get("model", "google/nano-banana-pro")
            
            self.add_log(f"🚀 Iniciando generación de {total} imágenes con {api_info['nombre']}")
            self.stats = {"generadas": 0, "saltadas": 0, "errores": 0}
            
            for i, escena in enumerate(escenas_filtradas):
                if self.stop_requested:
                    break
                
                idx = start + i + 1
                padding = self.padding.get()
                filename = f"{str(idx).zfill(padding)}.png" if padding > 0 else f"{idx}.png"
                filepath = output_dir / filename
                
                if self.skip_existing.get() and filepath.exists():
                    self.stats["saltadas"] += 1
                    self.add_log(f"⏭ Escena {idx}: ya existe, saltando")
                    continue
                
                prompt = escena.get("prompt_en", escena.get("prompt", ""))
                if not prompt:
                    self.stats["errores"] += 1
                    self.add_log(f"⚠️ Escena {idx}: sin prompt")
                    continue
                
                self.lbl_progreso.configure(text=f"Generando {idx}/{start + total}...")
                self.progress.set((i + 1) / total)
                self.root.update_idletasks()
                
                try:
                    image_url = self._llamar_api(prompt, model)
                    if image_url:
                        self._descargar_imagen(image_url, filepath)
                        self.stats["generadas"] += 1
                        self.add_log(f"✅ Escena {idx}: {filename}")
                    else:
                        self.stats["errores"] += 1
                        self.add_log(f"❌ Escena {idx}: error en API")
                except Exception as e:
                    self.stats["errores"] += 1
                    self.add_log(f"❌ Escena {idx}: {str(e)[:50]}")
                
                time.sleep(0.5)
            
            self.add_log("═" * 40)
            self.add_log(f"✅ Generadas: {self.stats['generadas']}")
            self.add_log(f"⏭ Saltadas: {self.stats['saltadas']}")
            self.add_log(f"❌ Errores: {self.stats['errores']}")
            self.add_log(f"📁 Carpeta: {output_dir}")
            self.lbl_progreso.configure(text="✅ Completado")
            
        except Exception as e:
            self.add_log(f"❌ Error general: {e}")
        finally:
            self.running = False
            self.root.after(0, lambda: self.btn_iniciar.configure(state="normal", text="▶  INICIAR GENERACIÓN"))
            self.root.after(0, lambda: self.btn_detener.configure(state="disabled"))
    
    def _llamar_api(self, prompt, model):
        """Llama a Replicate API."""
        headers = {
            "Authorization": f"Token {self.api_key.get().strip()}",
            "Content-Type": "application/json"
        }
        
        response = requests.post(
            "https://api.replicate.com/v1/predictions",
            headers=headers,
            json={
                "version": model,
                "input": {"prompt": prompt}
            }
        )
        
        if response.status_code != 201:
            raise Exception(f"API error: {response.status_code}")
        
        prediction = response.json()
        prediction_id = prediction.get("id")
        
        for _ in range(60):
            time.sleep(2)
            
            status_response = requests.get(
                f"https://api.replicate.com/v1/predictions/{prediction_id}",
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
        
        raise Exception("Timeout waiting for image")
    
    def _descargar_imagen(self, url, filepath):
        """Descarga una imagen desde URL."""
        response = requests.get(url)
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
    root.geometry("900x850")
    root.configure(fg_color=COLORS["bg_dark"])
    GeneradorImagenesGUI(root, embedded=False)
    root.mainloop()


if __name__ == "__main__":
    main()
