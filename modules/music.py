#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Módulo de Música y Efectos de Sonido
Generación de música y SFX con IA (requiere APIs externas)

CARACTERÍSTICAS:
🎵 ACE-Step: Música hasta 4 MINUTOS con letra (Apache 2.0 - 100% Monetizable)
🔊 AudioLDM2: Efectos de sonido hasta 30s (100% Monetizable)

Ambos 100% locales, requieren GPU 8GB+
"""

# ═══════════════════════════════════════════════════════════════════════════════
# PARCHE TORCHAUDIO - Deshabilitar torchcodec para guardar audio
# ═══════════════════════════════════════════════════════════════════════════════
import sys
import os

# Variable de entorno para deshabilitar torchcodec
os.environ["TORCHAUDIO_USE_BACKEND_DISPATCHER"] = "0"
os.environ["ACESTEP_AUDIO_BACKEND"] = "soundfile"

def _patch_torchaudio():
    """Parchea torchaudio para que NO use torchcodec al guardar."""
    try:
        import torchaudio

        # Guardar referencia a la función original de save
        _original_save = torchaudio.save

        def _patched_save(filepath, src, sample_rate, *args, **kwargs):
            """Save que usa soundfile/scipy en lugar de torchcodec."""
            import soundfile as sf
            import numpy as np

            # Convertir tensor a numpy
            if hasattr(src, 'cpu'):
                audio_np = src.cpu().numpy()
            else:
                audio_np = np.array(src)

            # soundfile espera (samples, channels) o (samples,)
            if audio_np.ndim == 2:
                # Si es (channels, samples), transponer
                if audio_np.shape[0] < audio_np.shape[1]:
                    audio_np = audio_np.T

            # Guardar con soundfile
            sf.write(filepath, audio_np, sample_rate)
            return filepath

        # Reemplazar torchaudio.save
        torchaudio.save = _patched_save

        # También parchear el módulo _torchcodec si existe
        if hasattr(torchaudio, '_torchcodec'):
            def _raise_no_torchcodec(*args, **kwargs):
                raise ImportError("torchcodec deshabilitado")
            torchaudio._torchcodec.save_with_torchcodec = _raise_no_torchcodec

    except ImportError:
        pass  # torchaudio no instalado, no hace falta parche

# Aplicar parche inmediatamente
_patch_torchaudio()

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from datetime import datetime
import threading
import os
import sys
import logging

logger = logging.getLogger(__name__)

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
    "primary": "#8B5CF6",  # Morado para música
    "primary_hover": "#A78BFA",
    "primary_dim": "#4c1d95",
    "success": "#10B981",
    "success_dim": "#064e3b",
    "warning": "#F59E0B",
    "warning_dim": "#78350f",
    "error": "#EF4444",
    "info": "#06B6D4",
    "info_dim": "#164e63",
    "orange": "#F97316",
    "orange_dim": "#7c2d12",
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
# INTEGRACIONES SHARED
# ═══════════════════════════════════════════════════════════════════════════════

try:
    from shared.telegram_bot import telegram_notify, telegram_error
except ImportError:
    def telegram_notify(*args, **kwargs): pass
    def telegram_error(*args, **kwargs): pass

try:
    from shared.task_queue import task_add, task_update, task_complete, task_fail
except ImportError:
    def task_add(*args, **kwargs): return None
    def task_update(*args, **kwargs): pass
    def task_complete(*args, **kwargs): pass
    def task_fail(*args, **kwargs): pass

try:
    from shared.model_cache import ModelCache
except ImportError:
    class ModelCache:
        @classmethod
        def get(cls, name, loader, size=None):
            return loader()

# ═══════════════════════════════════════════════════════════════════════════════
# ESTILOS DE MÚSICA (ACE-Step)
# ═══════════════════════════════════════════════════════════════════════════════

MUSIC_STYLES = [
    ("epic", "Épico/Cinematográfico", "Orquestal, intenso, para momentos dramáticos"),
    ("anime", "Anime/J-Pop", "Estilo japonés, energético, para contenido anime"),
    ("lofi", "Lo-Fi/Chill", "Relajado, beats suaves, para fondos tranquilos"),
    ("dramatic", "Dramático/Tensión", "Suspenso, misterio, para revelaciones"),
    ("action", "Acción/Energético", "Ritmo rápido, intenso, para escenas de acción"),
    ("emotional", "Emocional/Piano", "Piano, cuerdas, para momentos emotivos"),
    ("horror", "Terror/Oscuro", "Atmosférico, inquietante, para contenido de terror"),
    ("electronic", "Electrónica/EDM", "Beats electrónicos, moderno"),
    ("ambient", "Ambiente/Atmosférico", "Texturas, sin ritmo marcado, fondos"),
    ("rock", "Rock/Metal", "Guitarras, energía, agresivo"),
    ("hiphop", "Hip-Hop/Trap", "Beats urbanos, 808s"),
    ("orchestral", "Orquestal/Clásico", "Cuerdas, vientos, épico"),
]

MUSIC_DURATIONS = [
    ("30s", "30 segundos", 30),
    ("1min", "1 minuto", 60),
    ("2min", "2 minutos", 120),
    ("3min", "3 minutos", 180),
    ("4min", "4 minutos (máx)", 240),
]

# ═══════════════════════════════════════════════════════════════════════════════
# CATEGORÍAS DE EFECTOS (Stable Audio Open)
# ═══════════════════════════════════════════════════════════════════════════════

SFX_CATEGORIES = [
    ("ambient", "🌿 Ambiente", "Naturaleza, ciudad, interiores"),
    ("action", "💥 Acción", "Explosiones, golpes, impactos"),
    ("ui", "🔔 UI/Interfaz", "Clicks, notificaciones, transiciones"),
    ("nature", "🌊 Naturaleza", "Agua, viento, lluvia, truenos"),
    ("human", "👤 Humanos", "Pasos, respiración, multitudes"),
    ("tech", "🤖 Tecnología", "Máquinas, electrónica, sci-fi"),
    ("horror", "👻 Terror", "Sustos, crujidos, susurros"),
    ("cartoon", "🎨 Cartoon", "Efectos cómicos, boings, whooshes"),
    ("musical", "🎹 Musical", "Stingers, transiciones musicales"),
    ("foley", "🎬 Foley", "Objetos cotidianos, telas, puertas"),
]

SFX_DURATIONS = [
    ("1s", "1 segundo", 1),
    ("3s", "3 segundos", 3),
    ("5s", "5 segundos", 5),
    ("10s", "10 segundos", 10),
    ("20s", "20 segundos", 20),
    ("30s", "30 segundos (máx)", 30),
]

# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class MusicGeneratorGUI:
    """Módulo de generación de música y efectos de sonido con IA."""

    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame

        # Estado
        self._generating = False
        self._lock = threading.Lock()
        self.current_tab = "music"
        self.output_file = None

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
            text="🎵 Música y Efectos de Sonido",
            font=FONTS["title"],
            text_color=COLORS["text"]
        ).pack(side="left")

        ctk.CTkLabel(
            header_content,
            text="GPU 8GB+ • 100% Monetizable",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        ).pack(side="right")

        # Contenedor principal con scroll
        main_container = ctk.CTkFrame(self.frame_principal, fg_color=COLORS["bg_dark"])
        main_container.pack(fill="both", expand=True, padx=24, pady=20)

        # Pestañas
        tabs_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        tabs_frame.pack(fill="x", pady=(0, 20))

        self.tab_buttons = {}
        tabs_data = [
            ("music", "🎵 Música", COLORS["primary"], "Usa APIs externas (Suno, Udio, etc.)"),
            ("sfx", "🔊 Efectos", COLORS["orange"], "AudioLDM2 • Hasta 30s"),
        ]

        for tab_id, label, color, desc in tabs_data:
            btn_frame = ctk.CTkFrame(tabs_frame, fg_color="transparent")
            btn_frame.pack(side="left", padx=(0, 15), fill="x", expand=True)

            btn = ctk.CTkButton(
                btn_frame,
                text=label,
                font=FONTS["body_bold"],
                fg_color=color if tab_id == self.current_tab else COLORS["bg_card_alt"],
                hover_color=color,
                text_color=COLORS["text"],
                height=50,
                corner_radius=12,
                command=lambda t=tab_id: self._cambiar_tab(t)
            )
            btn.pack(fill="x")
            self.tab_buttons[tab_id] = btn

            ctk.CTkLabel(
                btn_frame,
                text=desc,
                font=FONTS["tiny"],
                text_color=COLORS["text_muted"]
            ).pack(pady=(5, 0))

        # Contenido de la pestaña
        self.tab_content = ctk.CTkFrame(main_container, fg_color="transparent")
        self.tab_content.pack(fill="both", expand=True)

        self._mostrar_tab_music()

        # Área de resultado
        self.result_frame = ctk.CTkFrame(main_container, fg_color=COLORS["bg_card"], corner_radius=12)
        self.result_frame.pack(fill="x", pady=(20, 0))

        self.result_content = ctk.CTkFrame(self.result_frame, fg_color="transparent")
        self.result_content.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(
            self.result_content,
            text="🎧 El audio generado aparecerá aquí",
            font=FONTS["body"],
            text_color=COLORS["text_muted"]
        ).pack()

    def _cambiar_tab(self, tab_id):
        """Cambia entre pestañas."""
        self.current_tab = tab_id

        # Actualizar botones
        for tid, btn in self.tab_buttons.items():
            if tid == tab_id:
                color = COLORS["primary"] if tid == "music" else COLORS["orange"]
                btn.configure(fg_color=color)
            else:
                btn.configure(fg_color=COLORS["bg_card_alt"])

        # Limpiar y mostrar contenido
        for widget in self.tab_content.winfo_children():
            widget.destroy()

        if tab_id == "music":
            self._mostrar_tab_music()
        else:
            self._mostrar_tab_sfx()

    def _mostrar_tab_music(self):
        """Contenido de la pestaña Música (ACE-Step)."""
        # Info
        info_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["primary_dim"], corner_radius=12)
        info_frame.pack(fill="x", pady=(0, 15))
        info_inner = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(
            info_inner,
            text="🎵 Generación de Música con IA (Local deshabilitado)",
            font=FONTS["body_bold"],
            text_color=COLORS["primary_hover"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            info_inner,
            text="⚠️ Generación local deshabilitada temporalmente\n\n💡 Usa APIs externas:\n• Suno AI (https://suno.ai) - Música completa con letra\n• Udio (https://udio.com) - Alta calidad\n• Stable Audio API - Efectos y música",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(5, 0))

        # Estilo
        style_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        style_frame.pack(fill="x", pady=(0, 10))
        style_inner = ctk.CTkFrame(style_frame, fg_color="transparent")
        style_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(style_inner, text="🎨 Estilo musical:", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        self.combo_style = ctk.CTkComboBox(
            style_inner,
            values=[f"{s[1]} - {s[2]}" for s in MUSIC_STYLES],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["primary"],
            border_width=2,
            button_color=COLORS["primary"],
            dropdown_fg_color=COLORS["bg_card"],
            height=44,
            corner_radius=10
        )
        self.combo_style.pack(fill="x", pady=(8, 0))
        self.combo_style.set(f"{MUSIC_STYLES[0][1]} - {MUSIC_STYLES[0][2]}")

        # Duración
        dur_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        dur_frame.pack(fill="x", pady=(0, 10))
        dur_inner = ctk.CTkFrame(dur_frame, fg_color="transparent")
        dur_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(dur_inner, text="⏱️ Duración:", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        self.combo_duration = ctk.CTkComboBox(
            dur_inner,
            values=[d[1] for d in MUSIC_DURATIONS],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["primary"],
            border_width=2,
            button_color=COLORS["primary"],
            dropdown_fg_color=COLORS["bg_card"],
            height=44,
            corner_radius=10
        )
        self.combo_duration.pack(fill="x", pady=(8, 0))
        self.combo_duration.set(MUSIC_DURATIONS[1][1])  # 1 minuto default

        # Prompt (tags de estilo)
        prompt_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        prompt_frame.pack(fill="x", pady=(0, 10))
        prompt_inner = ctk.CTkFrame(prompt_frame, fg_color="transparent")
        prompt_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(prompt_inner, text="🎨 Tags de estilo (describe el sonido):", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        self.txt_prompt_music = ctk.CTkTextbox(
            prompt_inner,
            height=60,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=10
        )
        self.txt_prompt_music.pack(fill="x", pady=(8, 0))
        self.txt_prompt_music.insert("1.0", "epic orchestral, cinematic, strings, brass, powerful drums")

        # Lyrics (opcional)
        lyrics_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        lyrics_frame.pack(fill="x", pady=(0, 10))
        lyrics_inner = ctk.CTkFrame(lyrics_frame, fg_color="transparent")
        lyrics_inner.pack(fill="x", padx=16, pady=12)

        lyrics_header = ctk.CTkFrame(lyrics_inner, fg_color="transparent")
        lyrics_header.pack(fill="x")
        ctk.CTkLabel(lyrics_header, text="📜 Letra (opcional - para canciones con voz):", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left")
        ctk.CTkLabel(lyrics_header, text="Usa [verse] [chorus] [bridge]", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="right")

        self.txt_lyrics = ctk.CTkTextbox(
            lyrics_inner,
            height=100,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=10
        )
        self.txt_lyrics.pack(fill="x", pady=(8, 0))
        self.txt_lyrics.insert("1.0", "[instrumental]")  # Por defecto instrumental

        # Botón generar
        self.btn_generate_music = ctk.CTkButton(
            self.tab_content,
            text="🎵  GENERAR MÚSICA",
            font=FONTS["subtitle"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=56,
            corner_radius=12,
            command=self._generar_musica
        )
        self.btn_generate_music.pack(fill="x", pady=(15, 0))

    def _mostrar_tab_sfx(self):
        """Contenido de la pestaña Efectos (Stable Audio Open)."""
        # Info
        info_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["orange_dim"], corner_radius=12)
        info_frame.pack(fill="x", pady=(0, 15))
        info_inner = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(
            info_inner,
            text="🔊 AudioLDM2 - Efectos de Sonido",
            font=FONTS["body_bold"],
            text_color=COLORS["orange"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            info_inner,
            text="• Efectos de sonido para videos (hasta 30 segundos)\n• 100% monetizable en YouTube/TikTok\n• GPU 8GB+ requerida • Usa el mismo modelo que música",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(5, 0))

        # Categoría
        cat_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        cat_frame.pack(fill="x", pady=(0, 10))
        cat_inner = ctk.CTkFrame(cat_frame, fg_color="transparent")
        cat_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(cat_inner, text="📁 Categoría:", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        self.combo_sfx_cat = ctk.CTkComboBox(
            cat_inner,
            values=[f"{c[1]} - {c[2]}" for c in SFX_CATEGORIES],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["orange"],
            border_width=2,
            button_color=COLORS["orange"],
            dropdown_fg_color=COLORS["bg_card"],
            height=44,
            corner_radius=10
        )
        self.combo_sfx_cat.pack(fill="x", pady=(8, 0))
        self.combo_sfx_cat.set(f"{SFX_CATEGORIES[0][1]} - {SFX_CATEGORIES[0][2]}")

        # Duración
        dur_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        dur_frame.pack(fill="x", pady=(0, 10))
        dur_inner = ctk.CTkFrame(dur_frame, fg_color="transparent")
        dur_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(dur_inner, text="⏱️ Duración:", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        self.combo_sfx_duration = ctk.CTkComboBox(
            dur_inner,
            values=[d[1] for d in SFX_DURATIONS],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["orange"],
            border_width=2,
            button_color=COLORS["orange"],
            dropdown_fg_color=COLORS["bg_card"],
            height=44,
            corner_radius=10
        )
        self.combo_sfx_duration.pack(fill="x", pady=(8, 0))
        self.combo_sfx_duration.set(SFX_DURATIONS[2][1])  # 5 segundos default

        # Prompt
        prompt_frame = ctk.CTkFrame(self.tab_content, fg_color=COLORS["bg_card"], corner_radius=12)
        prompt_frame.pack(fill="x", pady=(0, 10))
        prompt_inner = ctk.CTkFrame(prompt_frame, fg_color="transparent")
        prompt_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(prompt_inner, text="📝 Descripción del efecto:", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w")

        self.txt_prompt_sfx = ctk.CTkTextbox(
            prompt_inner,
            height=80,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=10
        )
        self.txt_prompt_sfx.pack(fill="x", pady=(8, 0))
        self.txt_prompt_sfx.insert("1.0", "Explosion in the distance, debris falling...")

        # Botón generar
        self.btn_generate_sfx = ctk.CTkButton(
            self.tab_content,
            text="🔊  GENERAR EFECTO",
            font=FONTS["subtitle"],
            fg_color=COLORS["orange"],
            hover_color="#FB923C",
            height=56,
            corner_radius=12,
            command=self._generar_sfx
        )
        self.btn_generate_sfx.pack(fill="x", pady=(15, 0))

    def _verificar_gpu(self):
        """Verifica si hay GPU disponible y suficiente VRAM. Retorna (ok, mensaje)."""
        try:
            import torch
            if torch.cuda.is_available():
                vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
                gpu_name = torch.cuda.get_device_name(0)
                if vram_gb < 7.5:
                    return False, (
                        f"⚠️ Tu GPU tiene {vram_gb:.1f}GB de VRAM\n\n"
                        f"Este módulo requiere 8GB+ para funcionar bien.\n"
                        f"GPU detectada: {gpu_name}\n\n"
                        "Opciones:\n"
                        "• Cerrar otros programas que usen la GPU\n"
                        "• Usar duraciones más cortas (30s)\n"
                        "• Intentar de todos modos (puede crashear)"
                    )
                return True, f"GPU OK: {gpu_name} ({vram_gb:.1f}GB)"
            elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                return True, "GPU OK: Apple Silicon (MPS)"
            else:
                return False, (
                    "⚠️ No se detectó GPU compatible\n\n"
                    "Este módulo requiere una GPU con 8GB+ de VRAM.\n\n"
                    "Sin GPU la generación será MUY lenta o fallará.\n"
                    "¿Deseas intentar con CPU de todos modos?"
                )
        except ImportError:
            return False, (
                "❌ PyTorch no instalado\n\n"
                "Ejecuta INSTALAR_DEPENDENCIAS.bat primero."
            )

    def _generar_musica(self):
        """Inicia la generación de música."""
        # Verificar GPU antes de empezar
        gpu_ok, gpu_msg = self._verificar_gpu()
        if not gpu_ok:
            if "PyTorch no instalado" in gpu_msg:
                messagebox.showerror("Dependencia faltante", gpu_msg)
                return
            # Dar opción de continuar
            continuar = messagebox.askyesno(
                "Verificación de GPU",
                gpu_msg + "\n\n¿Intentar de todos modos?",
                icon="warning"
            )
            if not continuar:
                return

        with self._lock:
            if self._generating:
                return
            self._generating = True

        self.btn_generate_music.configure(state="disabled", text="⏳ Generando música...")

        # Obtener parámetros
        style_sel = self.combo_style.get()
        style_id = "epic"
        for sid, name, desc in MUSIC_STYLES:
            if name in style_sel:
                style_id = sid
                break

        duration_sel = self.combo_duration.get()
        duration_sec = 60
        for did, name, sec in MUSIC_DURATIONS:
            if name == duration_sel:
                duration_sec = sec
                break

        prompt = self.txt_prompt_music.get("1.0", "end").strip()
        lyrics = self.txt_lyrics.get("1.0", "end").strip() if hasattr(self, 'txt_lyrics') else "[instrumental]"

        thread = threading.Thread(
            target=self._generar_musica_thread,
            args=(style_id, duration_sec, prompt, lyrics),
            daemon=True
        )
        thread.start()

    def _generar_musica_thread(self, style_id, duration_sec, prompt, lyrics="[instrumental]"):
        """Thread de generación de música con ACE-Step."""
        print(f"[MUSIC] Iniciando generación: {style_id}, {duration_sec}s")
        task_id = task_add("music", f"Generando música {style_id}", duration=duration_sec)

        try:
            print("[MUSIC] Verificando sistema...")
            task_update(task_id, progress=5, status="Verificando sistema...")

            # Auto-instalar dependencias
            try:
                import torch
            except ImportError:
                raise ValueError(
                    "PyTorch no instalado\n\n"
                    "Ejecuta el instalador de dependencias"
                )

            # Detectar dispositivo disponible (CUDA > MPS > CPU)
            device = "cpu"
            device_name = "CPU"

            if torch.cuda.is_available():
                device = "cuda"
                device_name = torch.cuda.get_device_name(0)
                vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
                if vram_gb < 7.5:
                    logger.warning(f"VRAM baja ({vram_gb:.1f}GB), puede ser lento")
                print(f"[MUSIC] GPU CUDA: {device_name} ({vram_gb:.1f}GB)")
            elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                device = "mps"
                device_name = "Apple Silicon (MPS)"
                print(f"[MUSIC] GPU: {device_name}")
            else:
                print("[MUSIC] Sin GPU, usando CPU (será más lento)")

            # ACE-Step deshabilitado temporalmente - requiere configuración adicional
            raise ValueError(
                "Generación local de música deshabilitada temporalmente\n\n"
                "Por favor, usa APIs externas como:\n"
                "• Suno AI (https://suno.ai)\n"
                "• Udio (https://udio.com)\n"
                "• Stable Audio API\n\n"
                "La generación local requiere modelos de ~5GB y configuración avanzada."
            )

            print("[MUSIC] Cargando modelo...")
            task_update(task_id, progress=30, status="Cargando modelo ACE-Step...")

            # Cargar modelo con cache
            def load_ace_step():
                print("[MUSIC] Inicializando ACEStepPipeline...")
                logger.info("Cargando modelo ACE-Step (primera vez descarga ~5GB)...")
                model = ACEStepPipeline(
                    dtype="bfloat16",
                    cpu_offload=True,  # Para GPUs con menos VRAM
                    overlapped_decode=True
                )
                print("[MUSIC] Modelo cargado OK")
                return model

            model = ModelCache.get("ace_step", load_ace_step, 5.0)
            print("[MUSIC] Modelo obtenido del cache")

            task_update(task_id, progress=50, status="Generando música...")

            # Construir prompt con estilo
            style_prompts = {
                "epic": "epic orchestral, cinematic, strings, brass, powerful drums, heroic",
                "anime": "japanese anime ost, j-pop, energetic, upbeat, bright",
                "lofi": "lo-fi hip hop, chill beats, relaxing, vinyl crackle, mellow piano",
                "dramatic": "dramatic tension, suspenseful, mysterious, building, intense",
                "action": "action music, fast paced, intense, adrenaline, powerful",
                "emotional": "emotional piano, touching, heartfelt strings, melancholic, sad",
                "horror": "dark ambient, horror, creepy, unsettling, eerie atmosphere",
                "electronic": "electronic dance music, edm, synth, modern beats, bass",
                "ambient": "ambient soundscape, ethereal, peaceful, dreamy, atmospheric",
                "rock": "rock, electric guitars, powerful drums, energetic, raw",
                "hiphop": "hip hop, trap, 808 bass, urban, rhythmic, beats",
                "orchestral": "classical orchestral, symphony, elegant, grand, strings",
            }

            full_prompt = style_prompts.get(style_id, "instrumental music")
            if prompt:
                full_prompt = f"{full_prompt}, {prompt}"

            # Preparar carpeta de salida
            output_dir = Path.home() / "STUDIA_Audio" / "music"
            output_dir.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = output_dir / f"music_{style_id}_{timestamp}.wav"

            # Generar con ACE-Step
            print(f"[MUSIC] Generando {duration_sec}s...")
            print(f"[MUSIC] Output: {output_file}")
            logger.info(f"Generando {duration_sec}s de música estilo '{style_id}'...")

            # Usar save_path directamente - el parche de torchaudio.save usará soundfile
            result = model(
                audio_duration=float(duration_sec),
                prompt=full_prompt,
                lyrics=lyrics,
                format="wav",
                save_path=str(output_file),  # Guardar directamente (usa soundfile parcheado)
                infer_step=60,
                guidance_scale=15,
                scheduler_type="euler",
                cfg_type="apg",
                omega_scale=10,
                guidance_interval=0.5,
                guidance_interval_decay=0,
                min_guidance_scale=3,
                use_erg_tag=True,
                use_erg_lyric=True,
                use_erg_diffusion=True,
            )

            print("[MUSIC] Generacion completada, verificando archivo...")
            task_update(task_id, progress=90, status="Verificando archivo...")

            # Verificar que el archivo se guardó correctamente
            if not output_file.exists():
                raise ValueError(f"El archivo no se guardó: {output_file}")

            file_size = output_file.stat().st_size
            if file_size < 1000:  # Menos de 1KB es sospechoso
                raise ValueError(f"Archivo demasiado pequeño ({file_size} bytes), posible error")

            print(f"[MUSIC] EXITO: {output_file} ({file_size/1024:.1f} KB)")
            logger.info(f"Audio guardado correctamente: {output_file} ({file_size/1024:.1f} KB)")

            task_update(task_id, progress=95, status="Finalizando...")

            task_complete(task_id, str(output_file))

            self.root.after(0, lambda: self._generacion_completada(str(output_file), "music"))

        except Exception as e:
            import traceback
            error_msg = str(e)
            full_trace = traceback.format_exc()
            print(f"[MUSIC] ERROR: {error_msg}")
            print(f"[MUSIC] Traceback:\n{full_trace}")
            logger.error(f"Error generando música: {error_msg}")
            logger.error(full_trace)
            task_fail(task_id, error_msg)
            # Notificar inmediatamente por Telegram (no esperar al callback de UI)
            telegram_error("Música", error_msg[:200])
            try:
                self.root.after(0, lambda err=error_msg: self._generacion_error(err, "music"))
            except Exception as ui_err:
                print(f"[MUSIC] Error UI: {ui_err}")
                logger.error(f"Error actualizando UI: {ui_err}")

    def _generar_sfx(self):
        """Inicia la generación de efectos de sonido."""
        # Verificar GPU antes de empezar
        gpu_ok, gpu_msg = self._verificar_gpu()
        if not gpu_ok:
            if "PyTorch no instalado" in gpu_msg:
                messagebox.showerror("Dependencia faltante", gpu_msg)
                return
            continuar = messagebox.askyesno(
                "Verificación de GPU",
                gpu_msg + "\n\n¿Intentar de todos modos?",
                icon="warning"
            )
            if not continuar:
                return

        with self._lock:
            if self._generating:
                return
            self._generating = True

        self.btn_generate_sfx.configure(state="disabled", text="⏳ Generando efecto...")

        # Obtener parámetros
        cat_sel = self.combo_sfx_cat.get()
        cat_id = "ambient"
        for cid, name, desc in SFX_CATEGORIES:
            if name in cat_sel:
                cat_id = cid
                break

        duration_sel = self.combo_sfx_duration.get()
        duration_sec = 5
        for did, name, sec in SFX_DURATIONS:
            if name == duration_sel:
                duration_sec = sec
                break

        prompt = self.txt_prompt_sfx.get("1.0", "end").strip()

        thread = threading.Thread(
            target=self._generar_sfx_thread,
            args=(cat_id, duration_sec, prompt),
            daemon=True
        )
        thread.start()

    def _generar_sfx_thread(self, cat_id, duration_sec, prompt):
        """Thread de generación de efectos de sonido con AudioLDM2."""
        task_id = task_add("sfx", f"Generando SFX {cat_id}", duration=duration_sec)

        try:
            task_update(task_id, progress=10, status="Verificando sistema...")

            import torch

            # Detectar dispositivo disponible
            if torch.cuda.is_available():
                device = "cuda"
                print(f"[SFX] GPU CUDA: {torch.cuda.get_device_name(0)}")
            elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                device = "mps"
                print("[SFX] GPU: Apple Silicon (MPS)")
            else:
                device = "cpu"
                print("[SFX] Sin GPU, usando CPU (será más lento)")

            task_update(task_id, progress=20, status="Cargando AudioLDM2...")

            # Usar AudioLDM2 para SFX
            try:
                from diffusers import AudioLDM2Pipeline
                import scipy.io.wavfile
            except ImportError:
                import subprocess
                logger.info("Instalando diffusers...")
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", "diffusers", "transformers", "accelerate", "scipy", "-q"],
                    timeout=600
                )
                from diffusers import AudioLDM2Pipeline
                import scipy.io.wavfile

            task_update(task_id, progress=40, status="Cargando modelo...")

            # Cargar modelo
            def load_audioldm():
                logger.info("Cargando modelo AudioLDM2...")
                # Usar float32 para CPU/MPS, float16 para CUDA
                dtype = torch.float16 if device == "cuda" else torch.float32
                pipe = AudioLDM2Pipeline.from_pretrained(
                    "cvssp/audioldm2",
                    torch_dtype=dtype
                )
                pipe = pipe.to(device)
                if device == "cuda":
                    pipe.enable_model_cpu_offload()
                return pipe

            # Cache key incluye dispositivo para evitar conflictos
            cache_key = f"audioldm2_sfx_{device}"
            pipe = ModelCache.get(cache_key, load_audioldm, 4.0)

            task_update(task_id, progress=60, status="Generando efecto...")

            # Construir prompt con categoría
            category_prompts = {
                "ambient": "ambient sound, background atmosphere",
                "action": "action sound effect, impact, explosion",
                "ui": "user interface sound, notification, click, beep",
                "nature": "nature sound, natural ambience",
                "human": "human sound, footsteps, voice, breathing",
                "tech": "technology sound, machine, electronic, sci-fi",
                "horror": "horror sound effect, creepy, scary, eerie",
                "cartoon": "cartoon sound effect, comedic, whoosh, boing",
                "musical": "musical stinger, transition, short melody",
                "foley": "foley sound, everyday object, realistic",
            }

            base_prompt = category_prompts.get(cat_id, "sound effect")
            full_prompt = f"{base_prompt}, {prompt}" if prompt else base_prompt

            # Generar
            audio = pipe(
                full_prompt,
                negative_prompt="music, melody, song, vocals, speech, low quality",
                num_inference_steps=100,
                audio_length_in_s=float(duration_sec),
                num_waveforms_per_prompt=1
            ).audios[0]

            task_update(task_id, progress=90, status="Guardando...")

            # Guardar
            output_dir = Path.home() / "STUDIA_Audio" / "sfx"
            output_dir.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = output_dir / f"sfx_{cat_id}_{timestamp}.wav"

            # AudioLDM2 devuelve numpy array a 16kHz
            scipy.io.wavfile.write(str(output_file), 16000, audio)

            task_complete(task_id, str(output_file))

            self.root.after(0, lambda: self._generacion_completada(str(output_file), "sfx"))

        except Exception as e:
            logger.error(f"Error generando SFX: {e}")
            task_fail(task_id, str(e))
            self.root.after(0, lambda err=str(e): self._generacion_error(err, "sfx"))

    def _generacion_completada(self, archivo_path, tipo):
        """Callback cuando la generación termina."""
        with self._lock:
            self._generating = False
            self.output_file = archivo_path

        # Restaurar botón
        if tipo == "music":
            if hasattr(self, 'btn_generate_music') and self.btn_generate_music.winfo_exists():
                self.btn_generate_music.configure(state="normal", text="🎵  GENERAR MÚSICA")
        else:
            if hasattr(self, 'btn_generate_sfx') and self.btn_generate_sfx.winfo_exists():
                self.btn_generate_sfx.configure(state="normal", text="🔊  GENERAR EFECTO")

        # Mostrar resultado
        self._mostrar_resultado(archivo_path, tipo)

        # Notificar Telegram
        tipo_txt = "Música" if tipo == "music" else "Efecto"
        telegram_notify(tipo_txt, f"Archivo: {Path(archivo_path).name}", archivo_path)

    def _generacion_error(self, error, tipo):
        """Callback cuando hay error."""
        with self._lock:
            self._generating = False

        # Restaurar botón
        if tipo == "music":
            if hasattr(self, 'btn_generate_music') and self.btn_generate_music.winfo_exists():
                self.btn_generate_music.configure(state="normal", text="🎵  GENERAR MÚSICA")
        else:
            if hasattr(self, 'btn_generate_sfx') and self.btn_generate_sfx.winfo_exists():
                self.btn_generate_sfx.configure(state="normal", text="🔊  GENERAR EFECTO")

        # Mostrar error en UI
        if hasattr(self, 'result_content') and self.result_content.winfo_exists():
            for widget in self.result_content.winfo_children():
                widget.destroy()

            ctk.CTkLabel(
                self.result_content,
                text=f"❌ Error: {error}",
                font=FONTS["body"],
                text_color=COLORS["error"],
                wraplength=500
            ).pack(pady=10)

    def _mostrar_resultado(self, archivo_path, tipo):
        """Muestra el resultado de la generación."""
        if not hasattr(self, 'result_content') or not self.result_content.winfo_exists():
            return

        for widget in self.result_content.winfo_children():
            widget.destroy()

        # Icono y título
        icon = "🎵" if tipo == "music" else "🔊"
        tipo_txt = "Música" if tipo == "music" else "Efecto"

        ctk.CTkLabel(
            self.result_content,
            text=f"{icon} {tipo_txt} generada correctamente",
            font=FONTS["body_bold"],
            text_color=COLORS["success"]
        ).pack(anchor="w")

        # Nombre archivo
        ctk.CTkLabel(
            self.result_content,
            text=f"📁 {Path(archivo_path).name}",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(5, 10))

        # Botones
        btn_frame = ctk.CTkFrame(self.result_content, fg_color="transparent")
        btn_frame.pack(fill="x")

        ctk.CTkButton(
            btn_frame,
            text="📂 Abrir carpeta",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["primary_dim"],
            width=140,
            command=lambda: self._abrir_carpeta(archivo_path)
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_frame,
            text="▶️ Reproducir",
            font=FONTS["body"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            width=140,
            command=lambda: self._reproducir(archivo_path)
        ).pack(side="left")

    def _abrir_carpeta(self, archivo_path):
        """Abre la carpeta del archivo."""
        import subprocess
        folder = Path(archivo_path).parent
        if sys.platform == "win32":
            os.startfile(folder)
        elif sys.platform == "darwin":
            subprocess.run(["open", str(folder)])
        else:
            subprocess.run(["xdg-open", str(folder)])

    def _reproducir(self, archivo_path):
        """Reproduce el archivo de audio."""
        import subprocess
        if sys.platform == "win32":
            os.startfile(archivo_path)
        elif sys.platform == "darwin":
            subprocess.run(["open", archivo_path])
        else:
            subprocess.run(["xdg-open", archivo_path])


# ═══════════════════════════════════════════════════════════════════════════════
# EJECUCIÓN STANDALONE
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("STUD.I.A - Música y Efectos")
    root.geometry("800x900")
    root.configure(fg_color=COLORS["bg_dark"])

    app = MusicGeneratorGUI(root)
    root.mainloop()
