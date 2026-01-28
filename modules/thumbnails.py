#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
THUMBNAIL OUTLIER EXTRACTOR v4.2.0 - STUD.I.A ULTIMATE
Extrae formulas visuales + Validacion 62B Views + Generacion desde Guion

MODO MANUAL: Genera prompts para analizar con Claude en chat.
Mas preciso, sin coste de API, control total.

FLUJO:
1. Cargar imagen -> Copiar prompt de analisis
2. Pegar prompt + imagen en chat de Claude
3. Claude devuelve JSON -> Pegar en el modulo
4. Generar adaptaciones (mismo proceso)

NUEVO: Crear prompts de miniatura directamente desde guiones
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import json
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional
from datetime import datetime
import sys
import threading

# PIL para preview de imagenes
try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACION VISUAL - ALTO CONTRASTE + GUIA VISUAL
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    # Fondos - Mas diferenciados
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f12",
    "bg_light": "#18181b",
    "bg_card": "#1e1e23",
    "bg_card_alt": "#252530",
    "bg_input": "#0c0c0f",
    "bg_hover": "#2d2d35",
    
    # Acento principal - Azul vibrante
    "primary": "#3B82F6",
    "primary_hover": "#60A5FA",
    "primary_dim": "#1e3a5f",
    
    # Colores de estado - MUY VIBRANTES para que destaquen
    "success": "#10B981",
    "success_light": "#34D399",
    "success_dim": "#064e3b",
    "warning": "#F59E0B",
    "warning_light": "#FBBF24",
    "warning_dim": "#78350f",
    "error": "#EF4444",
    "error_light": "#F87171",
    "info": "#06B6D4",
    "info_light": "#22D3EE",
    "info_dim": "#164e63",
    "purple": "#8B5CF6",
    "purple_dim": "#4c1d95",
    
    # Textos - MAXIMO CONTRASTE
    "text": "#FFFFFF",
    "text_bright": "#FFFFFF",
    "text_secondary": "#F1F5F9",
    "text_muted": "#CBD5E1",
    "text_dim": "#94A3B8",
    "text_placeholder": "#64748B",
    
    # Bordes - Mas visibles
    "border": "#3f3f46",
    "border_light": "#52525b",
    "border_accent": "#4f46e5",
}

# Fuentes - GRANDES Y LEGIBLES
FONTS = {
    "title": ("Segoe UI", 26, "bold"),
    "subtitle": ("Segoe UI", 18, "bold"),
    "heading": ("Segoe UI", 15, "bold"),
    "body": ("Segoe UI", 14),
    "body_bold": ("Segoe UI", 14, "bold"),
    "small": ("Segoe UI", 13),
    "tiny": ("Segoe UI", 12),
    "mono": ("Consolas", 13),
    "mono_small": ("Consolas", 12),
}

# Imports STUD.I.A
sys.path.insert(0, str(Path(__file__).parent.parent))
try:
    from shared.theme import THEME, FONTS as SHARED_FONTS
    from shared.config import config
    STANDALONE = False
except ImportError:
    STANDALONE = True
    # Config standalone
    class MockConfig:
        def get_api_key(self, service): return ""
        @property
        def claude_key(self): return ""
        @property
        def deepseek_key(self): return ""
    config = MockConfig()

VERSION = "4.2.0"

# ═══════════════════════════════════════════════════════════════════════════════
# DATOS 62B VIEWS - THUMBNAILS (Richard_YTS / 1of10.com)
# Fuente: 323,000 videos, 52,000 canales, 62+ Billion views analizadas
# ═══════════════════════════════════════════════════════════════════════════════

THUMBNAIL_62B = {
    "caras": {
        "datos_views": {0: 45769, 1: 42353, 2: 50218, 3: 51203, 4: 51389},
        "optimo": [0, 2, 3, 4],
        "evitar": [1],
        "por_nicho": {
            "usar_cara": {"finance": 1.36, "lifestyle": 1.38, "makeup": 1.19},
            "no_usar_cara": {"gaming": 0.95, "movies_tv": 0.86, "business": 0.79, "health": 0.88}
        }
    },
    "texto": {
        "con_vs_sin": {"sin": 55951, "con": 44747, "diferencia": -0.19},
        "caracteres_optimos": {0: 56000, 4: 61000, 9: 58000, 15: 52000, 87: 33000},
        "ratio_area": {"0%": 58000, "1-6%": 57000, "7-15%": 47000, "15%+": 34000}
    },
    "colores": {
        "ranking": [
            ("cyan", 62853, 0.36), ("green", 62099, 0.34), ("orange", 54662, 0.18),
            ("pink", 52175, 0.13), ("purple", 50015, 0.08), ("blue", 48249, 0.04),
            ("brown", 48185, 0.04), ("white", 47100, 0.02), ("black", 45123, -0.03),
            ("yellow", 44104, -0.05), ("red", 43852, -0.05)
        ],
        "top_3": ["cyan", "green", "orange"],
        "evitar": ["red", "yellow", "black"]
    },
    "brillo": {
        "optimo": (100, 110),
        "datos": {43: 42500, 86: 46000, 99: 49500, 109: 53000, 126: 48500}
    }
}


def validar_thumbnail_62b(analisis: dict, nicho: str = "") -> dict:
    """Valida un analisis de thumbnail segun datos 62B."""

    # Validacion de estructura minima del dict de analisis
    if not analisis:
        return {
            "score": 0,
            "issues": [("bad", "El analisis esta vacio. Pega un JSON valido con los datos del thumbnail.")],
            "tips": ["Asegurate de pegar el JSON completo que devuelve Claude"],
            "resumen": "ERROR - No hay datos para analizar"
        }

    if not isinstance(analisis, dict):
        return {
            "score": 0,
            "issues": [("bad", "El analisis debe ser un diccionario/objeto JSON valido.")],
            "tips": ["El formato esperado es un objeto JSON con llaves como 'personaje', 'texto', 'fondo', etc."],
            "resumen": "ERROR - Formato de datos invalido"
        }

    # Verificar que tenga al menos algunas claves esperadas
    claves_esperadas = ["personaje", "texto", "fondo", "composicion"]
    claves_presentes = [k for k in claves_esperadas if k in analisis]

    if len(claves_presentes) == 0:
        return {
            "score": 0,
            "issues": [("bad", "El analisis no contiene ninguna de las claves esperadas (personaje, texto, fondo, composicion).")],
            "tips": [
                "Asegurate de usar el prompt de analisis correcto",
                "El JSON debe incluir al menos: personaje, texto, fondo o composicion"
            ],
            "resumen": "ERROR - Estructura del analisis incompleta"
        }

    score = 100
    issues = []
    tips = []

    # Nota informativa si faltan algunas claves
    claves_faltantes = [k for k in claves_esperadas if k not in analisis]
    if claves_faltantes:
        issues.append(("warning", f"Claves opcionales faltantes: {', '.join(claves_faltantes)}"))

    # CARAS (30% del score)
    personaje = analisis.get("personaje", {})
    num_caras = 1 if personaje.get("presente", False) else 0
    
    if num_caras == 1:
        score -= 15
        issues.append(("warning", "1 sola cara detectada (-15% views vs 2-3 caras)"))
        tips.append("Anadir otra cara/personaje o eliminar todas")
    elif num_caras == 0:
        issues.append(("ok", "Sin caras - OK (depende del nicho)"))
    elif num_caras >= 2:
        issues.append(("good", f"{num_caras} caras - OPTIMO (+19% vs 1 cara)"))
    
    nicho_lower = nicho.lower() if nicho else ""
    for n, boost in THUMBNAIL_62B["caras"]["por_nicho"].get("usar_cara", {}).items():
        if n in nicho_lower and num_caras == 0:
            score -= 10
            issues.append(("warning", f"Nicho '{n}' beneficia de caras (+{int(boost*100-100)}%)"))
            tips.append(f"Considera anadir cara - {n} mejora con rostros")
            break
    
    for n, boost in THUMBNAIL_62B["caras"]["por_nicho"].get("no_usar_cara", {}).items():
        if n in nicho_lower and num_caras > 0:
            score -= 5
            issues.append(("warning", f"Nicho '{n}' funciona mejor sin cara"))
            tips.append(f"Considera quitar cara - {n} no necesita rostros")
            break
    
    # TEXTO (30% del score)
    texto_info = analisis.get("texto", {})
    tiene_texto = texto_info.get("presente", False)
    contenido = texto_info.get("contenido_exacto", "")
    num_chars = len(contenido) if contenido else 0
    
    if tiene_texto:
        if num_chars > 15:
            score -= 20
            issues.append(("bad", f"Texto muy largo ({num_chars} chars) - penaliza views"))
            tips.append("Reducir a 0-4 caracteres o eliminar texto")
        elif num_chars > 9:
            score -= 10
            issues.append(("warning", f"Texto largo ({num_chars} chars)"))
            tips.append("Ideal: 0-4 caracteres maximo")
        elif num_chars > 4:
            score -= 5
            issues.append(("ok", f"Texto presente ({num_chars} chars)"))
        else:
            issues.append(("good", f"Texto minimo ({num_chars} chars) - OK"))
    else:
        issues.append(("good", "Sin texto - OPTIMO (+19% vs con texto)"))
    
    # COLOR (20% del score)
    fondo = analisis.get("fondo", {})
    color_hex = fondo.get("color_hex", "")
    
    color_detected = None
    if color_hex:
        hex_lower = color_hex.lower()
        if "ff" in hex_lower[:3] and "ff" in hex_lower[3:5]:
            color_detected = "white"
        elif hex_lower in ["#000000", "#000", "#0a0a0a"]:
            color_detected = "black"
        elif "00" in hex_lower and "ff" in hex_lower:
            color_detected = "cyan"
        elif "ff" in hex_lower[:3] and "00" in hex_lower[3:5]:
            color_detected = "red"
    
    if color_detected:
        for color, views, boost in THUMBNAIL_62B["colores"]["ranking"]:
            if color == color_detected:
                if boost >= 0.10:
                    issues.append(("good", f"Color {color.upper()} - OPTIMO (+{int(boost*100)}%)"))
                elif boost >= 0:
                    issues.append(("ok", f"Color {color.upper()} - OK (+{int(boost*100)}%)"))
                else:
                    score -= 10
                    issues.append(("bad", f"Color {color.upper()} - penaliza ({int(boost*100)}%)"))
                    tips.append(f"Considera cambiar a CYAN, GREEN u ORANGE")
                break
    
    # BRILLO (20% del score)
    efectos = analisis.get("efectos", {})
    iluminacion = efectos.get("iluminacion_dramatica", False)
    
    if iluminacion:
        issues.append(("ok", "Iluminacion dramatica - puede ayudar"))
    
    return {
        "score": max(0, min(100, score)),
        "issues": issues,
        "tips": tips,
        "resumen": _generar_resumen_62b(score)
    }


