#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Predictor Evolutivo - GUI
Interfaz grafica con 3 tabs:
1. Nuevo Analisis (PRE-publicacion)
2. Mis Shorts (POST-publicacion / metricas)
3. Evolucion (Dashboard de aprendizaje)
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
from pathlib import Path
import sys
import threading
from datetime import datetime

BASE_DIR = Path(__file__).parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

# Importar modulos del predictor evolutivo
from .data_manager import DataManager, get_data_manager, TIPOS_CONTENIDO, NIVELES_ALCANCE
from .learning_engine import LearningEngine, get_learning_engine
from .similarity_engine import SimilarityEngine, get_similarity_engine

# Importar canales si esta disponible
try:
    from shared.canales_data import listar_canales
    CANALES_DISPONIBLE = True
except ImportError:
    CANALES_DISPONIBLE = False
    def listar_canales(): return []

# Importar predictor original para integracion
try:
    from modules.predictor_potencial import PROMPT_SHORTS
    PREDICTOR_ORIGINAL_DISPONIBLE = True
except ImportError:
    PREDICTOR_ORIGINAL_DISPONIBLE = False
    PROMPT_SHORTS = ""

VERSION = "1.0.0"

# ===============================================================================
# CONFIGURACION VISUAL
# ===============================================================================

COLORS = {
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f12",
    "bg_light": "#18181b",
    "bg_card": "#1e1e23",
    "bg_card_alt": "#252530",
    "bg_input": "#0c0c0f",
    "bg_hover": "#2d2d35",

    "primary": "#6366f1",
    "primary_hover": "#818cf8",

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
    "purple_dim": "#4c1d95",

    "cyan": "#00d4ff",
    "green": "#22c55e",
    "yellow": "#f59e0b",
    "orange": "#f97316",
    "pink": "#ec4899",

    "text": "#FFFFFF",
    "text_secondary": "#F1F5F9",
    "text_muted": "#CBD5E1",
    "text_dim": "#94A3B8",

    "border": "#3f3f46",
    "border_light": "#52525b",
}

FONTS = {
    "title": ("Segoe UI", 26, "bold"),
    "subtitle": ("Segoe UI", 18, "bold"),
    "heading": ("Segoe UI", 15, "bold"),
    "body": ("Segoe UI", 14),
    "body_bold": ("Segoe UI", 14, "bold"),
    "small": ("Segoe UI", 13),
    "tiny": ("Segoe UI", 12),
    "mono": ("Consolas", 12),
}


