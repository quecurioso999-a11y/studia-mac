#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Módulo de Creación de Imágenes con IA Local
Generación de imágenes usando FLUX (Black Forest Labs)
100% automático - el usuario solo abre y usa
"""

import os
import sys
import gc
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN
# ═══════════════════════════════════════════════════════════════════════════════

MODELS_DIR = Path.home() / "studia_ai_models" / "flux"
OUTPUT_DIR = Path.home() / "studia_ai_models" / "outputs" / "images"

# ═══════════════════════════════════════════════════════════════════════════════
# AUTO-INSTALADOR DE DEPENDENCIAS (TRANSPARENTE PARA EL USUARIO)
# ═══════════════════════════════════════════════════════════════════════════════

def verificar_pytorch_cuda():
    """Verifica si PyTorch con CUDA está disponible."""
    try:
        import torch
        return torch.cuda.is_available(), None
    except ImportError:
        return False, "pytorch_no_instalado"

def verificar_e_instalar_dependencias(callback=None):
    """Verifica e instala automáticamente las dependencias necesarias."""
    
    def log(msg):
        if callback:
            callback(msg)
    
    # Verificar PyTorch con CUDA (NO lo instalamos automáticamente, es muy pesado)
    cuda_ok, error = verificar_pytorch_cuda()
    
    if error == "pytorch_no_instalado":
        log("❌ PyTorch no está instalado")
        return False, "pytorch"
    
    if not cuda_ok:
        log("❌ CUDA no disponible")
        return False, "cuda"
    
    # Otras dependencias más ligeras - estas SÍ las instalamos
    deps = [
        ("diffusers", "diffusers"),
        ("transformers", "transformers"), 
        ("accelerate", "accelerate"),
        ("safetensors", "safetensors"),
        ("huggingface_hub", "huggingface-hub"),
        ("PIL", "pillow"),
    ]
    
    for module, package in deps:
        try:
            __import__(module)
        except ImportError:
            log(f"Instalando {package}...")
            try:
                import subprocess
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", "-q", package],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120
                )
            except Exception as e:
                log(f"❌ Error instalando {package}")
                return False, "deps"
    
    return True, None


def obtener_info_gpu():
    """Obtiene información de la GPU."""
    try:
        import torch
        if torch.cuda.is_available():
            props = torch.cuda.get_device_properties(0)
            return {
                "nombre": props.name,
                "vram_gb": props.total_memory / (1024**3),
                "disponible": True
            }
    except:
        pass
    return {"nombre": "No detectada", "vram_gb": 0, "disponible": False}


def limpiar_memoria_gpu():
    """Limpia la memoria de la GPU."""
    gc.collect()
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except:
        pass


# ═══════════════════════════════════════════════════════════════════════════════
# TEMA VISUAL (independiente)
# ═══════════════════════════════════════════════════════════════════════════════

THEME = {
    "bg_dark": "#0a0a0f", "bg_medium": "#12121a", "bg_light": "#1a1a2e",
    "bg_input": "#16213e", "accent_cyan": "#00d4ff", "accent_purple": "#a855f7",
    "accent_green": "#22c55e", "accent_red": "#ef4444", "accent_orange": "#f97316",
    "text_primary": "#f8fafc", "text_secondary": "#94a3b8", "text_muted": "#64748b",
}
FONTS = {
    "title": ("Segoe UI", 24, "bold"), "subtitle": ("Segoe UI", 16, "bold"),
    "heading": ("Segoe UI", 12, "bold"), "body": ("Segoe UI", 10),
    "small": ("Segoe UI", 9), "mono": ("Consolas", 10),
}

# ═══════════════════════════════════════════════════════════════════════════════
# MODELOS DISPONIBLES
# ═══════════════════════════════════════════════════════════════════════════════

FLUX_MODELS = {
    "FLUX.1-schnell (Rápido)": {
        "repo": "black-forest-labs/FLUX.1-schnell",
        "min_vram": 8, "steps": 4, "guidance": 0.0,
        "license": "Apache 2.0 ✓ Comercial",
        "description": "Generación ultra-rápida en 4 pasos.",
    },
    "FLUX.1-dev NF4 (Calidad)": {
        "repo": "lllyasviel/flux1-dev-bnb-nf4",
        "min_vram": 12, "steps": 20, "guidance": 3.5,
        "license": "No comercial",
        "description": "Máxima calidad con cuantización.",
    },
}

RESOLUTIONS = ["512x512", "768x768", "1024x1024", "1024x768", "768x1024", "1280x720", "720x1280"]


# ═══════════════════════════════════════════════════════════════════════════════
# GENERADOR DE IMÁGENES
# ═══════════════════════════════════════════════════════════════════════════════

class FluxImageGenerator:
    def __init__(self, on_progress: Optional[Callable] = None):
        self.pipe = None
        self.current_model = None
        self.on_progress = on_progress
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    def _log(self, msg):
        if self.on_progress:
            self.on_progress(msg)
    
    def cargar_modelo(self, model_name: str) -> bool:
        if model_name not in FLUX_MODELS:
            return False
        
        if self.current_model == model_name and self.pipe:
            return True
        
        if self.pipe:
            del self.pipe
            self.pipe = None
            limpiar_memoria_gpu()
        
        config = FLUX_MODELS[model_name]
        self._log(f"Cargando modelo...")
        self._log(f"Primera vez = descarga automática (~23GB)")
        
        try:
            import torch
            from diffusers import FluxPipeline
            
            os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
            
            self.pipe = FluxPipeline.from_pretrained(config["repo"], torch_dtype=torch.bfloat16)
            self.pipe.enable_model_cpu_offload()
            
            try:
                self.pipe.vae.enable_slicing()
                self.pipe.vae.enable_tiling()
            except:
                pass
            
            self.current_model = model_name
            self._log("Modelo listo ✓")
            return True
        except Exception as e:
            self._log(f"Error: {e}")
            return False
    
    def generar(self, prompt, negative_prompt="", width=1024, height=1024, steps=None, seed=-1):
        if not self.pipe:
            return None
        
        config = FLUX_MODELS.get(self.current_model, {})
        steps = steps or config.get("steps", 4)
        guidance = config.get("guidance", 0.0)
        
        import torch, random
        if seed < 0:
            seed = random.randint(0, 999999999)
        generator = torch.Generator("cpu").manual_seed(seed)
        
        self._log(f"Generando imagen {width}x{height}...")
        
        try:
            result = self.pipe(
                prompt=prompt,
                negative_prompt=negative_prompt or None,
                width=width, height=height,
                num_inference_steps=steps,
                guidance_scale=guidance,
                generator=generator,
                max_sequence_length=256 if "schnell" in self.current_model.lower() else 512,
            )
            
            image = result.images[0]
            output_path = OUTPUT_DIR / f"imagen_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{seed}.png"
            image.save(output_path)
            
            self._log(f"Imagen guardada ✓")
            limpiar_memoria_gpu()
            return str(output_path)
        except Exception as e:
            self._log(f"Error: {e}")
            limpiar_memoria_gpu()
            return None
    
    def descargar(self):
        if self.pipe:
            del self.pipe
            self.pipe = None
            limpiar_memoria_gpu()


# ═══════════════════════════════════════════════════════════════════════════════
# INTERFAZ GRÁFICA
# ═══════════════════════════════════════════════════════════════════════════════

class ImageGeneratorApp(tk.Toplevel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.title("STUD.I.A - Crear Imágenes con IA Local")
        self.geometry("1100x700")
        self.configure(bg=THEME["bg_dark"])
        
        self.generator = None
        self.generating = False
        
        self._mostrar_carga()
        self.after(100, self._inicializar)
    
    def _mostrar_carga(self):
        self.loading_frame = tk.Frame(self, bg=THEME["bg_dark"])
        self.loading_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(self.loading_frame, text="🎨 CREAR IMÁGENES CON IA LOCAL",
                font=FONTS["title"], bg=THEME["bg_dark"], fg=THEME["accent_cyan"]).pack(pady=20)
        
        self.loading_label = tk.Label(self.loading_frame, text="Verificando sistema...",
                                       font=FONTS["body"], bg=THEME["bg_dark"], fg=THEME["text_secondary"])
        self.loading_label.pack(pady=10)
        
        self.progress = ttk.Progressbar(self.loading_frame, mode="indeterminate", length=300)
        self.progress.pack(pady=10)
        self.progress.start(10)
    
    def _inicializar(self):
        threading.Thread(target=self._verificar_sistema, daemon=True).start()
    
    def _update_loading(self, msg):
        self.after(0, lambda: self.loading_label.config(text=msg))
    
    def _verificar_sistema(self):
        self._update_loading("Verificando componentes...")
        ok, error_type = verificar_e_instalar_dependencias(self._update_loading)
        
        if not ok:
            if error_type == "pytorch":
                self.after(0, lambda: self._mostrar_error_pytorch())
            elif error_type == "cuda":
                self.after(0, lambda: self._mostrar_error_cuda())
            else:
                self.after(0, lambda: self._mostrar_error("Error instalando dependencias"))
            return
        
        self._update_loading("Detectando GPU...")
        self.gpu_info = obtener_info_gpu()
        
        if not self.gpu_info["disponible"]:
            self.after(0, lambda: self._mostrar_error(
                "No se detectó GPU NVIDIA compatible\n\n"
                "Este módulo requiere una tarjeta NVIDIA\n"
                "con al menos 8GB de VRAM."
            ))
            return
        
        self.after(0, self._crear_ui)
    
    def _mostrar_error_pytorch(self):
        self.progress.stop()
        msg = """❌ PyTorch no está instalado

