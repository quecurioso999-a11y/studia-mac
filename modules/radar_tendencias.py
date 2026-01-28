#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Radar + Ideas v3.0
Detecta tendencias virales usando:
- Tavily (búsqueda específica del nicho)
- YouTube Data API (videos trending por categoría) - 10,000/día GRATIS
- Currents API (noticias trending por categoría) - 20/día GRATIS

ESTILO VISUAL: Alto contraste + Guia visual paso a paso
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import threading
import requests
import re
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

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
    
    # Acento principal - Naranja (identidad del modulo)
    "primary": "#F59E0B",
    "primary_hover": "#FBBF24",
    "primary_light": "#FBBF24",
    "primary_dim": "#78350f",
    "orange": "#F59E0B",
    "orange_hover": "#FBBF24",
    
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
    "cyan": "#06B6D4",
    "green": "#10B981",
    "red": "#EF4444",
    "yellow": "#FBBF24",
    "pink": "#EC4899",
    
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
    "border_accent": "#F59E0B",
    
    # Fuegos de viralidad
    "fire_high": "#EF4444",
    "fire_medium": "#F97316",
    "fire_low": "#FBBF24",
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
    "mono_small": ("Consolas", 11),
}

VERSION = "3.0"

# ═══════════════════════════════════════════════════════════════════════════════
# MAPEO DE TEMAS A CATEGORÍAS (SIN CAMBIOS - PARTE TECNICA)
# ═══════════════════════════════════════════════════════════════════════════════

YOUTUBE_CATEGORIES = {
    "deportes": 17, "fútbol": 17, "futbol": 17, "baloncesto": 17, "tenis": 17, "f1": 17, "sports": 17,
    "gaming": 20, "videojuegos": 20, "juegos": 20, "fortnite": 20, "minecraft": 20, "valorant": 20,
    "tecnología": 28, "tecnologia": 28, "tech": 28, "iphone": 28, "android": 28, "ia": 28, "ai": 28,
    "entretenimiento": 24, "entertainment": 24, "famosos": 24, "celebridades": 24, "reality": 24,
    "música": 10, "musica": 10, "music": 10, "reggaeton": 10, "trap": 10,
    "anime": 1, "manga": 1, "naruto": 1, "one piece": 1, "dragon ball": 1,
    "noticias": 25, "política": 25, "politica": 25, "news": 25,
    "comedia": 23, "humor": 23, "memes": 23,
    "educación": 27, "educacion": 27, "education": 27,
}

CURRENTS_CATEGORIES = {
    "deportes": "sports", "fútbol": "sports", "futbol": "sports", "baloncesto": "sports", "sports": "sports",
    "tecnología": "technology", "tecnologia": "technology", "tech": "technology", "ia": "technology",
    "entretenimiento": "entertainment", "entertainment": "entertainment", "famosos": "entertainment",
    "negocios": "business", "finanzas": "business", "business": "business", "economía": "business",
    "salud": "health", "health": "health", "medicina": "health",
    "ciencia": "science", "science": "science",
    "gaming": "technology",
    "anime": "entertainment",
    "música": "entertainment", "musica": "entertainment",
}

def detectar_categoria_youtube(tema: str, nicho: str) -> int:
    """Detecta la categoría de YouTube basada en tema/nicho."""
    texto = f"{tema} {nicho}".lower()
    for keyword, cat_id in YOUTUBE_CATEGORIES.items():
        if keyword in texto:
            return cat_id
    return 0

def detectar_categoria_currents(tema: str, nicho: str) -> str:
    """Detecta la categoría de Currents basada en tema/nicho."""
    texto = f"{tema} {nicho}".lower()
    for keyword, cat in CURRENTS_CATEGORIES.items():
        if keyword in texto:
            return cat
    return ""

# ═══════════════════════════════════════════════════════════════════════════════
# APIs DE TENDENCIAS (SIN CAMBIOS - PARTE TECNICA)
# ═══════════════════════════════════════════════════════════════════════════════

def obtener_trending_youtube(api_key: str, region: str = "ES", category_id: int = 0, max_results: int = 10) -> tuple:
    """Obtiene videos TRENDING de YouTube usando la Data API."""
    if not api_key:
        return [], None
    
    api_key = api_key.strip()
    
    try:
        url = "https://www.googleapis.com/youtube/v3/videos"
        params = {
            "part": "snippet,statistics",
            "chart": "mostPopular",
            "regionCode": region,
            "maxResults": max_results,
            "key": api_key,
        }
        
        if category_id > 0:
            params["videoCategoryId"] = str(category_id)
        
        response = requests.get(url, params=params, timeout=20)
        
        if response.status_code == 200:
            data = response.json()
            tendencias = []
            
            for item in data.get("items", []):
                snippet = item.get("snippet", {})
                stats = item.get("statistics", {})
                
                views = int(stats.get("viewCount", 0))
                
                score = 1
                if views >= 1000000:
                    score = 3
                elif views >= 100000:
                    score = 2
                
                tendencias.append({
                    "titulo": snippet.get("title", ""),
                    "canal": snippet.get("channelTitle", ""),
                    "views": views,
                    "views_fmt": f"{views:,}".replace(",", "."),
                    "fecha": snippet.get("publishedAt", "")[:10],
                    "score": score,
                    "fuente": "YouTube Trending",
                    "url": f"https://youtube.com/watch?v={item.get('id', '')}",
                })
            
            return tendencias, None
        elif response.status_code == 403:
            return [], "YouTube API: cuota excedida o key invalida"
        else:
            return [], f"YouTube API error {response.status_code}"
    
    except requests.exceptions.Timeout:
        return [], "YouTube API timeout"
    except Exception as e:
        error_msg = str(e)[:50]
        return [], f"YouTube: {error_msg}"