class PredictorEvolutivoGUI:
    """Interfaz principal del Predictor Evolutivo."""

    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame or root

        # Managers
        self.data_manager = get_data_manager()
        self.learning_engine = get_learning_engine()
        self.similarity_engine = get_similarity_engine()

        # Estado
        self.short_actual_id = None

        if not embedded:
            ctk.set_appearance_mode("dark")
            self.root.title(f"Predictor Evolutivo v{VERSION} - STUD.I.A")
            self.root.geometry("1300x900")
            self.root.configure(fg_color=COLORS["bg_dark"])

        self.crear_ui()

    # ===========================================================================
    # UI PRINCIPAL
    # ===========================================================================

    def crear_ui(self):
        """Crea la interfaz principal."""
        container = self.parent_frame if self.embedded else self.root

        self.main_frame = ctk.CTkFrame(container, fg_color=COLORS["bg_dark"])
        self.main_frame.pack(fill="both", expand=True)

        # Header
        self._crear_header()

        # TabView
        self.tabview = ctk.CTkTabview(
            self.main_frame,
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
        self.tabview.pack(fill="both", expand=True, padx=20, pady=(10, 20))

        # Crear tabs
        self.tabview.add("Nuevo Analisis")
        self.tabview.add("Mis Shorts")
        self.tabview.add("Evolucion")
        self.tabview.add("Modo Prueba")

        self._crear_tab_nuevo_analisis()
        self._crear_tab_mis_shorts()
        self._crear_tab_evolucion()
        self._crear_tab_modo_prueba()

    def _crear_header(self):
        """Crea el header con titulo y stats rapidas."""
        header = ctk.CTkFrame(self.main_frame, fg_color=COLORS["bg_medium"], corner_radius=0)
        header.pack(fill="x")

        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="x", padx=30, pady=15)

        # Titulo
        title_frame = ctk.CTkFrame(header_content, fg_color="transparent")
        title_frame.pack(side="left")

        ctk.CTkLabel(title_frame, text="PASO 3: Mi Historial", font=FONTS["title"], text_color=COLORS["text"]).pack(side="left")
        ctk.CTkLabel(title_frame, text=f"v{VERSION}", font=FONTS["tiny"], text_color=COLORS["primary"]).pack(side="left", padx=10)

        # Stats rapidas
        stats = self.data_manager.get_estadisticas()
        stats_frame = ctk.CTkFrame(header_content, fg_color=COLORS["bg_card"], corner_radius=12)
        stats_frame.pack(side="right")
        stats_inner = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_inner.pack(padx=20, pady=10)

        # Total shorts
        stat1 = ctk.CTkFrame(stats_inner, fg_color="transparent")
        stat1.pack(side="left", padx=15)
        ctk.CTkLabel(stat1, text=str(stats.get("total_shorts", 0)), font=FONTS["subtitle"], text_color=COLORS["cyan"]).pack()
        ctk.CTkLabel(stat1, text="Shorts", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack()

        # Con metricas
        con_metricas = stats.get("por_estado", {}).get("con_metricas", 0)
        stat2 = ctk.CTkFrame(stats_inner, fg_color="transparent")
        stat2.pack(side="left", padx=15)
        ctk.CTkLabel(stat2, text=str(con_metricas), font=FONTS["subtitle"], text_color=COLORS["success"]).pack()
        ctk.CTkLabel(stat2, text="Con metricas", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack()

        # Precision
        precision = stats.get("precision_global", 0)
        stat3 = ctk.CTkFrame(stats_inner, fg_color="transparent")
        stat3.pack(side="left", padx=15)
        ctk.CTkLabel(stat3, text=f"{precision:.0f}%", font=FONTS["subtitle"], text_color=COLORS["purple"]).pack()
        ctk.CTkLabel(stat3, text="Precision", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack()

        # GUIA DE FLUJO DE TRABAJO
        flujo_frame = ctk.CTkFrame(self.main_frame, fg_color=COLORS["info_dim"], corner_radius=12, border_width=1, border_color=COLORS["info"])
        flujo_frame.pack(fill="x", padx=20, pady=(10, 0))

        flujo_inner = ctk.CTkFrame(flujo_frame, fg_color="transparent")
        flujo_inner.pack(padx=20, pady=12)

        # Explicacion del flujo
        ctk.CTkLabel(
            flujo_inner,
            text="FLUJO DE TRABAJO:",
            font=FONTS["body_bold"],
            text_color=COLORS["info_light"]
        ).pack(side="left", padx=(0, 15))

        # Paso 1 - Filtro Ideas
        paso1 = ctk.CTkFrame(flujo_inner, fg_color=COLORS["bg_card"], corner_radius=8)
        paso1.pack(side="left", padx=5)
        ctk.CTkLabel(paso1, text="1. Filtro Ideas", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(padx=12, pady=6)

        ctk.CTkLabel(flujo_inner, text="->", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(side="left", padx=8)

        # Paso 2 - Evaluar Guion
        paso2 = ctk.CTkFrame(flujo_inner, fg_color=COLORS["bg_card"], corner_radius=8)
        paso2.pack(side="left", padx=5)
        ctk.CTkLabel(paso2, text="2. Evaluar Guion", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(padx=12, pady=6)

        ctk.CTkLabel(flujo_inner, text="->", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(side="left", padx=8)

        # Paso 3 - Mi Historial (ACTUAL)
        paso3 = ctk.CTkFrame(flujo_inner, fg_color=COLORS["purple"], corner_radius=8)
        paso3.pack(side="left", padx=5)
        ctk.CTkLabel(paso3, text="3. Mi Historial (AQUI ESTAS)", font=FONTS["body_bold"], text_color="#FFFFFF").pack(padx=12, pady=6)

    # ===========================================================================
    # TAB 1: NUEVO ANALISIS (PRE-PUBLICACION)
    # ===========================================================================

    def _crear_tab_nuevo_analisis(self):
        """Tab para crear nuevo analisis pre-publicacion."""
        tab = self.tabview.tab("Nuevo Analisis")

        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)

        # Titulo
        ctk.CTkLabel(scroll, text="Registrar Short PRE-publicacion", font=FONTS["title"], text_color=COLORS["text"]).pack(anchor="w", pady=(10, 20))

        # Grid de 2 columnas
        content = ctk.CTkFrame(scroll, fg_color="transparent")
        content.pack(fill="both", expand=True)
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)

        # COLUMNA IZQUIERDA - Datos basicos
        col_left = ctk.CTkFrame(content, fg_color="transparent")
        col_left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Card: Canal y Nicho
        card1 = self._crear_card(col_left, "Canal y Nicho", COLORS["info"])
        card1.pack(fill="x", pady=(0, 15))

        # Canal dropdown
        canal_frame = ctk.CTkFrame(card1, fg_color="transparent")
        canal_frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(canal_frame, text="Canal:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w")

        canales = listar_canales()
        nombres_canales = [c.get("nombre", "") for c in canales] if canales else ["Sin canales"]
        self.canal_var = tk.StringVar(value=nombres_canales[0] if nombres_canales else "")
        self.canal_dropdown = ctk.CTkComboBox(
            canal_frame, values=nombres_canales, variable=self.canal_var,
            fg_color=COLORS["bg_input"], border_color=COLORS["border"],
            button_color=COLORS["primary"], dropdown_fg_color=COLORS["bg_card"],
            height=40, font=FONTS["body"]
        )
        self.canal_dropdown.pack(fill="x", pady=(5, 0))

        # Nicho
        nicho_frame = ctk.CTkFrame(card1, fg_color="transparent")
        nicho_frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(nicho_frame, text="Nicho (ej: anime, cocina, finanzas):", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w")
        self.nicho_entry = ctk.CTkEntry(
            nicho_frame, height=40, fg_color=COLORS["bg_input"],
            border_color=COLORS["border"], font=FONTS["body"]
        )
        self.nicho_entry.pack(fill="x", pady=(5, 0))

        # Nicho especifico
        nicho_esp_frame = ctk.CTkFrame(card1, fg_color="transparent")
        nicho_esp_frame.pack(fill="x", padx=20, pady=(0, 15))
        ctk.CTkLabel(nicho_esp_frame, text="Nicho especifico (ej: Naruto, recetas rapidas):", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.nicho_especifico_entry = ctk.CTkEntry(
            nicho_esp_frame, height=35, fg_color=COLORS["bg_input"],
            border_color=COLORS["border"], font=FONTS["small"]
        )
        self.nicho_especifico_entry.pack(fill="x", pady=(5, 0))

        # Card: Tipo de contenido
        card2 = self._crear_card(col_left, "Tipo de Contenido", COLORS["purple"])
        card2.pack(fill="x", pady=(0, 15))

        tipo_frame = ctk.CTkFrame(card2, fg_color="transparent")
        tipo_frame.pack(fill="x", padx=20, pady=15)

        self.tipo_var = tk.StringVar(value=TIPOS_CONTENIDO[0])
        self.tipo_dropdown = ctk.CTkComboBox(
            tipo_frame, values=TIPOS_CONTENIDO, variable=self.tipo_var,
            fg_color=COLORS["bg_input"], border_color=COLORS["border"],
            button_color=COLORS["purple"], dropdown_fg_color=COLORS["bg_card"],
            height=40, font=FONTS["body"]
        )
        self.tipo_dropdown.pack(fill="x")

        # Card: Alcance del tema
        card3 = self._crear_card(col_left, "Alcance del Tema", COLORS["warning"])
        card3.pack(fill="x", pady=(0, 15))

        alcance_frame = ctk.CTkFrame(card3, fg_color="transparent")
        alcance_frame.pack(fill="x", padx=20, pady=15)

        self.alcance_var = tk.StringVar(value="nicho")

        for valor, desc in NIVELES_ALCANCE:
            rb_frame = ctk.CTkFrame(alcance_frame, fg_color="transparent")
            rb_frame.pack(fill="x", pady=3)
            ctk.CTkRadioButton(
                rb_frame, text=f"{valor.upper()}: {desc}",
                variable=self.alcance_var, value=valor,
                font=FONTS["small"], text_color=COLORS["text"],
                fg_color=COLORS["warning"], hover_color=COLORS["warning_light"]
            ).pack(anchor="w")

        # COLUMNA DERECHA - Titulo, Hook, Guion
        col_right = ctk.CTkFrame(content, fg_color="transparent")
        col_right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        # Card: Titulo
        card4 = self._crear_card(col_right, "Titulo", COLORS["success"])
        card4.pack(fill="x", pady=(0, 15))

        titulo_frame = ctk.CTkFrame(card4, fg_color="transparent")
        titulo_frame.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(titulo_frame, text="Titulo principal:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w")
        self.titulo_entry = ctk.CTkEntry(
            titulo_frame, height=45, fg_color=COLORS["bg_input"],
            border_color=COLORS["success"], border_width=2, font=FONTS["body"]
        )
        self.titulo_entry.pack(fill="x", pady=(5, 10))

        ctk.CTkLabel(titulo_frame, text="Titulos alternativos (uno por linea):", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.titulos_alt_text = tk.Text(
            titulo_frame, height=3, bg=COLORS["bg_input"], fg=COLORS["text"],
            font=("Segoe UI", 12), borderwidth=0, highlightthickness=1,
            highlightcolor=COLORS["border"], insertbackground=COLORS["text"]
        )
        self.titulos_alt_text.pack(fill="x", pady=(5, 0))

        # Card: Hook
        card5 = self._crear_card(col_right, "Hook (primeros 3 seg)", COLORS["error"])
        card5.pack(fill="x", pady=(0, 15))

        hook_frame = ctk.CTkFrame(card5, fg_color="transparent")
        hook_frame.pack(fill="x", padx=20, pady=15)

        self.hook_text = tk.Text(
            hook_frame, height=3, bg=COLORS["bg_input"], fg=COLORS["text"],
            font=("Segoe UI", 13), borderwidth=2, highlightthickness=0,
            relief="flat", insertbackground=COLORS["text"]
        )
        self.hook_text.pack(fill="x")

        # Card: Guion
        card6 = self._crear_card(col_right, "Guion Completo", COLORS["cyan"])
        card6.pack(fill="x", pady=(0, 15))

        guion_frame = ctk.CTkFrame(card6, fg_color="transparent")
        guion_frame.pack(fill="x", padx=20, pady=15)

        self.guion_text = tk.Text(
            guion_frame, height=8, bg=COLORS["bg_input"], fg=COLORS["text"],
            font=("Segoe UI", 12), borderwidth=2, highlightthickness=0,
            relief="flat", insertbackground=COLORS["text"], wrap="word"
        )
        self.guion_text.pack(fill="x")

        # Duracion y publico
        extra_frame = ctk.CTkFrame(guion_frame, fg_color="transparent")
        extra_frame.pack(fill="x", pady=(10, 0))

        ctk.CTkLabel(extra_frame, text="Duracion (seg):", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="left")
        self.duracion_entry = ctk.CTkEntry(extra_frame, width=80, height=30, fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.duracion_entry.pack(side="left", padx=10)

        ctk.CTkLabel(extra_frame, text="Publico objetivo:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="left", padx=(20, 0))
        self.publico_entry = ctk.CTkEntry(extra_frame, width=200, height=30, fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.publico_entry.pack(side="left", padx=10)

        # Botones de accion
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x", pady=20)

        ctk.CTkButton(
            btn_frame, text="Guardar y Buscar Similares",
            font=FONTS["body_bold"], fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"], height=50,
            command=self._guardar_y_buscar_similares
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))

        ctk.CTkButton(
            btn_frame, text="Limpiar",
            font=FONTS["body"], fg_color=COLORS["bg_card"],
            hover_color=COLORS["bg_hover"], height=50, width=120,
            command=self._limpiar_formulario
        ).pack(side="right")

        # Area de resultados similares
        self.similares_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        self.similares_frame.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(self.similares_frame, text="Shorts similares en tu historial", font=FONTS["heading"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=20, pady=15)

        self.similares_content = ctk.CTkFrame(self.similares_frame, fg_color="transparent")
        self.similares_content.pack(fill="x", padx=20, pady=(0, 15))

        ctk.CTkLabel(self.similares_content, text="Guarda un short para ver similares...", font=FONTS["small"], text_color=COLORS["text_dim"]).pack()

    # ===========================================================================
    # TAB 2: MIS SHORTS (POST-PUBLICACION)
    # ===========================================================================

    def _crear_tab_mis_shorts(self):
        """Tab para ver y editar shorts con metricas."""
        tab = self.tabview.tab("Mis Shorts")

        # Toolbar
        toolbar = ctk.CTkFrame(tab, fg_color=COLORS["bg_medium"], corner_radius=12)
        toolbar.pack(fill="x", padx=10, pady=10)
        toolbar_inner = ctk.CTkFrame(toolbar, fg_color="transparent")
        toolbar_inner.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(toolbar_inner, text="Mis Shorts", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(side="left")

        # Botones toolbar
        ctk.CTkButton(
            toolbar_inner, text="Importar CSV",
            font=FONTS["small"], fg_color=COLORS["success"],
            hover_color=COLORS["success_light"], height=35, width=120,
            command=self._importar_csv
        ).pack(side="right", padx=5)

        ctk.CTkButton(
            toolbar_inner, text="Exportar CSV",
            font=FONTS["small"], fg_color=COLORS["info"],
            hover_color=COLORS["info_light"], height=35, width=120,
            command=self._exportar_csv
        ).pack(side="right", padx=5)

        ctk.CTkButton(
            toolbar_inner, text="Actualizar",
            font=FONTS["small"], fg_color=COLORS["bg_card"],
            hover_color=COLORS["bg_hover"], height=35, width=100,
            command=self._actualizar_lista_shorts
        ).pack(side="right", padx=5)

        # Contenido principal - 2 paneles
        content = ctk.CTkFrame(tab, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        # Panel izquierdo - Lista de shorts
        list_frame = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=12)
        list_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        ctk.CTkLabel(list_frame, text="Lista de Shorts", font=FONTS["heading"], text_color=COLORS["text"]).pack(anchor="w", padx=15, pady=(15, 10))

        self.shorts_listbox_frame = ctk.CTkScrollableFrame(list_frame, fg_color="transparent")
        self.shorts_listbox_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Panel derecho - Detalles y metricas
        detail_frame = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=12)
        detail_frame.grid(row=0, column=1, sticky="nsew")

        self.detail_scroll = ctk.CTkScrollableFrame(detail_frame, fg_color="transparent")
        self.detail_scroll.pack(fill="both", expand=True, padx=15, pady=15)

        self._crear_formulario_metricas()

        # Cargar lista inicial
        self._actualizar_lista_shorts()

    def _crear_formulario_metricas(self):
        """Crea el formulario de metricas POST-publicacion."""
        frame = self.detail_scroll

        ctk.CTkLabel(frame, text="Metricas POST-Publicacion", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 15))

        # Info del short seleccionado
        self.selected_short_label = ctk.CTkLabel(frame, text="Selecciona un short de la lista", font=FONTS["body"], text_color=COLORS["text_muted"])
        self.selected_short_label.pack(anchor="w", pady=(0, 15))

        # RETENTION (critico)
        ret_card = self._crear_card(frame, "RETENTION (Critico)", COLORS["error"])
        ret_card.pack(fill="x", pady=(0, 15))

        ret_content = ctk.CTkFrame(ret_card, fg_color="transparent")
        ret_content.pack(fill="x", padx=20, pady=15)

        # Duracion media
        r1 = ctk.CTkFrame(ret_content, fg_color="transparent")
        r1.pack(fill="x", pady=5)
        ctk.CTkLabel(r1, text="Duracion media (seg):", font=FONTS["small"], text_color=COLORS["text"], width=180, anchor="w").pack(side="left")
        self.duracion_media_entry = ctk.CTkEntry(r1, width=100, height=35, fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.duracion_media_entry.pack(side="left")

        # % Se quedaron viendo
        r2 = ctk.CTkFrame(ret_content, fg_color="transparent")
        r2.pack(fill="x", pady=5)
        ctk.CTkLabel(r2, text="% Se quedaron viendo:", font=FONTS["small"], text_color=COLORS["text"], width=180, anchor="w").pack(side="left")
        self.porcentaje_vieron_entry = ctk.CTkEntry(r2, width=100, height=35, fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.porcentaje_vieron_entry.pack(side="left")

        # CTR
        ctr_card = self._crear_card(frame, "CTR (Titulo + Miniatura)", COLORS["warning"])
        ctr_card.pack(fill="x", pady=(0, 15))

        ctr_content = ctk.CTkFrame(ctr_card, fg_color="transparent")
        ctr_content.pack(fill="x", padx=20, pady=15)

        c1 = ctk.CTkFrame(ctr_content, fg_color="transparent")
        c1.pack(fill="x", pady=5)
        ctk.CTkLabel(c1, text="Impresiones:", font=FONTS["small"], text_color=COLORS["text"], width=180, anchor="w").pack(side="left")
        self.impresiones_entry = ctk.CTkEntry(c1, width=120, height=35, fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.impresiones_entry.pack(side="left")

        c2 = ctk.CTkFrame(ctr_content, fg_color="transparent")
        c2.pack(fill="x", pady=5)
        ctk.CTkLabel(c2, text="CTR %:", font=FONTS["small"], text_color=COLORS["text"], width=180, anchor="w").pack(side="left")
        self.ctr_entry = ctk.CTkEntry(c2, width=100, height=35, fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.ctr_entry.pack(side="left")

        # VIEWS
        views_card = self._crear_card(frame, "VIEWS", COLORS["success"])
        views_card.pack(fill="x", pady=(0, 15))

        views_content = ctk.CTkFrame(views_card, fg_color="transparent")
        views_content.pack(fill="x", padx=20, pady=15)

        v_row = ctk.CTkFrame(views_content, fg_color="transparent")
        v_row.pack(fill="x", pady=5)

        ctk.CTkLabel(v_row, text="24h:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="left")
        self.views_24h_entry = ctk.CTkEntry(v_row, width=90, height=35, fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.views_24h_entry.pack(side="left", padx=(5, 15))

        ctk.CTkLabel(v_row, text="48h:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="left")
        self.views_48h_entry = ctk.CTkEntry(v_row, width=90, height=35, fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.views_48h_entry.pack(side="left", padx=(5, 15))

        ctk.CTkLabel(v_row, text="7d:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="left")
        self.views_7d_entry = ctk.CTkEntry(v_row, width=100, height=35, fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.views_7d_entry.pack(side="left", padx=(5, 0))

        # ENGAGEMENT
        eng_card = self._crear_card(frame, "ENGAGEMENT", COLORS["purple"])
        eng_card.pack(fill="x", pady=(0, 15))

        eng_content = ctk.CTkFrame(eng_card, fg_color="transparent")
        eng_content.pack(fill="x", padx=20, pady=15)

        e_row = ctk.CTkFrame(eng_content, fg_color="transparent")
        e_row.pack(fill="x", pady=5)

        ctk.CTkLabel(e_row, text="Likes:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="left")
        self.likes_entry = ctk.CTkEntry(e_row, width=80, height=35, fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.likes_entry.pack(side="left", padx=(5, 15))

        ctk.CTkLabel(e_row, text="Comentarios:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="left")
        self.comentarios_entry = ctk.CTkEntry(e_row, width=80, height=35, fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.comentarios_entry.pack(side="left", padx=(5, 15))

        ctk.CTkLabel(e_row, text="Shares:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="left")
        self.shares_entry = ctk.CTkEntry(e_row, width=80, height=35, fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.shares_entry.pack(side="left", padx=(5, 0))

        # NOTAS
        notas_card = self._crear_card(frame, "NOTAS Y OBSERVACIONES", COLORS["cyan"])
        notas_card.pack(fill="x", pady=(0, 15))

        notas_content = ctk.CTkFrame(notas_card, fg_color="transparent")
        notas_content.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(notas_content, text="Que funciono:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.que_funciono_text = tk.Text(notas_content, height=2, bg=COLORS["bg_input"], fg=COLORS["text"], font=("Segoe UI", 11), borderwidth=0)
        self.que_funciono_text.pack(fill="x", pady=(5, 10))

        ctk.CTkLabel(notas_content, text="Que fallo:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
        self.que_fallo_text = tk.Text(notas_content, height=2, bg=COLORS["bg_input"], fg=COLORS["text"], font=("Segoe UI", 11), borderwidth=0)
        self.que_fallo_text.pack(fill="x", pady=(5, 0))

        # Botones
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=20)

        ctk.CTkButton(
            btn_frame, text="Guardar Metricas y Analizar",
            font=FONTS["body_bold"], fg_color=COLORS["success"],
            hover_color=COLORS["success_light"], height=45,
            command=self._guardar_metricas
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))

        ctk.CTkButton(
            btn_frame, text="Eliminar Short",
            font=FONTS["small"], fg_color=COLORS["error"],
            hover_color=COLORS["error_light"], height=45, width=120,
            command=self._eliminar_short_seleccionado
        ).pack(side="right")

    # ===========================================================================
    # TAB 3: EVOLUCION (DASHBOARD)
    # ===========================================================================

    def _crear_tab_evolucion(self):
        """Tab de evolucion y aprendizaje."""
        tab = self.tabview.tab("Evolucion")

        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(scroll, text="Dashboard de Evolucion", font=FONTS["title"], text_color=COLORS["text"]).pack(anchor="w", pady=(10, 20))

        # Stats principales
        stats_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))

        stats = self.data_manager.get_estadisticas()

        # Card precision
        prec_card = ctk.CTkFrame(stats_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        prec_card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        prec_inner = ctk.CTkFrame(prec_card, fg_color="transparent")
        prec_inner.pack(padx=25, pady=20)
        ctk.CTkLabel(prec_inner, text=f"{stats.get('precision_global', 0):.1f}%", font=("Segoe UI", 36, "bold"), text_color=COLORS["success"]).pack()
        ctk.CTkLabel(prec_inner, text="Precision Global", font=FONTS["body"], text_color=COLORS["text_muted"]).pack()

        # Card total shorts
        total_card = ctk.CTkFrame(stats_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        total_card.pack(side="left", fill="both", expand=True, padx=10)
        total_inner = ctk.CTkFrame(total_card, fg_color="transparent")
        total_inner.pack(padx=25, pady=20)
        ctk.CTkLabel(total_inner, text=str(stats.get('total_shorts', 0)), font=("Segoe UI", 36, "bold"), text_color=COLORS["cyan"]).pack()
        ctk.CTkLabel(total_inner, text="Shorts Registrados", font=FONTS["body"], text_color=COLORS["text_muted"]).pack()

        # Card patrones
        pat_card = ctk.CTkFrame(stats_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        pat_card.pack(side="left", fill="both", expand=True, padx=(10, 0))
        pat_inner = ctk.CTkFrame(pat_card, fg_color="transparent")
        pat_inner.pack(padx=25, pady=20)
        ctk.CTkLabel(pat_inner, text=str(stats.get('total_patrones', 0)), font=("Segoe UI", 36, "bold"), text_color=COLORS["purple"]).pack()
        ctk.CTkLabel(pat_inner, text="Patrones Descubiertos", font=FONTS["body"], text_color=COLORS["text_muted"]).pack()

        # Pesos de fichas
        pesos_card = self._crear_card(scroll, "Pesos de Fichas (Que predice mejor TU contenido)", COLORS["warning"])
        pesos_card.pack(fill="x", pady=(0, 20))

        pesos_content = ctk.CTkFrame(pesos_card, fg_color="transparent")
        pesos_content.pack(fill="x", padx=20, pady=15)

        pesos = stats.get("pesos_fichas", {})
        nombres_fichas = {
            "f0_titulo": ("Titulo", COLORS["warning"]),
            "f1_hook": ("Hook", COLORS["error"]),
            "f2_retention": ("Retention", COLORS["error"]),
            "f3_engagement": ("Engagement", COLORS["purple"]),
            "f4_loop": ("Loop/Replay", COLORS["info"]),
            "f5_formato": ("Formato", COLORS["cyan"]),
            "f6_originalidad": ("Originalidad", COLORS["pink"]),
            "f7_estructura": ("Estructura", COLORS["success"]),
        }

        pesos_grid = ctk.CTkFrame(pesos_content, fg_color="transparent")
        pesos_grid.pack(fill="x")

        for i, (key, (nombre, color)) in enumerate(nombres_fichas.items()):
            peso = pesos.get(key, 1.0)
            col = i % 4
            row = i // 4

            peso_frame = ctk.CTkFrame(pesos_grid, fg_color=COLORS["bg_card_alt"], corner_radius=8)
            peso_frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            pesos_grid.grid_columnconfigure(col, weight=1)

            inner = ctk.CTkFrame(peso_frame, fg_color="transparent")
            inner.pack(padx=15, pady=10)

            ctk.CTkLabel(inner, text=nombre, font=FONTS["small"], text_color=color).pack()
            ctk.CTkLabel(inner, text=f"{peso:.2f}", font=FONTS["subtitle"], text_color=COLORS["text"]).pack()

            # Indicador visual
            if peso > 1.2:
                ctk.CTkLabel(inner, text="Muy predictivo", font=FONTS["tiny"], text_color=COLORS["success"]).pack()
            elif peso < 0.8:
                ctk.CTkLabel(inner, text="Poco fiable", font=FONTS["tiny"], text_color=COLORS["error"]).pack()

        # Botones de accion
        btn_pesos_frame = ctk.CTkFrame(pesos_content, fg_color="transparent")
        btn_pesos_frame.pack(fill="x", pady=(15, 0))

        ctk.CTkButton(
            btn_pesos_frame, text="Recalcular Pesos",
            font=FONTS["small"], fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"], height=35,
            command=self._recalcular_pesos
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_pesos_frame, text="Descubrir Patrones",
            font=FONTS["small"], fg_color=COLORS["purple"],
            hover_color=COLORS["primary_hover"], height=35,
            command=self._descubrir_patrones
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_pesos_frame, text="Resetear Pesos",
            font=FONTS["small"], fg_color=COLORS["bg_card"],
            hover_color=COLORS["bg_hover"], height=35,
            command=self._resetear_pesos
        ).pack(side="left")

        # OUTLIERS - Top y Bottom performers
        outliers_card = self._crear_card(scroll, "Outliers: Shorts que necesitan análisis", COLORS["error"])
        outliers_card.pack(fill="x", pady=(0, 20))

        outliers_content = ctk.CTkFrame(outliers_card, fg_color="transparent")
        outliers_content.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(outliers_content, text="Los shorts con mejor y peor rendimiento necesitan sus guiones para análisis profundo", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 10))

        self.outliers_info_label = ctk.CTkLabel(outliers_content, text="Cargando...", font=FONTS["body"], text_color=COLORS["text"])
        self.outliers_info_label.pack(anchor="w", pady=(0, 10))

        # Frame para lista de outliers pendientes
        self.outliers_list_frame = ctk.CTkFrame(outliers_content, fg_color=COLORS["bg_card_alt"], corner_radius=8)
        self.outliers_list_frame.pack(fill="x", pady=(0, 15))

        # Botones de outliers
        outliers_btn_frame = ctk.CTkFrame(outliers_content, fg_color="transparent")
        outliers_btn_frame.pack(fill="x")

        ctk.CTkButton(
            outliers_btn_frame, text="Ver Outliers Pendientes",
            font=FONTS["small"], fg_color=COLORS["warning"],
            hover_color=COLORS["warning_light"], height=35,
            command=self._mostrar_outliers_pendientes
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            outliers_btn_frame, text="Analizar con IA",
            font=FONTS["small"], fg_color=COLORS["success"],
            hover_color=COLORS["success_light"], height=35,
            command=self._analizar_con_ia
        ).pack(side="left", padx=(0, 10))

        # Cargar outliers iniciales
        self._actualizar_outliers_info()

        # Patrones descubiertos
        patrones_card = self._crear_card(scroll, "Patrones Descubiertos", COLORS["purple"])
        patrones_card.pack(fill="x", pady=(0, 20))

        self.patrones_content = ctk.CTkFrame(patrones_card, fg_color="transparent")
        self.patrones_content.pack(fill="x", padx=20, pady=15)

        self._actualizar_patrones()

    # ===========================================================================
    # HELPERS UI
    # ===========================================================================

    def _crear_card(self, parent, titulo: str, color: str) -> ctk.CTkFrame:
        """Crea una card con titulo coloreado."""
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=12, border_width=1, border_color=COLORS["border"])

        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(15, 10))

        # Linea de color
        ctk.CTkFrame(header, fg_color=color, width=4, height=20, corner_radius=2).pack(side="left", padx=(0, 12))
        ctk.CTkLabel(header, text=titulo, font=FONTS["heading"], text_color=COLORS["text"]).pack(side="left")

        return card

    # ===========================================================================
    # ACCIONES
    # ===========================================================================

    def _guardar_y_buscar_similares(self):
        """Guarda el short y busca similares en el historial."""
        titulo = self.titulo_entry.get().strip()
        if not titulo:
            messagebox.showwarning("Titulo requerido", "Escribe un titulo para el short")
            return

        # Obtener datos del formulario
        canal_nombre = self.canal_var.get()
        datos_pre = {
            "canal_nombre": canal_nombre,
            "nicho": self.nicho_entry.get().strip(),
            "nicho_especifico": self.nicho_especifico_entry.get().strip(),
            "tipo_contenido": self.tipo_var.get(),
            "titulo": titulo,
            "titulos_alternativos": self.titulos_alt_text.get("1.0", tk.END).strip().split("\n"),
            "hook": self.hook_text.get("1.0", tk.END).strip(),
            "guion": self.guion_text.get("1.0", tk.END).strip(),
            "duracion_estimada": int(self.duracion_entry.get() or 0),
            "publico_objetivo": self.publico_entry.get().strip(),
            "alcance_tema": self.alcance_var.get()
        }

        # Crear short
        short = self.data_manager.crear_nuevo_short(titulo, "", canal_nombre)
        self.data_manager.guardar_datos_pre_publicacion(short["id"], datos_pre)
        self.short_actual_id = short["id"]

        # Buscar similares
        similares, metodo = self.similarity_engine.buscar_similares(datos_pre, limite=5)

        # Mostrar resultados
        self._mostrar_similares(similares, metodo)

        messagebox.showinfo("Guardado", f"Short guardado. Se encontraron {len(similares)} similares.")

    def _mostrar_similares(self, similares: list, metodo: str):
        """Muestra los shorts similares encontrados."""
        # Limpiar contenido anterior
        for widget in self.similares_content.winfo_children():
            widget.destroy()

        if not similares:
            ctk.CTkLabel(self.similares_content, text="No se encontraron shorts similares en tu historial", font=FONTS["small"], text_color=COLORS["text_dim"]).pack()
            return

        ctk.CTkLabel(self.similares_content, text=f"Metodo: {metodo.upper()} | {len(similares)} resultados", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 10))

        for sim in similares:
            sim_frame = ctk.CTkFrame(self.similares_content, fg_color=COLORS["bg_card_alt"], corner_radius=8)
            sim_frame.pack(fill="x", pady=5)

            inner = ctk.CTkFrame(sim_frame, fg_color="transparent")
            inner.pack(fill="x", padx=15, pady=10)

            # Titulo y similitud
            top_row = ctk.CTkFrame(inner, fg_color="transparent")
            top_row.pack(fill="x")

            ctk.CTkLabel(top_row, text=f"{sim['titulo'][:50]}...", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
            ctk.CTkLabel(top_row, text=f"{sim['similitud']*100:.0f}%", font=FONTS["body_bold"], text_color=COLORS["success"]).pack(side="right")

            # Metricas
            metricas = sim.get("metricas", {})
            met_row = ctk.CTkFrame(inner, fg_color="transparent")
            met_row.pack(fill="x", pady=(5, 0))

            ctk.CTkLabel(met_row, text=f"Views 7d: {metricas.get('views_7d', 0):,}", font=FONTS["small"], text_color=COLORS["cyan"]).pack(side="left", padx=(0, 15))
            ctk.CTkLabel(met_row, text=f"Retention: {metricas.get('retention', 0):.1f}%", font=FONTS["small"], text_color=COLORS["warning"]).pack(side="left", padx=(0, 15))
            ctk.CTkLabel(met_row, text=f"CTR: {metricas.get('ctr', 0):.1f}%", font=FONTS["small"], text_color=COLORS["purple"]).pack(side="left")

        # Prediccion basada en similares
        prediccion = self.similarity_engine.generar_prediccion_basada_en_similares(similares)
        if prediccion:
            pred_frame = ctk.CTkFrame(self.similares_content, fg_color=COLORS["success_dim"], corner_radius=8)
            pred_frame.pack(fill="x", pady=(15, 0))

            pred_inner = ctk.CTkFrame(pred_frame, fg_color="transparent")
            pred_inner.pack(fill="x", padx=15, pady=10)

            views_est = prediccion.get("views_estimadas", [0, 0])
            ctk.CTkLabel(pred_inner, text=f"Prediccion basada en similares: {views_est[0]:,} - {views_est[1]:,} views", font=FONTS["body_bold"], text_color=COLORS["success_light"]).pack(anchor="w")
            ctk.CTkLabel(pred_inner, text=f"Confianza: {prediccion.get('confianza', 'baja').upper()}", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")

    def _limpiar_formulario(self):
        """Limpia el formulario de nuevo analisis."""
        self.titulo_entry.delete(0, tk.END)
        self.titulos_alt_text.delete("1.0", tk.END)
        self.hook_text.delete("1.0", tk.END)
        self.guion_text.delete("1.0", tk.END)
        self.nicho_entry.delete(0, tk.END)
        self.nicho_especifico_entry.delete(0, tk.END)
        self.duracion_entry.delete(0, tk.END)
        self.publico_entry.delete(0, tk.END)
        self.short_actual_id = None

    def _actualizar_lista_shorts(self):
        """Actualiza la lista de shorts en el tab Mis Shorts."""
        # Limpiar lista actual
        for widget in self.shorts_listbox_frame.winfo_children():
            widget.destroy()

        shorts = self.data_manager.obtener_todos_shorts(limite=100)

        if not shorts:
            ctk.CTkLabel(self.shorts_listbox_frame, text="No hay shorts registrados", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(pady=20)
            return

        for short in shorts:
            pre_pub = short.get("pre_publicacion", {})
            titulo = pre_pub.get("titulo", "Sin titulo")[:40]
            estado = short.get("estado", "")
            short_id = short.get("id")

            # Color segun estado
            if estado == "con_metricas":
                estado_color = COLORS["success"]
                estado_text = "Con metricas"
            elif estado == "publicado":
                estado_color = COLORS["warning"]
                estado_text = "Publicado"
            else:
                estado_color = COLORS["text_muted"]
                estado_text = "Pre-pub"

            item_frame = ctk.CTkFrame(self.shorts_listbox_frame, fg_color=COLORS["bg_card_alt"], corner_radius=8, cursor="hand2")
            item_frame.pack(fill="x", pady=3)
            item_frame.bind("<Button-1>", lambda e, sid=short_id: self._seleccionar_short(sid))

            inner = ctk.CTkFrame(item_frame, fg_color="transparent")
            inner.pack(fill="x", padx=10, pady=8)
            inner.bind("<Button-1>", lambda e, sid=short_id: self._seleccionar_short(sid))

            ctk.CTkLabel(inner, text=titulo, font=FONTS["small"], text_color=COLORS["text"]).pack(anchor="w")
            ctk.CTkLabel(inner, text=estado_text, font=FONTS["tiny"], text_color=estado_color).pack(anchor="w")

    def _seleccionar_short(self, short_id: str):
        """Selecciona un short y carga sus datos."""
        from shared.predictor_data import obtener_short
        short = obtener_short(short_id)
        if not short:
            return

        self.short_actual_id = short_id
        pre_pub = short.get("pre_publicacion", {})
        post_pub = short.get("post_publicacion", {})

        # Actualizar label
        self.selected_short_label.configure(text=f"Editando: {pre_pub.get('titulo', 'Sin titulo')[:50]}")

        # Cargar metricas existentes
        self._limpiar_campos_metricas()

        self.duracion_media_entry.insert(0, str(post_pub.get("duracion_media", "")))
        self.porcentaje_vieron_entry.insert(0, str(post_pub.get("porcentaje_vieron", "")))
        self.impresiones_entry.insert(0, str(post_pub.get("impresiones", "")))
        self.ctr_entry.insert(0, str(post_pub.get("ctr", "")))
        self.views_24h_entry.insert(0, str(post_pub.get("views_24h", "")))
        self.views_48h_entry.insert(0, str(post_pub.get("views_48h", "")))
        self.views_7d_entry.insert(0, str(post_pub.get("views_7d", "")))
        self.likes_entry.insert(0, str(post_pub.get("likes", "")))
        self.comentarios_entry.insert(0, str(post_pub.get("comentarios", "")))
        self.shares_entry.insert(0, str(post_pub.get("shares", "")))
        self.que_funciono_text.insert("1.0", post_pub.get("que_funciono", ""))
        self.que_fallo_text.insert("1.0", post_pub.get("que_fallo", ""))

    def _limpiar_campos_metricas(self):
        """Limpia los campos de metricas."""
        self.duracion_media_entry.delete(0, tk.END)
        self.porcentaje_vieron_entry.delete(0, tk.END)
        self.impresiones_entry.delete(0, tk.END)
        self.ctr_entry.delete(0, tk.END)
        self.views_24h_entry.delete(0, tk.END)
        self.views_48h_entry.delete(0, tk.END)
        self.views_7d_entry.delete(0, tk.END)
        self.likes_entry.delete(0, tk.END)
        self.comentarios_entry.delete(0, tk.END)
        self.shares_entry.delete(0, tk.END)
        self.que_funciono_text.delete("1.0", tk.END)
        self.que_fallo_text.delete("1.0", tk.END)

    def _guardar_metricas(self):
        """Guarda las metricas y ejecuta analisis de aprendizaje."""
        if not self.short_actual_id:
            messagebox.showwarning("Selecciona un short", "Primero selecciona un short de la lista")
            return

        # Recoger datos
        datos_post = {
            "duracion_media": self._parse_float(self.duracion_media_entry.get()),
            "porcentaje_vieron": self._parse_float(self.porcentaje_vieron_entry.get()),
            "impresiones": self._parse_int(self.impresiones_entry.get()),
            "ctr": self._parse_float(self.ctr_entry.get()),
            "views_24h": self._parse_int(self.views_24h_entry.get()),
            "views_48h": self._parse_int(self.views_48h_entry.get()),
            "views_7d": self._parse_int(self.views_7d_entry.get()),
            "likes": self._parse_int(self.likes_entry.get()),
            "comentarios": self._parse_int(self.comentarios_entry.get()),
            "shares": self._parse_int(self.shares_entry.get()),
            "que_funciono": self.que_funciono_text.get("1.0", tk.END).strip(),
            "que_fallo": self.que_fallo_text.get("1.0", tk.END).strip()
        }

        # Guardar
        self.data_manager.guardar_datos_post_publicacion(self.short_actual_id, datos_post)

        # Analizar y ajustar pesos
        analisis = self.learning_engine.analizar_short_post_publicacion(self.short_actual_id)
        self.learning_engine.ajustar_pesos_tras_analisis(self.short_actual_id)
        self.learning_engine.calcular_precision_global()

        # Mostrar resultado del analisis
        msg = f"Metricas guardadas.\n\n"
        if analisis and "error" not in analisis:
            msg += f"Error prediccion views: {analisis.get('error_prediccion_views', 0):.1f}%\n"
            msg += f"Resultado real: {analisis.get('resultado_real', 'N/A')}\n\n"
            if analisis.get("aprendizajes"):
                msg += "Aprendizajes:\n"
                for ap in analisis["aprendizajes"][:3]:
                    msg += f"- {ap}\n"

        messagebox.showinfo("Analisis completado", msg)

        # Actualizar lista
        self._actualizar_lista_shorts()

    def _eliminar_short_seleccionado(self):
        """Elimina el short seleccionado."""
        if not self.short_actual_id:
            messagebox.showwarning("Selecciona un short", "Primero selecciona un short de la lista")
            return

        if messagebox.askyesno("Confirmar", "Eliminar este short? Esta accion no se puede deshacer."):
            self.data_manager.eliminar_short(self.short_actual_id)
            self.short_actual_id = None
            self._limpiar_campos_metricas()
            self.selected_short_label.configure(text="Selecciona un short de la lista")
            self._actualizar_lista_shorts()

    def _importar_csv(self):
        """Importa shorts desde CSV."""
        filepath = filedialog.askopenfilename(
            title="Seleccionar CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not filepath:
            return

        importados, errores = self.data_manager.importar_desde_csv(filepath)

        msg = f"Importados: {importados} shorts\n"
        if errores:
            msg += f"\nErrores ({len(errores)}):\n"
            for err in errores[:5]:
                msg += f"- {err}\n"
            if len(errores) > 5:
                msg += f"... y {len(errores) - 5} mas"

        messagebox.showinfo("Importacion completada", msg)
        self._actualizar_lista_shorts()

    def _exportar_csv(self):
        """Exporta shorts a CSV."""
        filepath = filedialog.asksaveasfilename(
            title="Guardar CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )
        if not filepath:
            return

        exito, msg = self.data_manager.exportar_a_csv(filepath)
        if exito:
            messagebox.showinfo("Exportacion completada", msg)
        else:
            messagebox.showerror("Error", msg)

    def _recalcular_pesos(self):
        """Recalcula todos los pesos."""
        nuevos_pesos = self.learning_engine.recalcular_todos_los_pesos()
        messagebox.showinfo("Pesos recalculados", "Los pesos han sido recalculados basandose en todo el historial")
        # Refrescar tab evolucion
        self._crear_tab_evolucion()

    def _descubrir_patrones(self):
        """Ejecuta descubrimiento de patrones."""
        patrones = self.learning_engine.descubrir_patrones()
        if patrones:
            messagebox.showinfo("Patrones", f"Se descubrieron {len(patrones)} patrones nuevos")
        else:
            messagebox.showinfo("Patrones", "No se encontraron patrones nuevos (necesitas mas datos)")
        self._actualizar_patrones()

    def _resetear_pesos(self):
        """Resetea pesos a valores por defecto."""
        if messagebox.askyesno("Confirmar", "Resetear todos los pesos a 1.0?"):
            from shared.predictor_data import resetear_pesos
            resetear_pesos()
            messagebox.showinfo("Pesos reseteados", "Todos los pesos han sido reseteados a 1.0")

    def _actualizar_outliers_info(self):
        """Actualiza la información de outliers pendientes."""
        outliers = self.learning_engine.obtener_outliers(top_n=10)
        total_sin_guion = outliers.get("total_sin_guion", 0)

        if total_sin_guion > 0:
            self.outliers_info_label.configure(
                text=f"⚠️ {total_sin_guion} shorts (top/bottom performers) necesitan guión para análisis",
                text_color=COLORS["warning"]
            )
        else:
            self.outliers_info_label.configure(
                text="✅ Todos los outliers tienen guión - listo para análisis con IA",
                text_color=COLORS["success"]
            )

    def _mostrar_outliers_pendientes(self):
        """Muestra ventana con outliers que necesitan guión."""
        outliers = self.learning_engine.obtener_outliers(top_n=10)
        pendientes = self.learning_engine.obtener_shorts_pendientes_guion(priorizar_outliers=True)

        if not pendientes:
            messagebox.showinfo("Sin pendientes", "Todos los outliers ya tienen guión cargado.")
            return

        # Crear ventana de outliers
        self._ventana_outliers = ctk.CTkToplevel(self.root)
        self._ventana_outliers.title("Outliers - Agregar Guiones")
        self._ventana_outliers.geometry("900x700")
        self._ventana_outliers.configure(fg_color=COLORS["bg_dark"])

        # Header
        header = ctk.CTkFrame(self._ventana_outliers, fg_color=COLORS["bg_medium"])
        header.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(header, text="📊 Shorts que necesitan guión para análisis", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(pady=15)
        ctk.CTkLabel(header, text="Agrega el guión de estos shorts para que el sistema pueda aprender de ellos", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(pady=(0, 15))

        # Lista scrollable
        scroll = ctk.CTkScrollableFrame(self._ventana_outliers, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Mostrar top performers primero
        top_ids = {s["id"] for s in outliers.get("sin_guion_top", [])}
        bottom_ids = {s["id"] for s in outliers.get("sin_guion_bottom", [])}

        for short in pendientes[:20]:  # Limitar a 20
            post = short.get("post_publicacion", {})
            pre = short.get("pre_publicacion", {})

            # Determinar si es top o bottom
            if short["id"] in top_ids:
                badge_text = "🔥 TOP"
                badge_color = COLORS["success"]
            elif short["id"] in bottom_ids:
                badge_text = "📉 BOTTOM"
                badge_color = COLORS["error"]
            else:
                badge_text = "📊"
                badge_color = COLORS["text_muted"]

            item_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=10)
            item_frame.pack(fill="x", pady=8)

            # Contenido
            content = ctk.CTkFrame(item_frame, fg_color="transparent")
            content.pack(fill="x", padx=15, pady=12)

            # Fila superior: badge, título, views
            top_row = ctk.CTkFrame(content, fg_color="transparent")
            top_row.pack(fill="x")

            ctk.CTkLabel(top_row, text=badge_text, font=FONTS["small"], text_color=badge_color).pack(side="left", padx=(0, 10))
            ctk.CTkLabel(top_row, text=pre.get("titulo", "Sin título")[:60], font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(top_row, text=f"{post.get('views_total', 0):,} views", font=FONTS["body_bold"], text_color=COLORS["cyan"]).pack(side="right")

            # Métricas
            met_row = ctk.CTkFrame(content, fg_color="transparent")
            met_row.pack(fill="x", pady=(5, 10))

            ctk.CTkLabel(met_row, text=f"Retention: {post.get('porcentaje_vieron', 0):.1f}%", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="left", padx=(0, 15))
            ctk.CTkLabel(met_row, text=f"CTR: {post.get('ctr', 0):.1f}%", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="left")

            # Campo de guión
            guion_label = ctk.CTkLabel(content, text="Guión:", font=FONTS["small"], text_color=COLORS["text_secondary"])
            guion_label.pack(anchor="w")

            guion_text = tk.Text(content, height=4, bg=COLORS["bg_input"], fg=COLORS["text"], font=("Segoe UI", 11), wrap="word")
            guion_text.pack(fill="x", pady=(5, 10))

            # Botón guardar
            btn_guardar = ctk.CTkButton(
                content, text="Guardar Guión",
                font=FONTS["small"], fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"], height=32,
                command=lambda sid=short["id"], gt=guion_text: self._guardar_guion_outlier(sid, gt)
            )
            btn_guardar.pack(anchor="e")

    def _guardar_guion_outlier(self, short_id: str, guion_text_widget):
        """Guarda el guión de un outlier."""
        guion = guion_text_widget.get("1.0", tk.END).strip()
        if not guion:
            messagebox.showwarning("Guión vacío", "Escribe el guión del short")
            return

        from shared.predictor_data import obtener_short, actualizar_short
        short = obtener_short(short_id)
        if short:
            pre_pub = short.get("pre_publicacion", {})
            pre_pub["guion"] = guion
            actualizar_short(short_id, {"pre_publicacion": pre_pub})

            messagebox.showinfo("Guardado", "Guión guardado correctamente")
            guion_text_widget.configure(state="disabled", bg=COLORS["bg_card_alt"])

            # Actualizar info
            self._actualizar_outliers_info()

    def _analizar_con_ia(self):
        """Ejecuta análisis con IA de los shorts con guión."""
        # Verificar que hay shorts con guión
        from shared.predictor_data import buscar_shorts_con_metricas
        shorts = buscar_shorts_con_metricas()
        shorts_con_guion = [s for s in shorts if s.get("pre_publicacion", {}).get("guion")]

        if len(shorts_con_guion) < 3:
            messagebox.showwarning(
                "Pocos guiones",
                f"Solo tienes {len(shorts_con_guion)} shorts con guión.\n\n"
                "Agrega guiones a más shorts (especialmente los top y bottom performers) "
                "para un análisis más preciso.\n\n"
                "Click en 'Ver Outliers Pendientes' para agregar guiones."
            )
            return

        # Confirmar
        if not messagebox.askyesno(
            "Analizar con IA",
            f"Se analizarán {len(shorts_con_guion)} shorts con guión usando Claude/DeepSeek.\n\n"
            "Esto descubrirá patrones de éxito y fracaso en TU contenido.\n\n"
            "¿Continuar?"
        ):
            return

        # Mostrar progreso
        self.root.config(cursor="wait")
        self.root.update()

        try:
            resultado = self.learning_engine.analizar_con_ia(shorts_con_guion)

            if resultado.get("error"):
                messagebox.showerror("Error", resultado["error"])
            elif resultado.get("exito"):
                analisis = resultado.get("analisis", {})

                msg = f"✅ Análisis completado\n\n"
                msg += f"Patrones de éxito: {len(analisis.get('patrones_exito', []))}\n"
                msg += f"Patrones de fracaso: {len(analisis.get('patrones_fracaso', []))}\n"
                msg += f"Patrones guardados: {resultado.get('patrones_guardados', 0)}\n\n"

                if analisis.get("recomendaciones"):
                    msg += "RECOMENDACIONES:\n"
                    for rec in analisis["recomendaciones"][:3]:
                        msg += f"• {rec}\n"

                messagebox.showinfo("Análisis IA", msg)

                # Actualizar UI
                self._actualizar_patrones()
                self._actualizar_outliers_info()
            else:
                messagebox.showinfo("Resultado", resultado.get("respuesta_raw", "Sin respuesta")[:500])

        finally:
            self.root.config(cursor="")

    # ===========================================================================
    # TAB 4: MODO PRUEBA (TESTING Y ENTRENAMIENTO)
    # ===========================================================================

    def _crear_tab_modo_prueba(self):
        """Tab para probar predicciones y entrenar el modelo."""
        tab = self.tabview.tab("Modo Prueba")

        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)

        # Header
        header_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        header_frame.pack(fill="x", pady=(10, 20))

        ctk.CTkLabel(header_frame, text="🎯 Modo Prueba / Entrenamiento", font=FONTS["title"], text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(header_frame, text="Introduce un titulo + guion, el sistema predice, y tu confirmas si acerto para que aprenda", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(5, 0))

        # Stats de precision
        self.prueba_stats_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        self.prueba_stats_frame.pack(fill="x", pady=(0, 20))
        self._actualizar_stats_prueba()

        # Formulario
        form_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        form_frame.pack(fill="x", pady=(0, 20))

        form_inner = ctk.CTkFrame(form_frame, fg_color="transparent")
        form_inner.pack(fill="x", padx=20, pady=20)

        # Titulo
        ctk.CTkLabel(form_inner, text="Titulo del Short:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w")
        self.prueba_titulo_entry = ctk.CTkEntry(form_inner, height=40, fg_color=COLORS["bg_input"], border_color=COLORS["border"], text_color=COLORS["text"], font=FONTS["body"])
        self.prueba_titulo_entry.pack(fill="x", pady=(5, 15))

        # Guion
        ctk.CTkLabel(form_inner, text="Guion completo:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w")
        self.prueba_guion_text = tk.Text(form_inner, height=8, bg=COLORS["bg_input"], fg=COLORS["text"], font=("Segoe UI", 12), wrap="word", insertbackground=COLORS["text"])
        self.prueba_guion_text.pack(fill="x", pady=(5, 15))

        # Boton predecir
        btn_predecir = ctk.CTkButton(
            form_inner, text="🔮 PREDECIR", font=FONTS["heading"],
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            height=50, command=self._ejecutar_prediccion_prueba
        )
        btn_predecir.pack(fill="x", pady=(10, 0))

        # Boton para ver receta viral
        btn_receta = ctk.CTkButton(
            form_inner, text="📋 Ver Receta Viral (qué necesita un guion para triunfar)",
            font=FONTS["body"], fg_color=COLORS["bg_card_alt"], hover_color=COLORS["bg_card"],
            text_color=COLORS["cyan"], height=35, command=self._mostrar_receta_viral
        )
        btn_receta.pack(fill="x", pady=(10, 0))

        # Resultado de prediccion
        self.resultado_prueba_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        self.resultado_prueba_frame.pack(fill="x", pady=(0, 20))

        self.resultado_prueba_inner = ctk.CTkFrame(self.resultado_prueba_frame, fg_color="transparent")
        self.resultado_prueba_inner.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(self.resultado_prueba_inner, text="Resultado aparecera aqui...", font=FONTS["body"], text_color=COLORS["text_dim"]).pack()

        # Frame para feedback (oculto inicialmente)
        self.feedback_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        self.feedback_frame.pack(fill="x", pady=(0, 20))
        self.feedback_frame.pack_forget()  # Ocultar inicialmente

        self.feedback_inner = ctk.CTkFrame(self.feedback_frame, fg_color="transparent")
        self.feedback_inner.pack(fill="x", padx=20, pady=20)

        # Variables para tracking
        self._prediccion_actual = None
        self._pruebas_realizadas = 0
        self._pruebas_acertadas = 0

    def _actualizar_stats_prueba(self):
        """Actualiza las estadisticas del modo prueba."""
        for widget in self.prueba_stats_frame.winfo_children():
            widget.destroy()

        inner = ctk.CTkFrame(self.prueba_stats_frame, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=15)

        # Obtener stats de pruebas
        from shared.predictor_data import load_data
        data = load_data()
        pruebas = data.get("pruebas_entrenamiento", {"total": 0, "aciertos": 0})
        total = pruebas.get("total", 0)
        aciertos = pruebas.get("aciertos", 0)
        precision = (aciertos / total * 100) if total > 0 else 0

        # Stats
        stats_row = ctk.CTkFrame(inner, fg_color="transparent")
        stats_row.pack(fill="x")

        stat1 = ctk.CTkFrame(stats_row, fg_color="transparent")
        stat1.pack(side="left", padx=20)
        ctk.CTkLabel(stat1, text=str(total), font=FONTS["subtitle"], text_color=COLORS["cyan"]).pack()
        ctk.CTkLabel(stat1, text="Pruebas", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack()

        stat2 = ctk.CTkFrame(stats_row, fg_color="transparent")
        stat2.pack(side="left", padx=20)
        ctk.CTkLabel(stat2, text=str(aciertos), font=FONTS["subtitle"], text_color=COLORS["success"]).pack()
        ctk.CTkLabel(stat2, text="Aciertos", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack()

        stat3 = ctk.CTkFrame(stats_row, fg_color="transparent")
        stat3.pack(side="left", padx=20)
        color_precision = COLORS["success"] if precision >= 70 else COLORS["warning"] if precision >= 50 else COLORS["error"]
        ctk.CTkLabel(stat3, text=f"{precision:.1f}%", font=FONTS["subtitle"], text_color=color_precision).pack()
        ctk.CTkLabel(stat3, text="Precision", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack()

    def _ejecutar_prediccion_prueba(self):
        """Ejecuta la prediccion usando el analizador de patrones."""
        titulo = self.prueba_titulo_entry.get().strip()
        guion = self.prueba_guion_text.get("1.0", tk.END).strip()

        if not titulo or not guion:
            messagebox.showwarning("Datos incompletos", "Introduce titulo y guion")
            return

        # Limpiar resultado anterior
        for widget in self.resultado_prueba_inner.winfo_children():
            widget.destroy()

        # Mostrar cargando
        ctk.CTkLabel(self.resultado_prueba_inner, text="Analizando patrones...", font=FONTS["body"], text_color=COLORS["text_muted"]).pack()
        self.root.update()

        # =====================================================================
        # USAR ANALIZADOR DE PATRONES (basado en datos reales)
        # =====================================================================
        from .analizador_guion import analizar_guion

        resultado = analizar_guion(titulo, guion)

        categoria = resultado["categoria_predicha"]
        puntuacion = resultado["puntuacion"]
        fortalezas = resultado["fortalezas"]
        debilidades = resultado["debilidades"]
        recomendaciones = resultado["recomendaciones"]

        # NUEVO v3.0: Obtener factores de nicho/crossover
        factores_nicho = resultado.get("factores_nicho_crossover", None)
        multiplicador_nicho = 1.0
        saturacion_nicho = None
        tiene_crossover = False

        if factores_nicho:
            multiplicador_nicho = factores_nicho.get("multiplicador_total", 1.0)
            saturacion_nicho = factores_nicho.get("desglose", {}).get("nicho", {}).get("detalle", {}).get("saturacion")
            tiene_crossover = factores_nicho.get("desglose", {}).get("crossover", {}).get("detalle", {}).get("tiene_crossover", False)

        # Estimar views basado en categoría
        if categoria == "VIRAL":
            views_min_ajustado = 1000000
            views_max_ajustado = 3000000
        elif categoria == "BUENO":
            views_min_ajustado = 400000
            views_max_ajustado = 1000000
        elif categoria == "MEDIO":
            views_min_ajustado = 100000
            views_max_ajustado = 400000
        else:
            views_min_ajustado = 10000
            views_max_ajustado = 100000

        # NUEVO v3.0: Ajustar views según multiplicador de nicho/crossover
        if multiplicador_nicho > 1.0:
            # Aplicar bonus moderado (30% del multiplicador)
            bonus = 1.0 + (multiplicador_nicho - 1.0) * 0.3
            views_min_ajustado = int(views_min_ajustado * bonus)
            views_max_ajustado = int(views_max_ajustado * bonus)
        elif multiplicador_nicho < 0.9:
            # Penalización por nicho saturado
            views_min_ajustado = int(views_min_ajustado * multiplicador_nicho)
            views_max_ajustado = int(views_max_ajustado * multiplicador_nicho)

        confianza = "alta" if puntuacion >= 70 else "media" if puntuacion >= 40 else "baja"

        # Colores según categoría
        if categoria == "VIRAL":
            cat_color = COLORS["success"]
            cat_emoji = "🔥"
        elif categoria == "BUENO":
            cat_color = COLORS["success_light"]
            cat_emoji = "✅"
        elif categoria == "MEDIO":
            cat_color = COLORS["warning"]
            cat_emoji = "⚠️"
        else:
            cat_color = COLORS["error"]
            cat_emoji = "❌"

        # Guardar prediccion actual
        self._prediccion_actual = {
            "titulo": titulo,
            "guion": guion,
            "categoria": categoria,
            "puntuacion": puntuacion,
            "views_min": views_min_ajustado,
            "views_max": views_max_ajustado,
            # NUEVO v3.0: Factores de nicho/crossover
            "multiplicador_nicho": multiplicador_nicho,
            "saturacion_nicho": saturacion_nicho,
            "tiene_crossover": tiene_crossover,
            "factores_nicho": factores_nicho
        }

        # Mostrar resultado
        for widget in self.resultado_prueba_inner.winfo_children():
            widget.destroy()

        # =====================================================================
        # CATEGORIA PRINCIPAL
        # =====================================================================
        cat_frame = ctk.CTkFrame(self.resultado_prueba_inner, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        cat_frame.pack(fill="x", pady=(0, 15))

        cat_inner = ctk.CTkFrame(cat_frame, fg_color="transparent")
        cat_inner.pack(pady=20)

        ctk.CTkLabel(cat_inner, text=f"{cat_emoji} PREDICCION: {categoria}", font=FONTS["title"], text_color=cat_color).pack()
        ctk.CTkLabel(cat_inner, text=f"Puntuación: {puntuacion}/100", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(pady=(10, 0))
        ctk.CTkLabel(cat_inner, text=f"Views estimadas: {views_min_ajustado:,} - {views_max_ajustado:,}", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(pady=(5, 0))
        ctk.CTkLabel(cat_inner, text=f"Confianza: {confianza.upper()}", font=FONTS["small"], text_color=COLORS["cyan"]).pack(pady=(5, 0))

        # NUEVO v3.0: Mostrar multiplicador de nicho/crossover
        if factores_nicho:
            mult_color = COLORS["success"] if multiplicador_nicho >= 3.0 else COLORS["warning"] if multiplicador_nicho >= 1.0 else COLORS["error"]
            mult_text = f"Multiplicador nicho: {multiplicador_nicho}x"
            if saturacion_nicho:
                mult_text += f" ({saturacion_nicho})"
            if tiene_crossover:
                mult_text += " + CROSSOVER"
            ctk.CTkLabel(cat_inner, text=mult_text, font=FONTS["small"], text_color=mult_color).pack(pady=(5, 0))

        # =====================================================================
        # FORTALEZAS (lo que tiene bien)
        # =====================================================================
        if fortalezas:
            fort_frame = ctk.CTkFrame(self.resultado_prueba_inner, fg_color=COLORS["bg_card"], corner_radius=12)
            fort_frame.pack(fill="x", pady=(0, 10))

            ctk.CTkLabel(fort_frame, text="✅ FORTALEZAS", font=FONTS["subtitle"], text_color=COLORS["success"]).pack(anchor="w", padx=15, pady=(15, 5))

            for f in fortalezas:
                ctk.CTkLabel(fort_frame, text=f"• {f}", font=FONTS["body"], text_color=COLORS["text_secondary"], wraplength=550, justify="left").pack(anchor="w", padx=20, pady=2)

            ctk.CTkFrame(fort_frame, height=10, fg_color="transparent").pack()

        # =====================================================================
        # DEBILIDADES (lo que le falta)
        # =====================================================================
        if debilidades:
            deb_frame = ctk.CTkFrame(self.resultado_prueba_inner, fg_color=COLORS["bg_card"], corner_radius=12)
            deb_frame.pack(fill="x", pady=(0, 10))

            ctk.CTkLabel(deb_frame, text="⚠️ DEBILIDADES", font=FONTS["subtitle"], text_color=COLORS["warning"]).pack(anchor="w", padx=15, pady=(15, 5))

            for d in debilidades:
                ctk.CTkLabel(deb_frame, text=f"• {d}", font=FONTS["body"], text_color=COLORS["text_secondary"], wraplength=550, justify="left").pack(anchor="w", padx=20, pady=2)

            ctk.CTkFrame(deb_frame, height=10, fg_color="transparent").pack()

        # =====================================================================
        # RECOMENDACIONES (cómo mejorarlo) - LO MÁS IMPORTANTE
        # =====================================================================
        if recomendaciones:
            # Guardar recomendaciones para poder copiarlas
            self._ultimas_recomendaciones = recomendaciones

            rec_frame = ctk.CTkFrame(self.resultado_prueba_inner, fg_color=COLORS["bg_card_alt"], corner_radius=12)
            rec_frame.pack(fill="x", pady=(0, 15))

            # Header con titulo y boton copiar
            rec_header = ctk.CTkFrame(rec_frame, fg_color="transparent")
            rec_header.pack(fill="x", padx=15, pady=(15, 10))

            ctk.CTkLabel(rec_header, text="🎯 PARA MEJORAR TU GUION:", font=FONTS["subtitle"], text_color=COLORS["cyan"]).pack(side="left")

            ctk.CTkButton(
                rec_header, text="📋 Copiar Recomendaciones",
                font=FONTS["small"], fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                width=180, height=30, command=self._copiar_recomendaciones
            ).pack(side="right")

            for rec in recomendaciones:
                # Cada recomendación tiene: tipo, problema, solucion, ejemplos
                tipo = rec.get("tipo", "")
                problema = rec.get("problema", "")
                solucion = rec.get("solucion", "")
                ejemplos = rec.get("ejemplos", [])

                # Frame para cada recomendación
                rec_item = ctk.CTkFrame(rec_frame, fg_color=COLORS["bg_card"], corner_radius=8)
                rec_item.pack(fill="x", padx=15, pady=5)

                ctk.CTkLabel(rec_item, text=f"📌 {tipo}", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w", padx=10, pady=(10, 2))
                ctk.CTkLabel(rec_item, text=f"Problema: {problema}", font=FONTS["small"], text_color=COLORS["error"], wraplength=500, justify="left").pack(anchor="w", padx=10, pady=2)
                ctk.CTkLabel(rec_item, text=f"Solución: {solucion}", font=FONTS["small"], text_color=COLORS["success"], wraplength=500, justify="left").pack(anchor="w", padx=10, pady=2)

                if ejemplos:
                    ctk.CTkLabel(rec_item, text="Ejemplos:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=10, pady=(5, 2))
                    for ej in ejemplos[:3]:
                        ctk.CTkLabel(rec_item, text=f"  → \"{ej}\"", font=FONTS["small"], text_color=COLORS["cyan"], wraplength=480, justify="left").pack(anchor="w", padx=15, pady=1)

                ctk.CTkFrame(rec_item, height=5, fg_color="transparent").pack()

            ctk.CTkFrame(rec_frame, height=10, fg_color="transparent").pack()

        # =====================================================================
        # CATALIZADOR VIRAL (validado con 317 shorts, 5K+ views)
        # =====================================================================
        catalizador = resultado.get("catalizador", {})
        if catalizador:
            cat_frame = ctk.CTkFrame(self.resultado_prueba_inner, fg_color=COLORS["bg_card"], corner_radius=12)
            cat_frame.pack(fill="x", pady=(0, 15))

            if catalizador.get("tiene_catalizador"):
                # Tiene catalizador - mostrar en verde (datos validados 789 videos)
                tipo = catalizador.get('tipo', 'DESCONOCIDO')
                # EXCLUSION: 310K avg, DESTRUCCION: 187K avg, NEGACION: 91K avg, COMPARACION: 40K avg
                bonus_texts = {
                    "EXCLUSION": " (310K avg - MEJOR)",
                    "DESTRUCCION": " (187K avg)",
                    "ACUSACION": " (150K avg)",
                    "NEGACION": " (91K avg)",
                    "COMPARACION": " (40K avg - INEFICAZ)",
                    "PARADOJA": " (efectivo)"
                }
                bonus_text = bonus_texts.get(tipo, "")

                ctk.CTkLabel(
                    cat_frame,
                    text=f"🧬 CATALIZADOR: {tipo}{bonus_text}",
                    font=FONTS["subtitle"],
                    text_color=COLORS["success"]
                ).pack(anchor="w", padx=15, pady=(15, 5))

                info = f"Score: {catalizador['score']}/100"
                if catalizador.get("en_titulo"):
                    if not catalizador.get("es_pregunta"):
                        info += " | ✅ AFIRMACIÓN + TÍTULO (óptimo)"
                    else:
                        info += " | ⚠️ Pregunta (mejor como afirmación)"
                else:
                    info += " | ⚠️ No está en título"

                ctk.CTkLabel(cat_frame, text=info, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=15)

                if catalizador.get("encontrados"):
                    ctk.CTkLabel(
                        cat_frame,
                        text=f"Detectado: {', '.join(catalizador['encontrados'][:3])}",
                        font=FONTS["body"],
                        text_color=COLORS["success"]
                    ).pack(anchor="w", padx=15, pady=(5, 5))

                # Mostrar sugerencia
                if catalizador.get("sugerencia"):
                    ctk.CTkLabel(
                        cat_frame,
                        text=f"💡 {catalizador['sugerencia']}",
                        font=FONTS["small"],
                        text_color=COLORS["cyan"],
                        wraplength=550
                    ).pack(anchor="w", padx=15, pady=(0, 10))

            elif catalizador.get("pregunta_sin_cat"):
                # PREGUNTA SIN CATALIZADOR - advertencia especial (rojo intenso)
                ctk.CTkLabel(
                    cat_frame,
                    text="🚨 PREGUNTA SIN CATALIZADOR (-17% views)",
                    font=FONTS["subtitle"],
                    text_color="#ff4444"
                ).pack(anchor="w", padx=15, pady=(15, 5))

                ctk.CTkLabel(
                    cat_frame,
                    text="Dato validado con 317 shorts: las preguntas sin catalizador tienen 17% menos views",
                    font=FONTS["small"],
                    text_color=COLORS["error"],
                    wraplength=550
                ).pack(anchor="w", padx=15, pady=2)

                soluciones = [
                    "• OPCIÓN 1: Añadir NUNCA/NADIE → '¿Por qué NUNCA usó X?'",
                    "• OPCIÓN 2: Cambiar a afirmación → 'X NUNCA usó Y'",
                    "• MEJOR: Afirmación + DESTRUYE → 'X DESTRUYE a Y'"
                ]
                for sol in soluciones:
                    ctk.CTkLabel(cat_frame, text=sol, font=FONTS["small"], text_color=COLORS["warning"]).pack(anchor="w", padx=25, pady=1)

                ctk.CTkFrame(cat_frame, height=10, fg_color="transparent").pack()

            else:
                # Sin catalizador (pero no es pregunta) - advertencia normal
                ctk.CTkLabel(
                    cat_frame,
                    text="⚠️ SIN CATALIZADOR (-65% views potenciales)",
                    font=FONTS["subtitle"],
                    text_color=COLORS["warning"]
                ).pack(anchor="w", padx=15, pady=(15, 5))

                ctk.CTkLabel(
                    cat_frame,
                    text="Los virales (500K+) tienen 53% catalizador vs 25% en fracasos (<20K)",
                    font=FONTS["small"],
                    text_color=COLORS["text_secondary"],
                    wraplength=550
                ).pack(anchor="w", padx=15, pady=2)

                ejemplos = [
                    "• DESTRUYE (+127% views): 'X DESTRUYE todo lo que creías'",
                    "• NUNCA/NADIE (+60% views): 'NADIE recuerda que X hizo Y'",
                    "• EXCLUSIÓN: 'TODOS murieron menos UNO'"
                ]
                for ej in ejemplos:
                    ctk.CTkLabel(cat_frame, text=ej, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=25, pady=1)

                ctk.CTkFrame(cat_frame, height=10, fg_color="transparent").pack()

        # =====================================================================
        # POSICIÓN DEL HOOK (validado: 616K vs 240K)
        # =====================================================================
        posicion_hook = resultado.get("posicion_hook", {})
        if posicion_hook:
            hook_frame = ctk.CTkFrame(self.resultado_prueba_inner, fg_color=COLORS["bg_card"], corner_radius=12)
            hook_frame.pack(fill="x", pady=(0, 15))

            if posicion_hook.get("hook_al_inicio"):
                # Hook bien posicionado
                ctk.CTkLabel(
                    hook_frame,
                    text="🎯 HOOK AL INICIO (patrón 600K+)",
                    font=FONTS["subtitle"],
                    text_color=COLORS["success"]
                ).pack(anchor="w", padx=15, pady=(15, 5))

                scores_text = f"Score inicio: {posicion_hook['score_inicio']}/100 | Score final: {posicion_hook['score_final']}/100"
                ctk.CTkLabel(hook_frame, text=scores_text, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=15)

                if posicion_hook.get("tiene_tribal"):
                    ctk.CTkLabel(
                        hook_frame,
                        text="✅ Validación tribal detectada ('fans tienen razón')",
                        font=FONTS["small"],
                        text_color=COLORS["success"]
                    ).pack(anchor="w", padx=15, pady=(5, 10))
                else:
                    ctk.CTkFrame(hook_frame, height=10, fg_color="transparent").pack()

            else:
                # Hook mal posicionado
                if posicion_hook.get("score_final", 0) > posicion_hook.get("score_inicio", 0):
                    titulo_hook = "⚠️ HOOK AL FINAL (pierde viralidad)"
                    color_hook = COLORS["warning"]
                else:
                    titulo_hook = "⚠️ HOOK DÉBIL"
                    color_hook = COLORS["warning"]

                ctk.CTkLabel(
                    hook_frame,
                    text=titulo_hook,
                    font=FONTS["subtitle"],
                    text_color=color_hook
                ).pack(anchor="w", padx=15, pady=(15, 5))

                problema = posicion_hook.get("problema", "")
                if problema:
                    ctk.CTkLabel(
                        hook_frame,
                        text=f"Problema: {problema}",
                        font=FONTS["small"],
                        text_color=COLORS["error"],
                        wraplength=550
                    ).pack(anchor="w", padx=15, pady=2)

                scores_text = f"Score inicio: {posicion_hook['score_inicio']}/100 | Score final: {posicion_hook['score_final']}/100"
                ctk.CTkLabel(hook_frame, text=scores_text, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=15, pady=(5, 2))

                sugerencia = posicion_hook.get("sugerencia", "")
                if sugerencia:
                    ctk.CTkLabel(
                        hook_frame,
                        text=f"💡 {sugerencia}",
                        font=FONTS["small"],
                        text_color=COLORS["cyan"],
                        wraplength=550
                    ).pack(anchor="w", padx=15, pady=(5, 5))

                # Ejemplo del patrón viral
                ctk.CTkLabel(
                    hook_frame,
                    text="Ejemplo viral (616K): 'Kishimoto introdujo técnicas rotas y las mandó al olvido. Sin explicación.'",
                    font=FONTS["small"],
                    text_color=COLORS["success"],
                    wraplength=550
                ).pack(anchor="w", padx=15, pady=(5, 10))

        # =====================================================================
        # FRANQUICIA (validado con 789 videos)
        # =====================================================================
        metricas_datos = resultado.get("metricas_datos", {})
        franquicia = metricas_datos.get("franquicia", {})
        if franquicia and franquicia.get("franquicia") != "otro":
            franq_frame = ctk.CTkFrame(self.resultado_prueba_inner, fg_color=COLORS["bg_card"], corner_radius=12)
            franq_frame.pack(fill="x", pady=(0, 15))

            tier = franquicia.get("tier", "B")
            nombre_franq = franquicia.get("franquicia", "").upper()

            # Colores según tier
            tier_colors = {
                "S": COLORS["success"],  # JJK - 497K avg, 31% viral
                "A": COLORS["success_light"],  # One Piece
                "B": COLORS["text_secondary"],  # Bleach
                "C": COLORS["warning"],  # Naruto - saturada
                "D": COLORS["error"]  # Dragon Ball - muy saturada
            }
            tier_stats = {
                "S": "497K avg, 31% viral",
                "A": "Buena tasa",
                "B": "Normal",
                "C": "30K avg, 0.5% viral - SATURADA",
                "D": "MUY SATURADA"
            }

            ctk.CTkLabel(
                franq_frame,
                text=f"🎯 FRANQUICIA: {nombre_franq} (Tier {tier})",
                font=FONTS["subtitle"],
                text_color=tier_colors.get(tier, COLORS["text"])
            ).pack(anchor="w", padx=15, pady=(15, 5))

            ctk.CTkLabel(
                franq_frame,
                text=tier_stats.get(tier, ""),
                font=FONTS["small"],
                text_color=COLORS["text_muted"]
            ).pack(anchor="w", padx=15)

            if franquicia.get("advertencia"):
                ctk.CTkLabel(
                    franq_frame,
                    text=f"⚠️ {franquicia['advertencia']}",
                    font=FONTS["small"],
                    text_color=COLORS["warning"],
                    wraplength=550
                ).pack(anchor="w", padx=15, pady=(5, 10))
            else:
                ctk.CTkFrame(franq_frame, height=10, fg_color="transparent").pack()

        # =====================================================================
        # ALERTAS CRÍTICAS (emojis, números, palabras fracaso)
        # =====================================================================
        tiene_numero = metricas_datos.get("tiene_numero", False)
        palabras_fracaso = metricas_datos.get("palabras_fracaso", [])
        emojis = resultado.get("metricas_ciencia", {}).get("emojis", 0)

        if tiene_numero or palabras_fracaso or emojis > 0:
            alert_frame = ctk.CTkFrame(self.resultado_prueba_inner, fg_color="#2d1f1f", corner_radius=12)
            alert_frame.pack(fill="x", pady=(0, 15))

            ctk.CTkLabel(
                alert_frame,
                text="🚨 ALERTAS CRÍTICAS (validado con 789 videos)",
                font=FONTS["subtitle"],
                text_color=COLORS["error"]
            ).pack(anchor="w", padx=15, pady=(15, 5))

            if emojis > 0:
                ctk.CTkLabel(
                    alert_frame,
                    text=f"❌ EMOJIS DETECTADOS ({emojis}) - 0% de virales usan emoji (+1236% sin ellos)",
                    font=FONTS["small"],
                    text_color=COLORS["error"]
                ).pack(anchor="w", padx=15, pady=2)

            if tiene_numero:
                ctk.CTkLabel(
                    alert_frame,
                    text="❌ NÚMERO EN TÍTULO - 8% virales vs 16% fracasos (+186% sin números)",
                    font=FONTS["small"],
                    text_color=COLORS["error"]
                ).pack(anchor="w", padx=15, pady=2)

            if palabras_fracaso:
                ctk.CTkLabel(
                    alert_frame,
                    text=f"❌ PALABRAS FRACASO: {', '.join(palabras_fracaso)} (9x más en fracasos)",
                    font=FONTS["small"],
                    text_color=COLORS["error"]
                ).pack(anchor="w", padx=15, pady=2)

            ctk.CTkFrame(alert_frame, height=10, fg_color="transparent").pack()

        # Mostrar frame de feedback
        self._mostrar_feedback()

    def _mostrar_feedback(self):
        """Muestra los botones de feedback."""
        # Limpiar y mostrar frame
        for widget in self.feedback_inner.winfo_children():
            widget.destroy()

        self.feedback_frame.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(self.feedback_inner, text="¿ACERTE?", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(pady=(0, 15))
        ctk.CTkLabel(self.feedback_inner, text="Dime si la prediccion fue correcta para que el sistema aprenda", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(pady=(0, 15))

        # Botones de categoria real
        btns_frame = ctk.CTkFrame(self.feedback_inner, fg_color="transparent")
        btns_frame.pack()

        ctk.CTkButton(
            btns_frame, text="🔥 Era VIRAL (1M+)",
            font=FONTS["body_bold"], fg_color=COLORS["success"], hover_color=COLORS["success_light"],
            width=180, height=45, command=lambda: self._registrar_feedback("VIRAL")
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btns_frame, text="✅ Era BUENO (400K-1M)",
            font=FONTS["body_bold"], fg_color=COLORS["success_light"], hover_color=COLORS["success"],
            width=180, height=45, command=lambda: self._registrar_feedback("BUENO")
        ).pack(side="left", padx=5)

        ctns_frame2 = ctk.CTkFrame(self.feedback_inner, fg_color="transparent")
        ctns_frame2.pack(pady=(10, 0))

        ctk.CTkButton(
            ctns_frame2, text="⚠️ Era MEDIO (100K-400K)",
            font=FONTS["body_bold"], fg_color=COLORS["warning"], hover_color=COLORS["warning_light"],
            width=180, height=45, command=lambda: self._registrar_feedback("MEDIO")
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            ctns_frame2, text="❌ Era FRACASO (<100K)",
            font=FONTS["body_bold"], fg_color=COLORS["error"], hover_color=COLORS["error_light"],
            width=180, height=45, command=lambda: self._registrar_feedback("FRACASO")
        ).pack(side="left", padx=5)

    def _registrar_feedback(self, categoria_real: str):
        """Registra el feedback y ajusta el modelo."""
        if not self._prediccion_actual:
            return

        categoria_predicha = self._prediccion_actual["categoria"]
        acerto = categoria_predicha == categoria_real

        # Actualizar stats en el JSON
        from shared.predictor_data import load_data, save_data
        data = load_data()

        if "pruebas_entrenamiento" not in data:
            data["pruebas_entrenamiento"] = {"total": 0, "aciertos": 0, "historial": []}

        data["pruebas_entrenamiento"]["total"] += 1
        if acerto:
            data["pruebas_entrenamiento"]["aciertos"] += 1

        # Guardar historial de prueba
        data["pruebas_entrenamiento"]["historial"].append({
            "fecha": datetime.now().isoformat(),
            "titulo": self._prediccion_actual["titulo"][:50],
            "predicha": categoria_predicha,
            "real": categoria_real,
            "acerto": acerto
        })

        # Ajustar pesos segun feedback
        pesos = data.get("pesos_fichas", {})
        if acerto:
            # Aumentar confianza en las fichas
            for ficha in pesos:
                pesos[ficha] = min(2.0, pesos[ficha] + 0.02)
        else:
            # Ajustar segun direccion del error
            if categoria_real in ["VIRAL", "BUENO"] and categoria_predicha in ["MEDIO", "FRACASO"]:
                # Subestimamos: aumentar pesos
                for ficha in pesos:
                    pesos[ficha] = min(2.0, pesos[ficha] + 0.05)
            elif categoria_real in ["MEDIO", "FRACASO"] and categoria_predicha in ["VIRAL", "BUENO"]:
                # Sobreestimamos: reducir pesos
                for ficha in pesos:
                    pesos[ficha] = max(0.5, pesos[ficha] - 0.05)

        data["pesos_fichas"] = pesos
        save_data(data)

        # Mostrar resultado
        if acerto:
            messagebox.showinfo("✅ CORRECTO", f"La prediccion '{categoria_predicha}' fue correcta!\n\nEl modelo mantiene su confianza.")
        else:
            messagebox.showinfo("❌ INCORRECTO", f"Predije '{categoria_predicha}' pero era '{categoria_real}'.\n\nEl modelo ha ajustado sus pesos para mejorar.")

        # Ocultar feedback y limpiar
        self.feedback_frame.pack_forget()
        self._prediccion_actual = None
        self.prueba_titulo_entry.delete(0, tk.END)
        self.prueba_guion_text.delete("1.0", tk.END)

        # Actualizar stats
        self._actualizar_stats_prueba()

        # Limpiar resultado
        for widget in self.resultado_prueba_inner.winfo_children():
            widget.destroy()
        ctk.CTkLabel(self.resultado_prueba_inner, text="Introduce otro titulo + guion para seguir entrenando", font=FONTS["body"], text_color=COLORS["text_dim"]).pack()

    def _mostrar_receta_viral(self):
        """Muestra la receta para crear guiones virales."""
        from .analizador_guion import generar_receta_viral

        receta = generar_receta_viral()

        # Crear ventana popup
        popup = ctk.CTkToplevel(self.root)
        popup.title("Receta para Guion Viral")
        popup.geometry("700x800")
        popup.configure(fg_color=COLORS["bg_main"])

        # Scrollable frame
        scroll = ctk.CTkScrollableFrame(popup, fg_color=COLORS["bg_main"])
        scroll.pack(fill="both", expand=True, padx=20, pady=20)

        # Titulo
        ctk.CTkLabel(scroll, text="🔥 RECETA PARA GUION VIRAL", font=FONTS["title"], text_color=COLORS["cyan"]).pack(pady=(0, 20))

        ctk.CTkLabel(scroll, text="Basado en análisis de 1,300+ shorts con datos reales", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(pady=(0, 20))

        # INGREDIENTES NECESARIOS
        ctk.CTkLabel(scroll, text="✅ INGREDIENTES NECESARIOS:", font=FONTS["subtitle"], text_color=COLORS["success"]).pack(anchor="w", pady=(10, 10))

        for ing in receta.get("ingredientes", []):
            ing_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=10)
            ing_frame.pack(fill="x", pady=5)

            inner = ctk.CTkFrame(ing_frame, fg_color="transparent")
            inner.pack(fill="x", padx=15, pady=10)

            # Header con importancia
            header = ctk.CTkFrame(inner, fg_color="transparent")
            header.pack(fill="x")

            elemento = ing.get("elemento", "")
            importancia = ing.get("importancia", "")
            imp_color = COLORS["error"] if importancia == "CRÍTICO" else COLORS["warning"] if importancia == "ALTO" else COLORS["text_muted"]

            ctk.CTkLabel(header, text=f"📌 {elemento}", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
            ctk.CTkLabel(header, text=f"[{importancia}]", font=FONTS["small"], text_color=imp_color).pack(side="right")

            # Descripcion
            ctk.CTkLabel(inner, text=ing.get("descripcion", ""), font=FONTS["small"], text_color=COLORS["text_secondary"], wraplength=600, justify="left").pack(anchor="w", pady=(5, 0))

            # Palabras clave o frases
            if ing.get("palabras_clave"):
                palabras = ", ".join(ing["palabras_clave"][:6])
                ctk.CTkLabel(inner, text=f"Palabras: {palabras}", font=FONTS["small"], text_color=COLORS["cyan"], wraplength=600).pack(anchor="w", pady=(5, 0))

            if ing.get("frases"):
                frases = ", ".join(ing["frases"][:4])
                ctk.CTkLabel(inner, text=f"Frases: {frases}", font=FONTS["small"], text_color=COLORS["cyan"], wraplength=600).pack(anchor="w", pady=(5, 0))

            if ing.get("ejemplos"):
                ctk.CTkLabel(inner, text="Ejemplos:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(5, 0))
                for ej in ing["ejemplos"][:2]:
                    ctk.CTkLabel(inner, text=f"  → \"{ej}\"", font=FONTS["small"], text_color=COLORS["purple"], wraplength=580).pack(anchor="w")

        # LO QUE DEBES EVITAR
        ctk.CTkLabel(scroll, text="❌ LO QUE DEBES EVITAR:", font=FONTS["subtitle"], text_color=COLORS["error"]).pack(anchor="w", pady=(20, 10))

        for evitar in receta.get("evitar", []):
            ev_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card_alt"], corner_radius=10)
            ev_frame.pack(fill="x", pady=5)

            inner = ctk.CTkFrame(ev_frame, fg_color="transparent")
            inner.pack(fill="x", padx=15, pady=10)

            ctk.CTkLabel(inner, text=f"🚫 {evitar.get('elemento', '')}", font=FONTS["body_bold"], text_color=COLORS["error"]).pack(anchor="w")
            ctk.CTkLabel(inner, text=evitar.get("problema", ""), font=FONTS["small"], text_color=COLORS["text_secondary"], wraplength=600).pack(anchor="w", pady=(5, 0))

            if evitar.get("frases_a_evitar"):
                frases = ", ".join(evitar["frases_a_evitar"][:4])
                ctk.CTkLabel(inner, text=f"Evitar: {frases}", font=FONTS["small"], text_color=COLORS["warning"], wraplength=600).pack(anchor="w", pady=(5, 0))

            if evitar.get("ejemplo_malo") and evitar.get("ejemplo_bueno"):
                ctk.CTkLabel(inner, text=f"❌ MALO: \"{evitar['ejemplo_malo']}\"", font=FONTS["small"], text_color=COLORS["error"], wraplength=580).pack(anchor="w", pady=(5, 0))
                ctk.CTkLabel(inner, text=f"✅ BUENO: \"{evitar['ejemplo_bueno']}\"", font=FONTS["small"], text_color=COLORS["success"], wraplength=580).pack(anchor="w")

        # Resumen final
        resumen_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        resumen_frame.pack(fill="x", pady=(20, 10))

        inner = ctk.CTkFrame(resumen_frame, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(inner, text="💡 RESUMEN: VIRAL = PROVOCAR, FRACASO = INFORMAR", font=FONTS["body_bold"], text_color=COLORS["cyan"]).pack()
        ctk.CTkLabel(inner, text="Los virales toman postura, opinan fuerte, generan conflicto.", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(pady=(5, 0))
        ctk.CTkLabel(inner, text="Los fracasos educan, informan neutral, no provocan.", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack()

        # Boton cerrar
        ctk.CTkButton(scroll, text="Cerrar", font=FONTS["body"], fg_color=COLORS["cyan"], hover_color=COLORS["purple"], height=40, command=popup.destroy).pack(pady=20)

        popup.focus_force()

    def _copiar_recomendaciones(self):
        """Copia las recomendaciones al portapapeles en formato texto."""
        if not hasattr(self, '_ultimas_recomendaciones') or not self._ultimas_recomendaciones:
            messagebox.showinfo("Info", "No hay recomendaciones para copiar")
            return

        # Formatear recomendaciones como texto
        texto = "🎯 RECOMENDACIONES PARA MEJORAR EL GUION:\n"
        texto += "=" * 50 + "\n\n"

        for i, rec in enumerate(self._ultimas_recomendaciones, 1):
            tipo = rec.get("tipo", "")
            problema = rec.get("problema", "")
            solucion = rec.get("solucion", "")
            ejemplos = rec.get("ejemplos", [])

            texto += f"{i}. {tipo}\n"
            texto += f"   PROBLEMA: {problema}\n"
            texto += f"   SOLUCIÓN: {solucion}\n"

            if ejemplos:
                texto += "   EJEMPLOS:\n"
                for ej in ejemplos[:3]:
                    texto += f"      → \"{ej}\"\n"

            texto += "\n"

        texto += "=" * 50 + "\n"
        texto += "💡 RECUERDA: Los guiones virales PROVOCAN, los fracasos solo INFORMAN.\n"

        # Copiar al portapapeles
        self.root.clipboard_clear()
        self.root.clipboard_append(texto)
        self.root.update()  # Necesario para que se mantenga en el portapapeles

        messagebox.showinfo("Copiado", "Recomendaciones copiadas al portapapeles.\n\nPuedes pegarlas en Claude o en el generador de guiones.")

    def _actualizar_patrones(self):
        """Actualiza la lista de patrones en el tab Evolucion."""
        for widget in self.patrones_content.winfo_children():
            widget.destroy()

        patrones = self.data_manager.get_patrones()

        if not patrones:
            ctk.CTkLabel(self.patrones_content, text="No hay patrones descubiertos aun. Necesitas al menos 5 shorts con metricas.", font=FONTS["small"], text_color=COLORS["text_dim"]).pack()
            return

        for patron in patrones:
            pat_frame = ctk.CTkFrame(self.patrones_content, fg_color=COLORS["bg_card_alt"], corner_radius=8)
            pat_frame.pack(fill="x", pady=5)

            inner = ctk.CTkFrame(pat_frame, fg_color="transparent")
            inner.pack(fill="x", padx=15, pady=10)

            top_row = ctk.CTkFrame(inner, fg_color="transparent")
            top_row.pack(fill="x")

            ctk.CTkLabel(top_row, text=patron.get("nombre", ""), font=FONTS["body_bold"], text_color=COLORS["purple"]).pack(side="left")
            ctk.CTkLabel(top_row, text=f"Confianza: {patron.get('confianza', 0)*100:.0f}%", font=FONTS["small"], text_color=COLORS["success"]).pack(side="right")

            ctk.CTkLabel(inner, text=patron.get("descripcion", ""), font=FONTS["small"], text_color=COLORS["text_muted"], wraplength=600).pack(anchor="w", pady=(5, 0))
            ctk.CTkLabel(inner, text=f"Basado en {patron.get('muestra', 0)} shorts", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(anchor="w")

    # ===========================================================================
    # HELPERS
    # ===========================================================================

    def _parse_int(self, value: str) -> int:
        """Parsea string a int."""
        try:
            return int(value.replace(",", "").replace(".", "").strip()) if value else 0
        except ValueError:
            return 0

    def _parse_float(self, value: str) -> float:
        """Parsea string a float."""
        try:
            return float(value.replace(",", ".").strip()) if value else 0.0
        except ValueError:
            return 0.0


# ===============================================================================
# FUNCIONES PARA STUD.I.A
# ===============================================================================

def crear_modulo(parent_frame, root):
    """Crea el modulo embebido en STUD.I.A."""
    return PredictorEvolutivoGUI(root, embedded=True, parent_frame=parent_frame)


def main():
    """Punto de entrada standalone."""
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title(f"Predictor Evolutivo v{VERSION} - STUD.I.A")
    root.geometry("1300x900")
    root.configure(fg_color=COLORS["bg_dark"])

    app = PredictorEvolutivoGUI(root, embedded=False)
    root.mainloop()


if __name__ == "__main__":
    main()
