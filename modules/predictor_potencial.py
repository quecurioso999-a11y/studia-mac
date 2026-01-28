#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║               🎯 PREDICTOR DE POTENCIAL VIRAL v3.2                            ║
║           Sistema híbrido: Rápido (local) + Profundo (IA)                     ║
║        ACTUALIZADO: 7+1 FICHAS basado en estudio de 62B views                 ║
║        UI MEJORADA: Guía visual completa para principiantes                   ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import json
import sys
import re
import threading
import queue
from pathlib import Path

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN
# ═══════════════════════════════════════════════════════════════════════════════

BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

try:
    from shared.config import config, get_claude_key, get_deepseek_key
    STANDALONE = False
except ImportError:
    STANDALONE = True
    def get_claude_key(): return None
    def get_deepseek_key(): return None

try:
    from shared.api_client import call_claude_api, call_deepseek_api
except ImportError:
    call_claude_api = None
    call_deepseek_api = None

SHORTS_SCORER_DISPONIBLE = False
try:
    from modules.shorts_scorer import evaluar_short_rapido
    SHORTS_SCORER_DISPONIBLE = True
except ImportError:
    pass  # shorts_scorer es opcional

VERSION = "3.2.0"

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN VISUAL - ALTO CONTRASTE + GUÍA VISUAL (Estilo Thumbnails)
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
    
    # Acento principal - Violeta vibrante
    "primary": "#6366f1",
    "primary_hover": "#818cf8",
    "primary_dim": "#312e81",
    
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
    "purple_dim": "#4c1d95",
    
    # Colores adicionales para fichas
    "cyan": "#00d4ff",
    "green": "#22c55e",
    "yellow": "#f59e0b",
    "orange": "#f97316",
    "red": "#ef4444",
    "pink": "#ec4899",
    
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
# PROMPT - 7+1 FICHAS (PARTE TÉCNICA - SIN CAMBIOS)
# ═══════════════════════════════════════════════════════════════════════════════

PROMPT_SHORTS = '''Eres un experto en viralidad de Shorts basado en:
- Estudio Paddy Galloway (3.3B views)
- Estudio Richard_YTS / 1of10.com (62B views, 323K videos analizados)

Analiza este SHORT usando el SISTEMA DE 7+1 FICHAS:

TÍTULO: {titulo}
NICHO: {nicho}
GUIÓN:
{guion}

═══════════════════════════════════════════════════════════════════════════════
ANALIZA LAS 7+1 FICHAS (INCLUYE VALIDACIÓN TÍTULO 62B):
═══════════════════════════════════════════════════════════════════════════════

⭐ FICHA 0 - TÍTULO 62B [NUEVA - CRÍTICA]:
Basado en 323,000 videos y 62 BILLONES de views:
- ¿Tiene ≤6 palabras? (óptimo: 5 palabras = 65K views, 10+ = -35%)
- ¿Tiene ≤30 caracteres? (óptimo = +60% views vs 70 chars)
- ¿Evita números? (-11% views, excepto $X vs $Y)
- ¿Sentimiento negativo/controversial? (+22% vs positivo)
- ¿Usa emoción top 3? (Joy/Controversy/Anger = +20-30%)
- Score título 62B (0-100)

FICHA 1 - HOOK (0-3 seg) [CRÍTICA]:
- ¿Hook POSITIVO (curiosidad/revelación) o NEGATIVO (crítica/error)?
- Hooks negativos como "X no sabe", "El error de", "Lo peor" = FLOP
- Capture rate esperado (70-95%)

FICHA 2 - RETENTION [CRÍTICA]:
- ¿Hay cebo nuevo cada 8-10 segundos?
- ¿Progresión ascendente de impacto?
- ¿Hay relleno? ("básicamente", "la cosa es que", "resulta que")
- ¿Hay open loop que cierra al final?
- Retention esperada (70-95%)

FICHA 3 - ENGAGEMENT:
- ¿Qué categoría? (power_scaling, ranking, injusticia, teoria, revelacion, critica, educativo, humor)
- ¿Hay triggers de engagement al final?
- Comentarios esperados

FICHA 4 - LOOP/REPLAY:
- ¿Hay giro/revelación sorpresa al final?
- ¿El final conecta con el inicio?
- Replay rate potencial

FICHA 5 - FORMATO:
- ¿Duración óptima para el tipo de contenido?
- ¿Velocidad de palabras correcta? (2.5-3.0 p/s)

FICHA 6 - ORIGINALIDAD:
- ¿Tiene ángulo único vs competencia?
- ¿Hay datos exclusivos?

FICHA 7 - ESTRUCTURA:
- ¿Narrativa completa? (hook-desarrollo-clímax-cierre)
- ¿Sin introducciones innecesarias?

═══════════════════════════════════════════════════════════════════════════════
DATOS CLAVE 62B PARA TU ANÁLISIS:
═══════════════════════════════════════════════════════════════════════════════

EMOCIONES (por median views):
1. Joy/Funny: 61,381 | 2. Controversy: 55,469 | 3. Anger: 53,586
4. Fear: 45,531 | 5. Nostalgia: 44,222 | 6. Curiosity: 41,597
7. Relatable: 41,257 | 8. Sad: 39,237 | 9. Desire: 30,867 (EVITAR)

SENTIMIENTO TÍTULO:
- Negativo: 52,529 views (+22%)
- Neutral: 46,147 views
- Positivo: 43,154 views (PEOR excepto en Movies/TV)

═══════════════════════════════════════════════════════════════════════════════

RESPONDE SOLO CON ESTE JSON (sin texto adicional):
```json
{{
  "f0_titulo_62b": {{
    "pasa": true/false,
    "palabras": 5,
    "caracteres": 28,
    "tiene_numero": false,
    "sentimiento": "negativo/neutral/positivo",
    "emocion_detectada": "joy/controversy/anger/etc",
    "score": 85,
    "issues": ["lista de problemas si hay"],
    "titulo_mejorado": "Versión optimizada del título si score <80"
  }},
  "f1_hook": {{"pasa": true/false, "tipo": "POS/NEG", "capture": 85, "detalle": "..."}},
  "f2_retention": {{"pasa": true/false, "cebos": 6, "retention": 88, "relleno": false, "open_loop": true, "detalle": "..."}},
  "f3_engagement": {{"pasa": true/false, "categoria": "ranking", "comentarios": [300, 600], "triggers": true}},
  "f4_loop": {{"pasa": true/false, "giro_final": true, "replay_potencial": 12}},
  "f5_formato": {{"pasa": true/false, "duracion_ok": true, "velocidad_ok": true}},
  "f6_originalidad": {{"pasa": true/false, "angulo_unico": true}},
  "f7_estructura": {{"pasa": true/false, "narrativa_completa": true}},
  "fichas_pasadas": 7,
  "resultado": "VIRAL/SOLID-VIRAL/SOLID/AVERAGE/BAJO/FLOP",
  "views": [400000, 700000],
  "sugerencias": ["sugerencia 1", "sugerencia 2"],
  "hook_alternativo": "Hook mejorado si el actual es malo"
}}
```'''


# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL - UI MEJORADA
# ═══════════════════════════════════════════════════════════════════════════════

class PredictorPotencialGUI:
    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame or root
        
        if not embedded:
            ctk.set_appearance_mode("dark")
            self.root.title(f"🎯 Predictor de Potencial Viral v{VERSION} - STUD.I.A")
            self.root.geometry("1200x900")
            self.root.configure(fg_color=COLORS["bg_dark"])
        
        self.log_queue = queue.Queue()
        self.crear_ui()
        self.check_logs()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # COMPONENTES UI REUTILIZABLES
    # ═══════════════════════════════════════════════════════════════════════════
    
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
            ctk.CTkLabel(text_frame, text=descripcion, font=FONTS["body"], text_color=COLORS["text_secondary"], anchor="w", wraplength=700).pack(fill="x", pady=(6, 0))
        
        return card
    
    def _crear_boton_accion(self, parent, texto, comando, principal=True, icono=None):
        """Crea un botón de acción GRANDE y VISIBLE."""
        if principal:
            btn = ctk.CTkButton(
                parent,
                text=f"{icono}  {texto}" if icono else texto,
                font=FONTS["body_bold"],
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                corner_radius=12,
                height=48,
                width=200,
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
                width=160,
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
    # CREAR UI PRINCIPAL
    # ═══════════════════════════════════════════════════════════════════════════
    
    def crear_ui(self):
        """Crea la interfaz visual moderna con tabs explicativos."""
        container = self.parent_frame if self.embedded else self.root
        
        self.main_frame = ctk.CTkFrame(container, fg_color=COLORS["bg_dark"])
        self.main_frame.pack(fill="both", expand=True)
        
        # ═══════════════════════════════════════════════════════════════
        # HEADER CON FLUJO VISUAL
        # ═══════════════════════════════════════════════════════════════
        header = ctk.CTkFrame(self.main_frame, fg_color=COLORS["bg_medium"], corner_radius=0)
        header.pack(fill="x")
        
        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="x", padx=30, pady=15)
        
        # Título principal
        title_frame = ctk.CTkFrame(header_content, fg_color="transparent")
        title_frame.pack(side="left")

        ctk.CTkLabel(
            title_frame,
            text="PASO 2: Evaluar Guion",
            font=FONTS["title"],
            text_color="#FFFFFF"
        ).pack(side="left")

        ctk.CTkLabel(
            title_frame,
            text=f"v{VERSION}",
            font=FONTS["tiny"],
            text_color=COLORS["primary"]
        ).pack(side="left", padx=10)
        
        # Indicador de flujo con números grandes
        flow_frame = ctk.CTkFrame(header_content, fg_color=COLORS["bg_card"], corner_radius=12)
        flow_frame.pack(side="right", pady=5)
        flow_inner = ctk.CTkFrame(flow_frame, fg_color="transparent")
        flow_inner.pack(padx=20, pady=12)
        
        steps = [
            ("1", "Configurar", COLORS["info"]),
            ("2", "Escribir", COLORS["success"]),
            ("3", "Evaluar", COLORS["warning"]),
            ("4", "Mejorar", COLORS["purple"])
        ]
        
        for i, (num, label, color) in enumerate(steps):
            step_frame = ctk.CTkFrame(flow_inner, fg_color="transparent")
            step_frame.pack(side="left", padx=(0, 20) if i < 3 else 0)
            
            # Círculo con número
            circle = ctk.CTkFrame(step_frame, width=32, height=32, corner_radius=16, fg_color=color)
            circle.pack(side="left", padx=(0, 8))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=num, font=FONTS["body_bold"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
            
            ctk.CTkLabel(step_frame, text=label, font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
            
            if i < 3:
                ctk.CTkLabel(flow_inner, text="→", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=10)
        
        # ═══════════════════════════════════════════════════════════════
        # GUIA DE FLUJO DE TRABAJO
        # ═══════════════════════════════════════════════════════════════
        flujo_frame = ctk.CTkFrame(self.main_frame, fg_color=COLORS["info_dim"], corner_radius=12, border_width=1, border_color=COLORS["info"])
        flujo_frame.pack(fill="x", padx=30, pady=(10, 0))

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

        # Paso 2 - Evaluar Guion (ACTUAL)
        paso2 = ctk.CTkFrame(flujo_inner, fg_color=COLORS["success"], corner_radius=8)
        paso2.pack(side="left", padx=5)
        ctk.CTkLabel(paso2, text="2. Evaluar Guion (AQUI ESTAS)", font=FONTS["body_bold"], text_color="#FFFFFF").pack(padx=12, pady=6)

        ctk.CTkLabel(flujo_inner, text="->", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(side="left", padx=8)

        # Paso 3 - Mi Historial
        paso3 = ctk.CTkFrame(flujo_inner, fg_color=COLORS["bg_card"], corner_radius=8)
        paso3.pack(side="left", padx=5)
        ctk.CTkLabel(paso3, text="3. Mi Historial", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(padx=12, pady=6)

        # ═══════════════════════════════════════════════════════════════
        # TABVIEW
        # ═══════════════════════════════════════════════════════════════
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
        self.tabview.pack(fill="both", expand=True, padx=30, pady=(10, 20))
        
        # Tabs
        self.tabview.add("🚀 Empezar")
        self.tabview.add("📝 Evaluar")
        self.tabview.add("📊 Resultado")
        
        self._crear_tab_empezar()
        self._crear_tab_evaluar()
        self._crear_tab_resultado()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB EMPEZAR - GUÍA COMPLETA PARA PRINCIPIANTES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_empezar(self):
        """Tab de inicio con guía clara y ALTO CONTRASTE."""
        tab = self.tabview.tab("🚀 Empezar")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título principal GRANDE
        ctk.CTkLabel(
            scroll,
            text="🎯 ¿Qué es el Predictor de Potencial Viral?",
            font=("Segoe UI", 28, "bold"),
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(10, 8))
        
        ctk.CTkLabel(
            scroll,
            text="Esta herramienta analiza tu guión y título ANTES de grabar para predecir si tu Short será viral.",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
            wraplength=900
        ).pack(anchor="w", pady=(0, 24))
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 1: ¿QUÉ NECESITAS? - CYAN
        # ═══════════════════════════════════════════════════════════════
        card1 = self._crear_seccion(scroll, "1", "¿Qué necesitas para usar esta herramienta?", "Solo 3 cosas antes de empezar", COLORS["info"])
        card1.pack(fill="x", pady=(0, 16))
        
        content1 = ctk.CTkFrame(card1, fg_color="transparent")
        content1.pack(fill="x", padx=24, pady=(0, 24))
        
        requisitos = [
            ("📝", "Tu GUIÓN", "El texto completo de lo que vas a decir en el Short", COLORS["info_light"]),
            ("🏷️", "Tu TÍTULO", "El título que pondrás al video (muy importante)", COLORS["success_light"]),
            ("🎯", "Tu NICHO", "Ej: Fútbol, Fitness, Cocina, Gaming...", COLORS["warning_light"]),
        ]
        
        for icono, titulo_req, desc, color in requisitos:
            req_frame = ctk.CTkFrame(content1, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=color)
            req_frame.pack(fill="x", pady=6)
            req_inner = ctk.CTkFrame(req_frame, fg_color="transparent")
            req_inner.pack(fill="x", padx=20, pady=16)
            
            ctk.CTkLabel(req_inner, text=icono, font=("Segoe UI", 24)).pack(side="left", padx=(0, 16))
            
            text_f = ctk.CTkFrame(req_inner, fg_color="transparent")
            text_f.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(text_f, text=titulo_req, font=FONTS["body_bold"], text_color=color).pack(anchor="w")
            ctk.CTkLabel(text_f, text=desc, font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        
        self._crear_tip(content1, "Si aún no tienes guión, escribe primero tu idea general - el sistema te ayudará a mejorarlo", "info").pack(fill="x", pady=(12, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 2: SISTEMA 7+1 FICHAS - VERDE
        # ═══════════════════════════════════════════════════════════════
        card2 = self._crear_seccion(scroll, "2", "Sistema de Evaluación", "Analiza los aspectos clave de tu contenido", COLORS["success"])
        card2.pack(fill="x", pady=(0, 16))
        
        content2 = ctk.CTkFrame(card2, fg_color="transparent")
        content2.pack(fill="x", padx=24, pady=(0, 24))
        
        ctk.CTkLabel(content2, text="El sistema evalúa 8 aspectos críticos de tu contenido:", font=FONTS["body"], text_color="#FFFFFF").pack(anchor="w", pady=(0, 16))
        
        # Grid de fichas
        fichas_frame = ctk.CTkFrame(content2, fg_color="transparent")
        fichas_frame.pack(fill="x")
        
        fichas = [
            ("⭐", "TÍTULO", "Longitud, palabras, sentimiento", COLORS["warning"], True),
            ("🎣", "HOOK", "Los primeros 3 segundos críticos", COLORS["error"], True),
            ("📈", "RETENCIÓN", "Mantener la atención todo el video", COLORS["error"], True),
            ("💬", "ENGAGEMENT", "Generar comentarios y shares", COLORS["purple"], False),
            ("🔄", "REPLAY", "Hacer que vuelvan a verlo", COLORS["info"], False),
            ("⏱️", "FORMATO", "Duración y velocidad óptimas", COLORS["cyan"], False),
            ("💎", "ORIGINALIDAD", "Ángulo único vs competencia", COLORS["pink"], False),
            ("📐", "ESTRUCTURA", "Narrativa completa", COLORS["success"], False),
        ]
        
        # Crear 2 columnas
        left_col = ctk.CTkFrame(fichas_frame, fg_color="transparent")
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        right_col = ctk.CTkFrame(fichas_frame, fg_color="transparent")
        right_col.pack(side="left", fill="both", expand=True, padx=(10, 0))
        
        for i, (codigo, nombre, desc, color, critica) in enumerate(fichas):
            parent_col = left_col if i < 4 else right_col
            
            ficha_card = ctk.CTkFrame(parent_col, fg_color=COLORS["bg_card_alt"], corner_radius=10, border_width=2 if critica else 1, border_color=color if critica else COLORS["border"])
            ficha_card.pack(fill="x", pady=4)
            
            ficha_inner = ctk.CTkFrame(ficha_card, fg_color="transparent")
            ficha_inner.pack(fill="x", padx=16, pady=12)
            
            # Badge del código
            badge = ctk.CTkFrame(ficha_inner, fg_color=color, corner_radius=6)
            badge.pack(side="left", padx=(0, 12))
            ctk.CTkLabel(badge, text=codigo, font=FONTS["small"], text_color="#FFFFFF").pack(padx=10, pady=4)
            
            text_f = ctk.CTkFrame(ficha_inner, fg_color="transparent")
            text_f.pack(side="left", fill="x", expand=True)
            
            nombre_text = f"{nombre} {'🔥' if critica else ''}"
            ctk.CTkLabel(text_f, text=nombre_text, font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w")
            ctk.CTkLabel(text_f, text=desc, font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="w")
        
        # Leyenda
        legend_frame = ctk.CTkFrame(content2, fg_color=COLORS["bg_card_alt"], corner_radius=10)
        legend_frame.pack(fill="x", pady=(16, 0))
        ctk.CTkLabel(legend_frame, text="🔥 = Aspectos CRÍTICOS - Si fallan, el Short probablemente no funcione", font=FONTS["small"], text_color=COLORS["warning_light"]).pack(padx=20, pady=12)
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 3: MODOS DE ANÁLISIS - NARANJA
        # ═══════════════════════════════════════════════════════════════
        card3 = self._crear_seccion(scroll, "3", "Elige tu modo de análisis", "Dos formas de evaluar tu contenido", COLORS["warning"])
        card3.pack(fill="x", pady=(0, 16))
        
        content3 = ctk.CTkFrame(card3, fg_color="transparent")
        content3.pack(fill="x", padx=24, pady=(0, 24))
        
        # Modo Rápido
        rapido_card = ctk.CTkFrame(content3, fg_color=COLORS["success_dim"], corner_radius=12, border_width=2, border_color=COLORS["success"])
        rapido_card.pack(fill="x", pady=6)
        rapido_inner = ctk.CTkFrame(rapido_card, fg_color="transparent")
        rapido_inner.pack(fill="x", padx=20, pady=16)
        
        ctk.CTkLabel(rapido_inner, text="⚡ MODO RÁPIDO (Local)", font=FONTS["subtitle"], text_color=COLORS["success_light"]).pack(anchor="w")
        ctk.CTkLabel(rapido_inner, text="• Análisis instantáneo sin usar internet", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(8, 0))
        ctk.CTkLabel(rapido_inner, text="• Ideal para iterar rápido sobre ideas", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        ctk.CTkLabel(rapido_inner, text="• Requiere el módulo shorts_scorer.py", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 0))
        
        # Modo Profundo
        profundo_card = ctk.CTkFrame(content3, fg_color=COLORS["purple_dim"], corner_radius=12, border_width=2, border_color=COLORS["purple"])
        profundo_card.pack(fill="x", pady=6)
        profundo_inner = ctk.CTkFrame(profundo_card, fg_color="transparent")
        profundo_inner.pack(fill="x", padx=20, pady=16)
        
        ctk.CTkLabel(profundo_inner, text="🧠 MODO PROFUNDO (IA)", font=FONTS["subtitle"], text_color=COLORS["purple"]).pack(anchor="w")
        ctk.CTkLabel(profundo_inner, text="• Análisis detallado con Claude/DeepSeek", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(8, 0))
        ctk.CTkLabel(profundo_inner, text="• Sugerencias específicas y hook alternativo", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        ctk.CTkLabel(profundo_inner, text="• Requiere API key en Ajustes (o copia el prompt a Claude.ai)", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 4: DATOS 62B - PÚRPURA
        # ═══════════════════════════════════════════════════════════════
        card4 = self._crear_seccion(scroll, None, "📊 Tips para mejor rendimiento", "Recomendaciones basadas en lo que mejor funciona", COLORS["purple"])
        card4.pack(fill="x", pady=(0, 16))
        
        content4 = ctk.CTkFrame(card4, fg_color="transparent")
        content4.pack(fill="x", padx=24, pady=(0, 24))
        
        datos_grid = ctk.CTkFrame(content4, fg_color="transparent")
        datos_grid.pack(fill="x")
        
        datos = [
            ("🏷️ TÍTULO", "Corto y directo funciona mejor (máx 6 palabras)", COLORS["warning"], COLORS["warning_light"]),
            ("😠 SENTIMIENTO", "Los títulos controversiales generan más clicks", COLORS["error"], COLORS["error_light"]),
            ("😂 EMOCIONES", "Humor, controversia y sorpresa funcionan bien", COLORS["success"], COLORS["success_light"]),
            ("🚫 EVITAR", "Títulos genéricos y demasiado positivos", COLORS["error"], COLORS["error_light"]),
        ]
        
        for etiqueta, valor, bg_color, text_color in datos:
            row = ctk.CTkFrame(datos_grid, fg_color="transparent")
            row.pack(fill="x", pady=8)
            
            badge = ctk.CTkFrame(row, fg_color=bg_color, corner_radius=8)
            badge.pack(side="left")
            ctk.CTkLabel(badge, text=etiqueta, font=FONTS["body_bold"], text_color="#FFFFFF").pack(padx=16, pady=10)
            
            ctk.CTkLabel(row, text=valor, font=FONTS["body"], text_color="#FFFFFF").pack(side="left", padx=20)
        
        # ═══════════════════════════════════════════════════════════════
        # BOTÓN PARA IR A EVALUAR
        # ═══════════════════════════════════════════════════════════════
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(20, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="🚀  ¡EMPEZAR A EVALUAR!",
            font=("Segoe UI", 16, "bold"),
            fg_color=COLORS["success"],
            hover_color=COLORS["success_light"],
            corner_radius=12,
            height=56,
            command=lambda: self.tabview.set("📝 Evaluar")
        ).pack(fill="x")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB EVALUAR - INPUTS Y CONFIGURACIÓN
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_evaluar(self):
        """Tab para evaluar con inputs claros."""
        tab = self.tabview.tab("📝 Evaluar")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título
        ctk.CTkLabel(scroll, text="📝 Evalúa tu Short antes de grabarlo", font=("Segoe UI", 28, "bold"), text_color="#FFFFFF").pack(anchor="w", pady=(10, 24))
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 1: CONFIGURACIÓN - CYAN
        # ═══════════════════════════════════════════════════════════════
        card1 = self._crear_seccion(scroll, 1, "Configura el análisis", "Selecciona el tipo de contenido y modo de evaluación", COLORS["info"])
        card1.pack(fill="x", pady=(0, 16))
        
        config_content = ctk.CTkFrame(card1, fg_color="transparent")
        config_content.pack(fill="x", padx=24, pady=(0, 24))
        
        # Tipo de contenido
        tipo_frame = ctk.CTkFrame(config_content, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        tipo_frame.pack(fill="x", pady=(0, 12))
        tipo_inner = ctk.CTkFrame(tipo_frame, fg_color="transparent")
        tipo_inner.pack(fill="x", padx=20, pady=16)
        
        ctk.CTkLabel(tipo_inner, text="📱 Tipo de contenido:", font=FONTS["body_bold"], text_color="#FFFFFF").pack(side="left", padx=(0, 20))
        
        self.tipo_var = tk.StringVar(value="SHORT")
        
        ctk.CTkRadioButton(
            tipo_inner,
            text="📱 SHORT (< 60 seg)",
            variable=self.tipo_var,
            value="SHORT",
            font=FONTS["body"],
            text_color=COLORS["text"],
            fg_color=COLORS["success"],
            hover_color=COLORS["success_light"]
        ).pack(side="left", padx=(0, 30))
        
        ctk.CTkRadioButton(
            tipo_inner,
            text="📺 VIDEO LARGO (> 1 min)",
            variable=self.tipo_var,
            value="LARGO",
            font=FONTS["body"],
            text_color=COLORS["text"],
            fg_color=COLORS["warning"],
            hover_color=COLORS["warning_light"]
        ).pack(side="left")
        
        # Modo de análisis
        modo_frame = ctk.CTkFrame(config_content, fg_color=COLORS["bg_card_alt"], corner_radius=12)
        modo_frame.pack(fill="x")
        modo_inner = ctk.CTkFrame(modo_frame, fg_color="transparent")
        modo_inner.pack(fill="x", padx=20, pady=16)
        
        ctk.CTkLabel(modo_inner, text="🔍 Modo de análisis:", font=FONTS["body_bold"], text_color="#FFFFFF").pack(side="left", padx=(0, 20))
        
        self.modo_var = tk.StringVar(value="PROFUNDO")
        
        ctk.CTkRadioButton(
            modo_inner,
            text="⚡ Rápido (Local)",
            variable=self.modo_var,
            value="RAPIDO",
            font=FONTS["body"],
            text_color=COLORS["text"],
            fg_color=COLORS["info"],
            hover_color=COLORS["info_light"]
        ).pack(side="left", padx=(0, 30))
        
        ctk.CTkRadioButton(
            modo_inner,
            text="🧠 Profundo (IA)",
            variable=self.modo_var,
            value="PROFUNDO",
            font=FONTS["body"],
            text_color=COLORS["text"],
            fg_color=COLORS["purple"],
            hover_color=COLORS["primary_hover"]
        ).pack(side="left")
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 2: NICHO - VERDE
        # ═══════════════════════════════════════════════════════════════
        card2 = self._crear_seccion(scroll, 2, "¿Cuál es tu nicho?", "El tema principal de tu contenido", COLORS["success"])
        card2.pack(fill="x", pady=(0, 16))
        
        nicho_content = ctk.CTkFrame(card2, fg_color="transparent")
        nicho_content.pack(fill="x", padx=24, pady=(0, 24))
        
        self.nicho = ctk.CTkEntry(
            nicho_content,
            height=50,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["success"],
            border_width=2,
            text_color="#FFFFFF",
            corner_radius=12,
            placeholder_text="Ej: Fútbol, Cocina, Gaming, Fitness, Finanzas, Tecnología..."
        )
        self.nicho.pack(fill="x")
        
        self._crear_tip(nicho_content, "El nicho ayuda a calibrar las expectativas - un Short de cocina tiene métricas diferentes a uno de gaming", "success").pack(fill="x", pady=(12, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 3: TÍTULO - NARANJA
        # ═══════════════════════════════════════════════════════════════
        card3 = self._crear_seccion(scroll, 3, "Escribe tu título", "El título que usarás en el video (CRÍTICO para el CTR)", COLORS["warning"])
        card3.pack(fill="x", pady=(0, 16))
        
        titulo_content = ctk.CTkFrame(card3, fg_color="transparent")
        titulo_content.pack(fill="x", padx=24, pady=(0, 24))
        
        self.titulo = ctk.CTkEntry(
            titulo_content,
            height=50,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["warning"],
            border_width=2,
            text_color="#FFFFFF",
            corner_radius=12,
            placeholder_text="Ej: Por qué NUNCA deberías hacer esto..."
        )
        self.titulo.pack(fill="x")
        
        # Tips de título
        tips_titulo = ctk.CTkFrame(titulo_content, fg_color=COLORS["bg_card_alt"], corner_radius=10)
        tips_titulo.pack(fill="x", pady=(12, 0))
        tips_inner = ctk.CTkFrame(tips_titulo, fg_color="transparent")
        tips_inner.pack(fill="x", padx=16, pady=12)
        
        ctk.CTkLabel(tips_inner, text="📊 Recomendaciones:", font=FONTS["body_bold"], text_color=COLORS["warning_light"]).pack(anchor="w")
        ctk.CTkLabel(tips_inner, text="• Máximo 6 palabras y 30 caracteres = +60% views", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(4, 0))
        ctk.CTkLabel(tips_inner, text="• Sentimiento negativo/controversial = +22% views", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        ctk.CTkLabel(tips_inner, text="• Evita números (excepto $X vs $Y)", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 4: GUIÓN - PÚRPURA
        # ═══════════════════════════════════════════════════════════════
        card4 = self._crear_seccion(scroll, 4, "Pega tu guión completo", "El texto completo de lo que dirás en el Short", COLORS["purple"])
        card4.pack(fill="x", pady=(0, 16))
        
        guion_content = ctk.CTkFrame(card4, fg_color="transparent")
        guion_content.pack(fill="x", padx=24, pady=(0, 24))
        
        guion_frame = ctk.CTkFrame(
            guion_content,
            fg_color=COLORS["bg_input"],
            corner_radius=12,
            border_width=2,
            border_color=COLORS["purple"]
        )
        guion_frame.pack(fill="x")
        
        self.guion = tk.Text(
            guion_frame,
            height=8,
            bg=COLORS["bg_input"],
            fg=COLORS["text"],
            font=("Segoe UI", 13),
            borderwidth=0,
            highlightthickness=0,
            wrap="word",
            insertbackground=COLORS["text"]
        )
        self.guion.pack(fill="both", expand=True, padx=12, pady=12)
        
        self._crear_tip(guion_content, "Incluye TODO el guión - el sistema analiza hook (primeros 3 seg), cebos de retention, estructura y más", "info").pack(fill="x", pady=(12, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # BOTONES DE ACCIÓN
        # ═══════════════════════════════════════════════════════════════
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(20, 10))
        
        self.btn_evaluar = ctk.CTkButton(
            btn_frame,
            text="🎯  EVALUAR POTENCIAL VIRAL",
            font=("Segoe UI", 16, "bold"),
            fg_color=COLORS["success"],
            hover_color="#16a34a",
            corner_radius=12,
            height=56,
            command=self.evaluar
        )
        self.btn_evaluar.pack(side="left", fill="x", expand=True, padx=(0, 12))
        
        ctk.CTkButton(
            btn_frame,
            text="📋 Copiar Prompt",
            font=FONTS["body_bold"],
            fg_color=COLORS["purple"],
            hover_color=COLORS["primary_hover"],
            corner_radius=12,
            height=56,
            width=160,
            command=self.copiar_prompt
        ).pack(side="left", padx=(0, 12))
        
        ctk.CTkButton(
            btn_frame,
            text="🗑️ Limpiar",
            font=FONTS["body"],
            fg_color=COLORS["bg_card"],
            hover_color=COLORS["bg_hover"],
            corner_radius=12,
            height=56,
            width=120,
            command=self.limpiar
        ).pack(side="right")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB RESULTADO
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_resultado(self):
        """Tab para mostrar resultados."""
        tab = self.tabview.tab("📊 Resultado")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título
        ctk.CTkLabel(scroll, text="📊 Resultado del Análisis", font=("Segoe UI", 28, "bold"), text_color="#FFFFFF").pack(anchor="w", pady=(10, 24))
        
        # Indicador principal
        indicador_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=16, border_width=2, border_color=COLORS["border"])
        indicador_frame.pack(fill="x", pady=(0, 20))
        
        ind_content = ctk.CTkFrame(indicador_frame, fg_color="transparent")
        ind_content.pack(padx=30, pady=24)
        
        self.lbl_emoji = ctk.CTkLabel(ind_content, text="—", font=("Segoe UI", 48, "bold"), text_color=COLORS["text_muted"])
        self.lbl_emoji.pack(side="left", padx=(0, 24))
        
        res_text_frame = ctk.CTkFrame(ind_content, fg_color="transparent")
        res_text_frame.pack(side="left")
        
        self.lbl_res = ctk.CTkLabel(res_text_frame, text="Introduce datos y evalúa", font=FONTS["subtitle"], text_color=COLORS["text_muted"])
        self.lbl_res.pack(anchor="w")
        
        ctk.CTkLabel(res_text_frame, text="El resultado aparecerá aquí después de evaluar", font=FONTS["small"], text_color=COLORS["text_dim"]).pack(anchor="w", pady=(4, 0))
        
        # Área de resultado detallado
        resultado_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        resultado_card.pack(fill="both", expand=True)
        
        resultado_header = ctk.CTkFrame(resultado_card, fg_color="transparent")
        resultado_header.pack(fill="x", padx=24, pady=(20, 12))
        ctk.CTkLabel(resultado_header, text="📋 Análisis detallado", font=FONTS["subtitle"], text_color="#FFFFFF").pack(anchor="w")
        
        resultado_content = ctk.CTkFrame(resultado_card, fg_color="transparent")
        resultado_content.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        
        resultado_frame = ctk.CTkFrame(
            resultado_content,
            fg_color=COLORS["bg_input"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"]
        )
        resultado_frame.pack(fill="both", expand=True)
        
        self.resultado = tk.Text(
            resultado_frame,
            height=18,
            bg=COLORS["bg_input"],
            fg=COLORS["text"],
            font=("Consolas", 12),
            borderwidth=0,
            highlightthickness=0,
            wrap="word"
        )
        self.resultado.pack(fill="both", expand=True, padx=12, pady=12)
        
        # Texto inicial
        self.resultado.insert("end", "🎯 Introduce título y guión en la pestaña 'Evaluar' para analizar el potencial viral\n\n")
        self.resultado.insert("end", "El sistema analizará estos aspectos:\n\n")
        self.resultado.insert("end", "  ⭐ Título (longitud, sentimiento)\n")
        self.resultado.insert("end", "  🎣 Hook (primeros 3 segundos)\n")
        self.resultado.insert("end", "  📈 Retención (mantener atención)\n")
        self.resultado.insert("end", "  💬 Engagement (comentarios)\n")
        self.resultado.insert("end", "  🔄 Replay (ver de nuevo)\n")
        self.resultado.insert("end", "  ⏱️ Formato (duración/velocidad)\n")
        self.resultado.insert("end", "  💎 Originalidad (ángulo único)\n")
        self.resultado.insert("end", "  📐 Estructura (narrativa completa)\n")
        self.resultado.insert("end", "\n💡 Tip: Título, Hook y Retención son CRÍTICOS - si fallan, el Short probablemente no funcione")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # LÓGICA DE EVALUACIÓN (SIN CAMBIOS - PARTE TÉCNICA INTACTA)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def check_logs(self):
        """Procesa cola de logs."""
        while not self.log_queue.empty():
            msg = self.log_queue.get()
            self.resultado.insert("end", msg + "\n")
            self.resultado.see("end")
        self.root.after(100, self.check_logs)
    
    def evaluar(self):
        titulo = self.titulo.get().strip()
        guion = self.guion.get("1.0", tk.END).strip()
        nicho = self.nicho.get().strip() or "General"
        tipo = self.tipo_var.get()
        modo = self.modo_var.get()

        # Validacion: tanto titulo como guion deben tener contenido
        if not titulo:
            messagebox.showwarning(
                "Titulo requerido",
                "El titulo es obligatorio para evaluar el potencial viral.\n\nEscribe el titulo que usaras en tu video."
            )
            return

        if not guion:
            messagebox.showwarning(
                "Guion requerido",
                "El guion es obligatorio para evaluar el potencial viral.\n\nPega el texto completo de lo que diras en el Short."
            )
            return

        # Validacion de longitud minima
        if len(titulo) < 5:
            messagebox.showwarning(
                "Titulo muy corto",
                f"El titulo debe tener al menos 5 caracteres.\n\nActualmente tiene {len(titulo)} caracteres."
            )
            return

        if len(guion) < 20:
            messagebox.showwarning(
                "Guion muy corto",
                f"El guion debe tener al menos 20 caracteres para un analisis efectivo.\n\nActualmente tiene {len(guion)} caracteres."
            )
            return
        
        # Cambiar a pestaña resultado
        self.tabview.set("📊 Resultado")
        
        if tipo == "SHORT":
            if modo == "RAPIDO":
                self.evaluar_rapido(titulo, guion, nicho)
            else:
                self.evaluar_profundo(titulo, guion, nicho)
        else:
            self.evaluar_largo(titulo, guion, nicho)
    
    def evaluar_rapido(self, titulo, guion, nicho):
        if not SHORTS_SCORER_DISPONIBLE:
            messagebox.showinfo("Info", "shorts_scorer.py no disponible.\nUsa modo Profundo o copia a modules/")
            return
        self.resultado.delete("1.0", tk.END)
        self.resultado.insert("1.0", "⏳ Analizando localmente con 7 fichas...")
        self.root.update()
        try:
            r = evaluar_short_rapido(guion, titulo, nicho)
            self.mostrar_short(r, "LOCAL")
        except Exception as e:
            self.resultado.delete("1.0", tk.END)
            self.resultado.insert("1.0", f"❌ Error: {e}")
    
    def evaluar_profundo(self, titulo, guion, nicho):
        prompt = PROMPT_SHORTS.format(titulo=titulo, nicho=nicho, guion=guion)
        claude_key = get_claude_key()
        deepseek_key = get_deepseek_key()
        
        if not claude_key and not deepseek_key:
            self.root.clipboard_clear()
            self.root.clipboard_append(prompt)
            self.resultado.delete("1.0", tk.END)
            self.resultado.insert("1.0", "📋 PROMPT COPIADO (7 FICHAS)\n\nSin API configurada.\n1. Pega en Claude.ai\n2. Copia respuesta JSON\n\n💡 Configura API en Ajustes para análisis automático")
            self.lbl_emoji.configure(text="📋")
            self.lbl_res.configure(text="Usa el prompt copiado")
            return
        
        self.resultado.delete("1.0", tk.END)
        self.resultado.insert("1.0", "⏳ Analizando con IA (7 fichas, 10-30s)...")
        self.root.update()
        
        def llamar():
            try:
                if call_claude_api and claude_key:
                    # Usar cliente centralizado con retry logic
                    text, _, _ = call_claude_api(
                        api_key=claude_key,
                        messages=[{"role": "user", "content": prompt}],
                        max_tokens=2000,
                        timeout=90
                    )
                    self.root.after(0, lambda: self.procesar_ia(text))
                    return
                elif call_deepseek_api and deepseek_key:
                    # Usar cliente centralizado con retry logic
                    text, _, _ = call_deepseek_api(
                        api_key=deepseek_key,
                        messages=[{"role": "user", "content": prompt}],
                        max_tokens=2000,
                        timeout=90
                    )
                    self.root.after(0, lambda: self.procesar_ia(text))
                    return
                else:
                    # Fallback a llamadas directas si el cliente no esta disponible
                    import requests
                    if claude_key:
                        r = requests.post("https://api.anthropic.com/v1/messages",
                            headers={"x-api-key": claude_key, "content-type": "application/json", "anthropic-version": "2023-06-01"},
                            json={"model": "claude-sonnet-4-20250514", "max_tokens": 2000, "messages": [{"role": "user", "content": prompt}]}, timeout=90)
                        if r.status_code == 200:
                            self.root.after(0, lambda: self.procesar_ia(r.json()["content"][0]["text"]))
                            return
                    if deepseek_key:
                        r = requests.post("https://api.deepseek.com/v1/chat/completions",
                            headers={"Authorization": f"Bearer {deepseek_key}", "Content-Type": "application/json"},
                            json={"model": "deepseek-chat", "messages": [{"role": "user", "content": prompt}], "max_tokens": 2000}, timeout=90)
                        if r.status_code == 200:
                            self.root.after(0, lambda: self.procesar_ia(r.json()["choices"][0]["message"]["content"]))
                            return
                self.root.after(0, lambda: self.resultado.insert("1.0", "❌ Error API"))
            except Exception as e:
                self.root.after(0, lambda: self.resultado.insert("1.0", f"❌ {e}"))
        threading.Thread(target=llamar, daemon=True).start()
    
    def procesar_ia(self, texto):
        """Procesa respuesta de IA con 7 fichas"""
        m = re.search(r'```json\s*(.*?)\s*```', texto, re.DOTALL)
        try:
            d = json.loads(m.group(1) if m else texto)
            
            f1 = d.get("f1_hook", {})
            f2 = d.get("f2_retention", {})
            f3 = d.get("f3_engagement", {})
            f4 = d.get("f4_loop", {})
            f5 = d.get("f5_formato", {})
            f6 = d.get("f6_originalidad", {})
            f7 = d.get("f7_estructura", {})
            
            fichas_pasadas = d.get("fichas_pasadas", 0)
            res = d.get("resultado", "?")
            views = d.get("views", [0, 0])
            
            out = f"""
🧠 ANÁLISIS IA - SISTEMA 7 FICHAS v7.0

{'🔥' if 'VIRAL' in res else '✅' if 'SOLID' in res else '⚠️' if 'AVERAGE' in res else '❌'} {res} | Views: {views[0]:,}-{views[1]:,}
📊 Fichas pasadas: {fichas_pasadas}/7

═══════════════════════════════════════════════════════════════════════════════
FICHAS CRÍTICAS:
═══════════════════════════════════════════════════════════════════════════════

FICHA 1 HOOK: {'✅' if f1.get('pasa') else '❌'} {f1.get('tipo','?')} | Capture: {f1.get('capture',0)}%
   └─ {f1.get('detalle', 'Sin detalle')}

FICHA 2 RETENTION: {'✅' if f2.get('pasa') else '❌'} Cebos: {f2.get('cebos',0)} | Ret: {f2.get('retention',0)}%
   └─ Relleno: {'❌ Sí' if f2.get('relleno') else '✅ No'} | Open Loop: {'✅ Sí' if f2.get('open_loop') else '❌ No'}
   └─ {f2.get('detalle', 'Sin detalle')}

═══════════════════════════════════════════════════════════════════════════════
FICHAS COMPLEMENTARIAS:
═══════════════════════════════════════════════════════════════════════════════

FICHA 3 ENGAGEMENT: {'✅' if f3.get('pasa') else '❌'} {f3.get('categoria','')} | Com: {f3.get('comentarios',[0,0])}
   └─ Triggers: {'✅ Sí' if f3.get('triggers') else '❌ No'}

FICHA 4 LOOP/REPLAY: {'✅' if f4.get('pasa') else '❌'} Giro final: {'✅' if f4.get('giro_final') else '❌'} | Replay: {f4.get('replay_potencial',0)}%

FICHA 5 FORMATO: {'✅' if f5.get('pasa') else '❌'} Duración: {'✅' if f5.get('duracion_ok') else '❌'} | Velocidad: {'✅' if f5.get('velocidad_ok') else '❌'}

FICHA 6 ORIGINALIDAD: {'✅' if f6.get('pasa') else '❌'} Ángulo único: {'✅ Sí' if f6.get('angulo_unico') else '❌ No'}

FICHA 7 ESTRUCTURA: {'✅' if f7.get('pasa') else '❌'} Narrativa completa: {'✅ Sí' if f7.get('narrativa_completa') else '❌ No'}

═══════════════════════════════════════════════════════════════════════════════
SUGERENCIAS:
═══════════════════════════════════════════════════════════════════════════════
"""
            for s in d.get("sugerencias", []): 
                out += f"• {s}\n"
            
            if d.get("hook_alternativo"): 
                out += f"\n🔄 Hook alternativo: {d['hook_alternativo']}"
            
            self.resultado.delete("1.0", tk.END)
            self.resultado.insert("1.0", out)
            self.lbl_emoji.configure(text="🔥" if "VIRAL" in res else "✅" if "SOLID" in res else "⚠️" if "AVERAGE" in res else "❌")
            self.lbl_res.configure(text=f"{res} ({fichas_pasadas}/7 fichas)")
            
        except Exception as e:
            self.resultado.delete("1.0", tk.END)
            self.resultado.insert("1.0", f"Error parsing: {e}\n\nRespuesta raw:\n{texto}")
    
    def mostrar_short(self, r, modo):
        """Muestra resultado del análisis local con 7+1 fichas"""
        fichas = r.get('fichas_pasadas', 0)
        total = r.get('fichas_total', 7)
        titulo_score = r.get('titulo_score', None)
        
        titulo_seccion = ""
        if titulo_score is not None:
            if titulo_score >= 90:
                titulo_emoji = "🟢"
                titulo_estado = "EXCELENTE"
            elif titulo_score >= 75:
                titulo_emoji = "🟡"
                titulo_estado = "BUENO"
            elif titulo_score >= 60:
                titulo_emoji = "🟠"
                titulo_estado = "MEJORABLE"
            else:
                titulo_emoji = "🔴"
                titulo_estado = "DÉBIL"
            
            titulo_seccion = f"""
═══════════════════════════════════════════════════════════════════════════════
📝 TÍTULO:
═══════════════════════════════════════════════════════════════════════════════

{titulo_emoji} Score: {titulo_score}/100 - {titulo_estado}
"""

        out = f"""
🎯 ANÁLISIS {modo}

{'🔥' if 'VIRAL' in r['resultado'] else '✅' if 'SOLID' in r['resultado'] else '⚠️' if 'AVERAGE' in r['resultado'] else '❌'} {r['resultado']}
📊 Aspectos evaluados: {fichas}/{total}
{titulo_seccion}
═══════════════════════════════════════════════════════════════════════════════
MÉTRICAS:
═══════════════════════════════════════════════════════════════════════════════

Views estimadas: {r['views_min']:,} - {r['views_max']:,}
Comentarios: {r['comentarios_min']} - {r['comentarios_max']}
Hook Capture: {r['hook_capture']:.1f}%
Retention: {r['retention']:.1f}%
Confianza: {r.get('confianza', 'media')}

═══════════════════════════════════════════════════════════════════════════════
DETALLES:
═══════════════════════════════════════════════════════════════════════════════

{r['explicacion']}

═══════════════════════════════════════════════════════════════════════════════
SUGERENCIAS:
═══════════════════════════════════════════════════════════════════════════════
"""
        for s in r['sugerencias']: 
            out += f"• {s}\n"
        
        if r.get('ficha_fallo'): 
            out += f"\n⚠️ Primera ficha que falló: {r['ficha_fallo']}"
        
        self.resultado.delete("1.0", tk.END)
        self.resultado.insert("1.0", out)
        self.lbl_emoji.configure(text="🔥" if "VIRAL" in r['resultado'] else "✅" if "SOLID" in r['resultado'] else "⚠️" if "AVERAGE" in r['resultado'] else "❌")
        self.lbl_res.configure(text=f"{r['resultado']} ({fichas}/{total} fichas)")
    
    def evaluar_largo(self, titulo, concepto, nicho):
        self.resultado.delete("1.0", tk.END)
        self.resultado.insert("1.0", "📺 Videos largos: El sistema de 7 fichas es para SHORTS.\n\nPara videos largos, usa el prompt copiado en Claude.ai")
        self.copiar_prompt()
    
    def copiar_prompt(self):
        titulo = self.titulo.get().strip() or "[TÍTULO]"
        guion = self.guion.get("1.0", tk.END).strip() or "[GUIÓN]"
        nicho = self.nicho.get().strip() or "General"
        prompt = PROMPT_SHORTS.format(titulo=titulo, nicho=nicho, guion=guion)
        self.root.clipboard_clear()
        self.root.clipboard_append(prompt)
        messagebox.showinfo("Copiado", "Prompt de 7 fichas copiado.\nPégalo en Claude.ai")
    
    def limpiar(self):
        self.titulo.delete(0, tk.END)
        self.guion.delete("1.0", tk.END)
        self.nicho.delete(0, tk.END)
        self.resultado.delete("1.0", tk.END)
        self.lbl_emoji.configure(text="—")
        self.lbl_res.configure(text="Introduce datos y evalúa")
        
        # Restaurar texto inicial
        self.resultado.insert("end", "🎯 Introduce título y guión en la pestaña 'Evaluar' para analizar el potencial viral\n\n")
        self.resultado.insert("end", "El sistema analizará estos aspectos:\n\n")
        self.resultado.insert("end", "  ⭐ Título (longitud, sentimiento)\n")
        self.resultado.insert("end", "  🎣 Hook (primeros 3 segundos)\n")
        self.resultado.insert("end", "  📈 Retención (mantener atención)\n")
        self.resultado.insert("end", "  💬 Engagement (comentarios)\n")
        self.resultado.insert("end", "  🔄 Replay (ver de nuevo)\n")
        self.resultado.insert("end", "  ⏱️ Formato (duración/velocidad)\n")
        self.resultado.insert("end", "  💎 Originalidad (ángulo único)\n")
        self.resultado.insert("end", "  📐 Estructura (narrativa completa)\n")


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA STUD.I.A
# ═══════════════════════════════════════════════════════════════════════════════

def crear_modulo(parent_frame, root):
    """Crea el módulo embebido en STUD.I.A."""
    return PredictorPotencialGUI(root, embedded=True, parent_frame=parent_frame)


def main():
    """Punto de entrada standalone."""
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title(f"🎯 Predictor de Potencial Viral v{VERSION} - STUD.I.A")
    root.geometry("1200x900")
    root.configure(fg_color=COLORS["bg_dark"])
    
    app = PredictorPotencialGUI(root, embedded=False)
    root.mainloop()


if __name__ == "__main__":
    main()
