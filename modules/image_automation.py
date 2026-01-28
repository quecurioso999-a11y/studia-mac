#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║              STUD.I.A ULTIMATE - Image & Video Automation Module              ║
║                                                                               ║
║  Automatiza:                                                                  ║
║  - Text-to-Image: Genera imágenes desde prompts (Google Flow / Nano Banana)   ║
║  - Image-to-Video: Anima imágenes con VEO 3.1                                 ║
║  - Pipeline completo: Guion → Imágenes → Videos                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import time
import re
import shutil
import threading
import queue
import platform
from pathlib import Path
from datetime import datetime

# Detectar plataforma
IS_MAC = platform.system() == "Darwin"
IS_WINDOWS = platform.system() == "Windows"

# ═══════════════════════════════════════════════════════════════════════════════
# UI IMPORTS
# ═══════════════════════════════════════════════════════════════════════════════

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox

# Selenium imports
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.action_chains import ActionChains
    from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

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
    "red": "#ef4444",
    "pink": "#ec4899",
    "text": "#f8fafc",
    "text_secondary": "#cbd5e1",
    "text_muted": "#64748b",
    "border": "#2d2d3a",
    "border_light": "#3d3d4a",
}

FONTS = {
    "title": ("Segoe UI", 20, "bold"),
    "subtitle": ("Segoe UI", 14, "bold"),
    "body": ("Segoe UI", 12),
    "small": ("Segoe UI", 11),
    "tiny": ("Segoe UI", 10),
}

# URLs
GOOGLE_FLOW_URL = "https://labs.google/fx/tools/flow"


# ═══════════════════════════════════════════════════════════════════════════════
# COMPONENTES UI REUTILIZABLES
# ═══════════════════════════════════════════════════════════════════════════════

class CTkCard(ctk.CTkFrame):
    """Card con estilo moderno."""
    def __init__(self, master, title=None, icon=None, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["bg_card"],
            corner_radius=15,
            border_width=1,
            border_color=COLORS["border"],
            **kwargs
        )
        
        if title:
            header = ctk.CTkFrame(self, fg_color="transparent")
            header.pack(fill="x", padx=20, pady=(15, 10))
            
            title_text = f"{icon}  {title}" if icon else title
            ctk.CTkLabel(
                header,
                text=title_text,
                font=FONTS["subtitle"],
                text_color=COLORS["cyan"]
            ).pack(side="left")


