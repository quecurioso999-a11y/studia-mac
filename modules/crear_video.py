#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Crear Video Wizard v2.0

Wizard que EMBEBE los modulos reales en cada paso.
No genera nada propio, solo conecta los modulos existentes y guarda en carpeta.

FLUJO:
1. Idea → Radar+Ideas o manual
2. Guion → Modulo Guiones embebido
3. Limpiar → Modulo Limpiador embebido
4. Validar → Modulo Validador embebido
5. Audio → Modulo Audio embebido
6. Prompts → Modulo Prompts embebido
7. Imagenes → Modulo Imagenes embebido
8. Thumbnail → Modulo Thumbnails embebido
9. Resumen → Mostrar archivos generados
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
import json
import os
import sys
import re
import shutil
import subprocess
import platform
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List, Any

# Path setup
sys.path.insert(0, str(Path(__file__).parent.parent))

# Importar config compartida
try:
    from shared.config import config
    from shared.data import shared_data
except ImportError:
    class MinimalConfig:
        def get_api_key(self, key): return ""
    config = MinimalConfig()

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACION VISUAL
# ═══════════════════════════════════════════════════════════════════════════════

VERSION = "2.0"

COLORS = {
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f12",
    "bg_light": "#18181b",
    "bg_card": "#1e1e23",
    "bg_card_alt": "#252530",
    "bg_input": "#0c0c0f",
    "bg_hover": "#2d2d35",
    "primary": "#22c55e",
    "primary_hover": "#4ade80",
    "primary_dim": "#166534",
    "success": "#22c55e",
    "warning": "#f59e0b",
    "error": "#ef4444",
    "info": "#06b6d4",
    "purple": "#8b5cf6",
    "pink": "#ec4899",
    "orange": "#f97316",
    "cyan": "#22d3ee",
    "text": "#ffffff",
    "text_secondary": "#e4e4e7",
    "text_muted": "#a1a1aa",
    "text_dim": "#71717a",
    "border": "#27272a",
}

FONTS = {
    "title": ("Segoe UI", 24, "bold"),
    "subtitle": ("Segoe UI", 18, "bold"),
    "heading": ("Segoe UI", 15, "bold"),
    "body": ("Segoe UI", 14),
    "body_bold": ("Segoe UI", 14, "bold"),
    "small": ("Segoe UI", 12),
    "tiny": ("Segoe UI", 11),
}

# Carpeta base para proyectos
PROYECTOS_BASE = Path(__file__).parent.parent / "proyectos"

# Definicion de pasos
PASOS = [
    {"num": 1, "nombre": "Idea", "icono": "💡", "color": COLORS["cyan"], "modulo": "radar_tendencias"},
    {"num": 2, "nombre": "Guion", "icono": "📝", "color": COLORS["purple"], "modulo": "guiones"},
    {"num": 3, "nombre": "Limpiar", "icono": "🧹", "color": COLORS["pink"], "modulo": "limpiador_guiones"},
    {"num": 4, "nombre": "Validar", "icono": "✅", "color": COLORS["success"], "modulo": "validador_viral"},
    {"num": 5, "nombre": "Audio", "icono": "🔊", "color": COLORS["info"], "modulo": "audio"},
    {"num": 6, "nombre": "Prompts", "icono": "🎬", "color": COLORS["orange"], "modulo": "prompts"},
    {"num": 7, "nombre": "Imagenes", "icono": "🖼", "color": COLORS["pink"], "modulo": "imagenes"},
    {"num": 8, "nombre": "Thumbnail", "icono": "🎨", "color": COLORS["purple"], "modulo": "thumbnails"},
    {"num": 9, "nombre": "Listo", "icono": "🎉", "color": COLORS["success"], "modulo": None},
]


