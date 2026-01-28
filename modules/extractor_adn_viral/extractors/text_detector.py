#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Detector de Texto - OCR para extraer texto superpuesto en frames.
"""

from pathlib import Path
from typing import Dict, List, Optional, Tuple
import warnings

warnings.filterwarnings("ignore")


class TextDetector:
    """Detecta y extrae texto de frames usando OCR."""

    def __init__(self, languages: List[str] = None):
        """
        Args:
            languages: Lista de idiomas para OCR (ej: ['es', 'en'])
        """
        self.languages = languages or ['es', 'en']
        self._reader = None

    def _load_reader(self):
        """Carga el reader de EasyOCR (lazy loading)."""
        if self._reader is not None:
            return

        try:
            import easyocr
            print(f"[TEXT] Cargando EasyOCR con idiomas: {self.languages}...")
            self._reader = easyocr.Reader(self.languages, gpu=False, verbose=False)
            print("[TEXT] EasyOCR cargado")
        except ImportError:
            raise ImportError(
                "EasyOCR no instalado. Instala:\n"
                "  pip install easyocr"
            )

    def detect_text(self, frame_path: str) -> List[Dict]:
        """
        Detecta texto en un frame.

        Args:
            frame_path: Path al frame

        Returns:
            Lista de detecciones: [{text, position, confidence, bbox}, ...]
        """
        self._load_reader()

        try:
            results = self._reader.readtext(frame_path)
        except Exception as e:
            print(f"[TEXT] Error en OCR: {e}")
            return []

        detections = []
        for bbox, text, confidence in results:
            if confidence < 0.3:  # Filtrar detecciones de baja confianza
                continue

            # Calcular posición (centro del bounding box)
            x_coords = [p[0] for p in bbox]
            y_coords = [p[1] for p in bbox]
            center_x = sum(x_coords) / len(x_coords)
            center_y = sum(y_coords) / len(y_coords)

            # Clasificar posición en la imagen
            # Asumiendo imagen vertical (1080x1920)
            if center_y < 640:
                vertical_pos = "top"
            elif center_y < 1280:
                vertical_pos = "center"
            else:
                vertical_pos = "bottom"

            if center_x < 360:
                horizontal_pos = "left"
            elif center_x < 720:
                horizontal_pos = "center"
            else:
                horizontal_pos = "right"

            position = f"{vertical_pos}_{horizontal_pos}" if horizontal_pos != "center" else vertical_pos

            # Estimar tamaño del texto
            height = max(y_coords) - min(y_coords)
            if height > 100:
                size = "large"
            elif height > 50:
                size = "medium"
            else:
                size = "small"

            detections.append({
                "text": text.strip(),
                "position": position,
                "size": size,
                "confidence": round(confidence, 2),
                "bbox": {
                    "x_min": int(min(x_coords)),
                    "y_min": int(min(y_coords)),
                    "x_max": int(max(x_coords)),
                    "y_max": int(max(y_coords))
                },
                "center": {
                    "x": int(center_x),
                    "y": int(center_y)
                }
            })

        return detections

    def detect_text_overlays(
        self,
        frames: List[str],
        timestamps: List[float],
        sample_every: int = 3
    ) -> List[Dict]:
        """
        Detecta texto superpuesto en múltiples frames.

        Args:
            frames: Lista de paths a frames
            timestamps: Timestamps correspondientes
            sample_every: Analizar cada N frames (para velocidad)

        Returns:
            Lista de overlays: [{time, text, position, size, duration}, ...]
        """
        self._load_reader()

        print(f"[TEXT] Detectando texto en {len(frames)} frames...")

        all_detections = []
        prev_texts = set()

        for i in range(0, len(frames), sample_every):
            frame_path = frames[i]
            timestamp = timestamps[i] if i < len(timestamps) else i * 0.5

            detections = self.detect_text(frame_path)

            for det in detections:
                text = det["text"]

                # Evitar duplicados consecutivos
                if text in prev_texts:
                    continue

                all_detections.append({
                    "time": round(timestamp, 2),
                    "text": text,
                    "position": det["position"],
                    "size": det["size"],
                    "confidence": det["confidence"]
                })

            # Actualizar textos vistos
            prev_texts = {d["text"] for d in detections}

        # Agrupar textos similares y estimar duración
        grouped = self._group_detections(all_detections)

        print(f"[TEXT] Detectados {len(grouped)} overlays de texto únicos")
        return grouped

    def _group_detections(self, detections: List[Dict]) -> List[Dict]:
        """Agrupa detecciones similares para estimar duración."""
        if not detections:
            return []

        grouped = []
        current = detections[0].copy()
        current["duration"] = 0.5  # Duración mínima asumida

        for det in detections[1:]:
            # Si el texto es similar al anterior, extender duración
            if self._similar_text(current["text"], det["text"]):
                current["duration"] = det["time"] - current["time"] + 0.5
            else:
                grouped.append(current)
                current = det.copy()
                current["duration"] = 0.5

        grouped.append(current)
        return grouped

    def _similar_text(self, text1: str, text2: str) -> bool:
        """Comprueba si dos textos son similares."""
        # Normalizar
        t1 = text1.lower().strip()
        t2 = text2.lower().strip()

        if t1 == t2:
            return True

        # Comprobar si uno contiene al otro
        if t1 in t2 or t2 in t1:
            return True

        return False

    def analyze_typography(self, detections: List[Dict]) -> Dict:
        """
        Analiza patrones tipográficos de los textos detectados.

        Returns:
            Dict con información sobre tipografía y patrones
        """
        if not detections:
            return {
                "frequency": "none",
                "position_pattern": [],
                "uses_emoji": False,
                "avg_text_size": "unknown"
            }

        positions = [d["position"] for d in detections]
        sizes = [d["size"] for d in detections]
        texts = [d["text"] for d in detections]

        # Detectar emojis
        import re
        emoji_pattern = re.compile("["
            u"\U0001F600-\U0001F64F"  # emoticons
            u"\U0001F300-\U0001F5FF"  # symbols & pictographs
            u"\U0001F680-\U0001F6FF"  # transport & map
            u"\U0001F1E0-\U0001F1FF"  # flags
            u"\U00002702-\U000027B0"
            u"\U0001f926-\U0001f937"
            "]+", flags=re.UNICODE)

        uses_emoji = any(emoji_pattern.search(t) for t in texts)

        # Frecuencia
        if len(detections) > 20:
            frequency = "high"
        elif len(detections) > 10:
            frequency = "medium"
        elif len(detections) > 0:
            frequency = "low"
        else:
            frequency = "none"

        # Tamaño más común
        from collections import Counter
        size_counts = Counter(sizes)
        avg_size = size_counts.most_common(1)[0][0] if size_counts else "unknown"

        # Patrón de posiciones
        position_pattern = list(dict.fromkeys(positions))[:5]  # Primeras 5 únicas

        return {
            "frequency": frequency,
            "position_pattern": position_pattern,
            "uses_emoji": uses_emoji,
            "avg_text_size": avg_size,
            "total_overlays": len(detections)
        }


def detect_text_overlays(frames: List[str], timestamps: List[float]) -> List[Dict]:
    """Detecta texto en frames con timestamps."""
    detector = TextDetector()
    return detector.detect_text_overlays(frames, timestamps)
