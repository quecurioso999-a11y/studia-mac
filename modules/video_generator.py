#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A ULTIMATE - Módulo de Creación de Video con IA Local
Generación de videos usando LTX-2 (Lightricks)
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
# INTEGRACIONES SHARED
# ═══════════════════════════════════════════════════════════════════════════════

# Notificaciones Telegram
try:
    from shared.telegram_bot import telegram_notify, telegram_error
except ImportError:
    def telegram_notify(*args, **kwargs): pass
    def telegram_error(*args, **kwargs): pass

# Cola de tareas global
try:
    from shared.task_queue import task_add, task_update, task_complete, task_fail
except ImportError:
    def task_add(*args, **kwargs): return None
    def task_update(*args, **kwargs): pass
    def task_complete(*args, **kwargs): pass
    def task_fail(*args, **kwargs): pass

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN
# ═══════════════════════════════════════════════════════════════════════════════

MODELS_DIR = Path.home() / "studia_ai_models" / "ltx2"
OUTPUT_DIR = Path.home() / "studia_ai_models" / "outputs" / "videos"

# ═══════════════════════════════════════════════════════════════════════════════
# AUTO-INSTALADOR DE DEPENDENCIAS
# ═══════════════════════════════════════════════════════════════════════════════

def verificar_pytorch_cuda():
    """Verifica si PyTorch con CUDA está disponible."""
    try:
        import torch
        return torch.cuda.is_available(), None
    except ImportError:
        return False, "pytorch_no_instalado"