def obtener_noticias_currents(api_key: str, category: str = "", language: str = "es", max_results: int = 10) -> tuple:
    """Obtiene noticias TRENDING de Currents API."""
    if not api_key:
        return [], None
    
    api_key = api_key.strip()
    
    try:
        url = "https://api.currentsapi.services/v1/latest-news"
        params = {
            "apiKey": api_key,
            "language": language,
        }
        
        if category:
            params["category"] = category
        
        response = requests.get(url, params=params, timeout=20)
        
        if response.status_code == 200:
            data = response.json()
            noticias = []
            
            for item in data.get("news", [])[:max_results]:
                noticias.append({
                    "titulo": item.get("title", ""),
                    "descripcion": item.get("description", "")[:300] if item.get("description") else "",
                    "fuente": item.get("author", ""),
                    "fecha": item.get("published", "")[:10] if item.get("published") else "",
                    "url": item.get("url", ""),
                    "categoria": item.get("category", []),
                })
            
            return noticias, None
        
        return [], f"Currents API error {response.status_code}"
    
    except requests.exceptions.Timeout:
        return [], "Currents API timeout - servidor lento"
    except Exception as e:
        error_msg = str(e)[:50]
        return [], f"Currents: {error_msg}"


def buscar_tendencias_tavily(tema: str, nicho: str, api_key: str, pais: str = "España") -> dict:
    """Busca tendencias ESPECÍFICAS del tema/nicho usando Tavily."""
    if not api_key:
        return {"tendencias": [], "contexto": "", "noticias": []}
    
    try:
        url = "https://api.tavily.com/search"
        
        query_nicho = f"{tema} {nicho}" if nicho else tema
        query = f"{query_nicho} noticias tendencias viral hoy {pais}"
        
        payload = {
            "api_key": api_key,
            "query": query,
            "search_depth": "advanced",
            "include_answer": True,
            "max_results": 10,
        }
        
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            resultado = {
                "tendencias": [],
                "contexto": data.get("answer", ""),
                "noticias": [],
            }
            
            for r in data.get("results", []):
                titulo = r.get("title", "")
                contenido = r.get("content", "")[:400]
                
                if nicho:
                    nicho_lower = nicho.lower()
                    tema_lower = tema.lower()
                    texto_lower = (titulo + " " + contenido).lower()
                    
                    if nicho_lower not in texto_lower and tema_lower not in texto_lower:
                        continue
                
                resultado["tendencias"].append({
                    "tema": titulo[:80],
                    "contexto": contenido,
                    "url": r.get("url", ""),
                })
                
                resultado["noticias"].append({
                    "titulo": titulo,
                    "contenido": contenido,
                    "url": r.get("url", ""),
                })
            
            return resultado
        
        return {"tendencias": [], "contexto": "", "noticias": []}
        
    except Exception as e:
        return {"tendencias": [], "contexto": "", "noticias": [], "error": str(e)}


# ═══════════════════════════════════════════════════════════════════════════════
# GENERACIÓN DE IDEAS CON IA (SIN CAMBIOS - PARTE TECNICA)
# ═══════════════════════════════════════════════════════════════════════════════

SYSTEM_PROMPT = """Eres un experto en contenido viral para YouTube, TikTok e Instagram.

REGLA CRÍTICA #1: TODAS las ideas DEBEN ser sobre el NICHO/TEMA especificado.
Si el tema es "fútbol", TODAS las ideas deben ser de fútbol.
Si el tema es "anime", TODAS las ideas deben ser de anime.
NUNCA generes ideas de otros temas aunque aparezcan en las tendencias.

REGLA CRÍTICA #2: NO inventes datos, marcadores, resultados o hechos específicos.
Si no tienes datos exactos, usa términos genéricos.

REGLA CRÍTICA #3: Indica siempre la fecha aproximada y por qué es viral AHORA.

REGLA CRÍTICA #4: Prioriza las tendencias de YouTube Trending porque son videos que YA están siendo virales."""


def generar_ideas_con_ia(api_key: str, provider: str, prompt: str) -> str:
    """Genera ideas con Claude o DeepSeek."""
    
    api_key = api_key.strip() if api_key else ""
    
    if provider == "Claude":
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "content-type": "application/json",
                "anthropic-version": "2023-06-01"
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 6000,
                "system": SYSTEM_PROMPT,
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=180
        )
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and "content" in data and isinstance(data["content"], list) and len(data["content"]) > 0:
                return data["content"][0].get("text", "")
            raise Exception("Respuesta de API Claude con formato inesperado")
        elif response.status_code == 401:
            raise Exception("API key de Claude invalida. Verificala en Ajustes.")
        else:
            raise Exception(f"Error de conexion con Claude ({response.status_code})")
    
    else:
        response = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            },
            json={
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 6000,
                "temperature": 0.7
            },
            timeout=180
        )
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and "choices" in data and isinstance(data["choices"], list) and len(data["choices"]) > 0:
                message = data["choices"][0].get("message", {})
                if isinstance(message, dict):
                    return message.get("content", "")
            raise Exception("Respuesta de API DeepSeek con formato inesperado")
        elif response.status_code == 401:
            raise Exception("API key de DeepSeek invalida. Verificala en Ajustes.")
        else:
            raise Exception(f"Error de conexion con DeepSeek ({response.status_code})")


# ═══════════════════════════════════════════════════════════════════════════════
# INTERFAZ
# ═══════════════════════════════════════════════════════════════════════════════

