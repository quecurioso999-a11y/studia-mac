#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║           STUD.I.A ULTIMATE - VIDEO AUTOMATION MODULE                         ║
║              Browser Automation para VEO 3.1 / Google Flow                    ║
╚═══════════════════════════════════════════════════════════════════════════════╝

FUNCIONALIDADES:
- Carga JSON de escenas generado por el módulo de Prompts
- Abre Chrome automatizado (Selenium)
- Navega a Google Flow (labs.google/fx/tools/flow)
- Para cada escena: copia prompt → pega → genera → descarga
- Organiza videos en carpetas por proyecto
- Genera audio en paralelo con Edge TTS (gratis)
- Soporta múltiples proveedores: VEO 3.1, Midjourney, Meta.ai, etc.

REQUISITOS:
pip install selenium webdriver-manager edge-tts
"""

import os
import sys
import json
import time
import asyncio
import threading
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List, Callable
from dataclasses import dataclass, field

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox

# Importar sistema compartido
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from shared.config import config
    from shared.data import shared_data, get_current_prompts
    from shared.theme import THEME, FONTS as SHARED_FONTS
    STANDALONE = False
except ImportError:
    STANDALONE = True

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN VISUAL
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    "bg_dark": "#0d0d12",
    "bg_medium": "#13131a",
    "bg_light": "#1a1a24",
    "bg_card": "#1e1e2a",
    "bg_input": "#16162a",
    "bg_hover": "#252535",
    "primary": "#6366f1",
    "primary_hover": "#818cf8",
    "secondary": "#8b5cf6",
    "cyan": "#00d4ff",
    "green": "#22c55e",
    "yellow": "#f59e0b",
    "orange": "#f97316",
    "red": "#ef4444",
    "text": "#f8fafc",
    "text_secondary": "#cbd5e1",
    "text_muted": "#64748b",
    "border": "#2d2d3a",
}

FONTS = {
    "title": ("Segoe UI", 20, "bold"),
    "subtitle": ("Segoe UI", 14, "bold"),
    "body": ("Segoe UI", 12),
    "small": ("Segoe UI", 11),
    "tiny": ("Segoe UI", 10),
    "mono": ("Consolas", 11),
    "mono_small": ("Consolas", 10),
}

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE PROVEEDORES
# ═══════════════════════════════════════════════════════════════════════════════

PROVIDERS = {
    "veo31": {
        "name": "VEO 3.1 (Google Flow)",
        "url": "https://labs.google/fx/tools/flow",
        "type": "video",
        "requires_login": True,
        "wait_time": 120,
        "description": "Google Flow - Videos con audio nativo (GRATIS)"
    },
    "sora2": {
        "name": "Sora 2 (OpenAI)",
        "url": "https://sora.chatgpt.com/profile",
        "type": "video",
        "requires_login": True,
        "wait_time": 180,
        "description": "OpenAI Sora 2 - Videos de alta calidad (ChatGPT Plus)"
    },
    "midjourney": {
        "name": "Midjourney",
        "url": "https://discord.com/channels/@me",
        "type": "image",
        "requires_login": True,
        "wait_time": 60,
        "description": "Midjourney via Discord"
    },
    "meta_ai": {
        "name": "Meta AI",
        "url": "https://www.meta.ai/",
        "type": "image",
        "requires_login": False,
        "wait_time": 30,
        "description": "Meta AI Imagine"
    },
    "whisk": {
        "name": "Whisk",
        "url": "https://labs.google/fx/tools/whisk",
        "type": "image",
        "requires_login": True,
        "wait_time": 45,
        "description": "Google Whisk"
    },
}

# ═══════════════════════════════════════════════════════════════════════════════
# EDGE TTS - Voces disponibles en español
# ═══════════════════════════════════════════════════════════════════════════════

EDGE_TTS_VOICES = {
    "es-ES": [
        ("es-ES-AlvaroNeural", "Alvaro (España, Masculino)"),
        ("es-ES-ElviraNeural", "Elvira (España, Femenino)"),
        ("es-ES-AbrilNeural", "Abril (España, Femenino)"),
        ("es-ES-ArnauNeural", "Arnau (España, Masculino)"),
    ],
    "es-MX": [
        ("es-MX-JorgeNeural", "Jorge (México, Masculino)"),
        ("es-MX-DaliaNeural", "Dalia (México, Femenino)"),
        ("es-MX-BeatrizNeural", "Beatriz (México, Femenino)"),
        ("es-MX-CecilioNeural", "Cecilio (México, Masculino)"),
    ],
    "es-AR": [
        ("es-AR-TomasNeural", "Tomas (Argentina, Masculino)"),
        ("es-AR-ElenaNeural", "Elena (Argentina, Femenino)"),
    ],
}


# ═══════════════════════════════════════════════════════════════════════════════
# DATACLASSES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class Escena:
    """Representa una escena del JSON."""
    numero: int
    texto_es: str
    prompt_en: str
    negative_prompt: str = ""
    image_prompts: List[str] = field(default_factory=list)
    video_prompt: str = ""
    audio_path: str = ""
    video_path: str = ""
    image_paths: List[str] = field(default_factory=list)
    status: str = "pending"
    error_reason: str = ""  # Razón del error si falló


@dataclass
class Proyecto:
    """Representa un proyecto completo."""
    nombre: str
    carpeta: str
    escenas: List[Escena] = field(default_factory=list)
    created_at: str = ""
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        Path(self.carpeta).mkdir(parents=True, exist_ok=True)
        (Path(self.carpeta) / "videos").mkdir(exist_ok=True)
        (Path(self.carpeta) / "audio").mkdir(exist_ok=True)
        (Path(self.carpeta) / "images").mkdir(exist_ok=True)


# ═══════════════════════════════════════════════════════════════════════════════
# BROWSER AUTOMATION (LÓGICA TÉCNICA - SIN CAMBIOS)
# ═══════════════════════════════════════════════════════════════════════════════

class BrowserAutomation:
    """Controlador de browser automation con Selenium."""
    
    # Detectar plataforma
    import platform as _platform
    IS_MAC = _platform.system() == "Darwin"
    IS_WINDOWS = _platform.system() == "Windows"
    
    # Rutas de Chrome según plataforma
    if IS_MAC:
        CHROME_PORTABLE_PATHS = [
            Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
            Path.home() / "Applications" / "Google Chrome.app" / "Contents" / "MacOS" / "Google Chrome",
            Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
        ]
    else:  # Windows
        CHROME_PORTABLE_PATHS = [
            Path(__file__).parent.parent / "chrome" / "chrome.exe",
            Path(__file__).parent.parent / "chrome" / "chrome-win64" / "chrome.exe",
            Path(__file__).parent.parent.parent / "chrome" / "chrome.exe",
            Path.home() / "studia_chrome" / "chrome.exe",
            Path.home() / "Desktop" / "studia_ultimate" / "chrome" / "chrome.exe",
        ]
    
    def __init__(self, headless: bool = False, download_folder: str = None, chrome_path: str = None):
        self.headless = headless
        self.download_folder = download_folder or str(Path.home() / "Downloads")
        self.chrome_path = chrome_path
        self.driver = None
        self.wait = None
        self.last_error = None
    
    def encontrar_chrome_portable(self) -> Optional[str]:
        """Busca Chrome Portable en las rutas conocidas."""
        if self.chrome_path and Path(self.chrome_path).exists():
            return self.chrome_path

        for path in self.CHROME_PORTABLE_PATHS:
            if path.exists():
                print(f"✓ Chrome Portable encontrado: {path}")
                return str(path)

        return None

    def encontrar_chromedriver(self) -> Optional[str]:
        """Busca ChromeDriver en las rutas conocidas."""
        if self.IS_MAC:
            rutas = [
                Path("/usr/local/bin/chromedriver"),
                Path("/opt/homebrew/bin/chromedriver"),
                Path.home() / "bin" / "chromedriver",
                Path.home() / ".local" / "bin" / "chromedriver",
            ]
        else:  # Windows
            rutas = [
                Path(__file__).parent.parent / "chrome" / "chromedriver.exe",
                Path(__file__).parent / "chrome" / "chromedriver.exe",
                Path.home() / "studia_chrome" / "chromedriver.exe",
                Path.home() / "Desktop" / "studia_ultimate" / "chrome" / "chromedriver.exe",
            ]
        for path in rutas:
            if path.exists():
                return str(path)
        return None

    def iniciar_chrome(self, use_portable: bool = True) -> bool:
        """Inicia Chrome o se conecta a uno existente con depuración remota."""
        try:
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium import webdriver
            from selenium.webdriver.chrome.service import Service
            from selenium.webdriver.chrome.options import Options

            # OPCIÓN 1: Intentar conectarse a Chrome existente con depuración remota (puerto 9222)
            # NOTA: Esta opción puede fallar con VPN activo
            try:
                import socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex(('127.0.0.1', 9222))
                sock.close()

                if result == 0:
                    print("[BROWSER] Intentando conectar a Chrome existente (puerto 9222)...")
                    import time
                    time.sleep(1)

                    options = Options()
                    options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")

                    chromedriver_path = self.encontrar_chromedriver()
                    if chromedriver_path:
                        service = Service(chromedriver_path)
                        self.driver = webdriver.Chrome(service=service, options=options)
                    else:
                        self.driver = webdriver.Chrome(options=options)

                    time.sleep(1)
                    self.wait = WebDriverWait(self.driver, 30)
                    url = self.driver.current_url
                    print(f"[OK] Conectado a Chrome existente! URL: {url[:50]}...")
                    return True
                else:
                    print("[INFO] Puerto 9222 no disponible, iniciando Chrome nuevo...")
            except Exception as e:
                print(f"[INFO] Error conectando a Chrome existente: {str(e)[:80]}")
                print("[INFO] Usando Chrome nuevo con anti-detección...")

            # OPCIÓN 2: Si hay Chrome Portable, usar Selenium normal primero (más estable)
            chrome_binary = None
            chromedriver_path = None

            if use_portable:
                chrome_binary = self.encontrar_chrome_portable()
                if chrome_binary:
                    # En Mac, chromedriver no está junto a Chrome, usar la función de búsqueda
                    if self.IS_MAC:
                        chromedriver_path = self.encontrar_chromedriver()
                    else:
                        chromedriver_path = Path(chrome_binary).parent / "chromedriver.exe"
                    if chromedriver_path and (isinstance(chromedriver_path, str) or chromedriver_path.exists()):
                        print(f"[BROWSER] Usando Chrome Portable con Selenium normal...")
                        print(f"  Chrome: {chrome_binary}")
                        print(f"  Driver: {chromedriver_path}")

                        try:
                            from selenium import webdriver
                            from selenium.webdriver.chrome.service import Service
                            from selenium.webdriver.chrome.options import Options

                            options = Options()
                            options.binary_location = chrome_binary

                            prefs = {
                                "download.default_directory": self.download_folder,
                                "download.prompt_for_download": False,
                                "download.directory_upgrade": True,
                                "safebrowsing.enabled": True
                            }
                            options.add_experimental_option("prefs", prefs)
                            options.add_experimental_option("excludeSwitches", ["enable-automation"])
                            options.add_experimental_option("useAutomationExtension", False)
                            options.add_argument("--disable-blink-features=AutomationControlled")
                            options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36")

                            # Usar perfil aislado para no interferir con Chrome del usuario
                            user_data_dir = Path(chrome_binary).parent / "User Data"
                            options.add_argument(f"--user-data-dir={user_data_dir}")

                            if self.headless:
                                options.add_argument("--headless=new")

                            service = Service(str(chromedriver_path))
                            self.driver = webdriver.Chrome(service=service, options=options)
                            self.wait = WebDriverWait(self.driver, 30)

                            # Ocultar webdriver
                            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

                            print("[OK] Chrome Portable iniciado correctamente!")
                            return True

                        except Exception as e:
                            print(f"[WARN] Chrome Portable fallo: {e}")
                            if self.driver:
                                try:
                                    self.driver.quit()
                                except:
                                    pass
                                self.driver = None

            # OPCIÓN 3: Intentar undetected-chromedriver (sin Chrome Portable)
            try:
                import undetected_chromedriver as uc
                print("[BROWSER] Usando undetected-chromedriver (anti-deteccion)")

                options = uc.ChromeOptions()

                prefs = {
                    "download.default_directory": self.download_folder,
                    "download.prompt_for_download": False,
                    "download.directory_upgrade": True,
                    "safebrowsing.enabled": True
                }
                options.add_experimental_option("prefs", prefs)

                options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36")

                if self.headless:
                    options.add_argument("--headless=new")

                print("[BROWSER] Iniciando Chrome (modo anti-deteccion)...")
                self.driver = uc.Chrome(options=options)
                self.wait = WebDriverWait(self.driver, 30)

                print("[OK] Chrome iniciado correctamente (undetected)!")
                return True

            except ImportError:
                print("[WARN] undetected-chromedriver no instalado")
                print("   Instálalo con: pip install undetected-chromedriver")
            except Exception as e:
                print(f"[WARN] undetected-chromedriver fallo: {e}")
                if self.driver:
                    try:
                        self.driver.quit()
                    except:
                        pass
                    self.driver = None

            # Fallback: Selenium normal (solo si no hay driver activo)
            if self.driver:
                # Ya tenemos driver funcionando, no hacer fallback
                return True

            from selenium import webdriver
            from selenium.webdriver.chrome.service import Service
            from selenium.webdriver.chrome.options import Options

            options = Options()
            
            chrome_binary = None
            chromedriver_path = None
            
            if use_portable:
                chrome_binary = self.encontrar_chrome_portable()
                if chrome_binary:
                    options.binary_location = chrome_binary
                    print(f"[BROWSER] Usando Chrome Portable: {chrome_binary}")
                    
                    chromedriver_path = Path(chrome_binary).parent / "chromedriver.exe"
                    if chromedriver_path.exists():
                        print(f"[OK] ChromeDriver encontrado: {chromedriver_path}")
                    else:
                        print(f"[ERROR] ChromeDriver NO encontrado en: {chromedriver_path}")
                        chromedriver_path = None
            
            if self.headless:
                options.add_argument("--headless=new")
            
            prefs = {
                "download.default_directory": self.download_folder,
                "download.prompt_for_download": False,
                "download.directory_upgrade": True,
                "safebrowsing.enabled": True
            }
            options.add_experimental_option("prefs", prefs)
            options.add_experimental_option("detach", True)  # Mantener Chrome abierto

            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option("useAutomationExtension", False)
            options.add_argument("--disable-infobars")
            options.add_argument("--no-first-run")
            options.add_argument("--no-default-browser-check")
            
            user_data_dir = Path.home() / "AppData" / "Local" / "Google" / "Chrome" / "User Data"
            if user_data_dir.exists() and not use_portable:
                print(f"[BROWSER] Usando perfil de Chrome del usuario")
                options.add_argument(f"--user-data-dir={user_data_dir}")
                options.add_argument("--profile-directory=Default")
            
            options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36")
            
            service = None

            # Siempre usar webdriver_manager para obtener el ChromeDriver correcto
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                from webdriver_manager.core.os_manager import ChromeType
                print("[BROWSER] Obteniendo ChromeDriver compatible con webdriver_manager...")
                # Especificar versión 143 para coincidir con Chrome Portable
                driver_path = ChromeDriverManager(driver_version="143.0.7499").install()
                service = Service(driver_path)
                print(f"[OK] ChromeDriver descargado: {driver_path}")
            except ImportError:
                print("[WARN] webdriver_manager no instalado. Ejecuta: pip install webdriver-manager")
                # Fallback al chromedriver local si existe
                if chromedriver_path and chromedriver_path.exists():
                    print(f"[BROWSER] Usando ChromeDriver local: {chromedriver_path}")
                    service = Service(str(chromedriver_path))
                else:
                    print("[WARN] Buscando ChromeDriver en PATH...")
                    service = Service()
            except Exception as e:
                print(f"[WARN] webdriver_manager fallo: {e}")
                # Fallback al chromedriver local
                if chromedriver_path and chromedriver_path.exists():
                    service = Service(str(chromedriver_path))
                else:
                    service = Service()
            
            print("[BROWSER] Iniciando Chrome...")
            self.driver = webdriver.Chrome(service=service, options=options)
            self.wait = WebDriverWait(self.driver, 30)
            
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            print("[OK] Chrome iniciado correctamente!")
            return True
            
        except ImportError as e:
            self.last_error = "Selenium no instalado. Ejecuta: pip install selenium"
            print(f"[ERROR] Error: {self.last_error}")
            return False
        except Exception as e:
            self.last_error = str(e)
            print(f"[ERROR] Error iniciando Chrome: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def navegar(self, url: str):
        """Navega a una URL."""
        if self.driver:
            self.driver.get(url)
    
    def cerrar(self):
        """Cierra el navegador."""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None


# ═══════════════════════════════════════════════════════════════════════════════
# VEO 3.1 AUTOMATION (LÓGICA TÉCNICA - SIN CAMBIOS)
# ═══════════════════════════════════════════════════════════════════════════════

class VEO31Automation(BrowserAutomation):
    """Automatización específica para VEO 3.1 de Google."""

    SELECTORS = {
        "prompt_textarea": [
            "textarea",
            "textarea[placeholder*='Describe']",
            "[contenteditable='true']",
        ],
        "send_button": [
            "button[aria-label*='Send']",
            "button[aria-label*='Generate']",
            "[aria-label*='Expand']",
        ],
    }

    # Errores conocidos de VEO 3
    VEO3_ERRORS = {
        "unable to generate": "VEO3 no pudo generar - posible contenido bloqueado",
        "content policy": "Violación de política de contenido",
        "try a different": "VEO3 sugiere probar otro prompt",
        "couldn't generate": "No se pudo generar el video",
        "violates": "El prompt viola las políticas",
        "inappropriate": "Contenido inapropiado detectado",
        "try again": "Error temporal - reintentar",
        "can't generate": "No se puede generar",
        "cannot generate": "No se puede generar",
        "blocked": "Prompt bloqueado",
        "rejected": "Prompt rechazado",
        "not allowed": "Contenido no permitido",
        "policy violation": "Violación de política",
        "safety": "Filtro de seguridad activado",
        "harmful": "Contenido potencialmente dañino",
        "couldn't be submitted": "No se pudo enviar",
        "usage guidelines": "Viola las guías de uso",
        "rate limit": "Límite de uso alcanzado",
        "too many requests": "Demasiadas peticiones",
        "quota": "Cuota excedida",
        # Errores de alta demanda (recomendación: usar VPN a USA)
        "high demand": "⚠️ ALTA DEMANDA - Usa VPN a USA",
        "experiencing high": "⚠️ ALTA DEMANDA - Usa VPN a USA",
        "currently busy": "⚠️ Servidor ocupado - Reintentando...",
        "server is busy": "⚠️ Servidor ocupado - Reintentando...",
        "đang gặp": "⚠️ ALTA DEMANDA (VN) - Usa VPN a USA",
        "nhu cầu cao": "⚠️ ALTA DEMANDA (VN) - Usa VPN a USA",
    }

    def __init__(self, download_folder: str = None, chrome_path: str = None):
        super().__init__(headless=False, download_folder=download_folder, chrome_path=chrome_path)
        self.logged_in = False
        self.last_error_reason = None  # Razón específica del último error
    
    def login(self) -> bool:
        """Navega a Google Flow y espera login manual."""
        try:
            conectado_existente = False

            if not self.driver:
                print("[BROWSER] Iniciando Chrome...")
                if not self.iniciar_chrome():
                    print(f"[ERROR] No se pudo iniciar Chrome: {self.last_error}")
                    return False

                # Verificar si nos conectamos a Chrome existente (tiene la URL de Flow)
                try:
                    current_url = self.driver.current_url
                    if "labs.google" in current_url or "flow" in current_url.lower():
                        print("[OK] Chrome ya está en Google Flow!")
                        conectado_existente = True
                except:
                    pass

            if not conectado_existente:
                print("[VEO3] Navegando a Google Flow...")
                self.navegar(PROVIDERS["veo31"]["url"])
                self._mostrar_dialogo_login()
            else:
                print("[OK] Usando sesión existente de Chrome")
                # Pequeña pausa para asegurar que la página está lista
                time.sleep(2)

            self.logged_in = True
            print("[OK] Continuando...")
            return True

        except Exception as e:
            self.last_error = str(e)
            print(f"[ERROR] Error en login: {e}")
            return False
    
    def _mostrar_dialogo_login(self):
        """Muestra una ventana gráfica para esperar el login."""
        import queue
        
        result_queue = queue.Queue()
        
        def crear_dialogo():
            dialog = ctk.CTkToplevel()
            dialog.title("🔐 Login en Google Flow")
            dialog.geometry("450x300")
            dialog.configure(fg_color=COLORS["bg_dark"])
            dialog.resizable(False, False)
            dialog.attributes("-topmost", True)
            
            dialog.update_idletasks()
            x = (dialog.winfo_screenwidth() // 2) - (450 // 2)
            y = (dialog.winfo_screenheight() // 2) - (300 // 2)
            dialog.geometry(f"450x300+{x}+{y}")
            
            ctk.CTkLabel(dialog, text="🔐 HAZ LOGIN EN CHROME", font=("Segoe UI", 18, "bold"), text_color=COLORS["cyan"]).pack(pady=(25, 15))
            
            instrucciones = """1. En la ventana de Chrome, inicia sesión con Google

