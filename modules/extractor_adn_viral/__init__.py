#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Extractor de ADN Viral
Analiza videos de referencia y extrae su "ADN" para replicar estilos.

Uso:
    from modules.extractor_adn_viral import ADNViralExtractor

    extractor = ADNViralExtractor("video.mp4")
    result = extractor.extract()

    # O usando la función de conveniencia:
    from modules.extractor_adn_viral import extract_viral_dna
    result = extract_viral_dna("video.mp4")
"""

from .main import ADNViralExtractor
from .gui import ADNViralGUI


def extract_viral_dna(video_path: str, **kwargs) -> dict:
    """
    Función de conveniencia para extraer ADN viral de un video.

    Args:
        video_path: Ruta al video a analizar
        **kwargs: Argumentos opcionales:
            - output_dir: Directorio de salida
            - whisper_model: Modelo de whisper (tiny, base, small, medium)
            - language: Idioma (es, en, etc.)
            - fps: Frames por segundo a extraer
            - max_frames: Máximo de frames

    Returns:
        Dict con el análisis completo del video
    """
    output_dir = kwargs.pop("output_dir", None)
    extractor = ADNViralExtractor(video_path, output_dir)
    result = extractor.extract(**kwargs)
    extractor.cleanup()
    return result


__version__ = "1.0.0"
__all__ = ["ADNViralExtractor", "ADNViralGUI", "extract_viral_dna"]
