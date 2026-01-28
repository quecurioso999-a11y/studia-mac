#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║               🎯 VALIDADOR VIRAL v1.0 - STUD.I.A                              ║
║        Valida si un TEMA tiene potencial ANTES de escribir el guion           ║
║                                                                                ║
║   Basado en:                                                                   ║
║   - Framework CCN de Paddy Galloway (3.3B views analizados)                   ║
║   - Estudio 62B views de Richard_YTS / 1of10.com                              ║
║   - Metodología MrBeast + Jenny Hoyos                                         ║
║   - Research de Jonah Berger sobre viralidad emocional                        ║
║                                                                                ║
║   OBJETIVO: Evitar desperdiciar tiempo/dinero en videos que morirán           ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import threading
import json
import re
from datetime import datetime
import sys
from pathlib import Path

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
# CONFIGURACIÓN VISUAL - ALTO CONTRASTE
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f12",
    "bg_light": "#18181b",
    "bg_card": "#1e1e23",
    "bg_card_alt": "#252530",
    "bg_input": "#0c0c0f",
    "bg_hover": "#2d2d35",
    
    # Acento principal - Verde (validación)
    "primary": "#10B981",
    "primary_hover": "#34D399",
    "primary_light": "#34D399",
    "primary_dim": "#064e3b",
    
    # Colores de estado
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
    "cyan": "#06B6D4",
    "orange": "#F59E0B",
    
    # Textos
    "text": "#FFFFFF",
    "text_bright": "#FFFFFF",
    "text_secondary": "#F1F5F9",
    "text_muted": "#CBD5E1",
    "text_dim": "#94A3B8",
    "text_placeholder": "#64748B",
    
    # Bordes
    "border": "#3f3f46",
    "border_light": "#52525b",
    "border_accent": "#10B981",
    
    # Scores
    "score_go": "#10B981",
    "score_maybe": "#F59E0B", 
    "score_nogo": "#EF4444",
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
    "score_big": ("Segoe UI", 48, "bold"),
}

VERSION = "1.0"

# ═══════════════════════════════════════════════════════════════════════════════
# DATOS DE REFERENCIA PARA VALIDACIÓN
# ═══════════════════════════════════════════════════════════════════════════════

# Emociones y su impacto en viralidad (Berger & Milkman + Estudio 62B)
EMOCIONES_VIRAL = {
    "joy_funny": {"views": 61381, "sharing_boost": 30, "keywords": ["gracioso", "absurdo", "wtf", "lol", "increíble", "épico"]},
    "controversy": {"views": 55469, "sharing_boost": 25, "keywords": ["vs", "debate", "polémico", "te mintieron", "engaño", "verdad"]},
    "anger": {"views": 53586, "sharing_boost": 34, "keywords": ["indignante", "injusto", "arruinó", "destruyó", "peor", "odio"]},
    "awe": {"views": 50000, "sharing_boost": 30, "keywords": ["increíble", "épico", "brutal", "mejor", "legendario"]},
    "fear": {"views": 45531, "sharing_boost": 21, "keywords": ["peligro", "nunca", "error", "prohibido", "oscuro"]},
    "nostalgia": {"views": 44222, "sharing_boost": 15, "keywords": ["recuerdas", "antes", "clásico", "era dorada", "infancia"]},
    "curiosity": {"views": 41597, "sharing_boost": 18, "keywords": ["secreto", "oculto", "nadie sabe", "misterio", "revelado"]},
    "sad": {"views": 39237, "sharing_boost": -16, "keywords": ["triste", "murió", "final", "pérdida", "despedida"]},
    "desire": {"views": 30867, "sharing_boost": -10, "keywords": ["quiero", "deseo", "sueño", "aspiración"]},
}

# Personajes/temas con alcance amplio vs nicho (para anime)
ALCANCE_TEMAS = {
    "mainstream": {
        "keywords": ["luffy", "goku", "naruto", "sasuke", "zoro", "vegeta", "eren", "levi", "itachi", "kakashi", 
                    "one piece", "dragon ball", "naruto", "attack on titan", "demon slayer", "jujutsu kaisen",
                    "mrbeast", "oda", "kishimoto", "toriyama", "4kids", "toei"],
        "score": 25
    },
    "popular": {
        "keywords": ["sanji", "nami", "robin", "ace", "shanks", "mihawk", "kaido", "gojo", "sukuna", "tanjiro",
                    "bleach", "my hero academia", "one punch man", "death note", "hunter x hunter"],
        "score": 18
    },
    "nicho": {
        "keywords": ["hatchan", "bon clay", "gedatsu", "cover story", "sbs", "vivre card", "databook"],
        "score": 8
    },
    "muy_nicho": {
        "keywords": ["personaje secundario", "relleno", "filler", "arco menor"],
        "score": 3
    }
}

