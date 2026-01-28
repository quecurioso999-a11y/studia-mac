#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE v2.0 - Diseno Elegante
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import sys
import webbrowser
import traceback
import platform
from pathlib import Path

# Configurar UTF-8 para Windows (evita errores con emojis en consola)
if platform.system() == "Windows":
    try:
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        if hasattr(sys.stderr, 'reconfigure'):
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

try:
    from shared.config import config
    from shared.data import shared_data
    from shared.onboarding import OnboardingOverlay, Tooltip, PresetSelector, TOOLTIPS
    ONBOARDING_AVAILABLE = True
except ImportError:
    ONBOARDING_AVAILABLE = False
    try:
        from config import config
        from data import shared_data
    except ImportError:
        class MinimalConfig:
            claude_key = ""
            deepseek_key = ""
            replicate_key = ""
            elevenlabs_key = ""
            fish_audio_key = ""
            elevenlabs_voice_id = ""
            local_voice_path = ""
            def get_api_key(self, key): return ""
            def set_api_key(self, key, value): pass
        config = MinimalConfig()

        class MinimalData:
            _data = {"proyecto_activo_id": None}
            def get_active_project(self): return None
            def get_video_projects(self): return []
            def create_video_project(self, name): return {"id": "1", "nombre": name, "pasos": {}}
            def set_active_project(self, pid): pass
            def delete_video_project(self, pid): pass
            def rename_video_project(self, pid, name): pass
        shared_data = MinimalData()

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ═══════════════════════════════════════════════════════════════════════════════
# FUENTES MULTIPLATAFORMA
# ═══════════════════════════════════════════════════════════════════════════════

# Detectar fuente según sistema operativo
if platform.system() == "Darwin":  # macOS
    FONT_FAMILY = "SF Pro Display"
    FONT_FAMILY_FALLBACK = "Helvetica Neue"
elif platform.system() == "Windows":
    FONT_FAMILY = "Segoe UI"
    FONT_FAMILY_FALLBACK = "Arial"
else:  # Linux
    FONT_FAMILY = "Ubuntu"
    FONT_FAMILY_FALLBACK = "DejaVu Sans"

# ═══════════════════════════════════════════════════════════════════════════════
# COLORES - Paleta elegante con buen contraste
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f13",
    "bg_light": "#18181b",
    "bg_card": "#1c1c22",
    "bg_input": "#27272a",
    "bg_hover": "#2d2d33",
    
    "primary": "#6366f1",
    "primary_hover": "#818cf8",
    "accent": "#8b5cf6",
    
    "success": "#22c55e",
    "warning": "#f59e0b", 
    "error": "#ef4444",
    
    "cyan": "#22d3ee",
    "purple": "#a78bfa",
    "pink": "#f472b6",
    "orange": "#fb923c",
    "green": "#4ade80",
    "red": "#f87171",
    "yellow": "#fbbf24",
    
    "text": "#ffffff",
    "text_secondary": "#e4e4e7",
    "text_muted": "#a1a1aa",
    
    "border": "#27272a",
}

FONTS = {
    "hero": (FONT_FAMILY, 36, "bold"),
    "title": (FONT_FAMILY, 24, "bold"),
    "subtitle": (FONT_FAMILY, 18, "bold"),
    "heading": (FONT_FAMILY, 15, "bold"),
    "body": (FONT_FAMILY, 14),
    "body_bold": (FONT_FAMILY, 14, "bold"),
    "small": (FONT_FAMILY, 12),
    "tiny": (FONT_FAMILY, 11),
}

VERSION = "2.0.0"
SKOOL_LINK = "https://www.skool.com/studia"

MODULES = [
    {"id": "dashboard", "name": "Inicio", "icon": "🏠", "color": COLORS["cyan"]},
    {"id": "crear_video", "name": "🎬 Crear Video", "icon": "▶", "color": COLORS["green"]},
    {"id": "sep0", "type": "separator", "label": "MIS CANALES"},
    {"id": "canal_hub", "name": "Hub de Canales", "icon": "📺", "color": COLORS["primary"]},
    {"id": "sep1", "type": "separator", "label": "IDEACIÓN"},
    {"id": "asistente_ia", "name": "Asistente IA", "icon": "🤖", "color": COLORS["purple"]},
    {"id": "radar_tendencias", "name": "Radar + Ideas", "icon": "📡", "color": COLORS["orange"]},
    {"id": "analizador_virales", "name": "Analizador Virales", "icon": "🔬", "color": COLORS["red"]},
    {"id": "validador_viral", "name": "1. Filtro Ideas", "icon": "✅", "color": COLORS["green"]},
    {"id": "sep2", "type": "separator", "label": "CREACIÓN"},
    {"id": "guiones", "name": "Guiones", "icon": "📝", "color": COLORS["purple"]},
    {"id": "limpiador_guiones", "name": "Limpiador", "icon": "🧹", "color": COLORS["pink"]},
    {"id": "thumbnails", "name": "Thumbnails", "icon": "🖼", "color": COLORS["pink"]},
    {"id": "prompts", "name": "Prompts", "icon": "🎬", "color": COLORS["orange"]},
    {"id": "prompts_video", "name": "Prompts SORA", "icon": "🎬", "color": COLORS["pink"]},
    {"id": "predictor_potencial", "name": "2. Evaluar Guion", "icon": "🎯", "color": COLORS["green"]},
    {"id": "predictor_evolutivo", "name": "3. Mi Historial", "icon": "📊", "color": COLORS["purple"]},
    {"id": "sep3", "type": "separator", "label": "PRODUCCIÓN"},
    {"id": "browser_bot", "name": "Browser Bot", "icon": "🤖", "color": COLORS["cyan"]},
    {"id": "audio", "name": "Audio", "icon": "🔊", "color": COLORS["green"]},
    {"id": "musica", "name": "Música/SFX", "icon": "🎵", "color": COLORS["orange"]},
    {"id": "compresor", "name": "Compresor", "icon": "🗜", "color": COLORS["yellow"]},
    {"id": "sep4", "type": "separator", "label": "GESTIÓN"},
    {"id": "tracker", "name": "Tracker", "icon": "📅", "color": COLORS["cyan"]},
    {"id": "ajustes", "name": "Ajustes", "icon": "⚙", "color": COLORS["text_muted"]},
]