def verificar_e_instalar_dependencias(callback=None):
    """Instala automáticamente las dependencias."""
    def log(msg):
        if callback:
            callback(msg)
    
    # Verificar PyTorch con CUDA (NO lo instalamos automáticamente)
    cuda_ok, error = verificar_pytorch_cuda()
    
    if error == "pytorch_no_instalado":
        log("❌ PyTorch no está instalado")
        return False, "pytorch"
    
    if not cuda_ok:
        log("❌ CUDA no disponible")
        return False, "cuda"
    
    # Otras dependencias
    deps = [
        ("diffusers", "diffusers"),
        ("transformers", "transformers"), 
        ("accelerate", "accelerate"),
        ("safetensors", "safetensors"),
        ("huggingface_hub", "huggingface-hub"),
        ("imageio", "imageio imageio-ffmpeg"),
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
                    [sys.executable, "-m", "pip", "install", "-q"] + package.split(),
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
# MODELOS Y CONFIGURACIONES
# ═══════════════════════════════════════════════════════════════════════════════

LTX2_MODELS = {
    "LTX-2 Estándar (24GB+)": {
        "repo": "Lightricks/LTX-2",
        "min_vram": 24, "steps": 40, "guidance": 4.0,
        "description": "Máxima calidad. Videos 720p-1080p con audio.",
    },
    "LTX-2 Destilado (24GB+)": {
        "repo": "Lightricks/LTX-2",
        "min_vram": 24, "steps": 8, "guidance": 1.0,
        "description": "Generación rápida en 8 pasos.",
        "distilled": True,
    },
}

RESOLUTIONS = {
    "480p (854x480)": {"w": 864, "h": 480, "min_vram": 16},
    "540p (960x540)": {"w": 960, "h": 544, "min_vram": 16},
    "720p (1280x720)": {"w": 1280, "h": 720, "min_vram": 24},
    "768p (1024x768)": {"w": 1024, "h": 768, "min_vram": 24},
}

DURATIONS = {
    "2 seg": 49, "3 seg": 73, "4 seg": 97,
    "5 seg": 121, "6 seg": 145, "8 seg": 193,
}


# ═══════════════════════════════════════════════════════════════════════════════
# GENERADOR DE VIDEO
# ═══════════════════════════════════════════════════════════════════════════════

class LTX2VideoGenerator:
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
        if model_name not in LTX2_MODELS:
            return False
        
        if self.current_model == model_name and self.pipe:
            return True
        
        if self.pipe:
            del self.pipe
            self.pipe = None
            limpiar_memoria_gpu()
        
        config = LTX2_MODELS[model_name]
        self._log(f"Cargando modelo LTX-2...")
        self._log(f"Primera vez = descarga automática (~30-50GB)")
        self._log(f"Por favor espera...")
        
        try:
            import torch
            from diffusers import LTXPipeline
            
            os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
            
            self.pipe = LTXPipeline.from_pretrained(config["repo"], torch_dtype=torch.bfloat16)
            self.pipe.enable_model_cpu_offload()
            
            try:
                self.pipe.vae.enable_tiling()
            except:
                pass
            
            self.current_model = model_name
            self._log("Modelo listo ✓")
            return True
        except Exception as e:
            self._log(f"Error: {e}")
            return False
    
    def generar(self, prompt, negative_prompt="", width=768, height=512,
                num_frames=121, fps=24, steps=None, guidance=None, seed=-1):
        if not self.pipe:
            return None
        
        config = LTX2_MODELS.get(self.current_model, {})
        steps = steps or config.get("steps", 40)
        guidance = guidance or config.get("guidance", 4.0)
        
        # Ajustar dimensiones
        width = (width // 32) * 32
        height = (height // 32) * 32
        num_frames = ((num_frames - 1) // 8) * 8 + 1
        
        import torch, random
        if seed < 0:
            seed = random.randint(0, 999999999)
        generator = torch.Generator("cpu").manual_seed(seed)
        
        duration = num_frames / fps
        self._log(f"Generando video {width}x{height} ({duration:.1f}s)...")
        self._log(f"Esto puede tardar varios minutos...")
        
        try:
            result = self.pipe(
                prompt=prompt,
                negative_prompt=negative_prompt or "worst quality, blurry, jittery",
                width=width, height=height,
                num_frames=num_frames,
                frame_rate=fps,
                num_inference_steps=steps,
                guidance_scale=guidance,
                generator=generator,
                output_type="np",
            )
            
            video = result.frames[0]
            
            # Guardar
            output_path = OUTPUT_DIR / f"video_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{seed}.mp4"
            
            import imageio
            video_uint8 = (video * 255).astype("uint8")
            writer = imageio.get_writer(str(output_path), fps=fps, codec='libx264')
            for frame in video_uint8:
                writer.append_data(frame)
            writer.close()
            
            self._log(f"Video guardado ✓")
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

class VideoGeneratorApp(tk.Toplevel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.title("STUD.I.A - Crear Video con IA Local")
        self.geometry("1100x750")
        self.configure(bg=THEME["bg_dark"])
        
        self.generator = None
        self.generating = False
        
        self._mostrar_carga()
        self.after(100, self._inicializar)
    
    def _mostrar_carga(self):
        self.loading_frame = tk.Frame(self, bg=THEME["bg_dark"])
        self.loading_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(self.loading_frame, text="🎬 CREAR VIDEO CON IA LOCAL",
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
                "LTX-2 requiere una GPU NVIDIA con 16-24GB+ VRAM\n"
                "(RTX 4080, 4090, 5080, 5090)"
            ))
            return
        
        if self.gpu_info["vram_gb"] < 16:
            self.after(0, lambda: self._mostrar_error(
                f"Tu GPU tiene {self.gpu_info['vram_gb']:.0f}GB VRAM\n\n"
                "LTX-2 necesita mínimo 16GB VRAM\n"
                "Para mejores resultados: 24GB+"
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
        self.loading_label.config(text=f"❌ {msg}", fg=THEME["accent_red"])
    
    def _crear_ui(self):
        self.loading_frame.destroy()
        
        main = tk.Frame(self, bg=THEME["bg_dark"])
        main.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header = tk.Frame(main, bg=THEME["bg_dark"])
        header.pack(fill="x", pady=(0, 10))
        tk.Label(header, text="🎬 CREAR VIDEO CON IA LOCAL (LTX-2)", font=FONTS["title"],
                bg=THEME["bg_dark"], fg=THEME["accent_cyan"]).pack(side="left")
        
        color = THEME["accent_green"] if self.gpu_info["vram_gb"] >= 24 else THEME["accent_orange"]
        tk.Label(header, text=f"GPU: {self.gpu_info['nombre']} ({self.gpu_info['vram_gb']:.0f}GB)",
                font=FONTS["small"], bg=THEME["bg_dark"], fg=color).pack(side="right")
        
        # Warning
        if self.gpu_info["vram_gb"] < 24:
            warn = tk.Frame(main, bg=THEME["accent_orange"])
            warn.pack(fill="x", pady=(0, 10))
            tk.Label(warn, text="⚠️ Con menos de 24GB VRAM solo puedes generar hasta 540p",
                    font=FONTS["body"], bg=THEME["accent_orange"], fg=THEME["bg_dark"], pady=5).pack()
        
        content = tk.Frame(main, bg=THEME["bg_dark"])
        content.pack(fill="both", expand=True)
        
        left = tk.Frame(content, bg=THEME["bg_dark"], width=450)
        left.pack(side="left", fill="both", padx=(0, 10))
        left.pack_propagate(False)
        
        right = tk.Frame(content, bg=THEME["bg_dark"])
        right.pack(side="left", fill="both", expand=True)
        
        # Modelo
        mf = tk.LabelFrame(left, text=" 🤖 MODELO ", font=FONTS["heading"],
                          bg=THEME["bg_dark"], fg=THEME["accent_cyan"], padx=10, pady=10)
        mf.pack(fill="x", pady=(0, 10))
        
        modelos = [n for n, c in LTX2_MODELS.items() if self.gpu_info["vram_gb"] >= c["min_vram"]]
        if not modelos:
            modelos = list(LTX2_MODELS.keys())[:1]  # Al menos mostrar uno
        
        self.model_var = tk.StringVar(value=modelos[0])
        ttk.Combobox(mf, textvariable=self.model_var, values=modelos, state="readonly", width=40).pack(fill="x")
        
        # Prompt
        pf = tk.LabelFrame(left, text=" ✏️ DESCRIPCIÓN DEL VIDEO ", font=FONTS["heading"],
                          bg=THEME["bg_dark"], fg=THEME["accent_cyan"], padx=10, pady=10)
        pf.pack(fill="x", pady=(0, 10))
        
        tk.Label(pf, text="💡 Describe escena, movimiento, iluminación y sonidos",
                font=FONTS["small"], bg=THEME["bg_dark"], fg=THEME["accent_purple"]).pack(anchor="w")
        
        self.prompt_text = tk.Text(pf, height=5, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                   font=FONTS["body"], wrap="word", relief="flat")
        self.prompt_text.pack(fill="x", pady=5)
        self.prompt_text.insert("1.0", 
            'A woman with long brown hair smiles warmly. Close-up shot, warm natural lighting. '
            'She speaks saying "Welcome to my channel".'
        )
        
        tk.Label(pf, text="Negativo:", font=FONTS["small"], bg=THEME["bg_dark"],
                fg=THEME["text_secondary"]).pack(anchor="w")
        self.neg_entry = tk.Entry(pf, bg=THEME["bg_input"], fg=THEME["text_primary"], relief="flat")
        self.neg_entry.pack(fill="x")
        self.neg_entry.insert(0, "blurry, jittery, distorted, static")
        
        # Config
        cf = tk.LabelFrame(left, text=" ⚙️ CONFIGURACIÓN ", font=FONTS["heading"],
                          bg=THEME["bg_dark"], fg=THEME["accent_cyan"], padx=10, pady=10)
        cf.pack(fill="x", pady=(0, 10))
        
        # Resolución
        r1 = tk.Frame(cf, bg=THEME["bg_dark"])
        r1.pack(fill="x", pady=2)
        tk.Label(r1, text="Resolución:", width=12, anchor="w", bg=THEME["bg_dark"],
                fg=THEME["text_primary"]).pack(side="left")
        
        res_disponibles = [n for n, c in RESOLUTIONS.items() if self.gpu_info["vram_gb"] >= c["min_vram"]]
        if not res_disponibles:
            res_disponibles = list(RESOLUTIONS.keys())[:2]
        
        self.res_var = tk.StringVar(value=res_disponibles[-1])
        ttk.Combobox(r1, textvariable=self.res_var, values=res_disponibles, state="readonly", width=20).pack(side="left")
        
        # Duración
        r2 = tk.Frame(cf, bg=THEME["bg_dark"])
        r2.pack(fill="x", pady=2)
        tk.Label(r2, text="Duración:", width=12, anchor="w", bg=THEME["bg_dark"],
                fg=THEME["text_primary"]).pack(side="left")
        self.dur_var = tk.StringVar(value="5 seg")
        ttk.Combobox(r2, textvariable=self.dur_var, values=list(DURATIONS.keys()), state="readonly", width=12).pack(side="left")
        
        # FPS
        r3 = tk.Frame(cf, bg=THEME["bg_dark"])
        r3.pack(fill="x", pady=2)
        tk.Label(r3, text="FPS:", width=12, anchor="w", bg=THEME["bg_dark"],
                fg=THEME["text_primary"]).pack(side="left")
        self.fps_var = tk.IntVar(value=24)
        tk.Spinbox(r3, from_=15, to=50, textvariable=self.fps_var, width=6,
                  bg=THEME["bg_input"], fg=THEME["text_primary"]).pack(side="left")
        
        # Pasos
        r4 = tk.Frame(cf, bg=THEME["bg_dark"])
        r4.pack(fill="x", pady=2)
        tk.Label(r4, text="Pasos:", width=12, anchor="w", bg=THEME["bg_dark"],
                fg=THEME["text_primary"]).pack(side="left")
        self.steps_var = tk.IntVar(value=40)
        tk.Spinbox(r4, from_=8, to=100, textvariable=self.steps_var, width=6,
                  bg=THEME["bg_input"], fg=THEME["text_primary"]).pack(side="left")
        
        # Seed
        r5 = tk.Frame(cf, bg=THEME["bg_dark"])
        r5.pack(fill="x", pady=2)
        tk.Label(r5, text="Seed:", width=12, anchor="w", bg=THEME["bg_dark"],
                fg=THEME["text_primary"]).pack(side="left")
        self.seed_var = tk.IntVar(value=-1)
        tk.Spinbox(r5, from_=-1, to=999999999, textvariable=self.seed_var, width=10,
                  bg=THEME["bg_input"], fg=THEME["text_primary"]).pack(side="left")
        
        # Botones
        bf = tk.Frame(left, bg=THEME["bg_dark"])
        bf.pack(fill="x", pady=15)
        self.gen_btn = tk.Button(bf, text="🎬 GENERAR VIDEO", font=FONTS["heading"],
                                 bg=THEME["accent_cyan"], fg=THEME["bg_dark"],
                                 padx=20, pady=10, cursor="hand2", command=self._generar)
        self.gen_btn.pack(side="left")
        tk.Button(bf, text="📁 Carpeta", bg=THEME["bg_light"], fg=THEME["text_primary"],
                 padx=10, pady=5, command=self._abrir_carpeta).pack(side="right")
        
        # Info
        inf = tk.LabelFrame(right, text=" ℹ️ INFORMACIÓN ", font=FONTS["heading"],
                           bg=THEME["bg_dark"], fg=THEME["accent_cyan"], padx=10, pady=10)
        inf.pack(fill="x", pady=(0, 10))
        tk.Label(inf, text=f"Videos guardados en:\n{OUTPUT_DIR}",
                font=FONTS["body"], bg=THEME["bg_dark"], fg=THEME["text_secondary"],
                justify="left").pack(anchor="w")
        
        # Log
        lf = tk.LabelFrame(right, text=" 📋 LOG ", font=FONTS["heading"],
                          bg=THEME["bg_dark"], fg=THEME["accent_cyan"], padx=10, pady=10)
        lf.pack(fill="both", expand=True)
        self.log = tk.Text(lf, bg=THEME["bg_input"], fg=THEME["text_primary"],
                          font=FONTS["mono"], state="disabled", wrap="word")
        self.log.pack(fill="both", expand=True)
        
        # Progress
        self.pbar = ttk.Progressbar(right, mode="indeterminate")
        self.pbar.pack(fill="x", pady=10)
        
        self._log(f"Sistema listo ✓ | GPU: {self.gpu_info['nombre']} ({self.gpu_info['vram_gb']:.0f}GB)")
        self._log("Selecciona configuración y escribe tu prompt")
    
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
            messagebox.showwarning("Aviso", "Escribe una descripción del video")
            return
        
        self.generating = True
        self.gen_btn.config(state="disabled", text="⏳ Generando...")
        self.pbar.start(10)
        threading.Thread(target=self._gen_thread, args=(prompt,), daemon=True).start()
    
    def _gen_thread(self, prompt):
        # Crear tarea en cola global
        task_id = task_add("video", f"Generando video LTX-2", prompt=prompt[:50])

        try:
            task_update(task_id, progress=10, status="Cargando modelo...")

            if not self.generator:
                self.generator = LTX2VideoGenerator(on_progress=self._log)

            if not self.generator.cargar_modelo(self.model_var.get()):
                task_fail(task_id, "Error cargando modelo")
                self._fin(None, task_id)
                return

            task_update(task_id, progress=30, status="Generando video...")

            res = RESOLUTIONS.get(self.res_var.get(), {"w": 768, "h": 512})
            frames = DURATIONS.get(self.dur_var.get(), 121)

            path = self.generator.generar(
                prompt, self.neg_entry.get(),
                res["w"], res["h"], frames,
                self.fps_var.get(), self.steps_var.get(),
                None, self.seed_var.get()
            )

            if path:
                task_complete(task_id, path)
            else:
                task_fail(task_id, "No se genero video")

            self._fin(path, task_id)
        except Exception as e:
            self._log(f"Error: {e}")
            task_fail(task_id, str(e))
            self._fin(None, task_id)

    def _fin(self, path, task_id=None):
        self.generating = False
        self.after(0, lambda: self.gen_btn.config(state="normal", text="🎬 GENERAR VIDEO"))
        self.after(0, self.pbar.stop)

        if path:
            self._log(f"Video generado: {Path(path).name}")
            # Notificar por Telegram
            telegram_notify("Video", f"LTX-2: {Path(path).name}", path)
            if messagebox.askyesno("Listo!", "Video generado.\n\nAbrir carpeta?"):
                self._abrir_carpeta()
        else:
            telegram_error("Video", "Error generando video")
    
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
            print(f"[VIDEO_GEN] Error abriendo carpeta: {e}")
    
    def destroy(self):
        if self.generator:
            self.generator.descargar()
        super().destroy()


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA EL LAUNCHER
# ═══════════════════════════════════════════════════════════════════════════════

def abrir_modulo(parent=None):
    """Abre el módulo desde el launcher de STUD.I.A."""
    return VideoGeneratorApp(parent)


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    app = VideoGeneratorApp(root)
    app.protocol("WM_DELETE_WINDOW", lambda: (app.destroy(), root.destroy()))
    app.mainloop()
