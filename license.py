#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Sistema de Licencias
Verificación de licencias via Google Sheets
"""

import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
import uuid
import json
import os
import requests
from pathlib import Path
import threading
import platform

# Fuente multiplataforma
if platform.system() == "Darwin":  # macOS
    FONT_FAMILY = "SF Pro Display"
elif platform.system() == "Windows":
    FONT_FAMILY = "Segoe UI"
else:  # Linux
    FONT_FAMILY = "Ubuntu"

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN - CAMBIAR ESTA URL POR LA TUYA
# ═══════════════════════════════════════════════════════════════════════════════

# Esta URL la obtienes al publicar el Google Apps Script como Web App
LICENSE_SERVER_URL = "https://script.google.com/macros/s/AKfycbxY-HIudbyYhlZ243qVnu2V9Tfosl7-wBYi9OTjJ4jhz3y35CXqdSbnmcCqkawDikFU/exec"

# Archivo local para guardar la licencia activada
LICENSE_FILE = Path.home() / ".studia_license"

# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES DE LICENCIA
# ═══════════════════════════════════════════════════════════════════════════════

def get_device_id():
    """Genera un ID único para este dispositivo."""
    # Combinar varios identificadores del sistema
    machine_id = str(uuid.getnode())  # MAC address
    username = os.getenv("USERNAME", os.getenv("USER", "unknown"))
    
    # Crear hash único
    combined = f"{machine_id}-{username}"
    device_hash = hashlib.sha256(combined.encode()).hexdigest()[:16]
    
    return device_hash.upper()


def get_saved_license():
    """Obtiene la licencia guardada localmente."""
    try:
        if LICENSE_FILE.exists():
            with open(LICENSE_FILE, 'r') as f:
                data = json.load(f)
                return data.get("license_key")
    except:
        pass
    return None


def save_license(license_key):
    """Guarda la licencia localmente."""
    try:
        data = {
            "license_key": license_key,
            "device_id": get_device_id()
        }
        with open(LICENSE_FILE, 'w') as f:
            json.dump(data, f)
        return True
    except Exception as e:
        print(f"Error guardando licencia: {e}")
        return False


def delete_saved_license():
    """Elimina la licencia guardada."""
    try:
        if LICENSE_FILE.exists():
            LICENSE_FILE.unlink()
    except:
        pass


def verify_license_online(license_key):
    """Verifica la licencia con el servidor."""
    try:
        if LICENSE_SERVER_URL == "PEGAR_TU_URL_AQUI":
            return {"success": False, "error": "Servidor no configurado", "code": "NO_SERVER"}
        
        device_id = get_device_id()
        
        params = {
            "action": "verify",
            "key": license_key,
            "device": device_id
        }
        
        response = requests.get(LICENSE_SERVER_URL, params=params, timeout=10)
        return response.json()
        
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "Sin conexión a internet", "code": "NO_CONNECTION"}
    except requests.exceptions.Timeout:
        return {"success": False, "error": "Tiempo de espera agotado", "code": "TIMEOUT"}
    except Exception as e:
        return {"success": False, "error": str(e), "code": "ERROR"}


def activate_license_online(license_key):
    """Activa la licencia en el servidor."""
    try:
        if LICENSE_SERVER_URL == "PEGAR_TU_URL_AQUI":
            return {"success": False, "error": "Servidor no configurado", "code": "NO_SERVER"}
        
        device_id = get_device_id()
        
        params = {
            "action": "activate",
            "key": license_key,
            "device": device_id
        }
        
        response = requests.get(LICENSE_SERVER_URL, params=params, timeout=10)
        return response.json()
        
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "Sin conexión a internet", "code": "NO_CONNECTION"}
    except Exception as e:
        return {"success": False, "error": str(e), "code": "ERROR"}


# ═══════════════════════════════════════════════════════════════════════════════
# VENTANA DE ACTIVACIÓN
# ═══════════════════════════════════════════════════════════════════════════════

class LicenseWindow:
    """Ventana de activación de licencia."""
    
    def __init__(self, on_success_callback):
        self.on_success = on_success_callback
        self.root = tk.Tk()
        self.root.title("STUD.I.A ULTIMATE - Activación")
        self.root.geometry("500x350")
        self.root.resizable(False, False)
        self.root.configure(bg="#0a0a0f")
        
        # Centrar ventana
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - 500) // 2
        y = (self.root.winfo_screenheight() - 350) // 2
        self.root.geometry(f"500x350+{x}+{y}")
        
        self.crear_interfaz()
        
        # Verificar si ya hay licencia guardada
        self.verificar_licencia_guardada()
    
    def crear_interfaz(self):
        # Frame principal
        main = tk.Frame(self.root, bg="#0a0a0f")
        main.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Logo/Título
        tk.Label(main, text="🚀 STUD.I.A ULTIMATE", 
                bg="#0a0a0f", fg="#00d4ff",
                font=(FONT_FAMILY, 20, "bold")).pack(pady=(0, 5))
        
        tk.Label(main, text="Suite Total Unificada de Inteligencia Artificial", 
                bg="#0a0a0f", fg="#888888",
                font=(FONT_FAMILY, 9)).pack(pady=(0, 30))
        
        # Frame de licencia
        license_frame = tk.Frame(main, bg="#1a1a2e", padx=20, pady=20)
        license_frame.pack(fill=tk.X)
        
        tk.Label(license_frame, text="Introduce tu License Key:", 
                bg="#1a1a2e", fg="#ffffff",
                font=(FONT_FAMILY, 11)).pack(anchor="w", pady=(0, 10))
        
        # Entry de licencia
        self.license_var = tk.StringVar()
        self.license_entry = tk.Entry(license_frame, 
                                       textvariable=self.license_var,
                                       font=("Consolas", 14),
                                       bg="#16213e", fg="#ffffff",
                                       insertbackground="#00d4ff",
                                       justify="center",
                                       width=30)
        self.license_entry.pack(fill=tk.X, pady=(0, 15))
        self.license_entry.bind("<Return>", lambda e: self.activar())
        
        # Botón activar
        self.btn_activar = tk.Button(license_frame, text="🔓 ACTIVAR LICENCIA",
                                      command=self.activar,
                                      bg="#00d4ff", fg="#0a0a0f",
                                      font=(FONT_FAMILY, 11, "bold"),
                                      bd=0, padx=20, pady=10,
                                      cursor="hand2")
        self.btn_activar.pack(fill=tk.X)
        
        # Status
        self.status_var = tk.StringVar(value="")
        self.status_label = tk.Label(main, textvariable=self.status_var,
                                      bg="#0a0a0f", fg="#888888",
                                      font=(FONT_FAMILY, 9))
        self.status_label.pack(pady=15)
        
        # Link de compra
        tk.Label(main, text="¿No tienes licencia?", 
                bg="#0a0a0f", fg="#666666",
                font=(FONT_FAMILY, 9)).pack()
        
        link = tk.Label(main, text="Únete a nuestra comunidad en Skool", 
                       bg="#0a0a0f", fg="#a855f7",
                       font=(FONT_FAMILY, 9, "underline"),
                       cursor="hand2")
        link.pack()
        link.bind("<Button-1>", lambda e: self.abrir_skool())
        
        # Device ID (para debug)
        tk.Label(main, text=f"Device ID: {get_device_id()}", 
                bg="#0a0a0f", fg="#333333",
                font=("Consolas", 7)).pack(side=tk.BOTTOM)
    
    def verificar_licencia_guardada(self):
        """Verifica si hay una licencia guardada válida."""
        saved_key = get_saved_license()
        if saved_key:
            self.license_var.set(saved_key)
            self.status_var.set("⏳ Verificando licencia guardada...")
            self.root.update()
            
            # Verificar en segundo plano
            def verificar():
                result = verify_license_online(saved_key)
                self.root.after(0, lambda: self.procesar_verificacion(result, saved_key))
            
            thread = threading.Thread(target=verificar)
            thread.daemon = True
            thread.start()
    
    def procesar_verificacion(self, result, license_key):
        """Procesa el resultado de la verificación."""
        if result.get("success"):
            self.status_var.set("✅ Licencia válida")
            self.root.after(500, lambda: self.exito(license_key))
        else:
            error = result.get("error", "Error desconocido")
            code = result.get("code", "")
            
            if code == "NO_CONNECTION":
                # Sin internet, permitir acceso temporal si ya estaba activada
                if get_saved_license():
                    self.status_var.set("⚠️ Sin conexión - Modo offline temporal")
                    self.root.after(1500, lambda: self.exito(license_key))
                else:
                    self.status_var.set(f"❌ {error}")
            else:
                self.status_var.set(f"❌ {error}")
                self.status_label.config(fg="#ef4444")
                delete_saved_license()
    
    def activar(self):
        """Intenta activar la licencia."""
        license_key = self.license_var.get().strip().upper()
        
        if not license_key:
            self.status_var.set("❌ Introduce una licencia")
            self.status_label.config(fg="#ef4444")
            return
        
        # Formatear key si no tiene guiones
        if "-" not in license_key and len(license_key) >= 16:
            # Añadir formato STUDIA-XXXX-XXXX-XXXX-XXXX
            license_key = f"STUDIA-{license_key[:4]}-{license_key[4:8]}-{license_key[8:12]}-{license_key[12:16]}"
            self.license_var.set(license_key)
        
        self.btn_activar.config(state=tk.DISABLED, text="⏳ Verificando...")
        self.status_var.set("⏳ Conectando con servidor...")
        self.status_label.config(fg="#888888")
        self.root.update()
        
        def activar_thread():
            # Primero intentar activar
            result = activate_license_online(license_key)
            
            if not result.get("success"):
                # Si ya estaba activada en este dispositivo, verificar
                if result.get("code") == "ALREADY_ACTIVATED":
                    result = verify_license_online(license_key)
            
            self.root.after(0, lambda: self.procesar_activacion(result, license_key))
        
        thread = threading.Thread(target=activar_thread)
        thread.daemon = True
        thread.start()
    
    def procesar_activacion(self, result, license_key):
        """Procesa el resultado de la activación."""
        # Verificar que los widgets todavía existen
        try:
            if not self.root.winfo_exists():
                return
            if hasattr(self, 'btn_activar') and self.btn_activar.winfo_exists():
                self.btn_activar.config(state=tk.NORMAL, text="🔓 ACTIVAR LICENCIA")
        except tk.TclError:
            return  # Widget destruido, salir silenciosamente
        
        if result.get("success"):
            save_license(license_key)
            self.status_var.set("✅ ¡Licencia activada correctamente!")
            try:
                self.status_label.config(fg="#22c55e")
            except tk.TclError:
                pass
            self.root.after(1000, lambda: self.exito(license_key))
        else:
            error = result.get("error", "Error desconocido")
            self.status_var.set(f"❌ {error}")
            try:
                self.status_label.config(fg="#ef4444")
            except tk.TclError:
                pass
    
    def exito(self, license_key):
        """Licencia válida, continuar al programa."""
        self.root.destroy()
        if self.on_success:
            self.on_success(license_key)
    
    def abrir_skool(self):
        """Abre el link de Skool."""
        import webbrowser
        webbrowser.open("https://www.skool.com")  # Cambiar por tu URL de Skool
    
    def run(self):
        """Ejecuta la ventana."""
        self.root.mainloop()


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIÓN PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

def verificar_licencia(callback_exito):
    """
    Verifica la licencia antes de iniciar el programa.
    
    Args:
        callback_exito: Función a ejecutar si la licencia es válida
    """
    window = LicenseWindow(callback_exito)
    window.run()


# Para testing
if __name__ == "__main__":
    def on_success(key):
        print(f"Licencia válida: {key}")
        print("Iniciando programa...")
    
    verificar_licencia(on_success)