# Tipos de contenido y su potencial
TIPOS_CONTENIDO = {
    "crossover_externo": {"score": 25, "keywords": ["mrbeast", "youtuber", "celebrity", "real life", "ia", "ai", "animador", "actor"]},
    "critica_controversial": {"score": 22, "keywords": ["error", "arruinó", "destruyó", "peor", "problema", "fallo"]},
    "revelacion_secreto": {"score": 20, "keywords": ["reveló", "secreto", "oculto", "nadie sabe", "canon", "confirmado"]},
    "ranking_comparacion": {"score": 18, "keywords": ["mejor", "peor", "top", "vs", "más fuerte", "ranking"]},
    "teoria_especulacion": {"score": 15, "keywords": ["teoría", "qué pasaría", "what if", "predicción"]},
    "explicacion_lore": {"score": 12, "keywords": ["explicado", "historia", "origen", "por qué"]},
    "cover_story_nicho": {"score": 8, "keywords": ["cover story", "después de", "qué pasó con"]},
}

# ═══════════════════════════════════════════════════════════════════════════════
# PROMPT PARA VALIDACIÓN CON IA
# ═══════════════════════════════════════════════════════════════════════════════

PROMPT_VALIDACION = '''Eres un experto en viralidad de YouTube Shorts especializado en predecir si un TEMA tiene potencial ANTES de producirlo.

CONTEXTO: Un creador quiere validar si vale la pena invertir tiempo y dinero en este tema.

═══════════════════════════════════════════════════════════════════════════════
TEMA A VALIDAR
═══════════════════════════════════════════════════════════════════════════════

IDEA/TEMA: {tema}
NICHO: {nicho}
CONTEXTO ADICIONAL: {contexto}

═══════════════════════════════════════════════════════════════════════════════
SISTEMA DE VALIDACIÓN (100 PUNTOS TOTAL)
═══════════════════════════════════════════════════════════════════════════════

Evalúa usando estos 5 criterios:

1. ALCANCE DEL SUJETO (25 pts máx)
   - ¿El personaje/tema es mainstream (Luffy, Goku, MrBeast) o nicho (Hatchan, cover stories)?
   - ¿Un viewer CASUAL (no hardcore fan) reconocería el tema?
   - ¿Tiene crossover appeal fuera del nicho?

2. POTENCIAL DE PACKAGING (25 pts máx)
   - ¿Se puede visualizar un THUMBNAIL impactante en 5 segundos?
   - ¿El TÍTULO cabe en 5-6 palabras y genera curiosidad?
   - ¿El HOOK detiene el scroll en 1-3 segundos?

3. ACTIVACIÓN EMOCIONAL (20 pts máx)
   - ¿Qué emoción genera? (LOL/WTF/OMG = bueno, "hmm interesante" = malo)
   - Emociones TOP: Joy/Funny (+30%), Anger/Indignación (+34%), Controversy (+25%)
   - Emociones MALAS: Tristeza (-16%), Deseo/Aspiracional (-10%)

4. DEMANDA PROBADA (20 pts máx)
   - ¿Existen videos similares que funcionaron (outliers)?
   - ¿El tema tiene búsquedas activas?
   - ¿Es trending actual o evergreen probado?

5. DIFERENCIACIÓN (10 pts máx)
   - ¿Qué ángulo ÚNICO ofrece vs videos existentes?
   - ¿Hay algo que otros NO están haciendo?

═══════════════════════════════════════════════════════════════════════════════
TEST CCN (Paddy Galloway - 3.3B views)
═══════════════════════════════════════════════════════════════════════════════

¿Este video puede ser disfrutado por:
- CORE: Fan hardcore del nicho
- CASUAL: Entra y sale del nicho
- NEW: Nunca vio el canal ni conoce el tema

Si solo CORE puede disfrutarlo = máximo SOLID, nunca VIRAL

═══════════════════════════════════════════════════════════════════════════════

RESPONDE SOLO CON ESTE JSON (sin texto adicional):

```json
{{
    "score_total": 75,
    
    "desglose": {{
        "alcance_sujeto": {{"score": 20, "max": 25, "razon": "..."}},
        "packaging": {{"score": 22, "max": 25, "razon": "..."}},
        "emocion": {{"score": 15, "max": 20, "emocion_detectada": "controversy", "razon": "..."}},
        "demanda": {{"score": 12, "max": 20, "razon": "..."}},
        "diferenciacion": {{"score": 6, "max": 10, "razon": "..."}}
    }},
    
    "test_ccn": {{
        "core": true,
        "casual": true,
        "new": false,
        "veredicto": "Solo Core y Casual, New no entendería el contexto"
    }},
    
    "veredicto": "GO/CAMBIAR_ANGULO/NO_GO",
    
    "titulo_sugerido": "Título optimizado de 5-6 palabras",
    "hook_sugerido": "Hook de 3 segundos que detiene scroll",
    "thumbnail_descripcion": "Descripción visual del thumbnail ideal",
    
    "angulo_alternativo": {{
        "descripcion": "Si el tema puede salvarse con otro enfoque, describir aquí",
        "nuevo_score_estimado": 80,
        "ejemplo_titulo": "Nuevo título con el ángulo cambiado"
    }},
    
    "razones_principales": [
        "Razón 1 del veredicto",
        "Razón 2 del veredicto",
        "Razón 3 del veredicto"
    ],
    
    "riesgos": ["Riesgo 1", "Riesgo 2"],
    
    "comparacion_mercado": "Breve análisis de qué videos similares han funcionado o no"
}}
```'''

# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class ValidadorViralGUI:
    def __init__(self, master, embedded=False, parent_frame=None):
        self.master = master
        self.embedded = embedded
        self.parent_frame = parent_frame
        self.validando = False
        self.ultimo_resultado = None
        
        if not embedded:
            ctk.set_appearance_mode("dark")
            self.master.title(f"STUD.I.A - Validador Viral v{VERSION}")
            self.master.geometry("1200x950")
            self.master.configure(fg_color=COLORS["bg_dark"])
        
        self.crear_ui()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # HELPERS VISUALES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_seccion(self, parent, numero, titulo, descripcion=None, color=None):
        """Crea una sección con número de paso."""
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
            ctk.CTkLabel(text_frame, text=descripcion, font=FONTS["body"], text_color=COLORS["text_muted"], anchor="w").pack(fill="x", pady=(4, 0))
        
        return card
    
    def _crear_score_visual(self, parent, score):
        """Crea visualización grande del score."""
        frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_card_alt"], corner_radius=20)
        
        # Color según score
        if score >= 65:
            color = COLORS["score_go"]
            emoji = "✅"
            texto = "GO - PRODUCIR"
        elif score >= 50:
            color = COLORS["score_maybe"]
            emoji = "⚠️"
            texto = "CAMBIAR ÁNGULO"
        else:
            color = COLORS["score_nogo"]
            emoji = "❌"
            texto = "NO PRODUCIR"
        
        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(padx=30, pady=20)
        
        # Score grande
        score_label = ctk.CTkLabel(inner, text=f"{score}", font=FONTS["score_big"], text_color=color)
        score_label.pack()
        
        ctk.CTkLabel(inner, text="/100", font=FONTS["heading"], text_color=COLORS["text_muted"]).pack()
        
        # Veredicto
        veredicto_frame = ctk.CTkFrame(inner, fg_color=color, corner_radius=10)
        veredicto_frame.pack(pady=(15, 0))
        ctk.CTkLabel(veredicto_frame, text=f"{emoji} {texto}", font=FONTS["body_bold"], text_color="#FFFFFF").pack(padx=20, pady=10)
        
        return frame
    
    # ═══════════════════════════════════════════════════════════════════════════
    # INTERFAZ
    # ═══════════════════════════════════════════════════════════════════════════
    
    def crear_ui(self):
        """Crea la interfaz."""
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
        ctk.CTkLabel(icon_frame, text="🎯", font=("Segoe UI", 28)).place(relx=0.5, rely=0.5, anchor="center")
        
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", padx=20, fill="y")
        
        title_row = ctk.CTkFrame(title_frame, fg_color="transparent")
        title_row.pack(anchor="w")
        
        ctk.CTkLabel(title_row, text="PASO 1: Filtro de Ideas", font=FONTS["title"], text_color=COLORS["text"]).pack(side="left")
        
        version_badge = ctk.CTkFrame(title_row, fg_color=COLORS["primary_dim"], corner_radius=6)
        version_badge.pack(side="left", padx=(15, 0))
        ctk.CTkLabel(version_badge, text=f"v{VERSION}", font=FONTS["tiny"], text_color=COLORS["primary_light"]).pack(padx=10, pady=4)
        
        ctk.CTkLabel(
            title_frame, 
            text="Valida si tu TEMA tiene potencial ANTES de invertir tiempo", 
            font=FONTS["body"], 
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(4, 0))
        
        # Leyenda de scores (simplificada)
        legend_frame = ctk.CTkFrame(header, fg_color=COLORS["bg_card"], corner_radius=12)
        legend_frame.pack(side="right", pady=10)
        legend_inner = ctk.CTkFrame(legend_frame, fg_color="transparent")
        legend_inner.pack(padx=16, pady=10)
        
        legends = [
            ("✅", "Producir", COLORS["score_go"]),
            ("⚠️", "Cambiar ángulo", COLORS["score_maybe"]),
            ("❌", "Descartar", COLORS["score_nogo"]),
        ]
        
        for i, (emoji, label, color) in enumerate(legends):
            leg_frame = ctk.CTkFrame(legend_inner, fg_color="transparent")
            leg_frame.pack(side="left", padx=(0, 12) if i < 2 else 0)
            ctk.CTkLabel(leg_frame, text=f"{emoji} {label}", font=FONTS["small"], text_color=color).pack()
        
        # ═══════════════════════════════════════════════════════════════════════
        # GUIA DE FLUJO DE TRABAJO
        # ═══════════════════════════════════════════════════════════════════════

        flujo_frame = ctk.CTkFrame(main, fg_color=COLORS["info_dim"], corner_radius=12, border_width=1, border_color=COLORS["info"])
        flujo_frame.pack(fill="x", padx=30, pady=(0, 15))

        flujo_inner = ctk.CTkFrame(flujo_frame, fg_color="transparent")
        flujo_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(flujo_inner, text="Flujo de trabajo: Usa este modulo ANTES de escribir el guion", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(anchor="w")

        flujo_pasos = ctk.CTkFrame(flujo_inner, fg_color="transparent")
        flujo_pasos.pack(fill="x", pady=(8, 0))

        pasos = [
            ("1. Filtro Ideas", "AQUI ESTAS", COLORS["success"]),
            ("2. Evaluar Guion", "Despues de escribir", COLORS["text_muted"]),
            ("3. Mi Historial", "Despues de publicar", COLORS["text_muted"]),
        ]

        for i, (paso, desc, color) in enumerate(pasos):
            paso_frame = ctk.CTkFrame(flujo_pasos, fg_color="transparent")
            paso_frame.pack(side="left", padx=(0, 8))
            ctk.CTkLabel(paso_frame, text=paso, font=FONTS["small"], text_color=color).pack(side="left")
            ctk.CTkLabel(paso_frame, text=f" ({desc})", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(side="left")
            if i < 2:
                ctk.CTkLabel(flujo_pasos, text="->", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="left", padx=4)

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
        # SECCIÓN 1: ENTRADA DEL TEMA
        # ═══════════════════════════════════════════════════════════════════════
        
        input_card = self._crear_seccion(self.scroll, "1", "Describe tu tema/idea", "Escribe el concepto que quieres validar")
        input_card.pack(fill="x", pady=(0, 16))
        
        input_content = ctk.CTkFrame(input_card, fg_color="transparent")
        input_content.pack(fill="x", padx=24, pady=(0, 20))
        
        # Tema principal
        ctk.CTkLabel(input_content, text="💡 Tema/Idea:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 8))
        
        self.input_tema = ctk.CTkTextbox(
            input_content,
            height=80,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=10,
            text_color=COLORS["text"]
        )
        self.input_tema.pack(fill="x", pady=(0, 16))
        self.input_tema.insert("1.0", "Escribe aquí tu idea de video...")
        self.input_tema.bind("<FocusIn>", lambda e: self._limpiar_placeholder(self.input_tema, "Escribe"))
        
        # Fila: Nicho + Contexto
        row = ctk.CTkFrame(input_content, fg_color="transparent")
        row.pack(fill="x")
        
        # Nicho
        nicho_frame = ctk.CTkFrame(row, fg_color="transparent")
        nicho_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkLabel(nicho_frame, text="🎯 Nicho:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 8))
        
        self.input_nicho = ctk.CTkEntry(
            nicho_frame,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=10,
            height=44,
            placeholder_text="anime, one piece, manga..."
        )
        self.input_nicho.pack(fill="x")
        
        # Contexto adicional
        contexto_frame = ctk.CTkFrame(row, fg_color="transparent")
        contexto_frame.pack(side="left", fill="x", expand=True, padx=(10, 0))
        
        ctk.CTkLabel(contexto_frame, text="📝 Contexto (opcional):", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 8))
        
        self.input_contexto = ctk.CTkEntry(
            contexto_frame,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=10,
            height=44,
            placeholder_text="Canal con 50K subs, contenido de análisis..."
        )
        self.input_contexto.pack(fill="x")
        
        # Selector de API
        api_frame = ctk.CTkFrame(input_content, fg_color="transparent")
        api_frame.pack(fill="x", pady=(16, 0))
        
        ctk.CTkLabel(api_frame, text="🤖 IA:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left", padx=(0, 10))
        
        self.combo_api = ctk.CTkComboBox(
            api_frame,
            values=["Claude (recomendado)", "DeepSeek (económico)"],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_hover_color=COLORS["bg_hover"],
            corner_radius=10,
            height=40,
            width=220
        )
        self.combo_api.pack(side="left")
        self.combo_api.set("Claude (recomendado)")
        
        # Botón validar
        self.btn_validar = ctk.CTkButton(
            api_frame,
            text="🎯  VALIDAR TEMA",
            font=FONTS["body_bold"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            corner_radius=12,
            height=48,
            width=200,
            command=self.validar_tema
        )
        self.btn_validar.pack(side="right")
        
        # Botón análisis rápido local
        self.btn_rapido = ctk.CTkButton(
            api_frame,
            text="⚡ Análisis Rápido (local)",
            font=FONTS["body"],
            fg_color=COLORS["bg_card_alt"],
            hover_color=COLORS["bg_hover"],
            text_color=COLORS["text_secondary"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=12,
            height=48,
            width=180,
            command=self.analisis_rapido_local
        )
        self.btn_rapido.pack(side="right", padx=(0, 10))
        
        # ═══════════════════════════════════════════════════════════════════════
        # SECCIÓN 2: RESULTADO
        # ═══════════════════════════════════════════════════════════════════════
        
        resultado_card = self._crear_seccion(self.scroll, "2", "Resultado de Validación", "Score y recomendaciones")
        resultado_card.pack(fill="x", pady=(0, 16))
        
        resultado_content = ctk.CTkFrame(resultado_card, fg_color="transparent")
        resultado_content.pack(fill="x", padx=24, pady=(0, 20))
        
        # Frame para score y resultado
        self.resultado_frame = ctk.CTkFrame(resultado_content, fg_color="transparent")
        self.resultado_frame.pack(fill="x")
        
        # Placeholder inicial
        self.placeholder_label = ctk.CTkLabel(
            self.resultado_frame,
            text="🎯 Introduce un tema arriba y haz clic en VALIDAR\n\nEl sistema analizará tu idea y te dirá si tiene potencial viral.",
            font=FONTS["body"],
            text_color=COLORS["text_muted"],
            justify="center"
        )
        self.placeholder_label.pack(pady=40)
        
        # Resultado detallado (inicialmente oculto)
        self.resultado_detalle = ctk.CTkTextbox(
            resultado_content,
            height=350,
            font=FONTS["mono"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=10,
            text_color=COLORS["text_secondary"]
        )
        
        # Botones de acción
        self.acciones_frame = ctk.CTkFrame(resultado_content, fg_color="transparent")
        
        self.btn_copiar_angulo = ctk.CTkButton(
            self.acciones_frame,
            text="📋 Copiar Ángulo Alternativo",
            font=FONTS["body"],
            fg_color=COLORS["info"],
            hover_color=COLORS["info_light"],
            corner_radius=10,
            height=40,
            command=self.copiar_angulo
        )
        self.btn_copiar_angulo.pack(side="left", padx=(0, 10))
        
        self.btn_copiar_todo = ctk.CTkButton(
            self.acciones_frame,
            text="📋 Copiar Todo",
            font=FONTS["body"],
            fg_color=COLORS["bg_card_alt"],
            hover_color=COLORS["bg_hover"],
            text_color=COLORS["text_secondary"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=10,
            height=40,
            command=self.copiar_resultado
        )
        self.btn_copiar_todo.pack(side="left", padx=(0, 10))
        
        self.btn_ir_guiones = ctk.CTkButton(
            self.acciones_frame,
            text="📝 Ir a Guiones",
            font=FONTS["body"],
            fg_color=COLORS["purple"],
            hover_color=COLORS["purple"],
            corner_radius=10,
            height=40,
            command=self.ir_a_guiones
        )
        self.btn_ir_guiones.pack(side="left")
    
    def _limpiar_placeholder(self, widget, placeholder_start):
        """Limpia el placeholder si está presente."""
        contenido = widget.get("1.0", tk.END).strip()
        if contenido.startswith(placeholder_start):
            widget.delete("1.0", tk.END)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ANÁLISIS RÁPIDO LOCAL
    # ═══════════════════════════════════════════════════════════════════════════
    
    def analisis_rapido_local(self):
        """Análisis rápido sin API, usando reglas locales."""
        tema = self.input_tema.get("1.0", tk.END).strip()
        if not tema or tema.startswith("Escribe"):
            messagebox.showwarning("Aviso", "Escribe un tema para validar")
            return

        # Validacion de longitud minima y maxima
        if len(tema) < 10:
            messagebox.showwarning(
                "Tema muy corto",
                f"El tema debe tener al menos 10 caracteres.\n\nActualmente tiene {len(tema)} caracteres.\n\nEscribe una descripcion mas detallada de tu idea."
            )
            return

        if len(tema) > 500:
            messagebox.showwarning(
                "Tema muy largo",
                f"El tema no debe exceder 500 caracteres.\n\nActualmente tiene {len(tema)} caracteres.\n\nResume tu idea de forma mas concisa."
            )
            return

        nicho = self.input_nicho.get().strip() or "general"
        tema_lower = tema.lower()
        
        score = 0
        detalles = []
        
        # 1. ALCANCE DEL SUJETO (25 pts)
        alcance_score = 10  # base
        for nivel, data in ALCANCE_TEMAS.items():
            if any(kw in tema_lower for kw in data["keywords"]):
                alcance_score = data["score"]
                detalles.append(f"📊 Alcance: {nivel.upper()} ({alcance_score}/25 pts)")
                break
        score += alcance_score
        
        # 2. POTENCIAL PACKAGING (25 pts) - estimación
        packaging_score = 15  # base media
        palabras_titulo = len(tema.split())
        if palabras_titulo <= 8:
            packaging_score += 5
            detalles.append("✅ Título conciso (puede optimizarse)")
        else:
            detalles.append("⚠️ Tema muy largo, difícil de titular")
        score += packaging_score
        
        # 3. EMOCIÓN (20 pts)
        emocion_score = 10  # base
        emocion_detectada = "neutral"
        for emocion, data in EMOCIONES_VIRAL.items():
            if any(kw in tema_lower for kw in data["keywords"]):
                if data["sharing_boost"] > 20:
                    emocion_score = 18
                elif data["sharing_boost"] > 10:
                    emocion_score = 14
                elif data["sharing_boost"] < 0:
                    emocion_score = 5
                emocion_detectada = emocion
                break
        detalles.append(f"😤 Emoción: {emocion_detectada} ({emocion_score}/20 pts)")
        score += emocion_score
        
        # 4. TIPO DE CONTENIDO (20 pts)
        tipo_score = 10  # base
        tipo_detectado = "general"
        for tipo, data in TIPOS_CONTENIDO.items():
            if any(kw in tema_lower for kw in data["keywords"]):
                tipo_score = min(data["score"], 20)
                tipo_detectado = tipo
                break
        detalles.append(f"📁 Tipo: {tipo_detectado} ({tipo_score}/20 pts)")
        score += tipo_score
        
        # 5. DIFERENCIACIÓN (10 pts) - difícil de medir sin contexto
        diff_score = 5  # base
        detalles.append(f"💎 Diferenciación: estimada ({diff_score}/10 pts)")
        score += diff_score
        
        # Mostrar resultado
        self._mostrar_resultado_local(score, detalles, tema)
    
    def _mostrar_resultado_local(self, score, detalles, tema):
        """Muestra resultado del análisis local."""
        # Limpiar placeholder
        self.placeholder_label.pack_forget()
        
        # Mostrar score visual
        for widget in self.resultado_frame.winfo_children():
            widget.destroy()
        
        # Frame horizontal
        hframe = ctk.CTkFrame(self.resultado_frame, fg_color="transparent")
        hframe.pack(fill="x", pady=(0, 15))
        
        # Score grande a la izquierda
        score_widget = self._crear_score_visual(hframe, score)
        score_widget.pack(side="left", padx=(0, 30))
        
        # Veredicto a la derecha
        veredicto_frame = ctk.CTkFrame(hframe, fg_color="transparent")
        veredicto_frame.pack(side="left", fill="both", expand=True)
        
        if score >= 65:
            veredicto_text = "✅ Este tema tiene POTENCIAL. Puedes proceder a escribir el guion."
            veredicto_color = COLORS["score_go"]
            recomendacion = "El tema tiene buen alcance y potencial emocional. Adelante con la producción."
        elif score >= 50:
            veredicto_text = "⚠️ Potencial LIMITADO. Considera cambiar el ángulo antes de producir."
            veredicto_color = COLORS["score_maybe"]
            recomendacion = "El tema podría funcionar mejor con un enfoque diferente. Prueba a darle un giro más emocional o ampliar el alcance."
        else:
            veredicto_text = "❌ NO RECOMENDADO. Busca otro tema o cambia completamente el enfoque."
            veredicto_color = COLORS["score_nogo"]
            recomendacion = "El tema es demasiado nicho o no genera suficiente interés. Considera un ángulo completamente diferente."
        
        ctk.CTkLabel(veredicto_frame, text=veredicto_text, font=FONTS["body_bold"], text_color=veredicto_color, wraplength=500).pack(anchor="w", pady=(10, 15))
        ctk.CTkLabel(veredicto_frame, text=recomendacion, font=FONTS["body"], text_color=COLORS["text_secondary"], wraplength=500).pack(anchor="w")
        
        # Nota
        ctk.CTkLabel(
            self.resultado_frame,
            text="💡 Para un análisis más profundo con sugerencias de ángulo alternativo, usa 'VALIDAR TEMA' con IA",
            font=FONTS["small"],
            text_color=COLORS["text_dim"]
        ).pack(pady=(15, 0))
    
    # ═══════════════════════════════════════════════════════════════════════════
    # VALIDACIÓN CON IA
    # ═══════════════════════════════════════════════════════════════════════════
    
    def validar_tema(self):
        """Valida el tema usando IA."""
        tema = self.input_tema.get("1.0", tk.END).strip()
        if not tema or tema.startswith("Escribe"):
            messagebox.showwarning("Aviso", "Escribe un tema para validar")
            return

        # Validacion de longitud minima y maxima
        if len(tema) < 10:
            messagebox.showwarning(
                "Tema muy corto",
                f"El tema debe tener al menos 10 caracteres.\n\nActualmente tiene {len(tema)} caracteres.\n\nEscribe una descripcion mas detallada de tu idea."
            )
            return

        if len(tema) > 500:
            messagebox.showwarning(
                "Tema muy largo",
                f"El tema no debe exceder 500 caracteres.\n\nActualmente tiene {len(tema)} caracteres.\n\nResume tu idea de forma mas concisa."
            )
            return

        nicho = self.input_nicho.get().strip() or "general"
        contexto = self.input_contexto.get().strip() or "Sin contexto adicional"
        
        api_seleccionada = self.combo_api.get()
        
        if "Claude" in api_seleccionada:
            api_key = config.get_api_key("claude")
            provider = "claude"
        else:
            api_key = config.get_api_key("deepseek")
            provider = "deepseek"
        
        if not api_key:
            messagebox.showwarning("API no configurada", f"Configura la API de {'Claude' if provider == 'claude' else 'DeepSeek'} en ⚙️ Ajustes.\n\nAlternativa: Usa 'Análisis Rápido' para validación local.")
            return
        
        self.validando = True
        self.btn_validar.configure(state="disabled", text="⏳ Validando...")
        
        def proceso():
            try:
                prompt = PROMPT_VALIDACION.format(tema=tema, nicho=nicho, contexto=contexto)
                
                if provider == "claude":
                    resultado = self._llamar_claude(api_key, prompt)
                else:
                    resultado = self._llamar_deepseek(api_key, prompt)
                
                self.master.after(0, lambda: self._mostrar_resultado_ia(resultado))
                
            except Exception as e:
                self.master.after(0, lambda: messagebox.showerror("Error", f"Error al validar:\n\n{str(e)}"))
            
            finally:
                self.validando = False
                self.master.after(0, lambda: self.btn_validar.configure(state="normal", text="🎯  VALIDAR TEMA"))
        
        threading.Thread(target=proceso, daemon=True).start()
    
    def _llamar_claude(self, api_key, prompt):
        """Llama a Claude usando el cliente centralizado."""
        if call_claude_api:
            text, _, _ = call_claude_api(
                api_key=api_key,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=4000,
                timeout=120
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
                    "max_tokens": 4000,
                    "messages": [{"role": "user", "content": prompt}]
                },
                timeout=120
            )

            if response.status_code == 200:
                return response.json()['content'][0]['text']
            else:
                raise Exception(f"Error API Claude ({response.status_code})")
    
    def _llamar_deepseek(self, api_key, prompt):
        """Llama a DeepSeek usando el cliente centralizado."""
        if call_deepseek_api:
            text, _, _ = call_deepseek_api(
                api_key=api_key,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=4000,
                timeout=120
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
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 4000
                },
                timeout=120
            )

            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            else:
                raise Exception(f"Error API DeepSeek ({response.status_code})")
    
    def _mostrar_resultado_ia(self, resultado_raw):
        """Muestra resultado de la IA."""
        # Parsear JSON
        try:
            match = re.search(r'```json\s*(.*?)\s*```', resultado_raw, re.DOTALL)
            if match:
                data = json.loads(match.group(1))
            else:
                data = json.loads(resultado_raw)
            
            self.ultimo_resultado = data
            
        except json.JSONDecodeError:
            # Si falla el parsing, mostrar raw
            self.placeholder_label.pack_forget()
            self.resultado_detalle.pack(fill="x", pady=(0, 15))
            self.resultado_detalle.delete("1.0", tk.END)
            self.resultado_detalle.insert("1.0", resultado_raw)
            return
        
        # Limpiar y mostrar
        self.placeholder_label.pack_forget()
        
        for widget in self.resultado_frame.winfo_children():
            widget.destroy()
        
        score = data.get("score_total", 50)
        
        # Frame horizontal
        hframe = ctk.CTkFrame(self.resultado_frame, fg_color="transparent")
        hframe.pack(fill="x", pady=(0, 15))
        
        # Score grande
        score_widget = self._crear_score_visual(hframe, score)
        score_widget.pack(side="left", padx=(0, 30))
        
        # Razones principales a la derecha del score
        razones_frame = ctk.CTkFrame(hframe, fg_color="transparent")
        razones_frame.pack(side="left", fill="both", expand=True)
        
        ctk.CTkLabel(razones_frame, text="📌 Por qué este resultado:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 10))
        
        for razon in data.get("razones_principales", [])[:3]:
            ctk.CTkLabel(razones_frame, text=f"• {razon}", font=FONTS["body"], text_color=COLORS["text_secondary"], wraplength=450).pack(anchor="w", pady=2)
        
        # Resultado detallado
        self.resultado_detalle.pack(fill="x", pady=(0, 15))
        self.resultado_detalle.delete("1.0", tk.END)
        
        output = f"""📋 VEREDICTO: {data.get('veredicto', 'N/A')}

📝 TÍTULO SUGERIDO: {data.get('titulo_sugerido', 'N/A')}

🎣 HOOK SUGERIDO: {data.get('hook_sugerido', 'N/A')}

🖼️ THUMBNAIL: {data.get('thumbnail_descripcion', 'N/A')}

"""
        
        angulo = data.get("angulo_alternativo", {})
        if angulo and angulo.get('descripcion'):
            output += f"""═══════════════════════════════════════════════════════════════════════════════
🔄 ÁNGULO ALTERNATIVO (si quieres mejorar el potencial)
═══════════════════════════════════════════════════════════════════════════════

{angulo.get('descripcion', '')}

📝 Título alternativo: {angulo.get('ejemplo_titulo', 'N/A')}
"""
        
        riesgos = data.get("riesgos", [])
        if riesgos:
            output += """
═══════════════════════════════════════════════════════════════════════════════
⚠️ RIESGOS A CONSIDERAR
═══════════════════════════════════════════════════════════════════════════════
"""
            for riesgo in riesgos:
                output += f"• {riesgo}\n"
        
        self.resultado_detalle.insert("1.0", output)
        
        # Mostrar botones de acción
        self.acciones_frame.pack(fill="x", pady=(10, 0))
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ACCIONES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def copiar_angulo(self):
        """Copia el ángulo alternativo CON contexto completo para guiones."""
        if not self.ultimo_resultado:
            messagebox.showwarning("Aviso", "Primero valida un tema")
            return
        
        # Obtener tema original
        tema_original = self.input_tema.get("1.0", tk.END).strip()
        nicho = self.input_nicho.get().strip() or "general"
        
        angulo = self.ultimo_resultado.get("angulo_alternativo", {})
        titulo = self.ultimo_resultado.get("titulo_sugerido", "")
        hook = self.ultimo_resultado.get("hook_sugerido", "")
        razones = self.ultimo_resultado.get("razones_principales", [])
        
        texto = f"""═══════════════════════════════════════════════════════════════
TEMA VALIDADO - PARA GENERADOR DE GUIONES
═══════════════════════════════════════════════════════════════

📌 IDEA ORIGINAL:
{tema_original}

📌 NICHO: {nicho}

❌ PROBLEMAS DETECTADOS:
"""
        for razon in razones:
            texto += f"• {razon}\n"
        
        texto += f"""
✅ ÁNGULO MEJORADO:
{angulo.get('descripcion', 'N/A')}

📝 TÍTULO: {angulo.get('ejemplo_titulo', titulo)}
🎣 HOOK: {hook}

⚠️ INSTRUCCIONES PARA EL GUION:
- Evitar los problemas detectados arriba
- Usar el ángulo mejorado como base
- Mantener el título y hook sugeridos
"""
        
        try:
            self.master.clipboard_clear()
            self.master.clipboard_append(texto)
            messagebox.showinfo("Copiado", "✅ Contexto completo copiado.\n\nPégalo en Guiones para que la IA tenga toda la información.")
        except:
            pass
    
    def copiar_resultado(self):
        """Copia todo el resultado."""
        texto = self.resultado_detalle.get("1.0", tk.END).strip()
        if texto:
            try:
                self.master.clipboard_clear()
                self.master.clipboard_append(texto)
                messagebox.showinfo("Copiado", "✅ Resultado completo copiado")
            except:
                pass
    
    def ir_a_guiones(self):
        """Placeholder para navegar a guiones."""
        messagebox.showinfo("Info", "Para ir a Guiones, navega desde el menú principal de STUD.I.A\n\nEl ángulo alternativo ya está copiado.")


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA STUD.I.A
# ═══════════════════════════════════════════════════════════════════════════════

def crear_modulo(parent_frame, root):
    """Crea el módulo embebido en STUD.I.A."""
    return ValidadorViralGUI(root, embedded=True, parent_frame=parent_frame)


# ═══════════════════════════════════════════════════════════════════════════════
# STANDALONE
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title(f"STUD.I.A - Validador Viral v{VERSION}")
    root.geometry("1200x950")
    root.configure(fg_color=COLORS["bg_dark"])
    ValidadorViralGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
