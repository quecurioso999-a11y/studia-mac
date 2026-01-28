#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Asistente IA v3.0
CONECTADO A viral_knowledge.py - BASE COMPLETA
Sidebar COMPACTO (320px con padding reducido)
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import threading
from datetime import datetime
import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent))

try:
    from shared.config import config
    STANDALONE = False
except ImportError:
    try:
        from config import config
        STANDALONE = False
    except ImportError:
        STANDALONE = True
        class MinimalConfig:
            def get_api_key(self, key): return ""
        config = MinimalConfig()

# Importar funciones de estadisticas de API
try:
    from shared.api_client import get_stats_summary, reset_stats
    API_STATS_AVAILABLE = True
except ImportError:
    API_STATS_AVAILABLE = False
    def get_stats_summary():
        return {
            "total_cost": 0.0,
            "total_input_tokens": 0,
            "total_output_tokens": 0,
            "provider_calls": {},
            "today": {"date": "", "input_tokens": 0, "output_tokens": 0, "cost": 0.0, "calls": 0},
            "last_7_days": {"input_tokens": 0, "output_tokens": 0, "cost": 0.0, "calls": 0},
            "last_call": None
        }
    def reset_stats():
        pass

# ═══════════════════════════════════════════════════════════════════════════════
# IMPORTAR DATOS DE viral_knowledge.py (BASE COMPLETA)
# ═══════════════════════════════════════════════════════════════════════════════

try:
    from viral_knowledge import (
        HOOKS, ESTRUCTURAS, ARCOS, DURACIONES, ACTIVADORES, CIALDINI, TITULOS, CLIFFHANGERS,
        CTAS, PRESETS, FORMULAS_TITULOS_VIRALES, TECNICAS_RETENCION_AVANZADAS,
        PRINCIPIOS_MINIATURAS_PRO, NICHOS_RPM_COMPARATIVA, FRAMEWORK_CATCH_RETAIN,
        HOOKS_POSITIVOS, HOOKS_NEGATIVOS, PALABRAS_RELLENO, NICHOS_62B,
        VERSION_KNOWLEDGE
    )
    DATOS_STUDIA_DISPONIBLES = True
    KNOWLEDGE_VERSION = VERSION_KNOWLEDGE
except ImportError:
    try:
        from guiones import HOOKS, ESTRUCTURAS, ARCOS, DURACIONES, ACTIVADORES, CIALDINI, TITULOS, CLIFFHANGERS
        DATOS_STUDIA_DISPONIBLES = True
        KNOWLEDGE_VERSION = "1.0"
        CTAS, PRESETS, FORMULAS_TITULOS_VIRALES = {}, {}, {}
        TECNICAS_RETENCION_AVANZADAS, PRINCIPIOS_MINIATURAS_PRO, NICHOS_62B = {}, {}, {}
        HOOKS_POSITIVOS, HOOKS_NEGATIVOS, PALABRAS_RELLENO = [], [], []
    except ImportError:
        DATOS_STUDIA_DISPONIBLES = False
        KNOWLEDGE_VERSION = "N/A"
        HOOKS, ESTRUCTURAS, ARCOS, DURACIONES, ACTIVADORES, CIALDINI, TITULOS, CLIFFHANGERS = {}, {}, {}, {}, {}, {}, {}, {}
        CTAS, PRESETS, FORMULAS_TITULOS_VIRALES = {}, {}, {}
        TECNICAS_RETENCION_AVANZADAS, PRINCIPIOS_MINIATURAS_PRO, NICHOS_62B = {}, {}, {}
        HOOKS_POSITIVOS, HOOKS_NEGATIVOS, PALABRAS_RELLENO = [], [], []


def detectar_tema_pregunta(mensaje: str) -> list:
    """Detecta temas en el mensaje - MEJORADO."""
    m = mensaje.lower()
    temas = []
    
    if any(k in m for k in ["hook", "gancho", "inicio", "empezar", "primeros segundos", "apertura"]): temas.append("hooks")
    if any(k in m for k in ["estructura", "organizar", "formato", "partes", "guion", "guión"]): temas.append("estructuras")
    if any(k in m for k in ["título", "titulo", "titulos", "títulos", "nombrar"]): temas.append("titulos")
    if any(k in m for k in ["arco", "emocional", "emoción", "emocion"]): temas.append("arcos")
    if any(k in m for k in ["duración", "duracion", "largo", "minutos", "tiempo", "short"]): temas.append("duraciones")
    if any(k in m for k in ["activador", "trigger", "psicología", "psicologia"]): temas.append("activadores")
    if any(k in m for k in ["cialdini", "persuasión", "persuasion", "convencer"]): temas.append("cialdini")
    if any(k in m for k in ["cliffhanger", "retención", "retencion", "mantener"]): temas.append("cliffhangers")
    if any(k in m for k in ["miniatura", "thumbnail", "portada"]): temas.append("miniaturas")
    if any(k in m for k in ["cta", "llamada a la acción", "suscrib"]): temas.append("ctas")
    if any(k in m for k in ["nicho", "rpm", "cpm", "categoría"]): temas.append("nichos")
    if any(k in m for k in ["relleno", "muletilla", "evitar"]): temas.append("retencion_avanzada")
    if any(k in m for k in ["preset", "configuración", "plantilla"]): temas.append("presets")
    
    return temas


