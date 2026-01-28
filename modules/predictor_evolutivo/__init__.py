#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Predictor Evolutivo v3.0
Modulo que aprende de tus datos reales de shorts para mejorar predicciones.

NUEVO v3.0:
- Integración con módulo nicho_crossover
- Multiplicadores de saturación de nicho (JJK 5.2x, Naruto 0.9x, Boruto 0.6x)
- Detección de crossover externo (IA 10x, celebridades 5-8x)
- Factor de idioma (inglés 3.9x vs español 1.0x)
- 21 patrones validados con 1,313 shorts reales
"""

from .gui import PredictorEvolutivoGUI

__all__ = ["PredictorEvolutivoGUI"]
__version__ = "3.0.0"
