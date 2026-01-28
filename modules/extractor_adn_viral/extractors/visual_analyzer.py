#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analizador Visual - Colores dominantes, detección de escenas, brillo/contraste.
"""

from pathlib import Path
from typing import Dict, List, Tuple, Optional
import warnings

warnings.filterwarnings("ignore")


class VisualAnalyzer:
    """Analiza aspectos visuales de los frames."""

    def __init__(self, frames: List[str]):
        """
        Args:
            frames: Lista de paths a los frames
        """
        self.frames = [Path(f) for f in frames]
        self._verify_dependencies()

    def _verify_dependencies(self):
        """Verifica que las dependencias estén instaladas."""
        try:
            import cv2
            import numpy as np
        except ImportError:
            raise ImportError(
                "Dependencias faltantes. Instala:\n"
                "  pip install opencv-python numpy"
            )

    def analyze_colors(self, sample_frames: int = 20, n_colors: int = 5) -> Dict:
        """
        Extrae paleta de colores dominantes del video.

        Args:
            sample_frames: Número de frames a analizar
            n_colors: Número de colores dominantes a extraer

        Returns:
            Dict con colores dominantes, brillo, contraste, saturación
        """
        import cv2
        import numpy as np
        from sklearn.cluster import KMeans

        print(f"[VISUAL] Analizando colores de {len(self.frames)} frames...")

        # Seleccionar frames de muestra uniformemente
        step = max(1, len(self.frames) // sample_frames)
        sample_paths = self.frames[::step][:sample_frames]

        all_pixels = []
        brightness_values = []
        saturation_values = []

        for frame_path in sample_paths:
            img = cv2.imread(str(frame_path))
            if img is None:
                continue

            # Redimensionar para velocidad
            img = cv2.resize(img, (100, 100))

            # Convertir a RGB
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            pixels = img_rgb.reshape(-1, 3)
            all_pixels.extend(pixels[::10])  # Subsampling

            # Calcular brillo (valor en HSV)
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            brightness_values.append(np.mean(hsv[:, :, 2]))
            saturation_values.append(np.mean(hsv[:, :, 1]))

        if not all_pixels:
            return {
                "dominant_colors": [],
                "brightness": "unknown",
                "contrast": "unknown",
                "saturation": "unknown"
            }

        all_pixels = np.array(all_pixels)

        # K-means para colores dominantes
        try:
            kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
            kmeans.fit(all_pixels)
            colors = kmeans.cluster_centers_.astype(int)

            # Convertir a hex
            hex_colors = [f"#{r:02x}{g:02x}{b:02x}" for r, g, b in colors]
        except Exception:
            hex_colors = []

        # Clasificar brillo
        avg_brightness = np.mean(brightness_values)
        if avg_brightness < 80:
            brightness = "low"
        elif avg_brightness < 160:
            brightness = "medium"
        else:
            brightness = "high"

        # Clasificar saturación
        avg_saturation = np.mean(saturation_values)
        if avg_saturation < 60:
            saturation = "low"
        elif avg_saturation < 130:
            saturation = "medium"
        else:
            saturation = "high"

        # Calcular contraste estimado
        contrast = "high" if np.std(brightness_values) > 30 else "medium" if np.std(brightness_values) > 15 else "low"

        # Determinar tipo de paleta
        if brightness == "low" and saturation in ["medium", "high"]:
            palette_type = "dark_with_accents"
        elif brightness == "high" and saturation == "low":
            palette_type = "light_minimal"
        elif saturation == "high":
            palette_type = "vibrant"
        else:
            palette_type = "neutral"

        result = {
            "dominant_colors": hex_colors,
            "color_palette_type": palette_type,
            "brightness": brightness,
            "contrast": contrast,
            "saturation": saturation,
            "avg_brightness_value": round(avg_brightness, 1),
            "avg_saturation_value": round(avg_saturation, 1)
        }

        print(f"[VISUAL] Colores: {hex_colors[:3]}, brillo={brightness}, saturación={saturation}")
        return result

    def detect_scene_changes(self, threshold: float = 0.4) -> List[Dict]:
        """
        Detecta cambios de escena comparando histogramas.

        Args:
            threshold: Umbral de diferencia para considerar cambio de escena (0-1)

        Returns:
            Lista de escenas detectadas con timestamps
        """
        import cv2
        import numpy as np

        print("[VISUAL] Detectando cambios de escena...")

        if len(self.frames) < 2:
            return []

        scenes = []
        scene_start = 0
        prev_hist = None

        for i, frame_path in enumerate(self.frames):
            img = cv2.imread(str(frame_path))
            if img is None:
                continue

            # Convertir a escala de grises y calcular histograma
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            hist = cv2.calcHist([gray], [0], None, [64], [0, 256])
            hist = cv2.normalize(hist, hist).flatten()

            if prev_hist is not None:
                # Comparar con frame anterior
                diff = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA)

                if diff > threshold:
                    # Cambio de escena detectado
                    scenes.append({
                        "start_frame": scene_start,
                        "end_frame": i - 1,
                        "duration_frames": i - scene_start
                    })
                    scene_start = i

            prev_hist = hist

        # Añadir última escena
        if scene_start < len(self.frames) - 1:
            scenes.append({
                "start_frame": scene_start,
                "end_frame": len(self.frames) - 1,
                "duration_frames": len(self.frames) - scene_start
            })

        print(f"[VISUAL] Detectadas {len(scenes)} escenas")
        return scenes

    def analyze_composition(self, sample_frames: int = 10) -> Dict:
        """
        Analiza la composición visual de los frames.

        Returns:
            Dict con información sobre composición
        """
        import cv2
        import numpy as np

        step = max(1, len(self.frames) // sample_frames)
        sample_paths = self.frames[::step][:sample_frames]

        text_regions = []  # Regiones donde suele haber texto
        focus_areas = []   # Áreas de enfoque principal

        for frame_path in sample_paths:
            img = cv2.imread(str(frame_path))
            if img is None:
                continue

            h, w = img.shape[:2]

            # Dividir en tercios (regla de los tercios)
            # Detectar dónde hay más actividad/contraste
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # Analizar tercios verticales
            thirds_v = [
                np.std(gray[:h//3, :]),    # Superior
                np.std(gray[h//3:2*h//3, :]),  # Centro
                np.std(gray[2*h//3:, :])   # Inferior
            ]

            if thirds_v[0] > thirds_v[1] and thirds_v[0] > thirds_v[2]:
                focus_areas.append("top")
            elif thirds_v[2] > thirds_v[1]:
                focus_areas.append("bottom")
            else:
                focus_areas.append("center")

        # Determinar posición de texto más común
        from collections import Counter
        if focus_areas:
            most_common = Counter(focus_areas).most_common(1)[0][0]
        else:
            most_common = "center"

        return {
            "primary_focus_area": most_common,
            "focus_distribution": dict(Counter(focus_areas)) if focus_areas else {},
            "aspect_type": self._detect_aspect_type()
        }

    def _detect_aspect_type(self) -> str:
        """Detecta si es vertical (shorts) u horizontal."""
        import cv2

        if not self.frames:
            return "unknown"

        img = cv2.imread(str(self.frames[0]))
        if img is None:
            return "unknown"

        h, w = img.shape[:2]

        if h > w:
            return "vertical_short"
        elif w > h:
            return "horizontal"
        else:
            return "square"


def detect_scene_changes(frames: List[str], threshold: float = 0.4) -> List[float]:
    """
    Detecta cambios de escena y retorna timestamps.

    Args:
        frames: Lista de paths a frames
        threshold: Umbral de detección

    Returns:
        Lista de timestamps donde hay cortes
    """
    analyzer = VisualAnalyzer(frames)
    scenes = analyzer.detect_scene_changes(threshold)
    # Convertir frame indices a timestamps asumiendo 2 fps
    return [s["start_frame"] * 0.5 for s in scenes]


def analyze_colors(frames: List[str]) -> Dict:
    """Extrae paleta de colores dominantes."""
    analyzer = VisualAnalyzer(frames)
    return analyzer.analyze_colors()