class STUDIAModern(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title(f"STUD.I.A ULTIMATE v{VERSION}")
        self.geometry("1500x900")
        self.minsize(1200, 700)
        self.configure(fg_color=COLORS["bg_dark"])
        
        self.current_module = None
        self.sidebar_buttons = {}

        self.crear_layout()
        self.cambiar_modulo("dashboard")

        # Mostrar onboarding si es primera vez
        if ONBOARDING_AVAILABLE:
            self.after(500, self._mostrar_onboarding)
    
    def crear_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.crear_sidebar()
        
        self.content_wrapper = ctk.CTkFrame(self, fg_color=COLORS["bg_dark"], corner_radius=0)
        self.content_wrapper.grid(row=0, column=1, sticky="nsew")
        self.content_wrapper.grid_columnconfigure(0, weight=1)
        self.content_wrapper.grid_rowconfigure(0, weight=1)
        
        self.content_area = tk.Frame(self.content_wrapper, bg=COLORS["bg_dark"])
        self.content_area.grid(row=0, column=0, sticky="nsew")
    
    def crear_sidebar(self):
        sidebar = ctk.CTkFrame(self, fg_color=COLORS["bg_medium"], width=260, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        
        logo_frame = ctk.CTkFrame(sidebar, fg_color=COLORS["bg_light"], corner_radius=16, height=90)
        logo_frame.pack(fill="x", padx=15, pady=(20, 15))
        logo_frame.pack_propagate(False)
        
        ctk.CTkLabel(logo_frame, text="STUD.I.A", font=(FONT_FAMILY, 26, "bold"), text_color=COLORS["text"]).pack(pady=(18, 0))
        ctk.CTkLabel(logo_frame, text="ULTIMATE", font=(FONT_FAMILY, 11), text_color=COLORS["primary"]).pack()
        
        menu_scroll = ctk.CTkScrollableFrame(sidebar, fg_color="transparent", scrollbar_button_color=COLORS["bg_hover"])
        menu_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        for module in MODULES:
            if module.get("type") == "separator":
                sep = ctk.CTkFrame(menu_scroll, fg_color="transparent", height=40)
                sep.pack(fill="x", pady=(12, 4))
                ctk.CTkLabel(sep, text=module["label"], font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="left", padx=8)
            else:
                self.crear_boton_sidebar(menu_scroll, module)
        
        footer = ctk.CTkFrame(sidebar, fg_color="transparent", height=50)
        footer.pack(fill="x", side="bottom", padx=15, pady=15)
        ctk.CTkLabel(footer, text=f"v{VERSION}", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack()
    
    def crear_boton_sidebar(self, parent, module):
        # Frame contenedor para el botón
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent", height=46, corner_radius=10)
        btn_frame.pack(fill="x", pady=2)
        btn_frame.pack_propagate(False)
        
        # Hacer el frame clickeable
        btn_frame.bind("<Enter>", lambda e, f=btn_frame: f.configure(fg_color=COLORS["bg_hover"]))
        btn_frame.bind("<Leave>", lambda e, f=btn_frame, m=module["id"]: f.configure(fg_color=COLORS["primary"] if self.current_module == m else "transparent"))
        btn_frame.bind("<Button-1>", lambda e, m=module["id"]: self.cambiar_modulo(m))
        btn_frame.configure(cursor="hand2")
        
        # Icono con ancho fijo
        icon_label = ctk.CTkLabel(btn_frame, text=module['icon'], font=(FONT_FAMILY, 16), text_color=COLORS["text_secondary"], width=30)
        icon_label.pack(side="left", padx=(12, 0))
        icon_label.bind("<Button-1>", lambda e, m=module["id"]: self.cambiar_modulo(m))
        
        # Nombre
        name_label = ctk.CTkLabel(btn_frame, text=module['name'], font=FONTS["body"], text_color=COLORS["text_secondary"], anchor="w")
        name_label.pack(side="left", padx=(8, 0), fill="x", expand=True)
        name_label.bind("<Button-1>", lambda e, m=module["id"]: self.cambiar_modulo(m))

        # Añadir tooltip si está disponible
        if ONBOARDING_AVAILABLE and module["id"] in TOOLTIPS:
            Tooltip(btn_frame, TOOLTIPS[module["id"]])

        self.sidebar_buttons[module["id"]] = {"frame": btn_frame, "icon": icon_label, "name": name_label, "color": module["color"]}
    
    def actualizar_sidebar_activo(self, module_id):
        for mid, data in self.sidebar_buttons.items():
            frame = data["frame"]
            icon = data["icon"]
            name = data["name"]
            if mid == module_id:
                frame.configure(fg_color=COLORS["primary"])
                icon.configure(text_color=COLORS["text"])
                name.configure(text_color=COLORS["text"])
            else:
                frame.configure(fg_color="transparent")
                icon.configure(text_color=COLORS["text_secondary"])
                name.configure(text_color=COLORS["text_secondary"])

    def _mostrar_onboarding(self):
        """Muestra el tutorial de onboarding si es la primera vez."""
        try:
            onboarding = OnboardingOverlay(self, on_complete=lambda: self.cambiar_modulo("crear_video"))
            onboarding.show()
        except Exception as e:
            print(f"[LAUNCHER] Error mostrando onboarding: {e}")

    def _compartir_studia(self):
        """Copia el link de STUD.I.A al portapapeles para compartir (thread-safe)."""
        link = SKOOL_LINK

        def _do_copy():
            try:
                # Usar self en lugar de self.root (la clase hereda de CTk)
                self.clipboard_clear()
                self.clipboard_append(link)
                self.update()  # Forzar actualización del portapapeles
                messagebox.showinfo("✅ ¡Link copiado!",
                    f"El link ya está en tu portapapeles:\n\n{link}\n\nPégalo donde quieras (Ctrl+V)")
            except tk.TclError as e:
                print(f"[LAUNCHER] Error de clipboard: {e}")
                # Si falla el clipboard, al menos mostrar el link
                messagebox.showinfo("📤 Compartir STUD.I.A",
                    f"Copia este link manualmente:\n\n{link}")
            except Exception as e:
                print(f"[LAUNCHER] Error inesperado en clipboard: {e}")
                messagebox.showinfo("📤 Compartir STUD.I.A",
                    f"Copia este link manualmente:\n\n{link}")

        # Ejecutar en el thread principal
        self.after(0, _do_copy)
    
    def cambiar_modulo(self, module_id):
        self.actualizar_sidebar_activo(module_id)
        self.current_module = module_id

        # Limpiar widgets anteriores de forma segura
        for widget in self.content_area.winfo_children():
            try:
                widget.pack_forget()  # Primero quitar del layout
                widget.destroy()       # Luego destruir
            except Exception:
                pass  # Ignorar si ya fue destruido
        
        if module_id == "dashboard":
            self.mostrar_dashboard()
        elif module_id == "ajustes":
            self.mostrar_ajustes()
        elif module_id == "audio":
            self.mostrar_audio()
        elif module_id == "musica":
            self.mostrar_musica()
        else:
            self.cargar_modulo(module_id)
    
    def mostrar_dashboard(self):
        for widget in self.content_area.winfo_children():
            widget.destroy()
        
        main = ctk.CTkFrame(self.content_area, fg_color=COLORS["bg_dark"])
        main.pack(fill="both", expand=True)
        
        scroll = ctk.CTkScrollableFrame(main, fg_color=COLORS["bg_dark"], scrollbar_button_color=COLORS["bg_hover"])
        scroll.pack(fill="both", expand=True, padx=40, pady=30)
        
        # ═══════════════════════════════════════════════════════════════════════
        # SECCIÓN SUPERIOR - DOS COLUMNAS
        # ═══════════════════════════════════════════════════════════════════════
        top_section = ctk.CTkFrame(scroll, fg_color="transparent")
        top_section.pack(fill="x", pady=(0, 30))
        top_section.grid_columnconfigure(0, weight=1)
        top_section.grid_columnconfigure(1, weight=1)
        
        # COLUMNA IZQUIERDA - Bienvenido
        hero = ctk.CTkFrame(top_section, fg_color=COLORS["bg_light"], corner_radius=20)
        hero.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        
        hero_inner = ctk.CTkFrame(hero, fg_color="transparent")
        hero_inner.pack(fill="both", expand=True, padx=35, pady=35)
        
        ctk.CTkLabel(hero_inner, text="Bienvenido a STUD.I.A", font=FONTS["hero"], text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(hero_inner, text="La suite de inteligencia artificial más completa para crear contenido viral.", font=FONTS["body"], text_color=COLORS["text_secondary"], wraplength=380).pack(anchor="w", pady=(10, 25))
        
        stats_frame = ctk.CTkFrame(hero_inner, fg_color="transparent")
        stats_frame.pack(fill="x")
        
        for valor, label in [("700M+", "Visitas generadas"), ("100M+", "Visitas en Enero"), ("16+", "Herramientas IA")]:
            stat_box = ctk.CTkFrame(stats_frame, fg_color=COLORS["bg_card"], corner_radius=12)
            stat_box.pack(side="left", padx=(0, 12), pady=5)
            inner = ctk.CTkFrame(stat_box, fg_color="transparent")
            inner.pack(padx=18, pady=14)
            ctk.CTkLabel(inner, text=valor, font=FONTS["title"], text_color=COLORS["primary"]).pack()
            ctk.CTkLabel(inner, text=label, font=FONTS["small"], text_color=COLORS["text_secondary"]).pack()
        
        # COLUMNA DERECHA - ¿Qué es STUD.I.A?
        que_es = ctk.CTkFrame(top_section, fg_color=COLORS["bg_light"], corner_radius=20)
        que_es.grid(row=0, column=1, sticky="nsew", padx=(15, 0))
        
        que_inner = ctk.CTkFrame(que_es, fg_color="transparent")
        que_inner.pack(fill="both", expand=True, padx=35, pady=35)
        
        ctk.CTkLabel(que_inner, text="¿Qué es STUD.I.A?", font=FONTS["title"], text_color=COLORS["text"]).pack(anchor="w")
        
        ctk.CTkLabel(que_inner, text="STUD.I.A es una suite completa de herramientas de inteligencia artificial diseñada para creadores de contenido.", font=FONTS["body"], text_color=COLORS["text_secondary"], justify="left", wraplength=380).pack(anchor="w", pady=(15, 8))
        
        ctk.CTkLabel(que_inner, text="Desde encontrar ideas virales hasta generar guiones, imágenes, videos y programar publicaciones, todo en un solo lugar.", font=FONTS["body"], text_color=COLORS["text_secondary"], justify="left", wraplength=380).pack(anchor="w")
        
        # ═══════════════════════════════════════════════════════════════════════
        # SECCIÓN MORADA - COMUNIDAD
        # ═══════════════════════════════════════════════════════════════════════
        ref = ctk.CTkFrame(scroll, fg_color=COLORS["primary"], corner_radius=20)
        ref.pack(fill="x", pady=(0, 30))
        ref_inner = ctk.CTkFrame(ref, fg_color="transparent")
        ref_inner.pack(fill="x", padx=40, pady=28)
        
        # Contenido izquierda
        ref_left = ctk.CTkFrame(ref_inner, fg_color="transparent")
        ref_left.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(ref_left, text="💜 ¿Te está gustando STUD.I.A?", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(ref_left, text="Compártelo con alguien y únete a nuestra comunidad en Skool.", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(5, 0))
        
        # Botones derecha
        ref_btns = ctk.CTkFrame(ref_inner, fg_color="transparent")
        ref_btns.pack(side="right")
        
        ctk.CTkButton(ref_btns, text="📤 Compartir STUD.I.A", 
                     fg_color=COLORS["text"], hover_color=COLORS["text_secondary"], 
                     text_color=COLORS["primary"], font=FONTS["body_bold"], 
                     height=42, corner_radius=10, 
                     command=self._compartir_studia).pack(side="left", padx=(0, 12))
        
        ctk.CTkButton(ref_btns, text="Unirse a la comunidad →", 
                     fg_color="#5b21b6", hover_color="#4c1d95", 
                     text_color=COLORS["text"], font=FONTS["body_bold"], 
                     height=42, corner_radius=10, 
                     command=lambda: webbrowser.open(SKOOL_LINK)).pack(side="left")
        
        # ═══════════════════════════════════════════════════════════════════════
        # TODAS LAS HERRAMIENTAS EN TARJETAS
        # ═══════════════════════════════════════════════════════════════════════
        ctk.CTkLabel(scroll, text="Herramientas", font=FONTS["title"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 20))
        
        tools_grid = ctk.CTkFrame(scroll, fg_color="transparent")
        tools_grid.pack(fill="x", pady=(0, 30))
        
        # TODAS las herramientas en el mismo formato
        herramientas = [
            ("📺", "Hub de Canales", "Gestiona tus canales", "canal_hub", COLORS["primary"]),
            ("🤖", "Asistente IA", "Pregunta cualquier cosa", "asistente_ia", COLORS["purple"]),
            ("📡", "Radar + Ideas", "Tendencias y genera ideas", "radar_tendencias", COLORS["orange"]),
            ("🔬", "Analizador", "Analiza videos virales", "analizador_virales", COLORS["red"]),
            ("✅", "1. Filtro Ideas", "ANTES de escribir: valida si vale la pena", "validador_viral", COLORS["green"]),
            ("🖼️", "Thumbnails", "Fórmulas de miniaturas", "thumbnails", COLORS["pink"]),
            ("🎯", "2. Evaluar Guion", "ANTES de publicar: analiza tu guion", "predictor_potencial", COLORS["green"]),
            ("📊", "3. Mi Historial", "DESPUES de publicar: aprende de tus datos", "predictor_evolutivo", COLORS["purple"]),
            ("📝", "Guiones", "Genera guiones con IA", "guiones", COLORS["purple"]),
            ("🧹", "Limpiador", "Optimiza guiones para shorts", "limpiador_guiones", COLORS["pink"]),
            ("🎬", "Prompts", "Genera prompts cinematográficos", "prompts", COLORS["orange"]),
            ("🎬", "Prompts SORA", "Prompts + Bot automático", "prompts_video", COLORS["pink"]),
            ("🔊", "Audio", "Genera voces", "audio", COLORS["green"]),
            ("🎵", "Música/SFX", "Genera música y efectos", "musica", COLORS["orange"]),
            ("🗜️", "Compresor", "Comprime imágenes", "compresor", COLORS["yellow"]),
            ("📅", "Tracker", "Organiza contenido", "tracker", COLORS["cyan"]),
        ]
        
        for i, (icon, nombre, desc, modulo, color) in enumerate(herramientas):
            row = i // 4
            col = i % 4
            
            card = ctk.CTkFrame(tools_grid, fg_color=COLORS["bg_light"], corner_radius=16)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            tools_grid.grid_columnconfigure(col, weight=1)
            card.configure(cursor="hand2")
            card.bind("<Button-1>", lambda e, m=modulo: self.cambiar_modulo(m))
            
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(padx=20, pady=22)
            inner.bind("<Button-1>", lambda e, m=modulo: self.cambiar_modulo(m))
            
            icon_bg = ctk.CTkFrame(inner, fg_color=color, width=48, height=48, corner_radius=12)
            icon_bg.pack()
            icon_bg.pack_propagate(False)
            icon_bg.bind("<Button-1>", lambda e, m=modulo: self.cambiar_modulo(m))
            ctk.CTkLabel(icon_bg, text=icon, font=(FONT_FAMILY, 22)).place(relx=0.5, rely=0.5, anchor="center")
            
            ctk.CTkLabel(inner, text=nombre, font=FONTS["body_bold"], text_color=COLORS["text"]).pack(pady=(12, 4))
            ctk.CTkLabel(inner, text=desc, font=FONTS["tiny"], text_color=COLORS["text_secondary"], wraplength=160).pack()
    
    def cargar_modulo(self, module_id):
        # Módulos especiales que abren ventana aparte
        if module_id == "imagen_ia_local":
            self.abrir_imagen_ia_local()
            return
        elif module_id == "browser_bot":
            self.abrir_browser_bot()
            return

        modulos = {
            "crear_video": ("CrearVideoGUI", "crear_video"),
            "canal_hub": ("CanalHubApp", "canal_hub"),
            "asistente_ia": ("AsistenteIAGUI", "asistente_ia"),
            "radar_tendencias": ("RadarTendenciasGUI", "radar_tendencias"),
            "analizador_virales": ("AnalizadorViralesGUI", "analizador_virales"),
            "validador_viral": ("ValidadorViralGUI", "validador_viral"),
            "thumbnails": ("ThumbnailOutlierGUI", "thumbnails"),
            "predictor_potencial": ("PredictorPotencialGUI", "predictor_potencial"),
            "predictor_evolutivo": ("PredictorEvolutivoGUI", "predictor_evolutivo.gui"),
            "guiones": ("GuionViralAppV3", "guiones"),
            "limpiador_guiones": ("LimpiadorGuionesGUI", "limpiador_guiones"),
            "prompts": ("STUDIAApp", "prompts"),
            "prompts_video": ("PromptsVideoGenerator", "prompts_video"),
            "prompts_sora": ("PromptsSoraGenerator", "prompts_sora"),
            "imagenes": ("GeneradorImagenesGUI", "imagenes"),
            "compresor": ("CompresorImagenes", "compresor"),
            "tracker": ("ContentTracker", "tracker"),
        }
        
        if module_id not in modulos:
            return
        
        clase, archivo = modulos[module_id]
        
        try:
            try:
                mod = __import__(f"modules.{archivo}", fromlist=[clase])
            except ImportError:
                mod = __import__(archivo, fromlist=[clase])
            
            cls = getattr(mod, clase)
            
            # Cargar todos los módulos de la misma forma
            cls(self, embedded=True, parent_frame=self.content_area)
        except Exception as e:
            self.mostrar_error(module_id, str(e))
    
    def mostrar_error(self, nombre, error):
        # Log completo del error
        print(f"[LAUNCHER] Error cargando módulo '{nombre}':")
        print(f"  Error: {error}")
        traceback.print_exc()

        frame = ctk.CTkFrame(self.content_area, fg_color=COLORS["bg_dark"])
        frame.pack(fill="both", expand=True, padx=40, pady=40)
        ctk.CTkLabel(frame, text=f"❌ Error cargando {nombre}", font=FONTS["title"], text_color=COLORS["error"]).pack(pady=20)

        # Mostrar error principal
        ctk.CTkLabel(frame, text=str(error), font=("Consolas", 12), text_color=COLORS["text_secondary"], wraplength=800).pack(pady=10)

        # Obtener traceback completo para mostrar
        tb_str = traceback.format_exc()
        if tb_str and "NoneType" not in tb_str:
            # Crear área scrollable para el traceback
            tb_frame = ctk.CTkFrame(frame, fg_color=COLORS["bg_card"], corner_radius=10)
            tb_frame.pack(fill="x", padx=20, pady=10)
            ctk.CTkLabel(tb_frame, text="📋 Detalles técnicos:", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", padx=15, pady=(10, 5))
            ctk.CTkLabel(tb_frame, text=tb_str[:1000], font=("Consolas", 10), text_color=COLORS["text_muted"], wraplength=760, justify="left").pack(padx=15, pady=(0, 10))

        ctk.CTkButton(frame, text="← Volver", fg_color=COLORS["primary"], command=lambda: self.cambiar_modulo("dashboard")).pack(pady=20)
    
    def mostrar_audio(self):
        """Carga el módulo completo de Audio con Kokoro, Fish.audio y ElevenLabs."""
        try:
            try:
                from modules.audio import AudioGeneratorGUI
            except ImportError:
                from audio import AudioGeneratorGUI

            AudioGeneratorGUI(self, embedded=True, parent_frame=self.content_area)

        except Exception as e:
            self.mostrar_error("Audio", str(e))

    def mostrar_musica(self):
        """Carga el módulo de Música y SFX (ACE-Step + Stable Audio)."""
        try:
            try:
                from modules.music import MusicGeneratorGUI
            except ImportError:
                from music import MusicGeneratorGUI

            MusicGeneratorGUI(self, embedded=True, parent_frame=self.content_area)

        except Exception as e:
            self.mostrar_error("Música/SFX", str(e))

    def abrir_imagen_ia_local(self):
        """Abre el módulo de generación de imágenes con IA local (FLUX)."""
        try:
            try:
                from modules.image_generator import abrir_modulo
            except ImportError:
                from image_generator import abrir_modulo
            abrir_modulo(self)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el módulo:\n{str(e)}\n\nAsegúrate de que image_generator.py está en la carpeta modules/")
    
    def abrir_auto_video(self):
        """Abre el modulo unificado de Auto Video (Veo3 + RunPod + Local)."""
        # Limpiar area de contenido
        for widget in self.content_area.winfo_children():
            widget.destroy()

        try:
            try:
                from modules.video_generator_unified import abrir_modulo
            except ImportError:
                from video_generator_unified import abrir_modulo
            abrir_modulo(parent=self, embedded=True, parent_frame=self.content_area)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el modulo:\n{str(e)}\n\nAsegurate de que video_generator_unified.py esta en la carpeta modules/")

    def abrir_browser_bot(self):
        """Abre el modulo de Browser Bot (automatización VEO/Nano Banana Pro)."""
        for widget in self.content_area.winfo_children():
            widget.destroy()

        try:
            try:
                from modules.video_automation import abrir_modulo
            except ImportError:
                from video_automation import abrir_modulo
            abrir_modulo(parent=self, embedded=True, parent_frame=self.content_area)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir Browser Bot:\n{str(e)}\n\nAsegurate de tener instalado:\npip install selenium undetected-chromedriver")

    def mostrar_ajustes(self):
        for widget in self.content_area.winfo_children():
            widget.destroy()
        
        main = ctk.CTkFrame(self.content_area, fg_color=COLORS["bg_dark"])
        main.pack(fill="both", expand=True)
        
        scroll = ctk.CTkScrollableFrame(main, fg_color=COLORS["bg_dark"], scrollbar_button_color=COLORS["bg_hover"])
        scroll.pack(fill="both", expand=True, padx=40, pady=30)
        
        # HEADER
        ctk.CTkLabel(scroll, text="Configuración", font=FONTS["title"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 10))
        ctk.CTkLabel(scroll, text="Configura tus API keys para usar todas las funciones de STUD.I.A", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(0, 30))
        
        self.api_entries = {}
        
        # ═══════════════════════════════════════════════════════════════════════
        # TAVILY - DESTACADO
        # ═══════════════════════════════════════════════════════════════════════
        tavily_key = config.get_api_key("tavily") or ""
        tavily_configurado = bool(tavily_key)
        
        tavily_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_light"], corner_radius=16, border_width=2, border_color=COLORS["orange"] if not tavily_configurado else COLORS["border"])
        tavily_card.pack(fill="x", pady=(0, 20))
        
        tavily_inner = ctk.CTkFrame(tavily_card, fg_color="transparent")
        tavily_inner.pack(fill="x", padx=30, pady=25)
        
        # Header con estado
        tavily_header = ctk.CTkFrame(tavily_inner, fg_color="transparent")
        tavily_header.pack(fill="x", pady=(0, 15))
        
        icon_frame = ctk.CTkFrame(tavily_header, fg_color=COLORS["orange"], width=45, height=45, corner_radius=12)
        icon_frame.pack(side="left")
        icon_frame.pack_propagate(False)
        ctk.CTkLabel(icon_frame, text="🌐", font=(FONT_FAMILY, 20)).place(relx=0.5, rely=0.5, anchor="center")
        
        title_frame = ctk.CTkFrame(tavily_header, fg_color="transparent")
        title_frame.pack(side="left", padx=15)
        
        title_row = ctk.CTkFrame(title_frame, fg_color="transparent")
        title_row.pack(anchor="w")
        ctk.CTkLabel(title_row, text="Tavily API", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(side="left")
        
        status_color = COLORS["success"] if tavily_configurado else COLORS["text_muted"]
        status_text = "✓ ACTIVO" if tavily_configurado else "NO CONFIGURADO"
        ctk.CTkLabel(title_row, text=f"  {status_text}  ", font=FONTS["tiny"], text_color=COLORS["text"] if tavily_configurado else COLORS["text_muted"], fg_color=status_color if tavily_configurado else COLORS["bg_hover"], corner_radius=8).pack(side="left", padx=10)
        
        ctk.CTkLabel(title_frame, text="Búsqueda web en tiempo real para Radar de Tendencias", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        
        # Info box
        info_box = ctk.CTkFrame(tavily_inner, fg_color="#1B2A41", corner_radius=10)
        info_box.pack(fill="x", pady=(0, 15))
        info_inner = ctk.CTkFrame(info_box, fg_color="transparent")
        info_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(info_inner, text="ℹ️ ¿Qué es Tavily?", font=FONTS["body_bold"], text_color=COLORS["cyan"]).pack(anchor="w")
        ctk.CTkLabel(info_inner, text="Tavily es una API de búsqueda web diseñada para IA. Permite buscar noticias y artículos actuales, complementando Google Trends con información en tiempo real.", font=FONTS["small"], text_color=COLORS["text_secondary"], wraplength=700, justify="left").pack(anchor="w", pady=(5, 0))
        
        # Coste box
        cost_box = ctk.CTkFrame(tavily_inner, fg_color="#1B3D2F", corner_radius=10)
        cost_box.pack(fill="x", pady=(0, 15))
        cost_inner = ctk.CTkFrame(cost_box, fg_color="transparent")
        cost_inner.pack(fill="x", padx=15, pady=12)
        
        cost_row = ctk.CTkFrame(cost_inner, fg_color="transparent")
        cost_row.pack(fill="x")
        
        ctk.CTkLabel(cost_row, text="💰 GRATIS", font=FONTS["body_bold"], text_color=COLORS["success"]).pack(side="left")
        ctk.CTkLabel(cost_row, text="1,000 búsquedas/mes  •  $0.01 por búsqueda extra", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(side="left", padx=15)
        
        # Pasos
        steps_box = ctk.CTkFrame(tavily_inner, fg_color="#2D1F0F", corner_radius=10)
        steps_box.pack(fill="x", pady=(0, 15))
        steps_inner = ctk.CTkFrame(steps_box, fg_color="transparent")
        steps_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(steps_inner, text="📋 Cómo obtener tu API Key:", font=FONTS["body_bold"], text_color=COLORS["orange"]).pack(anchor="w", pady=(0, 10))
        
        pasos = [
            "Entra en tavily.com y crea una cuenta gratis",
            "Ve a Dashboard → API Keys",
            "Copia tu API key (empieza por tvly-...)",
            "Pégala aquí abajo y guarda"
        ]
        for i, paso in enumerate(pasos, 1):
            paso_row = ctk.CTkFrame(steps_inner, fg_color="transparent")
            paso_row.pack(fill="x", pady=3)
            
            num_frame = ctk.CTkFrame(paso_row, fg_color=COLORS["orange"], width=22, height=22, corner_radius=11)
            num_frame.pack(side="left")
            num_frame.pack_propagate(False)
            ctk.CTkLabel(num_frame, text=str(i), font=FONTS["tiny"], text_color="#000000").place(relx=0.5, rely=0.5, anchor="center")
            
            ctk.CTkLabel(paso_row, text=paso, font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(side="left", padx=10)
        
        # Campo + Botón
        field_row = ctk.CTkFrame(tavily_inner, fg_color="transparent")
        field_row.pack(fill="x")
        
        tavily_entry = ctk.CTkEntry(field_row, placeholder_text="tvly-...", height=45, fg_color=COLORS["bg_input"], border_color=COLORS["border"], text_color=COLORS["text"], show="•", corner_radius=10)
        tavily_entry.pack(side="left", fill="x", expand=True)
        tavily_entry.insert(0, tavily_key)
        self.api_entries["tavily"] = tavily_entry
        
        ctk.CTkButton(field_row, text="🌐 Abrir Tavily", fg_color=COLORS["orange"], hover_color="#ea580c", text_color="#000000", font=FONTS["body_bold"], width=140, height=45, corner_radius=10, command=lambda: webbrowser.open("https://tavily.com")).pack(side="left", padx=(15, 0))
        
        # ═══════════════════════════════════════════════════════════════════════
        # APIs DE TENDENCIAS (GRATIS)
        # ═══════════════════════════════════════════════════════════════════════
        trends_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_light"], corner_radius=16)
        trends_card.pack(fill="x", pady=(0, 20))
        
        trends_inner = ctk.CTkFrame(trends_card, fg_color="transparent")
        trends_inner.pack(fill="x", padx=30, pady=25)
        
        # Header
        trends_header = ctk.CTkFrame(trends_inner, fg_color="transparent")
        trends_header.pack(fill="x", pady=(0, 20))
        
        trends_icon = ctk.CTkFrame(trends_header, fg_color=COLORS["cyan"], width=45, height=45, corner_radius=12)
        trends_icon.pack(side="left")
        trends_icon.pack_propagate(False)
        ctk.CTkLabel(trends_icon, text="📡", font=(FONT_FAMILY, 20)).place(relx=0.5, rely=0.5, anchor="center")
        
        trends_title = ctk.CTkFrame(trends_header, fg_color="transparent")
        trends_title.pack(side="left", padx=15)
        ctk.CTkLabel(trends_title, text="APIs de Tendencias (GRATIS)", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(trends_title, text="Mejoran la detección de tendencias virales en Radar + Ideas", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        
        # ═══════════════════════════════════════════════════════════════════════
        # YOUTUBE DATA API - INSTRUCCIONES DETALLADAS
        # ═══════════════════════════════════════════════════════════════════════
        yt_section = ctk.CTkFrame(trends_inner, fg_color="#1B2A41", corner_radius=12)
        yt_section.pack(fill="x", pady=(0, 15))
        
        yt_section_inner = ctk.CTkFrame(yt_section, fg_color="transparent")
        yt_section_inner.pack(fill="x", padx=18, pady=15)
        
        # Título YouTube
        yt_title_row = ctk.CTkFrame(yt_section_inner, fg_color="transparent")
        yt_title_row.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(yt_title_row, text="📺 YouTube Data API", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(side="left")
        ctk.CTkLabel(yt_title_row, text="  10,000/día GRATIS  ", font=FONTS["tiny"], text_color="#000", fg_color=COLORS["success"], corner_radius=6).pack(side="left", padx=10)
        
        ctk.CTkLabel(yt_section_inner, text="Obtiene los videos que están siendo VIRALES ahora mismo en YouTube por categoría", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(0, 10))
        
        # Pasos detallados YouTube
        yt_steps = ctk.CTkFrame(yt_section_inner, fg_color="#0D1B2A", corner_radius=8)
        yt_steps.pack(fill="x", pady=(0, 12))
        yt_steps_inner = ctk.CTkFrame(yt_steps, fg_color="transparent")
        yt_steps_inner.pack(fill="x", padx=12, pady=10)
        
        ctk.CTkLabel(yt_steps_inner, text="📋 Pasos para obtener tu API Key:", font=FONTS["body_bold"], text_color=COLORS["cyan"]).pack(anchor="w", pady=(0, 8))
        
        youtube_pasos = [
            "1️⃣ Entra en console.cloud.google.com e inicia sesión con tu cuenta Google",
            "2️⃣ Arriba a la izquierda, click en 'Seleccionar proyecto' → 'PROYECTO NUEVO'",
            "3️⃣ Nombre: 'STUDIA' (o lo que quieras) → Click 'CREAR'",
            "4️⃣ Espera 10 segundos y selecciona tu proyecto nuevo arriba",
            "5️⃣ Menú izquierdo: 'APIs y servicios' → 'Biblioteca'",
            "6️⃣ Busca 'YouTube Data API v3' → Click en ella → 'HABILITAR'",
            "7️⃣ Click en 'CREAR CREDENCIALES' (botón azul arriba)",
            "8️⃣ Selecciona 'Clave de API' → Se genera tu key (AIza...)",
            "9️⃣ Copia la key y pégala aquí abajo"
        ]
        
        for paso in youtube_pasos:
            ctk.CTkLabel(yt_steps_inner, text=paso, font=FONTS["tiny"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=1)
        
        # Campo YouTube
        yt_field = ctk.CTkFrame(yt_section_inner, fg_color="transparent")
        yt_field.pack(fill="x")
        
        youtube_key = config.get_api_key("youtube") or ""
        yt_entry = ctk.CTkEntry(yt_field, placeholder_text="AIza...", height=42, fg_color=COLORS["bg_input"], border_color=COLORS["border"], text_color=COLORS["text"], show="•", corner_radius=10)
        yt_entry.pack(side="left", fill="x", expand=True)
        yt_entry.insert(0, youtube_key)
        self.api_entries["youtube"] = yt_entry
        
        ctk.CTkButton(yt_field, text="🌐 Abrir Google Cloud", fg_color=COLORS["cyan"], hover_color=COLORS["primary"], text_color="#000", width=160, height=42, corner_radius=10, command=lambda: webbrowser.open("https://console.cloud.google.com/apis/library/youtube.googleapis.com")).pack(side="left", padx=(10, 0))
        
        # ═══════════════════════════════════════════════════════════════════════
        # CURRENTS API - CORREGIDO 20/día
        # ═══════════════════════════════════════════════════════════════════════
        currents_section = ctk.CTkFrame(trends_inner, fg_color="#1B2A41", corner_radius=12)
        currents_section.pack(fill="x")
        
        currents_section_inner = ctk.CTkFrame(currents_section, fg_color="transparent")
        currents_section_inner.pack(fill="x", padx=18, pady=15)
        
        # Título Currents
        currents_title_row = ctk.CTkFrame(currents_section_inner, fg_color="transparent")
        currents_title_row.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(currents_title_row, text="📰 Currents News API", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(side="left")
        ctk.CTkLabel(currents_title_row, text="  20/día GRATIS  ", font=FONTS["tiny"], text_color="#000", fg_color=COLORS["yellow"], corner_radius=6).pack(side="left", padx=10)
        
        ctk.CTkLabel(currents_section_inner, text="Obtiene noticias trending por categoría en español (complementa a YouTube)", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(0, 10))
        
        # Pasos Currents
        currents_steps = ctk.CTkFrame(currents_section_inner, fg_color="#0D1B2A", corner_radius=8)
        currents_steps.pack(fill="x", pady=(0, 12))
        currents_steps_inner = ctk.CTkFrame(currents_steps, fg_color="transparent")
        currents_steps_inner.pack(fill="x", padx=12, pady=10)
        
        ctk.CTkLabel(currents_steps_inner, text="📋 Pasos:", font=FONTS["body_bold"], text_color=COLORS["cyan"]).pack(anchor="w", pady=(0, 5))
        ctk.CTkLabel(currents_steps_inner, text="1️⃣ Entra en currentsapi.services/en → Click 'Get Free API Key'", font=FONTS["tiny"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        ctk.CTkLabel(currents_steps_inner, text="2️⃣ Regístrate con tu email → Verifica el email", font=FONTS["tiny"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        ctk.CTkLabel(currents_steps_inner, text="3️⃣ En el Dashboard, ve a 'API Keys' → Copia tu key", font=FONTS["tiny"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        
        # Campo Currents
        currents_field = ctk.CTkFrame(currents_section_inner, fg_color="transparent")
        currents_field.pack(fill="x")
        
        currents_key = config.get_api_key("currents") or ""
        currents_entry = ctk.CTkEntry(currents_field, placeholder_text="Tu API key...", height=42, fg_color=COLORS["bg_input"], border_color=COLORS["border"], text_color=COLORS["text"], show="•", corner_radius=10)
        currents_entry.pack(side="left", fill="x", expand=True)
        currents_entry.insert(0, currents_key)
        self.api_entries["currents"] = currents_entry
        
        ctk.CTkButton(currents_field, text="🌐 Abrir Currents", fg_color=COLORS["yellow"], hover_color=COLORS["orange"], text_color="#000", width=140, height=42, corner_radius=10, command=lambda: webbrowser.open("https://currentsapi.services/en")).pack(side="left", padx=(10, 0))
        
        # ═══════════════════════════════════════════════════════════════════════
        # APIs DE INTELIGENCIA ARTIFICIAL
        # ═══════════════════════════════════════════════════════════════════════
        ia_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_light"], corner_radius=16)
        ia_card.pack(fill="x", pady=(0, 20))
        
        ia_inner = ctk.CTkFrame(ia_card, fg_color="transparent")
        ia_inner.pack(fill="x", padx=30, pady=25)
        
        # Header
        ia_header = ctk.CTkFrame(ia_inner, fg_color="transparent")
        ia_header.pack(fill="x", pady=(0, 20))
        
        ia_icon = ctk.CTkFrame(ia_header, fg_color=COLORS["purple"], width=45, height=45, corner_radius=12)
        ia_icon.pack(side="left")
        ia_icon.pack_propagate(False)
        ctk.CTkLabel(ia_icon, text="🧠", font=(FONT_FAMILY, 20)).place(relx=0.5, rely=0.5, anchor="center")
        
        ia_title = ctk.CTkFrame(ia_header, fg_color="transparent")
        ia_title.pack(side="left", padx=15)
        ctk.CTkLabel(ia_title, text="APIs de Inteligencia Artificial", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(ia_title, text="Necesitas al menos una para usar STUD.I.A", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        
        # Claude
        self._crear_campo_api(ia_inner, "Claude (Anthropic)", "claude", config.claude_key, "sk-ant-...", "https://console.anthropic.com", COLORS["purple"])
        
        # DeepSeek
        self._crear_campo_api(ia_inner, "DeepSeek", "deepseek", config.deepseek_key, "sk-...", "https://platform.deepseek.com", COLORS["cyan"])
        
        # ═══════════════════════════════════════════════════════════════════════
        # APIs MULTIMEDIA
        # ═══════════════════════════════════════════════════════════════════════
        media_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_light"], corner_radius=16)
        media_card.pack(fill="x", pady=(0, 20))
        
        media_inner = ctk.CTkFrame(media_card, fg_color="transparent")
        media_inner.pack(fill="x", padx=30, pady=25)
        
        # Header
        media_header = ctk.CTkFrame(media_inner, fg_color="transparent")
        media_header.pack(fill="x", pady=(0, 20))
        
        media_icon = ctk.CTkFrame(media_header, fg_color=COLORS["pink"], width=45, height=45, corner_radius=12)
        media_icon.pack(side="left")
        media_icon.pack_propagate(False)
        ctk.CTkLabel(media_icon, text="🎨", font=(FONT_FAMILY, 20)).place(relx=0.5, rely=0.5, anchor="center")
        
        media_title = ctk.CTkFrame(media_header, fg_color="transparent")
        media_title.pack(side="left", padx=15)
        ctk.CTkLabel(media_title, text="APIs Multimedia", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(media_title, text="Para generación de imágenes y audio", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        
        # Replicate
        self._crear_campo_api(media_inner, "Replicate", "replicate", config.replicate_key, "r8_...", "https://replicate.com/account/api-tokens", COLORS["pink"])
        
        # ElevenLabs
        self._crear_campo_api(media_inner, "ElevenLabs (Audio Premium)", "elevenlabs", config.elevenlabs_key, "Tu API key...", "https://elevenlabs.io/app/settings/api-keys", COLORS["green"])
        
        # Fish Audio
        self._crear_campo_api(media_inner, "Fish Audio (Audio Pro)", "fish_audio", config.fish_audio_key, "Tu API key...", "https://fish.audio/settings/api", COLORS["cyan"])
        
        # ═══════════════════════════════════════════════════════════════════════
        # BOTÓN GUARDAR
        # ═══════════════════════════════════════════════════════════════════════
        ctk.CTkButton(scroll, text="💾  GUARDAR TODAS LAS API KEYS", fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"], font=FONTS["body_bold"], height=55, corner_radius=12, command=self.guardar_config).pack(fill="x", pady=(10, 20))
        
        # INFO
        info_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_light"], corner_radius=16)
        info_card.pack(fill="x", pady=(0, 20))
        
        info_inner = ctk.CTkFrame(info_card, fg_color="transparent")
        info_inner.pack(fill="x", padx=30, pady=20)
        
        ctk.CTkLabel(info_inner, text="ℹ️ Información", font=FONTS["body_bold"], text_color=COLORS["text_muted"]).pack(anchor="w")
        ctk.CTkLabel(info_inner, text=f"STUD.I.A ULTIMATE v{VERSION}", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(8, 0))
        ctk.CTkLabel(info_inner, text="Suite Total Unificada de Inteligencia Artificial", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
    
    def _crear_campo_api(self, parent, nombre, key, valor, placeholder, url, color):
        """Crea un campo de API con botón para abrir web."""
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=8)
        
        entry = ctk.CTkEntry(row, placeholder_text=placeholder or nombre, height=45, fg_color=COLORS["bg_input"], border_color=COLORS["border"], text_color=COLORS["text"], show="•", corner_radius=10)
        entry.pack(side="left", fill="x", expand=True)
        entry.insert(0, valor or "")
        
        # Label encima del campo
        ctk.CTkLabel(row, text=nombre, font=FONTS["small"], text_color=COLORS["text_secondary"]).place(x=12, y=-8)
        
        if url:
            ctk.CTkButton(row, text="↗", fg_color=color, hover_color=COLORS["bg_hover"], text_color=COLORS["text"], width=45, height=45, corner_radius=10, command=lambda: webbrowser.open(url)).pack(side="left", padx=(10, 0))
        
        self.api_entries[key] = entry
    
    def guardar_config(self):
        try:
            for key, entry in self.api_entries.items():
                config.set_api_key(key, entry.get())
            messagebox.showinfo("Guardado", "✅ Configuración guardada correctamente")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {str(e)}")


def main():
    app = STUDIAModern()
    app.mainloop()

if __name__ == "__main__":
    main()
