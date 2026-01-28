#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Hub de Canales
Centro de mando centralizado por canal
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, simpledialog
import webbrowser
import sys
from pathlib import Path
from datetime import datetime

# Imports del sistema
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from shared.canales_data import (
        listar_canales, obtener_canal, crear_canal, actualizar_canal,
        eliminar_canal, clonar_canal, verificar_alertas_buffer,
        actualizar_stats, incrementar_buffer, decrementar_buffer,
        guardar_prompt, listar_prompts, calcular_roi,
        obtener_resumen_rentabilidad, inicializar,
        # FASE 2: Historial
        crear_video, obtener_video, listar_videos_canal,
        actualizar_video, actualizar_estado_video, guardar_guion_video,
        eliminar_video, obtener_estadisticas_historial,
        set_canal_activo, get_canal_activo
    )
    CANALES_DISPONIBLE = True
except ImportError as e:
    CANALES_DISPONIBLE = False
    print(f"Error importando canales_data: {e}")

# ═══════════════════════════════════════════════════════════════════════════════
# COLORES Y ESTILOS
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f12",
    "bg_light": "#18181b",
    "bg_card": "#1e1e23",
    "bg_card_alt": "#252530",
    "bg_input": "#0c0c0f",
    "primary": "#8B5CF6",
    "primary_hover": "#A78BFA",
    "success": "#10B981",
    "success_hover": "#059669",
    "warning": "#F59E0B",
    "warning_hover": "#D97706",
    "error": "#EF4444",
    "error_hover": "#DC2626",
    "info": "#06B6D4",
    "cyan": "#00d4ff",
    "pink": "#ec4899",
    "text": "#ffffff",
    "text_secondary": "#a1a1aa",
    "text_muted": "#71717a",
}


