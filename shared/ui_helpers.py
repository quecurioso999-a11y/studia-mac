"""
STUD.I.A - Helpers de UI centralizados
Componentes reutilizables para la interfaz gráfica.
"""

import tkinter as tk
from tkinter import ttk
try:
    import customtkinter as ctk
    HAS_CTK = True
except ImportError:
    HAS_CTK = False

# Colores estándar de STUD.I.A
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
    "hero": ("Segoe UI", 36, "bold"),
    "title": ("Segoe UI", 24, "bold"),
    "subtitle": ("Segoe UI", 18, "bold"),
    "heading": ("Segoe UI", 15, "bold"),
    "body": ("Segoe UI", 14),
    "body_bold": ("Segoe UI", 14, "bold"),
    "small": ("Segoe UI", 12),
    "tiny": ("Segoe UI", 11),
}


def crear_seccion(parent, numero: str, titulo: str, descripcion: str, color: str = None, use_ctk: bool = True):
    """
    Crea una sección con número, título y descripción.

    Args:
        parent: Widget padre
        numero: Número o emoji de la sección (ej: "1", "🎯")
        titulo: Título de la sección
        descripcion: Descripción breve
        color: Color del badge (opcional)
        use_ctk: Usar CustomTkinter si está disponible

    Returns:
        Frame contenedor de la sección
    """
    if use_ctk and HAS_CTK:
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=(0, 15))

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x")

        # Badge con número
        badge_color = color or COLORS["primary"]
        badge = ctk.CTkFrame(header, fg_color=badge_color, width=32, height=32, corner_radius=8)
        badge.pack(side="left")
        badge.pack_propagate(False)
        ctk.CTkLabel(badge, text=numero, font=FONTS["body_bold"], text_color=COLORS["text"]).place(relx=0.5, rely=0.5, anchor="center")

        # Título y descripción
        text_frame = ctk.CTkFrame(header, fg_color="transparent")
        text_frame.pack(side="left", padx=12, fill="x", expand=True)

        ctk.CTkLabel(text_frame, text=titulo, font=FONTS["heading"], text_color=COLORS["text"]).pack(anchor="w")
        if descripcion:
            ctk.CTkLabel(text_frame, text=descripcion, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")

        return frame
    else:
        # Fallback a tkinter estándar
        frame = tk.Frame(parent, bg=COLORS["bg_dark"])
        frame.pack(fill="x", pady=(0, 15))

        header = tk.Frame(frame, bg=COLORS["bg_dark"])
        header.pack(fill="x")

        tk.Label(header, text=f" {numero} ", font=FONTS["body_bold"], bg=color or COLORS["primary"], fg=COLORS["text"]).pack(side="left")

        text_frame = tk.Frame(header, bg=COLORS["bg_dark"])
        text_frame.pack(side="left", padx=12, fill="x", expand=True)

        tk.Label(text_frame, text=titulo, font=FONTS["heading"], bg=COLORS["bg_dark"], fg=COLORS["text"]).pack(anchor="w")
        if descripcion:
            tk.Label(text_frame, text=descripcion, font=FONTS["small"], bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(anchor="w")

        return frame


def crear_boton_accion(parent, texto: str, comando, color: str = None, ancho: int = None, use_ctk: bool = True):
    """
    Crea un botón de acción estilizado.

    Args:
        parent: Widget padre
        texto: Texto del botón
        comando: Función a ejecutar al hacer clic
        color: Color de fondo (opcional)
        ancho: Ancho del botón (opcional)
        use_ctk: Usar CustomTkinter si está disponible

    Returns:
        El botón creado
    """
    btn_color = color or COLORS["primary"]

    if use_ctk and HAS_CTK:
        btn = ctk.CTkButton(
            parent,
            text=texto,
            command=comando,
            fg_color=btn_color,
            hover_color=COLORS["primary_hover"],
            font=FONTS["body_bold"],
            height=40,
            corner_radius=10
        )
        if ancho:
            btn.configure(width=ancho)
        return btn
    else:
        btn = tk.Button(
            parent,
            text=texto,
            command=comando,
            bg=btn_color,
            fg=COLORS["text"],
            font=FONTS["body_bold"],
            relief="flat",
            cursor="hand2"
        )
        if ancho:
            btn.configure(width=ancho)
        return btn


def crear_tip(parent, texto: str, color: str = None, use_ctk: bool = True):
    """
    Crea un tip/nota informativa.

    Args:
        parent: Widget padre
        texto: Texto del tip
        color: Color de fondo (opcional)
        use_ctk: Usar CustomTkinter si está disponible

    Returns:
        Frame contenedor del tip
    """
    tip_color = color or COLORS["bg_card"]

    if use_ctk and HAS_CTK:
        frame = ctk.CTkFrame(parent, fg_color=tip_color, corner_radius=8)
        frame.pack(fill="x", pady=5)

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=12, pady=8)

        ctk.CTkLabel(inner, text=f"💡 {texto}", font=FONTS["small"], text_color=COLORS["text_muted"], wraplength=500, justify="left").pack(anchor="w")

        return frame
    else:
        frame = tk.Frame(parent, bg=tip_color)
        frame.pack(fill="x", pady=5)

        tk.Label(frame, text=f"💡 {texto}", font=FONTS["small"], bg=tip_color, fg=COLORS["text_muted"], wraplength=500, justify="left").pack(anchor="w", padx=12, pady=8)

        return frame


def crear_entrada_texto(parent, placeholder: str = "", altura: int = 100, use_ctk: bool = True):
    """
    Crea un área de texto con placeholder.

    Args:
        parent: Widget padre
        placeholder: Texto placeholder
        altura: Altura en píxeles
        use_ctk: Usar CustomTkinter si está disponible

    Returns:
        El widget de texto creado
    """
    if use_ctk and HAS_CTK:
        textbox = ctk.CTkTextbox(
            parent,
            height=altura,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=1,
            text_color=COLORS["text"],
            font=FONTS["body"],
            corner_radius=10
        )
        if placeholder:
            textbox.insert("1.0", placeholder)
            textbox.configure(text_color=COLORS["text_muted"])

            def on_focus_in(e):
                if textbox.get("1.0", "end-1c") == placeholder:
                    textbox.delete("1.0", "end")
                    textbox.configure(text_color=COLORS["text"])

            def on_focus_out(e):
                if not textbox.get("1.0", "end-1c").strip():
                    textbox.insert("1.0", placeholder)
                    textbox.configure(text_color=COLORS["text_muted"])

            textbox.bind("<FocusIn>", on_focus_in)
            textbox.bind("<FocusOut>", on_focus_out)

        return textbox
    else:
        textbox = tk.Text(
            parent,
            height=altura // 20,
            bg=COLORS["bg_input"],
            fg=COLORS["text"],
            font=FONTS["body"],
            relief="flat",
            insertbackground=COLORS["text"]
        )
        if placeholder:
            textbox.insert("1.0", placeholder)
            textbox.configure(fg=COLORS["text_muted"])

        return textbox


def mostrar_error(parent, titulo: str, mensaje: str):
    """Muestra un mensaje de error."""
    from tkinter import messagebox
    messagebox.showerror(titulo, mensaje)


def mostrar_info(parent, titulo: str, mensaje: str):
    """Muestra un mensaje informativo."""
    from tkinter import messagebox
    messagebox.showinfo(titulo, mensaje)


def mostrar_warning(parent, titulo: str, mensaje: str):
    """Muestra una advertencia."""
    from tkinter import messagebox
    messagebox.showwarning(titulo, mensaje)
