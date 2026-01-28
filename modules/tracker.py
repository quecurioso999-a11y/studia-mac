#!/usr/bin/env python3
"""
CONTENT WORKFLOW TRACKER v5.1.0 - STUD.I.A ULTIMATE
- Desglose de tiempos por tarea
- Fecha de publicación editable
- Actualiza videos existentes (no duplica)
- Gastos fijos por canal

MODO VISUAL MEJORADO: Guías paso a paso para principiantes
FLUJO:
1. Configurar canales y gastos fijos
2. Usar cronómetro mientras trabajas
3. Guardar videos en calendario
4. Ver estadísticas y rentabilidad
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, simpledialog
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
import calendar as cal_module
import sys

# Importar sistema compartido
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from shared.data import shared_data
    from shared.theme import THEME
    STANDALONE = False
except ImportError:
    STANDALONE = True

DATA_FILE = Path.home() / "content_tracker_data.json"

CHANNEL_COLORS = [
    '#e74c3c', '#3498db', '#2ecc71', '#9b59b6', '#f39c12',
    '#1abc9c', '#e91e63', '#00bcd4', '#ff5722', '#673ab7',
]

VERSION = "5.1.0"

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
    
    # Acento principal
    "primary": "#6366f1",
    "primary_hover": "#818cf8",
    "primary_dim": "#312e81",
    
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
    "purple_dim": "#4c1d95",
    
    # Adicionales
    "secondary": "#8b5cf6",
    "cyan": "#00d4ff",
    "green": "#22c55e",
    "yellow": "#f59e0b",
    "orange": "#f97316",
    "red": "#ef4444",
    "accent": "#6b9080",
    "accent2": "#a4c3b2",
    "alert": "#f6e05e",
    
    # Textos - MÁXIMO CONTRASTE
    "text": "#FFFFFF",
    "text_bright": "#FFFFFF",
    "text_secondary": "#F1F5F9",
    "text_muted": "#CBD5E1",
    "text_dim": "#94A3B8",
    "text_placeholder": "#64748B",
    
    # Bordes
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
    "timer": ("Segoe UI", 36, "bold"),
}


class ContentTracker:
    def __init__(self, root=None, embedded=False, parent_frame=None):
        self.embedded = embedded
        
        if embedded and root:
            self.root = root
            self.parent_frame = parent_frame or root
        else:
            ctk.set_appearance_mode("dark")
            self.root = ctk.CTk()
            self.root.title(f"Content Workflow Tracker v{VERSION}")
            self.root.geometry("1400x900")
            self.root.configure(fg_color=COLORS["bg_dark"])
            self.parent_frame = self.root
        
        self.data = self.load_data()
        self.timer_running = False
        self.timer_start = None
        self.timer_elapsed = 0
        self.current_channel = None
        self.cal_month = datetime.now().month
        self.cal_year = datetime.now().year
        
        self.create_ui()
        self.refresh_channels()
        self.refresh_stats()
        self.check_alerts()
        self.update_timer()
        self.check_dia_30()
        
    def load_data(self):
        if DATA_FILE.exists():
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for key in ['calendar', 'personas', 'fixed_costs', 'time_logs', 'projects', 'channel_revenue', 'manual_hours']:
                        if key not in data:
                            data[key] = []
                    return data
            except:
                pass
        
        return {
            'channels': {
                'Cocina Facil (EJEMPLO)': {
                    'buffer': 5, 'freq': 2, 'hourly_rate': 15, 'fixed_costs': [],
                    'social': {
                        'YouTube': {'name': '@CocinaFacilTV', 'link': 'https://youtube.com/@CocinaFacilTV'},
                        'TikTok': {'name': '@cocinafacil', 'link': 'https://tiktok.com/@cocinafacil'},
                    },
                    'workflow': {
                        'Guion': {'programas': 'Google Docs', 'links': '', 'prompts': '', 'notas': ''},
                        'Imagenes': {'programas': 'Canva', 'links': '', 'prompts': '', 'notas': ''},
                        'Videos': {'programas': 'iPhone', 'links': '', 'prompts': '', 'notas': ''},
                        'Audio': {'programas': 'Audacity', 'links': '', 'prompts': '', 'notas': ''},
                        'Edicion': {'programas': 'CapCut', 'links': '', 'prompts': '', 'notas': ''},
                        'Publicacion': {'programas': 'TubeBuddy', 'links': '', 'prompts': '', 'notas': ''},
                    },
                    'steps': 'Guion\nImagenes\nVideos\nAudio\nEdicion\nPublicacion', 'links': ''
                }
            },
            'projects': [], 'personas': ['Yo', 'Editor'],
            'calendar': [], 'time_logs': [],
            'channel_revenue': [], 'manual_hours': [],
            'fixed_costs': [{'name': 'Ejemplo: Sora', 'amount': 20, 'period': 'mensual'}]
        }
        
    def save_data(self):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
            
    def get_channel_color(self, name):
        channels = list(self.data.get('channels', {}).keys())
        return CHANNEL_COLORS[channels.index(name) % len(CHANNEL_COLORS)] if name in channels else CHANNEL_COLORS[0]
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # MÉTODOS HELPER VISUALES (estilo thumbnails.py)
    # ═══════════════════════════════════════════════════════════════════════════════
    
    def _crear_seccion(self, parent, numero, titulo, descripcion, color=None):
        """Crea una sección/card con número de paso - ALTO CONTRASTE."""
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
    
    def _crear_boton_accion(self, parent, texto, comando, principal=True, icono=None):
        """Crea un botón de acción GRANDE y VISIBLE."""
        if principal:
            btn = ctk.CTkButton(parent, text=f"{icono}  {texto}" if icono else texto, font=FONTS["body_bold"],
                fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"], corner_radius=12, height=48, width=200, command=comando)
        else:
            btn = ctk.CTkButton(parent, text=f"{icono}  {texto}" if icono else texto, font=FONTS["body"],
                fg_color=COLORS["bg_card_alt"], hover_color=COLORS["bg_hover"], text_color="#FFFFFF",
                border_width=1, border_color=COLORS["border_light"], corner_radius=12, height=48, width=160, command=comando)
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
        ctk.CTkLabel(tip_frame, text=f"💡 {texto}", font=FONTS["body"], text_color=fg, wraplength=700).pack(padx=20, pady=14, anchor="w")
        
        return tip_frame
        
    def create_card(self, parent, title):
        """Crea un card con estilo moderno."""
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=12, border_width=1, border_color=COLORS["border"])
        card.pack(fill='both', expand=True, padx=5, pady=5)
        if title:
            ctk.CTkLabel(card, text=title, font=FONTS["small"], text_color=COLORS["cyan"], fg_color=COLORS["bg_medium"], corner_radius=6).pack(fill='x', padx=2, pady=2)
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill='both', expand=True, padx=10, pady=10)
        return content
        
    def create_ui(self):
        container = self.parent_frame if self.embedded else self.root
        
        # HEADER CON TÍTULO Y FLUJO VISUAL
        header = ctk.CTkFrame(container, fg_color="transparent", height=70)
        header.pack(fill="x", padx=30, pady=(20, 10))
        header.pack_propagate(False)
        
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", fill="y")
        
        ctk.CTkLabel(title_frame, text="Content Workflow Tracker", font=FONTS["title"], text_color=COLORS["text"]).pack(side="left", anchor="w")
        
        version_badge = ctk.CTkFrame(title_frame, fg_color=COLORS["primary_dim"], corner_radius=6)
        version_badge.pack(side="left", padx=(15, 0), pady=8)
        ctk.CTkLabel(version_badge, text=f"v{VERSION}", font=FONTS["tiny"], text_color=COLORS["primary"]).pack(padx=10, pady=4)
        
        # Indicador de flujo
        flow_frame = ctk.CTkFrame(header, fg_color=COLORS["bg_card"], corner_radius=12)
        flow_frame.pack(side="right", pady=10)
        flow_inner = ctk.CTkFrame(flow_frame, fg_color="transparent")
        flow_inner.pack(padx=20, pady=12)
        
        steps = [("1", "Configurar", COLORS["info"]), ("2", "Trabajar", COLORS["success"]), 
                 ("3", "Guardar", COLORS["warning"]), ("4", "Analizar", COLORS["purple"])]
        
        for i, (num, label, color) in enumerate(steps):
            step_frame = ctk.CTkFrame(flow_inner, fg_color="transparent")
            step_frame.pack(side="left", padx=(0, 15) if i < 3 else 0)
            
            circle = ctk.CTkFrame(step_frame, width=32, height=32, corner_radius=16, fg_color=color)
            circle.pack(side="left", padx=(0, 8))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=num, font=FONTS["body_bold"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
            
            ctk.CTkLabel(step_frame, text=label, font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
            
            if i < 3:
                ctk.CTkLabel(flow_inner, text="→", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=8)
        
        # Alert frame
        self.alert_frame = ctk.CTkFrame(container, fg_color=COLORS["alert"], corner_radius=8)
        self.alert_label = ctk.CTkLabel(self.alert_frame, text="", font=FONTS["small"], text_color="#744210")
        self.alert_label.pack(pady=8)
        
        # Notebook/Tabview
        self.notebook = ctk.CTkTabview(container, fg_color=COLORS["bg_dark"], 
            segmented_button_fg_color=COLORS["bg_medium"], segmented_button_selected_color=COLORS["primary"],
            segmented_button_selected_hover_color=COLORS["primary_hover"], segmented_button_unselected_color=COLORS["bg_light"],
            segmented_button_unselected_hover_color=COLORS["bg_hover"], corner_radius=12, border_width=1, border_color=COLORS["border"])
        self.notebook.pack(fill='both', expand=True, padx=10, pady=5)
        
        # TABS
        self.tab_start = self.notebook.add("  🚀 EMPEZAR  ")
        self.tab_work = self.notebook.add("  ⏱ TRABAJO  ")
        self.tab_channels = self.notebook.add("  📺 CANALES  ")
        self.tab_fixed = self.notebook.add("  💰 GASTOS FIJOS  ")
        self.tab_calendar = self.notebook.add("  📅 CALENDARIO  ")
        self.tab_stats = self.notebook.add("  📊 ESTADISTICAS  ")
        
        for tab in [self.tab_start, self.tab_work, self.tab_channels, self.tab_fixed, self.tab_calendar, self.tab_stats]:
            tab.configure(fg_color=COLORS["bg_dark"])
        
        self.create_start_tab()
        self.create_work_tab()
        self.create_channels_tab()
        self.create_fixed_costs_tab()
        self.create_calendar_tab()
        self.create_stats_tab()
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # TAB: EMPEZAR - Guía visual para principiantes
    # ═══════════════════════════════════════════════════════════════════════════════
    
    def create_start_tab(self):
        """Tab de inicio con guía clara y ALTO CONTRASTE."""
        tab = self.tab_start
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título principal
        ctk.CTkLabel(scroll, text="🚀 ¿Primera vez? Sigue estos pasos", font=("Segoe UI", 28, "bold"), text_color="#FFFFFF").pack(anchor="w", pady=(10, 8))
        ctk.CTkLabel(scroll, text="Esta herramienta te ayuda a trackear el tiempo, costes y rentabilidad de tus videos de contenido.", 
            font=FONTS["body"], text_color=COLORS["text_secondary"], wraplength=900).pack(anchor="w", pady=(0, 24))
        
        # CARD 0: ¿Para qué sirve?
        card0 = self._crear_seccion(scroll, None, "❓ ¿Para qué sirve este módulo?", "Responde a la pregunta: ¿Cuánto me cuesta hacer un video y cuánto gano?", COLORS["purple"])
        card0.pack(fill="x", pady=(0, 16))
        content0 = ctk.CTkFrame(card0, fg_color="transparent")
        content0.pack(fill="x", padx=24, pady=(0, 24))
        
        beneficios = [
            ("⏱️", "Trackea cuánto TIEMPO dedicas a cada video", COLORS["info_light"]),
            ("💰", "Calcula el COSTE real de cada video (tiempo + gastos)", COLORS["success_light"]),
            ("📈", "Registra los INGRESOS de cada video o canal", COLORS["warning_light"]),
            ("📊", "Ve tu RENTABILIDAD real: ¿Estás ganando o perdiendo?", COLORS["purple"]),
            ("🎯", "Identifica qué TAREAS te llevan más tiempo", COLORS["error_light"]),
        ]
        
        for icono, texto, color in beneficios:
            row = ctk.CTkFrame(content0, fg_color="transparent")
            row.pack(fill="x", pady=6)
            ctk.CTkLabel(row, text=icono, font=FONTS["heading"], width=40).pack(side="left")
            ctk.CTkLabel(row, text=texto, font=FONTS["body"], text_color=color).pack(side="left")
        
        # CARD 1: Configurar canales
        card1 = self._crear_seccion(scroll, "1", "Configura tus canales", "Primero necesitas crear los canales donde publicas contenido", COLORS["info"])
        card1.pack(fill="x", pady=(0, 16))
        content1 = ctk.CTkFrame(card1, fg_color="transparent")
        content1.pack(fill="x", padx=24, pady=(0, 24))
        
        ejemplo1 = ctk.CTkFrame(content1, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["info"])
        ejemplo1.pack(fill="x", pady=(0, 16))
        ej1_inner = ctk.CTkFrame(ejemplo1, fg_color="transparent")
        ej1_inner.pack(fill="x", padx=24, pady=20)
        
        ctk.CTkLabel(ej1_inner, text="📝 EJEMPLO PRÁCTICO", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(anchor="w")
        ctk.CTkLabel(ej1_inner, text="Tienes un canal de YouTube de cocina y otro de TikTok de fitness", font=FONTS["heading"], text_color="#FFFFFF").pack(anchor="w", pady=(10, 16))
        
        pasos_1 = [("1.", "Ve a la pestaña '📺 CANALES'", COLORS["info_light"]),
                   ("2.", "Haz clic en '+ Nuevo' para crear un canal", COLORS["info_light"]),
                   ("3.", "Configura: nombre, frecuencia de publicación, tarifa por hora", COLORS["info_light"]),
                   ("4.", "Define tu workflow: qué pasos sigues para cada video", COLORS["success_light"])]
        
        for num, texto, color in pasos_1:
            row = ctk.CTkFrame(ej1_inner, fg_color="transparent")
            row.pack(fill="x", pady=4)
            ctk.CTkLabel(row, text=num, font=FONTS["body_bold"], text_color=color, width=35).pack(side="left")
            ctk.CTkLabel(row, text=texto, font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(side="left")
        
        self._crear_tip(content1, "La tarifa por hora es lo que te 'cobras' a ti mismo. Ejemplo: Si tu hora vale 15€, un video de 2h te cuesta 30€ solo en tiempo.", "info").pack(fill="x")
        
        # CARD 2: Gastos fijos
        card2 = self._crear_seccion(scroll, "2", "Añade tus gastos fijos mensuales", "Las suscripciones y herramientas que pagas cada mes", COLORS["success"])
        card2.pack(fill="x", pady=(0, 16))
        content2 = ctk.CTkFrame(card2, fg_color="transparent")
        content2.pack(fill="x", padx=24, pady=(0, 24))
        
        ctk.CTkLabel(content2, text="Ejemplos de gastos fijos para creadores:", font=FONTS["body"], text_color="#FFFFFF").pack(anchor="w", pady=(0, 12))
        
        gastos_ejemplo = ctk.CTkFrame(content2, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        gastos_ejemplo.pack(fill="x", pady=(0, 16))
        
        gastos = [("🎬 Sora / Runway", "20€/mes", "Generación de video con IA"),
                  ("🎨 Midjourney", "10€/mes", "Generación de imágenes"),
                  ("🎵 Epidemic Sound", "15€/mes", "Música sin copyright"),
                  ("✂️ Adobe Premiere", "25€/mes", "Edición de video")]
        
        for nombre, precio, uso in gastos:
            row = ctk.CTkFrame(gastos_ejemplo, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=6)
            ctk.CTkLabel(row, text=nombre, font=FONTS["body"], text_color=COLORS["text"], width=180, anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=precio, font=FONTS["body_bold"], text_color=COLORS["success_light"], width=80).pack(side="left")
            ctk.CTkLabel(row, text=uso, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="left", padx=10)
        
        self._crear_tip(content2, "Los gastos fijos se dividen entre todos tus videos del mes. Si pagas 60€/mes y haces 10 videos, cada video tiene 6€ de coste fijo.", "success").pack(fill="x")
        
        # CARD 3: Usar el cronómetro
        card3 = self._crear_seccion(scroll, "3", "Usa el cronómetro mientras trabajas", "Trackea el tiempo real que dedicas a cada tarea", COLORS["warning"])
        card3.pack(fill="x", pady=(0, 16))
        content3 = ctk.CTkFrame(card3, fg_color="transparent")
        content3.pack(fill="x", padx=24, pady=(0, 24))
        
        instrucciones = [("1.", "Ve a la pestaña '⏱ TRABAJO'", COLORS["warning_light"]),
                        ("2.", "Selecciona el CANAL para el que estás trabajando", COLORS["warning_light"]),
                        ("3.", "Escribe el NOMBRE del video (ej: '10 recetas rápidas')", COLORS["warning_light"]),
                        ("4.", "Selecciona la TAREA que vas a hacer (Guion, Edición, etc.)", COLORS["warning_light"]),
                        ("5.", "Pulsa '▶ Iniciar' cuando empieces a trabajar", COLORS["success_light"]),
                        ("6.", "Pulsa '⏸ Pausar' cuando termines o hagas una pausa", COLORS["success_light"])]
        
        for num, texto, color in instrucciones:
            row = ctk.CTkFrame(content3, fg_color="transparent")
            row.pack(fill="x", pady=5)
            ctk.CTkLabel(row, text=num, font=FONTS["body_bold"], text_color=color, width=35).pack(side="left")
            ctk.CTkLabel(row, text=texto, font=FONTS["body"], text_color="#FFFFFF").pack(side="left")
        
        bueno = ctk.CTkFrame(content3, fg_color=COLORS["success_dim"], corner_radius=12, border_width=2, border_color=COLORS["success"])
        bueno.pack(fill="x", pady=(12, 6))
        ctk.CTkLabel(bueno, text="✅  BUENO: Trackear cada sesión de trabajo por separado", font=FONTS["body_bold"], text_color=COLORS["success_light"]).pack(padx=20, pady=16, anchor="w")
        
        malo = ctk.CTkFrame(content3, fg_color=COLORS["warning_dim"], corner_radius=12, border_width=2, border_color=COLORS["warning"])
        malo.pack(fill="x", pady=6)
        ctk.CTkLabel(malo, text="⚠️  TAMBIÉN OK: Añadir tiempo manual si olvidaste el cronómetro", font=FONTS["body_bold"], text_color=COLORS["warning_light"]).pack(padx=20, pady=16, anchor="w")
        
        # CARD 4: Guardar en calendario
        card4 = self._crear_seccion(scroll, "4", "Guarda el video en el calendario", "Cuando termines un video, guárdalo para trackear su rentabilidad", COLORS["purple"])
        card4.pack(fill="x", pady=(0, 16))
        content4 = ctk.CTkFrame(card4, fg_color="transparent")
        content4.pack(fill="x", padx=24, pady=(0, 24))
        
        pasos_4 = [("1.", "En la pestaña '⏱ TRABAJO', sección 'GUARDAR VIDEO'", COLORS["purple"]),
                   ("2.", "Revisa que el tiempo total y coste sean correctos", COLORS["purple"]),
                   ("3.", "Añade costes externos si los hay (freelancer, IA...)", COLORS["purple"]),
                   ("4.", "Pon la fecha de publicación", COLORS["purple"]),
                   ("5.", "Pulsa '💾 Guardar/Actualizar Video'", COLORS["success_light"])]
        
        for num, texto, color in pasos_4:
            row = ctk.CTkFrame(content4, fg_color="transparent")
            row.pack(fill="x", pady=4)
            ctk.CTkLabel(row, text=num, font=FONTS["body_bold"], text_color=color, width=35).pack(side="left")
            ctk.CTkLabel(row, text=texto, font=FONTS["body"], text_color="#FFFFFF").pack(side="left")
        
        self._crear_tip(content4, "Si el video ya existe con ese nombre y canal, se ACTUALIZA en lugar de duplicarse.", "info").pack(fill="x")
        
        # CARD 5: Actualizar ingresos
        card5 = self._crear_seccion(scroll, "5", "Actualiza los ingresos (MUY IMPORTANTE)", "Sin esto, no podrás ver tu rentabilidad real", COLORS["error"])
        card5.pack(fill="x", pady=(0, 16))
        content5 = ctk.CTkFrame(card5, fg_color="transparent")
        content5.pack(fill="x", padx=24, pady=(0, 24))
        
        ctk.CTkLabel(content5, text="Tienes 2 formas de registrar ingresos:", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w", pady=(0, 16))
        
        opcion_a = ctk.CTkFrame(content5, fg_color=COLORS["info_dim"], corner_radius=12, border_width=1, border_color=COLORS["info"])
        opcion_a.pack(fill="x", pady=8)
        opcion_a_inner = ctk.CTkFrame(opcion_a, fg_color="transparent")
        opcion_a_inner.pack(fill="x", padx=20, pady=16)
        ctk.CTkLabel(opcion_a_inner, text="📺 OPCIÓN A: Por canal (recomendado)", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(anchor="w")
        ctk.CTkLabel(opcion_a_inner, text="En '📊 ESTADÍSTICAS' → 'Ingresos por Canal' introduces el total que YouTube/TikTok te pagó ese mes.", 
            font=FONTS["small"], text_color=COLORS["text_secondary"], wraplength=700, justify="left").pack(anchor="w", pady=(8, 0))
        
        opcion_b = ctk.CTkFrame(content5, fg_color=COLORS["purple_dim"], corner_radius=12, border_width=1, border_color=COLORS["purple"])
        opcion_b.pack(fill="x", pady=8)
        opcion_b_inner = ctk.CTkFrame(opcion_b, fg_color="transparent")
        opcion_b_inner.pack(fill="x", padx=20, pady=16)
        ctk.CTkLabel(opcion_b_inner, text="🎬 OPCIÓN B: Por video individual", font=FONTS["body_bold"], text_color=COLORS["purple"]).pack(anchor="w")
        ctk.CTkLabel(opcion_b_inner, text="Haz clic en un video del calendario y edita el campo 'Ingresos'. Útil para sponsors o afiliados.", 
            font=FONTS["small"], text_color=COLORS["text_secondary"], wraplength=700, justify="left").pack(anchor="w", pady=(8, 0))
        
        self._crear_tip(content5, "El sistema te recordará el día 30 de cada mes que revises tu rentabilidad.", "warning").pack(fill="x")
        
        # RESUMEN FINAL
        resumen = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=16, border_width=2, border_color=COLORS["success"])
        resumen.pack(fill="x", pady=(16, 24))
        resumen_inner = ctk.CTkFrame(resumen, fg_color="transparent")
        resumen_inner.pack(fill="x", padx=24, pady=24)
        
        ctk.CTkLabel(resumen_inner, text="✅ RESUMEN: Tu flujo de trabajo será...", font=FONTS["subtitle"], text_color=COLORS["success_light"]).pack(anchor="w", pady=(0, 16))
        
        for linea in ["1. Creas un canal → 2. Inicias cronómetro → 3. Trabajas en el video",
                      "4. Guardas el video → 5. Lo publicas → 6. Registras ingresos",
                      "7. Ves tu rentabilidad en ESTADÍSTICAS → 8. Mejoras tu proceso"]:
            ctk.CTkLabel(resumen_inner, text=linea, font=FONTS["body"], text_color="#FFFFFF").pack(anchor="w", pady=4)
        
        ctk.CTkLabel(resumen_inner, text="¡Ahora ve a '📺 CANALES' para empezar!", font=FONTS["body_bold"], text_color=COLORS["warning_light"]).pack(anchor="w", pady=(16, 0))
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # TAB: TRABAJO - Cronómetro y tracking
    # ═══════════════════════════════════════════════════════════════════════════════
    
    def create_work_tab(self):
        """Tab de trabajo con cronómetro - ALTO CONTRASTE."""
        tab = self.tab_work
        
        # Título de la pestaña
        header = ctk.CTkFrame(tab, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(15, 10))
        ctk.CTkLabel(header, text="⏱ Sesión de Trabajo", font=FONTS["subtitle"], text_color="#FFFFFF").pack(side="left")
        ctk.CTkLabel(header, text="Trackea el tiempo que dedicas a cada tarea de tu video", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=(20, 0))
        
        main = ctk.CTkFrame(tab, fg_color="transparent")
        main.pack(fill='both', expand=True, padx=10, pady=5)
        
        left = ctk.CTkFrame(main, fg_color="transparent")
        left.pack(side='left', fill='both', expand=True, padx=5)
        
        right = ctk.CTkFrame(main, fg_color="transparent", width=380)
        right.pack(side='right', fill='both', padx=5)
        right.pack_propagate(False)
        
        # ══════════════════════════════════════════════════════════════
        # CRONÓMETRO - Card 1
        # ══════════════════════════════════════════════════════════════
        timer_card = self._crear_seccion(left, "1", "Cronómetro", "Selecciona canal, video y tarea. Luego inicia el cronómetro.", COLORS["info"])
        timer_card.pack(fill='x', pady=(0, 10))
        timer_content = ctk.CTkFrame(timer_card, fg_color="transparent")
        timer_content.pack(fill='x', padx=24, pady=(0, 20))
        
        # Fila 1: Canal y Video
        row1 = ctk.CTkFrame(timer_content, fg_color="transparent")
        row1.pack(fill='x', pady=(0, 12))
        
        ctk.CTkLabel(row1, text="📺 Canal:", font=FONTS["body_bold"], width=80, anchor='e').pack(side='left')
        self.channel_combo = ctk.CTkComboBox(row1, values=list(self.data.get('channels', {}).keys()), 
            font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], width=200, height=38, corner_radius=8)
        self.channel_combo.pack(side='left', padx=(12, 20))
        self.channel_combo.bind("<<ComboboxSelected>>", self.on_channel_select)
        
        ctk.CTkLabel(row1, text="🎬 Video:", font=FONTS["body_bold"], width=80, anchor='e').pack(side='left')
        self.video_entry = ctk.CTkEntry(row1, font=FONTS["body"], fg_color=COLORS["bg_input"],
            border_color=COLORS["border_light"], placeholder_text="Nombre del video...", width=280, height=38, corner_radius=8)
        self.video_entry.pack(side='left', padx=12)
        
        # Fila 2: Tarea y Persona
        row2 = ctk.CTkFrame(timer_content, fg_color="transparent")
        row2.pack(fill='x', pady=(0, 16))
        
        ctk.CTkLabel(row2, text="📋 Tarea:", font=FONTS["body_bold"], width=80, anchor='e').pack(side='left')
        self.task_combo = ctk.CTkComboBox(row2, values=['Guion', 'Investigacion', 'Grabacion', 'Edicion', 'Thumbnail', 'Publicacion', 'Otro'],
            font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], width=200, height=38, corner_radius=8)
        self.task_combo.pack(side='left', padx=(12, 20))
        
        ctk.CTkLabel(row2, text="👤 Persona:", font=FONTS["body_bold"], width=80, anchor='e').pack(side='left')
        self.persona_combo = ctk.CTkComboBox(row2, values=self.data.get('personas', ['Yo']),
            font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], width=160, height=38, corner_radius=8)
        self.persona_combo.pack(side='left', padx=12)
        
        # Timer display
        timer_display = ctk.CTkFrame(timer_content, fg_color=COLORS["bg_card_alt"], corner_radius=16, border_width=2, border_color=COLORS["info"])
        timer_display.pack(fill='x', pady=10)
        
        self.timer_label = ctk.CTkLabel(timer_display, text="00:00:00", font=("Segoe UI", 48, "bold"), text_color=COLORS["info_light"])
        self.timer_label.pack(pady=20)
        
        # Botones del timer
        btn_frame = ctk.CTkFrame(timer_content, fg_color="transparent")
        btn_frame.pack(fill='x', pady=(0, 10))
        
        self.start_btn = ctk.CTkButton(btn_frame, text="▶ Iniciar", font=FONTS["body_bold"], width=140, height=48, corner_radius=12,
            fg_color=COLORS["success"], hover_color=COLORS["success_light"], command=self.toggle_timer)
        self.start_btn.pack(side='left', padx=(0, 12))
        
        ctk.CTkButton(btn_frame, text="↩ Reiniciar", font=FONTS["body"], width=120, height=48, corner_radius=12,
            fg_color=COLORS["bg_card_alt"], hover_color=COLORS["bg_hover"], border_width=1, border_color=COLORS["border_light"],
            command=self.reset_timer).pack(side='left', padx=(0, 12))
        
        ctk.CTkButton(btn_frame, text="💾 Guardar tiempo", font=FONTS["body"], width=140, height=48, corner_radius=12,
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            command=self.save_time_log).pack(side='left')
        
        # ══════════════════════════════════════════════════════════════
        # DESGLOSE POR TAREA - Card 2
        # ══════════════════════════════════════════════════════════════
        breakdown_card = self._crear_seccion(left, "2", "Desglose del video actual", "Tiempo registrado por cada tarea", COLORS["success"])
        breakdown_card.pack(fill='x', pady=(0, 10))
        breakdown_content = ctk.CTkFrame(breakdown_card, fg_color="transparent")
        breakdown_content.pack(fill='x', padx=24, pady=(0, 20))
        
        self.breakdown_frame = ctk.CTkScrollableFrame(breakdown_content, fg_color=COLORS["bg_card_alt"], corner_radius=10, height=120)
        self.breakdown_frame.pack(fill='x')
        
        # ══════════════════════════════════════════════════════════════
        # TIEMPO MANUAL - Card con warning
        # ══════════════════════════════════════════════════════════════
        manual_card = ctk.CTkFrame(left, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["warning"])
        manual_card.pack(fill='x', pady=(0, 10))
        
        manual_header = ctk.CTkFrame(manual_card, fg_color="transparent")
        manual_header.pack(fill='x', padx=24, pady=(16, 12))
        ctk.CTkLabel(manual_header, text="⏰ Añadir tiempo manual", font=FONTS["heading"], text_color=COLORS["warning_light"]).pack(side='left')
        ctk.CTkLabel(manual_header, text="(si olvidaste el cronómetro)", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side='left', padx=(12, 0))
        
        manual_content = ctk.CTkFrame(manual_card, fg_color="transparent")
        manual_content.pack(fill='x', padx=24, pady=(0, 16))
        
        manual_row = ctk.CTkFrame(manual_content, fg_color="transparent")
        manual_row.pack(fill='x')
        
        ctk.CTkLabel(manual_row, text="Horas:", font=FONTS["body"]).pack(side='left')
        self.manual_hours = ctk.CTkEntry(manual_row, width=60, height=36, font=FONTS["body"], 
            fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], placeholder_text="0", corner_radius=8)
        self.manual_hours.pack(side='left', padx=(8, 16))
        
        ctk.CTkLabel(manual_row, text="Min:", font=FONTS["body"]).pack(side='left')
        self.manual_mins = ctk.CTkEntry(manual_row, width=60, height=36, font=FONTS["body"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], placeholder_text="0", corner_radius=8)
        self.manual_mins.pack(side='left', padx=(8, 16))
        
        ctk.CTkLabel(manual_row, text="Tarea:", font=FONTS["body"]).pack(side='left')
        self.manual_task = ctk.CTkComboBox(manual_row, values=['Guion', 'Investigacion', 'Grabacion', 'Edicion', 'Thumbnail', 'Publicacion', 'Otro'],
            font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], width=130, height=36, corner_radius=8)
        self.manual_task.pack(side='left', padx=(8, 16))
        
        ctk.CTkButton(manual_row, text="+ Añadir", font=FONTS["body"], width=100, height=36, corner_radius=8,
            fg_color=COLORS["warning"], hover_color=COLORS["warning_light"], text_color="#000000",
            command=self.add_manual_time).pack(side='left')
        
        # ══════════════════════════════════════════════════════════════
        # GUARDAR VIDEO - Card 3 (derecha)
        # ══════════════════════════════════════════════════════════════
        save_card = self._crear_seccion(right, "3", "Guardar Video", "Cuando termines, guarda el video en el calendario", COLORS["purple"])
        save_card.pack(fill='x', pady=(0, 10))
        save_content = ctk.CTkFrame(save_card, fg_color="transparent")
        save_content.pack(fill='x', padx=24, pady=(0, 20))
        
        # Resumen de tiempo y coste
        summary_frame = ctk.CTkFrame(save_content, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        summary_frame.pack(fill='x', pady=(0, 16))
        summary_inner = ctk.CTkFrame(summary_frame, fg_color="transparent")
        summary_inner.pack(fill='x', padx=16, pady=14)
        
        time_row = ctk.CTkFrame(summary_inner, fg_color="transparent")
        time_row.pack(fill='x', pady=4)
        ctk.CTkLabel(time_row, text="⏱ Tiempo total:", font=FONTS["body"]).pack(side='left')
        self.total_time_label = ctk.CTkLabel(time_row, text="0h 0m", font=FONTS["body_bold"], text_color=COLORS["info_light"])
        self.total_time_label.pack(side='right')
        
        cost_row = ctk.CTkFrame(summary_inner, fg_color="transparent")
        cost_row.pack(fill='x', pady=4)
        ctk.CTkLabel(cost_row, text="💰 Coste tiempo:", font=FONTS["body"]).pack(side='left')
        self.time_cost_label = ctk.CTkLabel(cost_row, text="0€", font=FONTS["body_bold"], text_color=COLORS["warning_light"])
        self.time_cost_label.pack(side='right')
        
        # Costes externos
        ext_frame = ctk.CTkFrame(save_content, fg_color="transparent")
        ext_frame.pack(fill='x', pady=(0, 12))
        ctk.CTkLabel(ext_frame, text="💸 Costes externos:", font=FONTS["body"]).pack(side='left')
        self.ext_cost_entry = ctk.CTkEntry(ext_frame, width=80, height=36, font=FONTS["body"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], placeholder_text="0", corner_radius=8)
        self.ext_cost_entry.pack(side='left', padx=(12, 8))
        ctk.CTkLabel(ext_frame, text="€", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side='left')
        
        # Fecha publicación
        date_frame = ctk.CTkFrame(save_content, fg_color="transparent")
        date_frame.pack(fill='x', pady=(0, 16))
        ctk.CTkLabel(date_frame, text="📅 Fecha publicación:", font=FONTS["body"]).pack(side='left')
        self.pub_date_entry = ctk.CTkEntry(date_frame, width=120, height=36, font=FONTS["body"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], corner_radius=8)
        self.pub_date_entry.pack(side='left', padx=(12, 0))
        self.pub_date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        # Coste total
        total_frame = ctk.CTkFrame(save_content, fg_color=COLORS["purple_dim"], corner_radius=12, border_width=1, border_color=COLORS["purple"])
        total_frame.pack(fill='x', pady=(0, 16))
        total_inner = ctk.CTkFrame(total_frame, fg_color="transparent")
        total_inner.pack(fill='x', padx=16, pady=12)
        ctk.CTkLabel(total_inner, text="📊 COSTE TOTAL:", font=FONTS["body_bold"]).pack(side='left')
        self.total_cost_label = ctk.CTkLabel(total_inner, text="0€", font=FONTS["subtitle"], text_color=COLORS["purple"])
        self.total_cost_label.pack(side='right')
        
        # Botón guardar
        ctk.CTkButton(save_content, text="💾 Guardar/Actualizar Video", font=FONTS["body_bold"], width=280, height=50, corner_radius=12,
            fg_color=COLORS["success"], hover_color=COLORS["success_light"],
            command=self.save_project).pack(pady=(0, 10))
        
        self._crear_tip(save_content, "Si el video ya existe, se actualiza en vez de duplicarse", "info").pack(fill='x')
    
    def on_channel_select(self, event=None):
        """Cuando se selecciona un canal, actualiza las tareas disponibles."""
        channel = self.channel_combo.get()
        if channel and channel in self.data.get('channels', {}):
            ch_data = self.data['channels'][channel]
            workflow = ch_data.get('workflow', {})
            if workflow:
                self.task_combo.configure(values=list(workflow.keys()) + ['Otro'])
        self.update_breakdown()
    
    def toggle_timer(self):
        """Inicia o pausa el cronómetro."""
        if not self.timer_running:
            if not self.channel_combo.get():
                messagebox.showwarning("Aviso", "Selecciona un canal primero")
                return
            if not self.video_entry.get().strip():
                messagebox.showwarning("Aviso", "Escribe el nombre del video")
                return
            self.timer_running = True
            self.timer_start = time.time()
            self.start_btn.configure(text="⏸ Pausar", fg_color=COLORS["warning"], hover_color=COLORS["warning_light"])
            self.timer_label.configure(text_color=COLORS["success"])
        else:
            self.timer_running = False
            if self.timer_start:
                self.timer_elapsed += time.time() - self.timer_start
            self.timer_start = None
            self.start_btn.configure(text="▶ Continuar", fg_color=COLORS["success"], hover_color=COLORS["success_light"])
            self.timer_label.configure(text_color=COLORS["info_light"])
    
    def reset_timer(self):
        """Reinicia el cronómetro."""
        self.timer_running = False
        self.timer_start = None
        self.timer_elapsed = 0
        self.timer_label.configure(text="00:00:00", text_color=COLORS["info_light"])
        self.start_btn.configure(text="▶ Iniciar", fg_color=COLORS["success"], hover_color=COLORS["success_light"])
    
    def update_timer(self):
        """Actualiza el display del cronómetro."""
        if self.timer_running and self.timer_start:
            total = self.timer_elapsed + (time.time() - self.timer_start)
        else:
            total = self.timer_elapsed
        
        h = int(total // 3600)
        m = int((total % 3600) // 60)
        s = int(total % 60)

        # Verificar que el widget existe antes de actualizar
        try:
            if self.timer_label.winfo_exists():
                self.timer_label.configure(text=f"{h:02d}:{m:02d}:{s:02d}")
            else:
                return  # Widget destruido, detener actualizaciones
        except Exception:
            return  # Error al acceder al widget, detener actualizaciones

        # Verificar que root existe antes de programar siguiente actualización
        try:
            if self.root.winfo_exists():
                self.root.after(500, self.update_timer)
        except Exception:
            pass  # Root destruido, no programar más actualizaciones
    
    def save_time_log(self):
        """Guarda el tiempo actual en el log."""
        channel = self.channel_combo.get()
        video = self.video_entry.get().strip()
        task = self.task_combo.get()
        persona = self.persona_combo.get()
        
        if not channel or not video:
            messagebox.showwarning("Aviso", "Selecciona canal y video")
            return
        
        if self.timer_running and self.timer_start:
            total = self.timer_elapsed + (time.time() - self.timer_start)
        else:
            total = self.timer_elapsed
        
        if total < 60:
            messagebox.showwarning("Aviso", "El tiempo es menor a 1 minuto")
            return
        
        log = {
            'channel': channel, 'video': video, 'task': task, 'persona': persona,
            'seconds': int(total), 'date': datetime.now().isoformat()
        }
        self.data['time_logs'].append(log)
        self.save_data()
        
        self.reset_timer()
        self.update_breakdown()
        messagebox.showinfo("OK", f"✓ {int(total//60)} minutos guardados en '{task}'")
    
    def add_manual_time(self):
        """Añade tiempo manual."""
        channel = self.channel_combo.get()
        video = self.video_entry.get().strip()
        
        if not channel or not video:
            messagebox.showwarning("Aviso", "Selecciona canal y escribe nombre del video")
            return
        
        try:
            hours = int(self.manual_hours.get() or 0)
            mins = int(self.manual_mins.get() or 0)
        except:
            messagebox.showwarning("Aviso", "Valores inválidos")
            return
        
        total_secs = hours * 3600 + mins * 60
        if total_secs < 60:
            messagebox.showwarning("Aviso", "El tiempo debe ser al menos 1 minuto")
            return
        
        log = {
            'channel': channel, 'video': video, 'task': self.manual_task.get(),
            'persona': self.persona_combo.get(), 'seconds': total_secs,
            'date': datetime.now().isoformat(), 'manual': True
        }
        self.data['time_logs'].append(log)
        self.save_data()
        
        self.manual_hours.delete(0, tk.END)
        self.manual_mins.delete(0, tk.END)
        self.update_breakdown()
        messagebox.showinfo("OK", f"✓ {hours}h {mins}m añadidos manualmente")
    
    def update_breakdown(self):
        """Actualiza el desglose de tiempo por tarea."""
        for w in self.breakdown_frame.winfo_children():
            w.destroy()
        
        channel = self.channel_combo.get()
        video = self.video_entry.get().strip()
        
        if not channel or not video:
            ctk.CTkLabel(self.breakdown_frame, text="Selecciona canal y video para ver el desglose", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(pady=20)
            self.total_time_label.configure(text="0h 0m")
            self.time_cost_label.configure(text="0€")
            self.total_cost_label.configure(text="0€")
            return
        
        logs = [l for l in self.data.get('time_logs', []) if l.get('channel') == channel and l.get('video') == video]
        
        if not logs:
            ctk.CTkLabel(self.breakdown_frame, text="Sin tiempo registrado para este video", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(pady=20)
            self.total_time_label.configure(text="0h 0m")
            self.time_cost_label.configure(text="0€")
            self.total_cost_label.configure(text="0€")
            return
        
        by_task = {}
        total_secs = 0
        for l in logs:
            task = l.get('task', 'Otro')
            secs = l.get('seconds', 0)
            by_task[task] = by_task.get(task, 0) + secs
            total_secs += secs
        
        for task, secs in sorted(by_task.items(), key=lambda x: -x[1]):
            row = ctk.CTkFrame(self.breakdown_frame, fg_color="transparent")
            row.pack(fill='x', padx=10, pady=4)
            ctk.CTkLabel(row, text=task, font=FONTS["body"]).pack(side='left')
            ctk.CTkLabel(row, text=f"{secs//3600}h {(secs%3600)//60}m", font=FONTS["body_bold"], text_color=COLORS["cyan"]).pack(side='right')
        
        hours = total_secs / 3600
        rate = self.data.get('channels', {}).get(channel, {}).get('hourly_rate', 15)
        time_cost = hours * rate
        
        self.total_time_label.configure(text=f"{int(hours)}h {int((total_secs%3600)//60)}m")
        self.time_cost_label.configure(text=f"{time_cost:.0f}€")
        
        try:
            ext_cost = float(self.ext_cost_entry.get() or 0)
        except:
            ext_cost = 0
        
        self.total_cost_label.configure(text=f"{time_cost + ext_cost:.0f}€")
    
    def save_project(self):
        """Guarda el video en el calendario."""
        channel = self.channel_combo.get()
        video = self.video_entry.get().strip()
        pub_date = self.pub_date_entry.get().strip()
        
        if not channel or not video:
            messagebox.showwarning("Aviso", "Selecciona canal y escribe nombre del video")
            return
        
        if not pub_date:
            pub_date = datetime.now().strftime('%Y-%m-%d')
        
        logs = [l for l in self.data.get('time_logs', []) if l.get('channel') == channel and l.get('video') == video]
        total_secs = sum(l.get('seconds', 0) for l in logs)
        
        rate = self.data.get('channels', {}).get(channel, {}).get('hourly_rate', 15)
        time_cost = (total_secs / 3600) * rate
        
        try:
            ext_cost = float(self.ext_cost_entry.get() or 0)
        except:
            ext_cost = 0
        
        total_cost = time_cost + ext_cost
        
        # Buscar si ya existe
        existing_idx = None
        for i, v in enumerate(self.data.get('calendar', [])):
            if v.get('channel') == channel and v.get('title') == video:
                existing_idx = i
                break
        
        event = {
            'title': video, 'channel': channel, 'date': pub_date,
            'time_seconds': total_secs, 'cost': str(round(total_cost, 2)),
            'external_cost': str(ext_cost), 'revenue': '0',
            'tasks': {l.get('task', 'Otro'): l.get('seconds', 0) for l in logs}
        }
        
        if existing_idx is not None:
            old_revenue = self.data['calendar'][existing_idx].get('revenue', '0')
            event['revenue'] = old_revenue
            self.data['calendar'][existing_idx] = event
            msg = f"✓ Video '{video}' ACTUALIZADO"
        else:
            self.data['calendar'].append(event)
            msg = f"✓ Video '{video}' guardado en calendario"
        
        self.save_data()
        self.refresh_calendar()
        self.refresh_stats()
        
        if messagebox.askyesno("Guardado", f"{msg}\n\n¿Limpiar para nuevo video?"):
            self.video_entry.delete(0, tk.END)
            self.ext_cost_entry.delete(0, tk.END)
            self.data['time_logs'] = [l for l in self.data['time_logs'] if not (l.get('channel') == channel and l.get('video') == video)]
            self.save_data()
            self.update_breakdown()
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # TAB: CANALES
    # ═══════════════════════════════════════════════════════════════════════════════
    
    def create_channels_tab(self):
        """Tab de gestión de canales - ALTO CONTRASTE."""
        tab = self.tab_channels
        
        # Header
        header = ctk.CTkFrame(tab, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(15, 10))
        ctk.CTkLabel(header, text="📺 Gestión de Canales", font=FONTS["subtitle"], text_color="#FFFFFF").pack(side="left")
        ctk.CTkLabel(header, text="Configura tus canales, workflows y redes sociales", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=(20, 0))
        
        main = ctk.CTkFrame(tab, fg_color="transparent")
        main.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Lista de canales (izquierda)
        left = ctk.CTkFrame(main, fg_color=COLORS["bg_card"], corner_radius=16, width=280, border_width=1, border_color=COLORS["border"])
        left.pack(side='left', fill='y', padx=(0, 10), pady=5)
        left.pack_propagate(False)
        
        left_header = ctk.CTkFrame(left, fg_color=COLORS["bg_medium"], corner_radius=12)
        left_header.pack(fill='x', padx=12, pady=12)
        ctk.CTkLabel(left_header, text="📋 Mis Canales", font=FONTS["heading"], text_color=COLORS["info_light"]).pack(side='left', padx=12, pady=10)
        
        self.channel_list = ctk.CTkScrollableFrame(left, fg_color="transparent")
        self.channel_list.pack(fill='both', expand=True, padx=8, pady=(0, 8))
        
        btn_frame = ctk.CTkFrame(left, fg_color="transparent")
        btn_frame.pack(fill='x', padx=12, pady=12)
        ctk.CTkButton(btn_frame, text="+ Nuevo", font=FONTS["body_bold"], width=120, height=40, corner_radius=10,
            fg_color=COLORS["success"], hover_color=COLORS["success_light"],
            command=self.create_channel).pack(side='left', padx=(0, 8))
        ctk.CTkButton(btn_frame, text="🗑 Eliminar", font=FONTS["body"], width=100, height=40, corner_radius=10,
            fg_color=COLORS["error"], hover_color=COLORS["error_light"],
            command=self.delete_channel).pack(side='left')
        
        # Detalles del canal (derecha)
        right = ctk.CTkFrame(main, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        right.pack(side='left', fill='both', expand=True, pady=5)
        
        self.channel_detail_header = ctk.CTkFrame(right, fg_color=COLORS["primary"], corner_radius=12, height=50)
        self.channel_detail_header.pack(fill='x', padx=12, pady=12)
        self.channel_detail_header.pack_propagate(False)
        self.channel_detail_title = ctk.CTkLabel(self.channel_detail_header, text="Selecciona un canal", font=FONTS["subtitle"], text_color="#FFFFFF")
        self.channel_detail_title.pack(side='left', padx=16, pady=12)
        
        self.channel_detail = ctk.CTkScrollableFrame(right, fg_color="transparent")
        self.channel_detail.pack(fill='both', expand=True, padx=12, pady=(0, 12))
        
        # Mensaje inicial
        self.empty_channel_msg = ctk.CTkLabel(self.channel_detail, text="👈 Selecciona un canal de la lista\n\no crea uno nuevo con '+ Nuevo'", 
            font=FONTS["body"], text_color=COLORS["text_muted"], justify="center")
        self.empty_channel_msg.pack(pady=60)
    
    def refresh_channels(self):
        """Refresca la lista de canales."""
        for w in self.channel_list.winfo_children():
            w.destroy()
        
        channels = list(self.data.get('channels', {}).keys())
        if not channels:
            ctk.CTkLabel(self.channel_list, text="No hay canales\n\nHaz clic en '+ Nuevo'", font=FONTS["body"], text_color=COLORS["text_muted"], justify="center").pack(pady=30)
            return
        
        for ch in channels:
            color = self.get_channel_color(ch)
            
            btn_frame = ctk.CTkFrame(self.channel_list, fg_color="transparent")
            btn_frame.pack(fill='x', pady=3)
            
            color_indicator = ctk.CTkFrame(btn_frame, width=8, height=40, fg_color=color, corner_radius=4)
            color_indicator.pack(side='left', padx=(0, 8))
            
            btn = ctk.CTkButton(btn_frame, text=ch, font=FONTS["body"], anchor='w',
                fg_color=COLORS["bg_card_alt"], hover_color=COLORS["bg_hover"],
                text_color="#FFFFFF", corner_radius=10, height=40,
                command=lambda c=ch: self.show_channel_details(c))
            btn.pack(side='left', fill='x', expand=True)
        
        # Update combo boxes
        self.channel_combo.configure(values=channels)
        if hasattr(self, 'rev_channel_combo'):
            self.rev_channel_combo.configure(values=channels)
    
    def show_channel_details(self, channel_name):
        """Muestra los detalles de un canal."""
        self.current_channel = channel_name
        ch = self.data['channels'].get(channel_name, {})
        color = self.get_channel_color(channel_name)
        
        # Limpiar
        for w in self.channel_detail.winfo_children():
            w.destroy()
        
        # Actualizar header con color del canal
        self.channel_detail_header.configure(fg_color=color)
        self.channel_detail_title.configure(text=f"📺 {channel_name}")
        
        # Grid de 2 columnas
        grid = ctk.CTkFrame(self.channel_detail, fg_color="transparent")
        grid.pack(fill='x', pady=(0, 16))
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        
        # Configuración básica
        config_card = ctk.CTkFrame(grid, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        config_card.grid(row=0, column=0, sticky='nsew', padx=(0, 8), pady=4)
        ctk.CTkLabel(config_card, text="⚙️ Configuración", font=FONTS["heading"], text_color=COLORS["info_light"]).pack(anchor='w', padx=16, pady=(14, 10))
        
        config_content = ctk.CTkFrame(config_card, fg_color="transparent")
        config_content.pack(fill='x', padx=16, pady=(0, 14))
        
        # Buffer
        r1 = ctk.CTkFrame(config_content, fg_color="transparent")
        r1.pack(fill='x', pady=4)
        ctk.CTkLabel(r1, text="📦 Buffer (videos):", font=FONTS["body"], width=140, anchor='w').pack(side='left')
        self.ch_buffer = ctk.CTkEntry(r1, width=80, height=34, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], corner_radius=8)
        self.ch_buffer.pack(side='left')
        self.ch_buffer.insert(0, str(ch.get('buffer', 5)))
        
        # Frecuencia
        r2 = ctk.CTkFrame(config_content, fg_color="transparent")
        r2.pack(fill='x', pady=4)
        ctk.CTkLabel(r2, text="📅 Frecuencia (vids/sem):", font=FONTS["body"], width=140, anchor='w').pack(side='left')
        self.ch_freq = ctk.CTkEntry(r2, width=80, height=34, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], corner_radius=8)
        self.ch_freq.pack(side='left')
        self.ch_freq.insert(0, str(ch.get('freq', 2)))
        
        # Tarifa
        r3 = ctk.CTkFrame(config_content, fg_color="transparent")
        r3.pack(fill='x', pady=4)
        ctk.CTkLabel(r3, text="💰 Tarifa (€/hora):", font=FONTS["body"], width=140, anchor='w').pack(side='left')
        self.ch_rate = ctk.CTkEntry(r3, width=80, height=34, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], corner_radius=8)
        self.ch_rate.pack(side='left')
        self.ch_rate.insert(0, str(ch.get('hourly_rate', 15)))
        
        # Redes sociales
        social_card = ctk.CTkFrame(grid, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        social_card.grid(row=0, column=1, sticky='nsew', padx=(8, 0), pady=4)
        ctk.CTkLabel(social_card, text="🌐 Redes Sociales", font=FONTS["heading"], text_color=COLORS["purple"]).pack(anchor='w', padx=16, pady=(14, 10))
        
        social_content = ctk.CTkFrame(social_card, fg_color="transparent")
        social_content.pack(fill='x', padx=16, pady=(0, 14))
        
        self.social_entries = {}
        social = ch.get('social', {})
        for platform in ['YouTube', 'TikTok', 'Instagram', 'Twitter']:
            r = ctk.CTkFrame(social_content, fg_color="transparent")
            r.pack(fill='x', pady=3)
            ctk.CTkLabel(r, text=f"{platform}:", font=FONTS["small"], width=80, anchor='w').pack(side='left')
            entry = ctk.CTkEntry(r, width=180, height=32, font=FONTS["small"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"],
                placeholder_text="@usuario", corner_radius=8)
            entry.pack(side='left')
            if platform in social:
                entry.insert(0, social[platform].get('name', ''))
            self.social_entries[platform] = entry
        
        # Workflow
        workflow_label = ctk.CTkLabel(self.channel_detail, text="🔄 Workflow - Pasos para crear un video", font=FONTS["heading"], text_color=COLORS["success_light"])
        workflow_label.pack(anchor='w', pady=(10, 12))
        
        workflow_grid = ctk.CTkFrame(self.channel_detail, fg_color="transparent")
        workflow_grid.pack(fill='x')
        workflow_grid.columnconfigure(0, weight=1)
        workflow_grid.columnconfigure(1, weight=1)
        
        self.workflow_entries = {}
        workflow = ch.get('workflow', {})
        steps = list(workflow.keys()) if workflow else ['Guion', 'Imagenes', 'Videos', 'Audio', 'Edicion', 'Publicacion']
        
        for i, step in enumerate(steps):
            col = i % 2
            row = i // 2
            
            step_card = ctk.CTkFrame(workflow_grid, fg_color=COLORS["bg_card_alt"], corner_radius=10)
            step_card.grid(row=row, column=col, sticky='nsew', padx=4, pady=4)
            
            # Header del step
            step_header = ctk.CTkFrame(step_card, fg_color="transparent")
            step_header.pack(fill='x', padx=12, pady=(10, 6))
            
            step_num = ctk.CTkFrame(step_header, width=28, height=28, corner_radius=14, fg_color=COLORS["success"])
            step_num.pack(side='left', padx=(0, 10))
            step_num.pack_propagate(False)
            ctk.CTkLabel(step_num, text=str(i+1), font=FONTS["small"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
            
            ctk.CTkLabel(step_header, text=step, font=FONTS["body_bold"], text_color="#FFFFFF").pack(side='left')
            
            step_content = ctk.CTkFrame(step_card, fg_color="transparent")
            step_content.pack(fill='x', padx=12, pady=(0, 10))
            
            step_data = workflow.get(step, {})
            
            r1 = ctk.CTkFrame(step_content, fg_color="transparent")
            r1.pack(fill='x', pady=2)
            ctk.CTkLabel(r1, text="Programas:", font=FONTS["tiny"], width=70, anchor='w', text_color=COLORS["text_muted"]).pack(side='left')
            prog_entry = ctk.CTkEntry(r1, height=28, font=FONTS["small"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], corner_radius=6)
            prog_entry.pack(side='left', fill='x', expand=True)
            prog_entry.insert(0, step_data.get('programas', ''))
            
            r2 = ctk.CTkFrame(step_content, fg_color="transparent")
            r2.pack(fill='x', pady=2)
            ctk.CTkLabel(r2, text="Notas:", font=FONTS["tiny"], width=70, anchor='w', text_color=COLORS["text_muted"]).pack(side='left')
            notes_entry = ctk.CTkEntry(r2, height=28, font=FONTS["small"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], corner_radius=6)
            notes_entry.pack(side='left', fill='x', expand=True)
            notes_entry.insert(0, step_data.get('notas', ''))
            
            self.workflow_entries[step] = {'programas': prog_entry, 'notas': notes_entry}
        
        # Botón guardar
        btn_frame = ctk.CTkFrame(self.channel_detail, fg_color="transparent")
        btn_frame.pack(fill='x', pady=20)
        ctk.CTkButton(btn_frame, text="💾 Guardar Cambios", font=FONTS["body_bold"], width=200, height=46, corner_radius=12,
            fg_color=COLORS["success"], hover_color=COLORS["success_light"],
            command=self.save_channel_details).pack(side='left')
    
    def save_channel_details(self):
        """Guarda los cambios del canal actual."""
        if not self.current_channel:
            return
        
        ch = self.data['channels'][self.current_channel]
        
        try:
            ch['buffer'] = int(self.ch_buffer.get() or 5)
            ch['freq'] = int(self.ch_freq.get() or 2)
            ch['hourly_rate'] = float(self.ch_rate.get() or 15)
        except:
            messagebox.showwarning("Aviso", "Valores numéricos inválidos")
            return
        
        # Social
        ch['social'] = {}
        for platform, entry in self.social_entries.items():
            val = entry.get().strip()
            if val:
                ch['social'][platform] = {'name': val, 'link': ''}
        
        # Workflow
        for step, entries in self.workflow_entries.items():
            if step not in ch.get('workflow', {}):
                ch['workflow'] = ch.get('workflow', {})
                ch['workflow'][step] = {}
            ch['workflow'][step]['programas'] = entries['programas'].get()
            ch['workflow'][step]['notas'] = entries['notas'].get()
        
        self.save_data()
        messagebox.showinfo("OK", f"✓ Canal '{self.current_channel}' guardado")
    
    def create_channel(self):
        """Crea un nuevo canal."""
        name = simpledialog.askstring("Nuevo Canal", "Nombre del canal:")
        if not name or not name.strip():
            return
        
        name = name.strip()
        if name in self.data.get('channels', {}):
            messagebox.showwarning("Aviso", "Ya existe un canal con ese nombre")
            return
        
        self.data['channels'][name] = {
            'buffer': 5, 'freq': 2, 'hourly_rate': 15, 'fixed_costs': [],
            'social': {}, 'workflow': {
                'Guion': {'programas': '', 'links': '', 'prompts': '', 'notas': ''},
                'Imagenes': {'programas': '', 'links': '', 'prompts': '', 'notas': ''},
                'Videos': {'programas': '', 'links': '', 'prompts': '', 'notas': ''},
                'Audio': {'programas': '', 'links': '', 'prompts': '', 'notas': ''},
                'Edicion': {'programas': '', 'links': '', 'prompts': '', 'notas': ''},
                'Publicacion': {'programas': '', 'links': '', 'prompts': '', 'notas': ''},
            }
        }
        self.save_data()
        self.refresh_channels()
        self.show_channel_details(name)
        messagebox.showinfo("OK", f"✓ Canal '{name}' creado")
    
    def delete_channel(self):
        """Elimina el canal seleccionado."""
        if not self.current_channel:
            messagebox.showwarning("Aviso", "Selecciona un canal primero")
            return
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar el canal '{self.current_channel}'?\n\nEsto NO elimina los videos del calendario."):
            del self.data['channels'][self.current_channel]
            self.current_channel = None
            self.save_data()
            self.refresh_channels()
            
            # Limpiar detalles
            for w in self.channel_detail.winfo_children():
                w.destroy()
            self.channel_detail_header.configure(fg_color=COLORS["primary"])
            self.channel_detail_title.configure(text="Selecciona un canal")
            ctk.CTkLabel(self.channel_detail, text="👈 Selecciona un canal de la lista", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(pady=60)
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # TAB: GASTOS FIJOS
    # ═══════════════════════════════════════════════════════════════════════════════
    
    def create_fixed_costs_tab(self):
        """Tab de gastos fijos - ALTO CONTRASTE."""
        tab = self.tab_fixed
        
        # Header
        header = ctk.CTkFrame(tab, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(15, 10))
        ctk.CTkLabel(header, text="💰 Gastos Fijos Mensuales", font=FONTS["subtitle"], text_color="#FFFFFF").pack(side="left")
        ctk.CTkLabel(header, text="Suscripciones y herramientas que pagas cada mes", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=(20, 0))
        
        main = ctk.CTkFrame(tab, fg_color="transparent")
        main.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Izquierda: Lista de gastos
        left = ctk.CTkFrame(main, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["warning"])
        left.pack(side='left', fill='both', expand=True, padx=(0, 10), pady=5)
        
        left_header = ctk.CTkFrame(left, fg_color=COLORS["warning_dim"], corner_radius=12)
        left_header.pack(fill='x', padx=12, pady=12)
        ctk.CTkLabel(left_header, text="📋 Mis Gastos Fijos", font=FONTS["heading"], text_color=COLORS["warning_light"]).pack(side='left', padx=16, pady=10)
        
        self.fixed_list = ctk.CTkScrollableFrame(left, fg_color="transparent")
        self.fixed_list.pack(fill='both', expand=True, padx=12, pady=(0, 12))
        
        # Añadir nuevo
        add_frame = ctk.CTkFrame(left, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        add_frame.pack(fill='x', padx=12, pady=(0, 12))
        add_inner = ctk.CTkFrame(add_frame, fg_color="transparent")
        add_inner.pack(fill='x', padx=16, pady=14)
        
        ctk.CTkLabel(add_inner, text="➕ Añadir gasto:", font=FONTS["body_bold"], text_color=COLORS["success_light"]).pack(anchor='w', pady=(0, 10))
        
        row1 = ctk.CTkFrame(add_inner, fg_color="transparent")
        row1.pack(fill='x', pady=4)
        ctk.CTkLabel(row1, text="Nombre:", font=FONTS["body"], width=70, anchor='w').pack(side='left')
        self.fixed_name = ctk.CTkEntry(row1, width=200, height=36, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"],
            placeholder_text="Ej: Sora, Midjourney...", corner_radius=8)
        self.fixed_name.pack(side='left', padx=(8, 0))
        
        row2 = ctk.CTkFrame(add_inner, fg_color="transparent")
        row2.pack(fill='x', pady=4)
        ctk.CTkLabel(row2, text="Cantidad:", font=FONTS["body"], width=70, anchor='w').pack(side='left')
        self.fixed_amount = ctk.CTkEntry(row2, width=80, height=36, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"],
            placeholder_text="20", corner_radius=8)
        self.fixed_amount.pack(side='left', padx=(8, 8))
        ctk.CTkLabel(row2, text="€/mes", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side='left')
        
        ctk.CTkButton(add_inner, text="+ Añadir Gasto", font=FONTS["body_bold"], width=140, height=40, corner_radius=10,
            fg_color=COLORS["success"], hover_color=COLORS["success_light"],
            command=self.add_fixed_cost).pack(anchor='w', pady=(12, 0))
        
        # Derecha: Resumen
        right = ctk.CTkFrame(main, fg_color=COLORS["bg_card"], corner_radius=16, width=350, border_width=1, border_color=COLORS["info"])
        right.pack(side='right', fill='y', pady=5)
        right.pack_propagate(False)
        
        right_header = ctk.CTkFrame(right, fg_color=COLORS["info_dim"], corner_radius=12)
        right_header.pack(fill='x', padx=12, pady=12)
        ctk.CTkLabel(right_header, text="📊 Resumen", font=FONTS["heading"], text_color=COLORS["info_light"]).pack(side='left', padx=16, pady=10)
        
        self.fixed_summary = ctk.CTkFrame(right, fg_color="transparent")
        self.fixed_summary.pack(fill='both', expand=True, padx=16, pady=12)
        
        self._crear_tip(right, "Los gastos fijos se dividen entre todos los videos del mes para calcular el coste real de cada video.", "info").pack(fill='x', padx=12, pady=(0, 12))
        
        self.refresh_fixed_costs()
    
    def refresh_fixed_costs(self):
        """Refresca la lista de gastos fijos."""
        for w in self.fixed_list.winfo_children():
            w.destroy()
        
        costs = self.data.get('fixed_costs', [])
        total = 0
        
        if not costs:
            ctk.CTkLabel(self.fixed_list, text="No hay gastos fijos\n\nAñade tus suscripciones mensuales", font=FONTS["body"], text_color=COLORS["text_muted"], justify="center").pack(pady=30)
        else:
            for i, cost in enumerate(costs):
                row = ctk.CTkFrame(self.fixed_list, fg_color=COLORS["bg_card_alt"], corner_radius=10)
                row.pack(fill='x', pady=4)
                row_inner = ctk.CTkFrame(row, fg_color="transparent")
                row_inner.pack(fill='x', padx=14, pady=10)
                
                ctk.CTkLabel(row_inner, text=cost.get('name', ''), font=FONTS["body"], text_color="#FFFFFF").pack(side='left')
                ctk.CTkLabel(row_inner, text=f"{cost.get('amount', 0)}€/mes", font=FONTS["body_bold"], text_color=COLORS["warning_light"]).pack(side='right', padx=(0, 10))
                
                def delete_cost(idx=i):
                    if messagebox.askyesno("Confirmar", f"¿Eliminar '{costs[idx].get('name')}'?"):
                        self.data['fixed_costs'].pop(idx)
                        self.save_data()
                        self.refresh_fixed_costs()
                
                ctk.CTkButton(row_inner, text="✕", width=32, height=28, font=FONTS["small"], corner_radius=6,
                    fg_color=COLORS["error"], hover_color=COLORS["error_light"],
                    command=delete_cost).pack(side='right')
                
                total += cost.get('amount', 0)
        
        # Actualizar resumen
        for w in self.fixed_summary.winfo_children():
            w.destroy()
        
        # Total mensual
        total_frame = ctk.CTkFrame(self.fixed_summary, fg_color=COLORS["warning_dim"], corner_radius=12)
        total_frame.pack(fill='x', pady=(0, 16))
        total_inner = ctk.CTkFrame(total_frame, fg_color="transparent")
        total_inner.pack(fill='x', padx=16, pady=14)
        ctk.CTkLabel(total_inner, text="💰 Total mensual:", font=FONTS["body_bold"]).pack(side='left')
        ctk.CTkLabel(total_inner, text=f"{total}€", font=FONTS["subtitle"], text_color=COLORS["warning_light"]).pack(side='right')
        
        # Videos este mes
        current_month = datetime.now().strftime('%Y-%m')
        month_vids = [v for v in self.data.get('calendar', []) if v.get('date', '').startswith(current_month)]
        num_vids = len(month_vids) if month_vids else 1
        
        vids_frame = ctk.CTkFrame(self.fixed_summary, fg_color="transparent")
        vids_frame.pack(fill='x', pady=6)
        ctk.CTkLabel(vids_frame, text="📹 Videos este mes:", font=FONTS["body"]).pack(side='left')
        ctk.CTkLabel(vids_frame, text=str(len(month_vids)), font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(side='right')
        
        # Coste por video
        per_vid = total / num_vids
        per_frame = ctk.CTkFrame(self.fixed_summary, fg_color=COLORS["success_dim"], corner_radius=12)
        per_frame.pack(fill='x', pady=(16, 0))
        per_inner = ctk.CTkFrame(per_frame, fg_color="transparent")
        per_inner.pack(fill='x', padx=16, pady=14)
        ctk.CTkLabel(per_inner, text="📊 Coste fijo por video:", font=FONTS["body_bold"]).pack(side='left')
        ctk.CTkLabel(per_inner, text=f"{per_vid:.1f}€", font=FONTS["subtitle"], text_color=COLORS["success_light"]).pack(side='right')
    
    def add_fixed_cost(self):
        """Añade un nuevo gasto fijo."""
        name = self.fixed_name.get().strip()
        if not name:
            messagebox.showwarning("Aviso", "Escribe un nombre para el gasto")
            return
        
        try:
            amount = float(self.fixed_amount.get() or 0)
        except:
            messagebox.showwarning("Aviso", "Cantidad inválida")
            return
        
        if amount <= 0:
            messagebox.showwarning("Aviso", "La cantidad debe ser mayor que 0")
            return
        
        self.data['fixed_costs'].append({'name': name, 'amount': amount, 'period': 'mensual'})
        self.save_data()
        
        self.fixed_name.delete(0, tk.END)
        self.fixed_amount.delete(0, tk.END)
        self.refresh_fixed_costs()
        messagebox.showinfo("OK", f"✓ Gasto '{name}' añadido")
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # TAB: CALENDARIO
    # ═══════════════════════════════════════════════════════════════════════════════
    
    def create_calendar_tab(self):
        """Tab de calendario - ALTO CONTRASTE."""
        tab = self.tab_calendar
        
        # Header con navegación
        header = ctk.CTkFrame(tab, fg_color="transparent")
        header.pack(fill='x', padx=20, pady=(15, 10))
        
        nav_frame = ctk.CTkFrame(header, fg_color="transparent")
        nav_frame.pack(side='left')
        
        ctk.CTkButton(nav_frame, text="◀", font=FONTS["body_bold"], width=50, height=40, corner_radius=10,
            fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"], border_width=1, border_color=COLORS["border"],
            command=self.prev_month).pack(side='left', padx=(0, 8))
        
        self.month_label = ctk.CTkLabel(nav_frame, text="", font=FONTS["subtitle"], text_color="#FFFFFF", width=200)
        self.month_label.pack(side='left', padx=12)
        
        ctk.CTkButton(nav_frame, text="▶", font=FONTS["body_bold"], width=50, height=40, corner_radius=10,
            fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"], border_width=1, border_color=COLORS["border"],
            command=self.next_month).pack(side='left', padx=(8, 0))
        
        ctk.CTkButton(nav_frame, text="📅 Hoy", font=FONTS["body"], width=80, height=40, corner_radius=10,
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            command=self.go_today).pack(side='left', padx=(20, 0))
        
        # Leyenda de colores
        legend = ctk.CTkFrame(header, fg_color=COLORS["bg_card"], corner_radius=10)
        legend.pack(side='right')
        legend_inner = ctk.CTkFrame(legend, fg_color="transparent")
        legend_inner.pack(padx=14, pady=8)
        
        ctk.CTkLabel(legend_inner, text="Canales:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side='left', padx=(0, 8))
        for ch in list(self.data.get('channels', {}).keys())[:5]:
            color = self.get_channel_color(ch)
            ctk.CTkFrame(legend_inner, width=14, height=14, fg_color=color, corner_radius=4).pack(side='left', padx=2)
            ctk.CTkLabel(legend_inner, text=ch[:10], font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side='left', padx=(2, 8))
        
        # Calendario grid
        self.cal_frame = ctk.CTkFrame(tab, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        self.cal_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.refresh_calendar()
    
    def refresh_calendar(self):
        """Refresca el calendario."""
        for w in self.cal_frame.winfo_children():
            w.destroy()
        
        month_name = cal_module.month_name[self.cal_month]
        self.month_label.configure(text=f"{month_name} {self.cal_year}")
        
        # Header de días
        days_header = ctk.CTkFrame(self.cal_frame, fg_color=COLORS["bg_medium"], corner_radius=10)
        days_header.pack(fill='x', padx=8, pady=(8, 4))
        
        for day in ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']:
            ctk.CTkLabel(days_header, text=day, font=FONTS["body_bold"], text_color=COLORS["text_secondary"], width=140).pack(side='left', expand=True, pady=10)
        
        # Grid de días
        grid = ctk.CTkFrame(self.cal_frame, fg_color="transparent")
        grid.pack(fill='both', expand=True, padx=8, pady=(0, 8))
        
        for i in range(7):
            grid.columnconfigure(i, weight=1)
        
        cal_data = cal_module.Calendar(firstweekday=0)
        month_days = cal_data.monthdayscalendar(self.cal_year, self.cal_month)
        
        today = datetime.now()
        
        for week_num, week in enumerate(month_days):
            grid.rowconfigure(week_num, weight=1)
            for day_num, day in enumerate(week):
                cell = ctk.CTkFrame(grid, fg_color=COLORS["bg_card_alt"], corner_radius=8, border_width=1, border_color=COLORS["border"])
                cell.grid(row=week_num, column=day_num, sticky='nsew', padx=2, pady=2)
                
                if day == 0:
                    cell.configure(fg_color=COLORS["bg_dark"])
                    continue
                
                # Es hoy?
                is_today = (day == today.day and self.cal_month == today.month and self.cal_year == today.year)
                if is_today:
                    cell.configure(border_color=COLORS["success"], border_width=2)
                
                # Header del día
                day_header = ctk.CTkFrame(cell, fg_color="transparent")
                day_header.pack(fill='x', padx=6, pady=(6, 2))
                
                day_color = COLORS["success"] if is_today else COLORS["text_secondary"]
                ctk.CTkLabel(day_header, text=str(day), font=FONTS["body_bold"], text_color=day_color).pack(side='left')
                
                # Eventos del día
                date_str = f"{self.cal_year}-{self.cal_month:02d}-{day:02d}"
                events = [v for v in self.data.get('calendar', []) if v.get('date', '').startswith(date_str)]
                
                events_frame = ctk.CTkFrame(cell, fg_color="transparent")
                events_frame.pack(fill='both', expand=True, padx=4, pady=(0, 4))
                
                for ev in events[:3]:
                    color = self.get_channel_color(ev.get('channel', ''))
                    ev_btn = ctk.CTkButton(events_frame, text=ev.get('title', '')[:15], font=FONTS["tiny"],
                        fg_color=color, hover_color=color, text_color="#FFFFFF", height=22, corner_radius=4,
                        anchor='w', command=lambda e=ev: self.show_event_details(e))
                    ev_btn.pack(fill='x', pady=1)
                
                if len(events) > 3:
                    ctk.CTkLabel(events_frame, text=f"+{len(events)-3} más", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor='w')
    
    def show_event_details(self, event):
        """Muestra detalles de un evento."""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Detalles del Video")
        dialog.geometry("500x550")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.grab_set()
        
        color = self.get_channel_color(event.get('channel', ''))
        
        # Header
        header = ctk.CTkFrame(dialog, fg_color=color, height=60)
        header.pack(fill='x')
        header.pack_propagate(False)
        ctk.CTkLabel(header, text=f"🎬 {event.get('title', '')}", font=FONTS["subtitle"], text_color="#FFFFFF").pack(side='left', padx=20, pady=16)
        
        content = ctk.CTkScrollableFrame(dialog, fg_color=COLORS["bg_card"], corner_radius=12)
        content.pack(fill='both', expand=True, padx=16, pady=12)
        
        # Info básica
        info = [
            ("📺 Canal:", event.get('channel', '')),
            ("📅 Fecha:", event.get('date', '')[:10]),
            ("⏱ Tiempo:", f"{event.get('time_seconds', 0)//3600}h {(event.get('time_seconds', 0)%3600)//60}m"),
        ]
        
        for label, value in info:
            row = ctk.CTkFrame(content, fg_color="transparent")
            row.pack(fill='x', pady=4)
            ctk.CTkLabel(row, text=label, font=FONTS["body"], width=120, anchor='w').pack(side='left')
            ctk.CTkLabel(row, text=value, font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(side='left')
        
        ctk.CTkFrame(content, height=1, fg_color=COLORS["border"]).pack(fill='x', pady=12)
        
        # Costes e ingresos editables
        ctk.CTkLabel(content, text="💰 Economía", font=FONTS["heading"], text_color=COLORS["warning_light"]).pack(anchor='w', pady=(0, 10))
        
        # Coste
        cost_row = ctk.CTkFrame(content, fg_color="transparent")
        cost_row.pack(fill='x', pady=4)
        ctk.CTkLabel(cost_row, text="💸 Coste total:", font=FONTS["body"], width=120, anchor='w').pack(side='left')
        cost_entry = ctk.CTkEntry(cost_row, width=100, height=34, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], corner_radius=8)
        cost_entry.pack(side='left')
        cost_entry.insert(0, event.get('cost', '0'))
        ctk.CTkLabel(cost_row, text="€", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side='left', padx=4)
        
        # Ingresos
        rev_row = ctk.CTkFrame(content, fg_color="transparent")
        rev_row.pack(fill='x', pady=4)
        ctk.CTkLabel(rev_row, text="📈 Ingresos:", font=FONTS["body"], width=120, anchor='w').pack(side='left')
        rev_entry = ctk.CTkEntry(rev_row, width=100, height=34, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], corner_radius=8)
        rev_entry.pack(side='left')
        rev_entry.insert(0, event.get('revenue', '0'))
        ctk.CTkLabel(rev_row, text="€", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side='left', padx=4)
        
        # Fecha
        date_row = ctk.CTkFrame(content, fg_color="transparent")
        date_row.pack(fill='x', pady=4)
        ctk.CTkLabel(date_row, text="📅 Fecha:", font=FONTS["body"], width=120, anchor='w').pack(side='left')
        date_entry = ctk.CTkEntry(date_row, width=120, height=34, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], corner_radius=8)
        date_entry.pack(side='left')
        date_entry.insert(0, event.get('date', '')[:10])
        
        # Beneficio
        try:
            profit = float(event.get('revenue', 0)) - float(event.get('cost', 0))
        except:
            profit = 0
        
        profit_frame = ctk.CTkFrame(content, fg_color=COLORS["success_dim"] if profit >= 0 else COLORS["warning_dim"], corner_radius=10)
        profit_frame.pack(fill='x', pady=12)
        profit_inner = ctk.CTkFrame(profit_frame, fg_color="transparent")
        profit_inner.pack(fill='x', padx=16, pady=10)
        ctk.CTkLabel(profit_inner, text="📊 Beneficio:", font=FONTS["body_bold"]).pack(side='left')
        ctk.CTkLabel(profit_inner, text=f"{profit:+.0f}€", font=FONTS["subtitle"], 
            text_color=COLORS["success"] if profit >= 0 else COLORS["error"]).pack(side='right')
        
        # Botones
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill='x', padx=16, pady=12)
        
        def save_changes():
            for v in self.data['calendar']:
                if v.get('title') == event.get('title') and v.get('channel') == event.get('channel'):
                    v['cost'] = cost_entry.get()
                    v['revenue'] = rev_entry.get()
                    v['date'] = date_entry.get()
                    break
            self.save_data()
            self.refresh_calendar()
            self.refresh_stats()
            dialog.destroy()
            messagebox.showinfo("OK", "✓ Cambios guardados")
        
        def delete_event():
            if messagebox.askyesno("Confirmar", f"¿Eliminar '{event.get('title')}'?"):
                self.data['calendar'] = [v for v in self.data['calendar'] 
                    if not (v.get('title') == event.get('title') and v.get('channel') == event.get('channel'))]
                self.save_data()
                self.refresh_calendar()
                self.refresh_stats()
                dialog.destroy()
        
        ctk.CTkButton(btn_frame, text="💾 Guardar", font=FONTS["body_bold"], width=120, height=42, corner_radius=10,
            fg_color=COLORS["success"], hover_color=COLORS["success_light"],
            command=save_changes).pack(side='left', padx=(0, 10))
        
        ctk.CTkButton(btn_frame, text="🗑 Eliminar", font=FONTS["body"], width=100, height=42, corner_radius=10,
            fg_color=COLORS["error"], hover_color=COLORS["error_light"],
            command=delete_event).pack(side='left', padx=(0, 10))
        
        ctk.CTkButton(btn_frame, text="Cerrar", font=FONTS["body"], width=100, height=42, corner_radius=10,
            fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"], border_width=1, border_color=COLORS["border"],
            command=dialog.destroy).pack(side='right')
    
    def prev_month(self):
        self.cal_month -= 1
        if self.cal_month < 1:
            self.cal_month = 12
            self.cal_year -= 1
        self.refresh_calendar()
    
    def next_month(self):
        self.cal_month += 1
        if self.cal_month > 12:
            self.cal_month = 1
            self.cal_year += 1
        self.refresh_calendar()
    
    def go_today(self):
        self.cal_month = datetime.now().month
        self.cal_year = datetime.now().year
        self.refresh_calendar()
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # TAB: ESTADÍSTICAS
    # ═══════════════════════════════════════════════════════════════════════════════
    
    def create_stats_tab(self):
        """Tab de estadísticas - ALTO CONTRASTE."""
        tab = self.tab_stats
        
        # Header
        header = ctk.CTkFrame(tab, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(15, 10))
        ctk.CTkLabel(header, text="📊 Estadísticas y Rentabilidad", font=FONTS["subtitle"], text_color="#FFFFFF").pack(side="left")
        ctk.CTkLabel(header, text="Analiza tus costes, ingresos y rentabilidad", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=(20, 0))
        
        main = ctk.CTkFrame(tab, fg_color="transparent")
        main.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Grid de 2 columnas
        left = ctk.CTkFrame(main, fg_color="transparent")
        left.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        right = ctk.CTkFrame(main, fg_color="transparent")
        right.pack(side='right', fill='both', expand=True, padx=(5, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # RESUMEN DEL MES
        # ═══════════════════════════════════════════════════════════════
        summary_card = self._crear_seccion(left, None, "📈 Resumen del Mes", f"Datos de {datetime.now().strftime('%B %Y')}", COLORS["info"])
        summary_card.pack(fill='x', pady=(0, 10))
        summary_content = ctk.CTkFrame(summary_card, fg_color="transparent")
        summary_content.pack(fill='x', padx=24, pady=(0, 20))
        
        self.global_stats_frame = ctk.CTkFrame(summary_content, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        self.global_stats_frame.pack(fill='x')
        self.global_stats_inner = ctk.CTkFrame(self.global_stats_frame, fg_color="transparent")
        self.global_stats_inner.pack(fill='x', padx=16, pady=14)
        
        # Placeholder para stats
        self.global_stats_frame = self.global_stats_inner
        
        # ═══════════════════════════════════════════════════════════════
        # RENTABILIDAD POR CANAL
        # ═══════════════════════════════════════════════════════════════
        channel_card = self._crear_seccion(left, None, "📺 Rentabilidad por Canal", "Beneficio de cada canal este mes", COLORS["purple"])
        channel_card.pack(fill='x', pady=(0, 10))
        channel_content = ctk.CTkFrame(channel_card, fg_color="transparent")
        channel_content.pack(fill='x', padx=24, pady=(0, 20))
        
        self.channel_stats_frame = ctk.CTkScrollableFrame(channel_content, fg_color=COLORS["bg_card_alt"], corner_radius=12, height=140)
        self.channel_stats_frame.pack(fill='x')
        
        # ═══════════════════════════════════════════════════════════════
        # REGISTRAR INGRESOS
        # ═══════════════════════════════════════════════════════════════
        rev_card = self._crear_seccion(right, None, "💰 Registrar Ingresos del Canal", "Añade los ingresos mensuales de monetización", COLORS["success"])
        rev_card.pack(fill='x', pady=(0, 10))
        rev_content = ctk.CTkFrame(rev_card, fg_color="transparent")
        rev_content.pack(fill='x', padx=24, pady=(0, 20))
        
        # Canal
        r1 = ctk.CTkFrame(rev_content, fg_color="transparent")
        r1.pack(fill='x', pady=4)
        ctk.CTkLabel(r1, text="📺 Canal:", font=FONTS["body"], width=100, anchor='w').pack(side='left')
        self.rev_channel_combo = ctk.CTkComboBox(r1, values=list(self.data.get('channels', {}).keys()),
            font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], width=180, height=36, corner_radius=8,
            command=self.update_rev_info)
        self.rev_channel_combo.pack(side='left')
        
        # Plataforma
        r1b = ctk.CTkFrame(rev_content, fg_color="transparent")
        r1b.pack(fill='x', pady=4)
        ctk.CTkLabel(r1b, text="🌐 Plataforma:", font=FONTS["body"], width=100, anchor='w').pack(side='left')
        self.rev_platform_combo = ctk.CTkComboBox(r1b, values=['YouTube', 'TikTok', 'Instagram', 'Sponsors', 'Afiliados', 'Otros'],
            font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], width=180, height=36, corner_radius=8)
        self.rev_platform_combo.pack(side='left')
        self.rev_platform_combo.set('YouTube')
        
        # Mes
        r2 = ctk.CTkFrame(rev_content, fg_color="transparent")
        r2.pack(fill='x', pady=4)
        ctk.CTkLabel(r2, text="📅 Mes:", font=FONTS["body"], width=100, anchor='w').pack(side='left')
        self.rev_month_entry = ctk.CTkEntry(r2, width=120, height=36, font=FONTS["body"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], corner_radius=8)
        self.rev_month_entry.pack(side='left')
        self.rev_month_entry.insert(0, datetime.now().strftime('%Y-%m'))
        self.rev_month_entry.bind('<KeyRelease>', self.update_rev_info)
        
        # Info videos
        self.rev_info_label = ctk.CTkLabel(rev_content, text="", font=FONTS["small"], text_color=COLORS["info_light"])
        self.rev_info_label.pack(anchor='w', pady=(6, 0))
        
        # Cantidad
        r3 = ctk.CTkFrame(rev_content, fg_color="transparent")
        r3.pack(fill='x', pady=4)
        ctk.CTkLabel(r3, text="💰 Cantidad:", font=FONTS["body"], width=100, anchor='w').pack(side='left')
        self.rev_amount_entry = ctk.CTkEntry(r3, width=100, height=36, font=FONTS["body"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], placeholder_text="0", corner_radius=8)
        self.rev_amount_entry.pack(side='left')
        ctk.CTkLabel(r3, text="€", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side='left', padx=4)
        
        # Distribuir
        self.rev_distribute_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(rev_content, text="Distribuir entre videos del mes", font=FONTS["body"],
            variable=self.rev_distribute_var, fg_color=COLORS["success"], hover_color=COLORS["success_light"]).pack(anchor='w', pady=(10, 0))
        
        # Botones
        btn_frame = ctk.CTkFrame(rev_content, fg_color="transparent")
        btn_frame.pack(fill='x', pady=(14, 0))
        ctk.CTkButton(btn_frame, text="💾 Guardar Ingresos", font=FONTS["body_bold"], width=160, height=42, corner_radius=10,
            fg_color=COLORS["success"], hover_color=COLORS["success_light"],
            command=self.save_channel_revenue).pack(side='left', padx=(0, 10))
        ctk.CTkButton(btn_frame, text="📜 Ver Historial", font=FONTS["body"], width=120, height=42, corner_radius=10,
            fg_color=COLORS["bg_card_alt"], hover_color=COLORS["bg_hover"], border_width=1, border_color=COLORS["border"],
            command=self.show_revenue_history).pack(side='left')
        
        # ═══════════════════════════════════════════════════════════════
        # TIEMPO POR TAREA
        # ═══════════════════════════════════════════════════════════════
        task_card = self._crear_seccion(right, None, "⏱ Tiempo por Tarea", "Distribución del tiempo total", COLORS["warning"])
        task_card.pack(fill='x', pady=(0, 10))
        task_content = ctk.CTkFrame(task_card, fg_color="transparent")
        task_content.pack(fill='x', padx=24, pady=(0, 20))
        
        self.task_stats_frame = ctk.CTkScrollableFrame(task_content, fg_color=COLORS["bg_card_alt"], corner_radius=12, height=120)
        self.task_stats_frame.pack(fill='x')
        
        # ═══════════════════════════════════════════════════════════════
        # VIDEOS PENDIENTES
        # ═══════════════════════════════════════════════════════════════
        pending_card = self._crear_seccion(right, None, "⚠️ Videos sin Ingresos", "Videos de hace +7 días sin ingresos registrados", COLORS["error"])
        pending_card.pack(fill='x', pady=(0, 10))
        pending_content = ctk.CTkFrame(pending_card, fg_color="transparent")
        pending_content.pack(fill='x', padx=24, pady=(0, 20))
        
        self.pending_frame = ctk.CTkScrollableFrame(pending_content, fg_color=COLORS["bg_card_alt"], corner_radius=12, height=100)
        self.pending_frame.pack(fill='x')
    
    def refresh_stats(self):
        """Actualiza todas las estadísticas."""
        current_month = datetime.now().strftime('%Y-%m')
        
        cal = self.data.get('calendar', [])
        month_vids = [v for v in cal if v.get('date', '').startswith(current_month)]
        
        # Cálculos
        time_total = sum(v.get('time_seconds', 0) for v in month_vids)
        costs = sum(float(v.get('cost', 0)) for v in month_vids)
        fixed = sum(c.get('amount', 0) for c in self.data.get('fixed_costs', []))
        total_costs = costs + fixed
        
        # Ingresos
        rev_entries = [r for r in self.data.get('channel_revenue', []) if r.get('month') == current_month]
        if rev_entries:
            rev = sum(r.get('amount', 0) for r in rev_entries)
        else:
            rev = sum(float(v.get('revenue', 0)) for v in month_vids)
        
        profit = rev - total_costs
        roi = (profit / total_costs * 100) if total_costs > 0 else 0
        
        stats_data = [
            ("📹 Videos este mes:", f"{len(month_vids)}", COLORS["text"]), 
            ("⏱ Tiempo total:", f"{time_total//3600}h {(time_total%3600)//60}m", COLORS["text"]),
            ("💸 Costes directos:", f"{costs:.0f}€", COLORS["text"]), 
            ("🔄 Gastos fijos:", f"{fixed:.0f}€", COLORS["text"]),
            ("", "", ""),  # Separador
            ("📊 TOTAL COSTES:", f"{total_costs:.0f}€", COLORS["warning_light"]), 
            ("💰 Ingresos:", f"{rev:.0f}€", COLORS["success"]),
            ("", "", ""),  # Separador
        ]
        
        for w in self.global_stats_frame.winfo_children():
            w.destroy()
        
        for label, val, color in stats_data:
            if label == "":
                ctk.CTkFrame(self.global_stats_frame, height=1, fg_color=COLORS["border"]).pack(fill='x', pady=6)
            else:
                r = ctk.CTkFrame(self.global_stats_frame, fg_color="transparent")
                r.pack(fill='x', pady=3)
                ctk.CTkLabel(r, text=label, font=FONTS["body"]).pack(side='left')
                ctk.CTkLabel(r, text=str(val), font=FONTS["body_bold"], text_color=color).pack(side='right')
        
        # Beneficio destacado
        profit_color = COLORS["success"] if profit >= 0 else COLORS["error"]
        profit_bg = COLORS["success_dim"] if profit >= 0 else COLORS["warning_dim"]
        
        profit_frame = ctk.CTkFrame(self.global_stats_frame, fg_color=profit_bg, corner_radius=12)
        profit_frame.pack(fill='x', pady=10)
        profit_inner = ctk.CTkFrame(profit_frame, fg_color="transparent")
        profit_inner.pack(fill='x', padx=16, pady=12)
        
        ctk.CTkLabel(profit_inner, text="📈 BENEFICIO:", font=FONTS["body_bold"]).pack(side='left')
        ctk.CTkLabel(profit_inner, text=f"{profit:+.0f}€  ({roi:+.0f}% ROI)", font=FONTS["subtitle"], text_color=profit_color).pack(side='right')
        
        # Por canal
        for w in self.channel_stats_frame.winfo_children():
            w.destroy()
        for ch in self.data.get('channels', {}).keys():
            ch_vids = [v for v in month_vids if v.get('channel') == ch]
            ch_rev_entries = [r for r in self.data.get('channel_revenue', []) 
                             if r.get('channel') == ch and r.get('month') == current_month]
            ch_revenue = sum(r.get('amount', 0) for r in ch_rev_entries) if ch_rev_entries else sum(float(v.get('revenue', 0)) for v in ch_vids)
            ch_costs = sum(float(v.get('cost', 0)) for v in ch_vids)
            
            if ch_vids or ch_revenue > 0:
                p = ch_revenue - ch_costs
                r = ctk.CTkFrame(self.channel_stats_frame, fg_color="transparent")
                r.pack(fill='x', padx=10, pady=4)
                ctk.CTkLabel(r, text="", fg_color=self.get_channel_color(ch), width=20, height=20, corner_radius=4).pack(side='left')
                ctk.CTkLabel(r, text=f"  {ch} ({len(ch_vids)} videos)", font=FONTS["body"]).pack(side='left')
                ctk.CTkLabel(r, text=f"{p:+.0f}€", font=FONTS["body_bold"], text_color=COLORS["success"] if p >= 0 else COLORS["error"]).pack(side='right')
        
        # Por tarea
        for w in self.task_stats_frame.winfo_children():
            w.destroy()
        tasks = {}
        for l in self.data.get('time_logs', []):
            t = l.get('task', 'Otro')
            tasks[t] = tasks.get(t, 0) + l.get('seconds', 0)
        
        if not tasks:
            ctk.CTkLabel(self.task_stats_frame, text="Sin datos de tiempo\n\nUsa el cronómetro para trackear", font=FONTS["body"], text_color=COLORS["text_muted"], justify="center").pack(pady=20)
        else:
            for task, secs in sorted(tasks.items(), key=lambda x: -x[1]):
                r = ctk.CTkFrame(self.task_stats_frame, fg_color="transparent")
                r.pack(fill='x', padx=10, pady=3)
                ctk.CTkLabel(r, text=task, font=FONTS["body"]).pack(side='left')
                ctk.CTkLabel(r, text=f"{secs//3600}h {(secs%3600)//60}m", font=FONTS["body_bold"], text_color=COLORS["cyan"]).pack(side='right')
        
        # Pendientes
        for w in self.pending_frame.winfo_children():
            w.destroy()
        pending = []
        for v in cal:
            try:
                date_str = v.get('date', '')[:10]
                if date_str:
                    d = datetime.strptime(date_str, '%Y-%m-%d')
                    if (datetime.now() - d).days >= 7 and float(v.get('revenue', 0)) == 0:
                        pending.append(v)
            except:
                pass
        if not pending:
            ctk.CTkLabel(self.pending_frame, text="✅ ¡Todo al día!\n\nNo hay videos pendientes de actualizar", font=FONTS["body"], text_color=COLORS["success"], justify="center").pack(pady=20)
        else:
            for v in pending[:5]:
                r = ctk.CTkFrame(self.pending_frame, fg_color="transparent", cursor='hand2')
                r.pack(fill='x', padx=10, pady=3)
                ctk.CTkLabel(r, text="", fg_color=self.get_channel_color(v.get('channel', '')), width=16, height=16, corner_radius=4).pack(side='left')
                lbl = ctk.CTkLabel(r, text=f"  {v.get('title', '')[:30]}", font=FONTS["body"])
                lbl.pack(side='left')
                r.bind('<Button-1>', lambda e, ev=v: self.show_event_details(ev))
                lbl.bind('<Button-1>', lambda e, ev=v: self.show_event_details(ev))
            
            if len(pending) > 5:
                ctk.CTkLabel(self.pending_frame, text=f"... y {len(pending) - 5} más", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor='w', pady=(8, 0), padx=10)
    
    def update_rev_info(self, event=None):
        """Actualiza la info de videos para el canal/mes seleccionado"""
        if not hasattr(self, 'rev_channel_combo'):
            return
        channel = self.rev_channel_combo.get()
        month = self.rev_month_entry.get().strip()
        
        if channel and month:
            videos = [v for v in self.data.get('calendar', []) 
                     if v.get('channel') == channel and v.get('date', '').startswith(month)]
            self.rev_info_label.configure(text=f"📹 Videos de '{channel}' en {month}: {len(videos)}")
        else:
            self.rev_info_label.configure(text="")
    
    def save_channel_revenue(self):
        """Guarda ingresos del canal y opcionalmente los distribuye entre videos"""
        channel = self.rev_channel_combo.get()
        platform = self.rev_platform_combo.get()
        month = self.rev_month_entry.get().strip()
        
        if not channel:
            messagebox.showwarning("Aviso", "Selecciona un canal")
            return
        if not platform:
            messagebox.showwarning("Aviso", "Selecciona una plataforma")
            return
        if not month or len(month) != 7:
            messagebox.showwarning("Aviso", "Formato de mes inválido (YYYY-MM)")
            return
        
        try:
            amount = float(self.rev_amount_entry.get() or 0)
        except:
            messagebox.showwarning("Aviso", "Cantidad inválida")
            return
        
        if amount <= 0:
            messagebox.showwarning("Aviso", "Introduce una cantidad mayor que 0")
            return
        
        revenue_entry = {
            'channel': channel,
            'platform': platform,
            'month': month,
            'amount': amount,
            'date_added': datetime.now().isoformat()
        }
        
        existing_idx = None
        for i, entry in enumerate(self.data.get('channel_revenue', [])):
            if (entry.get('channel') == channel and 
                entry.get('platform', 'YouTube') == platform and 
                entry.get('month') == month):
                existing_idx = i
                break
        
        if existing_idx is not None:
            if not messagebox.askyesno("Confirmar", f"Ya existe un registro para {channel} ({platform}) en {month}\n({self.data['channel_revenue'][existing_idx].get('amount', 0)}€)\n\n¿Reemplazar?"):
                return
            self.data['channel_revenue'][existing_idx] = revenue_entry
        else:
            self.data['channel_revenue'].append(revenue_entry)
        
        if self.rev_distribute_var.get():
            videos = [v for v in self.data.get('calendar', []) 
                     if v.get('channel') == channel and v.get('date', '').startswith(month)]
            
            if videos:
                per_video = amount / len(videos)
                for video in videos:
                    for cal_video in self.data['calendar']:
                        if cal_video.get('title') == video.get('title') and cal_video.get('channel') == video.get('channel'):
                            cal_video['revenue'] = str(round(per_video, 2))
                            break
                msg = f"✓ {amount}€ de {platform} guardados para {channel}\n\nDistribuido: {per_video:.2f}€ x {len(videos)} videos"
            else:
                msg = f"✓ {amount}€ de {platform} guardados para {channel}\n\n(Sin videos para distribuir)"
        else:
            msg = f"✓ {amount}€ de {platform} guardados para {channel}\n\n(Total del canal, sin distribuir por video)"
        
        self.save_data()
        self.rev_amount_entry.delete(0, tk.END)
        self.refresh_stats()
        messagebox.showinfo("OK", msg)
    
    def show_revenue_history(self):
        """Muestra historial de ingresos por canal"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Historial Ingresos por Canal")
        dialog.geometry("580x500")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text="💰 Historial de Ingresos por Canal", font=FONTS["subtitle"], fg_color=COLORS["success"], text_color="white").pack(fill='x')
        
        scroll = ctk.CTkScrollableFrame(dialog, fg_color=COLORS["bg_card"], corner_radius=12)
        scroll.pack(fill='both', expand=True, padx=20, pady=15)
        
        revenues = sorted(self.data.get('channel_revenue', []), 
                         key=lambda x: (x.get('month', ''), x.get('channel', '')), reverse=True)
        
        if not revenues:
            ctk.CTkLabel(scroll, text="📭 No hay registros de ingresos\n\nUsa el formulario de la izquierda para añadir ingresos", font=FONTS["body"], text_color=COLORS["text_muted"], justify="center").pack(pady=40)
        else:
            by_month = {}
            for rev in revenues:
                month = rev.get('month', 'Sin fecha')
                if month not in by_month:
                    by_month[month] = []
                by_month[month].append(rev)
            
            for month in sorted(by_month.keys(), reverse=True):
                ctk.CTkLabel(scroll, text=f"📅 {month}", font=FONTS["body_bold"], fg_color=COLORS["bg_medium"], corner_radius=6, text_color=COLORS["info_light"]).pack(fill='x', pady=(14, 8))
                
                month_total = 0
                for rev in by_month[month]:
                    row = ctk.CTkFrame(scroll, fg_color="transparent")
                    row.pack(fill='x', padx=10, pady=3)
                    
                    color = self.get_channel_color(rev.get('channel', ''))
                    ctk.CTkLabel(row, text="", fg_color=color, width=18, height=18, corner_radius=4).pack(side='left')
                    platform = rev.get('platform', 'YouTube')
                    ctk.CTkLabel(row, text=f"  {rev.get('channel', '')} ({platform})", font=FONTS["body"]).pack(side='left')
                    ctk.CTkLabel(row, text=f"{rev.get('amount', 0):.0f}€", font=FONTS["body_bold"], text_color=COLORS["success"]).pack(side='right')
                    month_total += rev.get('amount', 0)
                    
                    def delete_rev(r=rev):
                        if messagebox.askyesno("Confirmar", f"¿Eliminar registro de {r.get('channel')} ({r.get('platform', 'YouTube')}) - {r.get('month')}?"):
                            self.data['channel_revenue'] = [x for x in self.data['channel_revenue'] 
                                                           if not (x.get('channel') == r.get('channel') and 
                                                                  x.get('platform', 'YouTube') == r.get('platform', 'YouTube') and 
                                                                  x.get('month') == r.get('month'))]
                            self.save_data()
                            dialog.destroy()
                            self.show_revenue_history()
                    ctk.CTkButton(row, text="✕", command=delete_rev, fg_color=COLORS["error"], hover_color="#dc2626", width=30, height=26, corner_radius=6).pack(side='right', padx=8)
                
                # Total del mes
                row = ctk.CTkFrame(scroll, fg_color=COLORS["success_dim"], corner_radius=8)
                row.pack(fill='x', padx=10, pady=6)
                ctk.CTkLabel(row, text=f"Total {month}:", font=FONTS["body_bold"], text_color=COLORS["success_light"]).pack(side='left', padx=12, pady=8)
                ctk.CTkLabel(row, text=f"{month_total:.0f}€", font=FONTS["subtitle"], text_color=COLORS["success"]).pack(side='right', padx=12, pady=8)
        
        ctk.CTkButton(dialog, text="Cerrar", command=dialog.destroy, fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"], font=FONTS["body"], corner_radius=10, width=120, height=40).pack(pady=15)
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # ALERTAS
    # ═══════════════════════════════════════════════════════════════════════════════
    
    def check_alerts(self):
        """Verifica alertas de buffer bajo."""
        alerts = []
        for ch_name, ch_data in self.data.get('channels', {}).items():
            buffer = ch_data.get('buffer', 5)
            freq = ch_data.get('freq', 2)
            
            # Contar videos futuros
            today = datetime.now().date()
            future_vids = [v for v in self.data.get('calendar', []) 
                         if v.get('channel') == ch_name and v.get('date', '')[:10] >= str(today)]
            
            weeks_covered = len(future_vids) / freq if freq > 0 else 0
            
            if weeks_covered < 2:
                alerts.append(f"⚠️ {ch_name}: Buffer bajo ({len(future_vids)} videos)")
        
        if alerts:
            self.alert_frame.pack(fill='x', padx=30, pady=(0, 10))
            self.alert_label.configure(text="  |  ".join(alerts))
        else:
            self.alert_frame.pack_forget()
    
    def check_dia_30(self):
        """Muestra recordatorio el día 30 de cada mes."""
        if datetime.now().day == 30:
            current_month = datetime.now().strftime('%Y-%m')
            month_vids = [v for v in self.data.get('calendar', []) if v.get('date', '').startswith(current_month)]
            
            vids_sin_ingresos = [v for v in month_vids if float(v.get('revenue', 0)) == 0]
            
            if vids_sin_ingresos:
                messagebox.showinfo(
                    "📅 Recordatorio del Día 30",
                    f"¡Es día 30! Es buen momento para revisar la rentabilidad del mes.\n\n"
                    f"Tienes {len(vids_sin_ingresos)} videos sin ingresos registrados.\n\n"
                    f"Ve a 📊 ESTADÍSTICAS para añadir los ingresos de tus canales."
                )
        
    def run(self):
        """Solo para modo standalone."""
        if not self.embedded:
            self.root.mainloop()


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA STUD.I.A
# ═══════════════════════════════════════════════════════════════════════════════

def crear_modulo(parent_frame, root):
    """Crea el módulo embebido en STUD.I.A."""
    return ContentTracker(root, embedded=True, parent_frame=parent_frame)


if __name__ == "__main__":
    # Modo standalone
    app = ContentTracker(embedded=False)
    app.run()