def obtener_datos_relevantes(temas: list) -> str:
    """Obtiene datos de STUD.I.A - VERSIÓN COMPLETA."""
    if not DATOS_STUDIA_DISPONIBLES: return ""
    datos = []
    
    if "hooks" in temas and HOOKS:
        datos.append("═══ HOOKS EN STUD.I.A ═══")
        for n, i in HOOKS.items(): datos.append(f"• {n}: {i.get('desc','')} | Ejemplo: {i.get('ejemplo','')}")
        # HOOKS_POSITIVOS son tuplas (regex, score, category) - extraer categorías
        if HOOKS_POSITIVOS:
            categorias = [h[2] if len(h) > 2 else str(h[0])[:20] for h in HOOKS_POSITIVOS[:12]]
            datos.append(f"\n🟢 CATEGORÍAS QUE FUNCIONAN: {', '.join(categorias)}")
        if HOOKS_NEGATIVOS:
            cats_neg = [h[2] if len(h) > 2 else str(h[0])[:20] for h in HOOKS_NEGATIVOS[:8]]
            datos.append(f"🔴 CATEGORÍAS A EVITAR: {', '.join(cats_neg)}")
    
    if "estructuras" in temas and ESTRUCTURAS:
        datos.append("\n═══ ESTRUCTURAS EN STUD.I.A ═══")
        for n, i in ESTRUCTURAS.items(): datos.append(f"• {n}: {i.get('desc','')} | Beats: {i.get('beats','')}")
    
    if "titulos" in temas:
        if TITULOS:
            datos.append("\n═══ FÓRMULAS DE TÍTULOS ═══")
            for n, i in TITULOS.items(): datos.append(f"• {n}: {i.get('ejemplo','')}")
        if FORMULAS_TITULOS_VIRALES:
            datos.append("\n═══ FÓRMULAS VIRALES AVANZADAS ═══")
            for n, i in list(FORMULAS_TITULOS_VIRALES.items())[:5]: datos.append(f"• {n}: {i.get('formula','')}")
    
    if "arcos" in temas and ARCOS:
        datos.append("\n═══ ARCOS EMOCIONALES ═══")
        for n, i in ARCOS.items(): datos.append(f"• {n}: {i.get('desc','')} | Trayectoria: {i.get('trayectoria','')}")
    
    if "duraciones" in temas and DURACIONES:
        datos.append("\n═══ DURACIONES ═══")
        for n, i in list(DURACIONES.items())[:8]: datos.append(f"• {n}: {i.get('palabras_min',0)}-{i.get('palabras_max',0)} palabras")
    
    if "activadores" in temas and ACTIVADORES:
        datos.append("\n═══ ACTIVADORES EMOCIONALES ═══")
        for n, i in ACTIVADORES.items(): datos.append(f"• {n}: {i.get('desc','')}")
    
    if "cialdini" in temas and CIALDINI:
        datos.append("\n═══ PRINCIPIOS DE CIALDINI ═══")
        for n, i in CIALDINI.items(): datos.append(f"• {n}: {i.get('desc','')} | Ejemplo: {i.get('ejemplo','')}")
    
    if "cliffhangers" in temas and CLIFFHANGERS:
        datos.append("\n═══ CLIFFHANGERS ═══")
        for n, i in CLIFFHANGERS.items(): datos.append(f"• {n}: {i.get('desc','')}")
    
    if "miniaturas" in temas:
        datos.append("\n═══ MINIATURAS PRO ═══")
        if PRINCIPIOS_MINIATURAS_PRO:
            for n, i in list(PRINCIPIOS_MINIATURAS_PRO.items())[:4]: datos.append(f"• {n}: {i.get('regla','')}")
        else:
            datos.append("• CARAS: 0, 2, 3 o 4 (EVITAR 1) | TEXTO: máx 4-9 chars | COLORES: Cyan>Verde>Naranja")
    
    if "ctas" in temas and CTAS:
        datos.append("\n═══ CTAs ═══")
        for n, i in list(CTAS.items())[:4]: datos.append(f"• {n}: {i.get('ejemplo','')}")
    
    if "nichos" in temas and NICHOS_62B:
        datos.append("\n═══ DATOS NICHOS (62B views) ═══")
        for n, i in NICHOS_62B.items(): datos.append(f"• {n}: {i.get('median_views',0):,} views median | {i.get('vs_avg',1):.2f}x vs avg")
    
    if "retencion_avanzada" in temas and PALABRAS_RELLENO:
        # PALABRAS_RELLENO son tuplas (regex, score) - extraer texto legible
        palabras = []
        for p in PALABRAS_RELLENO[:15]:
            if isinstance(p, tuple):
                # Extraer texto del regex, limpiar
                texto = str(p[0]).replace(r"(?i)", "").replace("\\b", "").replace("\\s", " ").strip()
                palabras.append(texto[:25])
            else:
                palabras.append(str(p)[:25])
        datos.append("\n═══ PALABRAS RELLENO A EVITAR ═══")
        datos.append(", ".join(palabras))
    
    if "presets" in temas and PRESETS:
        datos.append("\n═══ PRESETS ═══")
        for n, i in list(PRESETS.items())[:5]: datos.append(f"• {n}: Hook={i.get('hook','')} | Estructura={i.get('estructura','')}")
    
    return "\n".join(datos)


# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACION VISUAL
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    "bg_dark": "#09090b", "bg_medium": "#0f0f12", "bg_light": "#18181b",
    "bg_card": "#1e1e23", "bg_card_alt": "#252530", "bg_input": "#0c0c0f", "bg_hover": "#2d2d35",
    "primary": "#8B5CF6", "primary_hover": "#A78BFA", "primary_light": "#A78BFA", "primary_dim": "#4c1d95",
    "success": "#10B981", "success_light": "#34D399", "success_dim": "#064e3b",
    "warning": "#F59E0B", "warning_light": "#FBBF24", "warning_dim": "#78350f",
    "error": "#EF4444", "error_light": "#F87171",
    "info": "#06B6D4", "info_light": "#22D3EE", "info_dim": "#164e63",
    "purple": "#8B5CF6", "purple_light": "#A78BFA", "purple_dim": "#4c1d95",
    "text": "#FFFFFF", "text_bright": "#FFFFFF", "text_secondary": "#F1F5F9",
    "text_muted": "#CBD5E1", "text_dim": "#94A3B8",
    "border": "#3f3f46", "border_light": "#52525b",
    "user_bubble": "#4c1d95", "assistant_bubble": "#1e1e23",
}

FONTS = {
    "title": ("Segoe UI", 24, "bold"), "subtitle": ("Segoe UI", 16, "bold"),
    "heading": ("Segoe UI", 14, "bold"), "body": ("Segoe UI", 13),
    "body_bold": ("Segoe UI", 13, "bold"), "small": ("Segoe UI", 12),
    "tiny": ("Segoe UI", 11), "chat": ("Segoe UI", 13),
}

VERSION = "3.0"

