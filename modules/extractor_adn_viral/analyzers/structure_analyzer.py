#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analizador de Estructura - Detecta estructura narrativa del video.
"""

from typing import Dict, List, Optional
import re


class StructureAnalyzer:
    """Analiza la estructura narrativa de un video viral."""

    def __init__(self):
        # Patrones de hooks comunes
        self.hook_patterns = [
            r"(?:sabías|sabes)\s+(?:que|qué)",
            r"(?:te\s+voy\s+a\s+(?:contar|enseñar|mostrar))",
            r"(?:no\s+vas\s+a\s+creer)",
            r"(?:esto\s+(?:va\s+a\s+)?cambiar)",
            r"(?:el\s+(?:secreto|truco|error))",
            r"(?:por\s+qué|porque)\s+(?:no\s+)?(?:deberías|tienes\s+que)",
            r"(?:aquí\s+(?:está|tienes))",
            r"(?:mira\s+esto)",
            r"(?:atención|ojo\s+con)",
            r"(?:número\s+\d|top\s+\d)",
            r"(?:what\s+if|imagine)",
            r"(?:you\s+won't\s+believe)",
            r"(?:here's\s+(?:why|how))",
        ]

        # Patrones de CTA
        self.cta_patterns = [
            r"(?:sígueme|follow)",
            r"(?:suscríbete|subscribe)",
            r"(?:comparte|share)",
            r"(?:comenta|comment)",
            r"(?:dale\s+like|like\s+si)",
            r"(?:guarda\s+(?:esto|este))",
            r"(?:activa\s+(?:la\s+)?campan)",
            r"(?:link\s+(?:en\s+)?bio)",
            r"(?:más\s+(?:en|info))",
        ]

    def analyze(
        self,
        transcription: List[Dict],
        scenes: List[Dict],
        duration: float
    ) -> Dict:
        """
        Analiza la estructura completa del video.

        Args:
            transcription: Lista de segmentos transcritos con timestamps
            scenes: Lista de escenas detectadas
            duration: Duración total en segundos

        Returns:
            Dict con estructura narrativa detectada
        """
        # Obtener texto completo y por secciones
        full_text = " ".join(seg.get("text", "") for seg in transcription)

        # Dividir en secciones temporales
        sections = self._divide_into_sections(transcription, duration)

        # Analizar cada sección
        hook = self._analyze_hook(sections.get("intro", []))
        body = self._analyze_body(sections.get("body", []), scenes)
        ending = self._analyze_ending(sections.get("outro", []))

        # Detectar tipo de estructura narrativa
        structure_type = self._detect_structure_type(hook, body, ending, full_text)

        # Calcular pacing
        pacing = self._calculate_pacing(transcription, scenes, duration)

        return {
            "structure_type": structure_type,
            "hook": hook,
            "body": body,
            "ending": ending,
            "pacing": pacing,
            "total_segments": len(transcription),
            "total_scenes": len(scenes)
        }

    def _divide_into_sections(
        self,
        transcription: List[Dict],
        duration: float
    ) -> Dict[str, List[Dict]]:
        """Divide la transcripción en intro, body y outro."""
        if not transcription:
            return {"intro": [], "body": [], "outro": []}

        # Tiempos de corte
        intro_end = min(3.0, duration * 0.15)  # Primeros 3s o 15%
        outro_start = max(duration - 5.0, duration * 0.85)  # Últimos 5s o 15%

        intro = []
        body = []
        outro = []

        for seg in transcription:
            start = seg.get("start", 0)
            end = seg.get("end", start + 1)
            mid = (start + end) / 2

            if mid <= intro_end:
                intro.append(seg)
            elif mid >= outro_start:
                outro.append(seg)
            else:
                body.append(seg)

        return {"intro": intro, "body": body, "outro": outro}

    def _analyze_hook(self, intro_segments: List[Dict]) -> Dict:
        """Analiza el hook/gancho del video."""
        if not intro_segments:
            return {
                "has_hook": False,
                "hook_type": "none",
                "hook_text": "",
                "hook_duration": 0
            }

        intro_text = " ".join(seg.get("text", "") for seg in intro_segments).lower()

        # Detectar tipo de hook
        hook_type = "statement"  # Default
        for pattern in self.hook_patterns:
            if re.search(pattern, intro_text, re.IGNORECASE):
                if "pregunta" in pattern or "?" in intro_text:
                    hook_type = "question"
                elif "número" in pattern or "top" in pattern:
                    hook_type = "list_tease"
                elif "secreto" in pattern or "truco" in pattern:
                    hook_type = "curiosity_gap"
                else:
                    hook_type = "bold_statement"
                break

        # Calcular duración del hook
        if intro_segments:
            hook_duration = intro_segments[-1].get("end", 0) - intro_segments[0].get("start", 0)
        else:
            hook_duration = 0

        return {
            "has_hook": len(intro_text.strip()) > 5,
            "hook_type": hook_type,
            "hook_text": intro_text[:200],
            "hook_duration": round(hook_duration, 2)
        }

    def _analyze_body(self, body_segments: List[Dict], scenes: List[Dict]) -> Dict:
        """Analiza el cuerpo del contenido."""
        if not body_segments:
            return {
                "content_type": "unknown",
                "has_progression": False,
                "key_points": 0
            }

        body_text = " ".join(seg.get("text", "") for seg in body_segments).lower()

        # Detectar tipo de contenido
        content_type = "informational"

        # Detectar si es lista/pasos
        list_indicators = ["primero", "segundo", "tercero", "número", "paso",
                          "first", "second", "third", "step", "tip"]
        has_list = any(ind in body_text for ind in list_indicators)

        # Detectar si es tutorial
        tutorial_indicators = ["así", "cómo", "para", "debes", "tienes que",
                              "how to", "you need", "make sure"]
        has_tutorial = any(ind in body_text for ind in tutorial_indicators)

        # Detectar si es historia
        story_indicators = ["entonces", "después", "cuando", "un día",
                           "then", "after", "when", "one day"]
        has_story = any(ind in body_text for ind in story_indicators)

        if has_list:
            content_type = "listicle"
        elif has_tutorial:
            content_type = "tutorial"
        elif has_story:
            content_type = "story"

        # Contar puntos clave (cambios de escena o pausas)
        key_points = len(scenes) if scenes else len(body_segments) // 3

        return {
            "content_type": content_type,
            "has_progression": has_list or has_story,
            "key_points": key_points,
            "word_count": len(body_text.split())
        }

    def _analyze_ending(self, outro_segments: List[Dict]) -> Dict:
        """Analiza el cierre del video."""
        if not outro_segments:
            return {
                "has_cta": False,
                "cta_type": "none",
                "ending_type": "abrupt"
            }

        outro_text = " ".join(seg.get("text", "") for seg in outro_segments).lower()

        # Detectar CTA
        cta_type = "none"
        has_cta = False
        for pattern in self.cta_patterns:
            if re.search(pattern, outro_text, re.IGNORECASE):
                has_cta = True
                if "sígueme" in pattern or "follow" in pattern:
                    cta_type = "follow"
                elif "comenta" in pattern or "comment" in pattern:
                    cta_type = "engagement"
                elif "suscríbete" in pattern or "subscribe" in pattern:
                    cta_type = "subscribe"
                else:
                    cta_type = "generic"
                break

        # Tipo de cierre
        if has_cta:
            ending_type = "cta"
        elif "?" in outro_text:
            ending_type = "question"
        elif len(outro_text) < 20:
            ending_type = "abrupt"
        else:
            ending_type = "conclusion"

        return {
            "has_cta": has_cta,
            "cta_type": cta_type,
            "ending_type": ending_type,
            "outro_text": outro_text[:150]
        }

    def _detect_structure_type(
        self,
        hook: Dict,
        body: Dict,
        ending: Dict,
        full_text: str
    ) -> str:
        """Detecta el tipo de estructura narrativa general."""

        # Hook + Body + CTA = Estructura clásica viral
        if hook.get("has_hook") and ending.get("has_cta"):
            return "classic_viral"

        # Lista/Tutorial
        if body.get("content_type") in ["listicle", "tutorial"]:
            return body["content_type"]

        # Historia
        if body.get("content_type") == "story":
            return "storytelling"

        # Sin hook claro
        if not hook.get("has_hook"):
            return "direct_content"

        return "informational"

    def _calculate_pacing(
        self,
        transcription: List[Dict],
        scenes: List[Dict],
        duration: float
    ) -> Dict:
        """Calcula el ritmo del video."""
        if duration <= 0:
            return {"words_per_minute": 0, "scenes_per_minute": 0, "pacing_type": "unknown"}

        # Palabras por minuto
        total_words = sum(len(seg.get("text", "").split()) for seg in transcription)
        wpm = (total_words / duration) * 60

        # Escenas por minuto
        spm = (len(scenes) / duration) * 60 if scenes else 0

        # Clasificar ritmo
        if wpm > 180 or spm > 20:
            pacing_type = "very_fast"
        elif wpm > 140 or spm > 12:
            pacing_type = "fast"
        elif wpm > 100 or spm > 6:
            pacing_type = "medium"
        else:
            pacing_type = "slow"

        return {
            "words_per_minute": round(wpm, 1),
            "scenes_per_minute": round(spm, 1),
            "pacing_type": pacing_type
        }


def analyze_structure(
    transcription: List[Dict],
    scenes: List[Dict],
    duration: float
) -> Dict:
    """Función de conveniencia para analizar estructura."""
    analyzer = StructureAnalyzer()
    return analyzer.analyze(transcription, scenes, duration)