class CrearVideoGUI:
    """Wizard que embebe los modulos reales de STUD.I.A"""

    def __init__(self, master, embedded=False, parent_frame=None):
        self.root = master
        self.embedded = embedded
        self.proyecto_actual = None
        self.paso_actual = 0
        self.modulo_embebido = None

        # Frame principal
        if embedded and parent_frame:
            self.main_frame = ctk.CTkFrame(parent_frame, fg_color=COLORS["bg_dark"])
            self.main_frame.pack(fill="both", expand=True)
        else:
            self.main_frame = ctk.CTkToplevel(master)
            self.main_frame.title(f"Crear Video - STUD.I.A v{VERSION}")
            self.main_frame.geometry("1400x900")
            self.main_frame.configure(fg_color=COLORS["bg_dark"])

        PROYECTOS_BASE.mkdir(parents=True, exist_ok=True)
        self.mostrar_lista_proyectos()

    # ═══════════════════════════════════════════════════════════════════════════
    # LISTA DE PROYECTOS
    # ═══════════════════════════════════════════════════════════════════════════

    def _limpiar_main(self):
        """Limpia el frame principal"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        self.modulo_embebido = None

    def mostrar_lista_proyectos(self):
        """Pantalla inicial con lista de proyectos"""
        self.paso_actual = 0
        self._limpiar_main()

        # Scroll frame
        scroll = ctk.CTkScrollableFrame(self.main_frame, fg_color=COLORS["bg_dark"])
        scroll.pack(fill="both", expand=True, padx=40, pady=30)

        # Header
        header = ctk.CTkFrame(scroll, fg_color="transparent")
        header.pack(fill="x", pady=(0, 25))

        ctk.CTkLabel(header, text="🎬 Crear Video", font=FONTS["title"], text_color=COLORS["text"]).pack(side="left")

        ctk.CTkButton(
            header, text="+ Nuevo Video", font=FONTS["body_bold"],
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            height=45, width=160, corner_radius=10,
            command=self._dialogo_nuevo_proyecto
        ).pack(side="right")

        # Cargar proyectos
        proyectos = self._cargar_proyectos()
        en_progreso = [p for p in proyectos if p.get("estado") != "listo"]
        completados = [p for p in proyectos if p.get("estado") == "listo"]

        if en_progreso:
            self._seccion_proyectos(scroll, "📂 En Progreso", en_progreso, COLORS["warning"])
        if completados:
            self._seccion_proyectos(scroll, "✅ Completados", completados, COLORS["success"])

        if not proyectos:
            empty = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=16)
            empty.pack(fill="x", pady=30)
            ctk.CTkLabel(empty, text="🎬", font=("Segoe UI", 48), text_color=COLORS["text_muted"]).pack(pady=(40, 10))
            ctk.CTkLabel(empty, text="No hay proyectos. Crea uno nuevo.", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(pady=(0, 40))

    def _seccion_proyectos(self, parent, titulo, proyectos, color):
        """Seccion de proyectos"""
        sep = ctk.CTkFrame(parent, fg_color="transparent")
        sep.pack(fill="x", pady=(15, 8))
        ctk.CTkLabel(sep, text=titulo, font=FONTS["heading"], text_color=color).pack(side="left")

        for p in proyectos:
            self._card_proyecto(parent, p)

    def _card_proyecto(self, parent, proyecto):
        """Card de un proyecto"""
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=10)
        card.pack(fill="x", pady=4)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=12)

        # Info
        info = ctk.CTkFrame(inner, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(info, text=proyecto.get("titulo", "Sin titulo"), font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w")

        paso = proyecto.get("paso_actual", 1)
        estado = proyecto.get("estado", "en_progreso")
        estado_txt = "✅ Completado" if estado == "listo" else f"Paso {paso}/9"
        ctk.CTkLabel(info, text=estado_txt, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")

        # Botones
        btns = ctk.CTkFrame(inner, fg_color="transparent")
        btns.pack(side="right")

        btn_txt = "Ver" if estado == "listo" else "Continuar"
        btn_color = COLORS["info"] if estado == "listo" else COLORS["primary"]

        ctk.CTkButton(btns, text=btn_txt, font=FONTS["small"], fg_color=btn_color, height=32, width=90, corner_radius=8,
                      command=lambda p=proyecto: self._abrir_proyecto(p)).pack(side="left", padx=3)
        ctk.CTkButton(btns, text="✏", font=FONTS["small"], fg_color=COLORS["bg_hover"], hover_color=COLORS["warning"],
                      height=32, width=35, corner_radius=8, command=lambda p=proyecto: self._renombrar_proyecto(p)).pack(side="left", padx=3)
        ctk.CTkButton(btns, text="🗑", font=FONTS["small"], fg_color=COLORS["bg_hover"], hover_color=COLORS["error"],
                      height=32, width=35, corner_radius=8, command=lambda p=proyecto: self._eliminar_proyecto(p)).pack(side="left", padx=3)

    def _dialogo_nuevo_proyecto(self):
        """Dialogo para crear proyecto"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Nuevo Video")
        dialog.geometry("450x220")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.focus()

        frame = ctk.CTkFrame(dialog, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=25, pady=25)

        ctk.CTkLabel(frame, text="🎬 Nuevo Video", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 15))
        ctk.CTkLabel(frame, text="Titulo (puedes cambiarlo despues):", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(0, 5))

        entry = ctk.CTkEntry(frame, font=FONTS["body"], fg_color=COLORS["bg_input"], height=42, placeholder_text="Ej: Por que Naruto nunca...")
        entry.pack(fill="x", pady=(0, 20))
        entry.focus()

        btns = ctk.CTkFrame(frame, fg_color="transparent")
        btns.pack(fill="x")

        ctk.CTkButton(btns, text="Cancelar", fg_color=COLORS["bg_hover"], text_color=COLORS["text_secondary"],
                      height=40, width=100, command=dialog.destroy).pack(side="left")

        def crear():
            titulo = entry.get().strip()
            if not titulo:
                return
            dialog.destroy()
            self._crear_proyecto(titulo)

        ctk.CTkButton(btns, text="Crear", fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                      height=40, width=100, command=crear).pack(side="right")
        entry.bind("<Return>", lambda e: crear())

    def _crear_proyecto(self, titulo):
        """Crea un nuevo proyecto"""
        nombre = self._sanitizar(titulo)
        carpeta = PROYECTOS_BASE / nombre
        n = 1
        while carpeta.exists():
            carpeta = PROYECTOS_BASE / f"{nombre}_{n}"
            n += 1
        carpeta.mkdir(parents=True, exist_ok=True)

        proyecto = {
            "titulo": titulo,
            "carpeta": str(carpeta),
            "creado": datetime.now().isoformat(),
            "estado": "en_progreso",
            "paso_actual": 1,
            "pasos_completados": [],
        }
        self._guardar_proyecto(carpeta, proyecto)
        self.proyecto_actual = proyecto
        self._mostrar_paso(1)

    def _abrir_proyecto(self, proyecto):
        """Abre un proyecto"""
        self.proyecto_actual = proyecto
        paso = 9 if proyecto.get("estado") == "listo" else proyecto.get("paso_actual", 1)
        self._mostrar_paso(paso)

    def _renombrar_proyecto(self, proyecto):
        """Renombra un proyecto"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Renombrar")
        dialog.geometry("400x180")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        frame = ctk.CTkFrame(dialog, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Nuevo titulo:", font=FONTS["body"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 5))

        entry = ctk.CTkEntry(frame, font=FONTS["body"], fg_color=COLORS["bg_input"], height=40)
        entry.pack(fill="x", pady=(0, 15))
        entry.insert(0, proyecto.get("titulo", ""))
        entry.select_range(0, "end")
        entry.focus()

        def renombrar():
            nuevo = entry.get().strip()
            if not nuevo:
                return
            try:
                carpeta_actual = Path(proyecto.get("carpeta", ""))
                nuevo_nombre = self._sanitizar(nuevo)
                nueva_carpeta = PROYECTOS_BASE / nuevo_nombre
                n = 1
                while nueva_carpeta.exists() and nueva_carpeta != carpeta_actual:
                    nueva_carpeta = PROYECTOS_BASE / f"{nuevo_nombre}_{n}"
                    n += 1
                if carpeta_actual.exists() and nueva_carpeta != carpeta_actual:
                    shutil.move(str(carpeta_actual), str(nueva_carpeta))
                proyecto["titulo"] = nuevo
                proyecto["carpeta"] = str(nueva_carpeta)
                self._guardar_proyecto(nueva_carpeta, proyecto)
                dialog.destroy()
                self.mostrar_lista_proyectos()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ctk.CTkButton(frame, text="Renombrar", fg_color=COLORS["warning"], height=38, command=renombrar).pack(side="right")
        entry.bind("<Return>", lambda e: renombrar())

    def _eliminar_proyecto(self, proyecto):
        """Elimina un proyecto"""
        if messagebox.askyesno("Confirmar", f"¿Eliminar '{proyecto.get('titulo')}'?"):
            try:
                carpeta = Path(proyecto.get("carpeta", ""))
                if carpeta.exists():
                    shutil.rmtree(carpeta)
                self.mostrar_lista_proyectos()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _cargar_proyectos(self):
        """Carga todos los proyectos"""
        proyectos = []
        if PROYECTOS_BASE.exists():
            for c in PROYECTOS_BASE.iterdir():
                if c.is_dir():
                    pj = c / "proyecto.json"
                    if pj.exists():
                        try:
                            data = json.loads(pj.read_text(encoding='utf-8'))
                            data["carpeta"] = str(c)
                            proyectos.append(data)
                        except:
                            pass
        return sorted(proyectos, key=lambda x: x.get("creado", ""), reverse=True)

    def _guardar_proyecto(self, carpeta, proyecto):
        """Guarda proyecto.json"""
        (Path(carpeta) / "proyecto.json").write_text(json.dumps(proyecto, indent=2, ensure_ascii=False), encoding='utf-8')

    def _sanitizar(self, nombre):
        """Sanitiza nombre para carpeta"""
        for c in '<>:"/\\|?*':
            nombre = nombre.replace(c, '')
        return re.sub(r'\s+', ' ', nombre).strip()[:80]

    # ═══════════════════════════════════════════════════════════════════════════
    # WIZARD - PASOS CON MODULOS EMBEBIDOS
    # ═══════════════════════════════════════════════════════════════════════════

    def _mostrar_paso(self, paso):
        """Muestra un paso del wizard con el modulo embebido"""
        self.paso_actual = paso
        self._limpiar_main()

        # === HEADER CON PROGRESO ===
        header = ctk.CTkFrame(self.main_frame, fg_color=COLORS["bg_medium"], height=100)
        header.pack(fill="x")
        header.pack_propagate(False)

        header_inner = ctk.CTkFrame(header, fg_color="transparent")
        header_inner.pack(fill="both", expand=True, padx=20, pady=10)

        # Fila superior: boton volver + titulo proyecto
        top = ctk.CTkFrame(header_inner, fg_color="transparent")
        top.pack(fill="x")

        ctk.CTkButton(top, text="← Proyectos", font=FONTS["small"], fg_color="transparent",
                      hover_color=COLORS["bg_hover"], text_color=COLORS["text_muted"],
                      height=28, width=90, command=self.mostrar_lista_proyectos).pack(side="left")

        titulo = self.proyecto_actual.get("titulo", "") if self.proyecto_actual else ""
        ctk.CTkLabel(top, text=f"🎬 {titulo}", font=FONTS["subtitle"], text_color=COLORS["text"]).pack(side="left", padx=15)

        # Barra de progreso con pasos
        progress = ctk.CTkFrame(header_inner, fg_color="transparent")
        progress.pack(fill="x", pady=(8, 0))

        completados = self.proyecto_actual.get("pasos_completados", []) if self.proyecto_actual else []

        for i, p in enumerate(PASOS):
            pnum = p["num"]
            if pnum in completados or pnum < paso:
                estado = "done"
            elif pnum == paso:
                estado = "current"
            else:
                estado = "pending"

            color = COLORS["success"] if estado == "done" else (p["color"] if estado == "current" else COLORS["bg_hover"])
            txt_color = COLORS["text"] if estado != "pending" else COLORS["text_dim"]

            pf = ctk.CTkFrame(progress, fg_color="transparent")
            pf.pack(side="left", expand=True)

            circ = ctk.CTkFrame(pf, fg_color=color, width=28, height=28, corner_radius=14)
            circ.pack()
            circ.pack_propagate(False)
            icon = "✓" if estado == "done" else p["icono"]
            ctk.CTkLabel(circ, text=icon, font=("Segoe UI", 11), text_color=txt_color).place(relx=0.5, rely=0.5, anchor="center")
            ctk.CTkLabel(pf, text=p["nombre"], font=FONTS["tiny"], text_color=txt_color).pack(pady=(3, 0))

        # === NAVEGACION INFERIOR (se empaqueta antes del contenido con side="bottom") ===
        nav = ctk.CTkFrame(self.main_frame, fg_color=COLORS["bg_medium"], height=60)
        nav.pack(fill="x", side="bottom")
        nav.pack_propagate(False)

        nav_inner = ctk.CTkFrame(nav, fg_color="transparent")
        nav_inner.pack(fill="both", expand=True, padx=20, pady=10)

        # Carpeta del proyecto
        if self.proyecto_actual:
            carpeta_nav = Path(self.proyecto_actual.get("carpeta", ""))
            ctk.CTkLabel(nav_inner, text=f"📁 {carpeta_nav.name}", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(side="left")

            ctk.CTkButton(nav_inner, text="Abrir carpeta", font=FONTS["tiny"], fg_color="transparent",
                          text_color=COLORS["text_muted"], hover_color=COLORS["bg_hover"], height=25, width=80,
                          command=lambda c=carpeta_nav: self._abrir_carpeta(c)).pack(side="left", padx=10)

        # Botones navegacion
        if paso > 1:
            ctk.CTkButton(nav_inner, text="← Anterior", font=FONTS["body"], fg_color=COLORS["bg_hover"],
                          text_color=COLORS["text_secondary"], height=40, width=110, corner_radius=8,
                          command=lambda p=paso: self._ir_paso(p - 1)).pack(side="left", padx=(20, 0))

        if paso < 9:
            ctk.CTkButton(nav_inner, text="Siguiente →", font=FONTS["body_bold"], fg_color=COLORS["primary"],
                          hover_color=COLORS["primary_hover"], height=40, width=130, corner_radius=8,
                          command=lambda p=paso: self._ir_paso(p + 1)).pack(side="right")
        else:
            ctk.CTkButton(nav_inner, text="✅ Marcar Listo", font=FONTS["body_bold"], fg_color=COLORS["success"],
                          height=40, width=140, corner_radius=8, command=self._marcar_listo).pack(side="right")

        # === CONTENIDO: MODULO EMBEBIDO + PANEL ESTADO ===
        # Frame contenedor que ocupa todo el espacio disponible
        content = ctk.CTkFrame(self.main_frame, fg_color=COLORS["bg_dark"])
        content.pack(fill="both", expand=True, padx=0, pady=0)

        # Usar grid para mejor control del espacio (módulo + panel lateral)
        content.grid_columnconfigure(0, weight=1)  # Módulo principal
        content.grid_columnconfigure(1, weight=0)  # Panel estado (ancho fijo)

        # Panel de estado del proyecto (lado derecho)
        if self.proyecto_actual and paso < 9:
            panel_estado = self._crear_panel_estado(content)
            if panel_estado:
                panel_estado.grid(row=0, column=1, rowspan=2, sticky="ns", padx=(5, 10), pady=10)

        # Mostrar banner con datos del paso anterior (si aplica)
        datos_previos = self._obtener_datos_paso_anterior(paso)
        if datos_previos:
            content.grid_rowconfigure(0, weight=0)  # Banner fijo
            content.grid_rowconfigure(1, weight=1)  # Modulo expandible

            # Banner con datos previos
            banner = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=0, height=80)
            banner.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
            banner.grid_propagate(False)

            banner_inner = ctk.CTkFrame(banner, fg_color="transparent")
            banner_inner.pack(fill="both", expand=True, padx=15, pady=10)

            # Texto del dato
            ctk.CTkLabel(
                banner_inner, text=datos_previos["label"], font=FONTS["small"],
                text_color=COLORS["text_muted"]
            ).pack(side="left")

            # Preview del contenido (truncado)
            preview = datos_previos["contenido"][:100] + "..." if len(datos_previos["contenido"]) > 100 else datos_previos["contenido"]
            preview = preview.replace("\n", " ")

            ctk.CTkLabel(
                banner_inner, text=preview, font=FONTS["small"],
                text_color=COLORS["text_secondary"], wraplength=600
            ).pack(side="left", padx=15, fill="x", expand=True)

            # Boton copiar
            def copiar_contenido():
                self.root.clipboard_clear()
                self.root.clipboard_append(datos_previos["contenido"])
                messagebox.showinfo("Copiado", "Contenido copiado al portapapeles")

            ctk.CTkButton(
                banner_inner, text="📋 Copiar", font=FONTS["tiny"],
                fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                height=30, width=80, corner_radius=6, command=copiar_contenido
            ).pack(side="right")

            # Frame del modulo
            self.modulo_frame = tk.Frame(content, bg=COLORS["bg_dark"])
            self.modulo_frame.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        else:
            content.grid_rowconfigure(0, weight=1)

            # Frame del modulo (sin banner)
            self.modulo_frame = tk.Frame(content, bg=COLORS["bg_dark"])
            self.modulo_frame.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)

        # Cargar el modulo del paso
        self._cargar_modulo_paso(paso)

    def _obtener_datos_paso_anterior(self, paso):
        """Obtiene los datos relevantes del paso anterior para mostrar en banner"""
        if not self.proyecto_actual:
            return None

        carpeta = Path(self.proyecto_actual.get("carpeta", ""))

        try:
            if paso == 2:  # Guiones necesita la idea
                idea_file = carpeta / "idea.txt"
                if idea_file.exists():
                    return {"label": "💡 Idea:", "contenido": idea_file.read_text(encoding='utf-8')}

            elif paso == 3:  # Limpiador necesita guion
                guion_file = carpeta / "guion_raw.txt"
                if guion_file.exists():
                    return {"label": "📝 Guion a limpiar:", "contenido": guion_file.read_text(encoding='utf-8')}

            elif paso == 4:  # Validador necesita guion limpio
                guion_limpio = carpeta / "guion_limpio.txt"
                guion_raw = carpeta / "guion_raw.txt"
                if guion_limpio.exists():
                    return {"label": "🧹 Guion limpio:", "contenido": guion_limpio.read_text(encoding='utf-8')}
                elif guion_raw.exists():
                    return {"label": "📝 Guion:", "contenido": guion_raw.read_text(encoding='utf-8')}

            elif paso == 5:  # Audio necesita guion
                guion_limpio = carpeta / "guion_limpio.txt"
                guion_raw = carpeta / "guion_raw.txt"
                if guion_limpio.exists():
                    return {"label": "🧹 Guion a narrar:", "contenido": guion_limpio.read_text(encoding='utf-8')}
                elif guion_raw.exists():
                    return {"label": "📝 Guion a narrar:", "contenido": guion_raw.read_text(encoding='utf-8')}

            elif paso == 6:  # Prompts necesita guion
                guion_limpio = carpeta / "guion_limpio.txt"
                guion_raw = carpeta / "guion_raw.txt"
                if guion_limpio.exists():
                    return {"label": "🧹 Guion para prompts:", "contenido": guion_limpio.read_text(encoding='utf-8')}
                elif guion_raw.exists():
                    return {"label": "📝 Guion para prompts:", "contenido": guion_raw.read_text(encoding='utf-8')}

            elif paso == 7:  # Imagenes necesita prompts
                prompts_file = carpeta / "prompts_imagenes.txt"
                if prompts_file.exists():
                    return {"label": "🎬 Prompts:", "contenido": prompts_file.read_text(encoding='utf-8')}

        except Exception as e:
            print(f"[CrearVideo] Error leyendo datos previos: {e}")

        return None

    def _cargar_modulo_paso(self, paso):
        """Carga el modulo correspondiente al paso, pre-cargando datos del paso anterior"""
        info_paso = PASOS[paso - 1]
        modulo_nombre = info_paso.get("modulo")

        # Pre-cargar datos en shared_data segun el paso
        self._precargar_datos_paso(paso)

        if paso == 1:
            # Paso 1: Opcion de idea manual o abrir Radar
            self._paso_1_flexible()
        elif paso == 9:
            # Paso 9: Resumen
            self._paso_9_resumen()
        elif modulo_nombre:
            # Pasos 2-8: Embeber modulo real
            self._embeber_modulo(modulo_nombre)

    def _precargar_datos_paso(self, paso):
        """Pre-carga datos del proyecto en shared_data para que los modulos los lean"""
        if not self.proyecto_actual:
            return

        carpeta = Path(self.proyecto_actual.get("carpeta", ""))

        try:
            # Importar shared_data
            from shared.data import shared_data

            if paso == 2:  # Guiones - necesita la idea
                idea_file = carpeta / "idea.txt"
                if idea_file.exists():
                    idea = idea_file.read_text(encoding='utf-8')
                    # Poner idea como guion inicial para que el modulo la vea
                    shared_data.set_current_guion(f"[IDEA/TEMA]: {idea}")

            elif paso == 3:  # Limpiador - necesita el guion raw
                guion_file = carpeta / "guion_raw.txt"
                if guion_file.exists():
                    guion = guion_file.read_text(encoding='utf-8')
                    shared_data.set_current_guion(guion)

            elif paso == 4:  # Validador - necesita el guion limpio o raw
                guion_limpio = carpeta / "guion_limpio.txt"
                guion_raw = carpeta / "guion_raw.txt"
                if guion_limpio.exists():
                    shared_data.set_current_guion(guion_limpio.read_text(encoding='utf-8'))
                elif guion_raw.exists():
                    shared_data.set_current_guion(guion_raw.read_text(encoding='utf-8'))

            elif paso == 5:  # Audio - necesita el guion limpio
                guion_limpio = carpeta / "guion_limpio.txt"
                guion_raw = carpeta / "guion_raw.txt"
                if guion_limpio.exists():
                    shared_data.set_current_guion(guion_limpio.read_text(encoding='utf-8'))
                elif guion_raw.exists():
                    shared_data.set_current_guion(guion_raw.read_text(encoding='utf-8'))

            elif paso == 6:  # Prompts - necesita el guion
                guion_limpio = carpeta / "guion_limpio.txt"
                guion_raw = carpeta / "guion_raw.txt"
                if guion_limpio.exists():
                    shared_data.set_current_guion(guion_limpio.read_text(encoding='utf-8'))
                elif guion_raw.exists():
                    shared_data.set_current_guion(guion_raw.read_text(encoding='utf-8'))

            elif paso == 7:  # Imagenes - necesita prompts
                prompts_file = carpeta / "prompts_imagenes.txt"
                if prompts_file.exists():
                    # Intentar parsear como JSON o texto
                    contenido = prompts_file.read_text(encoding='utf-8')
                    try:
                        prompts = json.loads(contenido)
                        shared_data.set_current_prompts(prompts)
                    except:
                        # Es texto plano, crear estructura
                        shared_data.set_current_prompts({"prompts_text": contenido})

                # Establecer carpeta de imagenes
                img_folder = carpeta / "imagenes"
                img_folder.mkdir(exist_ok=True)
                shared_data.set_current_images_folder(str(img_folder))

        except ImportError:
            pass  # shared_data no disponible
        except Exception as e:
            print(f"[CrearVideo] Error precargando datos: {e}")

    def _embeber_modulo(self, nombre_modulo):
        """Embebe un modulo real en el frame"""
        try:
            if nombre_modulo == "guiones":
                from modules.guiones import GuionViralAppV3
                self.modulo_embebido = GuionViralAppV3(self.root, embedded=True, parent_frame=self.modulo_frame)

            elif nombre_modulo == "limpiador_guiones":
                from modules.limpiador_guiones import LimpiadorGuionesGUI
                self.modulo_embebido = LimpiadorGuionesGUI(self.root, embedded=True, parent_frame=self.modulo_frame)

            elif nombre_modulo == "validador_viral":
                from modules.validador_viral import ValidadorViralGUI
                self.modulo_embebido = ValidadorViralGUI(self.root, embedded=True, parent_frame=self.modulo_frame)

            elif nombre_modulo == "audio":
                from modules.audio import AudioGeneratorGUI
                self.modulo_embebido = AudioGeneratorGUI(self.root, embedded=True, parent_frame=self.modulo_frame)

            elif nombre_modulo == "prompts":
                from modules.prompts import STUDIAApp
                self.modulo_embebido = STUDIAApp(self.root, embedded=True, parent_frame=self.modulo_frame)

            elif nombre_modulo == "imagenes":
                from modules.imagenes import GeneradorImagenesGUI
                self.modulo_embebido = GeneradorImagenesGUI(self.root, embedded=True, parent_frame=self.modulo_frame)

            elif nombre_modulo == "thumbnails":
                from modules.thumbnails import ThumbnailOutlierGUI
                self.modulo_embebido = ThumbnailOutlierGUI(self.root, embedded=True, parent_frame=self.modulo_frame)

            elif nombre_modulo == "radar_tendencias":
                from modules.radar_tendencias import RadarTendenciasGUI
                self.modulo_embebido = RadarTendenciasGUI(self.root, embedded=True, parent_frame=self.modulo_frame)

        except ImportError as e:
            self._mostrar_error_modulo(nombre_modulo, str(e))
        except Exception as e:
            self._mostrar_error_modulo(nombre_modulo, str(e))

    def _mostrar_error_modulo(self, nombre, error):
        """Muestra error si no se puede cargar un modulo"""
        frame = ctk.CTkFrame(self.modulo_frame, bg_color=COLORS["bg_dark"])
        frame.pack(fill="both", expand=True, padx=40, pady=40)

        ctk.CTkLabel(frame, text=f"❌ Error cargando {nombre}", font=FONTS["subtitle"], text_color=COLORS["error"]).pack(pady=20)
        ctk.CTkLabel(frame, text=str(error), font=FONTS["small"], text_color=COLORS["text_muted"], wraplength=600).pack()

    def _paso_1_flexible(self):
        """Paso 1: Escribir idea manual o usar Radar"""
        # Frame principal que ocupa todo el espacio
        frame = ctk.CTkFrame(self.modulo_frame, fg_color=COLORS["bg_dark"])
        frame.pack(fill="both", expand=True)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        # Contenedor interior
        inner = ctk.CTkFrame(frame, fg_color=COLORS["bg_dark"])
        inner.grid(row=0, column=0, sticky="nsew", padx=20, pady=15)
        inner.grid_rowconfigure(1, weight=1)
        inner.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkFrame(inner, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 15))

        ctk.CTkLabel(header, text="💡 PASO 1: Define tu idea", font=FONTS["subtitle"], text_color=COLORS["cyan"]).pack(anchor="w")
        ctk.CTkLabel(header, text="Escribe tu idea o usa el Radar para buscar tendencias:", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(5, 0))

        # Tabs que ocupan todo el espacio restante
        tabs = ctk.CTkTabview(inner, fg_color=COLORS["bg_card"])
        tabs.grid(row=1, column=0, sticky="nsew")

        # Tab: Idea manual
        tab_idea = tabs.add("💡 Escribir idea")
        tab_idea.grid_rowconfigure(1, weight=1)
        tab_idea.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(tab_idea, text="Describe el tema de tu video:", font=FONTS["body"], text_color=COLORS["text"]).grid(row=0, column=0, sticky="w", pady=(15, 8), padx=15)

        self.idea_text = ctk.CTkTextbox(tab_idea, font=FONTS["body"], fg_color=COLORS["bg_input"])
        self.idea_text.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 10))

        # Cargar idea existente
        if self.proyecto_actual:
            carpeta = Path(self.proyecto_actual.get("carpeta", ""))
            idea_file = carpeta / "idea.txt"
            if idea_file.exists():
                self.idea_text.insert("1.0", idea_file.read_text(encoding='utf-8'))
            else:
                self.idea_text.insert("1.0", self.proyecto_actual.get("titulo", ""))

        btn_frame = ctk.CTkFrame(tab_idea, fg_color="transparent")
        btn_frame.grid(row=2, column=0, sticky="ew", pady=10, padx=15)

        ctk.CTkButton(btn_frame, text="💾 Guardar idea", font=FONTS["body_bold"], fg_color=COLORS["primary"],
                      height=40, width=150, command=self._guardar_idea).pack(side="left")

        # Tab: Radar
        tab_radar = tabs.add("📡 Usar Radar")
        tab_radar.grid_rowconfigure(0, weight=1)
        tab_radar.grid_columnconfigure(0, weight=1)

        radar_frame = tk.Frame(tab_radar, bg=COLORS["bg_card"])
        radar_frame.grid(row=0, column=0, sticky="nsew")

        try:
            from modules.radar_tendencias import RadarTendenciasGUI
            RadarTendenciasGUI(self.root, embedded=True, parent_frame=radar_frame)
        except Exception as e:
            ctk.CTkLabel(tab_radar, text=f"Error cargando Radar: {e}", text_color=COLORS["error"]).grid(row=0, column=0, pady=20)

    def _guardar_idea(self):
        """Guarda la idea en el archivo"""
        if self.proyecto_actual and hasattr(self, 'idea_text'):
            idea = self.idea_text.get("1.0", "end-1c").strip()
            if idea:
                carpeta = Path(self.proyecto_actual.get("carpeta", ""))
                (carpeta / "idea.txt").write_text(idea, encoding='utf-8')
                messagebox.showinfo("Guardado", "Idea guardada correctamente")

    def _paso_9_resumen(self):
        """Paso 9: Resumen final"""
        frame = ctk.CTkFrame(self.modulo_frame, bg_color=COLORS["bg_dark"])
        frame.pack(fill="both", expand=True)

        scroll = ctk.CTkScrollableFrame(frame, fg_color=COLORS["bg_dark"])
        scroll.pack(fill="both", expand=True, padx=30, pady=20)

        ctk.CTkLabel(scroll, text="🎉 PROYECTO COMPLETADO", font=FONTS["title"], text_color=COLORS["success"]).pack(pady=(10, 5))

        titulo = self.proyecto_actual.get("titulo", "") if self.proyecto_actual else ""
        ctk.CTkLabel(scroll, text=titulo, font=FONTS["subtitle"], text_color=COLORS["text"]).pack(pady=(0, 25))

        # Archivos
        card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        card.pack(fill="x", pady=10)

        card_inner = ctk.CTkFrame(card, fg_color="transparent")
        card_inner.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(card_inner, text="📁 Archivos del proyecto:", font=FONTS["heading"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 15))

        if self.proyecto_actual:
            carpeta = Path(self.proyecto_actual.get("carpeta", ""))

            archivos = [
                ("idea.txt", "💡 Idea"),
                ("guion_raw.txt", "📝 Guion"),
                ("guion_limpio.txt", "🧹 Guion limpio"),
                ("evaluacion.json", "✅ Evaluacion"),
                ("voiceover.mp3", "🔊 Audio"),
                ("prompts_imagenes.txt", "🎬 Prompts"),
                ("thumbnail.png", "🎨 Thumbnail"),
            ]

            for archivo, nombre in archivos:
                existe = (carpeta / archivo).exists()
                color = COLORS["success"] if existe else COLORS["text_dim"]
                icon = "✓" if existe else "○"
                ctk.CTkLabel(card_inner, text=f"{icon} {nombre}", font=FONTS["body"], text_color=color).pack(anchor="w", pady=2)

            # Imagenes
            img_folder = carpeta / "imagenes"
            if img_folder.exists():
                n = len(list(img_folder.glob("*.png")) + list(img_folder.glob("*.jpg")))
                color = COLORS["success"] if n > 0 else COLORS["text_dim"]
                ctk.CTkLabel(card_inner, text=f"{'✓' if n > 0 else '○'} 🖼 Imagenes ({n})", font=FONTS["body"], text_color=color).pack(anchor="w", pady=2)

        ctk.CTkButton(scroll, text="📂 Abrir Carpeta del Proyecto", font=FONTS["body_bold"], fg_color=COLORS["primary"],
                      height=45, width=250, corner_radius=10, command=lambda: self._abrir_carpeta(carpeta)).pack(pady=20)

    def _ir_paso(self, paso):
        """Navega a un paso y actualiza el proyecto"""
        if self.proyecto_actual:
            carpeta = Path(self.proyecto_actual.get("carpeta", ""))

            # Si venimos del paso 1 y vamos al 2, guardar idea y copiar al portapapeles
            if self.paso_actual == 1 and paso == 2:
                if hasattr(self, 'idea_text'):
                    idea = self.idea_text.get("1.0", "end-1c").strip()
                    if idea:
                        # Guardar idea
                        (carpeta / "idea.txt").write_text(idea, encoding='utf-8')
                        # Copiar al portapapeles
                        self.root.clipboard_clear()
                        self.root.clipboard_append(idea)
                        # Notificar
                        messagebox.showinfo("Idea copiada", "Tu idea se ha copiado al portapapeles.\n\nPégala (Ctrl+V) en el campo de tema del módulo Guiones.")

            # Marcar paso anterior como completado
            if self.paso_actual not in self.proyecto_actual.get("pasos_completados", []):
                self.proyecto_actual.setdefault("pasos_completados", []).append(self.paso_actual)
            self.proyecto_actual["paso_actual"] = paso
            self._guardar_proyecto(carpeta, self.proyecto_actual)

        self._mostrar_paso(paso)

    def _marcar_listo(self):
        """Marca el proyecto como completado"""
        if self.proyecto_actual:
            self.proyecto_actual["estado"] = "listo"
            self.proyecto_actual["pasos_completados"] = list(range(1, 10))
            carpeta = Path(self.proyecto_actual.get("carpeta", ""))
            self._guardar_proyecto(carpeta, self.proyecto_actual)
            messagebox.showinfo("Completado", "¡Proyecto marcado como listo!")

    def _crear_panel_estado(self, parent):
        """Crea un panel lateral que muestra el estado del proyecto."""
        if not self.proyecto_actual:
            return None

        carpeta = Path(self.proyecto_actual.get("carpeta", ""))

        panel = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=10, width=220)
        panel.pack_propagate(False)

        inner = ctk.CTkFrame(panel, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=12, pady=12)

        # Título
        ctk.CTkLabel(
            inner, text="📊 Estado del Proyecto",
            font=FONTS["small"], text_color=COLORS["text"]
        ).pack(anchor="w", pady=(0, 10))

        # Lista de archivos a verificar
        archivos = [
            ("idea.txt", "💡 Idea", 1),
            ("guion_raw.txt", "📝 Guion", 2),
            ("guion_limpio.txt", "🧹 Limpiado", 3),
            ("evaluacion.json", "✅ Validado", 4),
            ("voiceover.mp3", "🔊 Audio", 5),
            ("prompts_imagenes.txt", "🎬 Prompts", 6),
            ("imagenes", "🖼 Imágenes", 7),  # carpeta
            ("thumbnail.png", "🎨 Thumbnail", 8),
        ]

        for archivo, nombre, paso_asociado in archivos:
            ruta = carpeta / archivo
            if archivo == "imagenes":
                existe = ruta.exists() and len(list(ruta.glob("*.png")) + list(ruta.glob("*.jpg"))) > 0
            else:
                existe = ruta.exists()

            # Color según estado
            if existe:
                icon = "✓"
                color = COLORS["success"]
            elif paso_asociado == self.paso_actual:
                icon = "●"
                color = COLORS["warning"]
            else:
                icon = "○"
                color = COLORS["text_dim"]

            row = ctk.CTkFrame(inner, fg_color="transparent", height=24)
            row.pack(fill="x", pady=1)
            row.pack_propagate(False)

            ctk.CTkLabel(
                row, text=icon, font=("Segoe UI", 11),
                text_color=color, width=20
            ).pack(side="left")

            ctk.CTkLabel(
                row, text=nombre, font=FONTS["tiny"],
                text_color=color
            ).pack(side="left")

        # Progreso
        completados = sum(1 for a, _, _ in archivos if (carpeta / a).exists() or
                        (a == "imagenes" and (carpeta / a).exists() and
                         len(list((carpeta / a).glob("*.png")) + list((carpeta / a).glob("*.jpg"))) > 0))
        total = len(archivos)

        ctk.CTkLabel(
            inner, text=f"\n{completados}/{total} completados",
            font=FONTS["tiny"], text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(5, 0))

        # Barra de progreso
        progress_bg = ctk.CTkFrame(inner, fg_color=COLORS["bg_dark"], height=6, corner_radius=3)
        progress_bg.pack(fill="x", pady=(5, 0))

        progress_pct = completados / total if total > 0 else 0
        if progress_pct > 0:
            progress_fill = ctk.CTkFrame(progress_bg, fg_color=COLORS["success"], height=6, corner_radius=3)
            progress_fill.place(relx=0, rely=0, relwidth=progress_pct, relheight=1)

        # Botón ver resumen completo
        ctk.CTkButton(
            inner, text="📋 Ver Resumen",
            font=FONTS["tiny"], fg_color=COLORS["bg_hover"],
            hover_color=COLORS["bg_light"], text_color=COLORS["text_secondary"],
            height=28, corner_radius=6,
            command=self._mostrar_resumen_proyecto
        ).pack(fill="x", pady=(10, 0))

        return panel

    def _mostrar_resumen_proyecto(self):
        """Muestra un popup con el resumen completo del proyecto."""
        if not self.proyecto_actual:
            return

        carpeta = Path(self.proyecto_actual.get("carpeta", ""))
        titulo = self.proyecto_actual.get("titulo", "Sin título")

        # Crear popup
        popup = ctk.CTkToplevel(self.root)
        popup.title("Resumen del Proyecto")
        popup.geometry("600x700")
        popup.configure(fg_color=COLORS["bg_dark"])
        popup.transient(self.root)
        popup.grab_set()

        # Centrar
        popup.update_idletasks()
        x = (popup.winfo_screenwidth() - 600) // 2
        y = (popup.winfo_screenheight() - 700) // 2
        popup.geometry(f"+{x}+{y}")

        # Scroll
        scroll = ctk.CTkScrollableFrame(popup, fg_color=COLORS["bg_dark"])
        scroll.pack(fill="both", expand=True, padx=20, pady=20)

        # Header
        ctk.CTkLabel(
            scroll, text="📋 Resumen del Proyecto",
            font=FONTS["title"], text_color=COLORS["text"]
        ).pack(anchor="w", pady=(0, 5))

        ctk.CTkLabel(
            scroll, text=titulo,
            font=FONTS["subtitle"], text_color=COLORS["primary"]
        ).pack(anchor="w", pady=(0, 20))

        # Info general
        info_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=10)
        info_card.pack(fill="x", pady=(0, 15))
        info_inner = ctk.CTkFrame(info_card, fg_color="transparent")
        info_inner.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(info_inner, text="📁 Información General", font=FONTS["heading"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 10))

        creado = self.proyecto_actual.get("creado", "")[:10]
        estado = "✅ Completado" if self.proyecto_actual.get("estado") == "listo" else f"🔄 En progreso (paso {self.paso_actual}/9)"
        ctk.CTkLabel(info_inner, text=f"Creado: {creado}", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        ctk.CTkLabel(info_inner, text=f"Estado: {estado}", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        ctk.CTkLabel(info_inner, text=f"Carpeta: {carpeta.name}", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(anchor="w")

        # Archivos generados
        archivos_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=10)
        archivos_card.pack(fill="x", pady=(0, 15))
        archivos_inner = ctk.CTkFrame(archivos_card, fg_color="transparent")
        archivos_inner.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(archivos_inner, text="📄 Archivos Generados", font=FONTS["heading"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 10))

        archivos_check = [
            ("idea.txt", "💡 Idea/Tema", "idea"),
            ("guion_raw.txt", "📝 Guion generado", "guion"),
            ("guion_limpio.txt", "🧹 Guion limpio", "guion_limpio"),
            ("evaluacion.json", "✅ Evaluación viral", "evaluacion"),
            ("voiceover.mp3", "🔊 Audio/Voiceover", "audio"),
            ("prompts_imagenes.txt", "🎬 Prompts de imágenes", "prompts"),
            ("thumbnail.png", "🎨 Thumbnail", "thumbnail"),
        ]

        for archivo, nombre, key in archivos_check:
            ruta = carpeta / archivo
            existe = ruta.exists()

            row = ctk.CTkFrame(archivos_inner, fg_color="transparent")
            row.pack(fill="x", pady=3)

            if existe:
                icon = "✅"
                color = COLORS["success"]
                # Mostrar tamaño
                try:
                    size = ruta.stat().st_size
                    if size < 1024:
                        size_txt = f"{size} B"
                    elif size < 1024*1024:
                        size_txt = f"{size/1024:.1f} KB"
                    else:
                        size_txt = f"{size/1024/1024:.1f} MB"
                except:
                    size_txt = ""
            else:
                icon = "⬜"
                color = COLORS["text_dim"]
                size_txt = "No generado"

            ctk.CTkLabel(row, text=f"{icon} {nombre}", font=FONTS["body"], text_color=color).pack(side="left")
            ctk.CTkLabel(row, text=size_txt, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="right")

        # Imágenes (carpeta especial)
        img_folder = carpeta / "imagenes"
        if img_folder.exists():
            imgs = list(img_folder.glob("*.png")) + list(img_folder.glob("*.jpg"))
            n_imgs = len(imgs)
            icon = "✅" if n_imgs > 0 else "⬜"
            color = COLORS["success"] if n_imgs > 0 else COLORS["text_dim"]

            row = ctk.CTkFrame(archivos_inner, fg_color="transparent")
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(row, text=f"{icon} 🖼 Imágenes generadas", font=FONTS["body"], text_color=color).pack(side="left")
            ctk.CTkLabel(row, text=f"{n_imgs} archivos", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(side="right")

        # Previews de contenido
        preview_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=10)
        preview_card.pack(fill="x", pady=(0, 15))
        preview_inner = ctk.CTkFrame(preview_card, fg_color="transparent")
        preview_inner.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(preview_inner, text="👁 Vista Previa", font=FONTS["heading"], text_color=COLORS["text"]).pack(anchor="w", pady=(0, 10))

        # Mostrar preview de la idea si existe
        idea_file = carpeta / "idea.txt"
        if idea_file.exists():
            idea_txt = idea_file.read_text(encoding='utf-8')[:200]
            ctk.CTkLabel(preview_inner, text="💡 Idea:", font=FONTS["body_bold"], text_color=COLORS["cyan"]).pack(anchor="w", pady=(5, 2))
            ctk.CTkLabel(preview_inner, text=idea_txt + ("..." if len(idea_txt) >= 200 else ""),
                        font=FONTS["small"], text_color=COLORS["text_secondary"], wraplength=520, justify="left").pack(anchor="w")

        # Botones de acción
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(10, 0))

        ctk.CTkButton(
            btn_frame, text="📂 Abrir Carpeta",
            font=FONTS["body"], fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=40, corner_radius=8,
            command=lambda: self._abrir_carpeta(carpeta)
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_frame, text="Cerrar",
            font=FONTS["body"], fg_color=COLORS["bg_hover"],
            hover_color=COLORS["bg_light"], text_color=COLORS["text_secondary"],
            height=40, corner_radius=8,
            command=popup.destroy
        ).pack(side="right")

    def _abrir_carpeta(self, carpeta):
        """Abre la carpeta en el explorador"""
        try:
            if platform.system() == "Windows":
                os.startfile(carpeta)
            elif platform.system() == "Darwin":
                subprocess.run(["open", str(carpeta)])
            else:
                subprocess.run(["xdg-open", str(carpeta)])
        except Exception as e:
            messagebox.showerror("Error", str(e))


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def abrir_modulo(parent=None):
    if parent:
        CrearVideoGUI(parent, embedded=False)
    else:
        root = ctk.CTk()
        root.withdraw()
        CrearVideoGUI(root, embedded=False)
        root.mainloop()


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title("Crear Video")
    root.geometry("1400x900")
    CrearVideoGUI(root, embedded=True, parent_frame=root)
    root.mainloop()