class CanalHubApp:
    """Hub centralizado de canales - Centro de mando de STUD.I.A."""

    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame or root

        if not embedded:
            self.root.title("STUD.I.A - Hub de Canales")
            self.root.geometry("1400x900")
            self.root.configure(bg=COLORS["bg_dark"])

        # Inicializar sistema de canales
        if CANALES_DISPONIBLE:
            inicializar()

        # Canal seleccionado actualmente
        self.canal_actual_id = None

        # Crear interfaz
        self.create_interface()

        # Cargar datos
        self.refrescar_canales()

    def create_interface(self):
        """Crea la interfaz principal del hub."""
        container = self.parent_frame if self.embedded else self.root

        ctk.set_appearance_mode("dark")

        # Frame principal
        self.main_frame = ctk.CTkFrame(container, fg_color=COLORS["bg_dark"])
        self.main_frame.pack(fill='both', expand=True)

        # Header con alertas
        self.create_header()

        # Contenido principal (dos columnas)
        content = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        content.pack(fill='both', expand=True, padx=15, pady=10)

        # Columna izquierda - Lista de canales
        self.create_canales_list(content)

        # Columna derecha - Detalle del canal
        self.create_canal_detail(content)

    def create_header(self):
        """Crea el header con titulo y alertas."""
        header = ctk.CTkFrame(self.main_frame, fg_color=COLORS["bg_card"], height=120, corner_radius=0)
        header.pack(fill='x', padx=0, pady=0)
        header.pack_propagate(False)

        header_inner = ctk.CTkFrame(header, fg_color="transparent")
        header_inner.pack(fill='both', expand=True, padx=20, pady=15)

        # Titulo
        title_frame = ctk.CTkFrame(header_inner, fg_color="transparent")
        title_frame.pack(fill='x')

        ctk.CTkLabel(
            title_frame,
            text="MIS CANALES",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=COLORS["primary"]
        ).pack(side='left')

        ctk.CTkLabel(
            title_frame,
            text="Centro de Mando",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=COLORS["text_secondary"]
        ).pack(side='left', padx=(15, 0), pady=(8, 0))

        # Botones de accion
        btn_frame = ctk.CTkFrame(title_frame, fg_color="transparent")
        btn_frame.pack(side='right')

        ctk.CTkButton(
            btn_frame,
            text="+ Nuevo Canal",
            command=self.crear_nuevo_canal,
            fg_color=COLORS["success"],
            hover_color=COLORS["success_hover"],
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            corner_radius=8,
            height=35,
            width=130
        ).pack(side='left', padx=5)

        ctk.CTkButton(
            btn_frame,
            text="Rentabilidad",
            command=self.mostrar_rentabilidad,
            fg_color=COLORS["warning"],
            hover_color=COLORS["warning_hover"],
            text_color="black",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            corner_radius=8,
            height=35,
            width=120
        ).pack(side='left', padx=5)

        # Frame de alertas
        self.alertas_frame = ctk.CTkFrame(header_inner, fg_color="transparent")
        self.alertas_frame.pack(fill='x', pady=(10, 0))

    def actualizar_alertas(self):
        """Actualiza el panel de alertas."""
        # Limpiar alertas anteriores
        for widget in self.alertas_frame.winfo_children():
            widget.destroy()

        if not CANALES_DISPONIBLE:
            return

        alertas = verificar_alertas_buffer()
        canales = listar_canales()

        if not canales:
            ctk.CTkLabel(
                self.alertas_frame,
                text="👆 Crea tu primer canal para empezar",
                font=ctk.CTkFont(family="Segoe UI", size=12),
                text_color=COLORS["primary"]
            ).pack(side='left')
            return

        if not alertas:
            ctk.CTkLabel(
                self.alertas_frame,
                text="✅ ¡Todo bien! Todos tus canales tienen suficiente contenido listo",
                font=ctk.CTkFont(family="Segoe UI", size=12),
                text_color=COLORS["success"]
            ).pack(side='left')
            return

        # Mostrar resumen de alertas
        num_alertas = len(alertas)
        ctk.CTkLabel(
            self.alertas_frame,
            text=f"⚠️ {num_alertas} canal{'es' if num_alertas > 1 else ''} necesita{'n' if num_alertas > 1 else ''} contenido:",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=COLORS["warning"]
        ).pack(side='left', padx=(0, 10))

        # Mostrar alertas
        for alerta in alertas[:3]:  # Maximo 3 alertas visibles
            urgencia_color = {
                "critica": COLORS["error"],
                "alta": COLORS["warning"],
                "media": COLORS["info"]
            }.get(alerta["urgencia"], COLORS["text_muted"])

            urgencia_icon = {
                "critica": "🚨",
                "alta": "⚠️",
                "media": "📢"
            }.get(alerta["urgencia"], "")

            alert_card = ctk.CTkFrame(self.alertas_frame, fg_color=urgencia_color, corner_radius=8)
            alert_card.pack(side='left', padx=(0, 8), pady=2)

            alert_inner = ctk.CTkFrame(alert_card, fg_color="transparent")
            alert_inner.pack(padx=10, pady=5)

            ctk.CTkLabel(
                alert_inner,
                text=f"{urgencia_icon} {alerta['canal_nombre']}: {alerta['buffer_actual']} videos",
                font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                text_color="white"
            ).pack(side='left')

    def create_canales_list(self, parent):
        """Crea la lista de canales en la columna izquierda."""
        left_col = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=12, width=350)
        left_col.pack(side='left', fill='y', padx=(0, 10), pady=5)
        left_col.pack_propagate(False)

        # Header de la lista
        list_header = ctk.CTkFrame(left_col, fg_color="transparent")
        list_header.pack(fill='x', padx=15, pady=(15, 10))

        ctk.CTkLabel(
            list_header,
            text="Canales",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS["text"]
        ).pack(side='left')

        ctk.CTkButton(
            list_header,
            text="Refrescar",
            command=self.refrescar_canales,
            fg_color=COLORS["bg_card_alt"],
            hover_color=COLORS["bg_light"],
            font=ctk.CTkFont(family="Segoe UI", size=10),
            corner_radius=6,
            height=28,
            width=80
        ).pack(side='right')

        # Lista scrollable
        self.canales_scroll = ctk.CTkScrollableFrame(
            left_col,
            fg_color="transparent",
            scrollbar_button_color=COLORS["bg_card_alt"],
            scrollbar_button_hover_color=COLORS["primary"]
        )
        self.canales_scroll.pack(fill='both', expand=True, padx=10, pady=(0, 10))

    def create_canal_detail(self, parent):
        """Crea el panel de detalle del canal seleccionado."""
        self.detail_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=12)
        self.detail_frame.pack(side='left', fill='both', expand=True, pady=5)

        # Contenido inicial (ningun canal seleccionado)
        self.mostrar_sin_seleccion()

    def mostrar_sin_seleccion(self):
        """Muestra mensaje cuando no hay canal seleccionado."""
        for widget in self.detail_frame.winfo_children():
            widget.destroy()

        # Verificar si hay canales
        canales = listar_canales() if CANALES_DISPONIBLE else []

        if not canales:
            # ONBOARDING - Primera vez, no hay canales
            self.mostrar_onboarding()
        else:
            # Ya hay canales, solo pedir que seleccione uno
            self.mostrar_selecciona_canal()

    def mostrar_onboarding(self):
        """Muestra la pantalla de bienvenida para nuevos usuarios."""
        scroll = ctk.CTkScrollableFrame(self.detail_frame, fg_color="transparent")
        scroll.pack(fill='both', expand=True, padx=20, pady=20)

        # Header de bienvenida
        ctk.CTkLabel(
            scroll,
            text="¡Bienvenido al Hub de Canales!",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=COLORS["primary"]
        ).pack(pady=(20, 10))

        ctk.CTkLabel(
            scroll,
            text="Tu centro de mando para gestionar todos tus canales de contenido",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=COLORS["text_secondary"]
        ).pack(pady=(0, 30))

        # Card explicativa
        info_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=15)
        info_card.pack(fill='x', pady=10)

        info_inner = ctk.CTkFrame(info_card, fg_color="transparent")
        info_inner.pack(fill='x', padx=25, pady=20)

        ctk.CTkLabel(
            info_inner,
            text="¿Qué es un canal?",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=COLORS["text"]
        ).pack(anchor='w')

        ctk.CTkLabel(
            info_inner,
            text="Un canal es tu cuenta de YouTube, TikTok, Instagram o cualquier plataforma donde publicas contenido.\n\n"
                 "Aquí podrás:\n"
                 "• Ver cuántos videos tienes listos para publicar\n"
                 "• Guardar tus prompts favoritos para cada canal\n"
                 "• Acceder rápido a YouTube Studio, carpetas, etc.\n"
                 "• Ver cuánto dinero genera cada canal",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS["text_secondary"],
            justify='left',
            wraplength=500
        ).pack(anchor='w', pady=(10, 0))

        # Pasos para empezar
        pasos_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=15)
        pasos_card.pack(fill='x', pady=10)

        pasos_inner = ctk.CTkFrame(pasos_card, fg_color="transparent")
        pasos_inner.pack(fill='x', padx=25, pady=20)

        ctk.CTkLabel(
            pasos_inner,
            text="Cómo empezar (3 pasos)",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=COLORS["success"]
        ).pack(anchor='w', pady=(0, 15))

        pasos = [
            ("1", "Crea tu primer canal", "Dale un nombre y dinos de qué nicho es (finanzas, gaming, etc.)"),
            ("2", "Configura tus links", "Añade el link a YouTube Studio, tu carpeta de assets, etc."),
            ("3", "¡Empieza a crear!", "Usa los módulos de STUD.I.A y el Hub te ayudará a no quedarte sin contenido"),
        ]

        for num, titulo, desc in pasos:
            paso_frame = ctk.CTkFrame(pasos_inner, fg_color="transparent")
            paso_frame.pack(fill='x', pady=8)

            # Número
            num_frame = ctk.CTkFrame(paso_frame, fg_color=COLORS["primary"], width=35, height=35, corner_radius=17)
            num_frame.pack(side='left')
            num_frame.pack_propagate(False)
            ctk.CTkLabel(num_frame, text=num, font=ctk.CTkFont(size=16, weight="bold"), text_color="white").place(relx=0.5, rely=0.5, anchor='center')

            # Texto
            texto_frame = ctk.CTkFrame(paso_frame, fg_color="transparent")
            texto_frame.pack(side='left', fill='x', expand=True, padx=(15, 0))

            ctk.CTkLabel(texto_frame, text=titulo, font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["text"]).pack(anchor='w')
            ctk.CTkLabel(texto_frame, text=desc, font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]).pack(anchor='w')

        # Botón grande para crear
        ctk.CTkButton(
            scroll,
            text="+ CREAR MI PRIMER CANAL",
            command=self.crear_nuevo_canal,
            fg_color=COLORS["success"],
            hover_color=COLORS["success_hover"],
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            corner_radius=12,
            height=55,
            width=300
        ).pack(pady=30)

        # Tip
        ctk.CTkLabel(
            scroll,
            text="💡 Tip: Si ya tienes varios canales, créalos todos. Así podrás ver de un vistazo cuál necesita más contenido.",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=COLORS["text_muted"],
            wraplength=450
        ).pack()

    def mostrar_selecciona_canal(self):
        """Muestra mensaje para seleccionar un canal cuando ya existen."""
        center_frame = ctk.CTkFrame(self.detail_frame, fg_color="transparent")
        center_frame.place(relx=0.5, rely=0.5, anchor='center')

        ctk.CTkLabel(
            center_frame,
            text="👈",
            font=ctk.CTkFont(family="Segoe UI", size=48),
            text_color=COLORS["primary"]
        ).pack()

        ctk.CTkLabel(
            center_frame,
            text="Selecciona un canal de la lista",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=COLORS["text"]
        ).pack(pady=(10, 5))

        ctk.CTkLabel(
            center_frame,
            text="Haz clic en cualquier canal para ver sus detalles,\nestadísticas y gestionar su contenido",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS["text_muted"],
            justify='center'
        ).pack(pady=(0, 20))

        ctk.CTkButton(
            center_frame,
            text="+ Crear otro canal",
            command=self.crear_nuevo_canal,
            fg_color=COLORS["bg_card"],
            hover_color=COLORS["bg_card_alt"],
            font=ctk.CTkFont(family="Segoe UI", size=12),
            corner_radius=8,
            height=38,
            width=150
        ).pack()

    def refrescar_canales(self):
        """Refresca la lista de canales."""
        # Limpiar lista actual
        for widget in self.canales_scroll.winfo_children():
            widget.destroy()

        if not CANALES_DISPONIBLE:
            ctk.CTkLabel(
                self.canales_scroll,
                text="Sistema de canales no disponible",
                font=ctk.CTkFont(family="Segoe UI", size=12),
                text_color=COLORS["error"]
            ).pack(pady=20)
            return

        canales = listar_canales()

        if not canales:
            ctk.CTkLabel(
                self.canales_scroll,
                text="No hay canales creados",
                font=ctk.CTkFont(family="Segoe UI", size=12),
                text_color=COLORS["text_muted"]
            ).pack(pady=20)
            return

        # Crear card para cada canal
        for canal in canales:
            self.crear_canal_card(canal)

        # Actualizar alertas
        self.actualizar_alertas()

    def crear_canal_card(self, canal):
        """Crea una card para un canal en la lista."""
        # Determinar estado del buffer
        buffer_actual = canal.get("stats", {}).get("videos_en_buffer", 0)
        buffer_minimo = canal.get("config", {}).get("buffer_minimo", 7)

        if buffer_actual >= buffer_minimo:
            estado_color = COLORS["success"]
            estado_icon = ""
        elif buffer_actual >= buffer_minimo // 2:
            estado_color = COLORS["warning"]
            estado_icon = ""
        else:
            estado_color = COLORS["error"]
            estado_icon = ""

        # Card
        card = ctk.CTkFrame(
            self.canales_scroll,
            fg_color=COLORS["bg_card_alt"],
            corner_radius=10,
            cursor="hand2"
        )
        card.pack(fill='x', pady=4)

        # Bind click
        card.bind("<Button-1>", lambda e, c=canal: self.seleccionar_canal(c["id"]))

        card_inner = ctk.CTkFrame(card, fg_color="transparent")
        card_inner.pack(fill='x', padx=12, pady=10)
        card_inner.bind("<Button-1>", lambda e, c=canal: self.seleccionar_canal(c["id"]))

        # Nombre y nicho
        name_frame = ctk.CTkFrame(card_inner, fg_color="transparent")
        name_frame.pack(fill='x')
        name_frame.bind("<Button-1>", lambda e, c=canal: self.seleccionar_canal(c["id"]))

        name_label = ctk.CTkLabel(
            name_frame,
            text=canal.get("nombre", "Sin nombre"),
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=COLORS["text"]
        )
        name_label.pack(side='left')
        name_label.bind("<Button-1>", lambda e, c=canal: self.seleccionar_canal(c["id"]))

        nicho_label = ctk.CTkLabel(
            name_frame,
            text=canal.get("nicho", ""),
            font=ctk.CTkFont(family="Segoe UI", size=10),
            text_color=COLORS["text_muted"]
        )
        nicho_label.pack(side='right')
        nicho_label.bind("<Button-1>", lambda e, c=canal: self.seleccionar_canal(c["id"]))

        # Stats
        stats_frame = ctk.CTkFrame(card_inner, fg_color="transparent")
        stats_frame.pack(fill='x', pady=(5, 0))
        stats_frame.bind("<Button-1>", lambda e, c=canal: self.seleccionar_canal(c["id"]))

        buffer_label = ctk.CTkLabel(
            stats_frame,
            text=f"{estado_icon} Buffer: {buffer_actual}/{buffer_minimo}",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=estado_color
        )
        buffer_label.pack(side='left')
        buffer_label.bind("<Button-1>", lambda e, c=canal: self.seleccionar_canal(c["id"]))

        videos_label = ctk.CTkLabel(
            stats_frame,
            text=f"{canal.get('stats', {}).get('total_videos_publicados', 0)} videos",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=COLORS["text_secondary"]
        )
        videos_label.pack(side='right')
        videos_label.bind("<Button-1>", lambda e, c=canal: self.seleccionar_canal(c["id"]))

    def seleccionar_canal(self, canal_id):
        """Selecciona un canal y muestra su detalle."""
        self.canal_actual_id = canal_id
        canal = obtener_canal(canal_id)

        if not canal:
            return

        # Limpiar detalle anterior
        for widget in self.detail_frame.winfo_children():
            widget.destroy()

        # Scrollable frame para el detalle
        detail_scroll = ctk.CTkScrollableFrame(
            self.detail_frame,
            fg_color="transparent",
            scrollbar_button_color=COLORS["bg_card_alt"],
            scrollbar_button_hover_color=COLORS["primary"]
        )
        detail_scroll.pack(fill='both', expand=True, padx=15, pady=15)

        # Header del canal
        self.crear_detalle_header(detail_scroll, canal)

        # Seccion de alerta si aplica
        self.crear_detalle_alerta(detail_scroll, canal)

        # Tabs de contenido
        self.crear_detalle_tabs(detail_scroll, canal)

    def crear_detalle_header(self, parent, canal):
        """Crea el header del detalle del canal."""
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill='x', pady=(0, 15))

        # Nombre y acciones
        title_row = ctk.CTkFrame(header, fg_color="transparent")
        title_row.pack(fill='x')

        ctk.CTkLabel(
            title_row,
            text=canal.get("nombre", "Sin nombre"),
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=COLORS["text"]
        ).pack(side='left')

        # Botones de accion
        actions = ctk.CTkFrame(title_row, fg_color="transparent")
        actions.pack(side='right')

        ctk.CTkButton(
            actions,
            text="Editar",
            command=lambda: self.editar_canal(canal["id"]),
            fg_color=COLORS["bg_card_alt"],
            hover_color=COLORS["bg_light"],
            font=ctk.CTkFont(family="Segoe UI", size=11),
            corner_radius=6,
            height=30,
            width=70
        ).pack(side='left', padx=3)

        ctk.CTkButton(
            actions,
            text="Clonar",
            command=lambda: self.clonar_canal_dialog(canal["id"]),
            fg_color=COLORS["bg_card_alt"],
            hover_color=COLORS["bg_light"],
            font=ctk.CTkFont(family="Segoe UI", size=11),
            corner_radius=6,
            height=30,
            width=70
        ).pack(side='left', padx=3)

        ctk.CTkButton(
            actions,
            text="Eliminar",
            command=lambda: self.eliminar_canal_dialog(canal["id"]),
            fg_color=COLORS["error"],
            hover_color=COLORS["error_hover"],
            font=ctk.CTkFont(family="Segoe UI", size=11),
            corner_radius=6,
            height=30,
            width=70
        ).pack(side='left', padx=3)

        # Subtitulo
        ctk.CTkLabel(
            header,
            text=f"Nicho: {canal.get('nicho', 'Sin definir')} | Creado: {canal.get('fecha_creacion', '')[:10]}",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS["text_muted"]
        ).pack(anchor='w', pady=(5, 0))

    def crear_detalle_alerta(self, parent, canal):
        """Crea la seccion de alerta si el buffer esta bajo."""
        buffer_actual = canal.get("stats", {}).get("videos_en_buffer", 0)
        buffer_minimo = canal.get("config", {}).get("buffer_minimo", 7)

        if buffer_actual >= buffer_minimo:
            # Mostrar mensaje positivo
            ok_card = ctk.CTkFrame(parent, fg_color=COLORS["success"], corner_radius=10)
            ok_card.pack(fill='x', pady=(0, 15))

            ok_inner = ctk.CTkFrame(ok_card, fg_color="transparent")
            ok_inner.pack(fill='x', padx=15, pady=12)

            ctk.CTkLabel(
                ok_inner,
                text=f"✅ ¡Bien! Tienes {buffer_actual} videos listos para publicar",
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color="white"
            ).pack(side='left')
            return

        # Determinar urgencia
        if buffer_actual == 0:
            color = COLORS["error"]
            emoji = "🚨"
            mensaje = f"¡URGENTE! No tienes videos listos para publicar"
            submensaje = "Necesitas crear contenido cuanto antes para no quedarte sin publicar"
        elif buffer_actual < buffer_minimo // 2:
            color = COLORS["error"]
            emoji = "⚠️"
            mensaje = f"¡Atención! Solo tienes {buffer_actual} videos listos"
            submensaje = f"Te recomendamos tener al menos {buffer_minimo} videos de reserva"
        else:
            color = COLORS["warning"]
            emoji = "📢"
            mensaje = f"Buffer bajo: {buffer_actual} de {buffer_minimo} videos"
            submensaje = "Considera crear más contenido pronto"

        # Alerta card
        alerta_card = ctk.CTkFrame(parent, fg_color=color, corner_radius=10)
        alerta_card.pack(fill='x', pady=(0, 15))

        alerta_inner = ctk.CTkFrame(alerta_card, fg_color="transparent")
        alerta_inner.pack(fill='x', padx=15, pady=12)

        # Texto de alerta
        text_frame = ctk.CTkFrame(alerta_inner, fg_color="transparent")
        text_frame.pack(side='left', fill='x', expand=True)

        ctk.CTkLabel(
            text_frame,
            text=f"{emoji} {mensaje}",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color="white"
        ).pack(anchor='w')

        ctk.CTkLabel(
            text_frame,
            text=submensaje,
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color="white"
        ).pack(anchor='w')

        ctk.CTkButton(
            alerta_inner,
            text="📝 Ir a crear guion",
            command=lambda: self.ir_a_guiones(),
            fg_color="white",
            hover_color=COLORS["text_secondary"],
            text_color=color,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            corner_radius=8,
            height=38,
            width=150
        ).pack(side='right')

    def ir_a_guiones(self):
        """Navega al módulo de guiones."""
        # Si estamos embebidos en el launcher, cambiar al módulo de guiones
        if self.embedded and hasattr(self.root, 'cambiar_modulo'):
            self.root.cambiar_modulo("guiones")
        else:
            messagebox.showinfo("Crear contenido", "Ve al módulo de Guiones en el menú lateral\npara crear tu próximo video.")

    def crear_detalle_tabs(self, parent, canal):
        """Crea las pestanas de contenido del canal."""
        # TabView
        tabview = ctk.CTkTabview(
            parent,
            fg_color=COLORS["bg_card_alt"],
            segmented_button_fg_color=COLORS["bg_light"],
            segmented_button_selected_color=COLORS["primary"],
            segmented_button_selected_hover_color=COLORS["primary_hover"],
            segmented_button_unselected_color=COLORS["bg_light"],
            segmented_button_unselected_hover_color=COLORS["bg_card_alt"],
            text_color=COLORS["text"],
            corner_radius=10
        )
        tabview.pack(fill='both', expand=True)

        # Tabs
        tab_stats = tabview.add("Stats")
        tab_historial = tabview.add("Historial")
        tab_links = tabview.add("Links")
        tab_workflow = tabview.add("Workflow")
        tab_prompts = tabview.add("Prompts")

        # Contenido de cada tab
        self.crear_tab_stats(tab_stats, canal)
        self.crear_tab_historial(tab_historial, canal)
        self.crear_tab_links(tab_links, canal)
        self.crear_tab_workflow(tab_workflow, canal)
        self.crear_tab_prompts(tab_prompts, canal)

    def crear_tab_stats(self, parent, canal):
        """Crea el contenido de la pestana de estadisticas."""
        stats = canal.get("stats", {})
        config = canal.get("config", {})

        # Explicación de la pestaña
        help_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=8)
        help_frame.pack(fill='x', padx=15, pady=(15, 10))
        help_inner = ctk.CTkFrame(help_frame, fg_color="transparent")
        help_inner.pack(fill='x', padx=12, pady=10)

        ctk.CTkLabel(
            help_inner,
            text="📊 Estadísticas de tu canal",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=COLORS["info"]
        ).pack(anchor='w')

        ctk.CTkLabel(
            help_inner,
            text="Aquí ves los videos que tienes listos para publicar (buffer), cuánto has ganado y el tiempo invertido.\nUsa los botones de abajo cada vez que termines o publiques un video.",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=COLORS["text_muted"],
            justify='left'
        ).pack(anchor='w', pady=(3, 0))

        # Grid de stats
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill='x', padx=15, pady=15)

        stats_data = [
            ("Videos en Buffer", f"{stats.get('videos_en_buffer', 0)} / {config.get('buffer_minimo', 7)}"),
            ("Videos Publicados", str(stats.get('total_videos_publicados', 0))),
            ("Ingresos (mes)", f"{stats.get('ingresos_mes', 0.0):.2f}"),
            ("Horas (mes)", f"{stats.get('horas_invertidas_mes', 0.0):.1f}h"),
        ]

        # Calcular ROI
        roi_data = calcular_roi(canal["id"])
        if "error" not in roi_data:
            stats_data.append(("ROI/hora", f"{roi_data['roi_hora']:.2f}"))
            stats_data.append(("Estado", roi_data["estado"]))

        for i, (label, value) in enumerate(stats_data):
            col = i % 3
            row = i // 3

            stat_card = ctk.CTkFrame(grid, fg_color=COLORS["bg_card"], corner_radius=8)
            stat_card.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')

            ctk.CTkLabel(
                stat_card,
                text=label,
                font=ctk.CTkFont(family="Segoe UI", size=11),
                text_color=COLORS["text_muted"]
            ).pack(padx=15, pady=(10, 2))

            ctk.CTkLabel(
                stat_card,
                text=value,
                font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
                text_color=COLORS["text"]
            ).pack(padx=15, pady=(0, 10))

        # Configurar columnas
        for i in range(3):
            grid.columnconfigure(i, weight=1)

        # Botones de accion
        actions = ctk.CTkFrame(parent, fg_color="transparent")
        actions.pack(fill='x', padx=15, pady=(10, 0))

        ctk.CTkButton(
            actions,
            text="✅ Terminé un video",
            command=lambda: self.modificar_buffer(canal["id"], 1),
            fg_color=COLORS["success"],
            hover_color=COLORS["success_hover"],
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            corner_radius=6,
            height=36,
            width=140
        ).pack(side='left', padx=3)

        ctk.CTkButton(
            actions,
            text="📤 Publiqué un video",
            command=lambda: self.modificar_buffer(canal["id"], -1),
            fg_color=COLORS["warning"],
            hover_color=COLORS["warning_hover"],
            text_color="black",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            corner_radius=6,
            height=36,
            width=150
        ).pack(side='left', padx=3)

        ctk.CTkButton(
            actions,
            text="💰 Actualizar ganancias",
            command=lambda: self.editar_stats(canal["id"]),
            fg_color=COLORS["bg_card"],
            hover_color=COLORS["bg_card_alt"],
            font=ctk.CTkFont(family="Segoe UI", size=11),
            corner_radius=6,
            height=36,
            width=160
        ).pack(side='left', padx=3)

    def crear_tab_historial(self, parent, canal):
        """Crea el contenido de la pestaña de historial de videos."""
        content = ctk.CTkFrame(parent, fg_color="transparent")
        content.pack(fill='both', expand=True, padx=15, pady=15)

        # Explicación de la pestaña
        help_frame = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=8)
        help_frame.pack(fill='x', pady=(0, 15))
        help_inner = ctk.CTkFrame(help_frame, fg_color="transparent")
        help_inner.pack(fill='x', padx=12, pady=10)

        ctk.CTkLabel(
            help_inner,
            text="📚 Historial de Videos",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=COLORS["purple"]
        ).pack(anchor='w')

        ctk.CTkLabel(
            help_inner,
            text="Aquí puedes ver y gestionar todos los videos que has creado para este canal.\nRegistra ideas, guarda guiones y lleva un seguimiento de cada proyecto.",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=COLORS["text_muted"],
            justify='left'
        ).pack(anchor='w', pady=(3, 0))

        # Botón para crear nueva idea
        btn_frame = ctk.CTkFrame(content, fg_color="transparent")
        btn_frame.pack(fill='x', pady=(0, 15))

        ctk.CTkButton(
            btn_frame,
            text="💡 Nueva idea de video",
            command=lambda: self.crear_nueva_idea(canal["id"]),
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            corner_radius=8,
            height=38,
            width=180
        ).pack(side='left')

        ctk.CTkButton(
            btn_frame,
            text="🔄 Refrescar",
            command=lambda: self.refrescar_historial(content, canal),
            fg_color=COLORS["bg_card"],
            hover_color=COLORS["bg_card_alt"],
            font=ctk.CTkFont(family="Segoe UI", size=11),
            corner_radius=6,
            height=38,
            width=100
        ).pack(side='left', padx=10)

        # Obtener estadísticas
        stats = obtener_estadisticas_historial(canal["id"])

        # Mini resumen de estadísticas
        if stats["total_videos"] > 0:
            stats_row = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=8)
            stats_row.pack(fill='x', pady=(0, 15))
            stats_inner = ctk.CTkFrame(stats_row, fg_color="transparent")
            stats_inner.pack(fill='x', padx=15, pady=10)

            mini_stats = [
                (f"💡 {stats['ideas']}", "Ideas"),
                (f"📝 {stats['guiones_listos']}", "Guiones"),
                (f"✅ {stats['videos_listos']}", "Listos"),
                (f"📤 {stats['publicados']}", "Publicados"),
            ]

            for valor, label in mini_stats:
                stat_box = ctk.CTkFrame(stats_inner, fg_color="transparent")
                stat_box.pack(side='left', padx=(0, 25))
                ctk.CTkLabel(stat_box, text=valor, font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["text"]).pack(side='left')
                ctk.CTkLabel(stat_box, text=f" {label}", font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]).pack(side='left')

        # Lista de videos
        self.historial_list_frame = ctk.CTkScrollableFrame(
            content,
            fg_color="transparent",
            scrollbar_button_color=COLORS["bg_card_alt"]
        )
        self.historial_list_frame.pack(fill='both', expand=True)

        # Cargar videos
        self.cargar_lista_historial(canal["id"])

    def cargar_lista_historial(self, canal_id):
        """Carga la lista de videos del historial."""
        # Limpiar lista actual
        for widget in self.historial_list_frame.winfo_children():
            widget.destroy()

        videos = listar_videos_canal(canal_id, limite=50)

        if not videos:
            # Estado vacío
            empty_frame = ctk.CTkFrame(self.historial_list_frame, fg_color=COLORS["bg_card"], corner_radius=10)
            empty_frame.pack(fill='x', pady=20, padx=20)
            empty_inner = ctk.CTkFrame(empty_frame, fg_color="transparent")
            empty_inner.pack(padx=25, pady=30)

            ctk.CTkLabel(empty_inner, text="📹", font=ctk.CTkFont(size=40), text_color=COLORS["text_muted"]).pack()
            ctk.CTkLabel(empty_inner, text="No tienes videos registrados", font=ctk.CTkFont(size=15, weight="bold"), text_color=COLORS["text"]).pack(pady=(15, 5))
            ctk.CTkLabel(
                empty_inner,
                text="Empieza registrando una idea de video.\nAsí podrás llevar un seguimiento de todo tu contenido\ndesde la idea hasta la publicación.",
                font=ctk.CTkFont(size=12),
                text_color=COLORS["text_muted"],
                justify='center'
            ).pack()
            return

        # Mostrar videos agrupados por estado
        for video in videos:
            self.crear_video_card(video)

    def crear_video_card(self, video):
        """Crea una card para un video en el historial."""
        # Colores por estado
        estado_config = {
            "idea": {"color": COLORS["info"], "icon": "💡", "texto": "Idea"},
            "guion": {"color": COLORS["warning"], "icon": "📝", "texto": "Guion listo"},
            "audio": {"color": COLORS["pink"], "icon": "🔊", "texto": "Audio listo"},
            "video": {"color": COLORS["purple"], "icon": "🎬", "texto": "Video listo"},
            "listo": {"color": COLORS["success"], "icon": "✅", "texto": "Listo para publicar"},
            "publicado": {"color": COLORS["text_muted"], "icon": "📤", "texto": "Publicado"},
        }

        estado = video.get("estado", "idea")
        config = estado_config.get(estado, estado_config["idea"])

        card = ctk.CTkFrame(self.historial_list_frame, fg_color=COLORS["bg_card"], corner_radius=10)
        card.pack(fill='x', pady=4)

        card_inner = ctk.CTkFrame(card, fg_color="transparent")
        card_inner.pack(fill='x', padx=15, pady=12)

        # Indicador de estado (barra lateral)
        estado_bar = ctk.CTkFrame(card_inner, fg_color=config["color"], width=4, corner_radius=2)
        estado_bar.pack(side='left', fill='y', padx=(0, 12))

        # Contenido principal
        main_content = ctk.CTkFrame(card_inner, fg_color="transparent")
        main_content.pack(side='left', fill='both', expand=True)

        # Título
        ctk.CTkLabel(
            main_content,
            text=video.get("titulo", "Sin título"),
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=COLORS["text"]
        ).pack(anchor='w')

        # Info row
        info_frame = ctk.CTkFrame(main_content, fg_color="transparent")
        info_frame.pack(fill='x', pady=(5, 0))

        ctk.CTkLabel(
            info_frame,
            text=f"{config['icon']} {config['texto']}",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=config["color"]
        ).pack(side='left')

        # Fecha
        fecha = video.get("fecha_creacion", "")[:10]
        ctk.CTkLabel(
            info_frame,
            text=f"  •  {fecha}",
            font=ctk.CTkFont(size=11),
            text_color=COLORS["text_muted"]
        ).pack(side='left')

        # Palabras si hay guion
        palabras = video.get("metadata", {}).get("palabras", 0)
        if palabras > 0:
            ctk.CTkLabel(
                info_frame,
                text=f"  •  {palabras} palabras",
                font=ctk.CTkFont(size=11),
                text_color=COLORS["text_muted"]
            ).pack(side='left')

        # Botones de acción
        actions = ctk.CTkFrame(card_inner, fg_color="transparent")
        actions.pack(side='right')

        # Botón de avanzar estado
        if estado != "publicado":
            siguiente_estado = {
                "idea": "guion",
                "guion": "audio",
                "audio": "video",
                "video": "listo",
                "listo": "publicado"
            }
            ctk.CTkButton(
                actions,
                text="→ Avanzar",
                command=lambda v=video: self.avanzar_estado_video(v),
                fg_color=config["color"],
                hover_color=COLORS["bg_card_alt"],
                font=ctk.CTkFont(size=10),
                corner_radius=6,
                height=28,
                width=80
            ).pack(side='left', padx=2)

        ctk.CTkButton(
            actions,
            text="Ver",
            command=lambda v=video: self.ver_video_detalle(v),
            fg_color=COLORS["bg_card_alt"],
            hover_color=COLORS["bg_light"],
            font=ctk.CTkFont(size=10),
            corner_radius=6,
            height=28,
            width=50
        ).pack(side='left', padx=2)

    def crear_nueva_idea(self, canal_id):
        """Diálogo para crear una nueva idea de video."""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Nueva Idea de Video")
        dialog.geometry("500x400")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        # Centrar
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (400 // 2)
        dialog.geometry(f"+{x}+{y}")

        content = ctk.CTkFrame(dialog, fg_color="transparent")
        content.pack(fill='both', expand=True, padx=25, pady=20)

        ctk.CTkLabel(content, text="💡 Nueva Idea de Video", font=ctk.CTkFont(size=20, weight="bold"), text_color=COLORS["primary"]).pack(anchor='w')
        ctk.CTkLabel(content, text="Registra una idea para no olvidarla y poder desarrollarla después", font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]).pack(anchor='w', pady=(5, 20))

        # Título
        ctk.CTkLabel(content, text="Título o tema del video", font=ctk.CTkFont(size=13, weight="bold"), text_color=COLORS["text"]).pack(anchor='w')
        titulo_entry = ctk.CTkEntry(content, placeholder_text="Ej: 5 cosas que no sabías de...", height=40, fg_color=COLORS["bg_input"], font=ctk.CTkFont(size=12))
        titulo_entry.pack(fill='x', pady=(5, 15))

        # Idea/descripción
        ctk.CTkLabel(content, text="Descripción o notas (opcional)", font=ctk.CTkFont(size=13, weight="bold"), text_color=COLORS["text"]).pack(anchor='w')
        idea_text = ctk.CTkTextbox(content, height=100, fg_color=COLORS["bg_input"], font=ctk.CTkFont(size=12))
        idea_text.pack(fill='x', pady=(5, 20))

        # Botones
        btn_frame = ctk.CTkFrame(content, fg_color="transparent")
        btn_frame.pack(fill='x')

        def guardar():
            titulo = titulo_entry.get().strip()
            if not titulo:
                messagebox.showwarning("Atención", "Escribe un título para la idea", parent=dialog)
                return
            idea = idea_text.get("1.0", "end-1c").strip()
            crear_video(canal_id, titulo, idea)
            dialog.destroy()
            messagebox.showinfo("Guardado", f"Idea '{titulo}' guardada correctamente.\n\nLa encontrarás en el historial de este canal.")
            self.seleccionar_canal(canal_id)

        ctk.CTkButton(btn_frame, text="Cancelar", command=dialog.destroy, fg_color=COLORS["bg_card"], height=40, width=100).pack(side='left')
        ctk.CTkButton(btn_frame, text="GUARDAR IDEA", command=guardar, fg_color=COLORS["success"], hover_color=COLORS["success_hover"], font=ctk.CTkFont(size=13, weight="bold"), height=40, width=140).pack(side='right')

    def avanzar_estado_video(self, video):
        """Avanza el estado de un video al siguiente paso."""
        siguiente = {
            "idea": "guion",
            "guion": "audio",
            "audio": "video",
            "video": "listo",
            "listo": "publicado"
        }
        estado_actual = video.get("estado", "idea")
        nuevo_estado = siguiente.get(estado_actual)

        if nuevo_estado:
            actualizar_estado_video(video["id"], nuevo_estado)
            self.seleccionar_canal(video["canal_id"])

    def ver_video_detalle(self, video):
        """Muestra los detalles de un video."""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title(f"Video: {video.get('titulo', 'Sin título')}")
        dialog.geometry("600x500")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(self.root)

        scroll = ctk.CTkScrollableFrame(dialog, fg_color="transparent")
        scroll.pack(fill='both', expand=True, padx=20, pady=20)

        # Título
        ctk.CTkLabel(scroll, text=video.get("titulo", "Sin título"), font=ctk.CTkFont(size=20, weight="bold"), text_color=COLORS["text"]).pack(anchor='w')

        # Estado
        estado = video.get("estado", "idea")
        estado_textos = {"idea": "💡 Idea", "guion": "📝 Guion listo", "audio": "🔊 Audio listo", "video": "🎬 Video listo", "listo": "✅ Listo para publicar", "publicado": "📤 Publicado"}
        ctk.CTkLabel(scroll, text=estado_textos.get(estado, estado), font=ctk.CTkFont(size=14), text_color=COLORS["primary"]).pack(anchor='w', pady=(5, 15))

        # Idea/descripción
        idea = video.get("idea", "")
        if idea:
            ctk.CTkLabel(scroll, text="Descripción:", font=ctk.CTkFont(size=13, weight="bold"), text_color=COLORS["text"]).pack(anchor='w')
            ctk.CTkLabel(scroll, text=idea, font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"], wraplength=550, justify='left').pack(anchor='w', pady=(5, 15))

        # Guion si existe
        guion = video.get("contenido", {}).get("guion", "")
        if guion:
            ctk.CTkLabel(scroll, text="Guion:", font=ctk.CTkFont(size=13, weight="bold"), text_color=COLORS["text"]).pack(anchor='w')
            guion_box = ctk.CTkTextbox(scroll, height=200, fg_color=COLORS["bg_card"], font=ctk.CTkFont(size=11))
            guion_box.pack(fill='x', pady=(5, 15))
            guion_box.insert("1.0", guion)
            guion_box.configure(state="disabled")

        # Metadatos
        metadata = video.get("metadata", {})
        if metadata.get("palabras", 0) > 0:
            ctk.CTkLabel(scroll, text=f"📊 {metadata.get('palabras', 0)} palabras • {metadata.get('duracion_estimada', '')}", font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]).pack(anchor='w')

        # Fechas
        ctk.CTkLabel(scroll, text=f"Creado: {video.get('fecha_creacion', '')[:10]}", font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]).pack(anchor='w', pady=(10, 0))

    def refrescar_historial(self, content, canal):
        """Refresca la pestaña de historial."""
        self.seleccionar_canal(canal["id"])

    def crear_tab_links(self, parent, canal):
        """Crea el contenido de la pestana de links."""
        links = canal.get("links", {})

        content = ctk.CTkFrame(parent, fg_color="transparent")
        content.pack(fill='both', expand=True, padx=15, pady=15)

        # Explicación de la pestaña
        help_frame = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=8)
        help_frame.pack(fill='x', pady=(0, 15))
        help_inner = ctk.CTkFrame(help_frame, fg_color="transparent")
        help_inner.pack(fill='x', padx=12, pady=10)

        ctk.CTkLabel(
            help_inner,
            text="🔗 Accesos rápidos",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=COLORS["cyan"]
        ).pack(anchor='w')

        ctk.CTkLabel(
            help_inner,
            text="Guarda aquí los links que usas frecuentemente para este canal.\nHaz clic en cualquier link para abrirlo directamente.",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=COLORS["text_muted"],
            justify='left'
        ).pack(anchor='w', pady=(3, 0))

        # Links principales
        main_links = [
            ("📺 YouTube Studio", "youtube_studio", links.get("youtube_studio", ""), "El panel de control de tu canal de YouTube"),
            ("🎵 TikTok Creator", "tiktok_creator", links.get("tiktok_creator", ""), "Tu centro de creador de TikTok"),
            ("📁 Carpeta Assets", "carpeta_assets", links.get("carpeta_assets", ""), "Donde guardas imágenes, música, etc."),
            ("📋 Notion/Organización", "notion", links.get("notion", ""), "Tu sistema de organización"),
        ]

        for label, key, url, descripcion in main_links:
            row_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=8)
            row_card.pack(fill='x', pady=4)

            row = ctk.CTkFrame(row_card, fg_color="transparent")
            row.pack(fill='x', padx=12, pady=10)

            # Info del link
            info_frame = ctk.CTkFrame(row, fg_color="transparent")
            info_frame.pack(side='left', fill='x', expand=True)

            ctk.CTkLabel(
                info_frame,
                text=label,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=COLORS["text"]
            ).pack(anchor='w')

            if url:
                link_text = url[:60] + "..." if len(url) > 60 else url
                link_btn = ctk.CTkButton(
                    info_frame,
                    text=f"🔗 {link_text}",
                    command=lambda u=url: self.abrir_link(u),
                    fg_color="transparent",
                    hover_color=COLORS["bg_card_alt"],
                    text_color=COLORS["primary"],
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    corner_radius=4,
                    height=24,
                    anchor='w'
                )
                link_btn.pack(anchor='w')
            else:
                ctk.CTkLabel(
                    info_frame,
                    text=f"⚪ No configurado - {descripcion}",
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text_muted"]
                ).pack(anchor='w')

            ctk.CTkButton(
                row,
                text="✏️ Editar",
                command=lambda k=key, l=label: self.editar_link(canal["id"], k, l),
                fg_color=COLORS["bg_card_alt"],
                hover_color=COLORS["primary"],
                font=ctk.CTkFont(family="Segoe UI", size=11),
                corner_radius=6,
                height=32,
                width=80
            ).pack(side='right')

    def crear_tab_workflow(self, parent, canal):
        """Crea el contenido de la pestana de workflow."""
        workflow = canal.get("workflow", [])

        content = ctk.CTkFrame(parent, fg_color="transparent")
        content.pack(fill='both', expand=True, padx=15, pady=15)

        # Explicación de la pestaña
        help_frame = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=8)
        help_frame.pack(fill='x', pady=(0, 15))
        help_inner = ctk.CTkFrame(help_frame, fg_color="transparent")
        help_inner.pack(fill='x', padx=12, pady=10)

        ctk.CTkLabel(
            help_inner,
            text="⚡ Tu proceso de creación",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=COLORS["warning"]
        ).pack(anchor='w')

        ctk.CTkLabel(
            help_inner,
            text="Estos son los pasos que sigues para crear un video en este canal.\nEn la Fase 3 podrás automatizar este proceso.",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=COLORS["text_muted"],
            justify='left'
        ).pack(anchor='w', pady=(3, 0))

        if not workflow:
            # Estado vacío
            empty_frame = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=10)
            empty_frame.pack(fill='x', pady=20)
            empty_inner = ctk.CTkFrame(empty_frame, fg_color="transparent")
            empty_inner.pack(padx=20, pady=25)

            ctk.CTkLabel(empty_inner, text="🔧", font=ctk.CTkFont(size=32), text_color=COLORS["text_muted"]).pack()
            ctk.CTkLabel(empty_inner, text="Workflow no configurado", font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["text_muted"]).pack(pady=(10, 5))
            ctk.CTkLabel(empty_inner, text="En la Fase 3 podrás definir tu proceso de creación paso a paso\ny automatizar tareas repetitivas.", font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"], justify='center').pack()
            return

        for paso in workflow:
            paso_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=8)
            paso_card.pack(fill='x', pady=4)

            paso_inner = ctk.CTkFrame(paso_card, fg_color="transparent")
            paso_inner.pack(fill='x', padx=12, pady=8)

            # Numero de paso
            ctk.CTkLabel(
                paso_inner,
                text=f"{paso.get('paso', '?')}",
                font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                text_color=COLORS["primary"],
                width=30
            ).pack(side='left')

            # Nombre del paso
            ctk.CTkLabel(
                paso_inner,
                text=paso.get("nombre", "Sin nombre"),
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=COLORS["text"]
            ).pack(side='left', padx=(5, 15))

            # Modulo
            ctk.CTkLabel(
                paso_inner,
                text=f"Modulo: {paso.get('modulo', 'N/A')}",
                font=ctk.CTkFont(family="Segoe UI", size=11),
                text_color=COLORS["text_secondary"]
            ).pack(side='left')

            # Prompt si existe
            if paso.get("prompt_guardado"):
                ctk.CTkLabel(
                    paso_inner,
                    text=f"Prompt: {paso.get('prompt_guardado')}",
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["cyan"]
                ).pack(side='right')

    def crear_tab_prompts(self, parent, canal):
        """Crea el contenido de la pestana de prompts."""
        prompts = canal.get("prompts_guardados", {})

        content = ctk.CTkFrame(parent, fg_color="transparent")
        content.pack(fill='both', expand=True, padx=15, pady=15)

        # Explicación de la pestaña
        help_frame = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=8)
        help_frame.pack(fill='x', pady=(0, 15))
        help_inner = ctk.CTkFrame(help_frame, fg_color="transparent")
        help_inner.pack(fill='x', padx=12, pady=10)

        ctk.CTkLabel(
            help_inner,
            text="💬 Prompts guardados",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=COLORS["pink"]
        ).pack(anchor='w')

        ctk.CTkLabel(
            help_inner,
            text="Guarda aquí los prompts que funcionan bien para este canal.\nAsí no tendrás que escribirlos cada vez que generes guiones, imágenes, etc.",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=COLORS["text_muted"],
            justify='left'
        ).pack(anchor='w', pady=(3, 0))

        # Boton para anadir nuevo prompt
        ctk.CTkButton(
            content,
            text="+ Guardar nuevo prompt",
            command=lambda: self.crear_prompt(canal["id"]),
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            corner_radius=8,
            height=38,
            width=180
        ).pack(anchor='w', pady=(0, 15))

        # Verificar si hay prompts
        prompts_validos = {k: v for k, v in prompts.items() if v}
        if not prompts_validos:
            # Estado vacío
            empty_frame = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=10)
            empty_frame.pack(fill='x', pady=10)
            empty_inner = ctk.CTkFrame(empty_frame, fg_color="transparent")
            empty_inner.pack(padx=20, pady=25)

            ctk.CTkLabel(empty_inner, text="💡", font=ctk.CTkFont(size=32), text_color=COLORS["text_muted"]).pack()
            ctk.CTkLabel(empty_inner, text="No tienes prompts guardados", font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["text_muted"]).pack(pady=(10, 5))
            ctk.CTkLabel(empty_inner, text="Cuando encuentres un prompt que funcione bien para\ngenerar guiones, imágenes o lo que sea, guárdalo aquí.\n\nEjemplos: 'Prompt para guiones', 'Estilo de miniaturas', etc.", font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"], justify='center').pack()
            return

        # Lista de prompts
        for nombre, contenido in prompts.items():
            if not contenido:
                continue

            prompt_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=8)
            prompt_card.pack(fill='x', pady=4)

            prompt_inner = ctk.CTkFrame(prompt_card, fg_color="transparent")
            prompt_inner.pack(fill='x', padx=12, pady=10)

            ctk.CTkLabel(
                prompt_inner,
                text=nombre,
                font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                text_color=COLORS["primary"]
            ).pack(anchor='w')

            # Preview del contenido
            preview = contenido[:150] + "..." if len(contenido) > 150 else contenido
            ctk.CTkLabel(
                prompt_inner,
                text=preview,
                font=ctk.CTkFont(family="Segoe UI", size=11),
                text_color=COLORS["text_secondary"],
                wraplength=500
            ).pack(anchor='w', pady=(5, 0))

            # Botones
            btn_frame = ctk.CTkFrame(prompt_inner, fg_color="transparent")
            btn_frame.pack(anchor='e', pady=(5, 0))

            ctk.CTkButton(
                btn_frame,
                text="Copiar",
                command=lambda c=contenido: self.copiar_al_clipboard(c),
                fg_color=COLORS["bg_card_alt"],
                hover_color=COLORS["bg_light"],
                font=ctk.CTkFont(family="Segoe UI", size=10),
                corner_radius=4,
                height=26,
                width=60
            ).pack(side='left', padx=2)

            ctk.CTkButton(
                btn_frame,
                text="Editar",
                command=lambda n=nombre, c=contenido: self.editar_prompt(canal["id"], n, c),
                fg_color=COLORS["bg_card_alt"],
                hover_color=COLORS["bg_light"],
                font=ctk.CTkFont(family="Segoe UI", size=10),
                corner_radius=4,
                height=26,
                width=60
            ).pack(side='left', padx=2)

    # ═══════════════════════════════════════════════════════════════════════════════
    # ACCIONES
    # ═══════════════════════════════════════════════════════════════════════════════

    def crear_nuevo_canal(self):
        """Wizard guiado para crear un nuevo canal."""
        # Crear ventana de wizard
        wizard = ctk.CTkToplevel(self.root)
        wizard.title("Crear Nuevo Canal")
        wizard.geometry("550x650")
        wizard.configure(fg_color=COLORS["bg_dark"])
        wizard.transient(self.root)
        wizard.grab_set()

        # Centrar ventana
        wizard.update_idletasks()
        x = (wizard.winfo_screenwidth() // 2) - (550 // 2)
        y = (wizard.winfo_screenheight() // 2) - (650 // 2)
        wizard.geometry(f"+{x}+{y}")

        # Scroll container
        scroll = ctk.CTkScrollableFrame(wizard, fg_color="transparent")
        scroll.pack(fill='both', expand=True, padx=25, pady=20)

        # Header
        ctk.CTkLabel(
            scroll,
            text="Crear Nuevo Canal",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=COLORS["primary"]
        ).pack(anchor='w')

        ctk.CTkLabel(
            scroll,
            text="Completa los datos de tu canal. No te preocupes, podrás\nmodificarlo todo después.",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS["text_muted"],
            justify='left'
        ).pack(anchor='w', pady=(5, 25))

        # === PASO 1: Nombre ===
        paso1 = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        paso1.pack(fill='x', pady=8)
        paso1_inner = ctk.CTkFrame(paso1, fg_color="transparent")
        paso1_inner.pack(fill='x', padx=20, pady=15)

        ctk.CTkLabel(paso1_inner, text="1. ¿Cómo se llama tu canal?", font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["text"]).pack(anchor='w')
        ctk.CTkLabel(paso1_inner, text="El nombre con el que identificarás este canal en STUD.I.A", font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]).pack(anchor='w', pady=(2, 10))

        nombre_entry = ctk.CTkEntry(paso1_inner, placeholder_text="Ej: Mi Canal de Finanzas", height=42, fg_color=COLORS["bg_input"], border_color=COLORS["primary"], font=ctk.CTkFont(size=13))
        nombre_entry.pack(fill='x')

        # === PASO 2: Nicho ===
        paso2 = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        paso2.pack(fill='x', pady=8)
        paso2_inner = ctk.CTkFrame(paso2, fg_color="transparent")
        paso2_inner.pack(fill='x', padx=20, pady=15)

        ctk.CTkLabel(paso2_inner, text="2. ¿De qué nicho es?", font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["text"]).pack(anchor='w')
        ctk.CTkLabel(paso2_inner, text="Esto ayuda a organizar tus canales y personalizar sugerencias", font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]).pack(anchor='w', pady=(2, 10))

        nichos_comunes = ["Finanzas", "Gaming", "Tecnología", "Entretenimiento", "Educación", "Fitness", "Cocina", "Viajes", "Motivación", "Curiosidades", "Otro"]
        nicho_var = ctk.StringVar(value="Entretenimiento")

        nicho_menu = ctk.CTkOptionMenu(
            paso2_inner,
            variable=nicho_var,
            values=nichos_comunes,
            fg_color=COLORS["bg_input"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            font=ctk.CTkFont(size=13),
            height=42,
            width=250
        )
        nicho_menu.pack(anchor='w')

        # === PASO 3: Buffer ===
        paso3 = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        paso3.pack(fill='x', pady=8)
        paso3_inner = ctk.CTkFrame(paso3, fg_color="transparent")
        paso3_inner.pack(fill='x', padx=20, pady=15)

        ctk.CTkLabel(paso3_inner, text="3. ¿Cuántos videos quieres tener siempre listos?", font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["text"]).pack(anchor='w')
        ctk.CTkLabel(paso3_inner, text="Te avisaremos cuando tengas menos videos de este número.\nAsí nunca te quedarás sin contenido para publicar.", font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"], justify='left').pack(anchor='w', pady=(2, 10))

        buffer_frame = ctk.CTkFrame(paso3_inner, fg_color="transparent")
        buffer_frame.pack(fill='x')

        buffer_var = ctk.IntVar(value=7)

        ctk.CTkLabel(buffer_frame, text="Mínimo de videos listos:", font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"]).pack(side='left')

        buffer_slider = ctk.CTkSlider(
            buffer_frame,
            from_=3,
            to=30,
            number_of_steps=27,
            variable=buffer_var,
            fg_color=COLORS["bg_input"],
            progress_color=COLORS["primary"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            width=200
        )
        buffer_slider.pack(side='left', padx=15)

        buffer_label = ctk.CTkLabel(buffer_frame, text="7 videos", font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["success"])
        buffer_label.pack(side='left')

        def actualizar_buffer_label(value):
            buffer_label.configure(text=f"{int(value)} videos")

        buffer_slider.configure(command=actualizar_buffer_label)

        # === PASO 4: Plataforma (opcional) ===
        paso4 = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=12)
        paso4.pack(fill='x', pady=8)
        paso4_inner = ctk.CTkFrame(paso4, fg_color="transparent")
        paso4_inner.pack(fill='x', padx=20, pady=15)

        ctk.CTkLabel(paso4_inner, text="4. ¿Dónde publicas? (opcional)", font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["text"]).pack(anchor='w')
        ctk.CTkLabel(paso4_inner, text="Selecciona las plataformas donde subes contenido", font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]).pack(anchor='w', pady=(2, 10))

        plataformas_frame = ctk.CTkFrame(paso4_inner, fg_color="transparent")
        plataformas_frame.pack(fill='x')

        plat_yt = ctk.CTkCheckBox(plataformas_frame, text="YouTube", font=ctk.CTkFont(size=12), fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"])
        plat_yt.pack(side='left', padx=(0, 15))
        plat_yt.select()

        plat_tk = ctk.CTkCheckBox(plataformas_frame, text="TikTok", font=ctk.CTkFont(size=12), fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"])
        plat_tk.pack(side='left', padx=(0, 15))

        plat_ig = ctk.CTkCheckBox(plataformas_frame, text="Instagram", font=ctk.CTkFont(size=12), fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"])
        plat_ig.pack(side='left')

        # Botones
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill='x', pady=(25, 10))

        def cancelar():
            wizard.destroy()

        def crear():
            nombre = nombre_entry.get().strip()
            if not nombre:
                messagebox.showwarning("Atención", "Escribe un nombre para tu canal", parent=wizard)
                return

            nicho = nicho_var.get()
            buffer_min = buffer_var.get()

            # Crear canal
            canal = crear_canal(nombre, nicho)

            # Actualizar buffer mínimo
            if canal:
                actualizar_canal(canal["id"], {"config": {"buffer_minimo": buffer_min}})

            wizard.destroy()
            messagebox.showinfo("¡Canal creado!", f"Tu canal '{nombre}' está listo.\n\nAhora puedes configurar sus links y empezar a crear contenido.")
            self.refrescar_canales()
            self.seleccionar_canal(canal["id"])

        ctk.CTkButton(
            btn_frame,
            text="Cancelar",
            command=cancelar,
            fg_color=COLORS["bg_card"],
            hover_color=COLORS["bg_card_alt"],
            font=ctk.CTkFont(size=13),
            corner_radius=8,
            height=45,
            width=120
        ).pack(side='left')

        ctk.CTkButton(
            btn_frame,
            text="CREAR CANAL",
            command=crear,
            fg_color=COLORS["success"],
            hover_color=COLORS["success_hover"],
            font=ctk.CTkFont(size=14, weight="bold"),
            corner_radius=8,
            height=45,
            width=180
        ).pack(side='right')

    def editar_canal(self, canal_id):
        """Abre dialogo para editar el canal."""
        canal = obtener_canal(canal_id)
        if not canal:
            return

        dialog = ctk.CTkInputDialog(
            text=f"Nuevo nombre (actual: {canal.get('nombre')}):",
            title="Editar Canal"
        )
        nuevo_nombre = dialog.get_input()

        if nuevo_nombre:
            actualizar_canal(canal_id, {"nombre": nuevo_nombre})
            self.refrescar_canales()
            self.seleccionar_canal(canal_id)

    def clonar_canal_dialog(self, canal_id):
        """Dialogo para clonar un canal."""
        canal = obtener_canal(canal_id)
        if not canal:
            return

        dialog = ctk.CTkInputDialog(
            text=f"Nombre para el clon de '{canal.get('nombre')}':",
            title="Clonar Canal"
        )
        nuevo_nombre = dialog.get_input()

        if not nuevo_nombre:
            return

        nuevo_canal = clonar_canal(canal_id, nuevo_nombre)
        if nuevo_canal:
            messagebox.showinfo("Exito", f"Canal clonado como '{nuevo_nombre}'")
            self.refrescar_canales()
            self.seleccionar_canal(nuevo_canal["id"])

    def eliminar_canal_dialog(self, canal_id):
        """Dialogo para eliminar un canal."""
        canal = obtener_canal(canal_id)
        if not canal:
            return

        if messagebox.askyesno("Confirmar", f"Eliminar canal '{canal.get('nombre')}'?\n\nEsta accion no se puede deshacer."):
            eliminar_canal(canal_id)
            self.canal_actual_id = None
            self.refrescar_canales()
            self.mostrar_sin_seleccion()

    def modificar_buffer(self, canal_id, cantidad):
        """Modifica el buffer de un canal."""
        if cantidad > 0:
            incrementar_buffer(canal_id, cantidad)
        else:
            decrementar_buffer(canal_id, abs(cantidad))

        self.refrescar_canales()
        self.seleccionar_canal(canal_id)

    def editar_stats(self, canal_id):
        """Dialogo para editar stats del canal."""
        canal = obtener_canal(canal_id)
        if not canal:
            return

        stats = canal.get("stats", {})

        dialog = ctk.CTkInputDialog(
            text=f"Ingresos del mes (actual: {stats.get('ingresos_mes', 0)}):",
            title="Editar Stats"
        )
        ingresos = dialog.get_input()

        if ingresos:
            try:
                actualizar_stats(canal_id, {"ingresos_mes": float(ingresos)})
            except ValueError:
                pass

        dialog2 = ctk.CTkInputDialog(
            text=f"Horas invertidas (actual: {stats.get('horas_invertidas_mes', 0)}):",
            title="Editar Stats"
        )
        horas = dialog2.get_input()

        if horas:
            try:
                actualizar_stats(canal_id, {"horas_invertidas_mes": float(horas)})
            except ValueError:
                pass

        self.seleccionar_canal(canal_id)

    def editar_link(self, canal_id, key, label):
        """Dialogo para editar un link."""
        from shared.canales_data import actualizar_link

        dialog = ctk.CTkInputDialog(
            text=f"URL para {label}:",
            title="Editar Link"
        )
        url = dialog.get_input()

        if url is not None:
            actualizar_link(canal_id, key, url)
            self.seleccionar_canal(canal_id)

    def crear_prompt(self, canal_id):
        """Dialogo guiado para crear un nuevo prompt."""
        # Crear ventana
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Guardar Prompt")
        dialog.geometry("600x500")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        # Centrar
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (dialog.winfo_screenheight() // 2) - (500 // 2)
        dialog.geometry(f"+{x}+{y}")

        content = ctk.CTkFrame(dialog, fg_color="transparent")
        content.pack(fill='both', expand=True, padx=25, pady=20)

        # Header
        ctk.CTkLabel(
            content,
            text="💬 Guardar Prompt",
            font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"),
            text_color=COLORS["primary"]
        ).pack(anchor='w')

        ctk.CTkLabel(
            content,
            text="Guarda un prompt que te funcione bien para usarlo después",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS["text_muted"]
        ).pack(anchor='w', pady=(5, 20))

        # Nombre
        ctk.CTkLabel(content, text="Nombre del prompt", font=ctk.CTkFont(size=13, weight="bold"), text_color=COLORS["text"]).pack(anchor='w')
        ctk.CTkLabel(content, text="Un nombre corto para identificarlo (ej: 'Guion storytelling', 'Miniatura gaming')", font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]).pack(anchor='w', pady=(2, 8))

        nombre_entry = ctk.CTkEntry(content, placeholder_text="Ej: Prompt para guiones de finanzas", height=40, fg_color=COLORS["bg_input"], font=ctk.CTkFont(size=12))
        nombre_entry.pack(fill='x', pady=(0, 15))

        # Contenido
        ctk.CTkLabel(content, text="Contenido del prompt", font=ctk.CTkFont(size=13, weight="bold"), text_color=COLORS["text"]).pack(anchor='w')
        ctk.CTkLabel(content, text="Pega aquí el prompt completo que quieres guardar", font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]).pack(anchor='w', pady=(2, 8))

        contenido_text = ctk.CTkTextbox(content, height=180, fg_color=COLORS["bg_input"], font=ctk.CTkFont(size=12), wrap='word')
        contenido_text.pack(fill='x', pady=(0, 20))

        # Botones
        btn_frame = ctk.CTkFrame(content, fg_color="transparent")
        btn_frame.pack(fill='x')

        def cancelar():
            dialog.destroy()

        def guardar():
            nombre = nombre_entry.get().strip()
            contenido = contenido_text.get("1.0", "end-1c").strip()

            if not nombre:
                messagebox.showwarning("Atención", "Escribe un nombre para el prompt", parent=dialog)
                return
            if not contenido:
                messagebox.showwarning("Atención", "Escribe el contenido del prompt", parent=dialog)
                return

            guardar_prompt(canal_id, nombre, contenido)
            dialog.destroy()
            messagebox.showinfo("Guardado", f"Prompt '{nombre}' guardado correctamente")
            self.seleccionar_canal(canal_id)

        ctk.CTkButton(btn_frame, text="Cancelar", command=cancelar, fg_color=COLORS["bg_card"], hover_color=COLORS["bg_card_alt"], font=ctk.CTkFont(size=12), height=40, width=100).pack(side='left')
        ctk.CTkButton(btn_frame, text="GUARDAR PROMPT", command=guardar, fg_color=COLORS["success"], hover_color=COLORS["success_hover"], font=ctk.CTkFont(size=13, weight="bold"), height=40, width=160).pack(side='right')

    def editar_prompt(self, canal_id, nombre, contenido_actual):
        """Dialogo para editar un prompt."""
        dialog = ctk.CTkInputDialog(
            text=f"Editar prompt '{nombre}':",
            title="Editar Prompt"
        )
        nuevo_contenido = dialog.get_input()

        if nuevo_contenido:
            guardar_prompt(canal_id, nombre, nuevo_contenido)
            self.seleccionar_canal(canal_id)

    def abrir_link(self, url):
        """Abre un link en el navegador o explorador."""
        if url.startswith("http"):
            webbrowser.open(url)
        else:
            # Asumir que es una ruta local
            import os
            if os.path.exists(url):
                os.startfile(url)
            else:
                messagebox.showwarning("Aviso", f"Ruta no encontrada: {url}")

    def copiar_al_clipboard(self, texto):
        """Copia texto al clipboard."""
        self.root.clipboard_clear()
        self.root.clipboard_append(texto)
        messagebox.showinfo("Copiado", "Texto copiado al portapapeles")

    def iniciar_pipeline(self, canal_id):
        """Inicia el pipeline de creacion de video."""
        # TODO: Implementar en Fase 3
        messagebox.showinfo("Pipeline", "El pipeline de creacion se implementara en la Fase 3.\n\nPor ahora, usa los modulos individuales.")

    def mostrar_rentabilidad(self):
        """Muestra el dashboard de rentabilidad."""
        if not CANALES_DISPONIBLE:
            return

        resumen = obtener_resumen_rentabilidad()

        # Crear ventana de rentabilidad
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Rentabilidad - STUD.I.A")
        dialog.geometry("700x500")
        dialog.configure(fg_color=COLORS["bg_dark"])

        # Header
        ctk.CTkLabel(
            dialog,
            text="RENTABILIDAD",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=COLORS["warning"]
        ).pack(pady=(20, 5))

        # Resumen
        resumen_frame = ctk.CTkFrame(dialog, fg_color=COLORS["bg_card"], corner_radius=10)
        resumen_frame.pack(fill='x', padx=20, pady=10)

        resumen_inner = ctk.CTkFrame(resumen_frame, fg_color="transparent")
        resumen_inner.pack(fill='x', padx=20, pady=15)

        ctk.CTkLabel(
            resumen_inner,
            text=f"Total: {resumen['total_ingresos']:.2f} | Horas: {resumen['total_horas']:.1f}h | ROI: {resumen['roi_promedio']:.2f}/hora",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=COLORS["text"]
        ).pack()

        # Tabla de canales
        tabla_frame = ctk.CTkScrollableFrame(dialog, fg_color="transparent")
        tabla_frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Headers
        header_frame = ctk.CTkFrame(tabla_frame, fg_color=COLORS["bg_card_alt"], corner_radius=5)
        header_frame.pack(fill='x', pady=(0, 5))

        headers = ["Canal", "Ingresos", "Horas", "ROI/h", "Estado"]
        for h in headers:
            ctk.CTkLabel(
                header_frame,
                text=h,
                font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                text_color=COLORS["text_muted"],
                width=120
            ).pack(side='left', padx=5, pady=5)

        # Filas
        for det in resumen["detalles"]:
            row = ctk.CTkFrame(tabla_frame, fg_color=COLORS["bg_card"], corner_radius=5)
            row.pack(fill='x', pady=2)

            estado_color = {
                "ESCALAR": COLORS["success"],
                "MANTENER": COLORS["warning"],
                "EVALUAR": COLORS["error"]
            }.get(det["estado"], COLORS["text"])

            values = [
                det["canal_nombre"],
                f"{det['ingresos_mes']:.2f}",
                f"{det['horas_mes']:.1f}h",
                f"{det['roi_hora']:.2f}",
                det["estado"]
            ]

            for i, v in enumerate(values):
                color = estado_color if i == 4 else COLORS["text"]
                ctk.CTkLabel(
                    row,
                    text=v,
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=color,
                    width=120
                ).pack(side='left', padx=5, pady=8)


# ═══════════════════════════════════════════════════════════════════════════════
# STANDALONE
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Ejecuta el hub de canales de forma standalone."""
    root = ctk.CTk()
    root.title("STUD.I.A - Hub de Canales")
    root.geometry("1400x900")

    app = CanalHubApp(root)

    root.mainloop()


if __name__ == "__main__":
    main()
