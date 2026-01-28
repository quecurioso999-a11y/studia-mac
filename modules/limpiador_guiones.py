#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Limpiador de Guiones v2.0
Optimiza guiones para shorts virales usando IA.

ESTILO VISUAL: Alto contraste + Guia visual paso a paso
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import threading
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

try:
    import requests
    REQUESTS_OK = True
except ImportError:
    REQUESTS_OK = False

try:
    from shared.config import config
except ImportError:
    try:
        from config import config
    except ImportError:
        class MinimalConfig:
            def get_api_key(self, key): return ""
        config = MinimalConfig()

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACION VISUAL - ALTO CONTRASTE + GUIA VISUAL
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    # Fondos - Mas diferenciados
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f12",
    "bg_light": "#18181b",
    "bg_card": "#1e1e23",
    "bg_card_alt": "#252530",
    "bg_input": "#0c0c0f",
    "bg_hover": "#2d2d35",
    
    # Acento principal - Rosa/Magenta (identidad del modulo)
    "primary": "#EC4899",
    "primary_hover": "#F472B6",
    "primary_dim": "#5f1d3d",
    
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
    "purple_light": "#A78BFA",
    "purple_dim": "#4c1d95",
    
    # Textos - MAXIMO CONTRASTE
    "text": "#FFFFFF",
    "text_bright": "#FFFFFF",
    "text_secondary": "#F1F5F9",
    "text_muted": "#CBD5E1",
    "text_dim": "#94A3B8",
    "text_placeholder": "#64748B",
    
    # Bordes - Mas visibles
    "border": "#3f3f46",
    "border_light": "#52525b",
    "border_accent": "#EC4899",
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

VERSION = "2.0"

# ═══════════════════════════════════════════════════════════════════════════════
# PROMPT DEL SISTEMA - CONSTRUIDO DESDE BASE DE CONOCIMIENTO CENTRALIZADA
# ═══════════════════════════════════════════════════════════════════════════════

# Intentar importar base de conocimiento centralizada
try:
    from modules.viral_knowledge import construir_prompt_limpiador, USING_KNOWLEDGE_BASE
    PROMPT_SISTEMA = construir_prompt_limpiador()
    print("[LIMPIADOR] Usando base de conocimiento viral centralizada")
except ImportError:
    try:
        from viral_knowledge import construir_prompt_limpiador, USING_KNOWLEDGE_BASE
        PROMPT_SISTEMA = construir_prompt_limpiador()
        print("[LIMPIADOR] Usando base de conocimiento viral centralizada")
    except ImportError:
        # Fallback si no existe viral_knowledge.py
        USING_KNOWLEDGE_BASE = False
        print("[LIMPIADOR] Usando prompt estatico (viral_knowledge.py no encontrado)")
    PROMPT_SISTEMA = """Eres un editor de guiones para shorts virales. Tu trabajo es PULIR QUIRÚRGICAMENTE, no reescribir.

⚠️ REGLA CRÍTICA: MÁXIMO 30% DE REDUCCIÓN
El guion final debe tener MÍNIMO el 70% de las palabras del original.

📋 FICHA 1: EVALUAR HOOK (0-3 segundos)
MÁXIMO 12 PALABRAS. La curiosidad AL PRINCIPIO, nunca al final.

✅ HOOKS EFECTIVOS (85-94% capture):
- Pregunta curiosa: "¿Sabías que [dato sorprendente]?"
- Comparativa/VS: "[X] vs [Y]: ¿Cuál es realmente mejor?"
- Revelación/Secreto: "Lo que nadie te contó sobre [tema]"

❌ HOOKS PROHIBIDOS (20-35% skip = MUERTE):
- "Hola", "Bienvenidos" → 35% skip
- "Antes de empezar..." → 28% skip

📋 FICHA 2: ELIMINAR SOLO PAJA REAL
✅ ELIMINAR: "La cosa es que..." (-8%), "Como ya sabes..." (-9%), "Básicamente..." (-6%)
❌ MANTENER: Ejemplos, datos, pattern interrupts, TODO lo que aporte info NUEVA

📋 FICHA 3: CIERRE SECO Y ABRUPTO
⚠️ CRÍTICO: Cortar en el PICO DE DOPAMINA. Cuando el espectador recibe la respuesta/revelación, el video TERMINA.
- Sin "y por eso...", sin "en conclusión", sin reflexiones
- Sin despedidas, sin CTAs, sin preguntas al espectador
- ELIMINAR todo lo que viene después de la respuesta/revelación
- Final INESPERADO y SECO

🚨 DETECTOR CONTENIDO "BONITO": Avisar si detectas "encontró redención", "historia emotiva", etc.

📊 FORMATO: 1. Conteo palabras 2. Evaluación hook 3. Guion editado 4. Cambios 5. Advertencias

🚫 PROHIBIDO: Reducir >30%, eliminar ejemplos, resumir párrafos."""


# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class LimpiadorGuionesGUI:
    def __init__(self, master, embedded=False, parent_frame=None):
        self.master = master
        self.embedded = embedded
        self.parent_frame = parent_frame
        
        self.procesando = False
        
        if not embedded:
            ctk.set_appearance_mode("dark")
            self.master.title(f"STUD.I.A - Limpiador de Guiones v{VERSION}")
            self.master.geometry("1200x900")
            self.master.configure(fg_color=COLORS["bg_dark"])
        
        self.crear_ui()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # HELPERS VISUALES (estilo thumbnails.py)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_seccion(self, parent, numero, titulo, descripcion, color=None):
        """Crea una seccion/card con numero de paso - ALTO CONTRASTE."""
        color = color or COLORS["primary"]
        
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        
        # Header de la card
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 12))
        
        # Numero en circulo con color vibrante
        if numero:
            circle = ctk.CTkFrame(header, width=42, height=42, corner_radius=21, fg_color=color)
            circle.pack(side="left", padx=(0, 16))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=str(numero), font=("Segoe UI", 18, "bold"), text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
        
        # Titulo y descripcion - TEXTO BLANCO BRILLANTE
        text_frame = ctk.CTkFrame(header, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(text_frame, text=titulo, font=FONTS["subtitle"], text_color="#FFFFFF", anchor="w").pack(fill="x")
        if descripcion:
            ctk.CTkLabel(text_frame, text=descripcion, font=FONTS["body"], text_color=COLORS["text_secondary"], anchor="w").pack(fill="x", pady=(6, 0))
        
        return card
    
    def _crear_boton_accion(self, parent, texto, comando, principal=True, icono=None, color=None, width=200):
        """Crea un boton de accion GRANDE y VISIBLE."""
        if principal:
            btn = ctk.CTkButton(
                parent,
                text=f"{icono}  {texto}" if icono else texto,
                font=FONTS["body_bold"],
                fg_color=color or COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                corner_radius=12,
                height=48,
                width=width,
                command=comando
            )
        else:
            btn = ctk.CTkButton(
                parent,
                text=f"{icono}  {texto}" if icono else texto,
                font=FONTS["body"],
                fg_color=COLORS["bg_card_alt"],
                hover_color=COLORS["bg_hover"],
                text_color="#FFFFFF",
                border_width=1,
                border_color=COLORS["border_light"],
                corner_radius=12,
                height=48,
                width=width,
                command=comando
            )
        return btn
    
    def _crear_tip(self, parent, texto, tipo="info"):
        """Crea un tip/aviso visual MUY VISIBLE."""
        colores = {
            "info": (COLORS["info_light"], COLORS["info_dim"]),
            "success": (COLORS["success_light"], COLORS["success_dim"]),
            "warning": (COLORS["warning_light"], COLORS["warning_dim"]),
            "error": (COLORS["error_light"], "#3d1f1f"),
        }
        fg, bg = colores.get(tipo, colores["info"])
        
        tip_frame = ctk.CTkFrame(parent, fg_color=bg, corner_radius=12, border_width=1, border_color=fg)
        ctk.CTkLabel(
            tip_frame, 
            text=f"💡 {texto}", 
            font=FONTS["body"], 
            text_color=fg,
            wraplength=800
        ).pack(padx=20, pady=14, anchor="w")
        
        return tip_frame
    
    # ═══════════════════════════════════════════════════════════════════════════
    # INTERFAZ PRINCIPAL
    # ═══════════════════════════════════════════════════════════════════════════
    
    def crear_ui(self):
        """Crea la interfaz con estilo ALTO CONTRASTE."""
        if self.embedded and self.parent_frame:
            container = self.parent_frame
            for widget in container.winfo_children():
                widget.destroy()
        else:
            container = self.master
        
        main = ctk.CTkFrame(container, fg_color=COLORS["bg_dark"])
        main.pack(fill="both", expand=True)
        
        # ═══════════════════════════════════════════════════════════════════════
        # HEADER CON TITULO Y BADGE DE VERSION
        # ═══════════════════════════════════════════════════════════════════════
        
        header = ctk.CTkFrame(main, fg_color="transparent", height=80)
        header.pack(fill="x", padx=30, pady=(25, 15))
        header.pack_propagate(False)
        
        # Icono del modulo
        icon_frame = ctk.CTkFrame(header, fg_color=COLORS["primary"], width=56, height=56, corner_radius=14)
        icon_frame.pack(side="left")
        icon_frame.pack_propagate(False)
        ctk.CTkLabel(icon_frame, text="🧹", font=("Segoe UI", 28)).place(relx=0.5, rely=0.5, anchor="center")
        
        # Titulo y subtitulo
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", padx=20, fill="y")
        
        title_row = ctk.CTkFrame(title_frame, fg_color="transparent")
        title_row.pack(anchor="w")
        
        ctk.CTkLabel(
            title_row, 
            text="Limpiador de Guiones", 
            font=FONTS["title"], 
            text_color=COLORS["text"]
        ).pack(side="left")
        
        # Badge de version
        version_badge = ctk.CTkFrame(title_row, fg_color=COLORS["primary_dim"], corner_radius=6)
        version_badge.pack(side="left", padx=(15, 0))
        ctk.CTkLabel(
            version_badge, 
            text=f"v{VERSION}", 
            font=FONTS["tiny"], 
            text_color=COLORS["primary"]
        ).pack(padx=10, pady=4)
        
        ctk.CTkLabel(
            title_frame, 
            text="Optimiza guiones para shorts virales con IA", 
            font=FONTS["body"], 
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(4, 0))
        
        # Indicador de flujo con numeros - LADO DERECHO
        flow_frame = ctk.CTkFrame(header, fg_color=COLORS["bg_card"], corner_radius=12)
        flow_frame.pack(side="right", pady=10)
        flow_inner = ctk.CTkFrame(flow_frame, fg_color="transparent")
        flow_inner.pack(padx=20, pady=12)
        
        steps = [
            ("1", "Pegar", COLORS["info"]), 
            ("2", "Limpiar", COLORS["primary"]), 
            ("3", "Copiar", COLORS["success"])
        ]
        
        for i, (num, label, color) in enumerate(steps):
            step_frame = ctk.CTkFrame(flow_inner, fg_color="transparent")
            step_frame.pack(side="left", padx=(0, 20) if i < 2 else 0)
            
            # Circulo con numero
            circle = ctk.CTkFrame(step_frame, width=32, height=32, corner_radius=16, fg_color=color)
            circle.pack(side="left", padx=(0, 8))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=num, font=FONTS["body_bold"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
            
            ctk.CTkLabel(step_frame, text=label, font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
            
            if i < 2:
                ctk.CTkLabel(flow_inner, text="→", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=10)
        
        # ═══════════════════════════════════════════════════════════════════════
        # CONTENIDO SCROLLEABLE
        # ═══════════════════════════════════════════════════════════════════════
        
        self.scroll = ctk.CTkScrollableFrame(
            main, 
            fg_color=COLORS["bg_dark"], 
            scrollbar_button_color=COLORS["bg_hover"],
            scrollbar_button_hover_color=COLORS["border_light"]
        )
        self.scroll.pack(fill="both", expand=True, padx=30, pady=(0, 25))
        
        
        # ═══════════════════════════════════════════════════════════════════════
        # SECCION 1: INPUT - GUION ORIGINAL
        # ═══════════════════════════════════════════════════════════════════════
        
        input_card = self._crear_seccion(
            self.scroll, 
            1, 
            "Pega tu guion original", 
            "Copia el guion que quieres optimizar y pegalo aqui",
            COLORS["info"]
        )
        input_card.pack(fill="x", pady=(0, 16))
        
        input_content = ctk.CTkFrame(input_card, fg_color="transparent")
        input_content.pack(fill="x", padx=24, pady=(0, 24))
        
        # Botones de accion del input
        input_btns = ctk.CTkFrame(input_content, fg_color="transparent")
        input_btns.pack(fill="x", pady=(0, 12))
        
        self._crear_boton_accion(
            input_btns, "Pegar desde portapapeles", self.pegar_guion, 
            principal=True, icono="📥", color=COLORS["purple"], width=240
        ).pack(side="left")
        
        # Textbox input - MAS GRANDE
        self.input_guion = ctk.CTkTextbox(
            input_content, 
            height=180, 
            fg_color=COLORS["bg_input"], 
            border_color=COLORS["border"],
            border_width=2,
            text_color=COLORS["text"], 
            corner_radius=12, 
            font=FONTS["body"]
        )
        self.input_guion.pack(fill="x")
        self.input_guion.insert("1.0", "Pega aqui tu guion...")
        
        # ═══════════════════════════════════════════════════════════════════════
        # SECCION 2: CONTROLES DE PROCESAMIENTO
        # ═══════════════════════════════════════════════════════════════════════
        
        controles_card = self._crear_seccion(
            self.scroll, 
            2, 
            "Procesar con IA", 
            "Selecciona la IA y ejecuta la limpieza",
            COLORS["primary"]
        )
        controles_card.pack(fill="x", pady=(0, 16))
        
        controles_content = ctk.CTkFrame(controles_card, fg_color="transparent")
        controles_content.pack(fill="x", padx=24, pady=(0, 24))
        
        # Row de controles
        controles_row = ctk.CTkFrame(controles_content, fg_color=COLORS["bg_card_alt"], corner_radius=14)
        controles_row.pack(fill="x")
        controles_inner = ctk.CTkFrame(controles_row, fg_color="transparent")
        controles_inner.pack(fill="x", padx=20, pady=18)
        
        # Selector de IA
        ia_frame = ctk.CTkFrame(controles_inner, fg_color="transparent")
        ia_frame.pack(side="left")
        
        ctk.CTkLabel(ia_frame, text="🤖 Motor IA:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left", padx=(0, 12))
        
        self.combo_ia = ctk.CTkComboBox(
            ia_frame,
            values=["Claude", "DeepSeek"],
            width=140,
            height=48,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["primary"],
            border_width=2,
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_hover_color=COLORS["bg_hover"],
            corner_radius=12,
            font=FONTS["body"],
            command=self.actualizar_coste
        )
        self.combo_ia.set("Claude")
        self.combo_ia.pack(side="left")
        
        # Coste estimado
        self.coste_frame = ctk.CTkFrame(controles_inner, fg_color=COLORS["warning_dim"], corner_radius=10, border_width=1, border_color=COLORS["warning"])
        self.coste_frame.pack(side="left", padx=20)
        self.coste_label = ctk.CTkLabel(
            self.coste_frame, 
            text=" 💰 ~$0.02 ", 
            font=FONTS["body_bold"], 
            text_color=COLORS["warning_light"]
        )
        self.coste_label.pack(padx=14, pady=10)
        
        # Boton principal LIMPIAR - MUY DESTACADO
        self.btn_limpiar = ctk.CTkButton(
            controles_inner,
            text="🧹  LIMPIAR GUION",
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color="#FFFFFF",
            width=220,
            height=54,
            corner_radius=14,
            font=("Segoe UI", 16, "bold"),
            command=self.limpiar_guion
        )
        self.btn_limpiar.pack(side="left", padx=(10, 0))
        
        # Status
        self.status_label = ctk.CTkLabel(
            controles_inner, 
            text="", 
            font=FONTS["body_bold"], 
            text_color=COLORS["text_muted"]
        )
        self.status_label.pack(side="left", padx=20)
        
        # Tip de API
        self._crear_tip(
            controles_content, 
            "Configura tu API key en la seccion de Ajustes si aun no lo has hecho", 
            "info"
        ).pack(fill="x", pady=(14, 0))
        
        # ═══════════════════════════════════════════════════════════════════════
        # SECCION 3: OUTPUT - GUION OPTIMIZADO
        # ═══════════════════════════════════════════════════════════════════════
        
        output_card = self._crear_seccion(
            self.scroll, 
            3, 
            "Guion optimizado", 
            "Resultado listo para usar en tu video",
            COLORS["success"]
        )
        output_card.pack(fill="x", pady=(0, 16))
        
        output_content = ctk.CTkFrame(output_card, fg_color="transparent")
        output_content.pack(fill="x", padx=24, pady=(0, 24))
        
        # Botones de accion del output
        output_btns = ctk.CTkFrame(output_content, fg_color="transparent")
        output_btns.pack(fill="x", pady=(0, 12))
        
        self._crear_boton_accion(
            output_btns, "Copiar resultado", self.copiar_resultado, 
            principal=True, icono="📋", color=COLORS["success"], width=200
        ).pack(side="left", padx=(0, 12))
        
        self._crear_boton_accion(
            output_btns, "Limpiar todo", self.limpiar_campos, 
            principal=False, icono="🗑️", width=160
        ).pack(side="left")
        
        # Textbox output - MAS GRANDE
        self.output_guion = ctk.CTkTextbox(
            output_content, 
            height=280, 
            fg_color=COLORS["bg_input"], 
            border_color=COLORS["success"],
            border_width=2,
            text_color=COLORS["text"], 
            corner_radius=12, 
            font=FONTS["body"]
        )
        self.output_guion.pack(fill="x")
        self.output_guion.insert("1.0", "El guion optimizado aparecera aqui...")
        
    
    # ═══════════════════════════════════════════════════════════════════════════
    # METODOS FUNCIONALES (SIN CAMBIOS - PARTE TECNICA INTACTA)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def actualizar_coste(self, seleccion):
        """Actualiza el label de coste segun la IA seleccionada."""
        if seleccion == "Claude":
            self.coste_label.configure(text=" 💰 ~$0.02 ")
        else:
            self.coste_label.configure(text=" 💰 ~$0.002 ")
    
    def pegar_guion(self):
        """Pega desde el portapapeles."""
        try:
            texto = self.master.clipboard_get()
            if texto:
                self.input_guion.delete("1.0", "end")
                self.input_guion.insert("1.0", texto)
        except Exception:
            messagebox.showwarning("Aviso", "No hay texto en el portapapeles")
    
    def limpiar_campos(self):
        """Limpia ambos campos."""
        self.input_guion.delete("1.0", "end")
        self.output_guion.delete("1.0", "end")
        self.status_label.configure(text="")
    
    def copiar_resultado(self):
        """Copia el resultado."""
        texto = self.output_guion.get("1.0", "end").strip()
        if texto and not texto.startswith("El guion optimizado"):
            try:
                self.master.clipboard_clear()
                self.master.clipboard_append(texto)
                messagebox.showinfo("Copiado", "✅ Guion copiado al portapapeles")
            except Exception:
                pass
        else:
            messagebox.showwarning("Aviso", "No hay resultado para copiar")
    
    def limpiar_guion(self):
        """Ejecuta la limpieza con IA."""
        if self.procesando:
            return
        
        guion = self.input_guion.get("1.0", "end").strip()
        if not guion or guion.startswith("Pega aqui"):
            messagebox.showwarning("Aviso", "Pega un guion primero")
            return
        
        ia = self.combo_ia.get()
        
        if ia == "Claude":
            api_key = config.get_api_key("claude")
        else:
            api_key = config.get_api_key("deepseek")
        
        # Limpiar espacios de la API key
        api_key = api_key.strip() if api_key else ""
        
        if not api_key:
            messagebox.showwarning("API no configurada", f"Configura tu API key de {ia} en Ajustes")
            return
        
        self.procesando = True
        self.btn_limpiar.configure(state="disabled", text="⏳ Procesando...")
        self.status_label.configure(text="🔄 Optimizando...", text_color=COLORS["info_light"])
        self.output_guion.delete("1.0", "end")
        
        def proceso():
            try:
                if ia == "Claude":
                    resultado = self.llamar_claude(guion, api_key)
                else:
                    resultado = self.llamar_deepseek(guion, api_key)
                
                self.master.after(0, lambda: self.mostrar_resultado(resultado))
                self.master.after(0, lambda: self.status_label.configure(text="✅ Completado", text_color=COLORS["success_light"]))
                
            except Exception as e:
                error_msg = str(e)
                # No mostrar API keys en errores
                if "sk-" in error_msg or "api" in error_msg.lower():
                    error_msg = "Error de conexion con la API. Verifica tu API key en Ajustes."
                self.master.after(0, lambda: self.output_guion.insert("1.0", f"❌ Error: {error_msg}"))
                self.master.after(0, lambda: self.status_label.configure(text="❌ Error", text_color=COLORS["error_light"]))
            
            finally:
                self.procesando = False
                self.master.after(0, lambda: self.btn_limpiar.configure(state="normal", text="🧹  LIMPIAR GUION"))
        
        thread = threading.Thread(target=proceso, daemon=True)
        thread.start()
    
    def llamar_claude(self, guion, api_key):
        """Llama a Claude para limpiar el guion."""
        api_key = api_key.strip()
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 3000,
                "system": PROMPT_SISTEMA,
                "messages": [{"role": "user", "content": f"Limpia este guion:\n\n{guion}"}]
            },
            timeout=90
        )
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and "content" in data and isinstance(data["content"], list) and len(data["content"]) > 0:
                return data["content"][0].get("text", "")
            raise Exception("Respuesta de API Claude con formato inesperado")
        elif response.status_code == 401:
            raise Exception("API key invalida. Verifica tu clave en Ajustes.")
        else:
            raise Exception(f"Error de conexion ({response.status_code}). Intenta de nuevo.")
    
    def llamar_deepseek(self, guion, api_key):
        """Llama a DeepSeek para limpiar el guion."""
        api_key = api_key.strip()
        response = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": PROMPT_SISTEMA},
                    {"role": "user", "content": f"Limpia este guion:\n\n{guion}"}
                ],
                "max_tokens": 3000
            },
            timeout=90
        )
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and "choices" in data and isinstance(data["choices"], list) and len(data["choices"]) > 0:
                message = data["choices"][0].get("message", {})
                if isinstance(message, dict):
                    return message.get("content", "")
            raise Exception("Respuesta de API DeepSeek con formato inesperado")
        elif response.status_code == 401:
            raise Exception("API key invalida. Verifica tu clave en Ajustes.")
        else:
            raise Exception(f"Error de conexion ({response.status_code}). Intenta de nuevo.")
    
    def mostrar_resultado(self, resultado):
        """Muestra el resultado."""
        self.output_guion.delete("1.0", "end")
        self.output_guion.insert("1.0", resultado)


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA STUD.I.A
# ═══════════════════════════════════════════════════════════════════════════════

def crear_modulo(parent_frame, root):
    """Crea el modulo embebido en STUD.I.A."""
    return LimpiadorGuionesGUI(root, embedded=True, parent_frame=parent_frame)


# ═══════════════════════════════════════════════════════════════════════════════
# STANDALONE
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title(f"STUD.I.A - Limpiador de Guiones v{VERSION}")
    root.geometry("1200x900")
    root.configure(fg_color=COLORS["bg_dark"])
    LimpiadorGuionesGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
