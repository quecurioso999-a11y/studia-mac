#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Launcher con Auto-instalación
Verifica e instala dependencias automáticamente antes de iniciar.
"""

import os
import sys
import subprocess
import threading
import platform
import tempfile
import time
import atexit
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime

# ═══════════════════════════════════════════════════════════════════════════════
# FUENTES MULTIPLATAFORMA
# ═══════════════════════════════════════════════════════════════════════════════
if platform.system() == "Darwin":  # macOS
    FONT_FAMILY = "SF Pro Display"
elif platform.system() == "Windows":
    FONT_FAMILY = "Segoe UI"
else:  # Linux
    FONT_FAMILY = "Ubuntu"

# ═══════════════════════════════════════════════════════════════════════════════
# SUPRIMIR WARNINGS MOLESTOS
# ═══════════════════════════════════════════════════════════════════════════════
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
import warnings
warnings.filterwarnings('ignore', category=UserWarning)
warnings.filterwarnings('ignore', category=FutureWarning)

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURAR UTF-8 PARA WINDOWS (evita errores con emojis en consola)
# ═══════════════════════════════════════════════════════════════════════════════
if platform.system() == "Windows":
    try:
        # Forzar UTF-8 en stdout/stderr para Windows
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        if hasattr(sys.stderr, 'reconfigure'):
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass  # Si falla, continuar con encoding por defecto

# ═══════════════════════════════════════════════════════════════════════════════
# SISTEMA DE LOGGING CON ROTACIÓN
# ═══════════════════════════════════════════════════════════════════════════════

LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "studia.log")

# Configurar logging con rotación (max 5MB, 3 archivos de backup)
logger = logging.getLogger("STUDIA")
logger.setLevel(logging.DEBUG)

# Handler con rotación
file_handler = RotatingFileHandler(
    LOG_FILE, maxBytes=5*1024*1024, backupCount=3, encoding='utf-8'
)
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(levelname)s - %(message)s'
))
logger.addHandler(file_handler)

# También mostrar en consola (solo errores)
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.ERROR)
console_handler.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
logger.addHandler(console_handler)

# ═══════════════════════════════════════════════════════════════════════════════
# SINGLE-INSTANCE LOCK (Evita múltiples ventanas en macOS)
# ═══════════════════════════════════════════════════════════════════════════════

_LOCK_FILE = os.path.join(tempfile.gettempdir(), "studia_ultimate.lock")
_lock_fd = None
_lock_mutex = threading.Lock()  # Thread-safe lock


def obtener_lock():
    """
    Intenta obtener el lock exclusivo. Retorna True si es la primera instancia.
    Esto previene que se abran múltiples ventanas al hacer doble clic rápido.
    Thread-safe con mutex.
    """
    global _lock_fd

    with _lock_mutex:
        if platform.system() == "Darwin":  # macOS
            try:
                import fcntl
                _lock_fd = open(_LOCK_FILE, 'w')
                fcntl.flock(_lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                _lock_fd.write(str(os.getpid()))
                _lock_fd.flush()
                logger.info(f"Lock obtenido exitosamente (PID: {os.getpid()})")
                return True
            except (IOError, OSError, ImportError) as e:
                logger.warning(f"No se pudo obtener lock en macOS: {e}")
                if _lock_fd:
                    try:
                        _lock_fd.close()
                    except:
                        pass
                    _lock_fd = None
                return False
        else:
            # Windows/Linux: verificar por PID
            try:
                if os.path.exists(_LOCK_FILE):
                    with open(_LOCK_FILE, 'r') as f:
                        content = f.read().strip()
                        if content:
                            old_pid = int(content)
                            # Verificar si el proceso sigue vivo
                            if platform.system() == "Windows":
                                try:
                                    import ctypes
                                    kernel32 = ctypes.windll.kernel32
                                    handle = kernel32.OpenProcess(0x1000, False, old_pid)
                                    if handle:
                                        kernel32.CloseHandle(handle)
                                        logger.info(f"Otra instancia detectada (PID: {old_pid})")
                                        return False  # Proceso sigue vivo
                                except Exception as e:
                                    logger.debug(f"Error verificando proceso Windows: {e}")
                            else:
                                # Linux: verificar con /proc
                                if os.path.exists(f"/proc/{old_pid}"):
                                    logger.info(f"Otra instancia detectada (PID: {old_pid})")
                                    return False
            except (ValueError, OSError, AttributeError) as e:
                logger.debug(f"Error leyendo lock file: {e}")

            # Escribir nuestro PID
            try:
                with open(_LOCK_FILE, 'w') as f:
                    f.write(str(os.getpid()))
                logger.info(f"Lock obtenido exitosamente (PID: {os.getpid()})")
                return True
            except Exception as e:
                logger.error(f"Error escribiendo lock file: {e}")
                return True  # Si falla, permitir ejecución


def liberar_lock():
    """Libera el lock al cerrar la aplicación."""
    global _lock_fd

    with _lock_mutex:
        try:
            if platform.system() == "Darwin" and _lock_fd:
                import fcntl
                fcntl.flock(_lock_fd, fcntl.LOCK_UN)
                _lock_fd.close()
                _lock_fd = None
                logger.info("Lock liberado (macOS)")
        except Exception as e:
            logger.debug(f"Error liberando lock macOS: {e}")

        try:
            if os.path.exists(_LOCK_FILE):
                os.remove(_LOCK_FILE)
                logger.info("Lock file eliminado")
        except Exception as e:
            logger.debug(f"Error eliminando lock file: {e}")

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE RUTAS
# ═══════════════════════════════════════════════════════════════════════════════

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
    BUNDLE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    BUNDLE_DIR = BASE_DIR

sys.path.insert(0, BASE_DIR)
sys.path.insert(0, BUNDLE_DIR)

os.environ['STUDIA_BASE_DIR'] = BASE_DIR
os.environ['STUDIA_BUNDLE_DIR'] = BUNDLE_DIR

# ═══════════════════════════════════════════════════════════════════════════════
# DEPENDENCIAS REQUERIDAS
# ═══════════════════════════════════════════════════════════════════════════════

DEPENDENCIAS = [
    ("customtkinter", "customtkinter"),  # (nombre_import, nombre_pip)
    ("PIL", "pillow"),
    ("requests", "requests"),
    ("anthropic", "anthropic"),
    ("edge_tts", "edge-tts"),
    ("pyperclip", "pyperclip"),
]

# Dependencias opcionales (no bloquean si fallan)
DEPENDENCIAS_OPCIONALES = [
    ("selenium", "selenium"),
    ("webdriver_manager", "webdriver-manager"),
    ("undetected_chromedriver", "undetected-chromedriver"),
    # PyTorch y CUDA (para modelos locales)
    ("torch", "torch"),
    ("onnxruntime", "onnxruntime"),
    # Qwen3-TTS (local TTS con GPU)
    ("qwen_tts", "qwen-tts"),
    ("soundfile", "soundfile"),
    # Otras utilidades
    ("torchaudio", "torchaudio"),
]


# ═══════════════════════════════════════════════════════════════════════════════
# VENTANA DE CARGA
# ═══════════════════════════════════════════════════════════════════════════════

class VentanaCarga:
    """Ventana de carga mientras se instalan dependencias."""
    
    def __init__(self):
        import tkinter as tk
        
        self.root = tk.Tk()
        self.root.title("STUD.I.A ULTIMATE")
        self.root.geometry("450x280")
        self.root.resizable(False, False)
        self.root.configure(bg="#0d0d12")
        
        # Centrar ventana
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - 450) // 2
        y = (self.root.winfo_screenheight() - 280) // 2
        self.root.geometry(f"450x280+{x}+{y}")
        
        # Quitar bordes de ventana (opcional)
        try:
            self.root.overrideredirect(False)
        except:
            pass
        
        # Logo
        tk.Label(
            self.root, 
            text="STUD.I.A", 
            font=(FONT_FAMILY, 32, "bold"),
            fg="#6366f1",
            bg="#0d0d12"
        ).pack(pady=(40, 0))
        
        tk.Label(
            self.root, 
            text="ULTIMATE", 
            font=(FONT_FAMILY, 12, "bold"),
            fg="#64748b",
            bg="#0d0d12"
        ).pack()
        
        # Estado
        self.lbl_estado = tk.Label(
            self.root, 
            text="Iniciando...", 
            font=(FONT_FAMILY, 11),
            fg="#94a3b8",
            bg="#0d0d12"
        )
        self.lbl_estado.pack(pady=(30, 10))
        
        # Barra de progreso simple
        self.progress_frame = tk.Frame(self.root, bg="#1a1a24", height=6, width=300)
        self.progress_frame.pack(pady=10)
        self.progress_frame.pack_propagate(False)
        
        self.progress_bar = tk.Frame(self.progress_frame, bg="#6366f1", height=6, width=0)
        self.progress_bar.place(x=0, y=0)
        
        # Versión
        tk.Label(
            self.root, 
            text="v2.0.0", 
            font=(FONT_FAMILY, 9),
            fg="#475569",
            bg="#0d0d12"
        ).pack(side="bottom", pady=15)
        
        self.root.update()
    
    def actualizar_estado(self, texto, progreso=None):
        """Actualiza el texto de estado y la barra de progreso."""
        self.lbl_estado.config(text=texto)
        if progreso is not None:
            ancho = int(300 * progreso)
            self.progress_bar.config(width=ancho)
        self.root.update()
    
    def cerrar(self):
        """Cierra la ventana de carga."""
        try:
            self.root.destroy()
        except:
            pass


# ═══════════════════════════════════════════════════════════════════════════════
# VERIFICACIÓN E INSTALACIÓN DE DEPENDENCIAS
# ═══════════════════════════════════════════════════════════════════════════════

def verificar_dependencia(nombre_import):
    """Verifica si una dependencia está instalada."""
    try:
        __import__(nombre_import)
        return True
    except ImportError:
        return False


def instalar_dependencia(nombre_pip):
    """Instala una dependencia con pip. Maneja casos especiales."""
    try:
        py_version = sys.version_info

        # Caso especial: onnxruntime en Python 3.14+
        if nombre_pip == "onnxruntime" and py_version.major == 3 and py_version.minor >= 14:
            logger.info("Instalando onnxruntime nightly para Python 3.14+...")
            # Primero las dependencias
            subprocess.run([sys.executable, "-m", "pip", "install", "-q",
                "flatbuffers", "numpy", "packaging", "protobuf", "sympy", "coloredlogs"],
                capture_output=True, timeout=300)
            # Luego onnxruntime nightly
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", "--pre",
                "--index-url", "https://aiinfra.pkgs.visualstudio.com/PublicPackages/_packaging/ORT-Nightly/pypi/simple/",
                "onnxruntime", "--no-deps", "--quiet"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            logger.info("onnxruntime nightly instalado")
            return True

        # Caso especial: torch con CUDA
        if nombre_pip == "torch":
            logger.info("Instalando PyTorch con CUDA...")
            cuda_index = "cu128" if py_version.minor >= 14 else "cu121"
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", "torch", "torchvision", "torchaudio",
                "--index-url", f"https://download.pytorch.org/whl/{cuda_index}", "--quiet"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
            logger.info("PyTorch instalado")
            return True

        # Instalacion normal
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", nombre_pip, "--quiet", "--disable-pip-version-check"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        logger.info(f"Dependencia instalada: {nombre_pip}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Error instalando {nombre_pip}: código de salida {e.returncode}")
        return False
    except Exception as e:
        logger.error(f"Error inesperado instalando {nombre_pip}: {e}")
        return False


def verificar_e_instalar_dependencias(ventana=None):
    """Verifica e instala todas las dependencias necesarias."""
    
    dependencias_faltantes = []
    
    # Verificar cuáles faltan
    for nombre_import, nombre_pip in DEPENDENCIAS:
        if not verificar_dependencia(nombre_import):
            dependencias_faltantes.append((nombre_import, nombre_pip))
    
    # Si no falta ninguna, continuar
    if not dependencias_faltantes:
        if ventana:
            ventana.actualizar_estado("✓ Dependencias verificadas", 0.3)
        return True
    
    # Instalar las que faltan
    total = len(dependencias_faltantes)
    for i, (nombre_import, nombre_pip) in enumerate(dependencias_faltantes):
        if ventana:
            progreso = 0.1 + (0.5 * (i / total))
            ventana.actualizar_estado(f"Instalando {nombre_pip}...", progreso)
        
        exito = instalar_dependencia(nombre_pip)
        
        if not exito:
            # Intentar una vez más
            instalar_dependencia(nombre_pip)
    
    # Instalar dependencias opcionales (sin bloquear si fallan)
    for nombre_import, nombre_pip in DEPENDENCIAS_OPCIONALES:
        if not verificar_dependencia(nombre_import):
            if ventana:
                ventana.actualizar_estado(f"Instalando {nombre_pip} (opcional)...", 0.65)
            instalar_dependencia(nombre_pip)
    
    if ventana:
        ventana.actualizar_estado("✓ Instalación completada", 0.7)
    
    return True


# ═══════════════════════════════════════════════════════════════════════════════
# INICIAR PROGRAMA PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

def iniciar_programa_moderno():
    """Inicia el programa con la interfaz moderna."""
    try:
        # Intentar importar el launcher moderno
        import customtkinter as ctk
        from launcher_modern import STUDIAModern

        app = STUDIAModern()
        app.mainloop()

    except ImportError as e:
        # Si falta customtkinter u otra dependencia, mostrar error claro
        import tkinter as tk
        from tkinter import messagebox

        logger.error(f"Error de importación al iniciar: {e}")

        root = tk.Tk()
        root.withdraw()

        error_msg = (
            f"Error al iniciar STUD.I.A:\n\n"
            f"{e}\n\n"
            f"Solución:\n"
            f"1. Abre una terminal/CMD\n"
            f"2. Ejecuta: pip install customtkinter requests pillow anthropic edge-tts pyperclip\n"
            f"3. Vuelve a iniciar STUD.I.A"
        )
        messagebox.showerror("Dependencias faltantes", error_msg)
        root.destroy()
        sys.exit(1)


def iniciar_programa(license_key=None):
    """Inicia el programa después de verificar licencia."""
    iniciar_programa_moderno()


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Punto de entrada principal."""

    # ═══════════════════════════════════════════════════════════════════════════
    # VERIFICAR SINGLE-INSTANCE (Evita ventanas infinitas en macOS)
    # ═══════════════════════════════════════════════════════════════════════════
    if not obtener_lock():
        # Ya hay una instancia corriendo
        try:
            import tkinter as tk
            from tkinter import messagebox
            root = tk.Tk()
            root.withdraw()
            messagebox.showinfo(
                "STUD.I.A",
                "STUD.I.A ya está ejecutándose.\n\n"
                "Busca la ventana existente en tu barra de tareas."
            )
            root.destroy()
        except:
            pass
        sys.exit(0)

    # Registrar cleanup al salir
    atexit.register(liberar_lock)

    ventana = None

    try:
        # Mostrar ventana de carga
        ventana = VentanaCarga()
        ventana.actualizar_estado("Verificando dependencias...", 0.1)

        # Verificar e instalar dependencias
        verificar_e_instalar_dependencias(ventana)

        # Verificar licencia
        ventana.actualizar_estado("Verificando licencia...", 0.8)

        try:
            from license import verificar_licencia

            ventana.actualizar_estado("Iniciando STUD.I.A...", 0.95)

            # CRÍTICO para macOS: Cerrar ventana Tk COMPLETAMENTE antes de crear CTk
            ventana.cerrar()
            ventana = None  # Evitar doble cierre

            # Pequeña pausa para que macOS procese el cierre de la ventana Tk
            if platform.system() == "Darwin":
                time.sleep(0.15)

            # Verificar licencia y luego iniciar
            verificar_licencia(iniciar_programa)

        except ImportError:
            # Si no hay sistema de licencias, iniciar directamente
            ventana.actualizar_estado("Iniciando STUD.I.A...", 0.95)

            # CRÍTICO para macOS: Cerrar ventana Tk COMPLETAMENTE antes de crear CTk
            ventana.cerrar()
            ventana = None

            if platform.system() == "Darwin":
                time.sleep(0.15)

            iniciar_programa()

    except Exception as e:
        if ventana:
            ventana.cerrar()

        # Mostrar error
        import traceback
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()

        error_msg = f"Error al iniciar STUD.I.A:\n\n{str(e)}\n\n{traceback.format_exc()}"
        messagebox.showerror("Error", error_msg)

        # Guardar log
        try:
            with open(os.path.join(BASE_DIR, "error_log.txt"), "w", encoding="utf-8") as f:
                f.write(error_msg)
        except:
            pass

        liberar_lock()
        sys.exit(1)


if __name__ == "__main__":
    main()
