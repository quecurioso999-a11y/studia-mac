#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GUI del Extractor de ADN Viral - Interfaz integrada con STUD.I.A.
"""

import os
import sys
import json
import threading
from pathlib import Path
from typing import Optional, Callable

try:
    import customtkinter as ctk
    from tkinter import filedialog, messagebox
except ImportError:
    print("Error: customtkinter no está instalado")
    print("Instala con: pip install customtkinter")
    sys.exit(1)

# Añadir path para imports
MODULE_DIR = Path(__file__).parent
sys.path.insert(0, str(MODULE_DIR))


class ADNViralGUI:
    """Interfaz gráfica para el Extractor de ADN Viral."""

    def __init__(self, root, embedded: bool = False, parent_frame=None):
        """
        Args:
            root: Ventana principal o CTk root
            embedded: Si está embebido en STUD.I.A
            parent_frame: Frame padre si está embebido
        """
        self.root = root
        self.embedded = embedded
        self._extraction_thread = None
        self._is_extracting = False

        # Configurar frame principal
        if embedded and parent_frame:
            self.main_frame = parent_frame
        else:
            self.main_frame = ctk.CTkFrame(root)
            self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self._setup_ui()

    def _setup_ui(self):
        """Configura la interfaz de usuario."""
        # ========== TÍTULO ==========
        title_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        title_frame.pack(fill="x", padx=20, pady=(20, 10))

        ctk.CTkLabel(
            title_frame,
            text="Extractor de ADN Viral",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(side="left")

        ctk.CTkLabel(
            title_frame,
            text="Analiza videos virales para replicar su estilo",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(side="left", padx=(15, 0))

        # ========== SELECCIÓN DE VIDEO ==========
        video_frame = ctk.CTkFrame(self.main_frame)
        video_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            video_frame,
            text="Video a analizar:",
            font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", padx=10, pady=(10, 5))

        input_row = ctk.CTkFrame(video_frame, fg_color="transparent")
        input_row.pack(fill="x", padx=10, pady=(0, 10))

        self.video_path_var = ctk.StringVar()
        self.video_entry = ctk.CTkEntry(
            input_row,
            textvariable=self.video_path_var,
            placeholder_text="Selecciona un video...",
            width=400
        )
        self.video_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.browse_btn = ctk.CTkButton(
            input_row,
            text="Examinar",
            command=self._browse_video,
            width=100
        )
        self.browse_btn.pack(side="right")

        # ========== OPCIONES ==========
        options_frame = ctk.CTkFrame(self.main_frame)
        options_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            options_frame,
            text="Opciones de análisis:",
            font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", padx=10, pady=(10, 5))

        options_grid = ctk.CTkFrame(options_frame, fg_color="transparent")
        options_grid.pack(fill="x", padx=10, pady=(0, 10))

        # Modelo Whisper
        ctk.CTkLabel(options_grid, text="Modelo Whisper:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.whisper_model_var = ctk.StringVar(value="base")
        self.whisper_combo = ctk.CTkComboBox(
            options_grid,
            variable=self.whisper_model_var,
            values=["tiny", "base", "small", "medium"],
            width=120
        )
        self.whisper_combo.grid(row=0, column=1, padx=5, pady=5)

        # Idioma
        ctk.CTkLabel(options_grid, text="Idioma:").grid(row=0, column=2, padx=(20, 5), pady=5, sticky="w")
        self.language_var = ctk.StringVar(value="es")
        self.language_combo = ctk.CTkComboBox(
            options_grid,
            variable=self.language_var,
            values=["es", "en", "pt", "fr", "de", "it"],
            width=80
        )
        self.language_combo.grid(row=0, column=3, padx=5, pady=5)

        # FPS
        ctk.CTkLabel(options_grid, text="FPS extracción:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.fps_var = ctk.StringVar(value="2")
        self.fps_entry = ctk.CTkEntry(options_grid, textvariable=self.fps_var, width=60)
        self.fps_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        # Max frames
        ctk.CTkLabel(options_grid, text="Max frames:").grid(row=1, column=2, padx=(20, 5), pady=5, sticky="w")
        self.max_frames_var = ctk.StringVar(value="500")
        self.max_frames_entry = ctk.CTkEntry(options_grid, textvariable=self.max_frames_var, width=80)
        self.max_frames_entry.grid(row=1, column=3, padx=5, pady=5, sticky="w")

        # ========== BOTÓN DE INICIO ==========
        self.extract_btn = ctk.CTkButton(
            self.main_frame,
            text="Extraer ADN Viral",
            command=self._start_extraction,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.extract_btn.pack(pady=15)

        # ========== BARRA DE PROGRESO ==========
        progress_frame = ctk.CTkFrame(self.main_frame)
        progress_frame.pack(fill="x", padx=20, pady=5)

        self.progress_label = ctk.CTkLabel(
            progress_frame,
            text="Listo para analizar",
            font=ctk.CTkFont(size=12)
        )
        self.progress_label.pack(anchor="w", padx=10, pady=(10, 5))

        self.progress_bar = ctk.CTkProgressBar(progress_frame)
        self.progress_bar.pack(fill="x", padx=10, pady=(0, 10))
        self.progress_bar.set(0)

        # ========== ÁREA DE RESULTADOS ==========
        results_frame = ctk.CTkFrame(self.main_frame)
        results_frame.pack(fill="both", expand=True, padx=20, pady=10)

        ctk.CTkLabel(
            results_frame,
            text="Resultados:",
            font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", padx=10, pady=(10, 5))

        self.results_text = ctk.CTkTextbox(
            results_frame,
            height=250,
            font=ctk.CTkFont(family="Consolas", size=11)
        )
        self.results_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Capturar eventos de scroll para no propagarlos
        self.results_text.bind("<MouseWheel>", self._on_mousewheel)
        self.results_text.bind("<Button-4>", self._on_mousewheel)
        self.results_text.bind("<Button-5>", self._on_mousewheel)

        # ========== BOTONES INFERIORES ==========
        btn_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.open_folder_btn = ctk.CTkButton(
            btn_frame,
            text="Abrir carpeta de resultados",
            command=self._open_output_folder,
            state="disabled",
            width=200
        )
        self.open_folder_btn.pack(side="left")

        self.copy_json_btn = ctk.CTkButton(
            btn_frame,
            text="Copiar JSON al portapapeles",
            command=self._copy_json,
            state="disabled",
            width=200
        )
        self.copy_json_btn.pack(side="left", padx=10)

        # Variable para guardar la ruta de salida
        self._output_dir = None
        self._last_result = None

    def _on_mousewheel(self, event):
        """Maneja scroll sin propagarlo al padre."""
        return "break"

    def _browse_video(self):
        """Abre diálogo para seleccionar video."""
        filetypes = [
            ("Videos", "*.mp4 *.mov *.avi *.mkv *.webm"),
            ("Todos los archivos", "*.*")
        ]
        filepath = filedialog.askopenfilename(
            title="Selecciona un video",
            filetypes=filetypes
        )
        if filepath:
            self.video_path_var.set(filepath)

    def _start_extraction(self):
        """Inicia el proceso de extracción."""
        video_path = self.video_path_var.get().strip()

        if not video_path:
            messagebox.showerror("Error", "Selecciona un video primero")
            return

        if not Path(video_path).exists():
            messagebox.showerror("Error", f"El archivo no existe:\n{video_path}")
            return

        if self._is_extracting:
            messagebox.showwarning("En proceso", "Ya hay una extracción en curso")
            return

        # Deshabilitar controles
        self._set_controls_state("disabled")
        self._is_extracting = True
        self.results_text.delete("0.0", "end")

        # Iniciar thread de extracción
        self._extraction_thread = threading.Thread(
            target=self._run_extraction,
            args=(video_path,),
            daemon=True
        )
        self._extraction_thread.start()

    def _run_extraction(self, video_path: str):
        """Ejecuta la extracción en un thread separado."""
        try:
            from main import ADNViralExtractor

            # Obtener parámetros
            whisper_model = self.whisper_model_var.get()
            language = self.language_var.get()

            try:
                fps = float(self.fps_var.get())
            except ValueError:
                fps = 2.0

            try:
                max_frames = int(self.max_frames_var.get())
            except ValueError:
                max_frames = 500

            # Crear extractor
            extractor = ADNViralExtractor(video_path)
            self._output_dir = extractor.output_dir

            # Ejecutar extracción con callback de progreso
            result = extractor.extract(
                whisper_model=whisper_model,
                language=language,
                fps=fps,
                max_frames=max_frames,
                progress_callback=self._update_progress
            )

            # Limpiar temporales
            extractor.cleanup()

            # Actualizar UI con resultados
            self._last_result = result
            self.root.after(0, lambda: self._show_results(result))

        except Exception as e:
            self.root.after(0, lambda: self._show_error(str(e)))

        finally:
            self._is_extracting = False
            self.root.after(0, lambda: self._set_controls_state("normal"))

    def _update_progress(self, progress: int, step: str):
        """Actualiza la barra de progreso (thread-safe)."""
        def update():
            self.progress_bar.set(progress / 100)
            self.progress_label.configure(text=step)
        self.root.after(0, update)

    def _show_results(self, result: dict):
        """Muestra los resultados en el área de texto."""
        self.results_text.delete("0.0", "end")

        # Formatear resultados
        lines = []
        lines.append("=" * 50)
        lines.append("ANÁLISIS COMPLETADO")
        lines.append("=" * 50)
        lines.append("")

        # Info del video
        info = result.get("video_info", {})
        lines.append(f"Video: {info.get('source_file', 'N/A')}")
        lines.append(f"Duración: {info.get('duration_seconds', 0):.1f}s")
        lines.append(f"Resolución: {info.get('resolution', 'N/A')}")
        lines.append("")

        # Viral Score
        viral = result.get("style_synthesis", {}).get("viral_score", {})
        lines.append(f"VIRAL SCORE: {viral.get('score', 0)}/100 ({viral.get('rating', 'N/A')})")
        lines.append("")

        # Estructura
        structure = result.get("narrative_structure", {})
        lines.append(f"Estructura: {structure.get('structure_type', 'N/A')}")
        lines.append(f"Pacing: {structure.get('pacing', {}).get('pacing_type', 'N/A')}")
        lines.append(f"WPM: {structure.get('pacing', {}).get('words_per_minute', 0)}")
        lines.append("")

        # Engagement
        engagement = result.get("engagement_analysis", {})
        lines.append(f"Engagement Score: {engagement.get('engagement_score', 0)}/100")
        techniques = engagement.get("techniques_used", [])
        if techniques:
            lines.append(f"Técnicas: {', '.join(techniques)}")
        lines.append("")

        # Colores
        visual = result.get("visual_analysis", {})
        colors = visual.get("dominant_colors", [])
        if colors:
            lines.append(f"Paleta de colores: {', '.join(colors[:5])}")
        lines.append(f"Brillo: {visual.get('brightness', 'N/A')}")
        lines.append(f"Saturación: {visual.get('saturation', 'N/A')}")
        lines.append("")

        # Motion
        motion = result.get("motion_effects", {})
        effects = motion.get("effects_detected", [])
        if effects:
            effect_types = [e.get("type", "") for e in effects]
            lines.append(f"Efectos de movimiento: {', '.join(set(effect_types))}")
        lines.append("")

        # Resumen de estilo
        style = result.get("style_synthesis", {})
        summary = style.get("style_summary", "")
        if summary:
            lines.append(f"Resumen: {summary}")
        lines.append("")

        # Recomendación
        recommendation = viral.get("recommendation", "")
        if recommendation:
            lines.append(f"Recomendación: {recommendation}")

        lines.append("")
        lines.append("=" * 50)
        lines.append(f"Resultados guardados en: {self._output_dir}")
        lines.append("=" * 50)

        self.results_text.insert("0.0", "\n".join(lines))

        # Habilitar botones
        self.open_folder_btn.configure(state="normal")
        self.copy_json_btn.configure(state="normal")

        self.progress_label.configure(text="¡Extracción completada!")
        self.progress_bar.set(1)

    def _show_error(self, error_msg: str):
        """Muestra un error."""
        self.results_text.delete("0.0", "end")
        self.results_text.insert("0.0", f"ERROR:\n{error_msg}")
        self.progress_label.configure(text="Error durante la extracción")
        self.progress_bar.set(0)
        messagebox.showerror("Error", f"Error durante la extracción:\n{error_msg}")

    def _set_controls_state(self, state: str):
        """Habilita/deshabilita controles."""
        self.extract_btn.configure(state=state)
        self.browse_btn.configure(state=state)
        self.video_entry.configure(state=state)
        self.whisper_combo.configure(state=state)
        self.language_combo.configure(state=state)
        self.fps_entry.configure(state=state)
        self.max_frames_entry.configure(state=state)

    def _open_output_folder(self):
        """Abre la carpeta de resultados."""
        if self._output_dir and self._output_dir.exists():
            import subprocess
            if sys.platform == "win32":
                os.startfile(str(self._output_dir))
            elif sys.platform == "darwin":
                subprocess.run(["open", str(self._output_dir)])
            else:
                subprocess.run(["xdg-open", str(self._output_dir)])

    def _copy_json(self):
        """Copia el JSON de resultados al portapapeles."""
        if self._last_result:
            try:
                json_str = json.dumps(self._last_result, indent=2, ensure_ascii=False)

                # Thread-safe clipboard
                def copy():
                    try:
                        self.root.clipboard_clear()
                        self.root.clipboard_append(json_str)
                        messagebox.showinfo("Copiado", "JSON copiado al portapapeles")
                    except Exception as e:
                        messagebox.showerror("Error", f"No se pudo copiar: {e}")

                self.root.after(0, copy)
            except Exception as e:
                messagebox.showerror("Error", f"Error al serializar JSON: {e}")


def run_standalone():
    """Ejecuta la GUI de forma independiente."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("Extractor de ADN Viral - STUD.I.A")
    root.geometry("700x800")
    root.minsize(600, 700)

    app = ADNViralGUI(root)
    root.mainloop()


if __name__ == "__main__":
    run_standalone()