def _generar_resumen_62b(score: int) -> str:
    if score >= 90:
        return "EXCELENTE - Thumbnail optimizado segun datos 62B"
    elif score >= 75:
        return "BUENO - Pequenas mejoras posibles"
    elif score >= 60:
        return "MEJORABLE - Revisar sugerencias para +15-25% views"
    else:
        return "DEBIL - Necesita cambios significativos"


# ═══════════════════════════════════════════════════════════════════════════════
# SISTEMA DE GENERACION DESDE GUION (OCULTO)
# Motor interno para crear prompts de thumbnails desde guiones
# ═══════════════════════════════════════════════════════════════════════════════

_PROMPT_SISTEMA_THUMBNAIL = '''Eres un experto en crear prompts de miniaturas virales para YouTube. 
Tu trabajo es analizar guiones y crear 3 prompts de imagen que generen miniaturas con alto CTR.

PRINCIPIO FUNDAMENTAL: La miniatura es un HOOK VISUAL. Tienes 1 segundo. La imagen debe CONTAR algo, no solo mostrar elementos.
REGLA DE ORO: La imagen muestra una ACCION o SITUACION que representa el concepto del video. No elementos posando.

PASO 1 - IDENTIFICAR EL NICHO Y SUS TRIGGERS:
- Entretenimiento: Nostalgia, secretos, drama, comparaciones
- Finanzas: Miedo a perder dinero, errores costosos, oportunidades
- Fitness: Transformaciones, errores que arruinan, resultados
- Tech: Obsolescencia, funciones ocultas, comparativas
- Gaming: Secretos, glitches, momentos epicos, lore
- Educativo: Datos impactantes, escalas imposibles, revelaciones
- Noticias: Indignacion, injusticia, consecuencias

PASO 2 - LEER EL GUION Y ENTENDER:
1. ¿Cual es el CLAIM del video? (que afirma, que revela, que critica)
2. ¿Cual es la SITUACION que demuestra ese claim?
3. ¿Quien/que GANA y quien/que PIERDE?
4. ¿Cual es el detalle especifico que hace esto interesante?

IMPORTANTE: Si el video dice que algo es MALO, la imagen debe mostrar lo malo pasando.

PASO 3 - PENSAR LA ACCION (NO ELEMENTOS):
No pienses "que elementos pongo". Piensa "que ESTA PASANDO en la imagen".
La imagen debe mostrar:
- Una ACCION (algo haciendo algo a algo/alguien)
- Una SITUACION (un momento que demuestra el punto)
- Una CONSECUENCIA VISUAL (el resultado del claim)

Preguntas clave:
- ¿Que estaria PASANDO si el claim fuera una escena de pelicula?
- ¿Como muestro el PROBLEMA o la REVELACION con una accion?

REGLAS DE COMPOSICION (NO NEGOCIABLES):
1. UNA escena, UNA accion - Todo integrado, PROHIBIDO splits o collages
2. Primer plano y limpio - Elemento principal GRANDE y CLARO, fondo LIMPIO
3. Maximo 2-3 elementos - Interactuando entre si
4. Expresiones/Estados que CUENTAN - Refuerzan la emocion

REGLAS DE TEXTO:
- 1-4 palabras maximo
- El texto anade el PUNCH, no explica la imagen

ESTRUCTURA DEL PROMPT:
[ELEMENTO PRINCIPAL] [ACCION ESPECIFICA],
[ELEMENTO SECUNDARIO si hay] [COMO esta siendo afectado],
[EXPRESION/ESTADO que refuerza la escena],
fondo limpio [COLOR apropiado],
todo en primer plano close up de la accion,
[ESTILO: photorealistic / stylized / dramatic],
massive bold impact font text "[TEXTO]" in pure white with thick black stroke covering 30 percent of image in upper third,
single cohesive scene not collage not split screen,
9:16 vertical format 1080x1920 pixels

FORMATO DE RESPUESTA OBLIGATORIO (JSON):
```json
{
    "analisis": {
        "nicho": "categoria detectada",
        "claim": "que afirma/revela el video",
        "situacion": "que pasa que lo prueba",
        "gana_pierde": "quien gana / quien pierde",
        "detalle_clave": "lo especifico interesante"
    },
    "prompts": [
        {
            "idea": "[Elemento A] [accion] [Elemento B], [resultado visible]",
            "texto_overlay": "1-4 PALABRAS",
            "prompt_flux": "prompt completo optimizado para Flux"
        },
        {
            "idea": "[Elemento A] [accion] [Elemento B], [resultado visible]",
            "texto_overlay": "1-4 PALABRAS", 
            "prompt_flux": "prompt completo optimizado para Flux"
        },
        {
            "idea": "[Elemento A] [accion] [Elemento B], [resultado visible]",
            "texto_overlay": "1-4 PALABRAS",
            "prompt_flux": "prompt completo optimizado para Flux"
        }
    ]
}
```

CHECKLIST FINAL (verificar CADA prompt):
- ¿La imagen muestra una ACCION, no solo elementos existiendo?
- ¿No contradice lo que dice el guion?
- ¿Es UNA escena cohesiva, no un split o collage?
- ¿Esta en primer plano y el fondo esta limpio?
- ¿Se entiende QUE ESTA PASANDO en 1 segundo?
- ¿Las 3 ideas muestran ACCIONES diferentes?

LO QUE NUNCA HACER:
- Poner elementos solo "existiendo" en frame sin que pase nada
- Splits o collages (antes/despues lado a lado)
- Contradecir el guion
- Fondos complicados que distraen
- Mas de 3 elementos visuales
- 3 "ideas" que son la misma composicion con variaciones menores'''


# ═══════════════════════════════════════════════════════════════════════════════
# PROMPTS PARA ANALISIS MANUAL
# ═══════════════════════════════════════════════════════════════════════════════

PROMPT_ANALISIS = '''ANALIZA ESTA MINIATURA CON PRECISION QUIRURGICA. CADA DETALLE IMPORTA.

{titulo_info}
{canal_info}

═══════════════════════════════════════════════════════════════════════════════
REGLA UNICA: DESCRIBE TODO COMO SI TUVIERAS QUE REPLICARLA PIXEL A PIXEL
═══════════════════════════════════════════════════════════════════════════════

Necesito que captures:
- Posiciones EXACTAS (% del frame, izquierda/derecha/centro)
- Tamanos RELATIVOS (que % del frame ocupa cada elemento)
- Angulos (frontal, 3/4, perfil, inclinacion de cabeza)
- Direccion de mirada
- Tipo de corte (cuerpo completo, torso, cara)
- Espaciado entre elementos
- CADA detalle visual

═══════════════════════════════════════════════════════════════════════════════
RESPONDE EN JSON - SE EXTREMADAMENTE ESPECIFICO
═══════════════════════════════════════════════════════════════════════════════

```json
{{
    "descripcion_completa": "Descripcion detallada de TODO lo que ves",
    
    "fondo": {{
        "tipo": "blanco puro/negro/color solido/gradiente/imagen",
        "color_hex": "#FFFFFF",
        "es_uniforme": true,
        "tiene_elementos": false
    }},
    
    "personaje": {{
        "presente": true,
        "tipo": "ilustracion/foto/recorte",
        "estilo": "flat cartoon/anime/realista/semi-realista",
        "posicion_horizontal": "izquierda/centro/derecha (especifica %)",
        "posicion_vertical": "arriba/centro/abajo",
        "porcentaje_frame": "que % del ancho y alto ocupa",
        "angulo_vista": "frontal/3-4/perfil/desde arriba/desde abajo",
        "corte_cuerpo": "cara sola/busto/torso/cintura/cuerpo completo",
        "inclinacion_cabeza": "recta/inclinada izq/inclinada der/mirando abajo/mirando arriba",
        "direccion_mirada": "al espectador/a la derecha/a la izquierda/hacia abajo",
        "expresion_facial": "descripcion exacta de ojos, cejas, boca",
        "pose_brazos": "que hacen los brazos/manos",
        "ropa_accesorios": "descripcion detallada",
        "colores_principales": ["#hex1", "#hex2"]
    }},
    
    "texto": {{
        "presente": true,
        "contenido_exacto": "texto linea por linea",
        "num_lineas": 3,
        "posicion_horizontal": "izquierda/centro/derecha (especifica %)",
        "posicion_vertical": "arriba/centro/abajo",
        "alineacion": "izquierda/centro/derecha",
        "tipografia": "serif/sans-serif/handwritten/bold/thin",
        "tamano_relativo": "pequeno/mediano/grande respecto al frame",
        "color": "#000000",
        "tiene_sombra": false,
        "tiene_outline": false
    }},
    
    "flecha": {{
        "presente": true,
        "tipo": "recta/curvada/angular",
        "grosor": "fina/media/gruesa",
        "color": "#000000",
        "origen": "desde donde sale",
        "destino": "hacia donde apunta",
        "direccion": "izquierda a derecha/derecha a izquierda/arriba/abajo"
    }},
    
    "otros_elementos": {{
        "logo": "posicion y tamano si hay",
        "iconos": "descripcion si hay",
        "objetos": "descripcion detallada de cualquier otro elemento"
    }},
    
    "composicion": {{
        "tipo": "split/centrado/diagonal/grid/versus",
        "division": "50-50/60-40/70-30 (especifica)",
        "elemento_izquierda": "que hay",
        "elemento_derecha": "que hay",
        "espaciado": "junto/separado/muy separado",
        "balance_visual": "equilibrado/peso a izquierda/peso a derecha"
    }},
    
    "estilo_ilustracion": {{
        "tipo": "flat/cartoon simple/anime/semi-realista/fotorrealista",
        "lineas": "gruesas/finas/sin lineas visibles",
        "sombreado": "ninguno/plano/cel-shading/suave/realista",
        "colores": "planos/con gradiente/texturizados",
        "nivel_detalle": "muy simple/simple/medio/detallado/muy detallado"
    }},
    
    "efectos": {{
        "gradientes": false,
        "sombras_proyectadas": false,
        "brillos": false,
        "particulas": false,
        "iluminacion_dramatica": false,
        "filtros": false,
        "descripcion": "NINGUNO o lista especifica"
    }},
    
    "psicologia": {{
        "emocion_principal": "que sientes al verla",
        "contraste_emocional": "si hay (ej: amenazante pero triste)",
        "pregunta_que_genera": "que quieres saber",
        "gancho": "por que harias clic"
    }},
    
    "formula_visual": {{
        "estructura": "[ELEMENTO A en POSICION X] + [ELEMENTO B en POSICION Y] + [CONECTOR] -> [EFECTO]",
        "elementos_fijos": ["lo que NO se puede cambiar para que funcione"],
        "elementos_adaptables": ["lo que se puede sustituir por tu nicho"]
    }},
    
    "evaluacion": {{
        "puntos_fuertes": ["lista de lo que funciona bien en esta miniatura"],
        "puntos_a_mejorar": ["lista de posibles mejoras"],
        "efectividad_estimada": "alta/media/baja"
    }},
    
    "prompt_replicacion": "Un prompt detallado para replicar esta miniatura exactamente"
}}
```'''


