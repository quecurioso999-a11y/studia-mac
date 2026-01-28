#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sintetizador de Estilo - Genera recomendaciones y código Remotion.
"""

from typing import Dict, List, Optional, Any
import json


class StyleSynthesizer:
    """Sintetiza el estilo del video y genera recomendaciones para replicarlo."""

    def __init__(self):
        # Templates de Remotion para diferentes efectos
        self.remotion_templates = {
            "zoom_in": '''
    // Zoom In Effect
    const zoomIn = interpolate(frame, [startFrame, endFrame], [1, 1.2], {
        extrapolateRight: 'clamp'
    });
    return <AbsoluteFill style={{ transform: `scale(${zoomIn})` }}>{children}</AbsoluteFill>;
''',
            "zoom_out": '''
    // Zoom Out Effect
    const zoomOut = interpolate(frame, [startFrame, endFrame], [1.2, 1], {
        extrapolateRight: 'clamp'
    });
    return <AbsoluteFill style={{ transform: `scale(${zoomOut})` }}>{children}</AbsoluteFill>;
''',
            "pan_left": '''
    // Pan Left Effect
    const panX = interpolate(frame, [startFrame, endFrame], [0, -50], {
        extrapolateRight: 'clamp'
    });
    return <AbsoluteFill style={{ transform: `translateX(${panX}px)` }}>{children}</AbsoluteFill>;
''',
            "pan_right": '''
    // Pan Right Effect
    const panX = interpolate(frame, [startFrame, endFrame], [0, 50], {
        extrapolateRight: 'clamp'
    });
    return <AbsoluteFill style={{ transform: `translateX(${panX}px)` }}>{children}</AbsoluteFill>;
''',
            "shake": '''
    // Shake Effect
    const shakeX = Math.sin(frame * 0.5) * 3;
    const shakeY = Math.cos(frame * 0.7) * 2;
    return <AbsoluteFill style={{ transform: `translate(${shakeX}px, ${shakeY}px)` }}>{children}</AbsoluteFill>;
''',
            "fade_in": '''
    // Fade In Effect
    const opacity = interpolate(frame, [startFrame, startFrame + 15], [0, 1], {
        extrapolateRight: 'clamp'
    });
    return <AbsoluteFill style={{ opacity }}>{children}</AbsoluteFill>;
''',
            "text_overlay": '''
    // Text Overlay Component
    const TextOverlay = ({ text, position, style }) => {
        const positionStyles = {
            top: { top: '10%', left: '50%', transform: 'translateX(-50%)' },
            center: { top: '50%', left: '50%', transform: 'translate(-50%, -50%)' },
            bottom: { bottom: '15%', left: '50%', transform: 'translateX(-50%)' }
        };
        return (
            <div style={{
                position: 'absolute',
                ...positionStyles[position],
                fontFamily: style.fontFamily || 'Arial Black',
                fontSize: style.fontSize || 48,
                color: style.color || '#FFFFFF',
                textShadow: '2px 2px 4px rgba(0,0,0,0.8)',
                textAlign: 'center',
                maxWidth: '90%'
            }}>
                {text}
            </div>
        );
    };
'''
        }

    def synthesize(
        self,
        metadata: Dict,
        visual_analysis: Dict,
        motion_analysis: Dict,
        text_analysis: Dict,
        audio_analysis: Dict,
        structure_analysis: Dict,
        engagement_analysis: Dict
    ) -> Dict:
        """
        Sintetiza todo el análisis en recomendaciones de estilo.

        Returns:
            Dict con estilo recomendado y código Remotion
        """
        # Generar paleta de colores recomendada
        color_palette = self._generate_color_palette(visual_analysis)

        # Generar recomendaciones de tipografía
        typography = self._generate_typography(text_analysis)

        # Generar recomendaciones de efectos
        effects = self._generate_effects_recommendations(motion_analysis)

        # Generar estructura de timing
        timing = self._generate_timing(structure_analysis, metadata)

        # Generar código Remotion
        remotion_code = self._generate_remotion_code(
            color_palette, typography, effects, timing, motion_analysis
        )

        # Calcular "viral score" estimado
        viral_score = self._calculate_viral_score(
            engagement_analysis, structure_analysis, motion_analysis
        )

        # Generar resumen de estilo
        style_summary = self._generate_style_summary(
            visual_analysis, motion_analysis, structure_analysis
        )

        return {
            "style_summary": style_summary,
            "color_palette": color_palette,
            "typography": typography,
            "effects": effects,
            "timing": timing,
            "remotion_recommendations": remotion_code,
            "viral_score": viral_score,
            "replication_difficulty": self._assess_difficulty(effects, timing)
        }

    def _generate_color_palette(self, visual_analysis: Dict) -> Dict:
        """Genera recomendaciones de paleta de colores."""
        dominant_colors = visual_analysis.get("dominant_colors", [])
        palette_type = visual_analysis.get("color_palette_type", "neutral")

        # Seleccionar colores primario, secundario y acento
        primary = dominant_colors[0] if len(dominant_colors) > 0 else "#1a1a2e"
        secondary = dominant_colors[1] if len(dominant_colors) > 1 else "#16213e"
        accent = dominant_colors[2] if len(dominant_colors) > 2 else "#e94560"

        return {
            "primary": primary,
            "secondary": secondary,
            "accent": accent,
            "background": dominant_colors[-1] if dominant_colors else "#0f0f23",
            "text": "#ffffff" if visual_analysis.get("brightness") == "low" else "#1a1a1a",
            "palette_type": palette_type,
            "all_colors": dominant_colors,
            "brightness": visual_analysis.get("brightness", "medium"),
            "saturation": visual_analysis.get("saturation", "medium")
        }

    def _generate_typography(self, text_analysis: Dict) -> Dict:
        """Genera recomendaciones de tipografía."""
        avg_size = text_analysis.get("avg_text_size", "medium")
        uses_emoji = text_analysis.get("uses_emoji", False)
        positions = text_analysis.get("position_pattern", [])

        # Mapear tamaños
        size_map = {
            "large": {"title": 72, "subtitle": 48, "body": 36},
            "medium": {"title": 56, "subtitle": 36, "body": 24},
            "small": {"title": 42, "subtitle": 28, "body": 18}
        }

        sizes = size_map.get(avg_size, size_map["medium"])

        # Determinar posición preferida
        preferred_position = "bottom"
        if positions:
            if "top" in positions[0]:
                preferred_position = "top"
            elif "center" in positions[0]:
                preferred_position = "center"

        return {
            "font_family": "Arial Black, Impact, sans-serif",
            "font_sizes": sizes,
            "text_position": preferred_position,
            "uses_emoji": uses_emoji,
            "text_style": {
                "textShadow": "2px 2px 4px rgba(0,0,0,0.8)",
                "letterSpacing": "1px",
                "textTransform": "uppercase" if avg_size == "large" else "none"
            },
            "animation": "fade_in" if text_analysis.get("frequency") == "low" else "pop_in"
        }

    def _generate_effects_recommendations(self, motion_analysis: Dict) -> Dict:
        """Genera recomendaciones de efectos visuales."""
        effects_detected = motion_analysis.get("effects_detected", [])
        effect_frequency = motion_analysis.get("effect_frequency", "low")

        recommended_effects = []

        for effect in effects_detected:
            effect_type = effect.get("type", "")

            if "zoom" in effect_type:
                recommended_effects.append({
                    "type": effect_type,
                    "frequency": effect.get("frequency", "medium"),
                    "duration": effect.get("typical_duration", 0.3),
                    "intensity": effect.get("intensity", "medium")
                })
            elif effect_type == "pan":
                recommended_effects.append({
                    "type": "pan",
                    "direction": effect.get("direction", "horizontal"),
                    "frequency": effect.get("frequency", "medium"),
                    "duration": effect.get("typical_duration", 0.5)
                })
            elif effect_type == "shake":
                recommended_effects.append({
                    "type": "shake",
                    "intensity": effect.get("intensity", "subtle"),
                    "use_case": "emphasis"
                })
            elif effect_type == "ken_burns":
                recommended_effects.append({
                    "type": "ken_burns",
                    "direction": "zoom_in_slow",
                    "duration": effect.get("typical_duration", 5.0)
                })

        return {
            "recommended_effects": recommended_effects,
            "effect_frequency": effect_frequency,
            "uses_particles": motion_analysis.get("uses_particles", False),
            "uses_glitch": motion_analysis.get("uses_glitch", False),
            "transition_style": motion_analysis.get("most_common_transition", "cut")
        }

    def _generate_timing(self, structure_analysis: Dict, metadata: Dict) -> Dict:
        """Genera estructura de timing recomendada."""
        duration = metadata.get("duration_seconds", 30)
        pacing = structure_analysis.get("pacing", {})

        # Calcular tiempos de secciones
        hook_duration = structure_analysis.get("hook", {}).get("hook_duration", 3)

        return {
            "total_duration": duration,
            "hook_duration": min(hook_duration, 5),
            "body_duration": duration - hook_duration - 3,  # Restar hook y outro
            "outro_duration": min(3, duration * 0.1),
            "pacing_type": pacing.get("pacing_type", "medium"),
            "words_per_minute": pacing.get("words_per_minute", 150),
            "recommended_scene_duration": 2.0 if pacing.get("pacing_type") == "fast" else 3.5,
            "beats_alignment": True if pacing.get("pacing_type") in ["fast", "very_fast"] else False
        }

    def _generate_remotion_code(
        self,
        color_palette: Dict,
        typography: Dict,
        effects: Dict,
        timing: Dict,
        motion_analysis: Dict
    ) -> Dict:
        """Genera código y configuración para Remotion."""

        # Configuración base
        config = {
            "fps": 30,
            "width": 1080,
            "height": 1920,
            "durationInFrames": int(timing["total_duration"] * 30)
        }

        # Generar snippets de código
        code_snippets = []

        # Añadir efectos detectados
        for effect in effects.get("recommended_effects", []):
            effect_type = effect.get("type", "")

            if effect_type in self.remotion_templates:
                code_snippets.append({
                    "name": effect_type,
                    "code": self.remotion_templates[effect_type],
                    "usage": f"Apply {effect_type} effect"
                })
            elif "zoom_in" in effect_type:
                code_snippets.append({
                    "name": "zoom_in",
                    "code": self.remotion_templates["zoom_in"],
                    "usage": "Zoom in effect for emphasis"
                })
            elif "zoom_out" in effect_type:
                code_snippets.append({
                    "name": "zoom_out",
                    "code": self.remotion_templates["zoom_out"],
                    "usage": "Zoom out effect"
                })

        # Siempre incluir text overlay si hay texto
        code_snippets.append({
            "name": "text_overlay",
            "code": self.remotion_templates["text_overlay"],
            "usage": "Text overlay component"
        })

        # Generar estilo CSS
        styles = f'''
    const styles = {{
        container: {{
            backgroundColor: '{color_palette.get("background", "#0f0f23")}',
            width: '100%',
            height: '100%',
            position: 'relative'
        }},
        title: {{
            fontFamily: '{typography.get("font_family", "Arial Black")}',
            fontSize: {typography.get("font_sizes", {}).get("title", 56)},
            color: '{color_palette.get("text", "#ffffff")}',
            textShadow: '{typography.get("text_style", {}).get("textShadow", "2px 2px 4px rgba(0,0,0,0.8)")}'
        }},
        accent: {{
            color: '{color_palette.get("accent", "#e94560")}'
        }}
    }};
'''

        return {
            "config": config,
            "styles": styles,
            "code_snippets": code_snippets,
            "recommended_components": [
                "Sequence",
                "AbsoluteFill",
                "Img",
                "Audio",
                "interpolate",
                "useCurrentFrame"
            ]
        }

    def _calculate_viral_score(
        self,
        engagement_analysis: Dict,
        structure_analysis: Dict,
        motion_analysis: Dict
    ) -> Dict:
        """Calcula un score de potencial viral."""
        score = 0
        factors = []

        # Engagement score (max 40)
        engagement_score = engagement_analysis.get("engagement_score", 0)
        eng_contribution = int(engagement_score * 0.4)
        score += eng_contribution
        if eng_contribution > 30:
            factors.append("Alto engagement con hooks y técnicas de retención")

        # Estructura (max 30)
        structure_type = structure_analysis.get("structure_type", "")
        pacing = structure_analysis.get("pacing", {}).get("pacing_type", "slow")

        structure_score = 0
        if structure_type == "classic_viral":
            structure_score = 30
            factors.append("Estructura clásica viral (hook + contenido + CTA)")
        elif structure_type in ["listicle", "tutorial"]:
            structure_score = 25
            factors.append("Formato estructurado (lista/tutorial)")
        elif structure_type == "storytelling":
            structure_score = 20
            factors.append("Narrativa de historia")
        else:
            structure_score = 10

        if pacing in ["fast", "very_fast"]:
            structure_score += 5
            factors.append("Ritmo rápido mantiene atención")

        score += min(30, structure_score)

        # Efectos visuales (max 30)
        effect_freq = motion_analysis.get("effect_frequency", "none")

        effect_scores = {"very_high": 30, "high": 25, "medium": 20, "low": 10, "none": 5}
        effect_contribution = effect_scores.get(effect_freq, 10)

        if effect_contribution >= 20:
            factors.append("Efectos visuales dinámicos")

        score += effect_contribution

        # Clasificar
        if score >= 80:
            rating = "muy_alto"
        elif score >= 60:
            rating = "alto"
        elif score >= 40:
            rating = "medio"
        else:
            rating = "bajo"

        return {
            "score": min(100, score),
            "rating": rating,
            "factors": factors,
            "recommendation": self._get_recommendation(score, factors)
        }

    def _get_recommendation(self, score: int, factors: List[str]) -> str:
        """Genera recomendación basada en el score."""
        if score >= 80:
            return "Este video tiene alta probabilidad de viralidad. Replica la estructura y efectos fielmente."
        elif score >= 60:
            return "Buen potencial viral. Considera aumentar el ritmo y añadir más hooks visuales."
        elif score >= 40:
            return "Potencial moderado. Necesita hooks más fuertes y transiciones más dinámicas."
        else:
            return "Bajo potencial en su forma actual. Considera reestructurar con hook inicial y CTA final."

    def _assess_difficulty(self, effects: Dict, timing: Dict) -> str:
        """Evalúa la dificultad de replicar el estilo."""
        num_effects = len(effects.get("recommended_effects", []))
        effect_freq = effects.get("effect_frequency", "low")
        pacing = timing.get("pacing_type", "medium")

        difficulty_score = 0

        # Más efectos = más difícil
        difficulty_score += min(3, num_effects)

        # Alta frecuencia de efectos = más difícil
        if effect_freq == "very_high":
            difficulty_score += 3
        elif effect_freq == "high":
            difficulty_score += 2
        elif effect_freq == "medium":
            difficulty_score += 1

        # Pacing rápido = más difícil
        if pacing in ["fast", "very_fast"]:
            difficulty_score += 2

        if difficulty_score >= 7:
            return "alta"
        elif difficulty_score >= 4:
            return "media"
        else:
            return "baja"

    def _generate_style_summary(
        self,
        visual_analysis: Dict,
        motion_analysis: Dict,
        structure_analysis: Dict
    ) -> str:
        """Genera un resumen legible del estilo."""
        parts = []

        # Colores
        brightness = visual_analysis.get("brightness", "medium")
        saturation = visual_analysis.get("saturation", "medium")

        if brightness == "low" and saturation in ["medium", "high"]:
            parts.append("Estética oscura con colores vibrantes")
        elif brightness == "high":
            parts.append("Estética clara y luminosa")
        elif saturation == "high":
            parts.append("Colores saturados y llamativos")
        else:
            parts.append("Paleta de colores neutra")

        # Efectos
        effect_freq = motion_analysis.get("effect_frequency", "low")
        if effect_freq in ["high", "very_high"]:
            parts.append("con efectos dinámicos constantes")
        elif effect_freq == "medium":
            parts.append("con efectos visuales moderados")
        else:
            parts.append("estilo visual minimalista")

        # Estructura
        structure = structure_analysis.get("structure_type", "informational")
        pacing = structure_analysis.get("pacing", {}).get("pacing_type", "medium")

        if structure == "classic_viral":
            parts.append("Estructura viral clásica")
        elif structure == "listicle":
            parts.append("Formato de lista")
        elif structure == "tutorial":
            parts.append("Estilo tutorial")
        elif structure == "storytelling":
            parts.append("Narrativa de historia")

        if pacing in ["fast", "very_fast"]:
            parts.append("ritmo acelerado")

        return ". ".join(parts) + "."


def synthesize_style(
    metadata: Dict,
    visual_analysis: Dict,
    motion_analysis: Dict,
    text_analysis: Dict,
    audio_analysis: Dict,
    structure_analysis: Dict,
    engagement_analysis: Dict
) -> Dict:
    """Función de conveniencia para sintetizar estilo."""
    synthesizer = StyleSynthesizer()
    return synthesizer.synthesize(
        metadata, visual_analysis, motion_analysis, text_analysis,
        audio_analysis, structure_analysis, engagement_analysis
    )
