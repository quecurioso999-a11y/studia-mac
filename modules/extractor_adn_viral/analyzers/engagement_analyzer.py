#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analizador de Engagement - Detecta hooks, cliffhangers y técnicas de retención.
"""

from typing import Dict, List, Optional, Tuple
import re


class EngagementAnalyzer:
    """Analiza técnicas de engagement y retención en videos virales."""

    def __init__(self):
        # Palabras que generan curiosidad
        self.curiosity_words = [
            "secreto", "increíble", "impactante", "sorprendente", "revelado",
            "descubre", "nunca", "siempre", "mejor", "peor", "único",
            "secret", "amazing", "shocking", "surprising", "revealed",
            "discover", "never", "always", "best", "worst", "only"
        ]

        # Palabras de urgencia
        self.urgency_words = [
            "ahora", "ya", "hoy", "rápido", "antes", "último", "limitado",
            "now", "today", "quick", "before", "last", "limited", "hurry"
        ]

        # Palabras emocionales
        self.emotional_words = [
            "increíble", "horrible", "perfecto", "terrible", "genial",
            "amazing", "horrible", "perfect", "terrible", "awesome",
            "love", "hate", "fear", "joy", "anger"
        ]

    def analyze(
        self,
        transcription: List[Dict],
        text_overlays: List[Dict],
        energy_peaks: List[float],
        scene_changes: List[Dict],
        duration: float
    ) -> Dict:
        """
        Analiza las técnicas de engagement del video.

        Args:
            transcription: Segmentos transcritos
            text_overlays: Texto superpuesto detectado
            energy_peaks: Picos de energía del audio
            scene_changes: Cambios de escena
            duration: Duración total

        Returns:
            Dict con análisis de engagement
        """
        # Detectar hooks
        hooks = self._detect_hooks(transcription, text_overlays)

        # Detectar cliffhangers
        cliffhangers = self._detect_cliffhangers(transcription)

        # Detectar pattern interrupts (cambios que mantienen atención)
        interrupts = self._detect_pattern_interrupts(
            energy_peaks, scene_changes, duration
        )

        # Analizar curva de retención estimada
        retention_curve = self._estimate_retention_curve(
            hooks, cliffhangers, interrupts, duration
        )

        # Calcular engagement score
        engagement_score = self._calculate_engagement_score(
            hooks, cliffhangers, interrupts, retention_curve
        )

        # Detectar técnicas específicas
        techniques = self._detect_techniques(
            transcription, text_overlays, scene_changes
        )

        return {
            "hooks": hooks,
            "cliffhangers": cliffhangers,
            "pattern_interrupts": interrupts,
            "retention_curve": retention_curve,
            "engagement_score": engagement_score,
            "techniques_used": techniques
        }

    def _detect_hooks(
        self,
        transcription: List[Dict],
        text_overlays: List[Dict]
    ) -> List[Dict]:
        """Detecta hooks en el contenido."""
        hooks = []

        # Analizar primeros segmentos de transcripción
        for seg in transcription[:5]:  # Primeros 5 segmentos
            text = seg.get("text", "").lower()
            start = seg.get("start", 0)

            # Solo considerar primeros 5 segundos como hooks
            if start > 5:
                break

            hook_type = self._classify_hook(text)
            if hook_type:
                hooks.append({
                    "time": start,
                    "type": hook_type,
                    "text": seg.get("text", "")[:100],
                    "source": "speech"
                })

        # Analizar texto superpuesto inicial
        for overlay in text_overlays:
            if overlay.get("time", 0) > 5:
                continue

            text = overlay.get("text", "").lower()
            hook_type = self._classify_hook(text)

            if hook_type:
                hooks.append({
                    "time": overlay.get("time", 0),
                    "type": hook_type,
                    "text": overlay.get("text", "")[:100],
                    "source": "overlay"
                })

        return hooks

    def _classify_hook(self, text: str) -> Optional[str]:
        """Clasifica el tipo de hook."""
        text = text.lower()

        # Pregunta
        if "?" in text:
            return "question"

        # Estadística/Número
        if re.search(r"\d+\s*%|\d+\s*(millones|million|personas|people)", text):
            return "statistic"

        # Curiosity gap
        curiosity_count = sum(1 for w in self.curiosity_words if w in text)
        if curiosity_count >= 1:
            return "curiosity_gap"

        # Urgencia
        urgency_count = sum(1 for w in self.urgency_words if w in text)
        if urgency_count >= 1:
            return "urgency"

        # Emocional
        emotional_count = sum(1 for w in self.emotional_words if w in text)
        if emotional_count >= 1:
            return "emotional"

        # Promesa de valor
        if any(p in text for p in ["te enseño", "aprende", "descubre", "learn", "discover"]):
            return "value_promise"

        return None

    def _detect_cliffhangers(self, transcription: List[Dict]) -> List[Dict]:
        """Detecta cliffhangers y open loops."""
        cliffhangers = []

        # Patrones de cliffhangers
        cliffhanger_patterns = [
            r"pero\s+(?:eso|esto)\s+no\s+es\s+todo",
            r"(?:espera|wait)\s+(?:a\s+ver|hasta)",
            r"(?:lo|la)\s+(?:mejor|peor)\s+(?:viene|está)",
            r"(?:y\s+)?(?:sabes|adivina)\s+(?:qué|que)",
            r"(?:but\s+)?that's\s+not\s+all",
            r"wait\s+(?:for|until)",
            r"the\s+(?:best|worst)\s+(?:part|thing)",
            r"(?:and\s+)?guess\s+what",
        ]

        for i, seg in enumerate(transcription):
            text = seg.get("text", "").lower()

            for pattern in cliffhanger_patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    cliffhangers.append({
                        "time": seg.get("start", 0),
                        "type": "open_loop",
                        "text": seg.get("text", "")[:100]
                    })
                    break

            # Detectar pausas dramáticas (segmento corto seguido de pausa)
            if i < len(transcription) - 1:
                current_end = seg.get("end", 0)
                next_start = transcription[i + 1].get("start", 0)
                gap = next_start - current_end

                if gap > 1.5 and len(text.split()) < 10:
                    cliffhangers.append({
                        "time": current_end,
                        "type": "dramatic_pause",
                        "duration": round(gap, 2)
                    })

        return cliffhangers

    def _detect_pattern_interrupts(
        self,
        energy_peaks: List[float],
        scene_changes: List[Dict],
        duration: float
    ) -> Dict:
        """Detecta pattern interrupts (cambios que mantienen atención)."""
        interrupts = {
            "audio_peaks": [],
            "visual_changes": [],
            "frequency": "low"
        }

        if not duration:
            return interrupts

        # Picos de audio como interrupts
        interrupts["audio_peaks"] = energy_peaks[:15]  # Máx 15

        # Cambios visuales
        for scene in scene_changes:
            if isinstance(scene, dict):
                interrupts["visual_changes"].append({
                    "time": scene.get("start_frame", 0) * 0.5,  # Asumiendo 2fps
                    "type": "scene_change"
                })

        # Calcular frecuencia
        total_interrupts = len(energy_peaks) + len(scene_changes)
        interrupts_per_minute = (total_interrupts / duration) * 60 if duration > 0 else 0

        if interrupts_per_minute > 20:
            interrupts["frequency"] = "very_high"
        elif interrupts_per_minute > 12:
            interrupts["frequency"] = "high"
        elif interrupts_per_minute > 6:
            interrupts["frequency"] = "medium"
        else:
            interrupts["frequency"] = "low"

        return interrupts

    def _estimate_retention_curve(
        self,
        hooks: List[Dict],
        cliffhangers: List[Dict],
        interrupts: Dict,
        duration: float
    ) -> Dict:
        """Estima una curva de retención basada en técnicas detectadas."""
        if duration <= 0:
            return {"shape": "unknown", "estimated_retention": 0}

        # Puntos de engagement por tiempo
        engagement_points = []

        # Hooks al inicio aumentan retención inicial
        for hook in hooks:
            engagement_points.append((hook.get("time", 0), 10))

        # Cliffhangers mantienen audiencia
        for cliff in cliffhangers:
            engagement_points.append((cliff.get("time", 0), 8))

        # Pattern interrupts mantienen atención
        for peak in interrupts.get("audio_peaks", []):
            engagement_points.append((peak, 3))

        # Calcular engagement por sección
        sections = {"0-25%": 0, "25-50%": 0, "50-75%": 0, "75-100%": 0}

        for time, value in engagement_points:
            percentage = (time / duration) * 100 if duration > 0 else 0
            if percentage < 25:
                sections["0-25%"] += value
            elif percentage < 50:
                sections["25-50%"] += value
            elif percentage < 75:
                sections["50-75%"] += value
            else:
                sections["75-100%"] += value

        # Determinar forma de curva
        if sections["0-25%"] > 15 and sections["75-100%"] > 10:
            shape = "U_shape_retention"  # Buen inicio y final
        elif sections["0-25%"] > 15:
            shape = "front_loaded"  # Fuerte al inicio
        elif all(v > 5 for v in sections.values()):
            shape = "consistent"  # Engagement constante
        else:
            shape = "declining"  # Decae

        # Estimar retención (simplificado)
        total_engagement = sum(sections.values())
        max_possible = 40  # 4 secciones * 10 max
        estimated_retention = min(100, int((total_engagement / max_possible) * 100))

        return {
            "shape": shape,
            "sections": sections,
            "estimated_retention": estimated_retention
        }

    def _calculate_engagement_score(
        self,
        hooks: List[Dict],
        cliffhangers: List[Dict],
        interrupts: Dict,
        retention_curve: Dict
    ) -> int:
        """Calcula un score de engagement de 0-100."""
        score = 0

        # Hooks (max 25 puntos)
        hook_score = min(25, len(hooks) * 10)
        score += hook_score

        # Cliffhangers (max 25 puntos)
        cliff_score = min(25, len(cliffhangers) * 8)
        score += cliff_score

        # Pattern interrupts (max 25 puntos)
        interrupt_freq = interrupts.get("frequency", "low")
        freq_scores = {"very_high": 25, "high": 20, "medium": 15, "low": 5}
        score += freq_scores.get(interrupt_freq, 5)

        # Curva de retención (max 25 puntos)
        shape = retention_curve.get("shape", "declining")
        shape_scores = {
            "U_shape_retention": 25,
            "consistent": 20,
            "front_loaded": 15,
            "declining": 5,
            "unknown": 10
        }
        score += shape_scores.get(shape, 5)

        return min(100, score)

    def _detect_techniques(
        self,
        transcription: List[Dict],
        text_overlays: List[Dict],
        scene_changes: List[Dict]
    ) -> List[str]:
        """Detecta técnicas específicas de engagement usadas."""
        techniques = []

        full_text = " ".join(seg.get("text", "") for seg in transcription).lower()

        # Storytelling
        story_words = ["entonces", "después", "cuando", "un día", "me pasó",
                      "then", "after", "when", "one day", "happened to me"]
        if any(w in full_text for w in story_words):
            techniques.append("storytelling")

        # Lista/Numeración
        if re.search(r"(?:número|número|paso|tip)\s*\d", full_text):
            techniques.append("numbered_list")

        # Pregunta directa a audiencia
        if any(p in full_text for p in ["tú qué", "ustedes", "you guys", "what do you"]):
            techniques.append("audience_question")

        # Controversy/Polarización
        controversy_words = ["controversial", "polémico", "debate", "unpopular opinion"]
        if any(w in full_text for w in controversy_words):
            techniques.append("controversy")

        # Social proof
        if re.search(r"\d+\s*(personas|people|seguidores|followers)", full_text):
            techniques.append("social_proof")

        # Text overlays constantes
        if len(text_overlays) > 5:
            techniques.append("constant_text_overlay")

        # Cortes rápidos
        if len(scene_changes) > 10:
            techniques.append("fast_cuts")

        # FOMO
        fomo_words = ["no te pierdas", "antes de que", "solo hoy",
                     "don't miss", "before it's", "only today"]
        if any(w in full_text for w in fomo_words):
            techniques.append("fomo")

        return techniques


def analyze_engagement(
    transcription: List[Dict],
    text_overlays: List[Dict],
    energy_peaks: List[float],
    scene_changes: List[Dict],
    duration: float
) -> Dict:
    """Función de conveniencia para analizar engagement."""
    analyzer = EngagementAnalyzer()
    return analyzer.analyze(
        transcription, text_overlays, energy_peaks, scene_changes, duration
    )