SYSTEM_PROMPT = """Eres el ASISTENTE DE STUD.I.A, experto en contenido viral para YouTube, TikTok, Instagram.

CONOCIMIENTO BASE:
- 10 tipos de HOOKS | 8+ ESTRUCTURAS | ARCOS emocionales | CIALDINI | CLIFFHANGERS
- Fórmulas TÍTULOS | MINIATURAS basadas en datos | DURACIONES óptimas | PRESETS

DATOS CLAVE:
- Títulos: 5 palabras óptimo, ≤30 chars, sentimiento negativo = mejor CTR
- Miniaturas: 0,2,3,4 caras OK (evitar 1), sin texto mejor, colores: Cyan>Verde>Naranja
- Hooks: 0-3s críticos, positivos funcionan mejor
- Retención: cebo cada 8-10s, evitar relleno

INSTRUCCIONES:
- Español, conciso, práctico
- Si hay datos STUD.I.A, recomienda opciones ESPECÍFICAS
- Sugiere: Hook + Estructura + Arco + Duración cuando aplique"""


def generar_respuesta_claude(api_key: str, historial: list, datos_contexto: str = "") -> tuple:
    import requests
    api_key = api_key.strip() if api_key else ""
    system = SYSTEM_PROMPT + (f"\n\n📚 DATOS STUD.I.A:\n{datos_contexto}" if datos_contexto else "")
    
    messages = [
        {"role": "user", "content": system + "\n\nInicia:"},
        {"role": "assistant", "content": "¡Hola! Soy tu asistente de STUD.I.A. ¿En qué te ayudo?"}
    ] + historial[-10:]
    
    r = requests.post("https://api.anthropic.com/v1/messages",
        headers={"x-api-key": api_key, "content-type": "application/json", "anthropic-version": "2023-06-01"},
        json={"model": "claude-sonnet-4-20250514", "max_tokens": 2000, "messages": messages}, timeout=60)
    
    if r.status_code == 200:
        d = r.json()
        if isinstance(d, dict) and "content" in d and isinstance(d["content"], list) and len(d["content"]) > 0:
            return d["content"][0].get("text", ""), d.get("usage",{}).get("input_tokens",0), d.get("usage",{}).get("output_tokens",0)
        raise Exception("Respuesta de API Claude con formato inesperado")
    raise Exception(f"Error Claude ({r.status_code})")