class RadarTendenciasGUI:
    def __init__(self, master, embedded=False, parent_frame=None):
        self.master = master
        self.embedded = embedded
        self.parent_frame = parent_frame
        self.buscando = False
        self.cancelado = False
        self.ideas_data = []
        
        if not embedded:
            ctk.set_appearance_mode("dark")
            self.master.title(f"STUD.I.A - Radar + Ideas v{VERSION}")
            self.master.geometry("1200x950")
            self.master.configure(fg_color=COLORS["bg_dark"])
        
        self.crear_ui()
    
    def _update_status(self, text, progress=None, log_append=False):
        """Actualiza el status de forma segura desde cualquier thread."""
        def do_update():
            try:
                if hasattr(self, 'status_label'):
                    self.status_label.configure(text=text)
                
                if progress is not None and hasattr(self, 'progress_bar'):
                    self.progress_bar.set(progress)
                
                if log_append and hasattr(self, 'log_text'):
                    import datetime as dt
                    hora = dt.datetime.now().strftime("%H:%M:%S")
                    self.log_text.configure(state="normal")
                    self.log_text.insert("end", f"[{hora}] {text}\n")
                    self.log_text.see("end")
                    self.log_text.configure(state="disabled")
            except Exception:
                pass
        self.master.after(0, do_update)
    
    def _show_progress_area(self, show=True):
        """Muestra u oculta el área de progreso."""
        def do_show():
            try:
                if hasattr(self, 'progress_frame'):
                    if show:
                        self.progress_frame.pack(fill="x", pady=(0, 15), after=self.btn_buscar)
                        self.progress_bar.set(0)
                        self.progress_bar.start()
                        self.log_text.configure(state="normal")
                        self.log_text.delete("1.0", "end")
                        self.log_text.configure(state="disabled")
                    else:
                        self.progress_bar.stop()
                        self.progress_frame.pack_forget()
            except Exception:
                pass
        self.master.after(0, do_show)
    
    def _reset_button(self):
        """Resetea el botón a su estado normal."""
        try:
            if hasattr(self, 'btn_buscar'):
                self.btn_buscar.configure(state="normal", text="🚀  DETECTAR TENDENCIAS + GENERAR IDEAS")
            if hasattr(self, 'progress_bar'):
                self.progress_bar.stop()
                self.progress_bar.set(0)
            if hasattr(self, 'timeout_id'):
                try:
                    self.master.after_cancel(self.timeout_id)
                except Exception:
                    pass
        except Exception:
            pass

    def _cancelar_busqueda(self):
        """Cancela la búsqueda actual."""
        self.cancelado = True
        self._update_status("⚠️ Búsqueda cancelada por el usuario", log_append=True)
        self.buscando = False
        self._reset_button()
        self.master.after(1500, lambda: self._show_progress_area(False))

    def _mostrar_aviso_timeout(self):
        """Muestra aviso si la búsqueda está tardando mucho."""
        if self.buscando and hasattr(self, 'status_label'):
            try:
                self._update_status("⏳ La IA está tardando más de lo normal... Puedes cancelar y reintentar.", log_append=True)
            except Exception:
                pass

    def _set_ejemplo_tema(self, ejemplo: str):
        """Rellena el campo tema con un ejemplo."""
        self.input_tema.delete(0, "end")
        self.input_tema.insert(0, ejemplo)

    def _set_ejemplo_nicho(self, ejemplo: str):
        """Rellena el campo nicho con un ejemplo."""
        self.input_nicho.delete(0, "end")
        self.input_nicho.insert(0, ejemplo)

    def _formatear_error_api(self, error: str) -> str:
        """Convierte errores técnicos en mensajes amigables."""
        error_lower = error.lower()

        if "timeout" in error_lower or "timed out" in error_lower:
            return "La conexión tardó demasiado. Verifica tu internet o intenta de nuevo."

        if "401" in error or "invalid" in error_lower and "key" in error_lower:
            return "API Key inválida o expirada. Verifica tu configuración en Ajustes."

        if "403" in error or "cuota" in error_lower:
            return "Cuota de API excedida. Espera un momento o verifica tu plan."

        if "429" in error or "rate limit" in error_lower:
            return "Límite de peticiones alcanzado. Espera unos minutos."

        if "500" in error or "502" in error or "503" in error:
            return "Error en los servidores de la API. Intenta de nuevo en unos minutos."

        if "connection" in error_lower or "network" in error_lower:
            return "Error de conexión. Verifica tu internet."

        return error
    
    # ═══════════════════════════════════════════════════════════════════════════
    # HELPERS VISUALES (estilo thumbnails.py)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_seccion(self, parent, titulo, descripcion=None, color=None):
        """Crea una seccion/card con estilo ALTO CONTRASTE."""
        color = color or COLORS["primary"]
        
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(18, 12))
        
        ctk.CTkLabel(header, text=titulo, font=FONTS["subtitle"], text_color=color, anchor="w").pack(fill="x")
        if descripcion:
            ctk.CTkLabel(header, text=descripcion, font=FONTS["body"], text_color=COLORS["text_muted"], anchor="w").pack(fill="x", pady=(4, 0))
        
        return card
    
    def _crear_tip(self, parent, texto, tipo="info"):
        """Crea un tip/aviso visual MUY VISIBLE."""
        colores = {
            "info": (COLORS["info_light"], COLORS["info_dim"]),
            "success": (COLORS["success_light"], COLORS["success_dim"]),
            "warning": (COLORS["warning_light"], COLORS["warning_dim"]),
        }
        fg, bg = colores.get(tipo, colores["info"])
        
        tip_frame = ctk.CTkFrame(parent, fg_color=bg, corner_radius=10, border_width=1, border_color=fg)
        ctk.CTkLabel(
            tip_frame, 
            text=f"💡 {texto}", 
            font=FONTS["small"], 
            text_color=fg,
            wraplength=800
        ).pack(padx=16, pady=12, anchor="w")
        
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
        ctk.CTkLabel(icon_frame, text="📡", font=("Segoe UI", 28)).place(relx=0.5, rely=0.5, anchor="center")
        
        # Titulo y subtitulo
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", padx=20, fill="y")
        
        title_row = ctk.CTkFrame(title_frame, fg_color="transparent")
        title_row.pack(anchor="w")
        
        ctk.CTkLabel(
            title_row, 
            text="Radar + Ideas", 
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
            text_color=COLORS["primary_light"]
        ).pack(padx=10, pady=4)
        
        fecha_hoy = datetime.now().strftime("%d de %B de %Y")
        ctk.CTkLabel(
            title_frame, 
            text=f"📅 {fecha_hoy} • Tendencias virales 24-72h", 
            font=FONTS["body"], 
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(4, 0))
        
        # Leyenda de fuegos - LADO DERECHO
        legend_frame = ctk.CTkFrame(header, fg_color=COLORS["bg_card"], corner_radius=12)
        legend_frame.pack(side="right", pady=10)
        legend_inner = ctk.CTkFrame(legend_frame, fg_color="transparent")
        legend_inner.pack(padx=16, pady=10)
        
        legends = [
            ("🔥🔥🔥", "Muy viral", COLORS["fire_high"]),
            ("🔥🔥", "Viral", COLORS["fire_medium"]),
            ("🔥", "Tendencia", COLORS["fire_low"]),
        ]
        
        for i, (icon, label, color) in enumerate(legends):
            leg_frame = ctk.CTkFrame(legend_inner, fg_color="transparent")
            leg_frame.pack(side="left", padx=(0, 12) if i < 2 else 0)
            ctk.CTkLabel(leg_frame, text=f"{icon} {label}", font=FONTS["small"], text_color=color).pack()
        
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
        # STATUS DE APIs
        # ═══════════════════════════════════════════════════════════════════════
        
        apis_card = ctk.CTkFrame(self.scroll, fg_color=COLORS["bg_card"], corner_radius=14, border_width=1, border_color=COLORS["border"])
        apis_card.pack(fill="x", pady=(0, 16))
        
        apis_inner = ctk.CTkFrame(apis_card, fg_color="transparent")
        apis_inner.pack(fill="x", padx=20, pady=14)
        
        ctk.CTkLabel(apis_inner, text="🔌 Fuentes de datos:", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
        
        # Verificar APIs disponibles
        has_tavily = bool(config.get_api_key("tavily"))
        has_youtube = bool(config.get_api_key("youtube"))
        has_currents = bool(config.get_api_key("currents"))
        
        apis = [
            ("YouTube", has_youtube),
            ("Currents", has_currents),
            ("Tavily", has_tavily),
        ]
        
        for name, available in apis:
            badge_color = COLORS["success_dim"] if available else COLORS["bg_card_alt"]
            text_color = COLORS["success_light"] if available else COLORS["text_muted"]
            icon = "✅" if available else "❌"
            
            badge = ctk.CTkFrame(apis_inner, fg_color=badge_color, corner_radius=6)
            badge.pack(side="left", padx=(12, 0))
            ctk.CTkLabel(badge, text=f"{icon} {name}", font=FONTS["small"], text_color=text_color).pack(padx=10, pady=4)
        
        # Explicación de APIs para usuarios novatos
        api_help = ctk.CTkFrame(apis_card, fg_color=COLORS["bg_card_alt"], corner_radius=8)
        api_help.pack(fill="x", padx=20, pady=(0, 14))
        api_help_inner = ctk.CTkFrame(api_help, fg_color="transparent")
        api_help_inner.pack(fill="x", padx=12, pady=10)

        ctk.CTkLabel(
            api_help_inner,
            text="¿Qué hace cada fuente?",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        ).pack(anchor="w")

        api_descriptions = [
            ("YouTube", "Videos que están siendo virales AHORA en tu país"),
            ("Currents", "Noticias trending del día (para contexto)"),
            ("Tavily", "Búsqueda específica de tu nicho en internet"),
        ]

        for api_name, api_desc in api_descriptions:
            desc_frame = ctk.CTkFrame(api_help_inner, fg_color="transparent")
            desc_frame.pack(fill="x", pady=1)
            ctk.CTkLabel(desc_frame, text=f"• {api_name}:", font=FONTS["tiny"], text_color=COLORS["info_light"]).pack(side="left")
            ctk.CTkLabel(desc_frame, text=f" {api_desc}", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(side="left")

        if not (has_tavily or has_youtube or has_currents):
            self._crear_tip(self.scroll, "Configura APIs en Ajustes para obtener tendencias reales. Sin APIs, solo usará la IA con datos generales.", "warning").pack(fill="x", pady=(0, 16))
        
        # ═══════════════════════════════════════════════════════════════════════
        # CONFIGURACIÓN
        # ═══════════════════════════════════════════════════════════════════════
        
        config_card = self._crear_seccion(self.scroll, "⚙️ Configuracion", "Define tu tema, nicho y preferencias")
        config_card.pack(fill="x", pady=(0, 16))
        
        config_content = ctk.CTkFrame(config_card, fg_color="transparent")
        config_content.pack(fill="x", padx=20, pady=(0, 20))
        
        # Fila 1: Tema y Nicho
        row1 = ctk.CTkFrame(config_content, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 14))
        
        tema_frame = ctk.CTkFrame(row1, fg_color="transparent")
        tema_frame.pack(side="left", fill="x", expand=True, padx=(0, 12))
        ctk.CTkLabel(tema_frame, text="Tema principal *", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w")
        self.input_tema = ctk.CTkEntry(
            tema_frame,
            placeholder_text="Ej: deportes, anime, tecnologia...",
            height=46,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["primary"],
            border_width=2,
            text_color=COLORS["text"],
            corner_radius=12
        )
        self.input_tema.pack(fill="x", pady=(6, 0))
        ctk.CTkLabel(tema_frame, text="La categoría general de tu contenido", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(anchor="w", pady=(2, 0))

        # Ejemplos clickeables para Tema
        tema_ejemplos = ctk.CTkFrame(tema_frame, fg_color="transparent")
        tema_ejemplos.pack(anchor="w", pady=(4, 0))
        ctk.CTkLabel(tema_ejemplos, text="Probar:", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="left")
        for ejemplo in ["anime", "futbol", "gaming", "tech"]:
            btn = ctk.CTkButton(
                tema_ejemplos,
                text=ejemplo,
                fg_color=COLORS["bg_card_alt"],
                hover_color=COLORS["primary_dim"],
                text_color=COLORS["text_muted"],
                font=FONTS["tiny"],
                height=22,
                width=50,
                corner_radius=4,
                command=lambda e=ejemplo: self._set_ejemplo_tema(e)
            )
            btn.pack(side="left", padx=(4, 0))

        nicho_frame = ctk.CTkFrame(row1, fg_color="transparent")
        nicho_frame.pack(side="left", fill="x", expand=True, padx=(12, 0))
        ctk.CTkLabel(nicho_frame, text="Nicho especifico (recomendado)", font=FONTS["body_bold"], text_color=COLORS["text"]).pack(anchor="w")
        self.input_nicho = ctk.CTkEntry(
            nicho_frame,
            placeholder_text="Ej: Real Madrid, Naruto, iPhone...",
            height=46,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            border_width=2,
            text_color=COLORS["text"],
            corner_radius=12
        )
        self.input_nicho.pack(fill="x", pady=(6, 0))
        ctk.CTkLabel(nicho_frame, text="Opcional: algo más específico dentro del tema", font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(anchor="w", pady=(2, 0))

        # Ejemplos clickeables para Nicho
        nicho_ejemplos = ctk.CTkFrame(nicho_frame, fg_color="transparent")
        nicho_ejemplos.pack(anchor="w", pady=(4, 0))
        ctk.CTkLabel(nicho_ejemplos, text="Probar:", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(side="left")
        for ejemplo in ["One Piece", "Messi", "Fortnite", "iPhone"]:
            btn = ctk.CTkButton(
                nicho_ejemplos,
                text=ejemplo,
                fg_color=COLORS["bg_card_alt"],
                hover_color=COLORS["primary_dim"],
                text_color=COLORS["text_muted"],
                font=FONTS["tiny"],
                height=22,
                corner_radius=4,
                command=lambda e=ejemplo: self._set_ejemplo_nicho(e)
            )
            btn.pack(side="left", padx=(4, 0))
        
        # Fila 2: Selectores
        row2 = ctk.CTkFrame(config_content, fg_color="transparent")
        row2.pack(fill="x")
        
        selectores = [
            ("Pais", ["🇪🇸 España", "🇲🇽 Mexico", "🇦🇷 Argentina", "🇺🇸 USA"], "🇪🇸 España", 140),
            ("Plataforma", ["YouTube", "TikTok", "Instagram"], "YouTube", 120),
            ("Formato", ["Shorts/Reels", "Videos largos"], "Shorts/Reels", 140),
            ("Estilo", ["🔥 Viral", "📚 Educativo", "😂 Humor"], "🔥 Viral", 130),
            ("Ideas", ["3 ideas", "5 ideas", "7 ideas"], "3 ideas", 100),
        ]
        
        self.combos = {}
        for nombre, valores, default, width in selectores:
            frame = ctk.CTkFrame(row2, fg_color="transparent")
            frame.pack(side="left", padx=(0, 14))
            ctk.CTkLabel(frame, text=nombre, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
            combo = ctk.CTkComboBox(
                frame, 
                values=valores, 
                width=width, 
                height=40, 
                fg_color=COLORS["bg_input"], 
                border_color=COLORS["border"],
                border_width=2,
                button_color=COLORS["primary"], 
                dropdown_fg_color=COLORS["bg_card"], 
                corner_radius=10
            )
            combo.set(default)
            combo.pack(pady=(4, 0))
            self.combos[nombre] = combo
        
        # ═══════════════════════════════════════════════════════════════════════
        # GUÍA PASO A PASO
        # ═══════════════════════════════════════════════════════════════════════

        guia_frame = ctk.CTkFrame(self.scroll, fg_color=COLORS["bg_card"], corner_radius=12, border_width=1, border_color=COLORS["info"])
        guia_frame.pack(fill="x", pady=(0, 16))

        guia_inner = ctk.CTkFrame(guia_frame, fg_color="transparent")
        guia_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(guia_inner, text="Como funciona (3 pasos)", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(anchor="w")

        pasos_frame = ctk.CTkFrame(guia_inner, fg_color="transparent")
        pasos_frame.pack(fill="x", pady=(8, 0))

        pasos = [
            ("1", "Escribe tu tema", "anime, futbol, tech..."),
            ("2", "Clic en el boton", "Buscamos tendencias reales"),
            ("3", "Copia las ideas", "Listas para crear tu video"),
        ]

        for num, titulo, desc in pasos:
            paso_item = ctk.CTkFrame(pasos_frame, fg_color="transparent")
            paso_item.pack(side="left", padx=(0, 25))

            num_badge = ctk.CTkFrame(paso_item, fg_color=COLORS["info"], width=24, height=24, corner_radius=12)
            num_badge.pack(side="left")
            num_badge.pack_propagate(False)
            ctk.CTkLabel(num_badge, text=num, font=FONTS["tiny"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")

            texto_frame = ctk.CTkFrame(paso_item, fg_color="transparent")
            texto_frame.pack(side="left", padx=(8, 0))
            ctk.CTkLabel(texto_frame, text=titulo, font=FONTS["small"], text_color=COLORS["text"]).pack(anchor="w")
            ctk.CTkLabel(texto_frame, text=desc, font=FONTS["tiny"], text_color=COLORS["text_dim"]).pack(anchor="w")

        # ═══════════════════════════════════════════════════════════════════════
        # BOTÓN PRINCIPAL
        # ═══════════════════════════════════════════════════════════════════════

        self.btn_buscar = ctk.CTkButton(
            self.scroll,
            text="🚀  DETECTAR TENDENCIAS + GENERAR IDEAS",
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color="#000000",
            font=("Segoe UI", 16, "bold"),
            height=56,
            corner_radius=14,
            command=self.ejecutar_busqueda
        )
        self.btn_buscar.pack(fill="x", pady=(0, 16))
        
        # ═══════════════════════════════════════════════════════════════════════
        # ÁREA DE PROGRESO (oculta inicialmente)
        # ═══════════════════════════════════════════════════════════════════════
        
        self.progress_frame = ctk.CTkFrame(self.scroll, fg_color=COLORS["bg_card"], corner_radius=14, border_width=1, border_color=COLORS["primary"])
        
        progress_inner = ctk.CTkFrame(self.progress_frame, fg_color="transparent")
        progress_inner.pack(fill="x", padx=20, pady=18)
        
        progress_header = ctk.CTkFrame(progress_inner, fg_color="transparent")
        progress_header.pack(fill="x", pady=(0, 12))
        
        ctk.CTkLabel(progress_header, text="⏳ PROCESANDO", font=FONTS["subtitle"], text_color=COLORS["primary"]).pack(side="left")

        # Botón cancelar
        self.btn_cancelar = ctk.CTkButton(
            progress_header,
            text="✕ Cancelar",
            fg_color=COLORS["error"],
            hover_color=COLORS["error_light"],
            text_color="#FFFFFF",
            font=FONTS["small"],
            height=32,
            width=100,
            corner_radius=8,
            command=self._cancelar_busqueda
        )
        self.btn_cancelar.pack(side="right")
        
        self.status_label = ctk.CTkLabel(
            progress_inner, 
            text="Iniciando...", 
            font=FONTS["body_bold"], 
            text_color=COLORS["text"]
        )
        self.status_label.pack(anchor="w", pady=(0, 12))
        
        self.progress_bar = ctk.CTkProgressBar(
            progress_inner,
            width=400,
            height=10,
            fg_color=COLORS["bg_input"],
            progress_color=COLORS["primary"],
            corner_radius=5,
            mode="indeterminate"
        )
        self.progress_bar.pack(fill="x", pady=(0, 12))
        self.progress_bar.set(0)
        
        ctk.CTkLabel(progress_inner, text="📋 Log de actividad:", font=FONTS["body_bold"], text_color=COLORS["text_muted"]).pack(anchor="w", pady=(6, 4))
        
        self.log_text = ctk.CTkTextbox(
            progress_inner,
            height=110,
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_secondary"],
            font=FONTS["mono_small"],
            corner_radius=10
        )
        self.log_text.pack(fill="x")
        self.log_text.configure(state="disabled")
        
        # ═══════════════════════════════════════════════════════════════════════
        # CONTENEDOR DE IDEAS
        # ═══════════════════════════════════════════════════════════════════════
        
        self.ideas_container = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.ideas_container.pack(fill="x", pady=(0, 20))
    
    # ═══════════════════════════════════════════════════════════════════════════
    # METODOS FUNCIONALES (SIN CAMBIOS - PARTE TECNICA)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def ejecutar_busqueda(self):
        """Ejecuta la búsqueda y genera ideas."""
        # Detección de estado inconsistente
        if self.buscando:
            try:
                btn_state = str(self.btn_buscar.cget("state"))
                if btn_state == "normal":
                    # Estado inconsistente, resetear
                    self.buscando = False
                else:
                    return
            except Exception:
                return
        
        tema = self.input_tema.get().strip()
        if not tema:
            messagebox.showwarning("Aviso", "Escribe un tema para generar ideas")
            return
        
        api_key = config.get_api_key("claude")
        api_key = api_key.strip() if api_key else ""
        provider = "Claude"
        if not api_key:
            api_key = config.get_api_key("deepseek")
            api_key = api_key.strip() if api_key else ""
            provider = "DeepSeek"
        
        if not api_key:
            messagebox.showwarning("Aviso", "Configura tu API de Claude o DeepSeek en Ajustes")
            return
        
        self.buscando = True
        self.cancelado = False
        self.btn_buscar.configure(state="disabled", text="⏳ Analizando tendencias...")

        self._show_progress_area(True)
        self._update_status("🔍 Iniciando busqueda...", log_append=True)

        # Timer para aviso si tarda mucho (45 segundos)
        self.timeout_id = self.master.after(45000, self._mostrar_aviso_timeout)
        
        for widget in self.ideas_container.winfo_children():
            widget.destroy()
        
        def proceso():
            try:
                if self.cancelado:
                    return

                nicho = self.input_nicho.get().strip()
                
                pais_map = {
                    "🇪🇸 España": ("ES", "España"),
                    "🇲🇽 Mexico": ("MX", "México"),
                    "🇦🇷 Argentina": ("AR", "Argentina"),
                    "🇺🇸 USA": ("US", "Estados Unidos"),
                }
                pais_code, pais_nombre = pais_map.get(self.combos["Pais"].get(), ("ES", "España"))
                
                plataforma = self.combos["Plataforma"].get()
                formato = self.combos["Formato"].get()
                estilo = self.combos["Estilo"].get()
                cantidad = int(self.combos["Ideas"].get().split()[0])
                
                fecha_hoy = datetime.now()
                fecha_str = fecha_hoy.strftime("%d de %B de %Y")
                
                yt_category = detectar_categoria_youtube(tema, nicho)
                currents_category = detectar_categoria_currents(tema, nicho)
                
                errores_api = []
                
                # YouTube Trending
                youtube_trending = []
                youtube_key = config.get_api_key("youtube")
                youtube_key = youtube_key.strip() if youtube_key else ""
                
                if youtube_key:
                    self._update_status("📺 Obteniendo videos virales de YouTube...", progress=0.15, log_append=True)
                    youtube_trending, yt_err = obtener_trending_youtube(youtube_key, pais_code, yt_category, 15)
                    if yt_err:
                        errores_api.append(f"YouTube: {yt_err}")
                        self._update_status(f"⚠️ {yt_err[:40]} - Continuando...", log_append=True)
                    else:
                        self._update_status(f"✅ YouTube: {len(youtube_trending)} videos encontrados", log_append=True)
                
                # Currents News
                currents_news = []
                currents_key = config.get_api_key("currents")
                currents_key = currents_key.strip() if currents_key else ""
                
                if currents_key:
                    self._update_status("📰 Obteniendo noticias trending...", progress=0.30, log_append=True)
                    currents_news, curr_err = obtener_noticias_currents(currents_key, currents_category, "es", 10)
                    if curr_err:
                        errores_api.append(f"Currents: {curr_err}")
                        self._update_status(f"⚠️ {curr_err[:40]} - Continuando...", log_append=True)
                    else:
                        self._update_status(f"✅ Currents: {len(currents_news)} noticias encontradas", log_append=True)
                
                # Tavily
                tavily_data = {"tendencias": [], "contexto": "", "noticias": []}
                tavily_key = config.get_api_key("tavily")
                tavily_key = tavily_key.strip() if tavily_key else ""
                
                if tavily_key:
                    self._update_status(f"🔍 Buscando tendencias de {tema} {nicho}...", progress=0.45, log_append=True)
                    try:
                        tavily_data = buscar_tendencias_tavily(tema, nicho, tavily_key, pais_nombre)
                        self._update_status(f"✅ Tavily: contexto obtenido", log_append=True)
                    except Exception as tav_err:
                        errores_api.append(f"Tavily: {str(tav_err)[:30]}")
                        self._update_status(f"⚠️ Tavily error - Continuando...", log_append=True)
                
                # Verificar cancelación antes de llamar a la IA
                if self.cancelado:
                    return

                # Construir prompt
                self._update_status(f"🤖 Generando {cantidad} ideas con {provider}...", progress=0.60, log_append=True)
                self._update_status(f"⏳ Esperando respuesta de {provider} (puede tardar 30-60s)...", log_append=True)
                
                youtube_texto = ""
                if youtube_trending:
                    youtube_texto = "\n🔴 VIDEOS VIRALES AHORA EN YOUTUBE (trending):\n"
                    for v in youtube_trending[:8]:
                        fuegos = "🔥" * v.get("score", 1)
                        youtube_texto += f"• [{v['views_fmt']} views] {v['titulo']} ({v['canal']}) {fuegos}\n"
                
                currents_texto = ""
                if currents_news:
                    currents_texto = "\n📰 NOTICIAS TRENDING:\n"
                    for n in currents_news[:5]:
                        currents_texto += f"• {n['titulo']}\n  {n['descripcion'][:100]}...\n"
                
                tavily_texto = ""
                if tavily_data["contexto"]:
                    tavily_texto = f"\n🔍 CONTEXTO ACTUALIZADO:\n{tavily_data['contexto'][:500]}\n"
                if tavily_data["noticias"]:
                    tavily_texto += "\n📌 INFORMACIÓN ESPECÍFICA DEL NICHO:\n"
                    for n in tavily_data["noticias"][:4]:
                        tavily_texto += f"• {n['titulo']}\n  {n['contenido'][:120]}...\n"
                
                prompt = f"""📅 FECHA ACTUAL: {fecha_str}

══════════════════════════════════════════════════════════
🎯 TEMA Y NICHO (OBLIGATORIO - TODAS LAS IDEAS DEBEN SER DE ESTO):
══════════════════════════════════════════════════════════
• Tema principal: {tema.upper()}
• Nicho específico: {nicho.upper() if nicho else tema.upper()}
• País: {pais_nombre}

⚠️ IMPORTANTE: TODAS las {cantidad} ideas DEBEN ser EXCLUSIVAMENTE sobre {nicho.upper() if nicho else tema.upper()}.
{youtube_texto}
{currents_texto}
{tavily_texto}

══════════════════════════════════════════════════════════
📱 CONFIGURACIÓN:
══════════════════════════════════════════════════════════
• Plataforma: {plataforma} ({formato})
• Estilo: {estilo}

══════════════════════════════════════════════════════════
📝 GENERA {cantidad} IDEAS (formato exacto):
══════════════════════════════════════════════════════════

Para CADA idea usa este formato:

---
## 💡 IDEA #[N]

**SCORE_VIRAL:** [1, 2 o 3]

**FECHA_EVENTO:** [Ej: "19 de enero" / "Última semana" / "Ahora mismo"]

**TÍTULO:** [5-7 palabras con gancho]

**HOOK:** "[Frase para los primeros 3 segundos]"

**QUÉ ESTÁ PASANDO:**
[80-100 palabras sobre el contexto, basándote en los videos/noticias trending que te proporcioné]

**POR QUÉ ES VIRAL:**
• Emoción: [curiosidad/sorpresa/humor/etc]
• Timing: [Por qué ahora]
• Audiencia: [A quién le interesa]

**ESTRUCTURA:**
1. Hook (3s)
2. Contexto (15s)
3. Desarrollo (30s)
4. Giro (10s)
5. CTA (5s)

**THUMBNAIL:** [Descripción visual]

**INFO PARA GUIÓN:**
[150-200 palabras con TODA la info necesaria para escribir un guión]

---

PRIORIZA: Los videos de YouTube Trending porque YA están siendo virales.
TODAS las ideas sobre: {nicho.upper() if nicho else tema.upper()}"""

                resultado = generar_ideas_con_ia(api_key, provider, prompt)

                # Verificar cancelación después de recibir respuesta
                if self.cancelado:
                    return

                if resultado and len(resultado) > 50:
                    self._update_status(f"✅ Respuesta de {provider} recibida ({len(resultado)} caracteres)", log_append=True)
                    self.master.after(0, lambda r=resultado: self.mostrar_ideas(r))
                else:
                    self._update_status(f"⚠️ Respuesta vacia o muy corta de {provider}", log_append=True)
                    self.master.after(0, lambda: messagebox.showwarning("Aviso", f"La respuesta de {provider} fue vacia o muy corta. Intenta de nuevo."))
                
                fuentes = []
                if youtube_trending: fuentes.append(f"YouTube ({len(youtube_trending)})")
                if currents_news: fuentes.append(f"Currents ({len(currents_news)})")
                if tavily_data["noticias"]: fuentes.append(f"Tavily ({len(tavily_data['noticias'])})")
                fuentes_str = " + ".join(fuentes) if fuentes else "Solo IA"
                
                hora_actual = datetime.now().strftime('%H:%M')
                final_msg = f"✅ {cantidad} ideas generadas • {fuentes_str} • {hora_actual}"
                self._update_status(final_msg, progress=1.0, log_append=True)
                
                self.master.after(2000, lambda: self._show_progress_area(False))
                
            except Exception as e:
                if self.cancelado:
                    return
                error_msg = self._formatear_error_api(str(e))
                self._update_status(f"❌ Error: {error_msg[:80]}", log_append=True)
                self._update_status(f"💡 Tip: Verifica tu API key en Ajustes", log_append=True)
                self.master.after(0, lambda em=error_msg: messagebox.showerror("Error", f"Error al generar ideas:\n\n{em}"))
            
            finally:
                self.buscando = False
                self.master.after(0, self._reset_button)
        
        thread = threading.Thread(target=proceso, daemon=True)
        thread.start()
    
    def mostrar_ideas(self, resultado):
        """Muestra las ideas generadas."""
        for widget in self.ideas_container.winfo_children():
            widget.destroy()
        
        partes = re.split(r'(?=---\s*\n##\s*💡\s*IDEA|(?<=\n)##\s*💡\s*IDEA)', resultado)
        ideas = [p.strip() for p in partes if p.strip() and "IDEA" in p.upper()]
        
        if not ideas:
            ideas = [resultado]
        
        self.ideas_data = ideas
        
        colores = [COLORS["primary"], COLORS["cyan"], COLORS["purple"], COLORS["green"], COLORS["pink"], COLORS["warning"]]
        
        for i, idea_texto in enumerate(ideas):
            self.crear_card_idea(idea_texto, i + 1, colores[i % len(colores)])
    
    def crear_card_idea(self, idea_texto: str, numero: int, color: str):
        """Crea una card para una idea."""
        
        score = 2
        score_match = re.search(r'\*\*SCORE_VIRAL:\*\*\s*(\d)', idea_texto)
        if score_match:
            score = int(score_match.group(1))
        
        fuegos = "🔥" * min(score, 3)
        
        if score >= 3:
            score_color = COLORS["fire_high"]
            score_text = "Muy viral"
        elif score >= 2:
            score_color = COLORS["fire_medium"]
            score_text = "Viral"
        else:
            score_color = COLORS["fire_low"]
            score_text = "Tendencia"
        
        titulo = f"Idea #{numero}"
        titulo_match = re.search(r'\*\*TÍTULO:\*\*\s*(.+?)(?:\n|$)', idea_texto)
        if titulo_match:
            titulo = titulo_match.group(1).strip().replace("*", "")[:55]
        
        fecha = ""
        fecha_match = re.search(r'\*\*FECHA_EVENTO:\*\*\s*(.+?)(?:\n|$)', idea_texto)
        if fecha_match:
            fecha = fecha_match.group(1).strip().replace("*", "")
        
        # Card
        card = ctk.CTkFrame(self.ideas_container, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        card.pack(fill="x", pady=10)
        
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=24, pady=20)
        
        # Header
        header = ctk.CTkFrame(inner, fg_color="transparent")
        header.pack(fill="x", pady=(0, 12))
        
        num_frame = ctk.CTkFrame(header, fg_color=color, width=36, height=36, corner_radius=10)
        num_frame.pack(side="left")
        num_frame.pack_propagate(False)
        ctk.CTkLabel(num_frame, text=str(numero), font=FONTS["body_bold"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
        
        score_frame = ctk.CTkFrame(header, fg_color=COLORS["bg_card_alt"], corner_radius=8, border_width=1, border_color=score_color)
        score_frame.pack(side="left", padx=(10, 0))
        ctk.CTkLabel(score_frame, text=f" {fuegos} {score_text} ", font=FONTS["body"], text_color=score_color).pack(padx=10, pady=4)
        
        ctk.CTkLabel(header, text=titulo, font=FONTS["subtitle"], text_color=COLORS["text"]).pack(side="left", padx=(14, 0))
        
        if fecha:
            fecha_badge = ctk.CTkFrame(header, fg_color=COLORS["bg_card_alt"], corner_radius=6)
            fecha_badge.pack(side="left", padx=(12, 0))
            ctk.CTkLabel(fecha_badge, text=f"📅 {fecha}", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(padx=8, pady=3)
        
        copy_btn = ctk.CTkButton(
            header,
            text="📋 Copiar",
            fg_color=COLORS["bg_card_alt"],
            hover_color=COLORS["bg_hover"],
            text_color=COLORS["text_secondary"],
            width=90,
            height=32,
            corner_radius=8,
            font=FONTS["small"],
            border_width=1,
            border_color=COLORS["border"],
            command=lambda t=idea_texto, n=numero: self.copiar_idea(t, n)
        )
        copy_btn.pack(side="right")
        
        # Contenido
        content_text = ctk.CTkTextbox(
            inner,
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
            fg_color=COLORS["bg_card_alt"],
            height=200,
            corner_radius=12,
            wrap="word"
        )
        content_text.pack(fill="x")
        content_text.insert("1.0", idea_texto)
        content_text.configure(state="disabled")
    
    def copiar_idea(self, texto: str, numero: int):
        """Copia una idea."""
        try:
            self.master.clipboard_clear()
            self.master.clipboard_append(texto)
            messagebox.showinfo("Copiado", f"✅ Idea #{numero} copiada")
        except Exception:
            pass


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA STUD.I.A
# ═══════════════════════════════════════════════════════════════════════════════

def crear_modulo(parent_frame, root):
    """Crea el modulo embebido en STUD.I.A."""
    return RadarTendenciasGUI(root, embedded=True, parent_frame=parent_frame)


# ═══════════════════════════════════════════════════════════════════════════════
# STANDALONE
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title(f"STUD.I.A - Radar + Ideas v{VERSION}")
    root.geometry("1200x950")
    root.configure(fg_color=COLORS["bg_dark"])
    RadarTendenciasGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
