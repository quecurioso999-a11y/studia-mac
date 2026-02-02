#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║           🎵 GENERADOR DE PROMPTS PARA SUNO - STUD.I.A ULTIMATE              ║
║                    Genera prompts optimizados para Suno AI                    ║
╚═══════════════════════════════════════════════════════════════════════════════╝

Genera prompts de música optimizados para copiar/pegar en:
- Suno AI (https://suno.ai)
- Udio (https://udio.com)

Sin generación local - solo prompts listos para usar.
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from pathlib import Path
from datetime import datetime
import threading
import json
import os
import sys

# Importar sistema compartido
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from shared.config import config
    from shared.data import shared_data
    STANDALONE = False
except ImportError:
    STANDALONE = True

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN VISUAL
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f12",
    "bg_light": "#18181b",
    "bg_card": "#1e1e23",
    "bg_card_alt": "#252530",
    "bg_input": "#0c0c0f",
    "bg_hover": "#2d2d35",
    "primary": "#8B5CF6",
    "primary_hover": "#A78BFA",
    "primary_dim": "#4c1d95",
    "success": "#10B981",
    "warning": "#F59E0B",
    "error": "#EF4444",
    "info": "#06B6D4",
    "orange": "#F97316",
    "pink": "#EC4899",
    "cyan": "#22D3EE",
    "text": "#FFFFFF",
    "text_secondary": "#CBD5E1",
    "text_muted": "#94A3B8",
    "border": "#3f3f46",
}

FONTS = {
    "title": ("Segoe UI", 22, "bold"),
    "subtitle": ("Segoe UI", 16, "bold"),
    "body": ("Segoe UI", 13),
    "body_bold": ("Segoe UI", 13, "bold"),
    "small": ("Segoe UI", 11),
    "tiny": ("Segoe UI", 10),
}

# ═══════════════════════════════════════════════════════════════════════════════
# ESTILOS DE MÚSICA PARA SUNO
# ═══════════════════════════════════════════════════════════════════════════════

MUSIC_STYLES = {
    "epic": {
        "nombre": "🎬 Épico/Cinematográfico",
        "tags": "epic orchestral, cinematic, strings, brass, powerful drums, heroic, trailer music",
        "desc": "Para momentos dramáticos, revelaciones épicas"
    },
    "anime": {
        "nombre": "🎌 Anime/J-Rock",
        "tags": "japanese rock, anime opening, energetic, electric guitar, drums, j-rock, upbeat",
        "desc": "Estilo opening/ending de anime"
    },
    "lofi": {
        "nombre": "🎧 Lo-Fi/Chill",
        "tags": "lo-fi hip hop, chill beats, relaxing, vinyl crackle, mellow piano, jazzy",
        "desc": "Para fondos tranquilos, estudio"
    },
    "dramatic": {
        "nombre": "😰 Dramático/Tensión",
        "tags": "dramatic tension, suspenseful, dark orchestra, building intensity, mysterious",
        "desc": "Suspenso, misterio, revelaciones"
    },
    "action": {
        "nombre": "⚡ Acción/Energético",
        "tags": "action music, fast paced, intense drums, adrenaline, powerful, driving rhythm",
        "desc": "Escenas de pelea, persecución"
    },
    "emotional": {
        "nombre": "💔 Emocional/Piano",
        "tags": "emotional piano, touching, heartfelt strings, melancholic, sad, beautiful",
        "desc": "Momentos emotivos, despedidas"
    },
    "horror": {
        "nombre": "👻 Terror/Oscuro",
        "tags": "dark ambient, horror, creepy, unsettling, eerie atmosphere, dissonant",
        "desc": "Contenido de terror, creepypastas"
    },
    "electronic": {
        "nombre": "🎹 Electrónica/EDM",
        "tags": "electronic, edm, synth, modern beats, bass drop, energetic, dance",
        "desc": "Moderno, tecnológico"
    },
    "hiphop": {
        "nombre": "🎤 Hip-Hop/Trap",
        "tags": "hip hop, trap, 808 bass, urban, rhythmic beats, hard hitting",
        "desc": "Urbano, moderno"
    },
    "orchestral": {
        "nombre": "🎻 Orquestal/Clásico",
        "tags": "classical orchestra, symphony, elegant strings, grand, majestic, timeless",
        "desc": "Épico clásico, documentales"
    },
    "fantasy": {
        "nombre": "🧙 Fantasía/Medieval",
        "tags": "fantasy adventure, medieval, celtic, mystical, adventure, magical",
        "desc": "RPG, fantasía, aventuras"
    },
    "retro": {
        "nombre": "👾 Retro/Synthwave",
        "tags": "synthwave, retro 80s, neon, nostalgic synth, outrun, cyberpunk",
        "desc": "Estética 80s, cyberpunk"
    },
}

MUSIC_MOODS = {
    "triumphant": "triumphant, victorious, celebratory",
    "melancholic": "melancholic, sad, bittersweet",
    "mysterious": "mysterious, enigmatic, intriguing",
    "aggressive": "aggressive, intense, fierce",
    "peaceful": "peaceful, serene, calming",
    "nostalgic": "nostalgic, wistful, remembering",
    "dark": "dark, ominous, foreboding",
    "hopeful": "hopeful, uplifting, inspiring",
    "playful": "playful, fun, lighthearted",
    "epic": "epic, grandiose, monumental",
}

DURATIONS = [
    ("30s", "30 segundos"),
    ("1min", "1 minuto"),
    ("2min", "2 minutos"),
    ("3min", "3 minutos"),
    ("4min", "4 minutos"),
]

# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class MusicGeneratorGUI:
    """Generador de prompts para Suno AI."""

    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame

        # Estado
        self.generated_prompt = ""
        self.history = []

        # Crear interfaz
        if embedded and parent_frame:
            self.frame_principal = ctk.CTkFrame(parent_frame, fg_color=COLORS["bg_dark"])
        else:
            self.frame_principal = ctk.CTkFrame(root, fg_color=COLORS["bg_dark"])

        self.frame_principal.pack(fill="both", expand=True)
        self._crear_interfaz()

    def _crear_interfaz(self):
        """Crea la interfaz principal."""
        # Header
        header = ctk.CTkFrame(self.frame_principal, fg_color=COLORS["bg_medium"], height=70)
        header.pack(fill="x")
        header.pack_propagate(False)

        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=24, pady=15)

        ctk.CTkLabel(
            header_content,
            text="🎵 Generador de Prompts para Suno",
            font=FONTS["title"],
            text_color=COLORS["text"]
        ).pack(side="left")

        ctk.CTkLabel(
            header_content,
            text="Copia el prompt → Pega en suno.ai",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        ).pack(side="right")

        # Contenedor principal con scroll
        main_scroll = ctk.CTkScrollableFrame(
            self.frame_principal, 
            fg_color=COLORS["bg_dark"],
            scrollbar_button_color=COLORS["bg_hover"]
        )
        main_scroll.pack(fill="both", expand=True, padx=24, pady=20)

        # ═══════════════════════════════════════════════════════════════
        # SECCIÓN: ESTILO
        # ═══════════════════════════════════════════════════════════════
        style_frame = ctk.CTkFrame(main_scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        style_frame.pack(fill="x", pady=(0, 15))
        style_inner = ctk.CTkFrame(style_frame, fg_color="transparent")
        style_inner.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(
            style_inner, 
            text="🎨 Estilo Musical", 
            font=FONTS["subtitle"], 
            text_color=COLORS["primary"]
        ).pack(anchor="w")

        # Grid de estilos (3 columnas)
        styles_grid = ctk.CTkFrame(style_inner, fg_color="transparent")
        styles_grid.pack(fill="x", pady=(10, 0))

        self.style_var = tk.StringVar(value="epic")
        
        row = 0
        col = 0
        for style_id, style_data in MUSIC_STYLES.items():
            btn = ctk.CTkRadioButton(
                styles_grid,
                text=style_data["nombre"],
                variable=self.style_var,
                value=style_id,
                font=FONTS["body"],
                text_color=COLORS["text"],
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
            )
            btn.grid(row=row, column=col, padx=10, pady=5, sticky="w")
            col += 1
            if col >= 3:
                col = 0
                row += 1

        # Descripción del estilo seleccionado
        self.style_desc_label = ctk.CTkLabel(
            style_inner,
            text=f"💡 {MUSIC_STYLES['epic']['desc']}",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        )
        self.style_desc_label.pack(anchor="w", pady=(10, 0))
        
        # Actualizar descripción al cambiar estilo
        self.style_var.trace_add("write", self._update_style_desc)

        # ═══════════════════════════════════════════════════════════════
        # SECCIÓN: MOOD/EMOCIÓN
        # ═══════════════════════════════════════════════════════════════
        mood_frame = ctk.CTkFrame(main_scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        mood_frame.pack(fill="x", pady=(0, 15))
        mood_inner = ctk.CTkFrame(mood_frame, fg_color="transparent")
        mood_inner.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(
            mood_inner, 
            text="😊 Mood/Emoción", 
            font=FONTS["subtitle"], 
            text_color=COLORS["info"]
        ).pack(anchor="w")

        self.mood_var = tk.StringVar(value="epic")
        mood_options = [f"{k.capitalize()}" for k in MUSIC_MOODS.keys()]
        
        self.mood_combo = ctk.CTkComboBox(
            mood_inner,
            values=mood_options,
            variable=self.mood_var,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["info"],
            button_color=COLORS["info"],
            dropdown_fg_color=COLORS["bg_card"],
            height=40,
            corner_radius=8
        )
        self.mood_combo.pack(fill="x", pady=(10, 0))
        self.mood_combo.set("Epic")

        # ═══════════════════════════════════════════════════════════════
        # SECCIÓN: DESCRIPCIÓN ADICIONAL
        # ═══════════════════════════════════════════════════════════════
        desc_frame = ctk.CTkFrame(main_scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        desc_frame.pack(fill="x", pady=(0, 15))
        desc_inner = ctk.CTkFrame(desc_frame, fg_color="transparent")
        desc_inner.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(
            desc_inner, 
            text="📝 Descripción adicional (opcional)", 
            font=FONTS["subtitle"], 
            text_color=COLORS["warning"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            desc_inner, 
            text="Describe el contexto: escena de batalla, momento emotivo, revelación épica...", 
            font=FONTS["tiny"], 
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(2, 8))

        self.desc_text = ctk.CTkTextbox(
            desc_inner,
            height=80,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=8
        )
        self.desc_text.pack(fill="x")

        # ═══════════════════════════════════════════════════════════════
        # SECCIÓN: OPCIONES
        # ═══════════════════════════════════════════════════════════════
        opts_frame = ctk.CTkFrame(main_scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        opts_frame.pack(fill="x", pady=(0, 15))
        opts_inner = ctk.CTkFrame(opts_frame, fg_color="transparent")
        opts_inner.pack(fill="x", padx=20, pady=15)

        opts_row = ctk.CTkFrame(opts_inner, fg_color="transparent")
        opts_row.pack(fill="x")

        # Instrumental
        self.instrumental_var = tk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            opts_row,
            text="🎹 Instrumental (sin voz)",
            variable=self.instrumental_var,
            font=FONTS["body"],
            text_color=COLORS["text"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
        ).pack(side="left", padx=(0, 30))

        # Duración
        ctk.CTkLabel(opts_row, text="⏱️ Duración:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left")
        
        self.duration_var = tk.StringVar(value="2min")
        self.duration_combo = ctk.CTkComboBox(
            opts_row,
            values=[d[1] for d in DURATIONS],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            button_color=COLORS["primary"],
            dropdown_fg_color=COLORS["bg_card"],
            width=150,
            height=36,
            corner_radius=8
        )
        self.duration_combo.pack(side="left", padx=(10, 0))
        self.duration_combo.set("2 minutos")

        # ═══════════════════════════════════════════════════════════════
        # BOTÓN GENERAR
        # ═══════════════════════════════════════════════════════════════
        self.btn_generate = ctk.CTkButton(
            main_scroll,
            text="🎵  GENERAR PROMPT PARA SUNO",
            font=FONTS["subtitle"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=56,
            corner_radius=12,
            command=self._generar_prompt
        )
        self.btn_generate.pack(fill="x", pady=(5, 15))

        # ═══════════════════════════════════════════════════════════════
        # RESULTADO
        # ═══════════════════════════════════════════════════════════════
        result_frame = ctk.CTkFrame(main_scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        result_frame.pack(fill="x", pady=(0, 15))
        result_inner = ctk.CTkFrame(result_frame, fg_color="transparent")
        result_inner.pack(fill="x", padx=20, pady=15)

        result_header = ctk.CTkFrame(result_inner, fg_color="transparent")
        result_header.pack(fill="x")

        ctk.CTkLabel(
            result_header, 
            text="📋 Prompt Generado", 
            font=FONTS["subtitle"], 
            text_color=COLORS["success"]
        ).pack(side="left")

        self.btn_copy = ctk.CTkButton(
            result_header,
            text="📋 Copiar",
            font=FONTS["body"],
            fg_color=COLORS["success"],
            hover_color="#059669",
            width=100,
            height=32,
            corner_radius=8,
            command=self._copiar_prompt
        )
        self.btn_copy.pack(side="right")

        self.result_text = ctk.CTkTextbox(
            result_inner,
            height=120,
            font=("Consolas", 12),
            fg_color=COLORS["bg_input"],
            border_color=COLORS["success"],
            border_width=2,
            corner_radius=8
        )
        self.result_text.pack(fill="x", pady=(10, 0))
        self.result_text.insert("1.0", "El prompt aparecerá aquí...")
        self.result_text.configure(state="disabled")

        # ═══════════════════════════════════════════════════════════════
        # INSTRUCCIONES
        # ═══════════════════════════════════════════════════════════════
        info_frame = ctk.CTkFrame(main_scroll, fg_color=COLORS["primary_dim"], corner_radius=12)
        info_frame.pack(fill="x")
        info_inner = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_inner.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(
            info_inner,
            text="📖 Cómo usar:",
            font=FONTS["body_bold"],
            text_color=COLORS["primary_hover"]
        ).pack(anchor="w")

        instructions = """1. Selecciona estilo y mood según tu video
2. Añade descripción si quieres algo específico
3. Genera el prompt y cópialo
4. Ve a suno.ai → Create → Pega el prompt
5. Descarga el audio y úsalo en tu video"""

        ctk.CTkLabel(
            info_inner,
            text=instructions,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            justify="left"
        ).pack(anchor="w", pady=(5, 0))

    def _update_style_desc(self, *args):
        """Actualiza la descripción del estilo seleccionado."""
        style_id = self.style_var.get()
        if style_id in MUSIC_STYLES:
            self.style_desc_label.configure(text=f"💡 {MUSIC_STYLES[style_id]['desc']}")

    def _generar_prompt(self):
        """Genera el prompt optimizado para Suno."""
        style_id = self.style_var.get()
        mood = self.mood_combo.get().lower()
        desc = self.desc_text.get("1.0", "end").strip()
        instrumental = self.instrumental_var.get()
        
        # Construir prompt
        style_tags = MUSIC_STYLES.get(style_id, {}).get("tags", "")
        mood_tags = MUSIC_MOODS.get(mood, "")
        
        parts = []
        
        # Tags de estilo
        if style_tags:
            parts.append(style_tags)
        
        # Tags de mood
        if mood_tags:
            parts.append(mood_tags)
        
        # Instrumental
        if instrumental:
            parts.append("instrumental, no vocals")
        
        # Descripción adicional
        if desc:
            parts.append(desc)
        
        # Calidad
        parts.append("high quality, professional production")
        
        prompt = ", ".join(parts)
        
        # Mostrar resultado
        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", prompt)
        self.result_text.configure(state="disabled")
        
        self.generated_prompt = prompt
        
        # Guardar en historial
        self.history.append({
            "timestamp": datetime.now().isoformat(),
            "style": style_id,
            "mood": mood,
            "prompt": prompt
        })

    def _copiar_prompt(self):
        """Copia el prompt al portapapeles."""
        if self.generated_prompt:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.generated_prompt)
            
            # Feedback visual
            self.btn_copy.configure(text="✅ Copiado!")
            self.root.after(2000, lambda: self.btn_copy.configure(text="📋 Copiar"))
        else:
            messagebox.showinfo("Info", "Primero genera un prompt")


# ═══════════════════════════════════════════════════════════════════════════════
# EJECUCIÓN STANDALONE
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("STUD.I.A - Generador de Prompts para Suno")
    root.geometry("700x800")
    root.configure(fg_color=COLORS["bg_dark"])

    app = MusicGeneratorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
