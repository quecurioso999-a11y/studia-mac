#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extractor de ADN Viral - Pipeline principal de análisis.

Analiza videos virales para extraer su "ADN" y generar recomendaciones
para replicar su estilo en Remotion.
"""

import json
import os
import sys
import shutil
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional
import numpy as np


class NumpyEncoder(json.JSONEncoder):
    """Encoder JSON que maneja tipos numpy."""
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.bool_):
            return bool(obj)
        elif isinstance(obj, (np.void,)):
            return None
        return super().default(obj)

# Añadir path para imports
MODULE_DIR = Path(__file__).parent
sys.path.insert(0, str(MODULE_DIR))


class ADNViralExtractor:
    """Pipeline completo para extraer ADN de videos virales."""

    def __init__(self, video_path: str, output_dir: Optional[str] = None):
        """
        Args:
            video_path: Ruta al video a analizar
            output_dir: Directorio de salida (default: junto al video)
        """
        self.video_path = Path(video_path)
        if not self.video_path.exists():
            raise FileNotFoundError(f"Video no encontrado: {video_path}")

        # Configurar directorios
        if output_dir:
            self.output_dir = Path(output_dir)
        else:
            self.output_dir = self.video_path.parent / f"adn_{self.video_path.stem}"

        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir = self.output_dir / "temp"
        self.temp_dir.mkdir(parents=True, exist_ok=True)

        # Estado del análisis
        self._metadata = None
        self._frames = []
        self._audio_path = None
        self._results = {}

    def extract(
        self,
        whisper_model: str = "base",
        language: str = "es",
        fps: float = 2.0,
        max_frames: int = 500,
        progress_callback=None
    ) -> Dict:
        """
        Ejecuta el pipeline completo de extracción.

        Args:
            whisper_model: Modelo de Whisper (tiny, base, small, medium)
            language: Idioma para transcripción
            fps: Frames por segundo a extraer
            max_frames: Máximo de frames
            progress_callback: Función para reportar progreso (0-100)

        Returns:
            Dict con todo el análisis (ADN del video)
        """
        def report(step: str, progress: int):
            print(f"[ADN] {step}")
            if progress_callback:
                progress_callback(progress, step)

        try:
            # 1. Extraer frames y audio
            report("Extrayendo frames y audio...", 5)
            self._extract_media(fps, max_frames)

            # 2. Obtener metadata
            report("Analizando metadata...", 10)
            metadata = self._get_metadata()

            # 3. Transcribir audio
            report("Transcribiendo audio...", 20)
            transcription = self._transcribe_audio(whisper_model, language)

            # 4. Analizar energía del audio
            report("Analizando energía del audio...", 35)
            audio_energy = self._analyze_audio_energy()

            # 5. Analizar colores y escenas
            report("Analizando aspectos visuales...", 45)
            visual_analysis = self._analyze_visuals()

            # 6. Detectar texto
            report("Detectando texto superpuesto...", 55)
            text_overlays = self._detect_text()

            # 7. Analizar movimiento
            report("Analizando movimiento y transiciones...", 65)
            motion_analysis = self._analyze_motion()

            # 8. Analizar estructura narrativa
            report("Analizando estructura narrativa...", 75)
            structure_analysis = self._analyze_structure(
                transcription, visual_analysis, metadata
            )

            # 9. Analizar engagement
            report("Analizando técnicas de engagement...", 85)
            engagement_analysis = self._analyze_engagement(
                transcription, text_overlays, audio_energy, visual_analysis, metadata
            )

            # 10. Sintetizar estilo
            report("Sintetizando estilo y recomendaciones...", 95)
            style_synthesis = self._synthesize_style(
                metadata, visual_analysis, motion_analysis,
                text_overlays, audio_energy, structure_analysis, engagement_analysis
            )

            # Compilar resultado final
            result = {
                "video_info": metadata,
                "transcription": {
                    "segments": transcription,
                    "full_text": " ".join(seg.get("text", "") for seg in transcription),
                    "word_count": sum(len(seg.get("text", "").split()) for seg in transcription)
                },
                "audio_analysis": audio_energy,
                "visual_analysis": visual_analysis,
                "text_overlays": text_overlays,
                "motion_effects": motion_analysis,
                "narrative_structure": structure_analysis,
                "engagement_analysis": engagement_analysis,
                "style_synthesis": style_synthesis,
                "extraction_timestamp": datetime.now().isoformat()
            }

            # Guardar resultado
            report("Guardando resultados...", 98)
            self._save_results(result)

            report("¡Extracción completada!", 100)
            self._results = result
            return result

        except Exception as e:
            print(f"[ADN] Error durante extracción: {e}")
            raise

    def _extract_media(self, fps: float, max_frames: int):
        """Extrae frames y audio del video."""
        from extractors.video_extractor import VideoExtractor

        extractor = VideoExtractor(str(self.video_path), str(self.temp_dir))
        self._metadata = extractor.get_metadata()
        self._frames = extractor.extract_frames(fps=fps, max_frames=max_frames)

        if self._metadata.get("has_audio"):
            self._audio_path = extractor.extract_audio()

        print(f"[ADN] Extraídos {len(self._frames)} frames")

    def _get_metadata(self) -> Dict:
        """Retorna metadata del video."""
        if not self._metadata:
            from extractors.video_extractor import VideoExtractor
            extractor = VideoExtractor(str(self.video_path), str(self.temp_dir))
            self._metadata = extractor.get_metadata()
        return self._metadata

    def _transcribe_audio(self, whisper_model: str, language: str) -> list:
        """Transcribe el audio del video."""
        if not self._audio_path:
            print("[ADN] Video sin audio, saltando transcripción")
            return []

        from extractors.audio_extractor import AudioExtractor
        extractor = AudioExtractor(self._audio_path, whisper_model=whisper_model)
        return extractor.transcribe(language=language)

    def _analyze_audio_energy(self) -> Dict:
        """Analiza la energía del audio."""
        if not self._audio_path:
            return {
                "bpm_estimated": None,
                "energy_peaks": [],
                "has_music": None,
                "loudness_db": None
            }

        from extractors.audio_extractor import AudioExtractor
        extractor = AudioExtractor(self._audio_path)
        return extractor.analyze_energy()

    def _analyze_visuals(self) -> Dict:
        """Analiza aspectos visuales."""
        if not self._frames:
            return {}

        from extractors.visual_analyzer import VisualAnalyzer

        analyzer = VisualAnalyzer(self._frames)
        colors = analyzer.analyze_colors()
        scenes = analyzer.detect_scene_changes()
        composition = analyzer.analyze_composition()

        return {
            **colors,
            "scenes": scenes,
            "scene_count": len(scenes),
            **composition
        }

    def _detect_text(self) -> Dict:
        """Detecta texto superpuesto en frames."""
        if not self._frames:
            return {"overlays": [], "typography": {}}

        try:
            from extractors.text_detector import TextDetector

            detector = TextDetector()
            # Calcular timestamps basados en 2 fps
            timestamps = [i * 0.5 for i in range(len(self._frames))]
            overlays = detector.detect_text_overlays(self._frames, timestamps)
            typography = detector.analyze_typography(overlays)

            return {
                "overlays": overlays,
                "typography": typography
            }
        except ImportError as e:
            print(f"[ADN] EasyOCR no disponible: {e}")
            return {"overlays": [], "typography": {}}

    def _analyze_motion(self) -> Dict:
        """Analiza efectos de movimiento."""
        if not self._frames:
            return {}

        from extractors.motion_analyzer import MotionAnalyzer

        analyzer = MotionAnalyzer(self._frames)
        motion_effects = analyzer.detect_motion_effects()

        # Detectar transiciones si hay escenas
        scene_indices = []
        if self._results.get("visual_analysis", {}).get("scenes"):
            scene_indices = [s["start_frame"] for s in self._results["visual_analysis"]["scenes"]]

        transitions = analyzer.detect_transitions(scene_indices) if scene_indices else {}

        return {
            **motion_effects,
            "transitions": transitions
        }

    def _analyze_structure(
        self,
        transcription: list,
        visual_analysis: Dict,
        metadata: Dict
    ) -> Dict:
        """Analiza la estructura narrativa."""
        from analyzers.structure_analyzer import StructureAnalyzer

        scenes = visual_analysis.get("scenes", [])
        duration = metadata.get("duration_seconds", 0)

        analyzer = StructureAnalyzer()
        return analyzer.analyze(transcription, scenes, duration)

    def _analyze_engagement(
        self,
        transcription: list,
        text_data: Dict,
        audio_energy: Dict,
        visual_analysis: Dict,
        metadata: Dict
    ) -> Dict:
        """Analiza técnicas de engagement."""
        from analyzers.engagement_analyzer import EngagementAnalyzer

        text_overlays = text_data.get("overlays", [])
        energy_peaks = audio_energy.get("energy_peaks", [])
        scenes = visual_analysis.get("scenes", [])
        duration = metadata.get("duration_seconds", 0)

        analyzer = EngagementAnalyzer()
        return analyzer.analyze(
            transcription, text_overlays, energy_peaks, scenes, duration
        )

    def _synthesize_style(
        self,
        metadata: Dict,
        visual_analysis: Dict,
        motion_analysis: Dict,
        text_data: Dict,
        audio_analysis: Dict,
        structure_analysis: Dict,
        engagement_analysis: Dict
    ) -> Dict:
        """Sintetiza el estilo y genera recomendaciones."""
        from analyzers.style_synthesizer import StyleSynthesizer

        text_analysis = text_data.get("typography", {})

        synthesizer = StyleSynthesizer()
        return synthesizer.synthesize(
            metadata, visual_analysis, motion_analysis, text_analysis,
            audio_analysis, structure_analysis, engagement_analysis
        )

    def _save_results(self, result: Dict):
        """Guarda los resultados en archivos JSON."""
        # JSON completo
        output_file = self.output_dir / "adn_viral.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False, cls=NumpyEncoder)

        # JSON resumido para uso rápido
        summary = {
            "video_info": result.get("video_info", {}),
            "style_synthesis": result.get("style_synthesis", {}),
            "engagement_score": result.get("engagement_analysis", {}).get("engagement_score", 0),
            "viral_score": result.get("style_synthesis", {}).get("viral_score", {}),
            "transcription_text": result.get("transcription", {}).get("full_text", ""),
            "dominant_colors": result.get("visual_analysis", {}).get("dominant_colors", []),
            "structure_type": result.get("narrative_structure", {}).get("structure_type", "")
        }

        summary_file = self.output_dir / "adn_summary.json"
        with open(summary_file, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False, cls=NumpyEncoder)

        print(f"[ADN] Resultados guardados en {self.output_dir}")

    def cleanup(self):
        """Limpia archivos temporales."""
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir, ignore_errors=True)


def run_cli():
    """Ejecuta el extractor desde línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Extractor de ADN Viral - Analiza videos virales para replicar su estilo"
    )
    parser.add_argument("video", help="Ruta al video a analizar")
    parser.add_argument("-o", "--output", help="Directorio de salida")
    parser.add_argument("-m", "--model", default="base",
                       choices=["tiny", "base", "small", "medium"],
                       help="Modelo de Whisper (default: base)")
    parser.add_argument("-l", "--language", default="es",
                       help="Idioma para transcripción (default: es)")
    parser.add_argument("--fps", type=float, default=2.0,
                       help="Frames por segundo a extraer (default: 2)")
    parser.add_argument("--max-frames", type=int, default=500,
                       help="Máximo de frames (default: 500)")
    parser.add_argument("--keep-temp", action="store_true",
                       help="Mantener archivos temporales")

    args = parser.parse_args()

    print("=" * 60)
    print("EXTRACTOR DE ADN VIRAL")
    print("=" * 60)
    print(f"Video: {args.video}")
    print(f"Modelo Whisper: {args.model}")
    print(f"Idioma: {args.language}")
    print("=" * 60)

    try:
        extractor = ADNViralExtractor(args.video, args.output)
        result = extractor.extract(
            whisper_model=args.model,
            language=args.language,
            fps=args.fps,
            max_frames=args.max_frames
        )

        if not args.keep_temp:
            extractor.cleanup()

        # Mostrar resumen
        print("\n" + "=" * 60)
        print("RESUMEN DEL ANÁLISIS")
        print("=" * 60)

        viral_score = result.get("style_synthesis", {}).get("viral_score", {})
        print(f"Viral Score: {viral_score.get('score', 0)}/100 ({viral_score.get('rating', 'N/A')})")

        structure = result.get("narrative_structure", {})
        print(f"Estructura: {structure.get('structure_type', 'N/A')}")
        print(f"Pacing: {structure.get('pacing', {}).get('pacing_type', 'N/A')}")

        engagement = result.get("engagement_analysis", {})
        print(f"Engagement Score: {engagement.get('engagement_score', 0)}/100")
        print(f"Técnicas: {', '.join(engagement.get('techniques_used', []))}")

        colors = result.get("visual_analysis", {}).get("dominant_colors", [])
        if colors:
            print(f"Paleta: {', '.join(colors[:3])}")

        print("\n" + "=" * 60)
        print(f"Resultados guardados en: {extractor.output_dir}")
        print("=" * 60)

    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error durante el análisis: {e}")
        sys.exit(1)


if __name__ == "__main__":
    run_cli()