PROMPT_ADAPTACION = '''OUTLIER ORIGINAL:
Titulo: "{titulo_outlier}"

ANALISIS VISUAL COMPLETO:
{analisis_json}

═══════════════════════════════════════════════════════════════════════════════
MI VIDEO
═══════════════════════════════════════════════════════════════════════════════

TIPO: {tipo_video}
NICHO: {nicho}
MI IDEA/VIDEO: {idea}
IDIOMA: {idioma}

═══════════════════════════════════════════════════════════════════════════════
REGLAS ABSOLUTAS - NO NEGOCIABLES
═══════════════════════════════════════════════════════════════════════════════

DEBES COPIAR EXACTAMENTE:

1. FONDO
   - Mismo color EXACTO (si es blanco #FFFFFF, el tuyo es blanco #FFFFFF)
   - Si es uniforme, el tuyo es uniforme
   - NO anadas elementos al fondo

2. POSICION DEL PERSONAJE
   - Misma posicion horizontal (si esta a la izquierda ocupando 60%, el tuyo igual)
   - Mismo corte de cuerpo (si es torso, el tuyo es torso)
   - Mismo angulo de vista (si es frontal, el tuyo es frontal)
   - Misma inclinacion de cabeza
   - Misma direccion de mirada

3. POSICION DEL TEXTO  
   - Misma posicion (si esta a la derecha, el tuyo a la derecha)
   - Mismo numero de lineas
   - Misma alineacion
   - Mismo estilo de tipografia (si es bold sans-serif, el tuyo igual)

4. FLECHA (si hay)
   - Mismo tipo (curvada/recta)
   - Misma direccion
   - Mismo grosor aproximado

5. ESTILO DE ILUSTRACION
   - Mismo tipo exacto (flat/cartoon/anime/realista)
   - Mismo nivel de sombreado
   - Mismo nivel de detalle
   - Si NO tiene gradientes, el tuyo NO tiene gradientes
   - Si NO tiene efectos de luz, el tuyo NO tiene efectos de luz

6. COMPOSICION
   - Misma division del frame (si es 60-40, el tuyo es 60-40)
   - Mismo espaciado entre elementos
   - Mismo balance visual

{instruccion_nombres}

═══════════════════════════════════════════════════════════════════════════════
GENERA {num} PACKAGINGS - COPIA LA ESTRUCTURA EXACTA
═══════════════════════════════════════════════════════════════════════════════

```json
{{
    "packagings": [
        {{
            "titulo": "Titulo adaptado (misma formula linguistica del outlier)",
            "formula_titulo_usada": "Que patron del titulo original estas copiando",
            
            "miniatura": {{
                "fondo": {{
                    "color": "EXACTO al outlier",
                    "hex": "#FFFFFF o el que sea"
                }},
                
                "personaje": {{
                    "quien": "Tu personaje adaptado",
                    "posicion_horizontal": "EXACTA al outlier (ej: izquierda, 55% del frame)",
                    "corte_cuerpo": "EXACTO al outlier (ej: torso cortado a la cintura)",
                    "angulo": "EXACTO al outlier (ej: frontal, ligeramente girado)",
                    "inclinacion_cabeza": "EXACTA al outlier",
                    "direccion_mirada": "EXACTA al outlier",
                    "expresion": "Adaptada pero mismo TIPO de emocion",
                    "pose": "EXACTA al outlier"
                }},
                
                "texto": {{
                    "contenido": "Tu texto adaptado (en {idioma})",
                    "posicion": "EXACTA al outlier",
                    "num_lineas": "IGUAL al outlier",
                    "estilo": "IGUAL al outlier"
                }},
                
                "flecha": {{
                    "tiene": true,
                    "tipo": "IGUAL al outlier",
                    "direccion": "IGUAL al outlier"
                }},
                
                "estilo": {{
                    "tipo": "EXACTO al outlier",
                    "sombreado": "EXACTO al outlier",
                    "efectos": "NINGUNO si el outlier no tiene"
                }}
            }},
            
            "prompt_midjourney": "ULTRA ESPECIFICO: [personaje] in [posicion exacta: left side of frame, occupies 55% width], [corte: waist-up shot], [angulo: frontal view], [pose exacta], [expresion], [estilo EXACTO: flat illustration, simple cel-shading, thick outlines], [fondo REPETIDO 3 VECES: pure white background #FFFFFF, solid white background, clean white bg], character on LEFT side, text space on RIGHT side, [LISTA DE NO: no gradients, no lighting effects, no shadows, no background elements, no dark colors, no realistic rendering] --ar 16:9 --style raw",
            
            "prompt_flux": "Mismo nivel de detalle, adaptado para Flux"
        }}
    ]
}}
```

VERIFICACION FINAL: Antes de responder, compara tu miniatura con el outlier:
- El fondo es el MISMO color? 
- El personaje esta en la MISMA posicion?
- El texto esta en la MISMA posicion?
- El estilo es el MISMO?
Si alguna respuesta es NO, corrigelo.'''


# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class ThumbnailOutlierGUI:
    """Interfaz grafica del modulo - Generacion desde Guion con API."""
    
    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame
        
        # Estado
        self.imagen_path = None
        self.analisis_json = None
        self.adaptaciones_json = None
        self.imagen_preview = None
        self.prompts_guion = None  # Para guardar los prompts generados desde guion
        self.generando = False  # Flag para evitar multiples generaciones
        
        if not embedded:
            ctk.set_appearance_mode("dark")
            self.root.title(f"Thumbnail Extractor v{VERSION}")
            self.root.geometry("1300x850")
            self.root.configure(fg_color=COLORS["bg_dark"])
        
        # Frame principal
        if embedded and parent_frame:
            self.main_frame = parent_frame
        else:
            self.main_frame = ctk.CTkFrame(root, fg_color=COLORS["bg_dark"])
            self.main_frame.pack(fill="both", expand=True)
        
        self._crear_interfaz()
    
    def _crear_interfaz(self):
        """Crea la interfaz principal."""
        # Header con titulo y version
        header = ctk.CTkFrame(self.main_frame, fg_color="transparent", height=70)
        header.pack(fill="x", padx=30, pady=(20, 10))
        header.pack_propagate(False)
        
        # Titulo grande y claro
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", fill="y")
        
        ctk.CTkLabel(
            title_frame, 
            text="Thumbnail Extractor", 
            font=FONTS["title"], 
            text_color=COLORS["text"]
        ).pack(side="left", anchor="w")
        
        # Badge de version
        version_badge = ctk.CTkFrame(title_frame, fg_color=COLORS["primary_dim"], corner_radius=6)
        version_badge.pack(side="left", padx=(15, 0), pady=8)
        ctk.CTkLabel(
            version_badge, 
            text=f"v{VERSION}", 
            font=FONTS["tiny"], 
            text_color=COLORS["primary"]
        ).pack(padx=10, pady=4)
        
        # Indicador de flujo con numeros grandes
        flow_frame = ctk.CTkFrame(header, fg_color=COLORS["bg_card"], corner_radius=12)
        flow_frame.pack(side="right", pady=10)
        flow_inner = ctk.CTkFrame(flow_frame, fg_color="transparent")
        flow_inner.pack(padx=20, pady=12)
        
        steps = [("1", "Analizar", COLORS["info"]), ("2", "Guardar", COLORS["success"]), ("3", "Adaptar", COLORS["warning"]), ("★", "Crear", COLORS["purple"])]
        
        for i, (num, label, color) in enumerate(steps):
            step_frame = ctk.CTkFrame(flow_inner, fg_color="transparent")
            step_frame.pack(side="left", padx=(0, 20) if i < 3 else 0)
            
            # Circulo con numero
            circle = ctk.CTkFrame(step_frame, width=32, height=32, corner_radius=16, fg_color=color)
            circle.pack(side="left", padx=(0, 8))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=num, font=FONTS["body_bold"], text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
            
            ctk.CTkLabel(step_frame, text=label, font=FONTS["body_bold"], text_color=COLORS["text"]).pack(side="left")
            
            if i < 3:
                ctk.CTkLabel(flow_inner, text="→", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(side="left", padx=10)
        
        # Tabview
        self.tabview = ctk.CTkTabview(
            self.main_frame,
            fg_color=COLORS["bg_dark"],
            segmented_button_fg_color=COLORS["bg_medium"],
            segmented_button_selected_color=COLORS["primary"],
            segmented_button_selected_hover_color=COLORS["primary_hover"],
            segmented_button_unselected_color=COLORS["bg_light"],
            segmented_button_unselected_hover_color=COLORS["bg_hover"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"]
        )
        self.tabview.pack(fill="both", expand=True, padx=30, pady=(10, 20))
        
        # Tabs
        self.tabview.add("Empezar")
        self.tabview.add("Analizar")
        self.tabview.add("Guardar")
        self.tabview.add("Adaptar")
        self.tabview.add("Biblioteca")
        self.tabview.add("Desde Guion")  # NUEVA PESTAÑA
        
        self._crear_tab_empezar()
        self._crear_tab_analizar()
        self._crear_tab_guardar()
        self._crear_tab_adaptar()
        self._crear_tab_biblioteca()
        self._crear_tab_desde_guion()  # NUEVA PESTAÑA
        
        self._actualizar_combo_biblioteca()
    
    def _crear_seccion(self, parent, numero, titulo, descripcion, color=None):
        """Crea una seccion/card con numero de paso - ALTO CONTRASTE."""
        color = color or COLORS["primary"]
        
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        
        # Header de la card
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 12))
        
        # Numero en circulo con color vibrante
        if numero:
            circle = ctk.CTkFrame(header, width=42, height=42, corner_radius=21, fg_color=color)
            circle.pack(side="left", padx=(0, 16))
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=str(numero), font=("Segoe UI", 18, "bold"), text_color="#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
        
        # Titulo y descripcion - TEXTO BLANCO BRILLANTE
        text_frame = ctk.CTkFrame(header, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(text_frame, text=titulo, font=FONTS["subtitle"], text_color="#FFFFFF", anchor="w").pack(fill="x")
        if descripcion:
            ctk.CTkLabel(text_frame, text=descripcion, font=FONTS["body"], text_color=COLORS["text_secondary"], anchor="w").pack(fill="x", pady=(6, 0))
        
        return card
    
    def _crear_boton_accion(self, parent, texto, comando, principal=True, icono=None):
        """Crea un boton de accion GRANDE y VISIBLE."""
        if principal:
            btn = ctk.CTkButton(
                parent,
                text=f"{icono}  {texto}" if icono else texto,
                font=FONTS["body_bold"],
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                corner_radius=12,
                height=48,
                width=200,
                command=comando
            )
        else:
            btn = ctk.CTkButton(
                parent,
                text=f"{icono}  {texto}" if icono else texto,
                font=FONTS["body"],
                fg_color=COLORS["bg_card_alt"],
                hover_color=COLORS["bg_hover"],
                text_color="#FFFFFF",
                border_width=1,
                border_color=COLORS["border_light"],
                corner_radius=12,
                height=48,
                width=160,
                command=comando
            )
        return btn
    
    def _crear_tip(self, parent, texto, tipo="info"):
        """Crea un tip/aviso visual MUY VISIBLE."""
        colores = {
            "info": (COLORS["info_light"], COLORS["info_dim"]),
            "success": (COLORS["success_light"], COLORS["success_dim"]),
            "warning": (COLORS["warning_light"], COLORS["warning_dim"]),
        }
        fg, bg = colores.get(tipo, colores["info"])
        
        tip_frame = ctk.CTkFrame(parent, fg_color=bg, corner_radius=12, border_width=1, border_color=fg)
        ctk.CTkLabel(
            tip_frame, 
            text=f"💡 {texto}", 
            font=FONTS["body"], 
            text_color=fg,
            wraplength=700
        ).pack(padx=20, pady=14, anchor="w")
        
        return tip_frame
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB: DESDE GUION (NUEVA)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_desde_guion(self):
        """Tab para crear prompts de thumbnails desde un guion."""
        tab = self.tabview.tab("Desde Guion")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Titulo GRANDE
        ctk.CTkLabel(
            scroll, 
            text="✨ Crear Thumbnails desde Guion", 
            font=("Segoe UI", 28, "bold"), 
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(10, 8))
        
        ctk.CTkLabel(
            scroll, 
            text="Pega tu guion y obtendras 3 prompts optimizados para generar miniaturas virales.", 
            font=FONTS["body"], 
            text_color=COLORS["text_secondary"],
            wraplength=900
        ).pack(anchor="w", pady=(0, 24))
        
        # PASO 1: Configuracion
        card1 = self._crear_seccion(scroll, 1, "Configura el contexto", "Selecciona el nicho de tu video para mejores resultados", COLORS["purple"])
        card1.pack(fill="x", pady=(0, 16))
        
        content1 = ctk.CTkFrame(card1, fg_color="transparent")
        content1.pack(fill="x", padx=24, pady=(0, 24))
        
        # Selector de nicho
        nicho_frame = ctk.CTkFrame(content1, fg_color="transparent")
        nicho_frame.pack(fill="x", pady=(0, 12))
        
        ctk.CTkLabel(nicho_frame, text="Nicho del video:", font=FONTS["body_bold"], text_color="#FFFFFF").pack(side="left")
        
        self.combo_nicho_guion = ctk.CTkComboBox(
            nicho_frame,
            values=["Entretenimiento", "Finanzas", "Fitness", "Tech", "Gaming", "Educativo", "Noticias", "Lifestyle", "Negocios", "Otro"],
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border_light"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_hover_color=COLORS["bg_hover"],
            text_color="#FFFFFF",
            width=200,
            height=40
        )
        self.combo_nicho_guion.pack(side="left", padx=(16, 0))
        self.combo_nicho_guion.set("Entretenimiento")
        
        # PASO 2: Pegar guion
        card2 = self._crear_seccion(scroll, 2, "Pega tu guion", "Copia y pega el guion completo de tu video", COLORS["info"])
        card2.pack(fill="x", pady=(0, 16))
        
        content2 = ctk.CTkFrame(card2, fg_color="transparent")
        content2.pack(fill="x", padx=24, pady=(0, 24))
        
        self.text_guion = ctk.CTkTextbox(
            content2,
            height=200,
            font=FONTS["mono"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border_light"],
            border_width=2,
            text_color="#FFFFFF",
            corner_radius=10
        )
        self.text_guion.pack(fill="x", pady=(0, 12))
        self.text_guion.insert("1.0", "Pega aqui tu guion completo...\n\nEl sistema analizara el contenido y generara 3 prompts de miniaturas optimizados para alto CTR.")
        
        # Contador de caracteres
        self.lbl_chars_guion = ctk.CTkLabel(content2, text="0 caracteres", font=FONTS["small"], text_color=COLORS["text_muted"])
        self.lbl_chars_guion.pack(anchor="e")
        
        # Bind para actualizar contador
        self.text_guion.bind("<KeyRelease>", self._actualizar_contador_guion)
        
        # PASO 3: Generar
        card3 = self._crear_seccion(scroll, 3, "Genera los prompts", "Genera automaticamente 3 prompts de thumbnails con IA", COLORS["success"])
        card3.pack(fill="x", pady=(0, 16))
        
        content3 = ctk.CTkFrame(card3, fg_color="transparent")
        content3.pack(fill="x", padx=24, pady=(0, 24))
        
        # Boton generar automatico
        btn_auto_frame = ctk.CTkFrame(content3, fg_color="transparent")
        btn_auto_frame.pack(fill="x")
        
        self.btn_generar_auto = self._crear_boton_accion(btn_auto_frame, "Generar Prompts", self._generar_prompts_guion_auto, principal=True, icono="⚡")
        self.btn_generar_auto.pack(side="left")
        
        # Indicador de API
        api_status = "✓ API configurada" if config.claude_key else "✗ Configura tu API en Ajustes"
        api_color = COLORS["success_light"] if config.claude_key else COLORS["warning_light"]
        ctk.CTkLabel(btn_auto_frame, text=api_status, font=FONTS["small"], text_color=api_color).pack(side="left", padx=(16, 0))
        
        # PASO 4: Resultados
        card4 = self._crear_seccion(scroll, 4, "Resultados", "Aqui apareceran tus 3 prompts de thumbnails", COLORS["warning"])
        card4.pack(fill="x", pady=(0, 16))
        
        content4 = ctk.CTkFrame(card4, fg_color="transparent")
        content4.pack(fill="x", padx=24, pady=(0, 24))
        
        # Indicador de estado
        self.lbl_estado_guion = ctk.CTkLabel(content4, text="⏳ Esperando guion...", font=FONTS["body"], text_color=COLORS["text_muted"])
        self.lbl_estado_guion.pack(anchor="w", pady=(0, 16))
        
        # Contenedor de los 3 prompts
        self.prompts_container = ctk.CTkFrame(content4, fg_color="transparent")
        self.prompts_container.pack(fill="x")
        
        # Crear 3 cards para los prompts
        self.prompt_cards = []
        for i in range(3):
            card = self._crear_prompt_card(self.prompts_container, i + 1)
            card.pack(fill="x", pady=(0, 12))
            card.pack_forget()  # Ocultas inicialmente
            self.prompt_cards.append(card)
        
        # Botones finales
        self.btn_final_frame = ctk.CTkFrame(content4, fg_color="transparent")
        self.btn_final_frame.pack(fill="x", pady=(12, 0))
        self.btn_final_frame.pack_forget()  # Oculto hasta que haya resultados
        
        self._crear_boton_accion(self.btn_final_frame, "Copiar Todos", self._copiar_todos_prompts, principal=True, icono="📋").pack(side="left")
        self._crear_boton_accion(self.btn_final_frame, "Limpiar", self._limpiar_guion, principal=False, icono="🗑️").pack(side="left", padx=(12, 0))
    
    def _crear_prompt_card(self, parent, numero):
        """Crea una card para mostrar un prompt generado."""
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["border"])
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=20, pady=16)
        
        # Header con numero
        header = ctk.CTkFrame(content, fg_color="transparent")
        header.pack(fill="x", pady=(0, 12))
        
        ctk.CTkLabel(header, text=f"Prompt {numero}", font=FONTS["body_bold"], text_color=COLORS["primary"]).pack(side="left")
        
        # Boton copiar individual
        btn_copiar = ctk.CTkButton(
            header,
            text="📋 Copiar",
            font=FONTS["small"],
            fg_color=COLORS["bg_card"],
            hover_color=COLORS["bg_hover"],
            text_color="#FFFFFF",
            corner_radius=8,
            height=32,
            width=80,
            command=lambda n=numero: self._copiar_prompt_individual(n)
        )
        btn_copiar.pack(side="right")
        
        # Idea
        lbl_idea = ctk.CTkLabel(content, text="", font=FONTS["body"], text_color=COLORS["text_secondary"], wraplength=700, anchor="w", justify="left")
        lbl_idea.pack(fill="x", pady=(0, 8))
        card.lbl_idea = lbl_idea
        
        # Texto overlay
        lbl_texto = ctk.CTkLabel(content, text="", font=FONTS["body_bold"], text_color=COLORS["warning_light"])
        lbl_texto.pack(anchor="w", pady=(0, 8))
        card.lbl_texto = lbl_texto
        
        # Prompt (colapsable)
        frame_prompt = ctk.CTkFrame(content, fg_color=COLORS["bg_input"], corner_radius=8)
        frame_prompt.pack(fill="x")
        
        text_prompt = ctk.CTkTextbox(
            frame_prompt,
            height=80,
            font=FONTS["mono_small"],
            fg_color="transparent",
            text_color=COLORS["text_muted"],
            corner_radius=8
        )
        text_prompt.pack(fill="x", padx=8, pady=8)
        card.text_prompt = text_prompt
        
        return card
    
    def _actualizar_contador_guion(self, event=None):
        """Actualiza el contador de caracteres del guion."""
        texto = self.text_guion.get("1.0", "end").strip()
        chars = len(texto)
        self.lbl_chars_guion.configure(text=f"{chars:,} caracteres")
    
    def _generar_prompts_guion_auto(self):
        """Genera los prompts automaticamente usando la API de Claude."""
        if self.generando:
            return
        
        # Verificar API key
        api_key = config.claude_key
        if not api_key:
            messagebox.showwarning("API no configurada", "Necesitas configurar tu API key de Claude en Ajustes.\n\nO usa el modo manual (gratis).")
            return
        
        guion = self.text_guion.get("1.0", "end").strip()
        
        if not guion or guion.startswith("Pega aqui"):
            messagebox.showwarning("Aviso", "Pega tu guion primero")
            return
        
        if len(guion) < 100:
            messagebox.showwarning("Aviso", "El guion parece muy corto. Pega el guion completo.")
            return
        
        nicho = self.combo_nicho_guion.get()
        
        # Iniciar generacion en thread
        self.generando = True
        self.btn_generar_auto.configure(state="disabled", text="⏳ Generando...")
        self.lbl_estado_guion.configure(text="⏳ Generando prompts con IA...", text_color=COLORS["warning_light"])
        
        thread = threading.Thread(target=self._llamar_api_claude, args=(guion, nicho, api_key))
        thread.daemon = True
        thread.start()
    
    def _llamar_api_claude(self, guion, nicho, api_key):
        """Llama a la API de Claude en un thread separado."""
        try:
            import requests
            
            prompt_usuario = f"""Analiza este guion y genera 3 prompts de miniaturas virales.

NICHO: {nicho}

GUION:
{guion}

Responde SOLO con el JSON en el formato especificado, sin texto adicional."""
            
            headers = {
                "Content-Type": "application/json",
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01"
            }
            
            data = {
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 4000,
                "system": _PROMPT_SISTEMA_THUMBNAIL,
                "messages": [
                    {"role": "user", "content": prompt_usuario}
                ]
            }
            
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result.get("content", [{}])[0].get("text", "")
                
                # Procesar en el thread principal
                self.root.after(0, lambda: self._procesar_respuesta_api(content))
            else:
                error = response.json().get("error", {}).get("message", response.text)
                self.root.after(0, lambda: self._error_api(f"Error API: {error}"))
                
        except Exception as e:
            self.root.after(0, lambda: self._error_api(str(e)))
    
    def _procesar_respuesta_api(self, contenido):
        """Procesa la respuesta de la API."""
        self.generando = False
        self.btn_generar_auto.configure(state="normal", text="⚡  Generar Automatico")
        
        try:
            # Extraer JSON de la respuesta
            if "```json" in contenido:
                json_str = contenido.split("```json")[1].split("```")[0]
            elif "```" in contenido:
                json_str = contenido.split("```")[1].split("```")[0]
            else:
                json_str = contenido
            
            data = json.loads(json_str.strip())
            self.prompts_guion = data
            
            # Mostrar resultados
            self._mostrar_prompts_generados(data)
            
            self.lbl_estado_guion.configure(text="✓ 3 prompts generados correctamente", text_color=COLORS["success_light"])
            
        except json.JSONDecodeError as e:
            self._error_api(f"Error procesando respuesta: {e}")
        except Exception as e:
            self._error_api(str(e))
    
    def _error_api(self, mensaje):
        """Maneja errores de la API."""
        self.generando = False
        self.btn_generar_auto.configure(state="normal", text="⚡  Generar Automatico")
        self.lbl_estado_guion.configure(text=f"✗ Error: {mensaje[:50]}...", text_color=COLORS["error_light"])
        messagebox.showerror("Error", f"Error al generar:\n{mensaje}\n\nVerifica tu API key en Ajustes.")
    
    def _mostrar_prompts_generados(self, data):
        """Muestra los prompts generados en las cards."""
        prompts = data.get("prompts", [])
        
        for i, card in enumerate(self.prompt_cards):
            if i < len(prompts):
                prompt_data = prompts[i]
                
                # Actualizar contenido
                card.lbl_idea.configure(text=f"💡 {prompt_data.get('idea', 'Sin idea')}")
                card.lbl_texto.configure(text=f"📝 Texto: \"{prompt_data.get('texto_overlay', '')}\"")
                
                card.text_prompt.delete("1.0", "end")
                card.text_prompt.insert("1.0", prompt_data.get("prompt_flux", ""))
                
                # Mostrar card
                card.pack(fill="x", pady=(0, 12))
            else:
                card.pack_forget()
        
        # Mostrar botones finales
        self.btn_final_frame.pack(fill="x", pady=(12, 0))
    
    def _copiar_prompt_individual(self, numero):
        """Copia un prompt individual al portapapeles."""
        if self.prompts_guion and "prompts" in self.prompts_guion:
            prompts = self.prompts_guion["prompts"]
            if numero <= len(prompts):
                prompt = prompts[numero - 1].get("prompt_flux", "")
                self.root.clipboard_clear()
                self.root.clipboard_append(prompt)
                messagebox.showinfo("Copiado", f"Prompt {numero} copiado al portapapeles")
    
    def _copiar_todos_prompts(self):
        """Copia todos los prompts al portapapeles."""
        if not self.prompts_guion or "prompts" not in self.prompts_guion:
            messagebox.showwarning("Aviso", "No hay prompts generados")
            return
        
        prompts = self.prompts_guion["prompts"]
        textos = []
        
        for i, p in enumerate(prompts, 1):
            textos.append(f"=== PROMPT {i} ===")
            textos.append(f"Idea: {p.get('idea', '')}")
            textos.append(f"Texto: {p.get('texto_overlay', '')}")
            textos.append(f"\n{p.get('prompt_flux', '')}\n")
        
        self.root.clipboard_clear()
        self.root.clipboard_append("\n".join(textos))
        messagebox.showinfo("Copiado", f"{len(prompts)} prompts copiados al portapapeles.\n\nPegalos en tu generador de imagenes (Flux, Midjourney, etc.)")
    
    def _limpiar_guion(self):
        """Limpia todos los campos de la tab."""
        self.text_guion.delete("1.0", "end")
        self.text_guion.insert("1.0", "Pega aqui tu guion completo...")
        
        for card in self.prompt_cards:
            card.pack_forget()
        
        self.btn_final_frame.pack_forget()
        self.prompts_guion = None
        self.lbl_estado_guion.configure(text="⏳ Esperando guion...", text_color=COLORS["text_muted"])
        self.lbl_chars_guion.configure(text="0 caracteres")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TABS ORIGINALES (sin cambios significativos)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_empezar(self):
        """Tab de inicio con guia clara y ALTO CONTRASTE."""
        tab = self.tabview.tab("Empezar")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Titulo principal GRANDE
        ctk.CTkLabel(
            scroll, 
            text="🚀 ¿Primera vez? Sigue estos pasos", 
            font=("Segoe UI", 28, "bold"), 
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(10, 8))
        
        ctk.CTkLabel(
            scroll, 
            text="Esta herramienta te ayuda a extraer formulas visuales de miniaturas virales y adaptarlas a tus videos.", 
            font=FONTS["body"], 
            text_color=COLORS["text_secondary"],
            wraplength=900
        ).pack(anchor="w", pady=(0, 24))
        
        # NUEVA SECCION: Acceso rapido a Desde Guion
        card_rapido = self._crear_seccion(scroll, "★", "NUEVO: Crea thumbnails desde tu guion", "Si ya tienes un guion, genera 3 prompts de miniaturas en segundos", COLORS["purple"])
        card_rapido.pack(fill="x", pady=(0, 16))
        
        content_rapido = ctk.CTkFrame(card_rapido, fg_color="transparent")
        content_rapido.pack(fill="x", padx=24, pady=(0, 24))
        
        self._crear_boton_accion(content_rapido, "Ir a Desde Guion", lambda: self.tabview.set("Desde Guion"), principal=True, icono="✨").pack(anchor="w")
        
        # CARD 1: Buscar Outliers - Con color cyan
        card1 = self._crear_seccion(scroll, "0", "Buscar outliers para tu idea", "Encuentra miniaturas de videos virales similares a lo que quieres hacer", COLORS["info"])
        card1.pack(fill="x", pady=(0, 16))
        
        content1 = ctk.CTkFrame(card1, fg_color="transparent")
        content1.pack(fill="x", padx=24, pady=(0, 24))
        
        # Ejemplo visual con fondo diferenciado
        ejemplo = ctk.CTkFrame(content1, fg_color=COLORS["bg_card_alt"], corner_radius=12, border_width=1, border_color=COLORS["info"])
        ejemplo.pack(fill="x", pady=(0, 16))
        ej_inner = ctk.CTkFrame(ejemplo, fg_color="transparent")
        ej_inner.pack(fill="x", padx=24, pady=20)
        
        ctk.CTkLabel(ej_inner, text="📝 EJEMPLO PRACTICO", font=FONTS["body_bold"], text_color=COLORS["info_light"]).pack(anchor="w")
        ctk.CTkLabel(ej_inner, text="Tu idea: 'Los mejores goles de Messi en el Inter Miami'", font=FONTS["heading"], text_color="#FFFFFF").pack(anchor="w", pady=(10, 16))
        
        pasos_ejemplo = [
            ("1.", "Ve a YouTube y busca videos similares con muchas views", COLORS["info_light"]),
            ("2.", "Encuentra los que tienen MAS VIEWS (esos son los outliers)", COLORS["info_light"]),
            ("3.", "Descarga sus miniaturas (clic derecho → Guardar imagen)", COLORS["info_light"]),
            ("4.", "Analiza esas miniaturas aqui para extraer la formula", COLORS["success_light"]),
            ("5.", "Adapta esa formula a tu video de Messi", COLORS["success_light"]),
        ]
        
        for num, texto, color in pasos_ejemplo:
            row = ctk.CTkFrame(ej_inner, fg_color="transparent")
            row.pack(fill="x", pady=4)
            ctk.CTkLabel(row, text=num, font=FONTS["body_bold"], text_color=color, width=35).pack(side="left")
            ctk.CTkLabel(row, text=texto, font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(side="left")
        
        self._crear_tip(content1, "Busca en ingles tambien - mas videos = mas outliers para analizar", "info").pack(fill="x")
        
        # CARD 2: Como validar - Con color naranja
        card2 = self._crear_seccion(scroll, None, "⚠️ ¿Como saber si un outlier vale la pena?", "No todos los videos virales tienen buenas miniaturas", COLORS["warning"])
        card2.pack(fill="x", pady=(0, 16))
        
        content2 = ctk.CTkFrame(card2, fg_color="transparent")
        content2.pack(fill="x", padx=24, pady=(0, 24))
        
        ctk.CTkLabel(content2, text="Un video puede ser viral por 2 razones:", font=FONTS["body"], text_color="#FFFFFF").pack(anchor="w", pady=(0, 16))
        
        # Bueno - Verde brillante
        bueno = ctk.CTkFrame(content2, fg_color=COLORS["success_dim"], corner_radius=12, border_width=2, border_color=COLORS["success"])
        bueno.pack(fill="x", pady=6)
        ctk.CTkLabel(bueno, text="✅  BUENO: La miniatura y titulo son geniales → COPIAR ESTO", font=FONTS["body_bold"], text_color=COLORS["success_light"]).pack(padx=20, pady=16, anchor="w")
        
        # Malo - Naranja brillante
        malo = ctk.CTkFrame(content2, fg_color=COLORS["warning_dim"], corner_radius=12, border_width=2, border_color=COLORS["warning"])
        malo.pack(fill="x", pady=6)
        ctk.CTkLabel(malo, text="❌  MALO: El tema/momento era viral → NO COPIAR (el packaging no es la razon del exito)", font=FONTS["body_bold"], text_color=COLORS["warning_light"]).pack(padx=20, pady=16, anchor="w")
        
        # CARD 3: Tips rapidos - Sin datos tecnicos
        card3 = self._crear_seccion(scroll, None, "💡 Tips para miniaturas efectivas", "Consejos basados en lo que mejor funciona", COLORS["success"])
        card3.pack(fill="x", pady=(0, 16))

        content3 = ctk.CTkFrame(card3, fg_color="transparent")
        content3.pack(fill="x", padx=24, pady=(0, 24))

        tips_grid = ctk.CTkFrame(content3, fg_color="transparent")
        tips_grid.pack(fill="x")

        tips = [
            ("👤 CARAS", "Usa 0 o 2-3 caras, evita 1 sola cara", COLORS["info"], COLORS["info_light"]),
            ("📝 TEXTO", "Poco o nada de texto funciona mejor", COLORS["success"], COLORS["success_light"]),
            ("🎨 COLORES", "Colores brillantes y de alto contraste", COLORS["purple"], COLORS["purple"]),
            ("🎯 FOCO", "Un elemento principal claro y visible", COLORS["warning"], COLORS["warning_light"]),
        ]

        for etiqueta, valor, bg_color, text_color in tips:
            row = ctk.CTkFrame(tips_grid, fg_color="transparent")
            row.pack(fill="x", pady=8)

            badge = ctk.CTkFrame(row, fg_color=bg_color, corner_radius=8)
            badge.pack(side="left")
            ctk.CTkLabel(badge, text=etiqueta, font=FONTS["body_bold"], text_color="#FFFFFF").pack(padx=16, pady=10)

            ctk.CTkLabel(row, text=valor, font=FONTS["body"], text_color="#FFFFFF").pack(side="left", padx=20)
    
    def _crear_tab_analizar(self):
        """Tab para analizar miniatura - ALTO CONTRASTE."""
        tab = self.tabview.tab("Analizar")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Titulo GRANDE
        ctk.CTkLabel(scroll, text="🔍 Analizar miniatura viral", font=("Segoe UI", 28, "bold"), text_color="#FFFFFF").pack(anchor="w", pady=(10, 24))
        
        # PASO 1: Subir imagen - CYAN
        card1 = self._crear_seccion(scroll, 1, "Sube la miniatura del outlier", "Selecciona la imagen de la miniatura viral que quieres analizar", COLORS["info"])
        card1.pack(fill="x", pady=(0, 16))
        
        content1 = ctk.CTkFrame(card1, fg_color="transparent")
        content1.pack(fill="x", padx=24, pady=(0, 24))
        
        # Layout: Preview + Datos
        layout = ctk.CTkFrame(content1, fg_color="transparent")
        layout.pack(fill="x")
        
        # Preview de imagen con borde de color
        preview_container = ctk.CTkFrame(layout, fg_color=COLORS["bg_input"], corner_radius=12, width=240, height=150, border_width=2, border_color=COLORS["info"])
        preview_container.pack(side="left", padx=(0, 24))
        preview_container.pack_propagate(False)
        
        self.lbl_preview = ctk.CTkLabel(preview_container, text="📷 Sin imagen\n\nHaz clic en\n'Seleccionar imagen'", font=FONTS["body"], text_color=COLORS["text_muted"])
        self.lbl_preview.place(relx=0.5, rely=0.5, anchor="center")
        
        # Campos de datos
        data_frame = ctk.CTkFrame(layout, fg_color="transparent")
        data_frame.pack(side="left", fill="both", expand=True)
        
        # Titulo del video - LABEL BLANCO
        ctk.CTkLabel(data_frame, text="Titulo del video (opcional pero recomendado)", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w")
        self.entry_titulo = ctk.CTkEntry(
            data_frame, height=48, font=FONTS["body"], 
            fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], border_width=2,
            text_color="#FFFFFF", corner_radius=10,
            placeholder_text="Ej: Why I quit my $500k job", placeholder_text_color=COLORS["text_placeholder"]
        )
        self.entry_titulo.pack(fill="x", pady=(8, 18))
        
        # Canal - LABEL BLANCO
        ctk.CTkLabel(data_frame, text="Canal (opcional)", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w")
        self.entry_canal = ctk.CTkEntry(
            data_frame, height=48, font=FONTS["body"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], border_width=2,
            text_color="#FFFFFF", corner_radius=10,
            placeholder_text="Ej: MrBeast", placeholder_text_color=COLORS["text_placeholder"]
        )
        self.entry_canal.pack(fill="x", pady=(8, 0))
        
        # Boton y estado
        btn_row = ctk.CTkFrame(content1, fg_color="transparent")
        btn_row.pack(fill="x", pady=(20, 0))
        
        self._crear_boton_accion(btn_row, "Seleccionar imagen", self._cargar_imagen, principal=False, icono="📁").pack(side="left")
        
        self.lbl_imagen_estado = ctk.CTkLabel(btn_row, text="", font=FONTS["body_bold"], text_color=COLORS["text_muted"])
        self.lbl_imagen_estado.pack(side="left", padx=24)
        
        # PASO 2: Generar prompt - VERDE
        card2 = self._crear_seccion(scroll, 2, "Genera el prompt de analisis", "Este prompt le dira a Claude exactamente como analizar la miniatura", COLORS["success"])
        card2.pack(fill="x", pady=(0, 16))
        
        content2 = ctk.CTkFrame(card2, fg_color="transparent")
        content2.pack(fill="x", padx=24, pady=(0, 24))
        
        btn_row2 = ctk.CTkFrame(content2, fg_color="transparent")
        btn_row2.pack(fill="x", pady=(0, 16))
        
        self._crear_boton_accion(btn_row2, "Generar Prompt", self._generar_prompt_analisis, principal=True, icono="📝").pack(side="left")
        self._crear_boton_accion(btn_row2, "Copiar Prompt", self._copiar_prompt_analisis, principal=False, icono="📋").pack(side="left", padx=12)
        
        # Textbox para el prompt
        self.prompt_analisis_text = ctk.CTkTextbox(
            content2, height=180, font=FONTS["mono_small"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border"], border_width=1,
            text_color=COLORS["text_secondary"], corner_radius=10
        )
        self.prompt_analisis_text.pack(fill="x")
        
        # PASO 3: Pegar resultado - NARANJA
        card3 = self._crear_seccion(scroll, 3, "Pega el analisis de Claude", "Despues de que Claude analice, pega el JSON aqui", COLORS["warning"])
        card3.pack(fill="x", pady=(0, 16))
        
        content3 = ctk.CTkFrame(card3, fg_color="transparent")
        content3.pack(fill="x", padx=24, pady=(0, 24))
        
        self._crear_tip(content3, "En el chat de Claude, sube la imagen junto con el prompt. Copia SOLO el JSON que devuelve.", "warning").pack(fill="x", pady=(0, 16))
        
        self.resultado_analisis_text = ctk.CTkTextbox(
            content3, height=150, font=FONTS["mono_small"],
            fg_color=COLORS["bg_input"], border_color=COLORS["warning"], border_width=1,
            text_color="#FFFFFF", corner_radius=10
        )
        self.resultado_analisis_text.pack(fill="x", pady=(0, 12))
        self.resultado_analisis_text.insert("1.0", "Pega aqui el JSON que devuelve Claude...")
        
        btn_row3 = ctk.CTkFrame(content3, fg_color="transparent")
        btn_row3.pack(fill="x")
        
        self._crear_boton_accion(btn_row3, "Validar Analisis", self._validar_analisis, principal=True, icono="✓").pack(side="left")
        
        self.lbl_validacion = ctk.CTkLabel(btn_row3, text="", font=FONTS["body_bold"])
        self.lbl_validacion.pack(side="left", padx=24)
    
    def _crear_tab_guardar(self):
        """Tab para guardar formula - ALTO CONTRASTE."""
        tab = self.tabview.tab("Guardar")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(scroll, text="💾 Guardar Formula", font=("Segoe UI", 28, "bold"), text_color="#FFFFFF").pack(anchor="w", pady=(10, 24))
        
        # Card principal
        card = self._crear_seccion(scroll, None, "Guarda esta formula en tu biblioteca", "Podras reutilizarla para adaptar a otros videos", COLORS["success"])
        card.pack(fill="x")
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=24, pady=(0, 24))
        
        # Estado del analisis
        self.lbl_estado_formula = ctk.CTkLabel(content, text="⚠️ Primero valida un analisis en la tab anterior", font=FONTS["body"], text_color=COLORS["warning_light"])
        self.lbl_estado_formula.pack(anchor="w", pady=(0, 20))
        
        # Nombre de la formula
        ctk.CTkLabel(content, text="Nombre para esta formula:", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w")
        self.entry_nombre_formula = ctk.CTkEntry(
            content, height=48, font=FONTS["body"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], border_width=2,
            text_color="#FFFFFF", corner_radius=10,
            placeholder_text="Ej: MrBeast cara grande + texto amarillo", placeholder_text_color=COLORS["text_placeholder"]
        )
        self.entry_nombre_formula.pack(fill="x", pady=(8, 20))
        
        # Boton guardar
        self._crear_boton_accion(content, "Guardar en Biblioteca", self._guardar_formula, principal=True, icono="💾").pack(anchor="w")
    
    def _crear_tab_adaptar(self):
        """Tab para adaptar formula - ALTO CONTRASTE."""
        tab = self.tabview.tab("Adaptar")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(scroll, text="🎨 Adaptar Formula", font=("Segoe UI", 28, "bold"), text_color="#FFFFFF").pack(anchor="w", pady=(10, 24))
        
        # Selector de formula guardada
        selector_card = self._crear_seccion(scroll, 1, "Selecciona una formula", "Elige una formula de tu biblioteca", COLORS["info"])
        selector_card.pack(fill="x", pady=(0, 16))
        
        selector_content = ctk.CTkFrame(selector_card, fg_color="transparent")
        selector_content.pack(fill="x", padx=24, pady=(0, 24))
        
        combo_frame = ctk.CTkFrame(selector_content, fg_color="transparent")
        combo_frame.pack(fill="x")
        
        self.combo_biblioteca = ctk.CTkComboBox(
            combo_frame, values=["Cargando..."], font=FONTS["body"],
            fg_color=COLORS["bg_input"], border_color=COLORS["border_light"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], dropdown_hover_color=COLORS["bg_hover"],
            text_color="#FFFFFF", width=400, height=44
        )
        self.combo_biblioteca.pack(side="left")
        
        self._crear_boton_accion(combo_frame, "Cargar", self._cargar_desde_combo, principal=False, icono="📥").pack(side="left", padx=(12, 0))
        
        self.lbl_analisis_cargado = ctk.CTkLabel(selector_content, text="", font=FONTS["body"])
        self.lbl_analisis_cargado.pack(anchor="w", pady=(12, 0))
        
        # Datos de TU video
        config_card = self._crear_seccion(scroll, 2, "Configura tu video", "Describe el video al que quieres adaptar la formula", COLORS["success"])
        config_card.pack(fill="x", pady=(0, 16))
        
        config_content = ctk.CTkFrame(config_card, fg_color="transparent")
        config_content.pack(fill="x", padx=24, pady=(0, 24))
        
        # Grid de campos
        grid = ctk.CTkFrame(config_content, fg_color="transparent")
        grid.pack(fill="x")
        
        # Titulo outlier
        ctk.CTkLabel(grid, text="Titulo del outlier original:", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w")
        self.entry_titulo_outlier = ctk.CTkEntry(grid, height=44, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], border_width=2, text_color="#FFFFFF", corner_radius=10)
        self.entry_titulo_outlier.pack(fill="x", pady=(8, 16))
        
        # Tipo de video
        row1 = ctk.CTkFrame(grid, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 16))
        
        tipo_frame = ctk.CTkFrame(row1, fg_color="transparent")
        tipo_frame.pack(side="left", fill="x", expand=True, padx=(0, 12))
        ctk.CTkLabel(tipo_frame, text="Tipo de video:", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w")
        self.combo_tipo = ctk.CTkComboBox(tipo_frame, values=["Short/Reel", "Video YouTube", "TikTok", "Otro"], font=FONTS["body"], fg_color=COLORS["bg_input"], text_color="#FFFFFF", height=44, width=200)
        self.combo_tipo.pack(anchor="w", pady=(8, 0))
        
        idioma_frame = ctk.CTkFrame(row1, fg_color="transparent")
        idioma_frame.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(idioma_frame, text="Idioma del texto:", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w")
        self.combo_idioma = ctk.CTkComboBox(idioma_frame, values=["Espanol", "Ingles", "Sin texto"], font=FONTS["body"], fg_color=COLORS["bg_input"], text_color="#FFFFFF", height=44, width=200)
        self.combo_idioma.pack(anchor="w", pady=(8, 0))
        
        # Nicho e idea
        ctk.CTkLabel(grid, text="Tu nicho:", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w")
        self.entry_nicho = ctk.CTkEntry(grid, height=44, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], border_width=2, text_color="#FFFFFF", corner_radius=10, placeholder_text="Ej: Gaming, Finanzas, Fitness...", placeholder_text_color=COLORS["text_placeholder"])
        self.entry_nicho.pack(fill="x", pady=(8, 16))
        
        ctk.CTkLabel(grid, text="Tu idea/video:", font=FONTS["body_bold"], text_color="#FFFFFF").pack(anchor="w")
        self.entry_idea = ctk.CTkEntry(grid, height=44, font=FONTS["body"], fg_color=COLORS["bg_input"], border_color=COLORS["border_light"], border_width=2, text_color="#FFFFFF", corner_radius=10, placeholder_text="Describe brevemente tu video...", placeholder_text_color=COLORS["text_placeholder"])
        self.entry_idea.pack(fill="x", pady=(8, 16))
        
        # Opciones
        opciones = ctk.CTkFrame(grid, fg_color="transparent")
        opciones.pack(fill="x", pady=(0, 16))
        
        ctk.CTkLabel(opciones, text="Cantidad:", font=FONTS["body"], text_color="#FFFFFF").pack(side="left")
        self.spin_cantidad = ctk.CTkEntry(opciones, width=60, height=40, font=FONTS["body"], fg_color=COLORS["bg_input"], text_color="#FFFFFF", corner_radius=8)
        self.spin_cantidad.pack(side="left", padx=(8, 24))
        self.spin_cantidad.insert(0, "3")
        
        self.check_evitar_nombres = ctk.CTkCheckBox(opciones, text="Evitar nombres de famosos (para IA)", font=FONTS["body"], text_color="#FFFFFF", fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"])
        self.check_evitar_nombres.pack(side="left")
        
        # Generar prompt adaptacion
        gen_card = self._crear_seccion(scroll, 3, "Genera el prompt de adaptacion", "Este prompt creara variaciones adaptadas a tu video", COLORS["warning"])
        gen_card.pack(fill="x", pady=(0, 16))
        
        gen_content = ctk.CTkFrame(gen_card, fg_color="transparent")
        gen_content.pack(fill="x", padx=24, pady=(0, 24))
        
        btn_gen = ctk.CTkFrame(gen_content, fg_color="transparent")
        btn_gen.pack(fill="x", pady=(0, 12))
        
        self._crear_boton_accion(btn_gen, "Generar Prompt", self._generar_prompt_adaptacion, principal=True, icono="📝").pack(side="left")
        self._crear_boton_accion(btn_gen, "Copiar", self._copiar_prompt_adaptacion, principal=False, icono="📋").pack(side="left", padx=12)
        
        self.prompt_adaptacion_text = ctk.CTkTextbox(gen_content, height=150, font=FONTS["mono_small"], fg_color=COLORS["bg_input"], border_color=COLORS["border"], border_width=1, text_color=COLORS["text_secondary"], corner_radius=10)
        self.prompt_adaptacion_text.pack(fill="x")
        
        # Resultado
        res_card = self._crear_seccion(scroll, 4, "Pega el resultado de Claude", "Copia el JSON de packagings que devuelve", COLORS["purple"])
        res_card.pack(fill="x", pady=(0, 16))
        
        res_content = ctk.CTkFrame(res_card, fg_color="transparent")
        res_content.pack(fill="x", padx=24, pady=(0, 24))
        
        self.resultado_adaptacion_text = ctk.CTkTextbox(res_content, height=120, font=FONTS["mono_small"], fg_color=COLORS["bg_input"], border_color=COLORS["purple"], border_width=1, text_color="#FFFFFF", corner_radius=10)
        self.resultado_adaptacion_text.pack(fill="x", pady=(0, 12))
        self.resultado_adaptacion_text.insert("1.0", "Pega aqui el JSON de packagings...")
        
        btn_res = ctk.CTkFrame(res_content, fg_color="transparent")
        btn_res.pack(fill="x")
        
        self._crear_boton_accion(btn_res, "Procesar", self._procesar_adaptaciones, principal=True, icono="✓").pack(side="left")
        self._crear_boton_accion(btn_res, "Copiar prompts Flux", self._copiar_prompts_flux, principal=False, icono="🖼️").pack(side="left", padx=12)
    
    def _crear_tab_biblioteca(self):
        """Tab de biblioteca - ALTO CONTRASTE."""
        tab = self.tabview.tab("Biblioteca")
        
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(scroll, text="📚 Tu Biblioteca de Formulas", font=("Segoe UI", 28, "bold"), text_color="#FFFFFF").pack(anchor="w", pady=(10, 24))
        
        # Boton refrescar
        self._crear_boton_accion(scroll, "Refrescar", self._refrescar_biblioteca, principal=False, icono="🔄").pack(anchor="w", pady=(0, 20))
        
        # Contenedor de formulas
        self.biblioteca_container = ctk.CTkFrame(scroll, fg_color="transparent")
        self.biblioteca_container.pack(fill="both", expand=True)
        
        self._refrescar_biblioteca()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # FUNCIONES DE LOGICA (originales)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _cargar_imagen(self):
        """Carga una imagen para analizar."""
        path = filedialog.askopenfilename(filetypes=[("Imagenes", "*.png *.jpg *.jpeg *.webp")])
        if path:
            self.imagen_path = path
            self.lbl_imagen_estado.configure(text=f"✓ {Path(path).name}", text_color=COLORS["success"])
            
            if HAS_PIL:
                try:
                    img = Image.open(path)
                    img.thumbnail((220, 140))
                    self.imagen_preview = ImageTk.PhotoImage(img)
                    self.lbl_preview.configure(image=self.imagen_preview, text="")
                except Exception as e:
                    self.lbl_preview.configure(text=f"Error: {e}", image=None)
    
    def _generar_prompt_analisis(self):
        """Genera el prompt de analisis."""
        titulo = self.entry_titulo.get().strip()
        canal = self.entry_canal.get().strip()
        
        titulo_info = f"TITULO DEL VIDEO: {titulo}" if titulo else ""
        canal_info = f"CANAL: {canal}" if canal else ""
        
        prompt = PROMPT_ANALISIS.format(titulo_info=titulo_info, canal_info=canal_info)
        
        self.prompt_analisis_text.delete("1.0", "end")
        self.prompt_analisis_text.insert("1.0", prompt)
    
    def _copiar_prompt_analisis(self):
        """Copia el prompt de analisis."""
        prompt = self.prompt_analisis_text.get("1.0", "end").strip()
        if prompt:
            self.root.clipboard_clear()
            self.root.clipboard_append(prompt)
            messagebox.showinfo("Copiado", "Prompt copiado.\n\nAhora:\n1. Ve a Claude (chat.anthropic.com)\n2. Sube la imagen de la miniatura\n3. Pega este prompt\n4. Copia el JSON que devuelve")
    
    def _validar_analisis(self):
        """Valida y procesa el analisis JSON."""
        texto = self.resultado_analisis_text.get("1.0", "end").strip()
        
        if not texto or texto.startswith("Pega aqui"):
            messagebox.showwarning("Aviso", "Pega el JSON de analisis primero")
            return
        
        try:
            if "```json" in texto:
                texto = texto.split("```json")[1].split("```")[0]
            elif "```" in texto:
                texto = texto.split("```")[1].split("```")[0]
            
            self.analisis_json = json.loads(texto.strip())
            
            # Validar con datos 62B
            nicho = self.entry_nicho.get().strip() if hasattr(self, 'entry_nicho') else ""
            validacion = validar_thumbnail_62b(self.analisis_json, nicho)
            
            self.lbl_validacion.configure(
                text=f"✓ Analisis validado correctamente",
                text_color=COLORS["success"]
            )
            
            self.lbl_estado_formula.configure(text="✓ Analisis cargado - Puedes guardarlo", text_color=COLORS["success"])
            
            messagebox.showinfo("Validado", f"Analisis validado correctamente.\n\nAhora puedes guardarlo en tu biblioteca.")
            
        except json.JSONDecodeError as e:
            messagebox.showerror("Error JSON", f"El texto no es JSON valido:\n{e}")
            self.lbl_validacion.configure(text="✗ JSON invalido", text_color=COLORS["error"])
        except Exception as e:
            messagebox.showerror("Error", f"Error procesando: {e}")
    
    def _guardar_formula(self):
        """Guarda la formula en la biblioteca."""
        if not self.analisis_json:
            messagebox.showwarning("Aviso", "Primero valida un analisis")
            return
        
        nombre = self.entry_nombre_formula.get().strip()
        if not nombre:
            messagebox.showwarning("Aviso", "Dale un nombre a esta formula")
            return
        
        formula = {
            "nombre": nombre,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "titulo_outlier": self.entry_titulo.get().strip(),
            "canal": self.entry_canal.get().strip(),
            "analisis": self.analisis_json
        }
        
        formulas = self._cargar_biblioteca()
        formulas.insert(0, formula)
        self._guardar_biblioteca(formulas)
        
        self._refrescar_biblioteca()
        self._actualizar_combo_biblioteca()
        
        messagebox.showinfo("Guardado", f"Formula '{nombre}' guardada en tu biblioteca.")
    
    def _cargar_biblioteca(self) -> list:
        """Carga las formulas guardadas."""
        path = Path.home() / "studia_thumbnail_formulas.json"
        if path.exists():
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def _guardar_biblioteca(self, formulas: list):
        """Guarda las formulas."""
        path = Path.home() / "studia_thumbnail_formulas.json"
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(formulas, f, ensure_ascii=False, indent=2)
    
    def _actualizar_combo_biblioteca(self):
        """Actualiza el combo de biblioteca."""
        formulas = self._cargar_biblioteca()
        if formulas:
            nombres = [f"{f.get('nombre', 'Sin nombre')} ({f.get('fecha', '')})" for f in formulas]
            self.combo_biblioteca.configure(values=nombres)
            self.combo_biblioteca.set(nombres[0] if nombres else "Sin formulas")
        else:
            self.combo_biblioteca.configure(values=["Sin formulas guardadas"])
            self.combo_biblioteca.set("Sin formulas guardadas")
    
    def _cargar_desde_combo(self):
        """Carga formula del combo."""
        formulas = self._cargar_biblioteca()
        if not formulas:
            messagebox.showwarning("Aviso", "No hay formulas guardadas.")
            return
        
        seleccion = self.combo_biblioteca.get()
        for f in formulas:
            nombre_completo = f"{f.get('nombre', 'Sin nombre')} ({f.get('fecha', '')})"
            if nombre_completo == seleccion:
                self._usar_formula_directa(f)
                return
    
    def _usar_formula_directa(self, formula):
        """Carga una formula."""
        self.analisis_json = formula.get('analisis', {})
        
        titulo = formula.get('titulo_outlier', '')
        if titulo:
            self.entry_titulo_outlier.delete(0, "end")
            self.entry_titulo_outlier.insert(0, titulo)
        
        self.lbl_analisis_cargado.configure(text=f"✓ Formula cargada: {formula.get('nombre', 'Sin nombre')}", text_color=COLORS["success"])
        messagebox.showinfo("Cargado", f"Formula '{formula.get('nombre')}' cargada.\n\nConfigura tu video y genera las adaptaciones.")
    
    def _refrescar_biblioteca(self):
        """Refresca la biblioteca - ALTO CONTRASTE."""
        for widget in self.biblioteca_container.winfo_children():
            widget.destroy()
        
        formulas = self._cargar_biblioteca()
        
        if not formulas:
            empty = ctk.CTkFrame(self.biblioteca_container, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
            empty.pack(fill="x", pady=20)
            ctk.CTkLabel(empty, text="📭 No hay formulas guardadas todavia.\n\nAnaliza una miniatura viral y guardala para empezar tu biblioteca.", font=FONTS["body"], text_color=COLORS["text_muted"]).pack(padx=50, pady=50)
            return
        
        for i, formula in enumerate(formulas):
            card = ctk.CTkFrame(self.biblioteca_container, fg_color=COLORS["bg_card"], corner_radius=14, border_width=1, border_color=COLORS["border"])
            card.pack(fill="x", pady=10)
            
            content = ctk.CTkFrame(card, fg_color="transparent")
            content.pack(fill="x", padx=24, pady=20)
            
            ctk.CTkLabel(content, text=formula.get('nombre', 'Sin nombre'), font=FONTS["subtitle"], text_color="#FFFFFF").pack(anchor="w")
            ctk.CTkLabel(content, text=f"📅 {formula.get('fecha', '')}  |  🎬 {formula.get('titulo_outlier', 'Sin titulo')}", font=FONTS["body"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(6, 0))
            
            btn_row = ctk.CTkFrame(content, fg_color="transparent")
            btn_row.pack(fill="x", pady=(16, 0))
            
            f = formula
            idx = i
            
            self._crear_boton_accion(btn_row, "Usar", lambda fo=f: self._usar_formula(fo), principal=True, icono="📥").pack(side="left", padx=(0, 12))
            
            ctk.CTkButton(btn_row, text="🗑️ Eliminar", font=FONTS["body"], fg_color=COLORS["error"], hover_color=COLORS["error_light"], corner_radius=12, height=48, width=140, command=lambda ix=idx: self._eliminar_formula(ix)).pack(side="left")
        
        self._actualizar_combo_biblioteca()
    
    def _usar_formula(self, formula):
        """Usa una formula."""
        self.analisis_json = formula.get('analisis', {})
        
        titulo = formula.get('titulo_outlier', '')
        if titulo:
            self.entry_titulo_outlier.delete(0, "end")
            self.entry_titulo_outlier.insert(0, titulo)
        
        self.tabview.set("Adaptar")
        self.lbl_analisis_cargado.configure(text=f"✓ Formula cargada: {formula.get('nombre', 'Sin nombre')}", text_color=COLORS["success"])
        messagebox.showinfo("Cargado", f"Formula '{formula.get('nombre')}' cargada.\n\nConfigura tu video y genera las adaptaciones.")
    
    def _eliminar_formula(self, indice):
        """Elimina una formula."""
        if messagebox.askyesno("Confirmar", "¿Eliminar esta formula de tu biblioteca?"):
            formulas = self._cargar_biblioteca()
            if 0 <= indice < len(formulas):
                del formulas[indice]
                self._guardar_biblioteca(formulas)
                self._refrescar_biblioteca()
    
    def _generar_prompt_adaptacion(self):
        """Genera prompt de adaptacion."""
        if not self.analisis_json:
            messagebox.showwarning("Aviso", "Primero carga una formula o valida un analisis")
            return
        
        titulo_outlier = self.entry_titulo_outlier.get().strip() or "[Sin titulo]"
        tipo_video = self.combo_tipo.get()
        nicho = self.entry_nicho.get().strip() or "[Sin especificar]"
        idea = self.entry_idea.get().strip() or "[Sin especificar]"
        idioma = self.combo_idioma.get()
        
        try:
            num = int(self.spin_cantidad.get())
        except:
            num = 3
        
        evitar_nombres = self.check_evitar_nombres.get()
        instruccion_nombres = ""
        if evitar_nombres:
            instruccion_nombres = """
7. NOMBRES DE FAMOSOS
   - NO uses nombres reales de famosos/celebridades
   - Usa descripciones genericas: "fitness influencer", "tech entrepreneur"
   - Esto es necesario para generacion con IA"""
        
        prompt = PROMPT_ADAPTACION.format(
            titulo_outlier=titulo_outlier,
            analisis_json=json.dumps(self.analisis_json, ensure_ascii=False, indent=2),
            tipo_video=tipo_video,
            nicho=nicho,
            idea=idea,
            idioma=idioma,
            instruccion_nombres=instruccion_nombres,
            num=num
        )
        
        self.prompt_adaptacion_text.delete("1.0", "end")
        self.prompt_adaptacion_text.insert("1.0", prompt)
        
        messagebox.showinfo("Prompt generado", "El prompt de adaptacion esta listo.\n\n1. Copialo\n2. Pegalo en Claude\n3. Pega el resultado en el area de abajo")
    
    def _copiar_prompt_adaptacion(self):
        """Copia prompt de adaptacion."""
        prompt = self.prompt_adaptacion_text.get("1.0", "end").strip()
        if prompt:
            self.root.clipboard_clear()
            self.root.clipboard_append(prompt)
            messagebox.showinfo("Copiado", "Prompt copiado.\n\nPegalo en Claude.")
    
    def _procesar_adaptaciones(self):
        """Procesa adaptaciones."""
        texto = self.resultado_adaptacion_text.get("1.0", "end").strip()
        
        if not texto or texto.startswith("Pega aqui"):
            messagebox.showwarning("Aviso", "Pega el JSON de packagings primero")
            return
        
        try:
            if "```json" in texto:
                texto = texto.split("```json")[1].split("```")[0]
            elif "```" in texto:
                texto = texto.split("```")[1].split("```")[0]
            
            data = json.loads(texto.strip())
            self.adaptaciones_json = data.get("packagings", [])
            
            if self.adaptaciones_json:
                messagebox.showinfo("Procesado", f"{len(self.adaptaciones_json)} packagings procesados.\n\nUsa 'Copiar prompts Flux' para obtener los prompts de generacion de imagen.")
            else:
                messagebox.showwarning("Aviso", "No se encontraron packagings en el JSON")
                
        except json.JSONDecodeError as e:
            messagebox.showerror("Error JSON", f"El texto no es JSON valido:\n{e}")
        except Exception as e:
            messagebox.showerror("Error", f"Error procesando: {e}")
    
    def _copiar_prompts_flux(self):
        """Copia prompts Flux."""
        if not self.adaptaciones_json:
            messagebox.showwarning("Aviso", "Primero procesa un resultado de adaptacion")
            return
        
        prompts = []
        for p in self.adaptaciones_json:
            flux = p.get("prompt_flux", p.get("prompt_midjourney", ""))
            if flux:
                prompts.append(flux)
        
        if prompts:
            self.root.clipboard_clear()
            self.root.clipboard_append("\n\n---\n\n".join(prompts))
            messagebox.showinfo("Copiado", f"{len(prompts)} prompts Flux copiados.\n\nPegalos en tu generador de imagenes.")
        else:
            messagebox.showwarning("Aviso", "No hay prompts Flux en las adaptaciones")


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA STUD.I.A
# ═══════════════════════════════════════════════════════════════════════════════

def crear_modulo(parent_frame, root):
    """Crea el modulo embebido en STUD.I.A."""
    return ThumbnailOutlierGUI(root, embedded=True, parent_frame=parent_frame)


def main():
    """Punto de entrada standalone."""
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title(f"Thumbnail Extractor v{VERSION}")
    root.geometry("1300x850")
    root.configure(fg_color=COLORS["bg_dark"])
    
    app = ThumbnailOutlierGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