def generar_respuesta_deepseek(api_key: str, historial: list, datos_contexto: str = "") -> tuple:
    import requests
    api_key = api_key.strip() if api_key else ""
    system = SYSTEM_PROMPT + (f"\n\n📚 DATOS STUD.I.A:\n{datos_contexto}" if datos_contexto else "")
    
    r = requests.post("https://api.deepseek.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"model": "deepseek-chat", "messages": [{"role": "system", "content": system}] + historial[-10:], "max_tokens": 2000}, timeout=60)
    
    if r.status_code == 200:
        d = r.json()
        if isinstance(d, dict) and "choices" in d and isinstance(d["choices"], list) and len(d["choices"]) > 0:
            message = d["choices"][0].get("message", {})
            if isinstance(message, dict):
                return message.get("content", ""), d.get("usage",{}).get("prompt_tokens",0), d.get("usage",{}).get("completion_tokens",0)
        raise Exception("Respuesta de API DeepSeek con formato inesperado")
    raise Exception(f"Error DeepSeek ({r.status_code})")


# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class AsistenteIAGUI:
    def __init__(self, master, embedded=False, parent_frame=None):
        self.master = master
        self.embedded = embedded
        self.parent_frame = parent_frame
        self.historial = []
        self.generando = False
        self.cancelado = False
        self.total_tokens_in = 0
        self.total_tokens_out = 0
        
        if not embedded:
            ctk.set_appearance_mode("dark")
            self.master.title(f"STUD.I.A - Asistente IA v{VERSION}")
            self.master.geometry("1300x900")
            self.master.configure(fg_color=COLORS["bg_dark"])
        
        self.crear_ui()
    
    def crear_ui(self):
        if self.embedded and self.parent_frame:
            container = self.parent_frame
            for w in container.winfo_children(): w.destroy()
        else:
            container = self.master
        
        main = ctk.CTkFrame(container, fg_color=COLORS["bg_dark"])
        main.pack(fill="both", expand=True)
        
        # HEADER
        header = ctk.CTkFrame(main, fg_color="transparent", height=70)
        header.pack(fill="x", padx=25, pady=(20, 10))
        header.pack_propagate(False)
        
        icon_f = ctk.CTkFrame(header, fg_color=COLORS["primary"], width=50, height=50, corner_radius=12)
        icon_f.pack(side="left")
        icon_f.pack_propagate(False)
        ctk.CTkLabel(icon_f, text="🤖", font=("Segoe UI", 24)).place(relx=0.5, rely=0.5, anchor="center")
        
        title_f = ctk.CTkFrame(header, fg_color="transparent")
        title_f.pack(side="left", padx=15)
        
        title_row = ctk.CTkFrame(title_f, fg_color="transparent")
        title_row.pack(anchor="w")
        ctk.CTkLabel(title_row, text="Asistente IA", font=FONTS["title"], text_color=COLORS["text"]).pack(side="left")
        
        v_badge = ctk.CTkFrame(title_row, fg_color=COLORS["primary_dim"], corner_radius=6)
        v_badge.pack(side="left", padx=(12, 0))
        ctk.CTkLabel(v_badge, text=f"v{VERSION}", font=FONTS["tiny"], text_color=COLORS["primary_light"]).pack(padx=8, pady=3)
        
        if DATOS_STUDIA_DISPONIBLES:
            d_badge = ctk.CTkFrame(title_row, fg_color=COLORS["success_dim"], corner_radius=6)
            d_badge.pack(side="left", padx=(8, 0))
            ctk.CTkLabel(d_badge, text="📚 Datos STUD.I.A", font=FONTS["tiny"], text_color=COLORS["success_light"]).pack(padx=8, pady=3)
        
        ctk.CTkLabel(title_f, text="Tu guía personal para crear contenido viral", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(anchor="w")
        
        # Indicadores derecha
        right_f = ctk.CTkFrame(header, fg_color="transparent")
        right_f.pack(side="right")
        for icon, label, color in [("💡","Ideas",COLORS["warning"]),("📝","Títulos",COLORS["info"]),("🎨","Miniaturas",COLORS["success"]),("🚀","Viral",COLORS["purple"])]:
            ind = ctk.CTkFrame(right_f, fg_color=COLORS["bg_card"], corner_radius=8)
            ind.pack(side="left", padx=3)
            inner = ctk.CTkFrame(ind, fg_color="transparent")
            inner.pack(padx=8, pady=5)
            ctk.CTkFrame(inner, fg_color=color, width=8, height=8, corner_radius=4).pack(side="left")
            ctk.CTkLabel(inner, text=f" {label}", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="left")
        
        # CONTENIDO
        content = ctk.CTkFrame(main, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=25, pady=(0, 20))
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)
        
        # SIDEBAR COMPACTO - 320px, padding mínimo
        sidebar = ctk.CTkFrame(content, fg_color=COLORS["bg_light"], corner_radius=14, width=320, border_width=1, border_color=COLORS["border"])
        sidebar.grid(row=0, column=0, sticky="ns", padx=(0, 15))
        sidebar.grid_propagate(False)
        
        sidebar_scroll = ctk.CTkScrollableFrame(sidebar, fg_color="transparent", scrollbar_button_color=COLORS["bg_hover"])
        sidebar_scroll.pack(fill="both", expand=True, padx=4, pady=8)
        
        # Card: ¿Qué puede hacer?
        card1 = ctk.CTkFrame(sidebar_scroll, fg_color=COLORS["bg_card"], corner_radius=10, border_width=1, border_color=COLORS["border"])
        card1.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(card1, text="✨ ¿Que puede hacer?", font=FONTS["body_bold"], text_color=COLORS["purple_light"]).pack(anchor="w", padx=8, pady=(8, 4))
        
        for icon, cap, color in [("💡","Generar ideas de videos",COLORS["warning"]),("📝","Ayudar con títulos y hooks",COLORS["info"]),("🎯","Optimizar miniaturas",COLORS["success"]),("📊","Analizar tu contenido",COLORS["purple"]),("🚀","Consejos de viralización",COLORS["primary"])]:
            row = ctk.CTkFrame(card1, fg_color="transparent")
            row.pack(fill="x", padx=8, pady=1)
            badge = ctk.CTkFrame(row, fg_color=color, width=18, height=18, corner_radius=4)
            badge.pack(side="left")
            badge.pack_propagate(False)
            ctk.CTkLabel(badge, text=icon, font=("Segoe UI", 9)).place(relx=0.5, rely=0.5, anchor="center")
            ctk.CTkLabel(row, text=cap, font=FONTS["tiny"], text_color=COLORS["text_secondary"]).pack(side="left", padx=4)
        
        ctk.CTkFrame(card1, fg_color="transparent", height=6).pack()
        
        # Card: Preguntas frecuentes
        card2 = ctk.CTkFrame(sidebar_scroll, fg_color=COLORS["bg_card"], corner_radius=10, border_width=1, border_color=COLORS["border"])
        card2.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(card2, text="💬 Preguntas frecuentes", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(anchor="w", padx=8, pady=(8, 4))
        
        for preg in ["¿Como hago un buen hook?", "Ideas para mi nicho de...", "Revisa este titulo: ...", "¿Que duracion es mejor?", "¿Como mejorar retencion?"]:
            btn = ctk.CTkButton(card2, text=preg, fg_color=COLORS["bg_card_alt"], hover_color=COLORS["bg_hover"], text_color=COLORS["text_secondary"], anchor="w", height=26, corner_radius=6, font=FONTS["tiny"], border_width=1, border_color=COLORS["border"], command=lambda p=preg: self._pregunta_rapida(p))
            btn.pack(fill="x", padx=8, pady=1)
        
        ctk.CTkFrame(card2, fg_color="transparent", height=6).pack()
        
        # Card: Costos
        card3 = ctk.CTkFrame(sidebar_scroll, fg_color=COLORS["bg_card"], corner_radius=10, border_width=1, border_color=COLORS["border"])
        card3.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(card3, text="💰 Costos aproximados", font=FONTS["body_bold"], text_color=COLORS["warning_light"]).pack(anchor="w", padx=8, pady=(8, 4))
        
        # Claude row
        c_row = ctk.CTkFrame(card3, fg_color=COLORS["bg_card_alt"], corner_radius=6)
        c_row.pack(fill="x", padx=8, pady=2)
        c_inner = ctk.CTkFrame(c_row, fg_color="transparent")
        c_inner.pack(fill="x", padx=6, pady=4)
        ctk.CTkLabel(c_inner, text="Claude", font=FONTS["small"], text_color=COLORS["text"]).pack(side="left")
        ctk.CTkLabel(c_inner, text="~$0.003/msg", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="right")
        
        # DeepSeek row
        d_row = ctk.CTkFrame(card3, fg_color=COLORS["success_dim"], corner_radius=6, border_width=1, border_color=COLORS["success"])
        d_row.pack(fill="x", padx=8, pady=2)
        d_inner = ctk.CTkFrame(d_row, fg_color="transparent")
        d_inner.pack(fill="x", padx=6, pady=4)
        ctk.CTkLabel(d_inner, text="DeepSeek", font=FONTS["small"], text_color=COLORS["success_light"]).pack(side="left")
        ctk.CTkLabel(d_inner, text="~10x más barato", font=FONTS["tiny"], text_color=COLORS["success_light"]).pack(side="right")
        
        # Tokens
        uso_f = ctk.CTkFrame(card3, fg_color="transparent")
        uso_f.pack(fill="x", padx=8, pady=(4, 6))
        ctk.CTkLabel(uso_f, text="📈 Sesión:", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="left")
        self.uso_label = ctk.CTkLabel(uso_f, text="0 tokens", font=FONTS["tiny"], text_color=COLORS["text_secondary"])
        self.uso_label.pack(side="right")
        
        # Tip
        tip_f = ctk.CTkFrame(sidebar_scroll, fg_color=COLORS["info_dim"], corner_radius=6, border_width=1, border_color=COLORS["info_light"])
        tip_f.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(tip_f, text="💡 Configura API en Ajustes", font=FONTS["tiny"], text_color=COLORS["info_light"]).pack(padx=6, pady=4)
        
        # Botón nueva conv
        btn_new = ctk.CTkButton(sidebar_scroll, text="🔄 Nueva conversación", fg_color=COLORS["bg_card_alt"], hover_color=COLORS["bg_hover"], text_color="#FFFFFF", border_width=1, border_color=COLORS["border_light"], corner_radius=8, height=36, font=FONTS["small"], command=self.limpiar_chat)
        btn_new.pack(fill="x", pady=(2, 0))

        # Botón estadísticas API
        btn_stats = ctk.CTkButton(sidebar_scroll, text="📊 Ver Estadísticas API", fg_color=COLORS["info_dim"], hover_color=COLORS["info"], text_color=COLORS["info_light"], border_width=1, border_color=COLORS["info"], corner_radius=8, height=36, font=FONTS["small"], command=self._mostrar_estadisticas_api)
        btn_stats.pack(fill="x", pady=(6, 0))
        
        # CHAT AREA
        chat_area = ctk.CTkFrame(content, fg_color=COLORS["bg_light"], corner_radius=14, border_width=1, border_color=COLORS["border"])
        chat_area.grid(row=0, column=1, sticky="nsew")
        
        chat_header = ctk.CTkFrame(chat_area, fg_color=COLORS["bg_card"], corner_radius=0)
        chat_header.pack(fill="x")
        chat_h_inner = ctk.CTkFrame(chat_header, fg_color="transparent")
        chat_h_inner.pack(fill="x", padx=16, pady=10)
        ctk.CTkLabel(chat_h_inner, text="💬 Conversación", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
        
        prov_f = ctk.CTkFrame(chat_h_inner, fg_color=COLORS["bg_card_alt"], corner_radius=6)
        prov_f.pack(side="right")
        self.provider_label = ctk.CTkLabel(prov_f, text="Auto-detect", font=FONTS["tiny"], text_color=COLORS["text_muted"])
        self.provider_label.pack(padx=8, pady=4)
        
        self.chat_scroll = ctk.CTkScrollableFrame(chat_area, fg_color="transparent", scrollbar_button_color=COLORS["bg_hover"])
        self.chat_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        self._añadir_bienvenida()
        
        input_area = ctk.CTkFrame(chat_area, fg_color=COLORS["bg_card"], corner_radius=0)
        input_area.pack(fill="x", side="bottom")
        input_inner = ctk.CTkFrame(input_area, fg_color="transparent")
        input_inner.pack(fill="x", padx=16, pady=12)
        
        self.input_field = ctk.CTkEntry(input_inner, placeholder_text="Escribe tu mensaje...", font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border"], border_width=2, corner_radius=10, height=44, text_color=COLORS["text"])
        self.input_field.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.input_field.bind("<Return>", self._on_enter_press)
        
        self.btn_enviar = ctk.CTkButton(input_inner, text="→", font=("Segoe UI", 18, "bold"), fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"], corner_radius=10, width=50, height=44, command=self.enviar_mensaje)
        self.btn_enviar.pack(side="right")
    
    def _añadir_bienvenida(self):
        welcome_f = ctk.CTkFrame(self.chat_scroll, fg_color="transparent")
        welcome_f.pack(fill="x", pady=40)
        center = ctk.CTkFrame(welcome_f, fg_color="transparent")
        center.pack()
        
        icon_f = ctk.CTkFrame(center, fg_color=COLORS["primary_dim"], width=60, height=60, corner_radius=30)
        icon_f.pack(pady=(0, 15))
        icon_f.pack_propagate(False)
        ctk.CTkLabel(icon_f, text="👋", font=("Segoe UI", 28)).place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(center, text="¡Hola! Soy tu asistente de STUD.I.A", font=FONTS["subtitle"], text_color=COLORS["text"]).pack()
        ctk.CTkLabel(center, text="Estoy aquí para ayudarte a crear contenido viral.", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(pady=(4, 0))
        ctk.CTkLabel(center, text="¿En qué te puedo ayudar hoy?", font=FONTS["body"], text_color=COLORS["text_muted"]).pack()
        
        actions_f = ctk.CTkFrame(center, fg_color="transparent")
        actions_f.pack(pady=(20, 0))
        for txt, preg in [("💡 Ideas","Dame ideas para un video viral"),("📝 Hook","¿Como hago un buen hook?"),("🎯 Título","Ayudame con un título")]:
            btn = ctk.CTkButton(actions_f, text=txt, fg_color=COLORS["bg_card_alt"], hover_color=COLORS["bg_hover"], text_color=COLORS["text_secondary"], height=34, corner_radius=8, font=FONTS["small"], border_width=1, border_color=COLORS["border"], command=lambda p=preg: self._pregunta_rapida(p))
            btn.pack(side="left", padx=4)
    
    def _añadir_mensaje(self, rol: str, mensaje: str):
        ts = datetime.now().strftime("%H:%M")
        msg_f = ctk.CTkFrame(self.chat_scroll, fg_color="transparent")
        msg_f.pack(fill="x", pady=6)
        
        if rol == "user":
            bubble = ctk.CTkFrame(msg_f, fg_color=COLORS["user_bubble"], corner_radius=14)
            bubble.pack(anchor="e", padx=(80, 0))
            inner = ctk.CTkFrame(bubble, fg_color="transparent")
            inner.pack(padx=14, pady=12)
            ctk.CTkLabel(inner, text=mensaje, font=FONTS["chat"], text_color=COLORS["text"], wraplength=450, justify="left").pack(anchor="w")
            ctk.CTkLabel(inner, text=ts, font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="e", pady=(4, 0))
        else:
            bubble = ctk.CTkFrame(msg_f, fg_color=COLORS["assistant_bubble"], corner_radius=14, border_width=1, border_color=COLORS["border"])
            bubble.pack(anchor="w", padx=(0, 80))
            inner = ctk.CTkFrame(bubble, fg_color="transparent")
            inner.pack(padx=14, pady=12)
            
            header = ctk.CTkFrame(inner, fg_color="transparent")
            header.pack(fill="x", pady=(0, 4))
            ctk.CTkLabel(header, text="🤖 Asistente", font=FONTS["tiny"], text_color=COLORS["purple_light"]).pack(side="left")
            ctk.CTkButton(header, text="📋", width=26, height=22, fg_color="transparent", hover_color=COLORS["bg_hover"], corner_radius=4, command=lambda m=mensaje: self._copiar(m)).pack(side="right")
            
            lineas = mensaje.count('\n') + len(mensaje) // 60 + 1
            altura = min(max(lineas * 22, 40), 400)
            txt = ctk.CTkTextbox(inner, font=FONTS["chat"], text_color=COLORS["text"], fg_color="transparent", height=altura, width=480, wrap="word", activate_scrollbars=False)
            txt.pack(anchor="w")
            txt.insert("1.0", mensaje)
            txt.configure(state="disabled")
            
            ctk.CTkLabel(inner, text=ts, font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="e", pady=(4, 0))
        
        self.chat_scroll._parent_canvas.yview_moveto(1.0)
    
    def _copiar(self, t):
        """Copia texto al portapapeles (thread-safe)."""
        def _do_copy():
            try:
                self.master.clipboard_clear()
                self.master.clipboard_append(t)
            except Exception as e:
                print(f"[ASISTENTE] Error copiando al portapapeles: {e}")
        self.master.after(0, _do_copy)
    
    def _pregunta_rapida(self, p):
        self.input_field.delete(0, "end")
        self.input_field.insert(0, p)
        self.enviar_mensaje()

    def _on_enter_press(self, event):
        """Maneja el evento Enter de forma segura."""
        self.enviar_mensaje()
        return "break"  # Evita propagación del evento

    def enviar_mensaje(self):
        msg = self.input_field.get().strip()
        if not msg:
            return

        # Fix: si el botón está normal pero generando=True, hay estado inconsistente
        if self.generando:
            try:
                btn_state = str(self.btn_enviar.cget("state"))
                if btn_state == "normal":
                    # Estado inconsistente, resetear
                    self.generando = False
                else:
                    return  # Realmente está generando
            except Exception:
                return
        
        self.input_field.delete(0, "end")
        self._añadir_mensaje("user", msg)
        self.historial.append({"role": "user", "content": msg})
        
        temas = detectar_tema_pregunta(msg)
        datos = obtener_datos_relevantes(temas) if temas else ""
        
        api_key = config.get_api_key("claude")
        api_key = api_key.strip() if api_key else ""
        provider = "Claude"
        
        if not api_key:
            api_key = config.get_api_key("deepseek")
            api_key = api_key.strip() if api_key else ""
            provider = "DeepSeek"
        
        if not api_key:
            self._añadir_mensaje("assistant", "⚠️ No hay API key configurada.\n\nVe a ⚙️ Ajustes y configura tu API de Claude o DeepSeek.")
            return
        
        self.provider_label.configure(text=provider)
        self.generando = True
        self.cancelado = False
        self.btn_enviar.configure(state="disabled", text="⏳")

        # Frame de loading con botón cancelar
        self.loading_f = ctk.CTkFrame(self.chat_scroll, fg_color="transparent")
        self.loading_f.pack(fill="x", pady=6)
        l_bubble = ctk.CTkFrame(self.loading_f, fg_color=COLORS["assistant_bubble"], corner_radius=14, border_width=1, border_color=COLORS["border"])
        l_bubble.pack(anchor="w")
        l_inner = ctk.CTkFrame(l_bubble, fg_color="transparent")
        l_inner.pack(padx=14, pady=12)

        txt = f"🔍 Buscando: {', '.join(temas)}" if temas else "🤖 Pensando..."
        self.loading_label = ctk.CTkLabel(l_inner, text=txt, font=FONTS["body"], text_color=COLORS["info_light"] if temas else COLORS["text_muted"])
        self.loading_label.pack()

        # Botón cancelar
        self.btn_cancelar = ctk.CTkButton(
            l_inner,
            text="✕ Cancelar",
            fg_color=COLORS["error"],
            hover_color=COLORS["error_light"],
            font=FONTS["tiny"],
            height=26,
            width=80,
            corner_radius=6,
            command=self._cancelar_generacion
        )
        self.btn_cancelar.pack(pady=(8, 0))

        # Timer para mostrar aviso si tarda mucho
        self.timeout_id = self.master.after(15000, self._mostrar_aviso_timeout)

        def gen():
            try:
                if self.cancelado:
                    return

                if provider == "Claude":
                    resp, t_in, t_out = generar_respuesta_claude(api_key, self.historial, datos)
                else:
                    resp, t_in, t_out = generar_respuesta_deepseek(api_key, self.historial, datos)

                if self.cancelado:
                    return

                self.historial.append({"role": "assistant", "content": resp})
                self.total_tokens_in += t_in
                self.total_tokens_out += t_out
                self.master.after(0, lambda: self._mostrar_resp(resp))
            except Exception as ex:
                if self.cancelado:
                    return
                error_msg = self._formatear_error(str(ex))
                try:
                    self.master.after(0, lambda e=error_msg: self._mostrar_err(e))
                except Exception:
                    self.generando = False

        threading.Thread(target=gen, daemon=True).start()
    
    def _cancelar_generacion(self):
        """Cancela la generación actual."""
        self.cancelado = True
        if hasattr(self, 'timeout_id'):
            try:
                self.master.after_cancel(self.timeout_id)
            except Exception:
                pass
        if hasattr(self, 'loading_f'):
            self.loading_f.destroy()
        self._añadir_mensaje("assistant", "⚠️ Generación cancelada por el usuario.")
        self.generando = False
        self.btn_enviar.configure(state="normal", text="→")

    def _mostrar_aviso_timeout(self):
        """Muestra aviso si la respuesta está tardando mucho."""
        if self.generando and hasattr(self, 'loading_label'):
            try:
                self.loading_label.configure(
                    text="⏳ Tardando más de lo normal... La API puede estar lenta.\nPuedes cancelar y reintentar.",
                    text_color=COLORS["warning"]
                )
            except Exception:
                pass

    def _formatear_error(self, error: str) -> str:
        """Convierte errores técnicos en mensajes amigables."""
        error_lower = error.lower()

        if "timeout" in error_lower or "timed out" in error_lower:
            return "⏱️ La conexión tardó demasiado.\n\nPosibles causas:\n• Conexión a internet lenta\n• Servidores de la API saturados\n\n💡 Intenta de nuevo en unos segundos."

        if "401" in error or "unauthorized" in error_lower or "invalid" in error_lower and "key" in error_lower:
            return "🔑 API Key inválida o expirada.\n\nVe a ⚙️ Ajustes y verifica que tu API key esté correcta."

        if "429" in error or "rate limit" in error_lower or "too many" in error_lower:
            return "🚫 Límite de uso alcanzado.\n\nHas hecho muchas peticiones. Espera unos minutos antes de continuar."

        if "500" in error or "502" in error or "503" in error or "server error" in error_lower:
            return "🔧 Error en los servidores de la API.\n\nNo es tu culpa. Intenta de nuevo en unos minutos."

        if "connection" in error_lower or "network" in error_lower:
            return "📡 Error de conexión.\n\nVerifica tu conexión a internet e intenta de nuevo."

        if "formato inesperado" in error_lower:
            return "⚠️ La API respondió con un formato inesperado.\n\nEsto puede ser temporal. Intenta de nuevo."

        # Error genérico
        return f"❌ Error: {error}\n\n💡 Si el problema persiste, verifica tu conexión y API key en Ajustes."

    def _mostrar_resp(self, r):
        # Cancelar timer de timeout
        if hasattr(self, 'timeout_id'):
            try:
                self.master.after_cancel(self.timeout_id)
            except Exception:
                pass
        if hasattr(self, 'loading_f'):
            self.loading_f.destroy()
        self._añadir_mensaje("assistant", r)
        self.uso_label.configure(text=f"{self.total_tokens_in + self.total_tokens_out:,} tokens")
        self.generando = False
        self.btn_enviar.configure(state="normal", text="→")

    def _mostrar_err(self, e):
        # Cancelar timer de timeout
        if hasattr(self, 'timeout_id'):
            try:
                self.master.after_cancel(self.timeout_id)
            except Exception:
                pass
        if hasattr(self, 'loading_f'):
            self.loading_f.destroy()
        self._añadir_mensaje("assistant", e)
        self.generando = False
        self.btn_enviar.configure(state="normal", text="→")
    
    def limpiar_chat(self):
        self.historial = []
        self.total_tokens_in = 0
        self.total_tokens_out = 0
        for w in self.chat_scroll.winfo_children(): w.destroy()
        self._añadir_bienvenida()
        self.uso_label.configure(text="0 tokens")

    def _mostrar_estadisticas_api(self):
        """Muestra un dialogo con las estadisticas de consumo de API."""
        stats = get_stats_summary()

        # Crear ventana de dialogo
        dialog = ctk.CTkToplevel(self.master)
        dialog.title("Estadisticas de API")
        dialog.geometry("500x600")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(self.master)
        dialog.grab_set()

        # Centrar ventana
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (600 // 2)
        dialog.geometry(f"500x600+{x}+{y}")

        # Header
        header_f = ctk.CTkFrame(dialog, fg_color=COLORS["bg_card"], corner_radius=0)
        header_f.pack(fill="x")
        header_inner = ctk.CTkFrame(header_f, fg_color="transparent")
        header_inner.pack(fill="x", padx=20, pady=15)
        ctk.CTkLabel(header_inner, text="📊 Estadisticas de Consumo API", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(header_inner, text="Resumen del uso de APIs de IA", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")

        # Contenido scrollable
        content = ctk.CTkScrollableFrame(dialog, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=15, pady=10)

        # Card: Costo Total
        card_total = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=10, border_width=1, border_color=COLORS["border"])
        card_total.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(card_total, text="💰 Costo Total Acumulado", font=FONTS["body_bold"], text_color=COLORS["warning_light"]).pack(anchor="w", padx=12, pady=(12, 4))
        ctk.CTkLabel(card_total, text=f"${stats['total_cost']:.4f} USD", font=("Segoe UI", 28, "bold"), text_color=COLORS["warning"]).pack(anchor="w", padx=12, pady=(0, 12))

        # Card: Tokens usados
        card_tokens = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=10, border_width=1, border_color=COLORS["border"])
        card_tokens.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(card_tokens, text="🔢 Tokens Usados (Total)", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(anchor="w", padx=12, pady=(12, 8))

        tokens_row = ctk.CTkFrame(card_tokens, fg_color="transparent")
        tokens_row.pack(fill="x", padx=12, pady=(0, 12))

        # Tokens entrada
        in_f = ctk.CTkFrame(tokens_row, fg_color=COLORS["bg_card_alt"], corner_radius=8)
        in_f.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkLabel(in_f, text="Entrada", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=10, pady=(8, 2))
        ctk.CTkLabel(in_f, text=f"{stats['total_input_tokens']:,}", font=FONTS["heading"], text_color=COLORS["success"]).pack(anchor="w", padx=10, pady=(0, 8))

        # Tokens salida
        out_f = ctk.CTkFrame(tokens_row, fg_color=COLORS["bg_card_alt"], corner_radius=8)
        out_f.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(out_f, text="Salida", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=10, pady=(8, 2))
        ctk.CTkLabel(out_f, text=f"{stats['total_output_tokens']:,}", font=FONTS["heading"], text_color=COLORS["purple"]).pack(anchor="w", padx=10, pady=(0, 8))

        # Card: Llamadas por proveedor
        card_prov = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=10, border_width=1, border_color=COLORS["border"])
        card_prov.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(card_prov, text="🤖 Llamadas por Proveedor", font=FONTS["body_bold"], text_color=COLORS["purple_light"]).pack(anchor="w", padx=12, pady=(12, 8))

        prov_calls = stats.get("provider_calls", {})
        for prov, calls in prov_calls.items():
            prov_row = ctk.CTkFrame(card_prov, fg_color=COLORS["bg_card_alt"], corner_radius=6)
            prov_row.pack(fill="x", padx=12, pady=2)
            prov_inner = ctk.CTkFrame(prov_row, fg_color="transparent")
            prov_inner.pack(fill="x", padx=10, pady=6)
            prov_name = prov.capitalize()
            prov_color = COLORS["primary"] if prov == "claude" else COLORS["success"]
            ctk.CTkLabel(prov_inner, text=prov_name, font=FONTS["body"], text_color=prov_color).pack(side="left")
            ctk.CTkLabel(prov_inner, text=f"{calls:,} llamadas", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(side="right")

        if not prov_calls:
            ctk.CTkLabel(card_prov, text="Sin llamadas registradas", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(padx=12, pady=8)

        ctk.CTkFrame(card_prov, fg_color="transparent", height=8).pack()

        # Card: Estadisticas del dia
        card_today = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=10, border_width=1, border_color=COLORS["border"])
        card_today.pack(fill="x", pady=(0, 10))
        today_stats = stats.get("today", {})
        ctk.CTkLabel(card_today, text=f"📅 Hoy ({today_stats.get('date', 'N/A')})", font=FONTS["body_bold"], text_color=COLORS["success_light"]).pack(anchor="w", padx=12, pady=(12, 8))

        today_grid = ctk.CTkFrame(card_today, fg_color="transparent")
        today_grid.pack(fill="x", padx=12, pady=(0, 12))

        # Fila 1: Llamadas y Costo
        row1 = ctk.CTkFrame(today_grid, fg_color="transparent")
        row1.pack(fill="x", pady=2)

        t_calls_f = ctk.CTkFrame(row1, fg_color=COLORS["bg_card_alt"], corner_radius=6)
        t_calls_f.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkLabel(t_calls_f, text="Llamadas", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=8, pady=(6, 2))
        ctk.CTkLabel(t_calls_f, text=f"{today_stats.get('calls', 0)}", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w", padx=8, pady=(0, 6))

        t_cost_f = ctk.CTkFrame(row1, fg_color=COLORS["bg_card_alt"], corner_radius=6)
        t_cost_f.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(t_cost_f, text="Costo", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=8, pady=(6, 2))
        ctk.CTkLabel(t_cost_f, text=f"${today_stats.get('cost', 0):.4f}", font=FONTS["body_bold"], text_color=COLORS["warning"]).pack(anchor="w", padx=8, pady=(0, 6))

        # Fila 2: Tokens entrada/salida
        row2 = ctk.CTkFrame(today_grid, fg_color="transparent")
        row2.pack(fill="x", pady=2)

        t_in_f = ctk.CTkFrame(row2, fg_color=COLORS["bg_card_alt"], corner_radius=6)
        t_in_f.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkLabel(t_in_f, text="Tokens entrada", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=8, pady=(6, 2))
        ctk.CTkLabel(t_in_f, text=f"{today_stats.get('input_tokens', 0):,}", font=FONTS["body_bold"], text_color=COLORS["success"]).pack(anchor="w", padx=8, pady=(0, 6))

        t_out_f = ctk.CTkFrame(row2, fg_color=COLORS["bg_card_alt"], corner_radius=6)
        t_out_f.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(t_out_f, text="Tokens salida", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=8, pady=(6, 2))
        ctk.CTkLabel(t_out_f, text=f"{today_stats.get('output_tokens', 0):,}", font=FONTS["body_bold"], text_color=COLORS["purple"]).pack(anchor="w", padx=8, pady=(0, 6))

        # Card: Ultimos 7 dias
        card_week = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=10, border_width=1, border_color=COLORS["border"])
        card_week.pack(fill="x", pady=(0, 10))
        week_stats = stats.get("last_7_days", {})
        ctk.CTkLabel(card_week, text="📆 Ultimos 7 dias", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(anchor="w", padx=12, pady=(12, 8))

        week_info = ctk.CTkFrame(card_week, fg_color=COLORS["bg_card_alt"], corner_radius=6)
        week_info.pack(fill="x", padx=12, pady=(0, 12))
        week_inner = ctk.CTkFrame(week_info, fg_color="transparent")
        week_inner.pack(fill="x", padx=10, pady=8)

        ctk.CTkLabel(week_inner, text=f"{week_stats.get('calls', 0)} llamadas | {week_stats.get('input_tokens', 0) + week_stats.get('output_tokens', 0):,} tokens | ${week_stats.get('cost', 0):.4f}", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack()

        # Botones de accion
        btn_frame = ctk.CTkFrame(dialog, fg_color=COLORS["bg_card"], corner_radius=0)
        btn_frame.pack(fill="x", side="bottom")
        btn_inner = ctk.CTkFrame(btn_frame, fg_color="transparent")
        btn_inner.pack(fill="x", padx=15, pady=12)

        def confirmar_reset():
            if messagebox.askyesno("Confirmar Reset", "¿Estas seguro de que deseas resetear todas las estadisticas?\n\nEsta accion no se puede deshacer."):
                reset_stats()
                dialog.destroy()
                messagebox.showinfo("Estadisticas Reseteadas", "Las estadisticas han sido reseteadas correctamente.")

        btn_reset = ctk.CTkButton(btn_inner, text="🗑️ Resetear Estadisticas", fg_color=COLORS["error"], hover_color=COLORS["error_light"], text_color="#FFFFFF", corner_radius=8, height=36, font=FONTS["small"], command=confirmar_reset)
        btn_reset.pack(side="left")

        btn_close = ctk.CTkButton(btn_inner, text="Cerrar", fg_color=COLORS["bg_card_alt"], hover_color=COLORS["bg_hover"], text_color=COLORS["text"], border_width=1, border_color=COLORS["border"], corner_radius=8, height=36, font=FONTS["small"], command=dialog.destroy)
        btn_close.pack(side="right")


def crear_modulo(parent_frame, root):
    return AsistenteIAGUI(root, embedded=True, parent_frame=parent_frame)


def main():
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title(f"STUD.I.A - Asistente IA v{VERSION}")
    root.geometry("1300x900")
    root.configure(fg_color=COLORS["bg_dark"])
    AsistenteIAGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
