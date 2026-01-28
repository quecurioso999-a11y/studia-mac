#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Funciones de utilidad para el Extractor de ADN Viral.
"""

from pathlib import Path
from typing import Tuple


def format_timestamp(seconds: float) -> str:
    """
    Convierte segundos a formato MM:SS.

    Args:
        seconds: Tiempo en segundos

    Returns:
        String con formato MM:SS
    """
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"


def format_duration(seconds: float) -> str:
    """
    Convierte segundos a formato legible.

    Args:
        seconds: Duración en segundos

    Returns:
        String como "1m 30s" o "45s"
    """
    if seconds < 60:
        return f"{int(seconds)}s"

    minutes = int(seconds // 60)
    secs = int(seconds % 60)

    if secs == 0:
        return f"{minutes}m"
    return f"{minutes}m {secs}s"


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """
    Convierte color hexadecimal a RGB.

    Args:
        hex_color: Color en formato "#RRGGBB" o "RRGGBB"

    Returns:
        Tupla (R, G, B) con valores 0-255
    """
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        raise ValueError(f"Color hex inválido: {hex_color}")

    return (
        int(hex_color[0:2], 16),
        int(hex_color[2:4], 16),
        int(hex_color[4:6], 16)
    )


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """
    Convierte RGB a hexadecimal.

    Args:
        r: Componente rojo (0-255)
        g: Componente verde (0-255)
        b: Componente azul (0-255)

    Returns:
        Color en formato "#RRGGBB"
    """
    return f"#{r:02x}{g:02x}{b:02x}"


def ensure_dir(path: str) -> Path:
    """
    Asegura que un directorio exista.

    Args:
        path: Ruta del directorio

    Returns:
        Path del directorio creado
    """
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def calculate_color_contrast(hex1: str, hex2: str) -> float:
    """
    Calcula el contraste entre dos colores (WCAG).

    Args:
        hex1: Primer color en hex
        hex2: Segundo color en hex

    Returns:
        Ratio de contraste (1-21)
    """
    def luminance(r, g, b):
        def adjust(c):
            c = c / 255
            return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        return 0.2126 * adjust(r) + 0.7152 * adjust(g) + 0.0722 * adjust(b)

    r1, g1, b1 = hex_to_rgb(hex1)
    r2, g2, b2 = hex_to_rgb(hex2)

    l1 = luminance(r1, g1, b1)
    l2 = luminance(r2, g2, b2)

    lighter = max(l1, l2)
    darker = min(l1, l2)

    return (lighter + 0.05) / (darker + 0.05)


def sanitize_filename(filename: str) -> str:
    """
    Sanitiza un nombre de archivo removiendo caracteres inválidos.

    Args:
        filename: Nombre original

    Returns:
        Nombre sanitizado
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, "_")
    return filename.strip()