Para instalar PyTorch con CUDA:

1. Abre CMD como administrador
2. Ejecuta este comando:

pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

3. Espera a que termine (puede tardar 5-10 min)
4. Reinicia STUD.I.A"""
        self.loading_label.config(text=msg, fg=THEME["accent_red"], justify="left")
    
    def _mostrar_error_cuda(self):
        self.progress.stop()
        msg = """❌ CUDA no está disponible

PyTorch está instalado pero sin soporte GPU.

Solución:
1. Verifica que tienes una GPU NVIDIA
2. Instala los drivers NVIDIA más recientes
3. Reinstala PyTorch con CUDA:

pip uninstall torch torchvision torchaudio
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121"""
        self.loading_label.config(text=msg, fg=THEME["accent_orange"], justify="left")
    
    def _mostrar_error(self, msg):
        self.progress.stop()
        self.loading_label.config(text=f"❌ {msg}\n\nSolución:\n1. Abre CMD como administrador\n2. Ejecuta: pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121\n3. Reinicia STUD.I.A", fg=THEME["accent_red"])
    
    def _crear_ui(self):
        self.loading_frame.destroy()
        
        main = tk.Frame(self, bg=THEME["bg_dark"])
        main.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header = tk.Frame(main, bg=THEME["bg_dark"])
        header.pack(fill="x", pady=(0, 15))
        tk.Label(header, text="🎨 CREAR IMÁGENES CON IA LOCAL", font=FONTS["title"],
                bg=THEME["bg_dark"], fg=THEME["accent_cyan"]).pack(side="left")
        tk.Label(header, text=f"GPU: {self.gpu_info['nombre']} ({self.gpu_info['vram_gb']:.0f}GB)",
                font=FONTS["small"], bg=THEME["bg_dark"], fg=THEME["accent_green"]).pack(side="right")
        
        content = tk.Frame(main, bg=THEME["bg_dark"])
        content.pack(fill="both", expand=True)
        
        left = tk.Frame(content, bg=THEME["bg_dark"], width=420)
        left.pack(side="left", fill="both", padx=(0, 10))
        left.pack_propagate(False)
        
        right = tk.Frame(content, bg=THEME["bg_dark"])
        right.pack(side="left", fill="both", expand=True)
        
        # Modelo
        mf = tk.LabelFrame(left, text=" 🤖 MODELO ", font=FONTS["heading"],
                          bg=THEME["bg_dark"], fg=THEME["accent_cyan"], padx=10, pady=10)
        mf.pack(fill="x", pady=(0, 10))
        
        modelos = [n for n, c in FLUX_MODELS.items() if self.gpu_info["vram_gb"] >= c["min_vram"]]
        self.model_var = tk.StringVar(value=modelos[0] if modelos else "")
        ttk.Combobox(mf, textvariable=self.model_var, values=modelos, state="readonly", width=38).pack(fill="x")
        
        # Prompt
        pf = tk.LabelFrame(left, text=" ✏️ PROMPT ", font=FONTS["heading"],
                          bg=THEME["bg_dark"], fg=THEME["accent_cyan"], padx=10, pady=10)
        pf.pack(fill="x", pady=(0, 10))
        
        self.prompt_text = tk.Text(pf, height=5, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                   font=FONTS["body"], wrap="word", relief="flat")
        self.prompt_text.pack(fill="x", pady=5)
        self.prompt_text.insert("1.0", "A beautiful sunset over mountains, cinematic lighting, 8k")
        
        tk.Label(pf, text="Negativo:", font=FONTS["small"], bg=THEME["bg_dark"],
                fg=THEME["text_secondary"]).pack(anchor="w")
        self.neg_entry = tk.Entry(pf, bg=THEME["bg_input"], fg=THEME["text_primary"], relief="flat")
        self.neg_entry.pack(fill="x")
        self.neg_entry.insert(0, "blurry, low quality")
        
        # Config
        cf = tk.LabelFrame(left, text=" ⚙️ CONFIGURACIÓN ", font=FONTS["heading"],
                          bg=THEME["bg_dark"], fg=THEME["accent_cyan"], padx=10, pady=10)
        cf.pack(fill="x", pady=(0, 10))
        
        r1 = tk.Frame(cf, bg=THEME["bg_dark"])
        r1.pack(fill="x", pady=2)
        tk.Label(r1, text="Resolución:", width=10, anchor="w", bg=THEME["bg_dark"],
                fg=THEME["text_primary"]).pack(side="left")
        self.res_var = tk.StringVar(value="1024x1024")
        ttk.Combobox(r1, textvariable=self.res_var, values=RESOLUTIONS, state="readonly", width=15).pack(side="left")
        
        r2 = tk.Frame(cf, bg=THEME["bg_dark"])
        r2.pack(fill="x", pady=2)
        tk.Label(r2, text="Pasos:", width=10, anchor="w", bg=THEME["bg_dark"],
                fg=THEME["text_primary"]).pack(side="left")
        self.steps_var = tk.IntVar(value=4)
        tk.Spinbox(r2, from_=1, to=50, textvariable=self.steps_var, width=6,
                  bg=THEME["bg_input"], fg=THEME["text_primary"]).pack(side="left")
        
        r3 = tk.Frame(cf, bg=THEME["bg_dark"])
        r3.pack(fill="x", pady=2)
        tk.Label(r3, text="Seed:", width=10, anchor="w", bg=THEME["bg_dark"],
                fg=THEME["text_primary"]).pack(side="left")
        self.seed_var = tk.IntVar(value=-1)
        tk.Spinbox(r3, from_=-1, to=999999999, textvariable=self.seed_var, width=10,
                  bg=THEME["bg_input"], fg=THEME["text_primary"]).pack(side="left")
        
        # Botones
        bf = tk.Frame(left, bg=THEME["bg_dark"])
        bf.pack(fill="x", pady=15)
        self.gen_btn = tk.Button(bf, text="🎨 GENERAR", font=FONTS["heading"],
                                 bg=THEME["accent_cyan"], fg=THEME["bg_dark"],
                                 padx=20, pady=8, cursor="hand2", command=self._generar)
        self.gen_btn.pack(side="left")
        tk.Button(bf, text="📁 Carpeta", bg=THEME["bg_light"], fg=THEME["text_primary"],
                 padx=10, pady=5, command=self._abrir_carpeta).pack(side="right")
        
        # Preview
        pvf = tk.LabelFrame(right, text=" 🖼️ PREVIEW ", font=FONTS["heading"],
                           bg=THEME["bg_dark"], fg=THEME["accent_cyan"], padx=10, pady=10)
        pvf.pack(fill="both", expand=True, pady=(0, 10))
        self.preview = tk.Label(pvf, text="La imagen aparecerá aquí", bg=THEME["bg_medium"],
                               fg=THEME["text_muted"])
        self.preview.pack(fill="both", expand=True)
        
        # Log
        lf = tk.LabelFrame(right, text=" 📋 LOG ", font=FONTS["heading"],
                          bg=THEME["bg_dark"], fg=THEME["accent_cyan"], padx=10, pady=10)
        lf.pack(fill="x")
        self.log = tk.Text(lf, height=5, bg=THEME["bg_input"], fg=THEME["text_primary"],
                          font=FONTS["mono"], state="disabled", wrap="word")
        self.log.pack(fill="x")
        
        self._log(f"Sistema listo ✓ | GPU: {self.gpu_info['nombre']}")
    
    def _log(self, msg):
        self.log.config(state="normal")
        self.log.insert("end", f"{msg}\n")
        self.log.see("end")
        self.log.config(state="disabled")
        self.update_idletasks()
    
    def _generar(self):
        if self.generating:
            return
        
        prompt = self.prompt_text.get("1.0", "end").strip()
        if not prompt:
            messagebox.showwarning("Aviso", "Escribe un prompt")
            return
        
        self.generating = True
        self.gen_btn.config(state="disabled", text="⏳ Generando...")
        threading.Thread(target=self._gen_thread, args=(prompt,), daemon=True).start()
    
    def _gen_thread(self, prompt):
        try:
            if not self.generator:
                self.generator = FluxImageGenerator(on_progress=self._log)
            
            if not self.generator.cargar_modelo(self.model_var.get()):
                self._fin(None)
                return
            
            res = self.res_var.get().split("x")
            w, h = int(res[0]), int(res[1])
            
            path = self.generator.generar(prompt, self.neg_entry.get(), w, h,
                                          self.steps_var.get(), self.seed_var.get())
            self._fin(path)
        except Exception as e:
            self._log(f"Error: {e}")
            self._fin(None)
    
    def _fin(self, path):
        self.generating = False
        self.after(0, lambda: self.gen_btn.config(state="normal", text="🎨 GENERAR"))
        if path:
            self.after(0, lambda: self._mostrar(path))
    
    def _mostrar(self, path):
        try:
            from PIL import Image, ImageTk
            img = Image.open(path)
            img.thumbnail((450, 350), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.preview.config(image=photo, text="")
            self.preview.image = photo
        except:
            pass
    
    def _abrir_carpeta(self):
        import subprocess
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform == "win32":
                os.startfile(OUTPUT_DIR)
            elif sys.platform == "darwin":
                subprocess.run(["open", str(OUTPUT_DIR)], check=False)
            else:
                subprocess.run(["xdg-open", str(OUTPUT_DIR)], check=False)
        except Exception as e:
            print(f"[IMAGE_GEN] Error abriendo carpeta: {e}")
    
    def destroy(self):
        if self.generator:
            self.generator.descargar()
        super().destroy()


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA EL LAUNCHER
# ═══════════════════════════════════════════════════════════════════════════════

def abrir_modulo(parent=None):
    """Abre el módulo desde el launcher de STUD.I.A."""
    return ImageGeneratorApp(parent)


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    app = ImageGeneratorApp(root)
    app.protocol("WM_DELETE_WINDOW", lambda: (app.destroy(), root.destroy()))
    app.mainloop()