class StepIndicator(ctk.CTkFrame):
    """Indicador de paso numerado."""
    def __init__(self, master, number, title, description="", **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        circle = ctk.CTkFrame(self, width=32, height=32, corner_radius=16, fg_color=COLORS["primary"])
        circle.pack(side="left", padx=(0, 12))
        circle.pack_propagate(False)
        
        ctk.CTkLabel(circle, text=str(number), font=("Segoe UI", 13, "bold"), text_color="#ffffff").place(relx=0.5, rely=0.5, anchor="center")
        
        text_frame = ctk.CTkFrame(self, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(text_frame, text=title, font=FONTS["body"], text_color=COLORS["text"], anchor="w").pack(fill="x")
        
        if description:
            ctk.CTkLabel(text_frame, text=description, font=FONTS["tiny"], text_color=COLORS["text_muted"], anchor="w").pack(fill="x")


class ModeSelector(ctk.CTkFrame):
    """Selector de modo con botones radio visuales."""
    def __init__(self, master, modes, variable, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        for mode in modes:
            btn = ctk.CTkRadioButton(
                self,
                text=f"  {mode['icon']}  {mode['name']}",
                variable=variable,
                value=mode['value'],
                font=FONTS["body"],
                text_color=COLORS["text"],
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                border_color=COLORS["border_light"]
            )
            btn.pack(anchor="w", pady=5)
            
            if mode.get('description'):
                ctk.CTkLabel(
                    self,
                    text=f"      {mode['description']}",
                    font=FONTS["tiny"],
                    text_color=COLORS["text_muted"]
                ).pack(anchor="w", pady=(0, 8))


# ═══════════════════════════════════════════════════════════════════════════════
# CLASE DE AUTOMATIZACIÓN (LÓGICA TÉCNICA - SIN CAMBIOS)
# ═══════════════════════════════════════════════════════════════════════════════

class ImageVideoAutomation:
    """
    Automatización completa de imágenes y videos en Google Flow.
    
    Modos:
    1. TEXT_TO_IMAGE: Genera imágenes desde prompts de texto
    2. IMAGE_TO_VIDEO: Anima imágenes existentes con VEO 3.1
    3. FULL_PIPELINE: Text → Image → Video (todo automático)
    """
    
    def __init__(self, chrome_path=None, chromedriver_path=None, output_folder=None, log_callback=None):
        self.chrome_path = chrome_path
        self.chromedriver_path = chromedriver_path
        self.output_folder = Path(output_folder) if output_folder else Path.home() / "STUDIA_Output"
        self.images_folder = self.output_folder / "images"
        self.videos_folder = self.output_folder / "videos"
        self.driver = None
        self.prompts_data = None
        self.generated_images = []
        self.log_callback = log_callback
        
        # Crear carpetas
        self.images_folder.mkdir(parents=True, exist_ok=True)
        self.videos_folder.mkdir(parents=True, exist_ok=True)
    
    def log(self, msg):
        """Log con timestamp"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_msg = f"[{timestamp}] {msg}"
        print(log_msg)
        if self.log_callback:
            self.log_callback(log_msg)
    
    # =========================================================================
    # CHROME SETUP
    # =========================================================================
    
    def find_chrome_portable(self):
        """Busca Chrome Portable (Windows) o Chrome del sistema (Mac)"""
        if IS_MAC:
            possible_paths = [
                Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
                Path.home() / "Applications" / "Google Chrome.app" / "Contents" / "MacOS" / "Google Chrome",
                Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
            ]
        else:  # Windows
            possible_paths = [
                Path(__file__).parent.parent / "chrome" / "chrome.exe",
                Path.cwd() / "chrome" / "chrome.exe",
                Path.home() / "Desktop" / "studia_ultimate" / "chrome" / "chrome.exe",
            ]
        for path in possible_paths:
            if path.exists():
                return str(path)
        return None
    
    def find_chromedriver(self):
        """Busca ChromeDriver"""
        if IS_MAC:
            possible_paths = [
                Path("/usr/local/bin/chromedriver"),
                Path("/opt/homebrew/bin/chromedriver"),
                Path.home() / "bin" / "chromedriver",
                Path.home() / ".local" / "bin" / "chromedriver",
            ]
        else:  # Windows
            possible_paths = [
                Path(__file__).parent.parent / "chrome" / "chromedriver.exe",
                Path.cwd() / "chrome" / "chromedriver.exe",
                Path.home() / "Desktop" / "studia_ultimate" / "chrome" / "chromedriver.exe",
            ]
        for path in possible_paths:
            if path.exists():
                return str(path)
        return None
    
    def iniciar_chrome(self, download_folder=None):
        """Inicia Chrome con Selenium"""
        if not SELENIUM_AVAILABLE:
            self.log("❌ Selenium no disponible. Instala con: pip install selenium")
            return False
        
        if self.driver:
            try:
                _ = self.driver.current_url
                self.log("✅ Reutilizando Chrome existente")
                return True
            except:
                self.driver = None
        
        self.log("🔧 Iniciando Chrome...")
        
        if not self.chrome_path:
            self.chrome_path = self.find_chrome_portable()
        if not self.chromedriver_path:
            self.chromedriver_path = self.find_chromedriver()
        
        if not self.chromedriver_path:
            if IS_MAC:
                self.log("❌ No se encontró chromedriver. Instala con: brew install chromedriver")
            else:
                self.log("❌ No se encontró chromedriver.exe")
            return False
        
        dl_folder = str(download_folder or self.images_folder)
        
        options = Options()
        options.add_argument("--start-maximized")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        prefs = {
            "download.default_directory": dl_folder,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True
        }
        options.add_experimental_option("prefs", prefs)
        
        if self.chrome_path:
            options.binary_location = self.chrome_path
        
        try:
            service = Service(self.chromedriver_path)
            self.driver = webdriver.Chrome(service=service, options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.log("✅ Chrome iniciado!")
            return True
        except Exception as e:
            self.log(f"❌ Error iniciando Chrome: {e}")
            return False
    
    def navegar(self, url):
        """Navega a una URL"""
        try:
            self.driver.get(url)
            time.sleep(3)
            return True
        except Exception as e:
            self.log(f"❌ Error navegando: {e}")
            return False
    
    def cargar_prompts(self, json_path=None, json_data=None):
        """Carga prompts desde archivo JSON o diccionario"""
        try:
            if json_data:
                self.prompts_data = json_data
            elif json_path:
                with open(json_path, 'r', encoding='utf-8') as f:
                    self.prompts_data = json.load(f)
            else:
                self.log("❌ No se proporcionó JSON")
                return False
            
            escenas = self.prompts_data.get("escenas", self.prompts_data.get("scenes", []))
            self.log(f"✅ Cargados {len(escenas)} prompts")
            return True
        except Exception as e:
            self.log(f"❌ Error cargando JSON: {e}")
            return False
    
    # =========================================================================
    # TEXT-TO-IMAGE
    # =========================================================================
    
    def escribir_prompt_imagen(self, texto):
        """Escribe prompt en el campo de Google Flow Images"""
        try:
            target = self.driver.execute_script("""
                let textareas = document.querySelectorAll('textarea');
                for (let t of textareas) {
                    if (t.offsetParent !== null && !t.disabled) {
                        return t;
                    }
                }
                let inputs = document.querySelectorAll('input[type="text"]');
                for (let i of inputs) {
                    if (i.offsetParent !== null && i.placeholder) {
                        return i;
                    }
                }
                return null;
            """)
            
            if not target:
                self.log("  ❌ No se encontró campo de prompt")
                return False
            
            target.click()
            time.sleep(0.2)
            
            self.driver.execute_script("""
                let el = arguments[0];
                let text = arguments[1];
                el.value = text;
                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
            """, target, texto)
            
            time.sleep(0.3)
            self.log(f"  📝 Prompt escrito ({len(texto)} chars)")
            return True
            
        except Exception as e:
            self.log(f"  ❌ Error: {e}")
            return False
    
    def clic_generar_imagen(self):
        """Envía el prompt con ESPACIO + ENTER"""
        try:
            textarea = self.driver.find_element(By.CSS_SELECTOR, "textarea")
            textarea.click()
            time.sleep(0.2)
            textarea.send_keys(" ")
            time.sleep(0.1)
            textarea.send_keys(Keys.ENTER)
            self.log("  ⏎ Enviado!")
            time.sleep(1)
            return True
        except Exception as e:
            self.log(f"  ⚠️ Error: {e}")
            return False
    
    def esperar_imagen_generada(self, timeout=180):
        """Espera a que la imagen se genere"""
        self.log("  ⏳ Esperando generación...")
        start = time.time()
        last_progress = ""
        
        while time.time() - start < timeout:
            try:
                progress = self.driver.execute_script(r"""
                    let els = document.querySelectorAll('*');
                    for (let el of els) {
                        if (el.children.length === 0) {
                            let text = el.textContent.trim();
                            if (text.match(/^\d+%$/)) return text;
                        }
                    }
                    return null;
                """)
                
                if progress and progress != last_progress:
                    self.log(f"  📊 {progress}")
                    last_progress = progress
                
                has_new_image = self.driver.execute_script("""
                    let images = document.querySelectorAll('img');
                    for (let img of images) {
                        if (img.naturalWidth > 300 && img.offsetParent !== null) {
                            let src = img.src || '';
                            if (!src.includes('icon') && !src.includes('logo') && 
                                !src.includes('avatar') && !src.includes('profile')) {
                                return true;
                            }
                        }
                    }
                    return false;
                """)
                
                if has_new_image and (not progress or progress == "100%"):
                    time.sleep(2)
                    self.log("  ✅ Imagen generada!")
                    return True
                    
            except:
                pass
            
            time.sleep(2)
        
        self.log("  ⚠️ Timeout")
        return False
    
    def descargar_imagen(self, nombre, calidad="1K"):
        """Descarga la imagen"""
        try:
            self.log(f"  📥 Descargando...")
            
            clicked = self.driver.execute_script("""
                for (let b of document.querySelectorAll('button, div, span')) {
                    let text = b.textContent.trim();
                    if (text === 'Download' && b.offsetParent !== null) {
                        let rect = b.getBoundingClientRect();
                        if (rect.width > 50) {
                            b.click();
                            return true;
                        }
                    }
                }
                return false;
            """)
            
            if clicked:
                self.log(f"  💾 Descargado!")
                time.sleep(2)
                return str(self.images_folder / f"{nombre}.png")
            
            return str(self.images_folder / f"{nombre}.png")
                
        except Exception as e:
            self.log(f"  ❌ Error: {e}")
            return None
    
    def generar_imagen(self, prompt, nombre, calidad="1K"):
        """Pipeline: prompt → imagen → descarga"""
        self.log(f"🎨 Generando: {nombre}")
        
        if not self.escribir_prompt_imagen(prompt):
            return None
        
        time.sleep(0.5)
        
        if not self.clic_generar_imagen():
            return None
        
        if not self.esperar_imagen_generada():
            return None
        
        self.descargar_imagen(nombre, calidad)
        
        time.sleep(2)
        archivos = list(self.images_folder.glob("*.png")) + list(self.images_folder.glob("*.jpg"))
        if archivos:
            ultimo = max(archivos, key=lambda f: f.stat().st_mtime)
            nuevo_nombre = self.images_folder / f"{nombre}.png"
            if ultimo != nuevo_nombre:
                try:
                    shutil.move(str(ultimo), str(nuevo_nombre))
                except:
                    pass
            self.log(f"  📁 Guardado: {nuevo_nombre.name}")
            return str(nuevo_nombre)
        
        return None
    
    def procesar_imagenes(self, calidad="1K", delay=5):
        """Procesa todos los prompts del JSON"""
        if not self.prompts_data:
            self.log("❌ No hay prompts cargados")
            return []
        
        escenas = self.prompts_data.get("escenas", self.prompts_data.get("scenes", []))
        total = len(escenas)
        
        self.log(f"\n{'='*60}")
        self.log(f"🎨 GENERANDO {total} IMÁGENES")
        self.log(f"{'='*60}\n")
        
        for i, escena in enumerate(escenas):
            idx = escena.get("indice", escena.get("index", i + 1))
            prompt = escena.get("prompt_imagen", escena.get("image_prompt", ""))
            video_prompt = escena.get("prompt_video", escena.get("video_prompt", ""))
            
            if not prompt:
                continue
            
            nombre = f"escena_{idx:03d}"
            self.log(f"\n[{i+1}/{total}] Escena {idx}")
            
            img_path = self.generar_imagen(prompt, nombre, calidad)
            
            if img_path:
                self.generated_images.append({
                    "index": idx,
                    "image_path": img_path,
                    "video_prompt": video_prompt or "gentle cinematic movement"
                })
            
            if i < total - 1:
                time.sleep(delay)
        
        self.log(f"\n✅ {len(self.generated_images)}/{total} imágenes generadas")
        return self.generated_images
    
    # =========================================================================
    # IMAGE-TO-VIDEO
    # =========================================================================
    
    def subir_imagen_para_video(self, imagen_path):
        """Sube una imagen a VEO 3.1"""
        try:
            upload_area = self.driver.execute_script("""
                let buttons = document.querySelectorAll('button, [role="button"]');
                for (let b of buttons) {
                    let text = b.textContent.trim();
                    let aria = (b.getAttribute('aria-label') || '').toLowerCase();
                    if (text === '+' || text.includes('Add') || 
                        aria.includes('add') || aria.includes('upload')) {
                        return b;
                    }
                }
                return null;
            """)
            
            if upload_area:
                upload_area.click()
                time.sleep(1)
            
            file_input = self.driver.execute_script("""
                let inputs = document.querySelectorAll('input[type="file"]');
                for (let inp of inputs) {
                    return inp;
                }
                return null;
            """)
            
            if file_input:
                file_input.send_keys(str(Path(imagen_path).absolute()))
                time.sleep(2)
                self.log(f"  📤 Imagen subida: {Path(imagen_path).name}")
                return True
            
            return False
            
        except Exception as e:
            self.log(f"  ❌ Error subiendo: {e}")
            return False
    
    def esperar_video_generado(self, timeout=300):
        """Espera a que el video se genere"""
        self.log("  ⏳ Esperando video...")
        start = time.time()
        
        while time.time() - start < timeout:
            try:
                has_video = self.driver.execute_script("""
                    let videos = document.querySelectorAll('video');
                    for (let v of videos) {
                        if (v.offsetParent !== null && v.src) return true;
                    }
                    return false;
                """)
                
                if has_video:
                    time.sleep(3)
                    self.log("  ✅ Video generado!")
                    return True
                    
            except:
                pass
            
            time.sleep(3)
        
        return False
    
    def animar_imagen(self, imagen_path, prompt_animacion, nombre_video):
        """Pipeline: imagen → video animado"""
        self.log(f"🎬 Animando: {Path(imagen_path).name}")
        
        if not self.subir_imagen_para_video(imagen_path):
            return None
        
        time.sleep(1)
        
        if prompt_animacion:
            self.escribir_prompt_imagen(prompt_animacion)
        
        self.clic_generar_imagen()
        
        if not self.esperar_video_generado():
            return None
        
        video_path = self.videos_folder / f"{nombre_video}.mp4"
        self.log(f"  📁 Video: {video_path.name}")
        return str(video_path)
    
    def procesar_videos_desde_imagenes(self, imagenes=None, delay=10):
        """Genera videos animando imágenes"""
        imgs = imagenes or self.generated_images
        
        if not imgs:
            self.log("❌ No hay imágenes")
            return []
        
        total = len(imgs)
        videos = []
        
        for i, item in enumerate(imgs):
            if isinstance(item, dict):
                idx = item.get("index", i + 1)
                img_path = item.get("image_path")
                prompt = item.get("video_prompt", "gentle cinematic movement")
            else:
                idx = i + 1
                img_path = str(item)
                prompt = "gentle cinematic movement"
            
            nombre = f"video_{idx:03d}"
            self.log(f"\n[{i+1}/{total}] Animando escena {idx}")
            
            video_path = self.animar_imagen(img_path, prompt, nombre)
            if video_path:
                videos.append({
                    "index": idx,
                    "video_path": video_path,
                    "source_image": img_path
                })
            
            if i < total - 1:
                time.sleep(delay)
        
        self.log(f"\n✅ {len(videos)}/{total} videos generados")
        return videos
    
    def cerrar(self):
        """Cierra Chrome"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass


# ═══════════════════════════════════════════════════════════════════════════════
# INTERFAZ GRÁFICA MODERNA
# ═══════════════════════════════════════════════════════════════════════════════

class ImageAutomationGUI:
    """Interfaz gráfica moderna para Image & Video Automation."""
    
    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame or root
        
        self.automation = None
        self.running = False
        self.log_queue = queue.Queue()
        
        # Variables
        self.modo = tk.StringVar(value="imagenes")
        self.json_path = tk.StringVar(value="")
        self.carpeta_imagenes = tk.StringVar(value="")
        self.carpeta_salida = tk.StringVar(value=str(Path.home() / "STUDIA_Output"))
        self.calidad = tk.StringVar(value="1K")
        
        if not embedded:
            ctk.set_appearance_mode("dark")
            self.root.title("🖼️ Image & Video Automation - STUD.I.A")
            self.root.geometry("900x800")
            self.root.configure(fg_color=COLORS["bg_dark"])
        
        self.crear_interfaz()
        self.check_logs()
    
    def crear_interfaz(self):
        """Crea la interfaz visual moderna."""
        container = self.parent_frame if self.embedded else self.root
        
        main_frame = ctk.CTkScrollableFrame(
            container,
            fg_color=COLORS["bg_dark"],
            scrollbar_button_color=COLORS["bg_hover"],
            scrollbar_button_hover_color=COLORS["border_light"]
        )
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # ═══════════════════════════════════════════════════════════════
        # HEADER
        # ═══════════════════════════════════════════════════════════════
        header = ctk.CTkFrame(main_frame, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            header,
            text="🖼️  Image & Video Automation",
            font=FONTS["title"],
            text_color=COLORS["text"]
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            header,
            text="Genera imágenes con IA y anima en video automáticamente",
            font=FONTS["small"],
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(5, 0))
        
        # Verificar Selenium
        if not SELENIUM_AVAILABLE:
            warning_frame = ctk.CTkFrame(main_frame, fg_color="#3f1515", corner_radius=10)
            warning_frame.pack(fill="x", pady=(0, 15))
            ctk.CTkLabel(
                warning_frame,
                text="⚠️ Selenium no instalado. Ejecuta: pip install selenium",
                font=FONTS["body"],
                text_color=COLORS["red"]
            ).pack(padx=15, pady=10)
        
        # ═══════════════════════════════════════════════════════════════
        # CARD: MODO DE OPERACIÓN
        # ═══════════════════════════════════════════════════════════════
        card_modo = CTkCard(main_frame, title="MODO DE OPERACIÓN", icon="🎯")
        card_modo.pack(fill="x", pady=(0, 15))
        
        modo_content = ctk.CTkFrame(card_modo, fg_color="transparent")
        modo_content.pack(fill="x", padx=20, pady=(0, 15))
        
        modes = [
            {"name": "Solo Imágenes", "icon": "🎨", "value": "imagenes", "description": "Text → Image (Google Flow / Nano Banana Pro)"},
            {"name": "Solo Videos", "icon": "🎬", "value": "videos", "description": "Image → Video (VEO 3.1 Animation)"},
            {"name": "Pipeline Completo", "icon": "🚀", "value": "pipeline", "description": "Text → Image → Video (Todo automático)"},
        ]
        
        ModeSelector(modo_content, modes, self.modo).pack(fill="x")
        
        # ═══════════════════════════════════════════════════════════════
        # CARD: ARCHIVOS
        # ═══════════════════════════════════════════════════════════════
        card_archivos = CTkCard(main_frame, title="ARCHIVOS", icon="📁")
        card_archivos.pack(fill="x", pady=(0, 15))
        
        archivos_content = ctk.CTkFrame(card_archivos, fg_color="transparent")
        archivos_content.pack(fill="x", padx=20, pady=(0, 15))
        
        # JSON de prompts
        json_row = ctk.CTkFrame(archivos_content, fg_color="transparent")
        json_row.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(json_row, text="JSON de Prompts:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left")
        
        ctk.CTkEntry(
            json_row,
            textvariable=self.json_path,
            height=36,
            font=FONTS["small"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            corner_radius=8,
            placeholder_text="Selecciona archivo JSON..."
        ).pack(side="left", fill="x", expand=True, padx=10)
        
        ctk.CTkButton(
            json_row,
            text="📄 Buscar",
            font=FONTS["small"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=8,
            height=36,
            command=self.seleccionar_json
        ).pack(side="right")
        
        # Carpeta de imágenes (para modo videos)
        img_row = ctk.CTkFrame(archivos_content, fg_color="transparent")
        img_row.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(img_row, text="Carpeta Imágenes:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left")
        
        ctk.CTkEntry(
            img_row,
            textvariable=self.carpeta_imagenes,
            height=36,
            font=FONTS["small"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            corner_radius=8,
            placeholder_text="Solo para modo Videos..."
        ).pack(side="left", fill="x", expand=True, padx=10)
        
        ctk.CTkButton(
            img_row,
            text="📂 Buscar",
            font=FONTS["small"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=8,
            height=36,
            command=self.seleccionar_carpeta_imagenes
        ).pack(side="right")
        
        # Carpeta de salida
        output_row = ctk.CTkFrame(archivos_content, fg_color="transparent")
        output_row.pack(fill="x")
        
        ctk.CTkLabel(output_row, text="Carpeta Salida:", font=FONTS["body"], text_color=COLORS["text"]).pack(side="left")
        
        ctk.CTkEntry(
            output_row,
            textvariable=self.carpeta_salida,
            height=36,
            font=FONTS["small"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            corner_radius=8
        ).pack(side="left", fill="x", expand=True, padx=10)
        
        ctk.CTkButton(
            output_row,
            text="📂 Buscar",
            font=FONTS["small"],
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["bg_hover"],
            corner_radius=8,
            height=36,
            command=self.seleccionar_carpeta_salida
        ).pack(side="right")
        
        # ═══════════════════════════════════════════════════════════════
        # CARD: INSTRUCCIONES
        # ═══════════════════════════════════════════════════════════════
        card_pasos = CTkCard(main_frame, title="PASOS A SEGUIR", icon="📋")
        card_pasos.pack(fill="x", pady=(0, 15))
        
        pasos_content = ctk.CTkFrame(card_pasos, fg_color="transparent")
        pasos_content.pack(fill="x", padx=20, pady=(0, 15))
        
        StepIndicator(pasos_content, 1, "Configura archivos", "Selecciona JSON de prompts y carpeta de salida").pack(fill="x", pady=5)
        StepIndicator(pasos_content, 2, "Inicia Chrome", "Se abrirá Chrome automáticamente").pack(fill="x", pady=5)
        StepIndicator(pasos_content, 3, "Haz login en Google", "Inicia sesión cuando aparezca el popup").pack(fill="x", pady=5)
        StepIndicator(pasos_content, 4, "Automatización", "El sistema generará imágenes/videos automáticamente").pack(fill="x", pady=5)
        
        # ═══════════════════════════════════════════════════════════════
        # CARD: LOG
        # ═══════════════════════════════════════════════════════════════
        card_log = CTkCard(main_frame, title="REGISTRO DE ACTIVIDAD", icon="📜")
        card_log.pack(fill="x", pady=(0, 15))
        
        log_content = ctk.CTkFrame(card_log, fg_color="transparent")
        log_content.pack(fill="x", padx=20, pady=(0, 15))
        
        log_frame = ctk.CTkFrame(
            log_content,
            fg_color=COLORS["bg_input"],
            corner_radius=10,
            border_width=1,
            border_color=COLORS["border"]
        )
        log_frame.pack(fill="x")
        
        self.log_text = tk.Text(
            log_frame,
            height=10,
            bg=COLORS["bg_input"],
            fg=COLORS["text"],
            font=("Consolas", 10),
            borderwidth=0,
            highlightthickness=0,
            wrap="word"
        )
        self.log_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.log_text.insert("end", "✨ Listo para comenzar...\n")
        self.log_text.config(state="disabled")
        
        # ═══════════════════════════════════════════════════════════════
        # BOTONES
        # ═══════════════════════════════════════════════════════════════
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(5, 10))
        
        self.btn_iniciar = ctk.CTkButton(
            btn_frame,
            text="🚀  INICIAR AUTOMATIZACIÓN",
            font=("Segoe UI", 14, "bold"),
            fg_color=COLORS["green"],
            hover_color="#16a34a",
            corner_radius=12,
            height=50,
            command=self.iniciar_automatizacion
        )
        self.btn_iniciar.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.btn_detener = ctk.CTkButton(
            btn_frame,
            text="⏹️  Detener",
            font=FONTS["body"],
            fg_color=COLORS["red"],
            hover_color="#dc2626",
            corner_radius=12,
            height=50,
            width=120,
            state="disabled",
            command=self.detener_automatizacion
        )
        self.btn_detener.pack(side="right")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # MÉTODOS DE UI
    # ═══════════════════════════════════════════════════════════════════════════
    
    def seleccionar_json(self):
        path = filedialog.askopenfilename(
            title="Seleccionar JSON de prompts",
            filetypes=[("JSON", "*.json"), ("Todos", "*.*")]
        )
        if path:
            self.json_path.set(path)
    
    def seleccionar_carpeta_imagenes(self):
        path = filedialog.askdirectory(title="Seleccionar carpeta con imágenes")
        if path:
            self.carpeta_imagenes.set(path)
    
    def seleccionar_carpeta_salida(self):
        path = filedialog.askdirectory(title="Seleccionar carpeta de salida")
        if path:
            self.carpeta_salida.set(path)
    
    def add_log(self, msg):
        """Añade mensaje al log."""
        self.log_queue.put(msg)
    
    def check_logs(self):
        """Procesa cola de logs."""
        while not self.log_queue.empty():
            msg = self.log_queue.get()
            self.log_text.config(state="normal")
            self.log_text.insert("end", msg + "\n")
            self.log_text.see("end")
            self.log_text.config(state="disabled")
        
        self.root.after(100, self.check_logs)
    
    def iniciar_automatizacion(self):
        """Inicia el proceso de automatización."""
        modo = self.modo.get()
        
        # Validaciones
        if modo in ["imagenes", "pipeline"] and not self.json_path.get():
            messagebox.showwarning("Falta archivo", "Selecciona un archivo JSON de prompts.")
            return
        
        if modo == "videos" and not self.carpeta_imagenes.get():
            messagebox.showwarning("Falta carpeta", "Selecciona la carpeta con imágenes.")
            return
        
        self.running = True
        self.btn_iniciar.configure(state="disabled", text="⏳ Procesando...")
        self.btn_detener.configure(state="normal")
        
        # Iniciar en hilo separado
        thread = threading.Thread(target=self.ejecutar_automatizacion)
        thread.daemon = True
        thread.start()
    
    def ejecutar_automatizacion(self):
        """Ejecuta la automatización según el modo."""
        try:
            self.automation = ImageVideoAutomation(
                output_folder=self.carpeta_salida.get(),
                log_callback=self.add_log
            )
            
            modo = self.modo.get()
            
            if modo == "imagenes":
                self.automation.cargar_prompts(self.json_path.get())
                self.automation.iniciar_chrome()
                self.automation.navegar(GOOGLE_FLOW_URL)
                self.add_log("🔐 HAZ LOGIN EN CHROME")
                self.add_log("   Cuando estés listo, navega al tab 'Images'")
                messagebox.showinfo("Login", "Haz login en Chrome y navega al tab 'Images'.\nLuego pulsa OK.")
                self.automation.procesar_imagenes()
                
            elif modo == "videos":
                carpeta = Path(self.carpeta_imagenes.get())
                imagenes = sorted(carpeta.glob("*.png")) + sorted(carpeta.glob("*.jpg"))
                
                if not imagenes:
                    self.add_log(f"❌ No hay imágenes en {carpeta}")
                    return
                
                self.automation.generated_images = [
                    {"index": i+1, "image_path": str(img), "video_prompt": "gentle cinematic movement"}
                    for i, img in enumerate(imagenes)
                ]
                
                self.automation.iniciar_chrome(download_folder=self.automation.videos_folder)
                self.automation.navegar(GOOGLE_FLOW_URL)
                self.add_log("🔐 HAZ LOGIN EN CHROME")
                messagebox.showinfo("Login", "Haz login en Chrome y navega al tab 'Videos'.\nLuego pulsa OK.")
                self.automation.procesar_videos_desde_imagenes()
                
            elif modo == "pipeline":
                self.automation.cargar_prompts(self.json_path.get())
                self.automation.iniciar_chrome()
                self.automation.navegar(GOOGLE_FLOW_URL)
                self.add_log("🔐 HAZ LOGIN EN CHROME - Tab 'Images'")
                messagebox.showinfo("Login", "Haz login en Chrome y navega al tab 'Images'.\nLuego pulsa OK.")
                self.automation.procesar_imagenes()
                
                if self.automation.generated_images:
                    self.add_log("\n📹 FASE 2: IMAGE-TO-VIDEO")
                    messagebox.showinfo("Fase 2", "Ahora cambia al tab 'Videos'.\nLuego pulsa OK.")
                    self.automation.procesar_videos_desde_imagenes()
            
            self.add_log("\n✅ PROCESO COMPLETADO")
            messagebox.showinfo("Completado", f"✅ Proceso finalizado!\n\nArchivos en:\n{self.carpeta_salida.get()}")
            
        except Exception as e:
            self.add_log(f"\n❌ ERROR: {e}")
            messagebox.showerror("Error", str(e))
        finally:
            self.running = False
            self.root.after(0, lambda: self.btn_iniciar.configure(state="normal", text="🚀  INICIAR AUTOMATIZACIÓN"))
            self.root.after(0, lambda: self.btn_detener.configure(state="disabled"))
    
    def detener_automatizacion(self):
        """Detiene la automatización."""
        self.running = False
        if self.automation:
            self.automation.cerrar()
        self.add_log("⏹️ Detenido por el usuario")
        self.btn_iniciar.configure(state="normal", text="🚀  INICIAR AUTOMATIZACIÓN")
        self.btn_detener.configure(state="disabled")


# ═══════════════════════════════════════════════════════════════════════════════
# STANDALONE
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title("🖼️ Image & Video Automation - STUD.I.A")
    root.geometry("900x800")
    root.configure(fg_color=COLORS["bg_dark"])
    ImageAutomationGUI(root, embedded=False)
    root.mainloop()


if __name__ == "__main__":
    main()