2. Espera a que cargue la página de VEO 3.1

3. Cuando veas el campo de texto para escribir prompts,
   pulsa el botón de abajo"""
            
            ctk.CTkLabel(dialog, text=instrucciones, font=FONTS["body"], text_color=COLORS["text"], justify="left").pack(pady=15, padx=25)
            
            def continuar():
                result_queue.put(True)
                dialog.destroy()
            
            ctk.CTkButton(dialog, text="✅ ESTOY LISTO - CONTINUAR", font=("Segoe UI", 13, "bold"), fg_color=COLORS["cyan"], hover_color="#0ea5e9", text_color=COLORS["bg_dark"], corner_radius=10, height=45, width=280, command=continuar).pack(pady=25)
            
            dialog.protocol("WM_DELETE_WINDOW", continuar)
        
        try:
            root = tk._default_root
            if root:
                root.after(0, crear_dialogo)
                result_queue.get(timeout=300)
            else:
                crear_dialogo()
                while result_queue.empty():
                    time.sleep(0.1)
        except Exception as e:
            print(f"[WARN] Error en dialogo: {e}, continuando...")
    
    def generar_video(self, prompt: str, escena_num: int, carpeta_destino: str) -> Optional[str]:
        """Genera un video con VEO 3.1."""
        if not self.logged_in:
            print("[ERROR] No hay sesion activa")
            self.last_error_reason = "No hay sesión activa"
            return None

        if not self.driver:
            print("[ERROR] No hay driver de Chrome activo")
            self.last_error_reason = "Chrome no está conectado"
            return None
        
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.common.keys import Keys
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            # Limpiar nombres censurados
            prompt_original = prompt
            try:
                from modules.prompts import limpiar_nombres_censurados, validar_nombres_censurados
                nombres_detectados = validar_nombres_censurados(prompt)
                if nombres_detectados:
                    print(f"  [WARN] Nombres censurados detectados: {', '.join(nombres_detectados)}")
                    prompt = limpiar_nombres_censurados(prompt)
                    print(f"  ✓ Prompt limpiado automáticamente")
            except ImportError:
                import re
                nombres_basicos = [
                    "stallone", "schwarzenegger", "tom cruise", "brad pitt",
                    "leonardo dicaprio", "johnny depp", "will smith", "the rock",
                    "dwayne johnson", "keanu reeves", "rocky", "rambo", "terminator"
                ]
                for nombre in nombres_basicos:
                    pattern = re.compile(re.escape(nombre), re.IGNORECASE)
                    if pattern.search(prompt):
                        print(f"  [WARN] Nombre detectado: {nombre}")
                        prompt = pattern.sub("", prompt)
                prompt = re.sub(r'\s+', ' ', prompt).strip()
            
            print(f"[SCENE] Escena {escena_num}: Generando video...")
            time.sleep(3)
            
            print("  [VEO3] Buscando campo de prompt...")
            
            textareas = self.driver.find_elements(By.TAG_NAME, "textarea")
            print(f"  [VEO3] Textareas encontrados: {len(textareas)}")
            
            target = None
            for i, ta in enumerate(textareas):
                try:
                    size = ta.size
                    location = ta.location
                    placeholder = ta.get_attribute("placeholder") or ""
                    print(f"     [{i}] size={size['width']}x{size['height']} pos=({location['x']},{location['y']}) placeholder='{placeholder[:30]}'")
                    
                    if size['width'] > 50 and size['height'] > 10:
                        target = ta
                        print(f"  ✓ Usando textarea [{i}]")
                        break
                except Exception as e:
                    print(f"     [{i}] Error: {e}")
                    continue
            
            if not target:
                print("  [ERROR] No se encontro textarea valido")
                print("  [INFO] Intentando con JavaScript...")
                target = self.driver.execute_script("""
                    var tas = document.querySelectorAll('textarea');
                    for (var i = 0; i < tas.length; i++) {
                        var rect = tas[i].getBoundingClientRect();
                        if (rect.width > 50) return tas[i];
                    }
                    return null;
                """)
                if target:
                    print("  ✓ Encontrado con JavaScript")
                else:
                    print("  [ERROR] No se encontro ningun textarea")
                    self.last_error_reason = "No se encontró campo de texto - ¿Página cargada correctamente?"
                    return None
            
            try:
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", target)
                time.sleep(0.3)
                self.driver.execute_script("arguments[0].click(); arguments[0].focus();", target)
                time.sleep(0.3)
            except Exception as e:
                print(f"  [WARN] Error focus: {e}")
            
            print(f"  📝 Pegando prompt ({len(prompt)} chars)...")
            
            try:
                target.send_keys(Keys.CONTROL + "a")
                time.sleep(0.1)
                target.send_keys(Keys.DELETE)
                time.sleep(0.2)
                
                try:
                    import pyperclip
                    pyperclip.copy(prompt)
                    target.send_keys(Keys.CONTROL, 'v')
                    print(f"  ✓ Prompt pegado (pyperclip)")
                except ImportError:
                    try:
                        temp_root = tk.Tk()
                        temp_root.withdraw()
                        temp_root.clipboard_clear()
                        temp_root.clipboard_append(prompt)
                        temp_root.update()
                        temp_root.destroy()
                        target.send_keys(Keys.CONTROL, 'v')
                        print(f"  ✓ Prompt pegado (tkinter clipboard)")
                    except Exception as e2:
                        print(f"  [WARN] Clipboard fallo: {e2}, usando send_keys...")
                        target.send_keys(prompt)
                
                time.sleep(0.5)
                
                self.driver.execute_script("""
                    var el = arguments[0];
                    el.dispatchEvent(new Event('input', {bubbles: true}));
                    el.dispatchEvent(new Event('change', {bubbles: true}));
                """, target)
                time.sleep(0.3)
                
                print(f"  ✓ Prompt listo")
            except Exception as e:
                print(f"  [WARN] Error escribiendo: {e}")
                self.driver.execute_script("""
                    var el = arguments[0];
                    var text = arguments[1];
                    var nativeInputValueSetter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
                    nativeInputValueSetter.call(el, text);
                    el.dispatchEvent(new Event('input', {bubbles: true}));
                """, target, prompt)
                time.sleep(0.5)
            
            print("  [SEARCH] Buscando boton de enviar...")
            time.sleep(0.3)
            
            send_btn = None
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            
            for btn in buttons:
                try:
                    size = btn.size
                    location = btn.location
                    
                    if size['width'] > 30 and location['y'] > 500:
                        svgs = btn.find_elements(By.TAG_NAME, "svg")
                        if svgs:
                            send_btn = btn
                            break
                except:
                    continue
            
            if send_btn:
                try:
                    self.driver.execute_script("arguments[0].click();", send_btn)
                    print("  [OK] Prompt enviado!")
                except Exception as e:
                    print(f"  [WARN] Click error: {e}")
            else:
                print("  [WARN] No se encontro boton, enviando con Enter")
                target.send_keys(Keys.ENTER)
            
            # Esperar generación
            print("  ⏳ Esperando generación del video...")
            
            initial_videos = len(self.driver.find_elements(By.TAG_NAME, "video"))
            print(f"    Videos actuales: {initial_videos}")
            
            max_wait = 180
            max_wait_no_progress = 45  # Más tiempo antes de asumir error
            start = time.time()
            video_ready = False
            progress_detected = False
            last_percent = 0
            
            while time.time() - start < max_wait:
                elapsed = int(time.time() - start)
                
                self.driver.execute_script("window.scrollTo(0, 0);")
                
                try:
                    page_text = self.driver.find_element(By.TAG_NAME, "body").text
                    import re
                    percentages = re.findall(r'(\d{1,3})%', page_text)
                    if percentages:
                        latest = int(percentages[0])
                        progress_detected = True
                        
                        if latest != last_percent:
                            print(f"    ... {latest}% ({elapsed}s)")
                            last_percent = latest
                        
                        if latest >= 99:
                            time.sleep(1)
                            video_ready = True
                            break
                    else:
                        if not progress_detected and elapsed > max_wait_no_progress:
                            print(f"  [ERROR] Sin progreso en {max_wait_no_progress}s - posible censura VEO 3")
                            self.last_error_reason = f"Sin progreso en {max_wait_no_progress}s - prompt posiblemente censurado"
                            return None
                except:
                    pass
                
                # Solo buscar errores si NO hay progreso detectado
                # (evita falsos positivos cuando el video se está generando)
                if not progress_detected and elapsed > 5:
                    try:
                        page_text_lower = page_text.lower() if 'page_text' in dir() else ""

                        # Primero: detectar alta demanda (no es error crítico, pero notificar)
                        errores_alta_demanda = ["high demand", "experiencing high", "currently busy",
                                               "server is busy", "đang gặp", "nhu cầu cao"]
                        for keyword in errores_alta_demanda:
                            if keyword in page_text_lower:
                                descripcion = self.VEO3_ERRORS.get(keyword, "⚠️ ALTA DEMANDA - Usa VPN a USA")
                                self.last_error_reason = descripcion
                                print(f"  [WARN] Alta demanda detectada: {descripcion}")
                                # No retornamos None inmediatamente, esperamos un poco más
                                break

                        # Solo errores críticos que requieren abortar
                        errores_criticos = ["content policy", "violates", "inappropriate", "blocked",
                                          "rejected", "not allowed", "policy violation", "harmful"]
                        for keyword in errores_criticos:
                            if keyword in page_text_lower:
                                descripcion = self.VEO3_ERRORS.get(keyword, f"Error: {keyword}")
                                self.last_error_reason = descripcion
                                print(f"  [ERROR] Error VEO 3 detectado: {descripcion}")
                                return None
                    except:
                        pass
                
                try:
                    current_videos = len(self.driver.find_elements(By.TAG_NAME, "video"))
                    if current_videos > initial_videos:
                        print(f"    ✓ Nuevo video detectado! ({current_videos} > {initial_videos})")
                        video_ready = True
                        break
                except:
                    pass
                
                time.sleep(1)
            
            if not video_ready:
                print(f"  [WARN] Timeout esperando video, continuando...")
                self.last_error_reason = f"Timeout ({max_wait}s) esperando generación"
                return None
            
            # Descargar video
            print("  📥 Descargando video...")
            time.sleep(1)
            
            download_clicked = False
            
            try:
                self.driver.execute_script("window.scrollTo(0, 0);")
                time.sleep(0.5)
                
                videos = self.driver.find_elements(By.TAG_NAME, "video")
                target_video = None
                for v in videos:
                    try:
                        if v.is_displayed() and v.size['width'] > 100:
                            target_video = v
                            from selenium.webdriver.common.action_chains import ActionChains
                            actions = ActionChains(self.driver)
                            actions.move_to_element(v).perform()
                            time.sleep(0.5)
                            break
                    except:
                        continue
                
                download_btn = self.driver.execute_script("""
                    let icons = document.querySelectorAll('.google-symbols, [class*="google-symbols"]');
                    for (let icon of icons) {
                        if (icon.textContent.trim().toLowerCase() === 'download') {
                            let btn = icon.closest('button');
                            if (btn && btn.getBoundingClientRect().y < 500) {
                                return btn;
                            }
                        }
                    }
                    let buttons = document.querySelectorAll('button[aria-haspopup="menu"]');
                    for (let btn of buttons) {
                        let text = btn.textContent.toLowerCase();
                        if (text.includes('download') && btn.getBoundingClientRect().y < 500) {
                            return btn;
                        }
                    }
                    return null;
                """)
                
                if download_btn:
                    print("    ✓ Botón descarga encontrado!")
                    self.driver.execute_script("arguments[0].click();", download_btn)
                    time.sleep(1)
                    
                    print("    [SEARCH] Buscando 'Original size (720p)'...")
                    
                    original_clicked = self.driver.execute_script("""
                        let menuItems = document.querySelectorAll('[role="menuitem"]');
                        for (let item of menuItems) {
                            let text = (item.textContent || '').trim();
                            if (text.includes('Original') || text.includes('720')) {
                                item.click();
                                return {clicked: true, text: text};
                            }
                        }
                        if (menuItems.length >= 2) {
                            menuItems[1].click();
                            return {clicked: true, text: menuItems[1].textContent};
                        }
                        return {clicked: false};
                    """)
                    
                    if original_clicked and original_clicked.get('clicked'):
                        download_clicked = True
                        print(f"    [OK] Click en '{original_clicked.get('text')}'")
                
            except Exception as e:
                print(f"    [WARN] Error: {e}")
            
            if download_clicked:
                print("  ⏳ Esperando descarga (5s)...")
                time.sleep(5)
            
            # Buscar archivo descargado
            download_folder = Path(self.download_folder)
            home_downloads = Path.home() / "Downloads"
            
            video_file = None
            search_folders = [download_folder, home_downloads]
            
            for _ in range(30):
                for folder in search_folders:
                    if not folder.exists():
                        continue
                    
                    for pattern in ["*.mp4", "*.webm", "*.MP4"]:
                        files = list(folder.glob(pattern))
                        for f in files:
                            try:
                                if time.time() - f.stat().st_mtime < 60:
                                    video_file = f
                                    print(f"  ✓ Archivo encontrado: {f.name}")
                                    break
                            except:
                                continue
                        if video_file:
                            break
                    if video_file:
                        break
                
                if video_file:
                    break
                time.sleep(1)
            
            if video_file:
                destino = Path(carpeta_destino) / "videos" / f"escena_{escena_num:03d}.mp4"
                destino.parent.mkdir(parents=True, exist_ok=True)
                
                try:
                    shutil.move(str(video_file), str(destino))
                    print(f"  [OK] Video guardado: {destino.name}")
                    return str(destino)
                except Exception as e:
                    print(f"  [WARN] Error moviendo: {e}")
                    return str(video_file)
            else:
                print("  [WARN] No se encontro archivo descargado")
                return "video_generado_sin_descargar"
            
        except Exception as e:
            print(f"[ERROR] Error: {e}")
            import traceback
            traceback.print_exc()
            return None

    def nueva_conversacion(self) -> bool:
        """Refresca la página y vuelve a seleccionar Text to Video."""
        try:
            if not self.driver:
                print("[ERROR] No hay driver activo para refrescar")
                return False

            from selenium.webdriver.common.by import By

            print("\n[VEO3] Iniciando nueva conversacion (evitar rate limit)...")

            self.driver.refresh()
            time.sleep(3)
            print("  ✓ Página refrescada")
            
            time.sleep(2)
            
            dropdown = None
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            
            for btn in buttons:
                try:
                    text = btn.text.lower()
                    if "create image" in text or "text to video" in text or "frames to video" in text:
                        dropdown = btn
                        print(f"  ✓ Dropdown encontrado: '{btn.text}'")
                        break
                except:
                    continue
            
            if not dropdown:
                for btn in buttons:
                    try:
                        spans = btn.find_elements(By.TAG_NAME, "span")
                        for span in spans:
                            text = span.text.lower()
                            if "create image" in text or "text to video" in text:
                                dropdown = btn
                                print(f"  ✓ Dropdown encontrado (span): '{span.text}'")
                                break
                        if dropdown:
                            break
                    except:
                        continue
            
            if dropdown:
                self.driver.execute_script("arguments[0].click();", dropdown)
                time.sleep(1)
                print("  ✓ Menú abierto")
                
                opciones = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Text to Video')]")
                
                for opcion in opciones:
                    try:
                        if opcion.is_displayed():
                            self.driver.execute_script("arguments[0].click();", opcion)
                            print("  ✓ 'Text to Video' seleccionado")
                            time.sleep(1)
                            print("[OK] Nueva conversacion lista")
                            return True
                    except:
                        continue
            
            time.sleep(1)
            textareas = self.driver.find_elements(By.TAG_NAME, "textarea")
            for ta in textareas:
                try:
                    placeholder = ta.get_attribute("placeholder") or ""
                    if "video" in placeholder.lower() or "generate" in placeholder.lower():
                        print("[OK] Nueva conversacion lista (modo video confirmado)")
                        return True
                except:
                    continue
            
            print("[WARN] Nueva conversacion iniciada pero modo no confirmado")
            return True
            
        except Exception as e:
            print(f"[ERROR] Error en nueva_conversacion: {e}")
            import traceback
            traceback.print_exc()
            return False

    def limpiar_cookies(self) -> bool:
        """
        Limpia cookies y storage de Google Flow para evitar errores de saturación.
        Recomendado por la comunidad cuando VEO 3 empieza a fallar.
        """
        try:
            if not self.driver:
                print("[ERROR] No hay driver activo para limpiar cookies")
                return False

            print("\n[VEO3] 🧹 Limpiando cookies y storage de Google Flow...")

            # Limpiar cookies del dominio actual
            self.driver.delete_all_cookies()
            print("  ✓ Cookies eliminadas")

            # Limpiar localStorage y sessionStorage
            try:
                self.driver.execute_script("window.localStorage.clear();")
                print("  ✓ localStorage limpiado")
            except:
                pass

            try:
                self.driver.execute_script("window.sessionStorage.clear();")
                print("  ✓ sessionStorage limpiado")
            except:
                pass

            # Esperar un momento
            time.sleep(2)

            # Recargar la página
            print("  🔄 Recargando página...")
            self.driver.refresh()
            time.sleep(5)

            # Re-seleccionar Text to Video
            print("  🎬 Re-configurando modo Text to Video...")
            if self.nueva_conversacion():
                print("[OK] ✅ Limpieza completa - Sesión renovada")
                return True
            else:
                print("[WARN] Limpieza completa pero modo no confirmado")
                return True

        except Exception as e:
            print(f"[ERROR] Error limpiando cookies: {e}")
            return False

    def detectar_alta_demanda(self) -> bool:
        """
        Detecta si Google Flow muestra mensaje de alta demanda.
        """
        try:
            if not self.driver:
                return False

            page_text = self.driver.page_source.lower()

            # Frases que indican alta demanda (en varios idiomas)
            high_demand_phrases = [
                "high demand",
                "experiencing high demand",
                "try again later",
                "too many requests",
                "rate limit",
                "quota exceeded",
                "currently busy",
                "server is busy",
                "đang gặp",  # Vietnamita
                "nhu cầu cao"  # Vietnamita
            ]

            for phrase in high_demand_phrases:
                if phrase in page_text:
                    return True

            return False

        except:
            return False


# ═══════════════════════════════════════════════════════════════════════════════
# SORA 2 AUTOMATION (OpenAI)
# ═══════════════════════════════════════════════════════════════════════════════

class Sora2Automation(BrowserAutomation):
    """
    Automatizacion de Sora 2 (OpenAI) para generacion de videos.
    Requiere cuenta de ChatGPT Plus/Pro con acceso a Sora.
    """

    SORA_URL = "https://sora.chatgpt.com/profile"

    # Selectores CSS para Sora 2 (interfaz real de sora.chatgpt.com)
    SELECTORS = {
        "textarea": [
            "textarea[placeholder*='Describe your video']",
            "textarea[placeholder*='Describe']",
            "textarea.bg-transparent",
            "textarea",
        ],
        "generate_button": [
            "button[data-testid='create-button']",
            "button[type='submit']",
            "button svg[data-icon='arrow-up']",  # Icono de flecha arriba para enviar
        ],
        "video_element": [
            "video",
            "[data-testid='video-player']",
            "video[src*='blob:']",
        ],
        "download_button": [
            "button[aria-label*='Download']",
            "button[data-testid='download']",
            "[aria-label*='download']",
            "a[download]",
        ],
    }

    # Errores conocidos de Sora 2
    SORA_ERRORS = {
        "content policy": "Violacion de politica de contenido",
        "safety system": "Filtro de seguridad activado",
        "couldn't generate": "No se pudo generar el video",
        "try again": "Error temporal - reintentar",
        "rate limit": "Limite de uso alcanzado",
        "quota": "Cuota excedida",
        "subscription": "Requiere suscripcion activa",
        "unavailable": "Servicio no disponible",
    }

    def __init__(self, download_folder: str = None, chrome_path: str = None):
        super().__init__(headless=False, download_folder=download_folder, chrome_path=chrome_path)
        self.logged_in = False
        self.last_error_reason = None

    def login(self) -> bool:
        """Navega a Sora y espera login manual."""
        try:
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium import webdriver
            from selenium.webdriver.chrome.service import Service
            from selenium.webdriver.chrome.options import Options
            import socket

            # SORA 2: Priorizar conexión a Chrome existente en puerto 9222
            # (el usuario ya tiene Sora abierto y logueado)

            if not self.driver:
                # Verificar si el puerto 9222 está disponible
                puerto_disponible = False
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(3)
                    result = sock.connect_ex(('127.0.0.1', 9222))
                    sock.close()
                    puerto_disponible = (result == 0)
                except Exception as sock_e:
                    print(f"[DEBUG] Error verificando puerto: {sock_e}")
                    puerto_disponible = False

                if not puerto_disponible:
                    print("[ERROR] Puerto 9222 no disponible")
                    print("[INFO] Debes abrir Chrome PRIMERO desde el boton 'Abrir Chrome' en Browser Bot")
                    self.last_error = "Chrome no está abierto. Haz clic en 'Abrir Chrome' primero."
                    return False

                # Puerto disponible, intentar conectar
                print("[SORA2] Conectando a Chrome existente (puerto 9222)...")

                # Intentar conexión con reintentos
                max_intentos = 3
                for intento in range(1, max_intentos + 1):
                    try:
                        options = Options()
                        options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
                        # Evitar conflictos de sesión
                        options.add_argument("--no-first-run")
                        options.add_argument("--no-default-browser-check")

                        # Usar ChromeDriver local
                        chromedriver_path = self.encontrar_chromedriver()

                        if chromedriver_path:
                            print(f"[SORA2] Usando ChromeDriver: {chromedriver_path}")
                            service = Service(chromedriver_path)
                            # Timeout más largo para la conexión
                            self.driver = webdriver.Chrome(service=service, options=options)
                        else:
                            # Intentar sin service específico
                            print("[SORA2] Intentando con ChromeDriver del sistema...")
                            self.driver = webdriver.Chrome(options=options)

                        self.wait = WebDriverWait(self.driver, 30)

                        # Verificar conexión obteniendo la URL actual
                        time.sleep(1)  # Pequeña pausa para estabilizar conexión
                        current_url = self.driver.current_url
                        print(f"[OK] Conectado a Chrome! URL: {current_url[:60]}...")

                        # Si ya está en Sora, perfecto
                        if "sora.chatgpt.com" in current_url or "chatgpt.com" in current_url:
                            print("[OK] Ya estás en Sora!")
                            self.logged_in = True
                            return True
                        else:
                            # Navegar a Sora
                            print("[INFO] Navegando a Sora...")
                            self.driver.get(self.SORA_URL)
                            time.sleep(3)
                            self.logged_in = True
                            return True

                    except Exception as e:
                        error_msg = str(e)
                        print(f"[WARN] Intento {intento}/{max_intentos} falló: {error_msg[:100]}")

                        if self.driver:
                            try:
                                self.driver.quit()
                            except:
                                pass
                            self.driver = None

                        if intento < max_intentos:
                            print(f"[INFO] Reintentando en 2 segundos...")
                            time.sleep(2)
                        else:
                            if "invalid session" in error_msg.lower() or "session deleted" in error_msg.lower():
                                print("[ERROR] Chrome cerró la conexión.")
                                print("[SOLUCION] Cierra TODAS las ventanas de Chrome y:")
                                print("   1. Haz clic en 'Abrir Chrome' de nuevo")
                                print("   2. Inicia sesión en Sora")
                                print("   3. Haz clic en 'INICIAR PROCESO'")
                                self.last_error = "Chrome cerró la conexión. Cierra Chrome y vuelve a abrirlo desde 'Abrir Chrome'."
                            else:
                                self.last_error = f"Error de conexión: {error_msg[:100]}"
                            return False

            # Si llegamos aquí con driver existente, verificar estado
            if self.driver:
                # Verificar si ya está en Sora
                try:
                    current_url = self.driver.current_url
                    if "sora.chatgpt.com" in current_url:
                        print("[OK] Ya estás en Sora - sesión detectada!")
                        self.logged_in = True
                        return True
                except:
                    pass

                # Navegar a Sora si no está ahí
                print(f"[SORA2] Navegando a {self.SORA_URL}...")
                self.driver.get(self.SORA_URL)
                time.sleep(3)

                print("\n" + "=" * 50)
                print("[SORA 2] - Listo para generar")
                print("=" * 50)
                print("Si no ves tu sesion, inicia sesion manualmente")
                print("Luego haz clic en 'INICIAR PROCESO'")
                print("=" * 50 + "\n")

                self.logged_in = True
                return True

            # Si no hay driver, indicar error
            print("[ERROR] No hay conexión a Chrome")
            self.last_error = "No hay conexión a Chrome. Abre Chrome primero."
            return False

        except Exception as e:
            print(f"[ERROR] Error en login Sora 2: {e}")
            import traceback
            traceback.print_exc()
            self.last_error = str(e)
            return False

    def generar_video(self, prompt: str, escena_num: int, carpeta_destino: str) -> Optional[str]:
        """Genera un video con Sora 2."""
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.common.keys import Keys

            print(f"\n[SORA2] === Generando escena {escena_num} ===")
            print(f"  Prompt: {prompt[:80]}...")

            # Verificar que el driver sigue activo
            if not self.driver:
                print("  [ERROR] No hay driver activo")
                self.last_error_reason = "Driver no inicializado"
                return None

            # 0. Verificar URL y navegar a /profile si es necesario
            try:
                current_url = self.driver.current_url
            except Exception as e:
                error_str = str(e).lower()
                if "invalid session" in error_str or "session deleted" in error_str:
                    print("  [ERROR] Sesión de Chrome perdida. Reinicia el Browser Bot.")
                    self.last_error_reason = "Sesión perdida - reinicia Browser Bot"
                    return None
                raise
            print(f"  [DEBUG] URL actual: {current_url}")

            # Si NO estamos en sora.chatgpt.com, navegar ahi
            if "sora.chatgpt.com" not in current_url:
                print("  [NAV] Navegando a Sora...")
                self.driver.get("https://sora.chatgpt.com/profile")
                time.sleep(3)
                current_url = self.driver.current_url
                print(f"  [DEBUG] Nueva URL: {current_url}")

            # Esperar a que cargue la pagina
            time.sleep(2)

            # 1. Encontrar textarea (campo de prompt)
            textarea = None

            # Intentar varias veces (la pagina puede tardar en cargar)
            for intento in range(3):
                # Primero buscar por placeholder especifico de Sora
                try:
                    textarea = self.driver.find_element(By.CSS_SELECTOR, "textarea[placeholder*='Describe your video']")
                    if textarea and textarea.is_displayed():
                        break
                except:
                    pass

                if not textarea:
                    try:
                        textarea = self.driver.find_element(By.CSS_SELECTOR, "textarea[placeholder*='Describe']")
                        if textarea and textarea.is_displayed():
                            break
                    except:
                        pass

                if not textarea:
                    print(f"  [WAIT] Intento {intento+1}/3 - esperando textarea...")
                    time.sleep(2)

            # Si aun no encuentra, buscar cualquier textarea
            if not textarea:
                try:
                    textarea = self.driver.find_element(By.CSS_SELECTOR, "textarea")
                except:
                    pass

            if not textarea:
                print("  [ERROR] No se encontro campo de texto")
                self.last_error_reason = "No se encontro campo de texto en Sora"
                return None

            print("  [OK] Campo de texto encontrado")

            # 2. Limpiar y escribir prompt
            try:
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", textarea)
                time.sleep(0.3)
                self.driver.execute_script("arguments[0].click(); arguments[0].focus();", textarea)
                time.sleep(0.3)
            except:
                textarea.click()

            time.sleep(0.5)

            # Limpiar campo
            textarea.send_keys(Keys.CONTROL + "a")
            time.sleep(0.1)
            textarea.send_keys(Keys.DELETE)
            time.sleep(0.3)

            # Escribir prompt usando clipboard (mas confiable)
            try:
                import pyperclip
                pyperclip.copy(prompt)
                textarea.send_keys(Keys.CONTROL, 'v')
                print("  [OK] Prompt pegado (pyperclip)")
            except ImportError:
                try:
                    temp_root = tk.Tk()
                    temp_root.withdraw()
                    temp_root.clipboard_clear()
                    temp_root.clipboard_append(prompt)
                    temp_root.update()
                    temp_root.destroy()
                    textarea.send_keys(Keys.CONTROL, 'v')
                    print("  [OK] Prompt pegado (tkinter)")
                except:
                    # Fallback: escribir directamente
                    textarea.send_keys(prompt)
                    print("  [OK] Prompt escrito (send_keys)")

            time.sleep(0.5)

            # Disparar eventos para activar el textarea
            self.driver.execute_script("""
                var el = arguments[0];
                el.dispatchEvent(new Event('input', {bubbles: true}));
                el.dispatchEvent(new Event('change', {bubbles: true}));
            """, textarea)
            time.sleep(0.5)

            # 3. Enviar prompt con ENTER (metodo principal en Sora)
            print("  [SEND] Enviando prompt con Enter...")
            textarea.send_keys(Keys.ENTER)
            time.sleep(1)

            # Sora 2: Solo pegar y enviar - no esperar generacion
            # El usuario descargara manualmente desde Drafts/Profile
            print("  [OK] Prompt enviado a Sora 2")
            print("  [INFO] Video en cola - descargar manualmente desde Drafts")

            # Esperar un momento antes de la siguiente escena
            time.sleep(2)

            return "prompt_enviado"

        except Exception as e:
            print(f"[ERROR] Error Sora 2: {e}")
            import traceback
            traceback.print_exc()
            self.last_error_reason = str(e)
            return None

    def nueva_conversacion(self) -> bool:
        """Refresca la pagina de Sora para nueva generacion."""
        try:
            if not self.driver:
                return False

            print("\n[SORA2] Refrescando pagina...")
            self.driver.refresh()
            time.sleep(3)
            print("  [OK] Pagina refrescada")
            return True

        except Exception as e:
            print(f"[ERROR] Error refrescando Sora: {e}")
            return False

    def limpiar_cookies(self) -> bool:
        """Limpia cookies de Sora."""
        try:
            if not self.driver:
                return False

            print("\n[SORA2] Limpiando cookies...")
            self.driver.delete_all_cookies()

            try:
                self.driver.execute_script("window.localStorage.clear();")
                self.driver.execute_script("window.sessionStorage.clear();")
            except:
                pass

            time.sleep(2)
            self.driver.refresh()
            time.sleep(5)

            print("  [OK] Cookies limpiadas")
            return True

        except Exception as e:
            print(f"[ERROR] Error limpiando cookies Sora: {e}")
            return False


# ═══════════════════════════════════════════════════════════════════════════════
# EDGE TTS AUDIO GENERATOR (LÓGICA TÉCNICA - SIN CAMBIOS)
# ═══════════════════════════════════════════════════════════════════════════════

class EdgeTTSGenerator:
    """Generador de audio con Edge TTS (Microsoft) - GRATIS."""
    
    def __init__(self, voice: str = "es-MX-JorgeNeural"):
        self.voice = voice
    
    async def _generar_async(self, texto: str, output_path: str) -> bool:
        """Genera audio de forma asíncrona."""
        try:
            import edge_tts
            
            communicate = edge_tts.Communicate(texto, self.voice)
            await communicate.save(output_path)
            return True
            
        except Exception as e:
            print(f"Error generando audio: {e}")
            return False
    
    def generar(self, texto: str, output_path: str) -> bool:
        """Genera un archivo de audio desde texto."""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(self._generar_async(texto, output_path))
            loop.close()
            return result
        except ImportError:
            print("Error: edge-tts no instalado. Ejecuta: pip install edge-tts")
            return False
        except Exception as e:
            print(f"Error: {e}")
            return False
    
    def generar_batch(self, escenas: List[Escena], carpeta_audio: str, 
                      callback: Callable[[int, int], None] = None) -> List[str]:
        """Genera audio para múltiples escenas."""
        audios = []
        total = len(escenas)
        
        for i, escena in enumerate(escenas):
            output_path = str(Path(carpeta_audio) / f"escena_{escena.numero:03d}.mp3")
            
            if self.generar(escena.texto_es, output_path):
                escena.audio_path = output_path
                audios.append(output_path)
                print(f"🔊 Audio {i+1}/{total}: {output_path}")
            
            if callback:
                callback(i + 1, total)
        
        return audios


# ═══════════════════════════════════════════════════════════════════════════════
# COMPONENTES UI
# ═══════════════════════════════════════════════════════════════════════════════

class CTkCard(ctk.CTkFrame):
    """Card con estilo moderno."""
    def __init__(self, master, title=None, icon=None, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_card"], corner_radius=15, border_width=1, border_color=COLORS["border"], **kwargs)
        if title:
            header = ctk.CTkFrame(self, fg_color="transparent")
            header.pack(fill="x", padx=20, pady=(15, 10))
            title_text = f"{icon}  {title}" if icon else title
            ctk.CTkLabel(header, text=title_text, font=FONTS["subtitle"], text_color=COLORS["cyan"]).pack(side="left")


# ═══════════════════════════════════════════════════════════════════════════════
# INTERFAZ GRÁFICA MODERNIZADA
# ═══════════════════════════════════════════════════════════════════════════════

class VideoAutomationGUI:
    """Interfaz gráfica para el módulo de automatización de video."""
    
    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame or root
        
        if not embedded:
            ctk.set_appearance_mode("dark")
            self.root.title("🎬 STUD.I.A - Video Automation (VEO 3.1)")
            self.root.geometry("950x750")
            self.root.configure(fg_color=COLORS["bg_dark"])
        
        # Variables
        self.json_path = tk.StringVar()
        self.output_folder = tk.StringVar(value=str(Path.home() / "STUDIA_Projects"))
        self.project_name = tk.StringVar(value="")
        self.provider = tk.StringVar(value="veo31")
        self.voice = tk.StringVar(value="es-MX-JorgeNeural")
        self.generate_audio = tk.BooleanVar(value=True)
        self.generate_video = tk.BooleanVar(value=True)
        self.start_scene = tk.IntVar(value=1)
        self.chrome_path = tk.StringVar(value="")
        
        self._buscar_chrome_portable()
        
        # Estado
        self.proyecto: Optional[Proyecto] = None
        self.browser: Optional[VEO31Automation] = None
        self.running = False
        self.stop_requested = False
        
        self.crear_interfaz()
    
    def _buscar_chrome_portable(self):
        """Busca Chrome Portable en rutas conocidas."""
        rutas = [
            Path(__file__).parent.parent / "chrome" / "chrome.exe",
            Path(__file__).parent.parent / "chrome" / "chrome-win64" / "chrome.exe",
            Path(__file__).parent.parent.parent / "chrome" / "chrome.exe",
            Path.home() / "studia_chrome" / "chrome.exe",
            Path.home() / "Desktop" / "studia_ultimate" / "chrome" / "chrome.exe",
            Path("C:/") / "studia_chrome" / "chrome.exe",
        ]
        
        for ruta in rutas:
            if ruta.exists():
                self.chrome_path.set(str(ruta))
                print(f"[OK] Chrome Portable encontrado: {ruta}")
                return
        
        print("[WARN] Chrome Portable no encontrado automaticamente")
    
    def seleccionar_chrome(self):
        """Abre diálogo para seleccionar chrome.exe."""
        path = filedialog.askopenfilename(
            title="Seleccionar chrome.exe (Chrome Portable)",
            filetypes=[("Ejecutable", "chrome.exe"), ("All files", "*.*")]
        )
        if path:
            self.chrome_path.set(path)
            self.log(f"✓ Chrome Portable configurado: {path}")
            self.lbl_chrome_status.configure(text="✅ Chrome Portable configurado", text_color=COLORS["green"])
    
    def crear_interfaz(self):
        """Crea la interfaz gráfica."""
        container = self.parent_frame if self.embedded else self.root
        
        # Scrollable frame
        scroll = ctk.CTkScrollableFrame(container, fg_color=COLORS["bg_dark"])
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Header
        header = ctk.CTkFrame(scroll, fg_color=COLORS["bg_medium"], corner_radius=15)
        header.pack(fill="x", pady=(0, 10))
        header_inner = ctk.CTkFrame(header, fg_color="transparent")
        header_inner.pack(padx=20, pady=15)
        
        ctk.CTkLabel(header_inner, text="🎬  VIDEO AUTOMATION - VEO 3.1", font=FONTS["title"], text_color=COLORS["cyan"]).pack()
        ctk.CTkLabel(header_inner, text="Automatización de Google Flow con Browser Control", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(pady=(5, 0))
        
        # Explicación
        card_exp = CTkCard(scroll, title="¿QUÉ HACE?", icon="💡")
        card_exp.pack(fill="x", pady=5)
        
        exp_content = ctk.CTkFrame(card_exp, fg_color="transparent")
        exp_content.pack(fill="x", padx=20, pady=(0, 15))
        
        desc = "Automatiza la generación de VIDEOS con VEO 3.1 (Google Flow). Toma el JSON de prompts y genera los videos automáticamente.\nTambién genera el AUDIO con Edge TTS (gratis) o ElevenLabs."
        ctk.CTkLabel(exp_content, text=desc, font=FONTS["small"], text_color=COLORS["text"], justify="left", wraplength=850).pack(anchor="w", pady=(0, 10))
        
        flujo = "1️⃣ Carga JSON (de Prompts) → 2️⃣ Configura Chrome → 3️⃣ Clic INICIAR → 4️⃣ El sistema genera videos automáticamente"
        ctk.CTkLabel(exp_content, text="📋 FLUJO:", font=FONTS["body"], text_color=COLORS["green"]).pack(anchor="w")
        ctk.CTkLabel(exp_content, text=flujo, font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w")
        
        # Archivo JSON
        card_json = CTkCard(scroll, title="Archivo de Escenas", icon="📁")
        card_json.pack(fill="x", pady=5)
        
        json_content = ctk.CTkFrame(card_json, fg_color="transparent")
        json_content.pack(fill="x", padx=20, pady=(0, 15))
        
        json_row = ctk.CTkFrame(json_content, fg_color="transparent")
        json_row.pack(fill="x", pady=5)
        
        if not STANDALONE:
            ctk.CTkButton(json_row, text="📥 CARGAR DE PROMPTS", font=FONTS["small"], fg_color=COLORS["cyan"], hover_color="#0ea5e9", text_color=COLORS["bg_dark"], corner_radius=8, height=36, command=self.cargar_desde_prompts).pack(side="left", padx=(0, 10))
        
        ctk.CTkEntry(json_row, textvariable=self.json_path, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border"], corner_radius=8, height=36).pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(json_row, text="📁 Seleccionar JSON", font=FONTS["small"], fg_color=COLORS["bg_light"], hover_color=COLORS["bg_hover"], corner_radius=8, height=36, command=self.seleccionar_json).pack(side="right")
        
        # Configuración proyecto
        card_proj = CTkCard(scroll, title="Configuración de Proyecto", icon="📂")
        card_proj.pack(fill="x", pady=5)
        
        proj_content = ctk.CTkFrame(card_proj, fg_color="transparent")
        proj_content.pack(fill="x", padx=20, pady=(0, 15))
        
        # Nombre proyecto
        row1 = ctk.CTkFrame(proj_content, fg_color="transparent")
        row1.pack(fill="x", pady=5)
        ctk.CTkLabel(row1, text="Nombre del Proyecto:", font=FONTS["small"], text_color=COLORS["text"], width=150).pack(side="left")
        ctk.CTkEntry(row1, textvariable=self.project_name, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border"], corner_radius=8, height=36).pack(side="left", fill="x", expand=True)
        
        # Carpeta salida
        row2 = ctk.CTkFrame(proj_content, fg_color="transparent")
        row2.pack(fill="x", pady=5)
        ctk.CTkLabel(row2, text="Carpeta de Salida:", font=FONTS["small"], text_color=COLORS["text"], width=150).pack(side="left")
        ctk.CTkEntry(row2, textvariable=self.output_folder, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border"], corner_radius=8, height=36).pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(row2, text="📁", font=FONTS["body"], fg_color=COLORS["bg_light"], hover_color=COLORS["bg_hover"], corner_radius=8, height=36, width=40, command=self.seleccionar_carpeta).pack(side="right")
        
        # Configuración generación
        card_gen = CTkCard(scroll, title="Configuración de Generación", icon="⚙️")
        card_gen.pack(fill="x", pady=5)
        
        gen_content = ctk.CTkFrame(card_gen, fg_color="transparent")
        gen_content.pack(fill="x", padx=20, pady=(0, 15))
        
        # Proveedor de video
        row3 = ctk.CTkFrame(gen_content, fg_color="transparent")
        row3.pack(fill="x", pady=5)
        ctk.CTkLabel(row3, text="Proveedor de Video:", font=FONTS["small"], text_color=COLORS["text"], width=150).pack(side="left")
        
        for key, info in PROVIDERS.items():
            if info["type"] == "video":
                ctk.CTkRadioButton(row3, text=info["name"], variable=self.provider, value=key, font=FONTS["small"], text_color=COLORS["text"], fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"]).pack(side="left", padx=10)
        
        # Voz Edge TTS
        row4 = ctk.CTkFrame(gen_content, fg_color="transparent")
        row4.pack(fill="x", pady=5)
        ctk.CTkLabel(row4, text="Voz (Edge TTS):", font=FONTS["small"], text_color=COLORS["text"], width=150).pack(side="left")
        
        voices = []
        for region, voice_list in EDGE_TTS_VOICES.items():
            for voice_id, voice_name in voice_list:
                voices.append(f"{voice_id} - {voice_name}")
        
        self.voice_combo = ctk.CTkComboBox(row4, values=voices, variable=self.voice, font=FONTS["small"], fg_color=COLORS["bg_input"], border_color=COLORS["border"], button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"], dropdown_fg_color=COLORS["bg_card"], dropdown_hover_color=COLORS["bg_hover"], corner_radius=8, height=36, width=350)
        self.voice_combo.pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(row4, text="🔊 Preview", font=FONTS["small"], fg_color=COLORS["bg_light"], hover_color=COLORS["bg_hover"], corner_radius=8, height=36, command=self.preview_voice).pack(side="left")
        
        # Checkboxes
        row5 = ctk.CTkFrame(gen_content, fg_color="transparent")
        row5.pack(fill="x", pady=10)
        
        ctk.CTkCheckBox(row5, text="Generar Audio (Edge TTS)", variable=self.generate_audio, font=FONTS["small"], text_color=COLORS["text"], fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"]).pack(side="left", padx=(0, 30))
        ctk.CTkCheckBox(row5, text="Generar Video (VEO 3.1)", variable=self.generate_video, font=FONTS["small"], text_color=COLORS["text"], fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"]).pack(side="left")
        
        # Escena inicial
        row6 = ctk.CTkFrame(gen_content, fg_color="transparent")
        row6.pack(fill="x", pady=5)
        ctk.CTkLabel(row6, text="Escena inicial:", font=FONTS["small"], text_color=COLORS["text"], width=150).pack(side="left")
        self.spin_scene = ctk.CTkEntry(row6, textvariable=self.start_scene, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border"], corner_radius=8, height=36, width=80)
        self.spin_scene.pack(side="left")
        
        # Chrome Portable
        card_chrome = CTkCard(scroll, title="Chrome Portable (Browser Automation)", icon="🌐")
        card_chrome.pack(fill="x", pady=5)
        
        chrome_content = ctk.CTkFrame(card_chrome, fg_color="transparent")
        chrome_content.pack(fill="x", padx=20, pady=(0, 15))
        
        chrome_row = ctk.CTkFrame(chrome_content, fg_color="transparent")
        chrome_row.pack(fill="x", pady=5)
        ctk.CTkLabel(chrome_row, text="chrome.exe:", font=FONTS["small"], text_color=COLORS["text"], width=100).pack(side="left")
        ctk.CTkEntry(chrome_row, textvariable=self.chrome_path, font=FONTS["small"], fg_color=COLORS["bg_input"], border_color=COLORS["border"], corner_radius=8, height=36).pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(chrome_row, text="📁 Buscar", font=FONTS["small"], fg_color=COLORS["bg_light"], hover_color=COLORS["bg_hover"], corner_radius=8, height=36, command=self.seleccionar_chrome).pack(side="right")
        
        chrome_status = "✅ Chrome Portable encontrado" if self.chrome_path.get() else "⚠️ No encontrado - Selecciona chrome.exe"
        chrome_color = COLORS["green"] if self.chrome_path.get() else COLORS["orange"]
        
        self.lbl_chrome_status = ctk.CTkLabel(chrome_content, text=chrome_status, font=FONTS["small"], text_color=chrome_color)
        self.lbl_chrome_status.pack(anchor="w", pady=(5, 0))
        
        ctk.CTkLabel(chrome_content, text="💡 Coloca la carpeta 'chrome' (con chrome.exe) junto a studia_ultimate/", font=FONTS["tiny"], text_color=COLORS["text_muted"]).pack(anchor="w")
        
        # Botón para iniciar Chrome con depuración
        chrome_btn_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_medium"], corner_radius=10)
        chrome_btn_frame.pack(fill="x", pady=10)

        chrome_inner = ctk.CTkFrame(chrome_btn_frame, fg_color="transparent")
        chrome_inner.pack(padx=15, pady=15)

        ctk.CTkLabel(chrome_inner, text="PASO 1:", font=FONTS["subtitle"], text_color=COLORS["yellow"]).pack(side="left", padx=(0, 10))
        ctk.CTkButton(chrome_inner, text="🌐 ABRIR CHROME PARA AUTOMATIZACIÓN", font=("Segoe UI", 13, "bold"), fg_color=COLORS["cyan"], hover_color="#0ea5e9", text_color=COLORS["bg_dark"], corner_radius=10, height=45, command=self.abrir_chrome_automatizacion).pack(side="left", padx=(0, 15))
        ctk.CTkLabel(chrome_inner, text="→ Inicia sesión en Google Flow → Luego haz clic en INICIAR PROCESO", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(side="left")

        # Botones de control
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x", pady=15)

        ctk.CTkLabel(btn_frame, text="PASO 2:", font=FONTS["subtitle"], text_color=COLORS["yellow"]).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_frame, text="▶️ INICIAR PROCESO", font=("Segoe UI", 13, "bold"), fg_color=COLORS["green"], hover_color="#16a34a", text_color=COLORS["bg_dark"], corner_radius=10, height=50, command=self.iniciar_proceso).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_frame, text="⏱️ Iniciar con Delay (60s)", font=FONTS["body"], fg_color=COLORS["orange"], hover_color="#fb923c", text_color=COLORS["bg_dark"], corner_radius=10, height=50, command=self.iniciar_con_delay).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_frame, text="⏹️ Detener", font=FONTS["body"], fg_color=COLORS["red"], hover_color="#dc2626", corner_radius=10, height=50, command=self.detener_proceso).pack(side="left")
        
        # Progreso
        self.progress = ctk.CTkProgressBar(scroll, fg_color=COLORS["bg_light"], progress_color=COLORS["cyan"], height=20, corner_radius=10)
        self.progress.pack(fill="x", pady=10)
        self.progress.set(0)
        
        self.lbl_status = ctk.CTkLabel(scroll, text="Listo para iniciar", font=FONTS["body"], text_color=COLORS["cyan"])
        self.lbl_status.pack()
        
        # Log
        card_log = CTkCard(scroll, title="Log de Ejecución", icon="📜")
        card_log.pack(fill="x", pady=5)

        log_content = ctk.CTkFrame(card_log, fg_color="transparent")
        log_content.pack(fill="x", padx=20, pady=(0, 15))

        # Botones de log
        log_btns = ctk.CTkFrame(log_content, fg_color="transparent")
        log_btns.pack(fill="x", pady=(0, 10))

        ctk.CTkButton(log_btns, text="📄 Exportar Log", font=FONTS["small"], fg_color=COLORS["bg_light"], hover_color=COLORS["bg_hover"], corner_radius=8, height=32, command=self.exportar_log).pack(side="left", padx=(0, 10))
        ctk.CTkButton(log_btns, text="🗑️ Limpiar Log", font=FONTS["small"], fg_color=COLORS["bg_light"], hover_color=COLORS["bg_hover"], corner_radius=8, height=32, command=lambda: self.log_text.delete("1.0", "end")).pack(side="left")

        self.log_text = ctk.CTkTextbox(log_content, height=200, font=FONTS["mono_small"], fg_color=COLORS["bg_input"], border_color=COLORS["border"], border_width=1, corner_radius=8)
        self.log_text.pack(fill="x")
        
        self.log("Sistema inicializado. Carga un JSON de escenas para comenzar.")
    
    def log(self, mensaje: str):
        """Añade mensaje al log."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_line = f"[{timestamp}] {mensaje}\n"
        self.log_text.insert("end", log_line)
        self.log_text.see("end")
        self.root.update_idletasks()

        # Guardar automáticamente al archivo de log
        if self.proyecto:
            self._guardar_log_auto(log_line)

    def _guardar_log_auto(self, linea: str):
        """Guarda automáticamente cada línea de log al archivo."""
        try:
            log_file = Path(self.proyecto.carpeta) / "automation_log.txt"
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(linea)
        except:
            pass  # Silencioso si falla

    def exportar_log(self):
        """Exporta el log completo a un archivo."""
        if not self.proyecto:
            # Si no hay proyecto, guardar en ubicación por defecto
            log_path = Path.home() / "STUDIA_automation_log.txt"
        else:
            log_path = Path(self.proyecto.carpeta) / "automation_log.txt"

        try:
            contenido = self.log_text.get("1.0", "end")
            with open(log_path, "w", encoding="utf-8") as f:
                f.write(f"═══════════════════════════════════════════════════════════════\n")
                f.write(f"  STUD.I.A - Video Automation Log\n")
                f.write(f"  Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                if self.proyecto:
                    f.write(f"  Proyecto: {self.proyecto.nombre}\n")
                f.write(f"═══════════════════════════════════════════════════════════════\n\n")
                f.write(contenido)

            self.log(f"📄 Log exportado a: {log_path}")
            messagebox.showinfo("Log Exportado", f"Log guardado en:\n{log_path}")

            # Abrir carpeta del log
            import subprocess
            subprocess.Popen(f'explorer /select,"{log_path}"', shell=True)

        except Exception as e:
            self.log(f"❌ Error exportando log: {e}")
            messagebox.showerror("Error", f"No se pudo exportar el log:\n{e}")
    
    def seleccionar_json(self):
        """Abre diálogo para seleccionar JSON."""
        # Abrir en STUDIA_Projects por defecto
        initial_dir = Path.home() / "STUDIA_Projects"
        if not initial_dir.exists():
            initial_dir = Path.home()
        path = filedialog.askopenfilename(
            title="Seleccionar archivo JSON de escenas",
            initialdir=str(initial_dir),
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if path:
            self.json_path.set(path)
            self.cargar_json(path)
    
    def seleccionar_carpeta(self):
        """Abre diálogo para seleccionar carpeta."""
        initial_dir = Path.home() / "STUDIA_Projects"
        if not initial_dir.exists():
            initial_dir = Path.home()
        path = filedialog.askdirectory(
            title="Seleccionar carpeta de salida",
            initialdir=str(initial_dir)
        )
        if path:
            self.output_folder.set(path)
    
    def cargar_desde_prompts(self):
        """Carga JSON desde el módulo de prompts."""
        if STANDALONE:
            messagebox.showinfo("Info", "Solo disponible en STUD.I.A ULTIMATE")
            return
        
        prompts = get_current_prompts()
        if prompts:
            self.procesar_json(prompts)
            self.log("✅ JSON cargado desde módulo de Prompts")
        else:
            messagebox.showinfo("Info", "No hay prompts disponibles.\nGenera prompts primero.")
    
    def cargar_json(self, path: str):
        """Carga un archivo JSON."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.procesar_json(data)
            self.log(f"✅ JSON cargado: {path}")
        except Exception as e:
            self.log(f"❌ Error cargando JSON: {e}")
            messagebox.showerror("Error", f"No se pudo cargar el JSON:\n{e}")
    
    def procesar_json(self, data: dict):
        """Procesa el JSON y extrae escenas."""
        escenas = []
        
        if "escenas" in data:
            for i, esc in enumerate(data["escenas"], 1):
                escena = Escena(
                    numero=i,
                    texto_es=esc.get("text_es", esc.get("texto", "")),
                    prompt_en=esc.get("prompt_en", esc.get("prompt", "")),
                    negative_prompt=esc.get("negative_prompt", ""),
                    image_prompts=esc.get("image_prompts", []),
                )
                escenas.append(escena)
        
        if not self.project_name.get():
            self.project_name.set(f"proyecto_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        
        carpeta = Path(self.output_folder.get()) / self.project_name.get()
        self.proyecto = Proyecto(
            nombre=self.project_name.get(),
            carpeta=str(carpeta),
            escenas=escenas
        )
        
        self.log(f"📋 Proyecto: {self.proyecto.nombre}")
        self.log(f"📁 Carpeta: {self.proyecto.carpeta}")
        self.log(f"🎬 Escenas: {len(escenas)}")
    
    def abrir_chrome_automatizacion(self):
        """Abre Chrome Portable con depuracion remota para permitir conexion del bot."""
        import subprocess

        chrome = self.chrome_path.get()
        if not chrome or not Path(chrome).exists():
            # Intentar encontrar Chrome del sistema
            posibles = [
                Path("C:/Program Files/Google/Chrome/Application/chrome.exe"),
                Path("C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"),
                Path.home() / "AppData" / "Local" / "Google" / "Chrome" / "Application" / "chrome.exe",
            ]
            for p in posibles:
                if p.exists():
                    chrome = str(p)
                    break

        if not chrome or not Path(chrome).exists():
            messagebox.showerror("Error", "No se encontro Chrome.\n\nConfigura la ruta a chrome.exe primero.")
            return

        # Obtener URL segun proveedor seleccionado
        selected_provider = self.provider.get()
        provider_info = PROVIDERS.get(selected_provider, PROVIDERS["veo31"])
        provider_url = provider_info["url"]
        provider_name = provider_info["name"]

        self.log("=" * 50)
        self.log(f"ABRIENDO CHROME PARA {provider_name.upper()}")
        self.log("=" * 50)
        self.log(f"   Chrome: {chrome}")
        self.log(f"   URL: {provider_url}")

        # Crear carpeta de perfil para Chrome de automatizacion
        user_data_dir = Path.home() / "STUDIA_Chrome_Profile"
        user_data_dir.mkdir(exist_ok=True)

        # Argumentos para Chrome con depuracion remota
        args = [
            chrome,
            "--remote-debugging-port=9222",
            f"--user-data-dir={user_data_dir}",
            "--no-first-run",
            "--no-default-browser-check",
            provider_url  # URL segun proveedor seleccionado
        ]

        try:
            self.log("   Iniciando Chrome con depuracion remota (puerto 9222)...")
            subprocess.Popen(args)
            self.log("")
            self.log("Chrome abierto correctamente!")
            self.log("")
            self.log("SIGUIENTE PASO:")
            if selected_provider == "sora2":
                self.log("   1. Inicia sesion con tu cuenta de OpenAI")
                self.log("   2. Espera a que cargue Sora")
                self.log("   3. Haz clic en 'INICIAR PROCESO' aqui")
            else:
                self.log("   1. Inicia sesion con tu cuenta de Google")
                self.log("   2. Espera a que cargue Flow")
                self.log("   3. Selecciona 'Text to Video'")
                self.log("   4. Haz clic en 'INICIAR PROCESO' aqui")
            self.log("")

            if selected_provider == "sora2":
                messagebox.showinfo(
                    "Chrome Abierto",
                    f"Chrome se ha abierto con Sora 2.\n\n"
                    "PASOS:\n"
                    "1. Inicia sesion con OpenAI\n"
                    "2. Espera a que cargue Sora\n"
                    "3. Vuelve aqui y haz clic en INICIAR PROCESO"
                )
            else:
                messagebox.showinfo(
                    "Chrome Abierto",
                    "Chrome se ha abierto con Google Flow.\n\n"
                    "PASOS:\n"
                    "1. Inicia sesion con Google\n"
                    "2. Espera a que cargue Flow\n"
                    "3. Selecciona 'Text to Video'\n"
                    "4. Vuelve aqui y haz clic en INICIAR PROCESO"
                )

        except Exception as e:
            self.log(f"❌ Error abriendo Chrome: {e}")
            messagebox.showerror("Error", f"No se pudo abrir Chrome:\n{e}")

    def preview_voice(self):
        """Previsualiza la voz seleccionada."""
        voice_id = self.voice.get().split(" - ")[0]
        self.log(f"🔊 Probando voz: {voice_id}")
        
        tts = EdgeTTSGenerator(voice=voice_id)
        temp_file = str(Path.home() / "temp_voice_preview.mp3")
        
        if tts.generar("Hola, esta es una prueba de voz para STUD.I.A Ultimate", temp_file):
            self.log("✅ Audio generado. Reproduciendo...")
            try:
                import subprocess
                if sys.platform == "win32":
                    subprocess.Popen(["start", temp_file], shell=True)
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", temp_file])
                else:
                    subprocess.Popen(["xdg-open", temp_file])
            except:
                self.log(f"Audio guardado en: {temp_file}")
        else:
            self.log("❌ Error generando preview")
    
    def crear_popup_progreso(self):
        """Crea una ventana pequeña de progreso siempre visible."""
        self.popup = ctk.CTkToplevel(self.root)
        self.popup.title("📊 Progreso VEO 3")
        self.popup.geometry("320x180")
        self.popup.configure(fg_color=COLORS["bg_dark"])
        self.popup.resizable(False, False)
        self.popup.attributes("-topmost", True)
        
        self.popup.update_idletasks()
        screen_w = self.popup.winfo_screenwidth()
        screen_h = self.popup.winfo_screenheight()
        self.popup.geometry(f"320x180+{screen_w-340}+{screen_h-250}")
        
        ctk.CTkLabel(self.popup, text="🎬 GENERANDO VIDEOS", font=("Segoe UI", 14, "bold"), text_color=COLORS["cyan"]).pack(pady=(15, 10))
        
        self.popup_status = ctk.CTkLabel(self.popup, text="Iniciando...", font=FONTS["body"], text_color=COLORS["text"])
        self.popup_status.pack(pady=5)
        
        self.popup_escena = ctk.CTkLabel(self.popup, text="Escena: -/-", font=FONTS["subtitle"], text_color=COLORS["green"])
        self.popup_escena.pack(pady=5)
        
        self.popup_progress = ctk.CTkProgressBar(self.popup, fg_color=COLORS["bg_light"], progress_color=COLORS["cyan"], height=15, corner_radius=8, width=280)
        self.popup_progress.pack(pady=10)
        self.popup_progress.set(0)
        
        ctk.CTkButton(self.popup, text="⏹ DETENER", font=FONTS["small"], fg_color=COLORS["red"], hover_color="#dc2626", corner_radius=8, height=35, command=self.detener_proceso).pack(pady=10)
    
    def actualizar_popup(self, escena_actual, total, estado="Generando..."):
        """Actualiza el pop-up de progreso."""
        if hasattr(self, 'popup') and self.popup.winfo_exists():
            self.popup_escena.configure(text=f"Escena: {escena_actual}/{total}")
            self.popup_status.configure(text=estado)
            self.popup_progress.set(escena_actual / total)
            self.popup.update()
    
    def cerrar_popup(self):
        """Cierra el pop-up de progreso."""
        if hasattr(self, 'popup') and self.popup.winfo_exists():
            self.popup.destroy()
    
    def iniciar_proceso(self):
        """Inicia el proceso de generación."""
        if not self.proyecto:
            messagebox.showwarning("Aviso", "Primero carga un archivo JSON")
            return

        # Verificar si Chrome con depuración está activo
        self.log("🔍 Verificando conexión a Chrome...")

        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('127.0.0.1', 9222))
            sock.close()

            if result != 0:
                # Puerto 9222 no disponible - Chrome no está con depuración remota
                respuesta = messagebox.askyesno(
                    "Chrome no detectado",
                    "No se detectó Chrome con depuración remota (puerto 9222).\n\n"
                    "¿Quieres que lo abra automáticamente?\n\n"
                    "(Si ya tienes Chrome abierto normal, ciérralo primero)"
                )
                if respuesta:
                    self.abrir_chrome_automatizacion()
                    return
                else:
                    self.log("⚠️ Continuando sin depuración remota...")
            else:
                self.log("✅ Chrome con depuración remota detectado en puerto 9222")

        except Exception as e:
            self.log(f"⚠️ No se pudo verificar puerto: {e}")

        self.running = True
        self.stop_requested = False

        self.crear_popup_progreso()

        thread = threading.Thread(target=self._ejecutar_proceso)
        thread.daemon = True
        thread.start()
    
    def iniciar_con_delay(self):
        """Inicia con delay de 60 segundos."""
        self.log("⏱️ Iniciando en 60 segundos...")
        self.root.after(60000, self.iniciar_proceso)
    
    def detener_proceso(self):
        """Detiene el proceso."""
        self.stop_requested = True
        self.log("⏹️ Deteniendo proceso...")
        if self.browser:
            self.browser.cerrar()
    
    def _ejecutar_proceso(self):
        """Ejecuta el proceso de generación."""
        try:
            escenas = self.proyecto.escenas[self.start_scene.get() - 1:]
            total = len(escenas)
            
            self.log(f"🚀 Iniciando proceso para {total} escenas")
            
            # 1. Generar audio
            if self.generate_audio.get():
                self.log("🔊 Generando audios con Edge TTS...")
                voice_id = self.voice.get().split(" - ")[0]
                tts = EdgeTTSGenerator(voice=voice_id)
                
                carpeta_audio = Path(self.proyecto.carpeta) / "audio"
                
                for i, escena in enumerate(escenas):
                    if self.stop_requested:
                        break
                    
                    output_path = str(carpeta_audio / f"escena_{escena.numero:03d}.mp3")
                    if tts.generar(escena.texto_es, output_path):
                        escena.audio_path = output_path
                        self.log(f"  ✅ Audio {i+1}/{total}: escena_{escena.numero:03d}.mp3")
                    
                    self.progress.set(((i + 1) / total) * 0.5)
                    self.root.update_idletasks()
            
            # 2. Generar videos
            if self.generate_video.get() and not self.stop_requested:
                self.log("🎬 Iniciando generación de videos con VEO 3.1...")
                
                chrome = self.chrome_path.get()
                if chrome:
                    self.log(f"🌐 Usando Chrome: {chrome}")
                    # Buscar chromedriver según plataforma
                    import platform as _plat
                    if _plat.system() == "Darwin":  # Mac
                        # En Mac, chromedriver se instala globalmente
                        chromedriver_paths = [
                            Path("/usr/local/bin/chromedriver"),
                            Path("/opt/homebrew/bin/chromedriver"),
                        ]
                        chromedriver = None
                        for p in chromedriver_paths:
                            if p.exists():
                                chromedriver = p
                                break
                        if chromedriver:
                            self.log(f"✅ ChromeDriver encontrado: {chromedriver}")
                        else:
                            self.log("❌ ChromeDriver NO encontrado")
                            self.log("💡 Instala con: brew install chromedriver")
                    else:  # Windows
                        chromedriver = Path(chrome).parent / "chromedriver.exe"
                        if chromedriver.exists():
                            self.log(f"✅ ChromeDriver encontrado: {chromedriver}")
                        else:
                            self.log(f"❌ ChromeDriver NO encontrado en: {chromedriver}")
                            self.log("💡 Descarga chromedriver.exe de:")
                            self.log("   https://storage.googleapis.com/chrome-for-testing-public/143.0.7499.42/win64/chromedriver-win64.zip")
                else:
                    self.log("⚠️ Chrome Portable no configurado, usando Chrome del sistema")
                
                try:
                    # Determinar qué proveedor usar
                    selected_provider = self.provider.get()
                    provider_name = PROVIDERS.get(selected_provider, {}).get("name", "VEO 3.1")

                    # Verificar si el browser existente es del tipo correcto
                    browser_type_correct = False
                    if self.browser and self.browser.logged_in and self.browser.driver:
                        # Verificar tipo de browser
                        if selected_provider == "sora2" and isinstance(self.browser, Sora2Automation):
                            browser_type_correct = True
                        elif selected_provider != "sora2" and isinstance(self.browser, VEO31Automation):
                            browser_type_correct = True

                        if browser_type_correct:
                            try:
                                _ = self.browser.driver.current_url
                                self.log(f"Reutilizando Chrome existente ({provider_name})...")
                                self.browser.download_folder = str(Path(self.proyecto.carpeta) / "videos")
                            except:
                                self.log("Chrome existente no responde, reconectando...")
                                self.browser = None
                        else:
                            self.log(f"Cambiando de proveedor a {provider_name}...")
                            # Cerrar browser anterior si existe
                            if self.browser and self.browser.driver:
                                try:
                                    self.browser.driver.quit()
                                except:
                                    pass
                            self.browser = None

                    if not self.browser:
                        # Crear instancia según proveedor seleccionado
                        if selected_provider == "sora2":
                            self.log("🎬 Usando Sora 2 (OpenAI)...")
                            self.browser = Sora2Automation(
                                download_folder=str(Path(self.proyecto.carpeta) / "videos"),
                                chrome_path=chrome if chrome else None
                            )
                        else:
                            self.log("🎬 Usando VEO 3.1 (Google Flow)...")
                            self.browser = VEO31Automation(
                                download_folder=str(Path(self.proyecto.carpeta) / "videos"),
                                chrome_path=chrome if chrome else None
                            )

                        self.log("🚀 Iniciando Chrome...")
                        login_result = self.browser.login()

                        if not login_result:
                            self.log(f"❌ No se pudo iniciar sesión en {provider_name}")
                            if self.browser and hasattr(self.browser, 'last_error'):
                                self.log(f"   Error: {self.browser.last_error}")
                            return
                    
                    _fallos_consecutivos = 0
                    _videos_exitosos = 0
                    
                    for i, escena in enumerate(escenas):
                        if self.stop_requested:
                            break
                        
                        self.lbl_status.configure(text=f"Generando escena {escena.numero}/{total}")
                        self.actualizar_popup(i+1, total, f"Procesando escena {escena.numero}...")
                        
                        prompt = escena.video_prompt or escena.prompt_en
                        
                        video_path = self.browser.generar_video(
                            prompt=prompt,
                            escena_num=escena.numero,
                            carpeta_destino=self.proyecto.carpeta
                        )
                        
                        if video_path:
                            escena.video_path = video_path
                            escena.status = "completed"
                            self.log(f"  ✅ Video {i+1}/{total}: escena_{escena.numero:03d}.mp4")
                            self.actualizar_popup(i+1, total, f"✅ Escena {escena.numero} completada")

                            _fallos_consecutivos = 0
                            _videos_exitosos += 1

                            # Pausa entre escenas para evitar rate limiting
                            if i < len(escenas) - 1:  # No pausar después de la última
                                pausa_entre = 15
                                self.log(f"  ⏳ Esperando {pausa_entre}s antes de siguiente escena...")
                                for seg in range(pausa_entre, 0, -1):
                                    if self.stop_requested:
                                        break
                                    self.lbl_status.configure(text=f"⏳ Pausa: {seg}s")
                                    self.root.update_idletasks()
                                    time.sleep(1)

                            # Pausa preventiva según el provider
                            # SORA 2: cada 5 videos (límite simultáneo)
                            # VEO 3: cada 15 videos (rate limiting)
                            if selected_provider == "sora2":
                                videos_para_pausa = 5
                                pausa_segundos = 60
                                mensaje_pausa = "SORA 2 límite de 5 generaciones simultáneas"
                            else:
                                videos_para_pausa = 15
                                pausa_segundos = 180
                                mensaje_pausa = f"rate limit de {selected_provider.upper()}"
                            
                            if _videos_exitosos > 0 and _videos_exitosos % videos_para_pausa == 0:
                                self.log(f"⏸️ PAUSA PREVENTIVA: {_videos_exitosos} videos generados")
                                self.log(f"   Esperando {pausa_segundos}s para evitar {mensaje_pausa}...")
                                
                                for seg in range(pausa_segundos, 0, -5):
                                    if self.stop_requested:
                                        break
                                    self.actualizar_popup(i+1, total, f"⏸️ Pausa: {seg}s restantes")
                                    self.lbl_status.configure(text=f"⏸️ Pausa anti-limit: {seg}s")
                                    self.root.update_idletasks()
                                    time.sleep(5)
                                
                                self.log("🔄 Iniciando nueva conversación...")
                                self.actualizar_popup(i+1, total, "🔄 Refrescando sesión...")
                                if self.browser.nueva_conversacion():
                                    self.log("✅ Nueva conversación iniciada - Continuando...")
                                else:
                                    self.log("⚠️ No se pudo refrescar, continuando de todas formas...")
                        else:
                            escena.status = "error"
                            # Mostrar razón específica del error
                            error_reason = getattr(self.browser, 'last_error_reason', None)
                            if error_reason:
                                self.log(f"  ❌ Error en escena {escena.numero}: {error_reason}")
                                escena.error_reason = error_reason
                                self.browser.last_error_reason = None  # Reset
                            else:
                                self.log(f"  ❌ Error en escena {escena.numero}: Sin progreso detectado")

                            self.actualizar_popup(i+1, total, f"❌ Error escena {escena.numero}")

                            _fallos_consecutivos += 1

                            # Detectar alta demanda de Google Flow
                            if hasattr(self.browser, 'detectar_alta_demanda') and self.browser.detectar_alta_demanda():
                                self.log("🌐 ⚠️ ALTA DEMANDA detectada en Google Flow")
                                self.log("   Tip: Usa VPN conectada a USA para mejores resultados")

                            # Pausa corta después del primer fallo
                            if _fallos_consecutivos == 1:
                                pausa_corta = 20
                                self.log(f"  ⏳ Pausa de {pausa_corta}s antes de siguiente intento...")
                                for seg in range(pausa_corta, 0, -1):
                                    if self.stop_requested:
                                        break
                                    self.lbl_status.configure(text=f"⏳ Pausa: {seg}s")
                                    self.root.update_idletasks()
                                    time.sleep(1)

                            # 2 fallos: nueva conversación
                            if _fallos_consecutivos == 2:
                                self.log(f"⚠️ {_fallos_consecutivos} fallos consecutivos")
                                pausa_error = 60
                                self.log(f"⏸️ Pausa de {pausa_error}s antes de reintentar...")
                                for seg in range(pausa_error, 0, -5):
                                    if self.stop_requested:
                                        break
                                    self.actualizar_popup(i+1, total, f"⏸️ Pausa: {seg}s")
                                    self.lbl_status.configure(text=f"⏸️ Pausa por errores: {seg}s")
                                    self.root.update_idletasks()
                                    time.sleep(5)

                                self.log("🔄 Iniciando nueva conversación...")
                                self.actualizar_popup(i+1, total, "🔄 Refrescando sesión...")
                                if self.browser.nueva_conversacion():
                                    self.log("✅ Nueva conversación iniciada")
                                else:
                                    self.log("⚠️ No se pudo iniciar nueva conversación")

                            # 3 fallos: limpiar cookies (recomendado por comunidad)
                            elif _fallos_consecutivos == 3:
                                self.log(f"⚠️ {_fallos_consecutivos} fallos consecutivos - Limpiando cookies...")
                                pausa_error = 45
                                self.log(f"⏸️ Pausa de {pausa_error}s...")
                                for seg in range(pausa_error, 0, -5):
                                    if self.stop_requested:
                                        break
                                    self.actualizar_popup(i+1, total, f"⏸️ Pausa: {seg}s")
                                    self.lbl_status.configure(text=f"⏸️ Preparando limpieza: {seg}s")
                                    self.root.update_idletasks()
                                    time.sleep(5)

                                self.log("🧹 Limpiando cookies y storage...")
                                self.actualizar_popup(i+1, total, "🧹 Limpiando cookies...")
                                if hasattr(self.browser, 'limpiar_cookies') and self.browser.limpiar_cookies():
                                    self.log("✅ Cookies limpiadas - Sesión renovada")
                                    _fallos_consecutivos = 0  # Reset después de limpiar
                                else:
                                    self.log("⚠️ No se pudieron limpiar las cookies")

                            # 4+ fallos: pausa larga + limpiar cookies de nuevo
                            elif _fallos_consecutivos >= 4:
                                self.log(f"🚨 {_fallos_consecutivos} fallos consecutivos - Pausa larga")
                                pausa_larga = 180
                                self.log(f"🚨 Demasiados errores. Pausa de {pausa_larga//60} minutos...")
                                self.log("   Tip: Verifica tu VPN esté conectada a USA")
                                for seg in range(pausa_larga, 0, -10):
                                    if self.stop_requested:
                                        break
                                    self.actualizar_popup(i+1, total, f"🚨 Pausa larga: {seg//60}:{seg%60:02d}")
                                    self.lbl_status.configure(text=f"🚨 Pausa larga: {seg//60}:{seg%60:02d}")
                                    self.root.update_idletasks()
                                    time.sleep(10)

                                # Limpiar cookies después de pausa larga
                                self.log("🧹 Limpieza profunda de sesión...")
                                if hasattr(self.browser, 'limpiar_cookies') and self.browser.limpiar_cookies():
                                    self.log("✅ Sesión completamente renovada")
                                    _fallos_consecutivos = 0
                        
                        self.progress.set(0.5 + ((i + 1) / total) * 0.5)
                        self.root.update_idletasks()
                    
                except Exception as e:
                    self.log(f"❌ Error: {str(e)}")
                    import traceback
                    self.log(f"   {traceback.format_exc()}")
            
            # Finalizar
            if not self.stop_requested:
                self.log("=" * 50)
                self.log("✅ PROCESO COMPLETADO")
                self.log("")

                # Resumen de resultados
                exitosos = [e for e in escenas if e.status == "completed"]
                fallidos = [e for e in escenas if e.status == "error"]

                self.log(f"📊 RESUMEN:")
                self.log(f"   ✅ Videos exitosos: {len(exitosos)}/{total}")
                self.log(f"   ❌ Videos fallidos: {len(fallidos)}/{total}")

                if fallidos:
                    self.log("")
                    self.log("📋 ESCENAS FALLIDAS:")
                    for esc in fallidos:
                        reason = getattr(esc, 'error_reason', 'Sin razón específica')
                        self.log(f"   • Escena {esc.numero}: {reason}")

                self.log("")
                self.log(f"📁 Videos guardados en: {self.proyecto.carpeta}\\videos")
                self.log(f"📄 Log guardado en: {self.proyecto.carpeta}\\automation_log.txt")
                self.log("")
                self.log("💡 Chrome sigue abierto - ciérralo cuando quieras")
                self.lbl_status.configure(text=f"✅ Completado: {len(exitosos)}/{total} videos")
                self.progress.set(1)
                self.actualizar_popup(total, total, "✅ COMPLETADO")
            else:
                self.log("⏹️ Proceso detenido por el usuario")
                self.lbl_status.configure(text="Proceso detenido")
            
            self.root.after(3000, self.cerrar_popup)
            
        except Exception as e:
            self.log(f"❌ Error en proceso: {e}")
            self.lbl_status.configure(text=f"Error: {e}")
        
        self.running = False


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA STUD.I.A
# ═══════════════════════════════════════════════════════════════════════════════

def crear_modulo(parent_frame, root):
    """Crea el módulo embebido en STUD.I.A."""
    return VideoAutomationGUI(root, embedded=True, parent_frame=parent_frame)


def main():
    """Punto de entrada standalone."""
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title("🎬 STUD.I.A - Video Automation (VEO 3.1)")
    root.geometry("950x750")
    root.configure(fg_color=COLORS["bg_dark"])
    
    app = VideoAutomationGUI(root)
    root.mainloop()


def abrir_modulo(parent=None, embedded=False, parent_frame=None):
    """Función de entrada para el launcher."""
    if embedded and parent_frame:
        VideoAutomationGUI(parent, embedded=True, parent_frame=parent_frame)
    elif parent:
        VideoAutomationGUI(parent, embedded=False)
    else:
        main()


if __name__ == "__main__":
    main()
