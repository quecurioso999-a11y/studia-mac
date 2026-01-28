"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                     COMPRESOR DE IMÁGENES - STUD.I.A                          ║
║         Comprime imágenes a menos de 2MB manteniendo la mejor calidad         ║
║                          MÓDULO STUD.I.A ULTIMATE                             ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
import os
import threading
from pathlib import Path
import sys

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN VISUAL - ALTO CONTRASTE + GUÍA VISUAL
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    # Fondos - Más diferenciados
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f12",
    "bg_light": "#18181b",
    "bg_card": "#1e1e23",
    "bg_card_alt": "#252530",
    "bg_input": "#0c0c0f",
    "bg_hover": "#2d2d35",
    
    # Acento principal - Azul vibrante
    "primary": "#3B82F6",
    "primary_hover": "#60A5FA",
    "primary_dim": "#1e3a5f",
    
    # Colores de estado - MUY VIBRANTES para que destaquen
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
    "purple_dim": "#4c1d95",
    
    # Textos - MÁXIMO CONTRASTE
    "text": "#FFFFFF",
    "text_bright": "#FFFFFF",
    "text_secondary": "#F1F5F9",
    "text_muted": "#CBD5E1",
    "text_dim": "#94A3B8",
    "text_placeholder": "#64748B",
    
    # Bordes - Más visibles
    "border": "#3f3f46",
    "border_light": "#52525b",
    "border_accent": "#4f46e5",
}

# Fuentes - GRANDES Y LEGIBLES
FONTS = {
    "title": ("Segoe UI", 26, "bold"),
    "subtitle": ("Segoe UI", 18, "bold"),
    "heading": ("Segoe UI", 15, "bold"),
    "body": ("Segoe UI", 14),
    "body_bold": ("Segoe UI", 14, "bold"),
    "small": ("Segoe UI", 13),
    "tiny": ("Segoe UI", 12),
    "mono": ("Consolas", 13),
    "mono_small": ("Consolas", 12),
}

# Importar sistema compartido (opcional)
sys.path.insert(0, str(Path(__file__).parent.parent))
try:
    from shared.theme import THEME, FONTS as SHARED_FONTS
    STANDALONE = False
except ImportError:
    STANDALONE = True

VERSION = "2.0.0"

# ═══════════════════════════════════════════════════════════════════════════════
# DATOS DE REFERENCIA - TAMAÑOS RECOMENDADOS
# ═══════════════════════════════════════════════════════════════════════════════

TAMANOS_PLATAFORMAS = {
    "youtube_thumbnail": {"nombre": "YouTube Thumbnail", "max_mb": 2.0, "dimensiones": "1280x720"},
    "instagram_feed": {"nombre": "Instagram Feed", "max_mb": 8.0, "dimensiones": "1080x1080"},
    "twitter": {"nombre": "Twitter/X", "max_mb": 5.0, "dimensiones": "1200x675"},
    "web_optimizada": {"nombre": "Web Optimizada", "max_mb": 0.5, "dimensiones": "Varia"},
    "email": {"nombre": "Email Marketing", "max_mb": 0.3, "dimensiones": "600px ancho"},
    "whatsapp": {"nombre": "WhatsApp Status", "max_mb": 0.5, "dimensiones": "1080x1920"},
}


# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class CompresorImagenes:
    """Interfaz gráfica del módulo - Guía Visual Completa."""
    
    def __init__(self, root, embedded=False, parent_frame=None):
        """
        Args:
            root: Ventana principal o root de Tk
            embedded: Si está embebido en STUD.I.A ULTIMATE
            parent_frame: Frame padre si está embebido
        """
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame
        
        # Estado
        self.archivos = []
        self.carpeta_salida = tk.StringVar(value="")
        self.tamano_objetivo = tk.DoubleVar(value=2.0)
        self.procesando = False
        
        if not embedded:
            ctk.set_appearance_mode("dark")
            self.root.title(f"🖼️ Compresor de Imágenes v{VERSION}")
            self.root.geometry("1100x800")
            self.root.configure(fg_color=COLORS["bg_dark"])
            self.root.resizable(True, True)
        
        # Frame principal
        if embedded and parent_frame:
            self.main_frame = parent_frame
        else:
            self.main_frame = ctk.CTkFrame(root, fg_color=COLORS["bg_dark"])
            self.main_frame.pack(fill="both", expand=True)
        
        self._crear_interfaz()
    
    def _crear_interfaz(self):
        """Crea la interfaz principal con guía visual."""
        # Header con título y versión
        header = ctk.CTkFrame(self.main_frame, fg_color="transparent", height=70)
        header.pack(fill="x", padx=30, pady=(20, 10))
        header.pack_propagate(False)
        
        # Título grande y claro
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", fill="y")
        
        ctk.CTkLabel(
            title_frame, 
            text="🖼️ Compresor de Imágenes", 
            font=FONTS["title"], 
            text_color=COLORS["text"]
        ).pack(side="left", anchor="w")
        
        # Badge de versión
        version_badge = ctk.CTkFrame(title_frame, fg_color=COLORS["primary_dim"], corner_radius=6)
        version_badge.pack(side="left", padx=(15, 0), pady=8)
        ctk.CTkLabel(
            version_badge, 
            text=f"v{VERSION}", 
            font=FONTS["tiny"], 
            text_color=COLORS["primary"]
        ).pack(padx=10, pady=4)
        
        # Indicador de flujo con números grandes
        flow_frame = ctk.CTkFrame(header, fg_color=COLORS["bg_card"], corner_radius=12)
        flow_frame.pack(side="right", pady=10)
        flow_inner = ctk.CTkFrame(flow_frame, fg_color="transparent")
        flow_inner.pack(padx=20, pady=12)
        
        steps = [
            ("1", "Seleccionar", COLORS["info"]), 
            ("2", "Configurar", COLORS["warning"]), 
            ("3", "Comprimir", COLORS["success"])
        ]
        
        for i, (num, label, color) in enumerate(steps):
            step_frame = ctk.CTkFrame(flow_inner, fg_color="transparent")
            step_frame.pack(side="left", padx=(0, 20) if i < 2 else 0)
            
            # Círculo con número
            circle = ctk.CTkFrame(step_frame, width=32, height=32, corner_radius=16, fg_color=color)
            circle.pack(side="left", padx=(0, 8))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=num, font=FONTS["body_bold"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
            
            ctk.CTkLabel(step_frame, text=label, font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
            
            if i < 2:
                ctk.CTkLabel(flow_inner, text="→", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=10)
        
        # Tabview
        self.tabview = ctk.CTkTabview(
            self.main_frame,
            fg_color=COLORS["bg_dark"],
            segmented_button_fg_color=COLORS["bg_medium"],
            segmented_button_selected_color=COLORS["primary"],
            segmented_button_selected_hover_color=COLORS["primary_hover"],
            segmented_button_unselected_color=COLORS["bg_light"],
            segmented_button_unselected_hover_color=COLORS["bg_hover"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"]
        )
        self.tabview.pack(fill="both", expand=True, padx=30, pady=(10, 20))
        
        # Tabs
        self.tabview.add("Empezar")
        self.tabview.add("Comprimir")
        
        self._crear_tab_empezar()
        self._crear_tab_comprimir()
    
    def _crear_seccion(self, parent, numero, titulo, descripcion, color=None):
        """Crea una sección/card con número de paso - ALTO CONTRASTE."""
        color = color or COLORS["primary"]
        
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        
        # Header de la card
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 12))
        
        # Número en círculo con color vibrante
        if numero:
            circle = ctk.CTkFrame(header, width=42, height=42, corner_radius=21, fg_color=color)
            circle.pack(side="left", padx=(0, 16))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=str(numero), font=("Segoe UI", 18, "bold"), text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
        
        # Título y descripción - TEXTO BLANCO BRILLANTE
        text_frame = ctk.CTkFrame(header, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(text_frame, text=titulo, font=FONTS["subtitle"], text_color="#FFFFFF", anchor="w").pack(fill="x")
        if descripcion:
            ctk.CTkLabel(text_frame, text=descripcion, font=FONTS["body"], text_color=COLORS["text_secondary"], anchor="w").pack(fill="x", pady=(6, 0))
        
        return card
    
    def _crear_boton_accion(self, parent, texto, comando, principal=True, icono=None):
        """Crea un botón de acción GRANDE y VISIBLE."""
        if principal:
            btn = ctk.CTkButton(
                parent,
                text=f"{icono}  {texto}" if icono else texto,
                font=FONTS["body_bold"],
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                corner_radius=12,
                height=48,
                width=200,
                command=comando
            )
        else:
            btn = ctk.CTkButton(
                parent,
                text=f"{icono}  {texto}" if icono else texto,
                font=FONTS["body"],
                fg_color=COLORS["bg_light"],
                hover_color=COLORS["bg_hover"],
                border_width=1,
                border_color=COLORS["border"],
                corner_radius=10,
                height=48,
                width=160,
                command=comando
            )
        return btn
    
    def _crear_tip(self, parent, texto, tipo="info"):
        """Crea un tip/aviso visual MUY VISIBLE."""
        colores = {
            "info": (COLORS["info_light"], COLORS["info_dim"]),
            "success": (COLORS["success_light"], COLORS["success_dim"]),
            "warning": (COLORS["warning_light"], COLORS["warning_dim"]),
        }
        fg, bg = colores.get(tipo, colores["info"])
        
        tip_frame = ctk.CTkFrame(parent, fg_color=bg, corner_radius=12, border_width=1, border_color=fg)
        ctk.CTkLabel(
            tip_frame, 
            text=f"💡 {texto}", 
            font=FONTS["body"], 
            text_color=fg,
            wraplength=700
        ).pack(padx=20, pady=14, anchor="w")
        
        return tip_frame
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB EMPEZAR - GUÍA COMPLETA PARA PRINCIPIANTES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_empezar(self):
        """Tab de inicio con guía clara y ALTO CONTRASTE."""
        tab = self.tabview.tab("Empezar")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título principal GRANDE
        ctk.CTkLabel(
            scroll, 
            text="🚀 ¿Primera vez? Sigue estos pasos", 
            font=("Segoe UI", 28, "bold"), 
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(10, 8))
        
        ctk.CTkLabel(
            scroll, 
            text="Este módulo comprime tus imágenes al tamaño que necesites, manteniendo la mejor calidad posible.", 
            font=FONTS["body"], 
            text_color=COLORS["text_secondary"],
            wraplength=900
        ).pack(anchor="w", pady=(0, 24))
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 1: ¿Qué es y para qué sirve? - Con color cyan
        # ═══════════════════════════════════════════════════════════════
        card1 = self._crear_seccion(
            scroll, None, 
            "🤔 ¿Qué es y para qué sirve?", 
            "Entiende cuándo necesitas comprimir tus imágenes", 
            COLORS["info"]
        )
        card1.pack(fill="x", pady=(0, 16))
        
        content1 = ctk.CTkFrame(card1, fg_color="transparent")
        content1.pack(fill="x", padx=24, pady=(0, 24))
        
        ctk.CTkLabel(
            content1, 
            text="La compresión reduce el peso de tus archivos sin perder calidad visible.", 
            font=FONTS["body"], 
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(0, 16))
        
        # Ejemplo visual con fondo diferenciado
        ejemplo = ctk.CTkFrame(content1, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["info"])
        ejemplo.pack(fill="x", pady=(0, 16))
        ej_inner = ctk.CTkFrame(ejemplo, fg_color="transparent")
        ej_inner.pack(fill="x", padx=24, pady=20)
        
        ctk.CTkLabel(ej_inner, text="📝 EJEMPLO PRÁCTICO", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(anchor="w")
        ctk.CTkLabel(ej_inner, text="Quieres subir una miniatura a YouTube pero pesa 8MB", font=FONTS["heading"], text_color="#FFFFFF").pack(anchor="w", pady=(10, 16))
        
        pasos_ejemplo = [
            ("❌", "YouTube límite: 2MB - tu imagen NO se puede subir", COLORS["error_light"]),
            ("✅", "Comprimes a 1.8MB - ahora SÍ puedes subirla", COLORS["success_light"]),
            ("👀", "Visualmente se ve IGUAL - nadie nota la diferencia", COLORS["info_light"]),
        ]
        
        for icono, texto, color in pasos_ejemplo:
            row = ctk.CTkFrame(ej_inner, fg_color="transparent")
            row.pack(fill="x", pady=4)
            ctk.CTkLabel(row, text=icono, font=FONTS["body_bold"], text_color=color, width=35).pack(side="left")
            ctk.CTkLabel(row, text=texto, font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(side="left")
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 2: ¿Cuándo usar este módulo? - Con color verde
        # ═══════════════════════════════════════════════════════════════
        card2 = self._crear_seccion(
            scroll, None, 
            "✅ ¿Cuándo usar este módulo?", 
            "Situaciones donde la compresión te va a salvar", 
            COLORS["success"]
        )
        card2.pack(fill="x", pady=(0, 16))
        
        content2 = ctk.CTkFrame(card2, fg_color="transparent")
        content2.pack(fill="x", padx=24, pady=(0, 24))
        
        casos_uso = [
            ("🎬 YouTube Thumbnails", "Límite 2MB - tus miniaturas deben ser ligeras", COLORS["success"]),
            ("📱 Redes Sociales", "Imágenes pesadas = carga lenta = menos engagement", COLORS["success"]),
            ("📧 Email Marketing", "Emails con imágenes pesadas van a SPAM", COLORS["success"]),
            ("🌐 Páginas Web", "Imágenes optimizadas = web más rápida = mejor SEO", COLORS["success"]),
            ("💬 WhatsApp/Telegram", "Compartir imágenes sin consumir datos", COLORS["success"]),
        ]
        
        for titulo_caso, desc, color in casos_uso:
            caso_frame = ctk.CTkFrame(content2, fg_color=COLORS["success_dim"], corner_radius=10, border_width=1, border_color=COLORS["success"])
            caso_frame.pack(fill="x", pady=5)
            caso_inner = ctk.CTkFrame(caso_frame, fg_color="transparent")
            caso_inner.pack(fill="x", padx=16, pady=12)
            ctk.CTkLabel(caso_inner, text=titulo_caso, font=FONTS["body_bold"], text_color=COLORS["success_light"]).pack(anchor="w")
            ctk.CTkLabel(caso_inner, text=desc, font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(4, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 3: Flujo de trabajo - Pasos numerados
        # ═══════════════════════════════════════════════════════════════
        card3 = self._crear_seccion(
            scroll, None, 
            "📋 Flujo de trabajo paso a paso", 
            "Sigue estos pasos para comprimir tus imágenes", 
            COLORS["primary"]
        )
        card3.pack(fill="x", pady=(0, 16))
        
        content3 = ctk.CTkFrame(card3, fg_color="transparent")
        content3.pack(fill="x", padx=24, pady=(0, 24))
        
        pasos_workflow = [
            ("1", "Selecciona tus imágenes", "Puedes elegir archivos individuales o una carpeta entera con imágenes", COLORS["info"]),
            ("2", "Elige el tamaño objetivo", "Usa los presets rápidos (500KB, 1MB, 2MB) o escribe un valor personalizado", COLORS["warning"]),
            ("3", "Opcional: Elige carpeta de salida", "Por defecto se guardan junto a las originales con sufijo '_compressed'", COLORS["purple"]),
            ("4", "Haz clic en COMPRIMIR", "El sistema ajusta calidad y dimensiones automáticamente para lograr el tamaño", COLORS["success"]),
        ]
        
        for num, titulo_paso, desc, color in pasos_workflow:
            paso_frame = ctk.CTkFrame(content3, fg_color="transparent")
            paso_frame.pack(fill="x", pady=8)
            
            # Círculo con número
            circle = ctk.CTkFrame(paso_frame, width=38, height=38, corner_radius=19, fg_color=color)
            circle.pack(side="left", padx=(0, 16))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=num, font=FONTS["body_bold"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
            
            # Textos
            text_frame = ctk.CTkFrame(paso_frame, fg_color="transparent")
            text_frame.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(text_frame, text=titulo_paso, font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w")
            ctk.CTkLabel(text_frame, text=desc, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(2, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 4: Tamaños recomendados por plataforma
        # ═══════════════════════════════════════════════════════════════
        card4 = self._crear_seccion(
            scroll, None, 
            "📊 Tamaños recomendados por plataforma", 
            "Guía rápida de qué tamaño usar para cada caso", 
            COLORS["warning"]
        )
        card4.pack(fill="x", pady=(0, 16))
        
        content4 = ctk.CTkFrame(card4, fg_color="transparent")
        content4.pack(fill="x", padx=24, pady=(0, 24))
        
        datos_grid = ctk.CTkFrame(content4, fg_color="transparent")
        datos_grid.pack(fill="x")
        
        plataformas_datos = [
            ("🎬 YOUTUBE", "Máximo 2MB | 1280x720px", COLORS["error"], COLORS["error_light"]),
            ("📸 INSTAGRAM", "Máximo 8MB | 1080x1080px", COLORS["purple"], COLORS["purple"]),
            ("🐦 TWITTER/X", "Máximo 5MB | 1200x675px", COLORS["info"], COLORS["info_light"]),
            ("🌐 WEB", "Ideal 300-500KB | Variable", COLORS["success"], COLORS["success_light"]),
            ("📧 EMAIL", "Ideal 200-300KB | 600px ancho", COLORS["warning"], COLORS["warning_light"]),
        ]
        
        for etiqueta, valor, bg_color, text_color in plataformas_datos:
            row = ctk.CTkFrame(datos_grid, fg_color="transparent")
            row.pack(fill="x", pady=6)
            
            badge = ctk.CTkFrame(row, fg_color=bg_color, corner_radius=8)
            badge.pack(side="left")
            ctk.CTkLabel(badge, text=etiqueta, font=FONTS["body_bold"], text_color="#FFFFFF").pack(padx=16, pady=10)
            
            ctk.CTkLabel(row, text=valor, font=FONTS["body"], text_color="#FFFFFF").pack(side="left", padx=20)
        
        # Tip final
        self._crear_tip(content4, "Para YouTube, usa siempre el preset de 2MB - es el límite máximo permitido para thumbnails", "warning").pack(fill="x", pady=(16, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 5: Qué formatos acepta
        # ═══════════════════════════════════════════════════════════════
        card5 = self._crear_seccion(
            scroll, None, 
            "📁 ¿Qué formatos de imagen acepta?", 
            "Tipos de archivo que puedes comprimir", 
            COLORS["info"]
        )
        card5.pack(fill="x", pady=(0, 16))
        
        content5 = ctk.CTkFrame(card5, fg_color="transparent")
        content5.pack(fill="x", padx=24, pady=(0, 24))
        
        # Formatos soportados
        formatos_row = ctk.CTkFrame(content5, fg_color="transparent")
        formatos_row.pack(fill="x", pady=(0, 16))
        
        formatos = [
            ("JPG/JPEG", COLORS["success"]),
            ("PNG", COLORS["info"]),
            ("WebP", COLORS["purple"]),
            ("BMP", COLORS["warning"]),
            ("TIFF", COLORS["error"]),
        ]
        
        for formato, color in formatos:
            badge = ctk.CTkFrame(formatos_row, fg_color=color, corner_radius=8)
            badge.pack(side="left", padx=(0, 10))
            ctk.CTkLabel(badge, text=formato, font=FONTS["body_bold"], text_color="#FFFFFF").pack(padx=14, pady=8)
        
        ctk.CTkLabel(
            content5, 
            text="⚠️ La salida siempre es JPG (mejor compresión). Los PNG con transparencia se convertirán a fondo blanco.", 
            font=FONTS["small"], 
            text_color=COLORS["warning_light"],
            wraplength=700
        ).pack(anchor="w")
        
        # ═══════════════════════════════════════════════════════════════
        # CARD 6: Cómo funciona internamente (simplificado)
        # ═══════════════════════════════════════════════════════════════
        card6 = self._crear_seccion(
            scroll, None, 
            "⚙️ ¿Cómo funciona por dentro?", 
            "Proceso automático de optimización", 
            COLORS["purple"]
        )
        card6.pack(fill="x", pady=(0, 16))
        
        content6 = ctk.CTkFrame(card6, fg_color="transparent")
        content6.pack(fill="x", padx=24, pady=(0, 24))
        
        proceso = [
            ("1️⃣", "Primero intenta reducir solo la calidad (95% → 10%)", "Mantiene las dimensiones originales"),
            ("2️⃣", "Si no es suficiente, reduce también el tamaño", "Escala la imagen progresivamente"),
            ("3️⃣", "Encuentra el punto óptimo", "Máxima calidad posible dentro del límite"),
        ]
        
        for icono, titulo_proc, desc in proceso:
            proc_frame = ctk.CTkFrame(content6, fg_color=COLORS["bg_card_alt"], corner_radius=10)
            proc_frame.pack(fill="x", pady=5)
            proc_inner = ctk.CTkFrame(proc_frame, fg_color="transparent")
            proc_inner.pack(fill="x", padx=16, pady=12)
            
            ctk.CTkLabel(proc_inner, text=f"{icono}  {titulo_proc}", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w")
            ctk.CTkLabel(proc_inner, text=desc, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 0))
        
        # Botón para ir a comprimir
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(20, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="🚀  EMPEZAR A COMPRIMIR",
            font=("Segoe UI", 16, "bold"),
            fg_color=COLORS["success"],
            hover_color=COLORS["success_light"],
            corner_radius=12,
            height=56,
            command=lambda: self.tabview.set("Comprimir")
        ).pack(pady=10)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB COMPRIMIR - FUNCIONALIDAD PRINCIPAL
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_comprimir(self):
        """Tab principal de compresión."""
        tab = self.tabview.tab("Comprimir")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título
        ctk.CTkLabel(
            scroll, 
            text="📦 Comprimir Imágenes", 
            font=("Segoe UI", 28, "bold"), 
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(10, 24))
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 1: Selección de archivos
        # ═══════════════════════════════════════════════════════════════
        card1 = self._crear_seccion(
            scroll, 1, 
            "Selecciona tus imágenes", 
            "Elige archivos individuales o una carpeta completa", 
            COLORS["info"]
        )
        card1.pack(fill="x", pady=(0, 16))
        
        content1 = ctk.CTkFrame(card1, fg_color="transparent")
        content1.pack(fill="x", padx=24, pady=(0, 24))
        
        # Botones de selección
        btn_frame = ctk.CTkFrame(content1, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 16))
        
        self._crear_boton_accion(btn_frame, "Seleccionar Imágenes", self.seleccionar_archivos, principal=True, icono="📄").pack(side="left", padx=(0, 12))
        self._crear_boton_accion(btn_frame, "Seleccionar Carpeta", self.seleccionar_carpeta, principal=False, icono="📂").pack(side="left", padx=(0, 12))
        
        ctk.CTkButton(
            btn_frame,
            text="🗑️ Limpiar lista",
            font=FONTS["body"],
            fg_color="transparent",
            hover_color=COLORS["bg_hover"],
            text_color=COLORS["text_muted"],
            corner_radius=10,
            height=48,
            command=self.limpiar_lista
        ).pack(side="right")
        
        # Lista de archivos
        list_frame = ctk.CTkFrame(content1, fg_color=COLORS["bg_input"], corner_radius=12, border_width=2, border_color=COLORS["border"])
        list_frame.pack(fill="x", pady=(0, 10))
        
        self.lista_archivos = tk.Listbox(
            list_frame,
            height=6,
            bg=COLORS["bg_input"],
            fg=COLORS["text"],
            selectbackground=COLORS["primary"],
            selectforeground="#ffffff",
            font=("Consolas", 12),
            borderwidth=0,
            highlightthickness=0,
            relief="flat"
        )
        self.lista_archivos.pack(fill="both", expand=True, padx=12, pady=12)
        
        # Contador
        self.label_contador = ctk.CTkLabel(
            content1,
            text="📊 0 archivos seleccionados",
            font=FONTS["body"],
            text_color=COLORS["text_muted"]
        )
        self.label_contador.pack(anchor="w")
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 2: Configuración de tamaño
        # ═══════════════════════════════════════════════════════════════
        card2 = self._crear_seccion(
            scroll, 2, 
            "Configura el tamaño objetivo", 
            "Elige el peso máximo que quieres para tus imágenes", 
            COLORS["warning"]
        )
        card2.pack(fill="x", pady=(0, 16))
        
        content2 = ctk.CTkFrame(card2, fg_color="transparent")
        content2.pack(fill="x", padx=24, pady=(0, 24))
        
        # Presets rápidos
        ctk.CTkLabel(content2, text="⚡ Presets rápidos:", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w", pady=(0, 12))
        
        presets_frame = ctk.CTkFrame(content2, fg_color="transparent")
        presets_frame.pack(fill="x", pady=(0, 20))
        
        presets = [
            ("300KB\nEmail", 0.3, COLORS["info"]),
            ("500KB\nWeb", 0.5, COLORS["success"]),
            ("1MB\nGeneral", 1.0, COLORS["warning"]),
            ("2MB\nYouTube", 2.0, COLORS["error"]),
            ("5MB\nAlta calidad", 5.0, COLORS["purple"]),
        ]
        
        for texto, valor, color in presets:
            btn = ctk.CTkButton(
                presets_frame,
                text=texto,
                font=FONTS["small"],
                fg_color=COLORS["bg_card_alt"],
                hover_color=color,
                border_width=2,
                border_color=color,
                corner_radius=12,
                height=60,
                width=100,
                command=lambda v=valor: self.tamano_objetivo.set(v)
            )
            btn.pack(side="left", padx=(0, 12))
        
        # Tamaño personalizado
        custom_frame = ctk.CTkFrame(content2, fg_color="transparent")
        custom_frame.pack(fill="x", pady=(0, 16))
        
        ctk.CTkLabel(custom_frame, text="📏 O escribe un valor personalizado:", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(side="left")
        
        self.entry_tamano = ctk.CTkEntry(
            custom_frame,
            textvariable=self.tamano_objetivo,
            width=100,
            height=44,
            font=FONTS["body_bold"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border_light"],
            border_width=2,
            corner_radius=10
        )
        self.entry_tamano.pack(side="left", padx=12)
        
        ctk.CTkLabel(custom_frame, text="MB", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 3: Carpeta de salida (opcional)
        # ═══════════════════════════════════════════════════════════════
        card3 = self._crear_seccion(
            scroll, 3, 
            "Carpeta de salida (opcional)", 
            "Por defecto se guardan junto a las originales", 
            COLORS["purple"]
        )
        card3.pack(fill="x", pady=(0, 16))
        
        content3 = ctk.CTkFrame(card3, fg_color="transparent")
        content3.pack(fill="x", padx=24, pady=(0, 24))
        
        output_frame = ctk.CTkFrame(content3, fg_color="transparent")
        output_frame.pack(fill="x")
        
        ctk.CTkEntry(
            output_frame,
            textvariable=self.carpeta_salida,
            height=44,
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border_light"],
            border_width=2,
            corner_radius=10,
            placeholder_text="Misma carpeta que el original (con sufijo _compressed)...",
            placeholder_text_color=COLORS["text_placeholder"]
        ).pack(side="left", fill="x", expand=True, padx=(0, 12))
        
        self._crear_boton_accion(output_frame, "Examinar", self.seleccionar_salida, principal=False, icono="📁").pack(side="right")
        
        self._crear_tip(content3, "Las imágenes comprimidas se guardarán con el sufijo '_compressed' para no sobrescribir las originales", "info").pack(fill="x", pady=(16, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # PROGRESO
        # ═══════════════════════════════════════════════════════════════
        progress_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        progress_card.pack(fill="x", pady=(0, 16))
        
        progress_content = ctk.CTkFrame(progress_card, fg_color="transparent")
        progress_content.pack(fill="x", padx=24, pady=20)
        
        self.progress = ctk.CTkProgressBar(
            progress_content,
            height=16,
            corner_radius=8,
            fg_color=COLORS["bg_input"],
            progress_color=COLORS["success"]
        )
        self.progress.pack(fill="x", pady=(0, 12))
        self.progress.set(0)
        
        self.label_estado = ctk.CTkLabel(
            progress_content,
            text="✨ Listo para comprimir",
            font=FONTS["body_bold"],
            text_color=COLORS["text"]
        )
        self.label_estado.pack(anchor="w")
        
        self.label_info = ctk.CTkLabel(
            progress_content,
            text="",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        )
        self.label_info.pack(anchor="w")
        
        # ═══════════════════════════════════════════════════════════════
        # BOTÓN PRINCIPAL DE COMPRESIÓN
        # ═══════════════════════════════════════════════════════════════
        self.btn_comprimir = ctk.CTkButton(
            scroll,
            text="🚀  COMPRIMIR IMÁGENES",
            font=("Segoe UI", 16, "bold"),
            fg_color=COLORS["success"],
            hover_color="#16a34a",
            corner_radius=12,
            height=56,
            command=self.iniciar_compresion
        )
        self.btn_comprimir.pack(fill="x", pady=(10, 20))
    
    # ═══════════════════════════════════════════════════════════════════════════
    # MÉTODOS DE SELECCIÓN (sin cambios en lógica)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def seleccionar_archivos(self):
        archivos = filedialog.askopenfilenames(
            title="Seleccionar imágenes",
            filetypes=[
                ("Imágenes", "*.jpg *.jpeg *.png *.webp *.bmp *.tiff"),
                ("JPEG", "*.jpg *.jpeg"),
                ("PNG", "*.png"),
                ("WebP", "*.webp"),
                ("Todos", "*.*")
            ]
        )
        if archivos:
            for archivo in archivos:
                if archivo not in self.archivos:
                    self.archivos.append(archivo)
            self.actualizar_lista()
    
    def seleccionar_carpeta(self):
        carpeta = filedialog.askdirectory(title="Seleccionar carpeta con imágenes")
        if carpeta:
            extensiones = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tiff'}
            for archivo in Path(carpeta).iterdir():
                if archivo.suffix.lower() in extensiones and str(archivo) not in self.archivos:
                    self.archivos.append(str(archivo))
            self.actualizar_lista()
    
    def seleccionar_salida(self):
        carpeta = filedialog.askdirectory(title="Seleccionar carpeta de salida")
        if carpeta:
            self.carpeta_salida.set(carpeta)
    
    def limpiar_lista(self):
        self.archivos = []
        self.actualizar_lista()
    
    def actualizar_lista(self):
        self.lista_archivos.delete(0, tk.END)
        tamano_total = 0
        for archivo in self.archivos:
            nombre = os.path.basename(archivo)
            tamano = os.path.getsize(archivo) / (1024 * 1024)
            tamano_total += tamano
            self.lista_archivos.insert(tk.END, f"  {nombre} ({tamano:.2f} MB)")
        
        self.label_contador.configure(
            text=f"📊 {len(self.archivos)} archivos seleccionados ({tamano_total:.2f} MB total)"
        )
    
    # ═══════════════════════════════════════════════════════════════════════════
    # LÓGICA DE COMPRESIÓN (SIN CAMBIOS - PARTE TÉCNICA INTACTA)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def comprimir_imagen(self, ruta_entrada, ruta_salida, tamano_max_mb):
        """Comprime una imagen hasta alcanzar el tamaño objetivo."""
        tamano_max_bytes = tamano_max_mb * 1024 * 1024
        
        img = Image.open(ruta_entrada)
        
        # Convertir a RGB si es necesario (para PNG con transparencia)
        if img.mode in ('RGBA', 'P'):
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        
        tamano_original = os.path.getsize(ruta_entrada)
        
        if tamano_original <= tamano_max_bytes:
            img.save(ruta_salida, 'JPEG', quality=95, optimize=True)
            return os.path.getsize(ruta_salida), 95, False
        
        for calidad in range(95, 10, -5):
            img.save(ruta_salida, 'JPEG', quality=calidad, optimize=True)
            if os.path.getsize(ruta_salida) <= tamano_max_bytes:
                return os.path.getsize(ruta_salida), calidad, False
        
        escala = 1.0
        while escala > 0.1:
            nuevo_ancho = int(img.width * escala)
            nuevo_alto = int(img.height * escala)
            img_redimensionada = img.resize((nuevo_ancho, nuevo_alto), Image.LANCZOS)
            
            for calidad in range(85, 20, -5):
                img_redimensionada.save(ruta_salida, 'JPEG', quality=calidad, optimize=True)
                if os.path.getsize(ruta_salida) <= tamano_max_bytes:
                    return os.path.getsize(ruta_salida), calidad, True
            
            escala -= 0.1
        
        img_mini = img.resize((int(img.width * 0.1), int(img.height * 0.1)), Image.LANCZOS)
        img_mini.save(ruta_salida, 'JPEG', quality=20, optimize=True)
        return os.path.getsize(ruta_salida), 20, True
    
    def procesar_imagenes(self):
        tamano_objetivo = self.tamano_objetivo.get()
        carpeta_salida = self.carpeta_salida.get()
        
        total = len(self.archivos)
        exitosos = 0
        errores = []
        ahorro_total = 0
        
        for i, archivo in enumerate(self.archivos):
            try:
                nombre = os.path.basename(archivo)
                nombre_sin_ext = os.path.splitext(nombre)[0]
                
                if carpeta_salida:
                    ruta_salida = os.path.join(carpeta_salida, f"{nombre_sin_ext}_compressed.jpg")
                else:
                    directorio = os.path.dirname(archivo)
                    ruta_salida = os.path.join(directorio, f"{nombre_sin_ext}_compressed.jpg")
                
                self.label_estado.configure(text=f"🔄 Comprimiendo: {nombre}")
                self.root.update()
                
                tamano_original = os.path.getsize(archivo) / (1024 * 1024)
                tamano_final, calidad, redimensionado = self.comprimir_imagen(
                    archivo, ruta_salida, tamano_objetivo
                )
                tamano_final_mb = tamano_final / (1024 * 1024)
                
                ahorro = tamano_original - tamano_final_mb
                ahorro_total += ahorro
                
                info = f"✅ {nombre}: {tamano_original:.2f}MB → {tamano_final_mb:.2f}MB (Q:{calidad})"
                if redimensionado:
                    info += " [redimensionado]"
                self.label_info.configure(text=info)
                
                exitosos += 1
                
            except Exception as e:
                errores.append(f"{nombre}: {str(e)}")
            
            self.progress.set((i + 1) / total)
            self.root.update()
        
        self.procesando = False
        self.btn_comprimir.configure(state='normal', text="🚀  COMPRIMIR IMÁGENES")
        
        mensaje = f"✅ Compresión completada!\n\n"
        mensaje += f"• Procesados: {exitosos}/{total}\n"
        mensaje += f"• Espacio ahorrado: {ahorro_total:.2f} MB\n"
        
        if errores:
            mensaje += f"\n⚠️ Errores ({len(errores)}):\n"
            mensaje += "\n".join(errores[:5])
            if len(errores) > 5:
                mensaje += f"\n... y {len(errores) - 5} más"
        
        self.label_estado.configure(text="✅ Completado")
        messagebox.showinfo("Compresión Finalizada", mensaje)
        
        if carpeta_salida and exitosos > 0:
            if messagebox.askyesno("Abrir carpeta", "¿Deseas abrir la carpeta de salida?"):
                import subprocess
                try:
                    if os.name == 'nt':
                        os.startfile(carpeta_salida)
                    else:
                        subprocess.run(["xdg-open", str(carpeta_salida)], check=False)
                except Exception as e:
                    print(f"[COMPRESOR] Error abriendo carpeta: {e}")
    
    def iniciar_compresion(self):
        if not self.archivos:
            messagebox.showwarning("Sin archivos", "Por favor, selecciona al menos una imagen.")
            return
        
        if self.procesando:
            return
        
        self.procesando = True
        self.btn_comprimir.configure(state='disabled', text="⏳ Comprimiendo...")
        self.progress.set(0)
        
        thread = threading.Thread(target=self.procesar_imagenes)
        thread.daemon = True
        thread.start()


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA STUD.I.A
# ═══════════════════════════════════════════════════════════════════════════════

def crear_modulo(parent_frame, root):
    """Crea el módulo embebido en STUD.I.A."""
    return CompresorImagenes(root, embedded=True, parent_frame=parent_frame)


def main():
    """Punto de entrada standalone."""
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title(f"🖼️ Compresor de Imágenes v{VERSION}")
    root.geometry("1100x800")
    root.configure(fg_color=COLORS["bg_dark"])
    CompresorImagenes(root, embedded=False)
    root.mainloop()


if __name__ == "__main__":
    main()
