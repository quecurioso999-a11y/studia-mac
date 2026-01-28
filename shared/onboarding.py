#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Sistema de Onboarding y UX
- Tutorial de primera vez
- Tooltips contextuales
- Presets de nicho
"""

import customtkinter as ctk
import tkinter as tk
from pathlib import Path
import json

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN
# ═══════════════════════════════════════════════════════════════════════════════

CONFIG_FILE = Path.home() / "studia_ultimate_config.json"

COLORS = {
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f13",
    "bg_light": "#18181b",
    "bg_card": "#1c1c22",
    "bg_overlay": "rgba(0,0,0,0.8)",
    "primary": "#6366f1",
    "primary_hover": "#818cf8",
    "success": "#22c55e",
    "warning": "#f59e0b",
    "cyan": "#22d3ee",
    "purple": "#a78bfa",
    "pink": "#f472b6",
    "orange": "#fb923c",
    "text": "#ffffff",
    "text_secondary": "#e4e4e7",
    "text_muted": "#a1a1aa",
}

# ═══════════════════════════════════════════════════════════════════════════════
# CONTENIDO DEL ONBOARDING
# ═══════════════════════════════════════════════════════════════════════════════

ONBOARDING_STEPS = [
    {
        "titulo": "Bienvenido a STUD.I.A",
        "icono": "🎬",
        "descripcion": "Tu asistente completo para crear videos faceless.\n\nTe guiaré paso a paso desde la idea hasta el video final.",
        "color": COLORS["primary"]
    },
    {
        "titulo": "El Flujo de Creación",
        "icono": "🔄",
        "descripcion": "El proceso es simple:\n\n💡 Idea → 📝 Guion → 🔊 Audio → 🖼 Imágenes → 🎬 Video\n\nUsa 'Crear Video' para seguir el flujo guiado,\no los módulos individuales si ya sabes lo que necesitas.",
        "color": COLORS["cyan"]
    },
    {
        "titulo": "Crear Video (Recomendado)",
        "icono": "▶",
        "descripcion": "El modo 'Crear Video' te lleva paso a paso:\n\n1. Define tu idea o usa el Radar\n2. Genera el guion con IA\n3. Crea el audio narrado\n4. Genera imágenes\n5. ¡Listo para editar!\n\nTodo se guarda automáticamente en tu proyecto.",
        "color": COLORS["success"]
    },
    {
        "titulo": "¡Empieza Ahora!",
        "icono": "🚀",
        "descripcion": "Haz clic en 'Crear Video' en el menú\npara comenzar tu primer proyecto.\n\n¿Dudas? Únete a la comunidad en Skool\npara tutoriales y soporte.",
        "color": COLORS["orange"]
    },
]

# ═══════════════════════════════════════════════════════════════════════════════
# PRESETS DE NICHO
# ═══════════════════════════════════════════════════════════════════════════════

PRESETS_NICHO = {
    "gaming": {
        "nombre": "🎮 Gaming",
        "nicho": "Gaming / Videojuegos",
        "tono": "Energético",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "hook": "⚡ Afirmación Impactante",
        "estructura": "🎭 3 Actos Clásico",
        "arco": "📈 Montaña Rusa",
        "descripcion": "Para videos de teorías, curiosidades y análisis de videojuegos"
    },
    "finanzas": {
        "nombre": "💰 Finanzas",
        "nicho": "Finanzas / Inversiones",
        "tono": "Educativo",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "hook": "🔍 Pregunta Intrigante",
        "estructura": "📢 Problema-Solución",
        "arco": "📈 Ascenso Triunfal",
        "descripcion": "Para contenido sobre dinero, inversiones y educación financiera"
    },
    "curiosidades": {
        "nombre": "🤔 Curiosidades",
        "nicho": "Curiosidades / Datos",
        "tono": "Conversacional",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "hook": "🔍 Pregunta Intrigante",
        "estructura": "🔢 Listicle Numerado",
        "arco": "🕳️ Man in a Hole",
        "descripcion": "Para videos tipo '10 cosas que no sabías...'"
    },
    "anime": {
        "nombre": "🎌 Anime/Manga",
        "nicho": "Anime / Manga",
        "tono": "Dramático",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "hook": "⚡ Afirmación Impactante",
        "estructura": "🎭 3 Actos Clásico",
        "arco": "🎭 Tragedia Épica",
        "descripcion": "Para teorías, análisis y curiosidades de anime"
    },
    "historias": {
        "nombre": "📖 Historias Reales",
        "nicho": "Historias / True Crime",
        "tono": "Misterioso",
        "duracion": "⏱ Video 12-15 Min (Largo)",
        "hook": "📖 Historia Personal",
        "estructura": "🎭 3 Actos Clásico",
        "arco": "🕳️ Man in a Hole",
        "descripcion": "Para documentales, biografías y true crime"
    },
    "tech": {
        "nombre": "💻 Tecnología",
        "nicho": "Tecnología / IA",
        "tono": "Educativo",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "hook": "🔍 Pregunta Intrigante",
        "estructura": "📢 Problema-Solución",
        "arco": "📈 Ascenso Triunfal",
        "descripcion": "Para noticias tech, tutoriales y análisis"
    },
    "shorts": {
        "nombre": "📱 Shorts/TikTok",
        "nicho": "Shorts / Viral",
        "tono": "Energético",
        "duracion": "⚡ Short 30-60s (TikTok/Reels)",
        "hook": "⚡ Afirmación Impactante",
        "estructura": "💢 Punch-Line Directo",
        "arco": "📉 Golpe Descendente",
        "descripcion": "Para contenido corto viral en TikTok/Reels/Shorts"
    },
    "motivacion": {
        "nombre": "💪 Motivación",
        "nicho": "Motivación / Superación",
        "tono": "Inspirador",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "hook": "📖 Historia Personal",
        "estructura": "🦸 Viaje del Héroe",
        "arco": "📈 Ascenso Triunfal",
        "descripcion": "Para contenido motivacional y de desarrollo personal"
    },
}

# ═══════════════════════════════════════════════════════════════════════════════
# TOOLTIPS
# ═══════════════════════════════════════════════════════════════════════════════

TOOLTIPS = {
    # Módulos principales
    "crear_video": "Wizard paso a paso para crear un video completo",
    "guiones": "Genera guiones virales con IA usando técnicas probadas",
    "limpiador_guiones": "Limpia y formatea guiones para narración",
    "audio": "Genera voiceover con ElevenLabs o voz local",
    "prompts": "Crea prompts para generar imágenes del video",
    "imagenes": "Genera imágenes con IA para tu video",
    "thumbnails": "Analiza y crea thumbnails que destacan",
    "radar_tendencias": "Descubre temas virales y tendencias",
    "validador_viral": "Evalúa el potencial viral de tu contenido",

    # Botones comunes
    "copiar_prompt": "Copia el prompt para usar en Claude.ai o ChatGPT",
    "generar": "Genera contenido usando la API configurada",
    "guardar": "Guarda el contenido actual",
    "siguiente": "Avanza al siguiente paso del wizard",
    "anterior": "Vuelve al paso anterior",
}


# ═══════════════════════════════════════════════════════════════════════════════
# CLASE ONBOARDING
# ═══════════════════════════════════════════════════════════════════════════════

class OnboardingOverlay:
    """Overlay de onboarding para nuevos usuarios."""

    def __init__(self, parent, on_complete=None):
        self.parent = parent
        self.on_complete = on_complete
        self.current_step = 0
        self.overlay = None

    def should_show(self):
        """Verifica si debe mostrar el onboarding."""
        try:
            if CONFIG_FILE.exists():
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    cfg = json.load(f)
                    return not cfg.get("preferences", {}).get("onboarding_completado", False)
            return True
        except:
            return True

    def mark_complete(self):
        """Marca el onboarding como completado."""
        try:
            cfg = {}
            if CONFIG_FILE.exists():
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    cfg = json.load(f)

            if "preferences" not in cfg:
                cfg["preferences"] = {}
            cfg["preferences"]["onboarding_completado"] = True

            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(cfg, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[Onboarding] Error guardando estado: {e}")

    def show(self):
        """Muestra el overlay de onboarding."""
        if not self.should_show():
            return

        # Crear overlay oscuro
        self.overlay = ctk.CTkFrame(self.parent, fg_color=COLORS["bg_dark"])
        self.overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Contenedor central
        self.container = ctk.CTkFrame(self.overlay, fg_color=COLORS["bg_card"], corner_radius=20, width=550, height=450)
        self.container.place(relx=0.5, rely=0.5, anchor="center")
        self.container.pack_propagate(False)

        self._render_step()

    def _render_step(self):
        """Renderiza el paso actual."""
        # Limpiar contenedor
        for widget in self.container.winfo_children():
            widget.destroy()

        step = ONBOARDING_STEPS[self.current_step]

        # Indicadores de paso
        indicators = ctk.CTkFrame(self.container, fg_color="transparent")
        indicators.pack(pady=(25, 15))

        for i in range(len(ONBOARDING_STEPS)):
            color = step["color"] if i == self.current_step else COLORS["bg_light"]
            dot = ctk.CTkFrame(indicators, fg_color=color, width=10, height=10, corner_radius=5)
            dot.pack(side="left", padx=4)

        # Icono grande
        ctk.CTkLabel(
            self.container, text=step["icono"],
            font=("Segoe UI", 64), text_color=step["color"]
        ).pack(pady=(10, 15))

        # Título
        ctk.CTkLabel(
            self.container, text=step["titulo"],
            font=("Segoe UI", 24, "bold"), text_color=COLORS["text"]
        ).pack(pady=(0, 15))

        # Descripción
        ctk.CTkLabel(
            self.container, text=step["descripcion"],
            font=("Segoe UI", 14), text_color=COLORS["text_secondary"],
            justify="center", wraplength=450
        ).pack(pady=(0, 30), padx=30)

        # Botones
        btn_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        btn_frame.pack(pady=(0, 25))

        if self.current_step > 0:
            ctk.CTkButton(
                btn_frame, text="← Anterior",
                font=("Segoe UI", 13), fg_color=COLORS["bg_light"],
                hover_color=COLORS["bg_medium"], text_color=COLORS["text_secondary"],
                height=42, width=120, corner_radius=10,
                command=self._prev_step
            ).pack(side="left", padx=5)

        if self.current_step < len(ONBOARDING_STEPS) - 1:
            ctk.CTkButton(
                btn_frame, text="Siguiente →",
                font=("Segoe UI", 13, "bold"), fg_color=step["color"],
                hover_color=COLORS["primary_hover"],
                height=42, width=140, corner_radius=10,
                command=self._next_step
            ).pack(side="left", padx=5)
        else:
            ctk.CTkButton(
                btn_frame, text="¡Empezar!",
                font=("Segoe UI", 13, "bold"), fg_color=COLORS["success"],
                hover_color="#16a34a",
                height=42, width=140, corner_radius=10,
                command=self._finish
            ).pack(side="left", padx=5)

        # Saltar
        ctk.CTkButton(
            self.container, text="Saltar tutorial",
            font=("Segoe UI", 11), fg_color="transparent",
            hover_color=COLORS["bg_light"], text_color=COLORS["text_muted"],
            height=30, width=100,
            command=self._finish
        ).pack(pady=(0, 15))

    def _next_step(self):
        self.current_step += 1
        self._render_step()

    def _prev_step(self):
        self.current_step -= 1
        self._render_step()

    def _finish(self):
        self.mark_complete()
        if self.overlay:
            self.overlay.destroy()
        if self.on_complete:
            self.on_complete()


# ═══════════════════════════════════════════════════════════════════════════════
# CLASE TOOLTIP
# ═══════════════════════════════════════════════════════════════════════════════

class Tooltip:
    """Tooltip simple que aparece al hacer hover."""

    def __init__(self, widget, text, delay=500):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tooltip_window = None
        self.scheduled_id = None

        widget.bind("<Enter>", self._schedule_show)
        widget.bind("<Leave>", self._hide)
        widget.bind("<Button-1>", self._hide)

    def _schedule_show(self, event=None):
        self._cancel_schedule()
        self.scheduled_id = self.widget.after(self.delay, self._show)

    def _cancel_schedule(self):
        if self.scheduled_id:
            self.widget.after_cancel(self.scheduled_id)
            self.scheduled_id = None

    def _show(self, event=None):
        if self.tooltip_window:
            return

        x = self.widget.winfo_rootx() + self.widget.winfo_width() // 2
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5

        self.tooltip_window = tk.Toplevel(self.widget)
        self.tooltip_window.wm_overrideredirect(True)
        self.tooltip_window.wm_geometry(f"+{x}+{y}")
        self.tooltip_window.configure(bg=COLORS["bg_card"])

        # Frame con borde
        frame = tk.Frame(self.tooltip_window, bg=COLORS["bg_card"], padx=10, pady=6)
        frame.pack()

        label = tk.Label(
            frame, text=self.text,
            font=("Segoe UI", 11), fg=COLORS["text_secondary"],
            bg=COLORS["bg_card"], justify="left"
        )
        label.pack()

        # Reposicionar si se sale de la pantalla
        self.tooltip_window.update_idletasks()
        screen_width = self.widget.winfo_screenwidth()
        tooltip_width = self.tooltip_window.winfo_width()

        if x + tooltip_width > screen_width:
            x = screen_width - tooltip_width - 10
            self.tooltip_window.wm_geometry(f"+{x}+{y}")

    def _hide(self, event=None):
        self._cancel_schedule()
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None


# ═══════════════════════════════════════════════════════════════════════════════
# SELECTOR DE PRESETS
# ═══════════════════════════════════════════════════════════════════════════════

class PresetSelector:
    """Popup para seleccionar un preset de nicho."""

    def __init__(self, parent, on_select=None):
        self.parent = parent
        self.on_select = on_select
        self.popup = None

    def show(self):
        """Muestra el selector de presets."""
        self.popup = ctk.CTkToplevel(self.parent)
        self.popup.title("Seleccionar Preset de Nicho")
        self.popup.geometry("700x500")
        self.popup.configure(fg_color=COLORS["bg_dark"])
        self.popup.transient(self.parent)
        self.popup.grab_set()

        # Centrar
        self.popup.update_idletasks()
        x = (self.popup.winfo_screenwidth() - 700) // 2
        y = (self.popup.winfo_screenheight() - 500) // 2
        self.popup.geometry(f"+{x}+{y}")

        # Header
        header = ctk.CTkFrame(self.popup, fg_color="transparent")
        header.pack(fill="x", padx=25, pady=(20, 15))

        ctk.CTkLabel(
            header, text="⚡ Presets de Nicho",
            font=("Segoe UI", 20, "bold"), text_color=COLORS["text"]
        ).pack(side="left")

        ctk.CTkLabel(
            header, text="Configuración optimizada para tu tipo de contenido",
            font=("Segoe UI", 12), text_color=COLORS["text_muted"]
        ).pack(side="left", padx=15)

        # Grid de presets
        scroll = ctk.CTkScrollableFrame(self.popup, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Crear grid 2 columnas
        row_frame = None
        for i, (key, preset) in enumerate(PRESETS_NICHO.items()):
            if i % 2 == 0:
                row_frame = ctk.CTkFrame(scroll, fg_color="transparent")
                row_frame.pack(fill="x", pady=5)

            self._crear_card_preset(row_frame, key, preset)

    def _crear_card_preset(self, parent, key, preset):
        """Crea una card de preset."""
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=12, height=120)
        card.pack(side="left", fill="x", expand=True, padx=5)
        card.pack_propagate(False)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=15, pady=12)

        # Header de la card
        ctk.CTkLabel(
            inner, text=preset["nombre"],
            font=("Segoe UI", 15, "bold"), text_color=COLORS["text"]
        ).pack(anchor="w")

        # Descripción
        ctk.CTkLabel(
            inner, text=preset["descripcion"],
            font=("Segoe UI", 11), text_color=COLORS["text_muted"],
            wraplength=280, justify="left"
        ).pack(anchor="w", pady=(5, 10))

        # Botón usar
        ctk.CTkButton(
            inner, text="Usar este preset",
            font=("Segoe UI", 11), fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=30, width=130, corner_radius=6,
            command=lambda k=key: self._select(k)
        ).pack(anchor="w")

        # Hacer toda la card clickeable
        card.bind("<Enter>", lambda e, c=card: c.configure(fg_color=COLORS["bg_light"]))
        card.bind("<Leave>", lambda e, c=card: c.configure(fg_color=COLORS["bg_card"]))

    def _select(self, key):
        """Selecciona un preset."""
        if self.on_select:
            self.on_select(PRESETS_NICHO[key])
        if self.popup:
            self.popup.destroy()


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES DE UTILIDAD
# ═══════════════════════════════════════════════════════════════════════════════

def add_tooltip(widget, text):
    """Añade un tooltip a un widget."""
    return Tooltip(widget, text)

def get_preset(key):
    """Obtiene un preset por su clave."""
    return PRESETS_NICHO.get(key)

def get_all_presets():
    """Obtiene todos los presets."""
    return PRESETS_NICHO
