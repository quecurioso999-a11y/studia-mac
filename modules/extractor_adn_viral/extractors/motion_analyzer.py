#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analizador de Motion - Detecta zooms, pans, shakes y transiciones.
"""

from pathlib import Path
from typing import Dict, List, Optional, Tuple
import warnings

warnings.filterwarnings("ignore")


class MotionAnalyzer:
    """Analiza movimiento entre frames para detectar efectos."""

    def __init__(self, frames: List[str]):
        """
        Args:
            frames: Lista de paths a los frames (ordenados temporalmente)
        """
        self.frames = [Path(f) for f in frames]
        self._verify_dependencies()

    def _verify_dependencies(self):
        """Verifica dependencias."""
        try:
            import cv2
            import numpy as np
        except ImportError:
            raise ImportError("Instala: pip install opencv-python numpy")

    def detect_motion_effects(self, sample_step: int = 2) -> List[Dict]:
        """
        Detecta efectos de movimiento comparando frames consecutivos.

        Args:
            sample_step: Comparar cada N frames

        Returns:
            Lista de efectos detectados
        """
        import cv2
        import numpy as np

        print("[MOTION] Analizando efectos de movimiento...")

        effects = []
        zoom_count = 0
        pan_count = 0
        shake_count = 0

        prev_img = None
        prev_features = None

        for i in range(0, len(self.frames) - sample_step, sample_step):
            curr_path = self.frames[i]
            next_path = self.frames[i + sample_step]

            curr_img = cv2.imread(str(curr_path), cv2.IMREAD_GRAYSCALE)
            next_img = cv2.imread(str(next_path), cv2.IMREAD_GRAYSCALE)

            if curr_img is None or next_img is None:
                continue

            # Redimensionar para velocidad
            curr_img = cv2.resize(curr_img, (320, 240))
            next_img = cv2.resize(next_img, (320, 240))

            motion = self._analyze_frame_pair(curr_img, next_img)

            if motion["type"] != "none":
                motion["frame_index"] = i
                motion["timestamp"] = i * 0.5  # Asumiendo 2 fps de extracción
                effects.append(motion)

                if motion["type"] == "zoom":
                    zoom_count += 1
                elif motion["type"] == "pan":
                    pan_count += 1
                elif motion["type"] == "shake":
                    shake_count += 1

        # Resumen de efectos
        summary = self._summarize_effects(effects, zoom_count, pan_count, shake_count)

        print(f"[MOTION] Detectados: {zoom_count} zooms, {pan_count} pans, {shake_count} shakes")
        return summary

    def _analyze_frame_pair(self, img1, img2) -> Dict:
        """Analiza el movimiento entre dos frames."""
        import cv2
        import numpy as np

        # Detectar features con ORB
        orb = cv2.ORB_create(nfeatures=200)

        kp1, des1 = orb.detectAndCompute(img1, None)
        kp2, des2 = orb.detectAndCompute(img2, None)

        if des1 is None or des2 is None or len(kp1) < 10 or len(kp2) < 10:
            return {"type": "none"}

        # Match features
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        try:
            matches = bf.match(des1, des2)
        except cv2.error:
            return {"type": "none"}

        if len(matches) < 10:
            return {"type": "none"}

        # Calcular movimiento promedio
        src_pts = np.float32([kp1[m.queryIdx].pt for m in matches])
        dst_pts = np.float32([kp2[m.trainIdx].pt for m in matches])

        # Calcular transformación
        try:
            M, mask = cv2.estimateAffinePartial2D(src_pts, dst_pts)
        except cv2.error:
            return {"type": "none"}

        if M is None:
            return {"type": "none"}

        # Extraer componentes de la transformación
        scale_x = np.sqrt(M[0, 0]**2 + M[0, 1]**2)
        scale_y = np.sqrt(M[1, 0]**2 + M[1, 1]**2)
        scale = (scale_x + scale_y) / 2

        tx = M[0, 2]
        ty = M[1, 2]

        # Clasificar el tipo de movimiento
        if abs(scale - 1.0) > 0.03:
            # Zoom detectado
            direction = "in" if scale > 1 else "out"
            intensity = "high" if abs(scale - 1) > 0.1 else "medium" if abs(scale - 1) > 0.05 else "subtle"
            return {
                "type": "zoom",
                "direction": direction,
                "scale_factor": round(scale, 3),
                "intensity": intensity
            }

        if abs(tx) > 8 or abs(ty) > 8:
            # Pan detectado
            if abs(tx) > abs(ty):
                direction = "right" if tx > 0 else "left"
            else:
                direction = "down" if ty > 0 else "up"

            intensity = "high" if max(abs(tx), abs(ty)) > 20 else "medium"
            return {
                "type": "pan",
                "direction": direction,
                "displacement": {"x": round(tx, 1), "y": round(ty, 1)},
                "intensity": intensity
            }

        # Detectar shake (movimiento aleatorio pequeño)
        movements = dst_pts - src_pts
        std_x = np.std(movements[:, 0])
        std_y = np.std(movements[:, 1])

        if std_x > 3 or std_y > 3:
            return {
                "type": "shake",
                "intensity": "subtle" if max(std_x, std_y) < 5 else "medium"
            }

        return {"type": "none"}

    def _summarize_effects(
        self,
        effects: List[Dict],
        zoom_count: int,
        pan_count: int,
        shake_count: int
    ) -> Dict:
        """Genera resumen de efectos detectados."""
        total_frames = len(self.frames)

        # Clasificar frecuencia
        total_effects = zoom_count + pan_count + shake_count

        if total_effects > total_frames * 0.3:
            effect_frequency = "very_high"
        elif total_effects > total_frames * 0.15:
            effect_frequency = "high"
        elif total_effects > total_frames * 0.05:
            effect_frequency = "medium"
        elif total_effects > 0:
            effect_frequency = "low"
        else:
            effect_frequency = "none"

        # Agrupar efectos por tipo
        effects_by_type = []

        if zoom_count > 0:
            zoom_effects = [e for e in effects if e.get("type") == "zoom"]
            zoom_in = sum(1 for e in zoom_effects if e.get("direction") == "in")
            zoom_out = sum(1 for e in zoom_effects if e.get("direction") == "out")

            effects_by_type.append({
                "type": "zoom_in" if zoom_in >= zoom_out else "zoom_out",
                "frequency": "high" if zoom_count > 10 else "medium" if zoom_count > 5 else "low",
                "typical_duration": 0.3,
                "count": zoom_count
            })

        if pan_count > 0:
            effects_by_type.append({
                "type": "pan",
                "frequency": "high" if pan_count > 10 else "medium" if pan_count > 5 else "low",
                "typical_duration": 0.5,
                "count": pan_count
            })

        if shake_count > 0:
            effects_by_type.append({
                "type": "shake",
                "frequency": "high" if shake_count > 10 else "medium" if shake_count > 5 else "low",
                "typical_duration": 0.2,
                "intensity": "subtle",
                "count": shake_count
            })

        # Detectar Ken Burns (zoom lento constante)
        has_ken_burns = self._detect_ken_burns(effects)
        if has_ken_burns:
            effects_by_type.append({
                "type": "ken_burns",
                "frequency": "high",
                "typical_duration": 5.0,
                "direction": "zoom_in_slow"
            })

        return {
            "effects_detected": effects_by_type,
            "effect_frequency": effect_frequency,
            "total_motion_events": total_effects,
            "uses_particles": False,  # Requeriría análisis más complejo
            "uses_glitch": False,
            "uses_split_screen": False
        }

    def _detect_ken_burns(self, effects: List[Dict]) -> bool:
        """Detecta si hay efecto Ken Burns (zoom lento constante)."""
        zoom_effects = [e for e in effects if e.get("type") == "zoom"]

        if len(zoom_effects) < 5:
            return False

        # Verificar si los zooms son consistentes en dirección
        zoom_ins = sum(1 for e in zoom_effects if e.get("direction") == "in")
        zoom_outs = sum(1 for e in zoom_effects if e.get("direction") == "out")

        # Ken Burns típicamente es zoom in consistente
        ratio = zoom_ins / len(zoom_effects) if zoom_effects else 0
        return ratio > 0.7 or (1 - ratio) > 0.7

    def detect_transitions(self, scene_changes: List[int]) -> List[Dict]:
        """
        Analiza los tipos de transición entre escenas.

        Args:
            scene_changes: Índices de frames donde hay cambios de escena

        Returns:
            Lista de transiciones detectadas
        """
        import cv2
        import numpy as np

        if not scene_changes:
            return []

        transitions = []

        for change_idx in scene_changes:
            if change_idx <= 0 or change_idx >= len(self.frames) - 1:
                continue

            # Analizar frames alrededor del cambio
            before = cv2.imread(str(self.frames[change_idx - 1]), cv2.IMREAD_GRAYSCALE)
            at = cv2.imread(str(self.frames[change_idx]), cv2.IMREAD_GRAYSCALE)
            after = cv2.imread(str(self.frames[min(change_idx + 1, len(self.frames) - 1)]), cv2.IMREAD_GRAYSCALE)

            if before is None or at is None or after is None:
                continue

            # Calcular diferencias
            diff_before = np.mean(cv2.absdiff(before, at))
            diff_after = np.mean(cv2.absdiff(at, after))

            # Clasificar transición
            if diff_before > 100:
                transition_type = "cut"  # Cambio abrupto
            elif diff_before > 50:
                transition_type = "fade"  # Transición suave
            else:
                transition_type = "dissolve"

            transitions.append({
                "frame_index": change_idx,
                "timestamp": change_idx * 0.5,
                "type": transition_type
            })

        # Resumen de transiciones
        from collections import Counter
        types = [t["type"] for t in transitions]
        type_counts = Counter(types)

        return {
            "transitions": transitions[:20],  # Primeras 20
            "transition_types": list(type_counts.keys()),
            "most_common": type_counts.most_common(1)[0][0] if type_counts else "cut",
            "transition_frequency": "every_scene" if len(transitions) > 5 else "occasional"
        }


def detect_motion_effects(frames: List[str]) -> List[Dict]:
    """Detecta efectos de movimiento en frames."""
    analyzer = MotionAnalyzer(frames)
    return analyzer.detect_motion_effects()
