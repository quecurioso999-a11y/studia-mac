#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Tema Visual Unificado
Paleta Cyberpunk/Neon para toda la aplicación
"""

import platform

# ═══════════════════════════════════════════════════════════════════════════════
# FUENTES MULTIPLATAFORMA
# ═══════════════════════════════════════════════════════════════════════════════

if platform.system() == "Darwin":  # macOS
    FONT_FAMILY = "SF Pro Display"
    FONT_MONO = "SF Mono"
elif platform.system() == "Windows":
    FONT_FAMILY = "Segoe UI"
    FONT_MONO = "Consolas"
else:  # Linux
    FONT_FAMILY = "Ubuntu"
    FONT_MONO = "Ubuntu Mono"

# ═══════════════════════════════════════════════════════════════════════════════
# COLORES
# ═══════════════════════════════════════════════════════════════════════════════

THEME = {
    # Fondos
    "bg_dark": "#0a0a0f",           # Fondo principal (casi negro)
    "bg_medium": "#12121a",          # Fondo secundario
    "bg_light": "#1a1a2e",           # Cards y panels
    "bg_input": "#16213e",           # Inputs y áreas de texto
    
    # Acentos
    "accent_cyan": "#00d4ff",        # Acento principal (cyan neón)
    "accent_purple": "#a855f7",      # Acento secundario (púrpura)
    "accent_pink": "#ec4899",        # Rosa para highlights
    "accent_orange": "#f97316",      # Naranja para warnings
    "accent_green": "#22c55e",       # Verde para success
    "accent_red": "#ef4444",         # Rojo para errores
    "accent_yellow": "#eab308",      # Amarillo para alertas
    
    # Textos
    "text_primary": "#f8fafc",       # Texto principal (blanco)
    "text_secondary": "#94a3b8",     # Texto secundario (gris claro)
    "text_muted": "#64748b",         # Texto apagado
    
    # Bordes
    "border": "#2d3748",             # Bordes normales
    "border_focus": "#00d4ff",       # Bordes en focus
}

# ═══════════════════════════════════════════════════════════════════════════════
# FUENTES
# ═══════════════════════════════════════════════════════════════════════════════

FONTS = {
    "title": (FONT_FAMILY, 24, "bold"),
    "subtitle": (FONT_FAMILY, 16, "bold"),
    "heading": (FONT_FAMILY, 12, "bold"),
    "body": (FONT_FAMILY, 10),
    "small": (FONT_FAMILY, 9),
    "tiny": (FONT_FAMILY, 8),
    "mono": (FONT_MONO, 10),
    "mono_small": (FONT_MONO, 9),
}

# ═══════════════════════════════════════════════════════════════════════════════
# ESTILOS TTK
# ═══════════════════════════════════════════════════════════════════════════════

def aplicar_tema(root):
    """Aplica el tema oscuro a toda la aplicación."""
    import tkinter as tk
    from tkinter import ttk
    
    root.configure(bg=THEME["bg_dark"])
    
    style = ttk.Style()
    style.theme_use('clam')
    
    # Frame
    style.configure('TFrame', background=THEME["bg_dark"])
    style.configure('Card.TFrame', background=THEME["bg_light"])
    
    # Label
    style.configure('TLabel', 
                    background=THEME["bg_dark"], 
                    foreground=THEME["text_primary"],
                    font=FONTS["body"])
    style.configure('Title.TLabel', font=FONTS["title"], foreground=THEME["accent_cyan"])
    style.configure('Subtitle.TLabel', font=FONTS["subtitle"], foreground=THEME["accent_purple"])
    style.configure('Heading.TLabel', font=FONTS["heading"])
    style.configure('Muted.TLabel', foreground=THEME["text_muted"])
    
    # Button
    style.configure('TButton',
                    background=THEME["bg_light"],
                    foreground=THEME["text_primary"],
                    font=FONTS["body"],
                    padding=(10, 5))
    style.map('TButton',
              background=[('active', THEME["accent_cyan"]), ('pressed', THEME["accent_purple"])],
              foreground=[('active', THEME["bg_dark"])])
    
    # Accent Button
    style.configure('Accent.TButton',
                    background=THEME["accent_cyan"],
                    foreground=THEME["bg_dark"],
                    font=FONTS["heading"])
    style.map('Accent.TButton',
              background=[('active', THEME["accent_purple"])])
    
    # Entry
    style.configure('TEntry',
                    fieldbackground=THEME["bg_input"],
                    foreground=THEME["text_primary"],
                    insertcolor=THEME["text_primary"])
    
    # Combobox
    style.configure('TCombobox',
                    fieldbackground=THEME["bg_input"],
                    background=THEME["bg_light"],
                    foreground=THEME["text_primary"],
                    arrowcolor=THEME["accent_cyan"])
    style.map('TCombobox',
              fieldbackground=[('readonly', THEME["bg_input"])],
              selectbackground=[('readonly', THEME["accent_cyan"])])
    
    # Checkbutton
    style.configure('TCheckbutton',
                    background=THEME["bg_dark"],
                    foreground=THEME["text_primary"],
                    font=FONTS["body"])
    style.map('TCheckbutton',
              background=[('active', THEME["bg_dark"])])
    
    # Radiobutton
    style.configure('TRadiobutton',
                    background=THEME["bg_dark"],
                    foreground=THEME["text_primary"],
                    font=FONTS["body"])
    
    # Notebook
    style.configure('TNotebook', background=THEME["bg_dark"])
    style.configure('TNotebook.Tab',
                    background=THEME["bg_light"],
                    foreground=THEME["text_secondary"],
                    padding=[15, 8],
                    font=FONTS["body"])
    style.map('TNotebook.Tab',
              background=[('selected', THEME["accent_purple"])],
              foreground=[('selected', THEME["text_primary"])])
    
    # Progressbar
    style.configure('TProgressbar',
                    troughcolor=THEME["bg_input"],
                    background=THEME["accent_cyan"],
                    thickness=20)
    
    # Scrollbar
    style.configure('TScrollbar',
                    background=THEME["bg_light"],
                    troughcolor=THEME["bg_dark"],
                    arrowcolor=THEME["accent_cyan"])
    
    # LabelFrame
    style.configure('TLabelframe',
                    background=THEME["bg_dark"],
                    foreground=THEME["accent_cyan"])
    style.configure('TLabelframe.Label',
                    background=THEME["bg_dark"],
                    foreground=THEME["accent_cyan"],
                    font=FONTS["heading"])
    
    # Spinbox
    style.configure('TSpinbox',
                    fieldbackground=THEME["bg_input"],
                    background=THEME["bg_light"],
                    foreground=THEME["text_primary"],
                    arrowcolor=THEME["accent_cyan"])
    
    # Treeview
    style.configure('Treeview',
                    background=THEME["bg_input"],
                    foreground=THEME["text_primary"],
                    fieldbackground=THEME["bg_input"],
                    font=FONTS["body"])
    style.configure('Treeview.Heading',
                    background=THEME["bg_light"],
                    foreground=THEME["accent_cyan"],
                    font=FONTS["heading"])
    style.map('Treeview',
              background=[('selected', THEME["accent_purple"])],
              foreground=[('selected', THEME["text_primary"])])


def crear_boton_neon(parent, text, command, color="cyan", **kwargs):
    """Crea un botón con estilo neón."""
    import tkinter as tk
    
    colores = {
        "cyan": THEME["accent_cyan"],
        "purple": THEME["accent_purple"],
        "pink": THEME["accent_pink"],
        "green": THEME["accent_green"],
        "orange": THEME["accent_orange"],
        "red": THEME["accent_red"],
    }
    
    bg_color = colores.get(color, THEME["accent_cyan"])
    
    btn = tk.Button(parent, 
                    text=text, 
                    command=command,
                    bg=bg_color,
                    fg=THEME["bg_dark"],
                    font=FONTS["heading"],
                    bd=0,
                    padx=kwargs.get("padx", 15),
                    pady=kwargs.get("pady", 8),
                    cursor="hand2",
                    activebackground=THEME["accent_purple"],
                    activeforeground=THEME["text_primary"])
    
    def on_enter(e):
        btn.config(bg=THEME["accent_purple"])
    
    def on_leave(e):
        btn.config(bg=bg_color)
    
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    
    return btn


def crear_entrada_estilizada(parent, textvariable=None, width=30, show=None, **kwargs):
    """Crea un Entry con estilo del tema."""
    import tkinter as tk
    
    entry = tk.Entry(parent,
                     textvariable=textvariable,
                     width=width,
                     show=show,
                     bg=THEME["bg_input"],
                     fg=THEME["text_primary"],
                     insertbackground=THEME["accent_cyan"],
                     font=FONTS["body"],
                     bd=1,
                     relief="flat",
                     highlightthickness=1,
                     highlightcolor=THEME["accent_cyan"],
                     highlightbackground=THEME["border"])
    
    return entry


def crear_texto_estilizado(parent, height=10, width=50, **kwargs):
    """Crea un Text/ScrolledText con estilo del tema."""
    from tkinter import scrolledtext
    
    text = scrolledtext.ScrolledText(parent,
                                      height=height,
                                      width=width,
                                      bg=THEME["bg_input"],
                                      fg=THEME["text_primary"],
                                      insertbackground=THEME["accent_cyan"],
                                      font=FONTS["mono"],
                                      bd=0,
                                      relief="flat",
                                      wrap="word")
    
    return text


def crear_label_frame(parent, text, **kwargs):
    """Crea un LabelFrame estilizado."""
    import tkinter as tk
    
    frame = tk.LabelFrame(parent,
                          text=f" {text} ",
                          bg=THEME["bg_dark"],
                          fg=THEME["accent_cyan"],
                          font=FONTS["heading"],
                          bd=1,
                          relief="groove",
                          padx=10,
                          pady=10)
    
    return frame
