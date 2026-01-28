#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
IDEA FINDER v1.0
Módulo para STUD.I.A ULTIMATE

Encuentra y valida ideas de video que funcionarán para tu audiencia.
Sistema manual: genera prompts para usar con Claude en chat.

DOS FLUJOS:
A) Canal con audiencia → Analiza TU TOP → Extrae fórmula → Valida nuevas ideas
B) Canal nuevo → Canal de REFERENCIA → Extrae fórmula → Crea ideas adaptadas

APRENDIZAJES CLAVE INTEGRADOS:
- Las ideas son buenas/malas SEGÚN LA AUDIENCIA
- Ver el TOP 1 permite predecir al 70%+
- Cada canal tiene su PROPIA fórmula
- Evitar "cajas pequeñas" en canales nuevos
- Timing vs Evergreen importa
- Factor colaboración multiplica views
═══════════════════════════════════════════════════════════════════════════════
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
from pathlib import Path
from datetime import datetime
import sys
import os

# PIL para preview de imágenes
try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# ═══════════════════════════════════════════════════════════════════════════════
# IMPORTS STUD.I.A (con fallback para standalone)
# ═══════════════════════════════════════════════════════════════════════════════

sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from shared.theme import THEME, FONTS
    from shared.config import config
    STANDALONE = False
except ImportError:
    STANDALONE = True
    THEME = {
        "bg_dark": "#0a0a0f",
        "bg_medium": "#12121a",
        "bg_light": "#1a1a2e",
        "bg_input": "#16213e",
        "accent_cyan": "#00d4ff",
        "accent_purple": "#a855f7",
        "accent_pink": "#ec4899",
        "accent_orange": "#f97316",
        "accent_green": "#22c55e",
        "accent_red": "#ef4444",
        "accent_yellow": "#eab308",
        "text_primary": "#f8fafc",
        "text_secondary": "#94a3b8",
        "text_muted": "#64748b",
        "border": "#334155",
    }
    FONTS = {
        "title": ("Segoe UI", 24, "bold"),
        "subtitle": ("Segoe UI", 16, "bold"),
        "heading": ("Segoe UI", 12, "bold"),
        "body": ("Segoe UI", 10),
        "small": ("Segoe UI", 9),
        "tiny": ("Segoe UI", 8),
        "mono": ("Consolas", 10),
        "mono_small": ("Consolas", 9),
    }


VERSION = "2.0.0"

# Directorio de perfiles
if STANDALONE:
    PERFILES_DIR = Path(__file__).parent / "data" / "perfiles_idea"
else:
    PERFILES_DIR = Path(__file__).parent.parent / "data" / "perfiles_idea"

PERFILES_DIR.mkdir(parents=True, exist_ok=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PROMPTS PARA ANÁLISIS MANUAL
# ═══════════════════════════════════════════════════════════════════════════════

PROMPT_EXTRAER_FORMULA = '''ANALIZA ESTE CANAL Y EXTRAE SU FÓRMULA GANADORA.

═══════════════════════════════════════════════════════════════════════════════
DATOS DEL CANAL
═══════════════════════════════════════════════════════════════════════════════

NOMBRE DEL CANAL: {nombre_canal}
NICHO: {nicho}
IDIOMA: {idioma}
TIPO DE CONTENIDO: {tipo_contenido}
AUDIENCIA: {audiencia}

═══════════════════════════════════════════════════════════════════════════════
VIDEOS TOP (los que mejor han funcionado)
═══════════════════════════════════════════════════════════════════════════════

{videos_top}

═══════════════════════════════════════════════════════════════════════════════
TU TAREA
═══════════════════════════════════════════════════════════════════════════════

Analiza los videos TOP y extrae:

1. FÓRMULA DEL TÍTULO
   - ¿Qué PATRÓN comparten los títulos exitosos?
   - ¿Qué palabras/estructuras se repiten?
   - ¿Usan números, superlativos, preguntas, afirmaciones?
   
2. FÓRMULA DEL CONCEPTO
   - ¿Qué TIPO de ideas funcionan? (poder extremo, emocional, controversial, educativo, etc.)
   - ¿Sobre qué TEMAS/PERSONAJES funcionan mejor?
   - ¿Qué NO funciona? (basado en lo que NO está en el TOP)

3. FÓRMULA DE LA AUDIENCIA
   - ¿Qué BUSCA esta audiencia? (celebrar, criticar, aprender, debatir, entretenerse)
   - ¿Qué TONO prefieren? (serio, divertido, polémico, analítico)
   - ¿Aceptan variedad o quieren lo MISMO siempre?

4. PATRONES DE ÉXITO
   - ¿Los videos COMPLETO/COMPILACIÓN funcionan mejor?
   - ¿Importa el TIMING (actualidad) o son EVERGREEN?
   - ¿Las COLABORACIONES importan?
   - ¿Qué DURACIÓN funciona mejor?

═══════════════════════════════════════════════════════════════════════════════
RESPONDE EN JSON
═══════════════════════════════════════════════════════════════════════════════

```json
{{
    "nombre_canal": "{nombre_canal}",
    "nicho": "{nicho}",
    
    "formula_titulo": {{
        "patron": "estructura del título con [VARIABLES]",
        "palabras_clave": ["palabra1", "palabra2"],
        "estilo": "pregunta|afirmacion|numero|superlativo|etc",
        "ejemplos_patron": ["ejemplo aplicando el patrón"]
    }},
    
    "formula_concepto": {{
        "tipo_ideas_que_funcionan": ["tipo1", "tipo2"],
        "temas_que_funcionan": ["tema1", "tema2"],
        "personajes_que_funcionan": ["personaje1", "personaje2"],
        "lo_que_NO_funciona": ["cosa1", "cosa2"],
        "patron_central": "descripción del concepto central que atrae"
    }},
    
    "formula_audiencia": {{
        "que_buscan": "qué quiere esta audiencia",
        "tono_preferido": "serio|divertido|polemico|analitico",
        "aceptan_variedad": true/false,
        "nivel_nicho": "muy_nicho|nicho|amplio",
        "tipo_engagement": "celebrar|criticar|debatir|aprender|entretenerse"
    }},
    
    "patrones_exito": {{
        "compilaciones_funcionan": true/false,
        "timing_importa": true/false,
        "colaboraciones_importan": true/false,
        "duracion_optima": "corto|medio|largo",
        "frecuencia_ideal": "diario|semanal|etc"
    }},
    
    "formula_resumen": "Frase corta que resume la fórmula ganadora del canal",
    
    "ideas_seguras": [
        "idea 1 que seguiría la fórmula",
        "idea 2 que seguiría la fórmula",
        "idea 3 que seguiría la fórmula"
    ],
    
    "ideas_arriesgadas": [
        "idea que podría expandir la audiencia pero con riesgo"
    ]
}}
```'''


PROMPT_VALIDAR_IDEA = '''EVALÚA ESTA IDEA DE VIDEO PARA EL CANAL.

═══════════════════════════════════════════════════════════════════════════════
PERFIL DEL CANAL (fórmula ya extraída)
═══════════════════════════════════════════════════════════════════════════════

{perfil_json}

═══════════════════════════════════════════════════════════════════════════════
IDEA A EVALUAR
═══════════════════════════════════════════════════════════════════════════════

IDEA/CONCEPTO: {idea}
TÍTULO PROPUESTO (si hay): {titulo}
CONTEXTO ADICIONAL: {contexto}

═══════════════════════════════════════════════════════════════════════════════
TU TAREA
═══════════════════════════════════════════════════════════════════════════════

Evalúa si esta idea funcionará para ESTA audiencia específica.

Considera:
1. ¿Encaja con la FÓRMULA GANADORA del canal?
2. ¿El TIPO de concepto es lo que esta audiencia quiere?
3. ¿El TEMA/PERSONAJE tiene potencial con esta audiencia?
4. ¿Hay algo de TIMING que pueda afectar (actualidad)?
5. ¿Es demasiado SIMILAR a algo que ya hicieron?
6. ¿Es demasiado DIFERENTE y la audiencia podría rechazarlo?

═══════════════════════════════════════════════════════════════════════════════
RESPONDE EN JSON
═══════════════════════════════════════════════════════════════════════════════

```json
{{
    "puntuacion": 1-10,
    "veredicto": "ALTA|MEDIA|BAJA probabilidad de éxito",
    
    "analisis": {{
        "encaja_formula": true/false,
        "porque": "explicación",
        "tipo_concepto_correcto": true/false,
        "tema_tiene_potencial": true/false,
        "timing": "favorable|neutral|desfavorable",
        "riesgo_similar": "alto|medio|bajo",
        "riesgo_diferente": "alto|medio|bajo"
    }},
    
    "puntos_fuertes": [
        "punto 1",
        "punto 2"
    ],
    
    "puntos_debiles": [
        "punto 1",
        "punto 2"
    ],
    
    "sugerencias_mejora": [
        "cómo mejorar la idea para que encaje mejor"
    ],
    
    "titulo_sugerido": "título optimizado siguiendo la fórmula",
    
    "alternativas": [
        "variación 1 de la idea que podría funcionar mejor",
        "variación 2"
    ]
}}
```'''


PROMPT_GENERAR_IDEAS = '''GENERA IDEAS DE VIDEO PARA ESTE CANAL.

═══════════════════════════════════════════════════════════════════════════════
PERFIL DEL CANAL (fórmula ya extraída)
═══════════════════════════════════════════════════════════════════════════════

{perfil_json}

═══════════════════════════════════════════════════════════════════════════════
PARÁMETROS
═══════════════════════════════════════════════════════════════════════════════

CANTIDAD DE IDEAS: {cantidad}
TIPO DE IDEAS: {tipo_ideas}
CONTEXTO/TENDENCIAS ACTUALES: {contexto}

═══════════════════════════════════════════════════════════════════════════════
TU TAREA
═══════════════════════════════════════════════════════════════════════════════

Genera {cantidad} ideas que:
1. SIGAN LA FÓRMULA GANADORA del canal
2. Sean lo que ESTA AUDIENCIA quiere ver
3. Tengan ALTO POTENCIAL de views

Para cada idea, proporciona:
- El concepto
- Por qué funcionará con esta audiencia
- Título sugerido siguiendo la fórmula
- Nivel de riesgo (seguro vs innovador)

═══════════════════════════════════════════════════════════════════════════════
RESPONDE EN JSON
═══════════════════════════════════════════════════════════════════════════════

```json
{{
    "ideas": [
        {{
            "concepto": "descripción de la idea",
            "porque_funcionara": "explicación basada en la fórmula",
            "titulo_sugerido": "título siguiendo el patrón",
            "tipo": "evergreen|timing|trending",
            "riesgo": "bajo|medio|alto",
            "potencial_views": "alto|medio|bajo",
            "tags": ["tema1", "tema2"]
        }}
    ],
    
    "recomendacion_orden": "en qué orden producirlos y por qué",
    
    "advertencias": [
        "cosas a evitar basadas en lo que NO funciona en el canal"
    ]
}}
```'''


PROMPT_CANAL_NUEVO = '''ANALIZA ESTE CANAL DE REFERENCIA PARA CREAR UNO NUEVO.

═══════════════════════════════════════════════════════════════════════════════
CANAL DE REFERENCIA (el que quiero "ser" o usar como modelo)
═══════════════════════════════════════════════════════════════════════════════

NOMBRE: {nombre_referencia}
NICHO: {nicho}
SUSCRIPTORES APROX: {subs}
TIPO DE CONTENIDO: {tipo_contenido}

VIDEOS TOP DEL CANAL DE REFERENCIA:
{videos_top}

═══════════════════════════════════════════════════════════════════════════════
MI CANAL NUEVO
═══════════════════════════════════════════════════════════════════════════════

NICHO DE MI CANAL: {mi_nicho}
IDIOMA: {mi_idioma}
DIFERENCIACIÓN: {diferenciacion}

═══════════════════════════════════════════════════════════════════════════════
TU TAREA
═══════════════════════════════════════════════════════════════════════════════

1. EXTRAE la fórmula del canal de referencia
2. ADAPTA esa fórmula a mi nicho
3. EVITA crear una "caja demasiado pequeña"
4. Sugiere ideas que sean:
   - Fieles al CONCEPTO que funciona
   - Adaptadas a MI NICHO
   - Suficientemente AMPLIAS para no encasillarme

⚠️ IMPORTANTE: No quiero copiar exactamente, quiero entender QUÉ TIPO de contenido 
funciona con ESE TIPO de audiencia y crear mi versión.

═══════════════════════════════════════════════════════════════════════════════
RESPONDE EN JSON
═══════════════════════════════════════════════════════════════════════════════

```json
{{
    "analisis_referencia": {{
        "formula_titulo": "patrón de títulos que funcionan",
        "formula_concepto": "tipo de ideas que funcionan",
        "que_busca_audiencia": "qué quieren ver",
        "porque_funciona": "análisis psicológico"
    }},
    
    "adaptacion_mi_canal": {{
        "formula_titulo_adaptada": "patrón adaptado a mi nicho",
        "formula_concepto_adaptada": "tipos de ideas para mi nicho",
        "audiencia_objetivo": "descripción de mi audiencia ideal",
        "tono_recomendado": "tono que debería usar"
    }},
    
    "advertencias_caja_pequeña": [
        "cosas que evitar para no encasillarme"
    ],
    
    "estrategia_amplitud": "cómo mantener flexibilidad para crecer",
    
    "primeras_ideas": [
        {{
            "concepto": "idea para mi canal",
            "titulo": "título adaptado",
            "porque_funcionara": "basado en el análisis",
            "amplitud": "permite variación futura"
        }}
    ],
    
    "roadmap_sugerido": "orden de videos para establecer el canal sin encasillarse"
}}
```'''


PROMPT_NICHOS_ADYACENTES = '''🔍 INVESTIGACIÓN DEEP RESEARCH: NICHOS ADYACENTES Y OUTLIERS

═══════════════════════════════════════════════════════════════════════════════
🎯 OBJETIVO DE ESTA INVESTIGACIÓN
═══════════════════════════════════════════════════════════════════════════════

Necesito que INVESTIGUES en YouTube para encontrar:
1. NICHOS ADYACENTES donde pueda buscar ideas para adaptar a mi canal
2. CANALES EXITOSOS en esos nichos que pueda estudiar
3. VIDEOS OUTLIERS (virales) de esos canales que pueda "traducir" a mi nicho

═══════════════════════════════════════════════════════════════════════════════
📊 MI CANAL ACTUAL
═══════════════════════════════════════════════════════════════════════════════

NICHO: {nicho}
TIPO DE CONTENIDO: {tipo_contenido}
AUDIENCIA: {audiencia}
IDIOMA: {idioma}

MI FÓRMULA (qué funciona en mi canal):
{formula_resumen}

═══════════════════════════════════════════════════════════════════════════════
🔎 QUÉ NECESITO QUE BUSQUES
═══════════════════════════════════════════════════════════════════════════════

1. NICHOS ADYACENTES (nichos diferentes pero con audiencia similar):
   - Busca nichos donde la audiencia tenga INTERESES SIMILARES a la mía
   - Ejemplo: Si mi nicho es "Fútbol Análisis" → busca "Baloncesto Análisis", "Tenis Análisis"

2. CANALES TOP en cada nicho adyacente:
   - Busca canales con buen rendimiento (100K+ suscriptores idealmente)
   - Que hagan contenido SIMILAR en formato a lo que yo hago
   - En {idioma} preferentemente, pero también en inglés si hay buenos ejemplos

3. OUTLIERS de esos canales:
   - Videos que tengan MUCHAS MÁS VIEWS que el promedio del canal
   - Estos son los videos que puedo "traducir" a mi nicho

═══════════════════════════════════════════════════════════════════════════════
📋 FORMATO DE RESPUESTA
═══════════════════════════════════════════════════════════════════════════════

Para cada NICHO ADYACENTE encontrado, dame:

### NICHO: [nombre del nicho]
**Relación con mi nicho:** Por qué la audiencia es similar
**Compatibilidad:** Alta/Media/Baja

**CANALES A ESTUDIAR:**
| Canal | Suscriptores | Por qué es relevante |
|-------|-------------|---------------------|
| @canal1 | 500K | Hace what ifs similares |
| @canal2 | 200K | Mismo estilo de edición |

**OUTLIERS ENCONTRADOS (videos virales para adaptar):**
| Video | Views | Idea que puedo adaptar |
|-------|-------|------------------------|
| "Título del video" | 2M | Concepto X aplicado a mi nicho sería... |
| "Título del video" | 1.5M | Formato Y que puedo copiar |

**CÓMO ADAPTAR estas ideas a mi nicho:**
- Idea 1: [concepto original] → [cómo lo haría en mi nicho]
- Idea 2: [concepto original] → [cómo lo haría en mi nicho]

═══════════════════════════════════════════════════════════════════════════════

Dame al menos 3-5 nichos adyacentes con sus canales y outliers.
Prioriza los que tengan MAYOR COMPATIBILIDAD con mi audiencia.'''


PROMPT_EVALUAR_OUTLIER = '''EVALÚA SI ESTE OUTLIER ENCAJA CON MI CANAL.

═══════════════════════════════════════════════════════════════════════════════
MI PERFIL (fórmula de mi canal)
═══════════════════════════════════════════════════════════════════════════════

{perfil_json}

═══════════════════════════════════════════════════════════════════════════════
OUTLIER ENCONTRADO
═══════════════════════════════════════════════════════════════════════════════

TÍTULO: {titulo_outlier}
VIEWS: {views_outlier}
CANAL DE ORIGEN: {canal_origen}
NICHO DEL CANAL: {nicho_origen}
DESCRIPCIÓN/CONCEPTO: {descripcion_outlier}

DATOS ADICIONALES (si disponibles):
- Fecha publicación: {fecha_publicacion}
- Promedio del canal: {promedio_canal}
- Multiplicador outlier: {multiplicador}x

═══════════════════════════════════════════════════════════════════════════════
ANÁLISIS TEMPORAL - ¿Por qué funcionó?
═══════════════════════════════════════════════════════════════════════════════

PRIMERO determina si este outlier funcionó por:

A) 🕐 TRENDING/TEMPORAL: Funcionó por un momento específico
   - ¿Había un evento, estreno, noticia, aniversario en esa fecha?
   - ¿El concepto solo tiene sentido en ese momento?
   - Indicadores: Spike inicial alto → caída rápida

B) 🌲 EVERGREEN: Funciona independiente de la fecha
   - El concepto es atemporal
   - Videos similares funcionan en cualquier fecha
   - Indicadores: Crecimiento sostenido en el tiempo

C) 📅 ESTACIONAL: Funciona en ciertas épocas del año
   - Navidad, Halloween, verano, vuelta al cole, etc.
   - Se puede planificar para la próxima temporada

D) 🔀 HÍBRIDO: Combinación de temporal + concepto fuerte
   - El momento ayudó, pero el concepto también tiene mérito

═══════════════════════════════════════════════════════════════════════════════
TU TAREA
═══════════════════════════════════════════════════════════════════════════════

Evalúa si este outlier ENCAJA con mi fórmula ganadora.

Analiza:
1. ¿El CONCEPTO es compatible con lo que mi audiencia quiere?
2. ¿El FORMATO se puede adaptar a mi estilo?
3. ¿El TEMA/PERSONAJE tiene equivalente en mi nicho?
4. ¿Qué ELEMENTOS del éxito puedo copiar?
5. ¿Qué CAMBIOS necesitaría para que funcione?
6. ¿Es REPLICABLE HOY o ya pasó el momento?

IMPORTANTE: No todas las ideas virales funcionan para todos los canales.
Un outlier puede tener millones de views pero NO encajar con mi audiencia específica.

═══════════════════════════════════════════════════════════════════════════════
RESPONDE EN JSON
═══════════════════════════════════════════════════════════════════════════════

```json
{{
    "outlier_analizado": "{titulo_outlier}",
    "views": "{views_outlier}",
    
    "clasificacion_temporal": {{
        "tipo": "TRENDING | EVERGREEN | ESTACIONAL | HÍBRIDO",
        "evento_relacionado": {{
            "existe": true/false,
            "cual": "descripción del evento si existe",
            "fecha_evento": "fecha aproximada"
        }},
        "replicable_hoy": true/false,
        "ventana_oportunidad": "descripción (ej: 'pasó el momento', 'aún vigente', 'próxima temporada en X meses')"
    }},
    
    "scoring_detallado": {{
        "relevancia_nicho": {{
            "puntos": 1-5,
            "motivo": "explicación breve"
        }},
        "factibilidad_produccion": {{
            "puntos": 1-5,
            "motivo": "explicación breve"
        }},
        "saturacion_competencia": {{
            "puntos": 1-5,
            "motivo": "1=muy saturado, 5=poco saturado"
        }},
        "nivel_riesgo": {{
            "puntos": 1-5,
            "motivo": "1=muy arriesgado, 5=bajo riesgo"
        }},
        "potencial_multiplicador": {{
            "puntos": 1-5,
            "motivo": "basado en el multiplicador del outlier original"
        }},
        "total": "suma de los 5 criterios (máx 25)",
        "porcentaje": "total/25 * 100"
    }},
    
    "veredicto": "ENCAJA|PARCIAL|NO_ENCAJA",
    "puntuacion_compatibilidad": 1-10,
    
    "analisis": {{
        "concepto_compatible": true/false,
        "porque_concepto": "explicación",
        "formato_adaptable": true/false,
        "porque_formato": "explicación",
        "tema_tiene_equivalente": true/false,
        "equivalente_en_mi_nicho": "qué sería el equivalente"
    }},
    
    "elementos_exito": [
        "elemento 1 que hizo viral este video",
        "elemento 2"
    ],
    
    "elementos_copiables": [
        "qué puedo copiar directamente"
    ],
    
    "elementos_no_copiables": [
        "qué NO debo copiar porque no encaja con mi audiencia"
    ],
    
    "adaptacion_sugerida": {{
        "titulo_adaptado": "cómo sería el título para mi canal",
        "concepto_adaptado": "cómo adaptar la idea",
        "cambios_necesarios": ["cambio 1", "cambio 2"],
        "riesgo": "bajo|medio|alto"
    }},
    
    "urgencia": "INMEDIATA (<24h) | ALTA (24-48h) | MEDIA (esta semana) | BAJA (cuando quieras) | PLANIFICAR (para temporada)",
    
    "alternativas": [
        "si no encaja bien, qué variación podría funcionar mejor"
    ],
    
    "recomendacion_final": {{
        "accion": "HACER_YA | HACER_CON_CAMBIOS | PLANIFICAR | NO_HACER",
        "confianza": "alta|media|baja",
        "motivo": "explicación concisa de la recomendación"
    }}
}}
```'''


# ═══════════════════════════════════════════════════════════════════════════════
# INTERFAZ GRÁFICA
# ═══════════════════════════════════════════════════════════════════════════════

class IdeaFinderGUI:
    """Interfaz gráfica del módulo Idea Finder."""
    
    def __init__(self, root, embedded=False, parent_frame=None):
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame
        
        # Estado
        self.perfil_actual = None
        self.perfil_nombre = None
        
        # Frame principal
        if embedded and parent_frame:
            self.main_frame = parent_frame
        else:
            self.main_frame = tk.Frame(root, bg=THEME["bg_dark"])
            self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        self._crear_interfaz()
    
    def _crear_interfaz(self):
        """Crea la interfaz principal."""
        # Header
        header = tk.Frame(self.main_frame, bg=THEME["bg_dark"])
        header.pack(fill=tk.X, padx=20, pady=(20, 10))
        
        tk.Label(header, text="💡 Idea Finder",
                bg=THEME["bg_dark"], fg=THEME["accent_cyan"],
                font=FONTS["title"]).pack(side=tk.LEFT)
        
        tk.Label(header, text=f"v{VERSION} - Encuentra ideas que funcionarán para TU audiencia",
                bg=THEME["bg_dark"], fg=THEME["accent_orange"],
                font=FONTS["small"]).pack(side=tk.LEFT, padx=20)
        
        # ═══════════════════════════════════════════════════════════════
        # FLUJO GUIADO (NUEVO)
        # ═══════════════════════════════════════════════════════════════
        flujo_frame = tk.Frame(self.main_frame, bg=THEME["bg_medium"], padx=15, pady=10)
        flujo_frame.pack(fill=tk.X, padx=20, pady=(10, 5))
        
        tk.Label(flujo_frame, text="📍 FLUJO:", 
                bg=THEME["bg_medium"], fg=THEME["accent_yellow"],
                font=FONTS["heading"]).pack(side=tk.LEFT)
        
        pasos_flujo = [
            ("1. Extraer Fórmula", "Analiza tu canal"),
            ("→", ""),
            ("2. Guardar Perfil", "Guarda la fórmula"),
            ("→", ""),
            ("3. Generar/Validar", "Crea ideas nuevas"),
        ]
        
        for texto, desc in pasos_flujo:
            if texto == "→":
                tk.Label(flujo_frame, text=" → ", 
                        bg=THEME["bg_medium"], fg=THEME["text_muted"],
                        font=FONTS["body"]).pack(side=tk.LEFT, padx=5)
            else:
                step_f = tk.Frame(flujo_frame, bg=THEME["bg_medium"])
                step_f.pack(side=tk.LEFT, padx=10)
                tk.Label(step_f, text=texto, 
                        bg=THEME["bg_medium"], fg=THEME["text_primary"],
                        font=FONTS["body"]).pack()
                if desc:
                    tk.Label(step_f, text=desc, 
                            bg=THEME["bg_medium"], fg=THEME["text_muted"],
                            font=FONTS["small"]).pack()
        
        # Indicador de perfil activo
        self.lbl_perfil_header = tk.Label(flujo_frame, text="⚠️ Sin perfil", 
                bg=THEME["bg_medium"], fg=THEME["accent_red"],
                font=FONTS["heading"])
        self.lbl_perfil_header.pack(side=tk.RIGHT, padx=10)
        
        # Notebook principal
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Pestañas reorganizadas para flujo más claro
        self._crear_tab_inicio_rapido()   # NUEVO - Guía de inicio
        self._crear_tab_extraer_formula()
        self._crear_tab_perfiles()
        self._crear_tab_generar_ideas()
        self._crear_tab_validar_idea()
        self._crear_tab_nichos_adyacentes()
        self._crear_tab_evaluar_outlier()
        self._crear_tab_canal_nuevo()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB: INICIO RÁPIDO (NUEVO)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_inicio_rapido(self):
        """Tab de inicio con guía paso a paso."""
        tab = tk.Frame(self.notebook, bg=THEME["bg_dark"])
        self.notebook.add(tab, text="🚀 EMPEZAR AQUÍ")
        
        # Scrollable
        canvas = tk.Canvas(tab, bg=THEME["bg_dark"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=THEME["bg_dark"])
        
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # ═══════════════════════════════════════════════════════════════
        # HEADER - QUÉ ES IDEA FINDER
        # ═══════════════════════════════════════════════════════════════
        
        tk.Label(scrollable, text="💡 ¿QUÉ ES IDEA FINDER?", 
                bg=THEME["bg_dark"], fg=THEME["accent_cyan"],
                font=FONTS["title"]).pack(pady=(20, 10), padx=40, anchor="w")
        
        descripcion = """Idea Finder analiza tu canal y extrae tu "FÓRMULA GANADORA" - los patrones que hacen que tus videos funcionen.
Con esa fórmula, genera ideas nuevas que ENCAJAN con tu audiencia, en vez de ideas genéricas.

🎯 RESULTADO: Ideas personalizadas que tienen más probabilidad de funcionar porque siguen los patrones de tus éxitos."""
        
        tk.Label(scrollable, text=descripcion, 
                bg=THEME["bg_dark"], fg=THEME["text_secondary"],
                font=FONTS["body"], justify="left", wraplength=900).pack(padx=40, anchor="w")
        
        # ═══════════════════════════════════════════════════════════════
        # CUÁNDO USAR CADA COSA
        # ═══════════════════════════════════════════════════════════════
        
        tk.Label(scrollable, text="📋 ¿CUÁNDO USAR CADA PESTAÑA?", 
                bg=THEME["bg_dark"], fg=THEME["accent_orange"],
                font=FONTS["subtitle"]).pack(pady=(30, 15), padx=40, anchor="w")
        
        casos_uso = [
            ("🔬 Extraer Fórmula", "PRIMERA VEZ que usas Idea Finder", 
             "Analiza tus 3-5 mejores videos y extrae qué tienen en común: temas, tono, formato, hooks, etc."),
            ("📁 Perfiles", "Para GUARDAR y CARGAR fórmulas", 
             "Guarda la fórmula extraída para no tener que analizarla cada vez. Puedes tener varios perfiles."),
            ("🚀 Generar Ideas", "Cuando NECESITAS IDEAS NUEVAS", 
             "Con tu perfil cargado, genera ideas que encajan con lo que ya funciona en tu canal."),
            ("✅ Validar Idea", "Cuando TIENES UNA IDEA y no sabes si funcionará", 
             "Claude analiza si tu idea encaja con tu fórmula ganadora y te dice qué ajustar."),
            ("🔍 Nichos Adyacentes", "Cuando quieres EXPANDIR a temas relacionados", 
             "Descubre nichos cercanos al tuyo donde podrías crecer sin perder tu audiencia."),
            ("⚡ Evaluar Outlier", "Cuando encuentras un VIDEO VIRAL de otro canal", 
             "Analiza si ese video viral podría funcionar en TU canal con TU audiencia."),
            ("🆕 Canal Nuevo", "Si NO TIENES canal o empiezas DE CERO", 
             "Define tu nicho y audiencia desde cero, sin necesidad de videos previos."),
        ]
        
        for pestana, cuando, para_que in casos_uso:
            caso_frame = tk.Frame(scrollable, bg=THEME["bg_light"], padx=15, pady=10)
            caso_frame.pack(fill="x", padx=40, pady=5)
            
            tk.Label(caso_frame, text=pestana, 
                    bg=THEME["bg_light"], fg=THEME["accent_cyan"],
                    font=FONTS["heading"]).pack(anchor="w")
            
            tk.Label(caso_frame, text=f"📅 CUÁNDO: {cuando}", 
                    bg=THEME["bg_light"], fg=THEME["accent_yellow"],
                    font=FONTS["small"]).pack(anchor="w", pady=(5, 0))
            
            tk.Label(caso_frame, text=f"🎯 PARA QUÉ: {para_que}", 
                    bg=THEME["bg_light"], fg=THEME["text_secondary"],
                    font=FONTS["small"]).pack(anchor="w")
        
        # ═══════════════════════════════════════════════════════════════
        # FLUJO PRINCIPAL PASO A PASO
        # ═══════════════════════════════════════════════════════════════
        
        tk.Label(scrollable, text="🚀 FLUJO PRINCIPAL (Primera vez)", 
                bg=THEME["bg_dark"], fg=THEME["accent_green"],
                font=FONTS["subtitle"]).pack(pady=(30, 15), padx=40, anchor="w")
        
        pasos = [
            ("1", "🔬 EXTRAER TU FÓRMULA", 
             "1. Ve a la pestaña 'Extraer Fórmula'\n"
             "2. Escribe el nombre de tu canal\n"
             "3. Pega los TÍTULOS de tus 3-5 videos TOP (los que mejor funcionaron)\n"
             "4. Haz clic en GENERAR PROMPT\n"
             "5. COPIA el prompt y pégalo en Claude.ai\n"
             "6. Claude te devolverá un JSON con tu FÓRMULA GANADORA",
             THEME["accent_purple"], "Extraer Fórmula"),
            
            ("2", "💾 GUARDAR COMO PERFIL",
             "1. Cuando Claude te devuelva el JSON, CÓPIALO\n"
             "2. Vuelve a STUD.I.A y pégalo en el área de respuesta\n"
             "3. Escribe un nombre para el perfil (ej: 'Mi Canal Anime')\n"
             "4. Haz clic en GUARDAR COMO PERFIL\n"
             "5. Tu fórmula queda guardada para siempre",
             THEME["accent_green"], None),
            
            ("3", "🚀 GENERAR IDEAS",
             "1. Ve a la pestaña 'Generar Ideas'\n"
             "2. Asegúrate de que tu perfil está CARGADO (aparece arriba a la derecha)\n"
             "3. Elige cuántas ideas quieres (3-10)\n"
             "4. Haz clic en GENERAR PROMPT → Cópialo → Pégalo en Claude\n"
             "5. Claude te dará ideas que ENCAJAN con tu audiencia",
             THEME["accent_orange"], "Generar Ideas"),
        ]
        
        pasos_frame = tk.Frame(scrollable, bg=THEME["bg_dark"])
        pasos_frame.pack(fill="x", padx=40)
        
        for num, titulo, desc, color, tab_destino in pasos:
            paso_frame = tk.Frame(pasos_frame, bg=THEME["bg_light"], padx=20, pady=15)
            paso_frame.pack(fill="x", pady=8)
            
            # Número
            num_label = tk.Label(paso_frame, text=num, 
                    bg=color, fg="white",
                    font=("Segoe UI", 20, "bold"), width=3)
            num_label.pack(side="left", padx=(0, 15))
            
            # Texto
            texto_frame = tk.Frame(paso_frame, bg=THEME["bg_light"])
            texto_frame.pack(side="left", fill="both", expand=True)
            
            tk.Label(texto_frame, text=titulo, 
                    bg=THEME["bg_light"], fg=color,
                    font=FONTS["heading"]).pack(anchor="w")
            
            tk.Label(texto_frame, text=desc, 
                    bg=THEME["bg_light"], fg=THEME["text_secondary"],
                    font=FONTS["body"], justify="left").pack(anchor="w", pady=5)
            
            # Botón de ir
            if tab_destino:
                tk.Button(paso_frame, text=f"IR →", 
                         command=lambda t=tab_destino: self._ir_a_tab(t),
                         bg=color, fg="white",
                         font=FONTS["body"], bd=0, padx=15, pady=8, cursor="hand2").pack(side="right")
        
        # ═══════════════════════════════════════════════════════════════
        # TIPS
        # ═══════════════════════════════════════════════════════════════
        
        tip_frame = tk.Frame(scrollable, bg=THEME["bg_medium"], padx=15, pady=15)
        tip_frame.pack(fill="x", padx=40, pady=20)
        
        tk.Label(tip_frame, text="💡 TIPS IMPORTANTES", 
                bg=THEME["bg_medium"], fg=THEME["accent_yellow"],
                font=FONTS["heading"]).pack(anchor="w")
        
        tips = """• ¿Canal NUEVO sin videos? → Usa la pestaña 'Canal Nuevo' en su lugar
• ¿Ya tienes perfil guardado? → Cárgalo desde 'Perfiles' y ve directo a 'Generar Ideas'
• ¿Encontraste un video viral? → Usa 'Evaluar Outlier' para ver si te conviene copiarlo
• Los prompts se copian y pegan en Claude.ai (necesitas cuenta gratuita)"""
        
        tk.Label(tip_frame, text=tips, 
                bg=THEME["bg_medium"], fg=THEME["text_secondary"],
                font=FONTS["small"], justify="left").pack(anchor="w", pady=(5, 0))
    
    def _ir_a_tab(self, nombre_tab):
        """Navega a una pestaña por nombre."""
        for i in range(self.notebook.index("end")):
            tab_text = self.notebook.tab(i, "text")
            if nombre_tab.lower() in tab_text.lower():
                self.notebook.select(i)
                return
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB: GESTIÓN DE PERFILES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_perfiles(self):
        """Tab para gestionar perfiles de canales."""
        tab = tk.Frame(self.notebook, bg=THEME["bg_dark"])
        self.notebook.add(tab, text="📁 Perfiles")
        
        # Frame izquierdo - Lista de perfiles
        left = tk.LabelFrame(tab, text=" 📂 Perfiles Guardados ", bg=THEME["bg_dark"],
                              fg=THEME["accent_cyan"], font=FONTS["heading"])
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Lista
        self.lista_perfiles = tk.Listbox(left, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                          font=FONTS["body"], height=15, selectmode=tk.SINGLE)
        self.lista_perfiles.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.lista_perfiles.bind('<<ListboxSelect>>', self._on_select_perfil)
        
        btn_frame = tk.Frame(left, bg=THEME["bg_dark"])
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        tk.Button(btn_frame, text="🔄 Actualizar", command=self._cargar_lista_perfiles,
                 bg=THEME["accent_cyan"], fg=THEME["bg_dark"],
                 font=FONTS["body"], cursor="hand2").pack(side=tk.LEFT, padx=2)
        
        tk.Button(btn_frame, text="📂 Cargar", command=self._cargar_perfil,
                 bg=THEME["accent_green"], fg=THEME["bg_dark"],
                 font=FONTS["body"], cursor="hand2").pack(side=tk.LEFT, padx=2)
        
        tk.Button(btn_frame, text="🗑️ Eliminar", command=self._eliminar_perfil,
                 bg=THEME["accent_red"], fg=THEME["text_primary"],
                 font=FONTS["body"], cursor="hand2").pack(side=tk.LEFT, padx=2)
        
        # Frame derecho - Perfil actual
        right = tk.LabelFrame(tab, text=" 📋 Perfil Actual ", bg=THEME["bg_dark"],
                               fg=THEME["accent_purple"], font=FONTS["heading"])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.lbl_perfil_actual = tk.Label(right, text="Ningún perfil cargado",
                                           bg=THEME["bg_dark"], fg=THEME["text_muted"],
                                           font=FONTS["heading"])
        self.lbl_perfil_actual.pack(pady=10)
        
        self.txt_perfil_preview = scrolledtext.ScrolledText(right, bg=THEME["bg_input"],
                                                             fg=THEME["text_primary"],
                                                             font=FONTS["mono_small"],
                                                             height=15, wrap=tk.WORD)
        self.txt_perfil_preview.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Cargar lista inicial
        self._cargar_lista_perfiles()
    
    def _cargar_lista_perfiles(self):
        """Carga la lista de perfiles disponibles."""
        self.lista_perfiles.delete(0, tk.END)
        
        if PERFILES_DIR.exists():
            for f in PERFILES_DIR.glob("*.json"):
                self.lista_perfiles.insert(tk.END, f.stem)
    
    def _on_select_perfil(self, event):
        """Al seleccionar un perfil de la lista."""
        sel = self.lista_perfiles.curselection()
        if not sel:
            return
        
        nombre = self.lista_perfiles.get(sel[0])
        path = PERFILES_DIR / f"{nombre}.json"
        
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.txt_perfil_preview.delete(1.0, tk.END)
            self.txt_perfil_preview.insert(tk.END, json.dumps(data, indent=2, ensure_ascii=False))
    
    def _cargar_perfil(self):
        """Carga el perfil seleccionado como activo."""
        sel = self.lista_perfiles.curselection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecciona un perfil de la lista")
            return
        
        nombre = self.lista_perfiles.get(sel[0])
        path = PERFILES_DIR / f"{nombre}.json"
        
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                self.perfil_actual = json.load(f)
            
            self.perfil_nombre = nombre
            self.lbl_perfil_actual.config(text=f"✅ {nombre}", fg=THEME["accent_green"])
            
            # Actualizar labels en otras pestañas
            self.lbl_perfil_validar.config(text=f"✅ {nombre}", fg=THEME["accent_green"])
            self.lbl_perfil_generar.config(text=f"✅ {nombre}", fg=THEME["accent_green"])
            self.lbl_perfil_outlier.config(text=f"✅ {nombre}", fg=THEME["accent_green"])
            
            # Actualizar header
            self.lbl_perfil_header.config(text=f"✅ Perfil: {nombre}", fg=THEME["accent_green"])
            
            messagebox.showinfo("Perfil Cargado", 
                f"Perfil '{nombre}' cargado.\n\n"
                "Ahora puedes usar las pestañas de Validar Idea y Generar Ideas.")
    
    def _eliminar_perfil(self):
        """Elimina el perfil seleccionado."""
        sel = self.lista_perfiles.curselection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecciona un perfil de la lista")
            return
        
        nombre = self.lista_perfiles.get(sel[0])
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar perfil '{nombre}'?"):
            path = PERFILES_DIR / f"{nombre}.json"
            if path.exists():
                path.unlink()
            
            if self.perfil_nombre == nombre:
                self.perfil_actual = None
                self.perfil_nombre = None
                self.lbl_perfil_actual.config(text="Ningún perfil cargado", fg=THEME["text_muted"])
            
            self._cargar_lista_perfiles()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB: EXTRAER FÓRMULA (Canal con audiencia)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_extraer_formula(self):
        """Tab para extraer fórmula - VERSIÓN GUIADA PASO A PASO."""
        tab = tk.Frame(self.notebook, bg=THEME["bg_dark"])
        self.notebook.add(tab, text="🔬 Extraer Fórmula")
        
        # Canvas con scroll
        canvas = tk.Canvas(tab, bg=THEME["bg_dark"], highlightthickness=0)
        scrollbar = tk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=THEME["bg_dark"])
        
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind mousewheel
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        main = scrollable
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 1: DATOS DEL CANAL
        # ═══════════════════════════════════════════════════════════════
        paso1 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso1.pack(fill=tk.X, padx=20, pady=10)
        
        # Header paso 1
        header1 = tk.Frame(paso1, bg=THEME["bg_light"])
        header1.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header1, text="1", bg=THEME["accent_purple"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header1, text="DATOS DE TU CANAL", bg=THEME["bg_light"], 
                fg=THEME["accent_purple"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        # Campos
        campos1 = tk.Frame(paso1, bg=THEME["bg_light"])
        campos1.pack(fill=tk.X)
        
        # Fila 1
        f1 = tk.Frame(campos1, bg=THEME["bg_light"])
        f1.pack(fill=tk.X, pady=5)
        
        tk.Label(f1, text="Nombre del canal:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=15, anchor="e").pack(side=tk.LEFT)
        self.entry_nombre_canal = tk.Entry(f1, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                            font=FONTS["body"], width=30)
        self.entry_nombre_canal.pack(side=tk.LEFT, padx=10)
        
        tk.Label(f1, text="Nicho:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT, padx=(20, 0))
        self.entry_nicho = tk.Entry(f1, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                     font=FONTS["body"], width=25)
        self.entry_nicho.pack(side=tk.LEFT, padx=10)
        
        # Fila 2
        f2 = tk.Frame(campos1, bg=THEME["bg_light"])
        f2.pack(fill=tk.X, pady=5)
        
        tk.Label(f2, text="Idioma:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=15, anchor="e").pack(side=tk.LEFT)
        self.combo_idioma = ttk.Combobox(f2, values=["español", "inglés"], width=12)
        self.combo_idioma.pack(side=tk.LEFT, padx=10)
        self.combo_idioma.set("español")
        
        tk.Label(f2, text="Tipo:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT, padx=(20, 0))
        self.combo_tipo = ttk.Combobox(f2, values=[
            "What Ifs/Escenarios", "Análisis/Explicaciones", "Rankings/Tops",
            "Tutoriales/Guías", "Entretenimiento", "Noticias", "Reviews", "Otro"
        ], width=20)
        self.combo_tipo.pack(side=tk.LEFT, padx=10)
        
        tk.Label(f2, text="Audiencia:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT, padx=(20, 0))
        self.combo_audiencia = ttk.Combobox(f2, values=[
            "Casual/General", "Fans/Conocedores", "Hardcore/Expertos", "Niños/Jóvenes", "Adultos"
        ], width=15)
        self.combo_audiencia.pack(side=tk.LEFT, padx=10)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 2: VIDEOS TOP (con miniaturas)
        # ═══════════════════════════════════════════════════════════════
        paso2 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso2.pack(fill=tk.X, padx=20, pady=10)
        
        # Header paso 2
        header2 = tk.Frame(paso2, bg=THEME["bg_light"])
        header2.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header2, text="2", bg=THEME["accent_green"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header2, text="TUS 3-5 VIDEOS TOP (los que mejor funcionaron)", 
                bg=THEME["bg_light"], fg=THEME["accent_green"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        tk.Label(paso2, text="💡 Añade título, views Y miniatura de cada video para un análisis completo",
                bg=THEME["bg_light"], fg=THEME["accent_yellow"], font=FONTS["small"]).pack(anchor=tk.W)
        
        # Frame para los videos
        self.videos_entries = []
        self.miniaturas_paths = [None, None, None, None, None]
        self.miniaturas_labels = []
        
        for i in range(5):
            video_frame = tk.Frame(paso2, bg=THEME["bg_medium"], padx=10, pady=10)
            video_frame.pack(fill=tk.X, pady=5)
            
            # Número
            tk.Label(video_frame, text=f"VIDEO {i+1}", bg=THEME["bg_medium"],
                    fg=THEME["accent_cyan"], font=FONTS["heading"]).pack(anchor=tk.W)
            
            # Fila título + views
            row = tk.Frame(video_frame, bg=THEME["bg_medium"])
            row.pack(fill=tk.X, pady=5)
            
            tk.Label(row, text="Título:", bg=THEME["bg_medium"],
                    fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT)
            titulo_entry = tk.Entry(row, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                     font=FONTS["body"], width=50)
            titulo_entry.pack(side=tk.LEFT, padx=10)
            
            tk.Label(row, text="Views:", bg=THEME["bg_medium"],
                    fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT)
            views_entry = tk.Entry(row, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                    font=FONTS["body"], width=12)
            views_entry.pack(side=tk.LEFT, padx=10)
            
            self.videos_entries.append((titulo_entry, views_entry))
            
            # Fila miniatura
            mini_row = tk.Frame(video_frame, bg=THEME["bg_medium"])
            mini_row.pack(fill=tk.X, pady=5)
            
            btn_mini = tk.Button(mini_row, text="📷 Subir Miniatura", 
                               command=lambda idx=i: self._subir_miniatura(idx),
                               bg=THEME["accent_pink"], fg="white",
                               font=FONTS["small"], cursor="hand2")
            btn_mini.pack(side=tk.LEFT)
            
            lbl_mini = tk.Label(mini_row, text="Sin imagen", bg=THEME["bg_medium"],
                               fg=THEME["text_muted"], font=FONTS["small"])
            lbl_mini.pack(side=tk.LEFT, padx=10)
            self.miniaturas_labels.append(lbl_mini)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 3: GENERAR PROMPT
        # ═══════════════════════════════════════════════════════════════
        paso3 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso3.pack(fill=tk.X, padx=20, pady=10)
        
        header3 = tk.Frame(paso3, bg=THEME["bg_light"])
        header3.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header3, text="3", bg=THEME["accent_orange"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header3, text="GENERAR PROMPT Y COPIAR", bg=THEME["bg_light"], 
                fg=THEME["accent_orange"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        btn_frame3 = tk.Frame(paso3, bg=THEME["bg_light"])
        btn_frame3.pack(fill=tk.X, pady=10)
        
        tk.Button(btn_frame3, text="📋 GENERAR PROMPT", command=self._generar_prompt_formula,
                 bg=THEME["accent_purple"], fg="white",
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT)
        
        tk.Button(btn_frame3, text="📋 COPIAR PROMPT", command=self._copiar_prompt_formula,
                 bg=THEME["accent_orange"], fg=THEME["bg_dark"],
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT, padx=10)
        
        # Instrucciones
        instr3 = tk.Frame(paso3, bg=THEME["bg_medium"], padx=10, pady=10)
        instr3.pack(fill=tk.X, pady=5)
        
        tk.Label(instr3, text="⚠️ IMPORTANTE: Después de copiar el prompt, ve a Claude y:", 
                bg=THEME["bg_medium"], fg=THEME["accent_yellow"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(instr3, text="   1. Pega el prompt", 
                bg=THEME["bg_medium"], fg=THEME["text_primary"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(instr3, text="   2. ADJUNTA las miniaturas que subiste (arrástralas al chat)", 
                bg=THEME["bg_medium"], fg=THEME["text_primary"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(instr3, text="   3. Envía y espera el análisis", 
                bg=THEME["bg_medium"], fg=THEME["text_primary"], font=FONTS["body"]).pack(anchor=tk.W)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 4: PEGAR RESULTADO
        # ═══════════════════════════════════════════════════════════════
        paso4 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso4.pack(fill=tk.X, padx=20, pady=10)
        
        header4 = tk.Frame(paso4, bg=THEME["bg_light"])
        header4.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header4, text="4", bg=THEME["accent_cyan"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header4, text="PEGAR RESULTADO DE CLAUDE", bg=THEME["bg_light"], 
                fg=THEME["accent_cyan"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        tk.Label(paso4, text="Copia el JSON que te devuelve Claude y pégalo aquí:",
                bg=THEME["bg_light"], fg=THEME["text_muted"], font=FONTS["small"]).pack(anchor=tk.W)
        
        self.txt_resultado_formula = scrolledtext.ScrolledText(paso4, bg=THEME["bg_input"],
                                                                fg=THEME["text_primary"], font=FONTS["mono_small"],
                                                                height=8, wrap=tk.WORD)
        self.txt_resultado_formula.pack(fill=tk.X, pady=10)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 5: GUARDAR PERFIL
        # ═══════════════════════════════════════════════════════════════
        paso5 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso5.pack(fill=tk.X, padx=20, pady=10)
        
        header5 = tk.Frame(paso5, bg=THEME["bg_light"])
        header5.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header5, text="5", bg=THEME["accent_green"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header5, text="GUARDAR COMO PERFIL", bg=THEME["bg_light"], 
                fg=THEME["accent_green"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        save_row = tk.Frame(paso5, bg=THEME["bg_light"])
        save_row.pack(fill=tk.X, pady=10)
        
        tk.Label(save_row, text="Nombre del perfil:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT)
        self.entry_nombre_perfil = tk.Entry(save_row, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                             font=FONTS["body"], width=30)
        self.entry_nombre_perfil.pack(side=tk.LEFT, padx=10)
        
        tk.Button(save_row, text="💾 GUARDAR PERFIL", command=self._guardar_perfil_formula,
                 bg=THEME["accent_green"], fg="white",
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT, padx=10)
        
        # Resultado final
        tk.Label(paso5, text="✅ Una vez guardado, podrás usar tu fórmula en 'Generar Ideas' y 'Validar Idea'",
                bg=THEME["bg_light"], fg=THEME["accent_green"], font=FONTS["body"]).pack(anchor=tk.W, pady=5)
        
        # Prompt generado (oculto)
        self.prompt_formula = ""
    
    def _subir_miniatura(self, idx):
        """Sube una miniatura para un video."""
        from tkinter import filedialog
        
        path = filedialog.askopenfilename(
            title=f"Selecciona miniatura del Video {idx+1}",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.webp"), ("Todos", "*.*")]
        )
        
        if path:
            self.miniaturas_paths[idx] = path
            # Mostrar solo el nombre del archivo
            nombre = Path(path).name
            if len(nombre) > 25:
                nombre = nombre[:22] + "..."
            self.miniaturas_labels[idx].config(text=f"✅ {nombre}", fg=THEME["accent_green"])
    
    def _generar_prompt_formula(self):
        """Genera el prompt para extraer fórmula."""
        nombre = self.entry_nombre_canal.get().strip()
        nicho = self.entry_nicho.get().strip()
        idioma = self.combo_idioma.get()
        tipo = self.combo_tipo.get()
        audiencia = self.combo_audiencia.get()
        
        if not nombre or not nicho:
            messagebox.showwarning("Aviso", "Rellena al menos nombre y nicho del canal")
            return
        
        # Recopilar videos de los campos individuales
        videos_texto = ""
        videos_count = 0
        for i, (titulo_entry, views_entry) in enumerate(self.videos_entries):
            titulo = titulo_entry.get().strip()
            views = views_entry.get().strip()
            if titulo:
                tiene_mini = "✅ CON MINIATURA" if self.miniaturas_paths[i] else "❌ SIN MINIATURA"
                videos_texto += f"{i+1}. {titulo} - {views or 'N/A'} views - {tiene_mini}\n"
                videos_count += 1
        
        if videos_count < 2:
            messagebox.showwarning("Aviso", "Añade al menos 2 videos TOP")
            return
        
        # Contar miniaturas
        miniaturas_count = sum(1 for p in self.miniaturas_paths if p)
        
        self.prompt_formula = PROMPT_EXTRAER_FORMULA.format(
            nombre_canal=nombre,
            nicho=nicho,
            idioma=idioma,
            tipo_contenido=tipo or "No especificado",
            audiencia=audiencia or "General",
            videos_top=videos_texto
        )
        
        # Añadir instrucción de miniaturas si hay alguna
        if miniaturas_count > 0:
            self.prompt_formula += f"""

═══════════════════════════════════════════════════════════════════════════════
MINIATURAS ADJUNTAS
═══════════════════════════════════════════════════════════════════════════════

He adjuntado {miniaturas_count} miniatura(s) de mis videos TOP.

ANALIZA TAMBIÉN LAS MINIATURAS para extraer:
- Patrón visual (colores dominantes, composición, estilo)
- Expresiones faciales si hay personajes
- Texto overlay usado (palabras, tamaño, posición)
- Relación entre título y miniatura (cómo se complementan)
- Elementos que generan curiosidad/clic

Incluye en tu análisis la FÓRMULA VISUAL además de la fórmula de ideas.
"""
        
        messagebox.showinfo("✅ Prompt Generado",
            f"Prompt generado con {videos_count} videos.\n\n"
            f"{'📷 ' + str(miniaturas_count) + ' miniatura(s) para adjuntar' if miniaturas_count > 0 else '⚠️ Sin miniaturas (análisis incompleto)'}\n\n"
            "Siguiente paso:\n"
            "1. Clic en 'COPIAR PROMPT'\n"
            "2. Ve a Claude\n"
            "3. Pega el prompt\n"
            f"{'4. ADJUNTA las ' + str(miniaturas_count) + ' miniaturas' if miniaturas_count > 0 else ''}")
    
    def _copiar_prompt_formula(self):
        """Copia el prompt de fórmula."""
        if self.prompt_formula:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.prompt_formula)
            messagebox.showinfo("Copiado", "Prompt copiado. Pégalo en Claude.")
        else:
            messagebox.showwarning("Aviso", "Primero genera el prompt")
    
    def _guardar_perfil_formula(self):
        """Guarda el resultado como perfil."""
        texto = self.txt_resultado_formula.get(1.0, tk.END).strip()
        
        if not texto:
            messagebox.showwarning("Aviso", "Pega el JSON del análisis primero (Paso 4)")
            return
        
        # Obtener nombre del perfil del campo
        nombre_perfil = self.entry_nombre_perfil.get().strip()
        if not nombre_perfil:
            messagebox.showwarning("Aviso", "Escribe un nombre para el perfil")
            return
        
        try:
            # Limpiar JSON
            if "```json" in texto:
                texto = texto.split("```json")[1].split("```")[0]
            elif "```" in texto:
                texto = texto.split("```")[1].split("```")[0]
            
            data = json.loads(texto.strip())
            
            # Usar nombre personalizado
            nombre = nombre_perfil.replace(" ", "_").lower()
            
            # Guardar
            path = PERFILES_DIR / f"{nombre}.json"
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            # Cargar como activo
            self.perfil_actual = data
            self.perfil_nombre = nombre
            self.lbl_perfil_actual.config(text=f"✅ {nombre}", fg=THEME["accent_green"])
            
            # Actualizar labels en otras pestañas
            self.lbl_perfil_validar.config(text=f"✅ {nombre}", fg=THEME["accent_green"])
            self.lbl_perfil_generar.config(text=f"✅ {nombre}", fg=THEME["accent_green"])
            self.lbl_perfil_outlier.config(text=f"✅ {nombre}", fg=THEME["accent_green"])
            
            # Actualizar header
            self.lbl_perfil_header.config(text=f"✅ Perfil: {nombre}", fg=THEME["accent_green"])
            
            self._cargar_lista_perfiles()
            
            messagebox.showinfo("✅ Guardado", 
                f"Perfil '{nombre}' guardado y cargado.\n\n"
                "Ahora puedes ir a:\n"
                "• 'Generar Ideas' para crear ideas nuevas\n"
                "• 'Validar Idea' para comprobar si una idea encaja")
            
        except json.JSONDecodeError as e:
            messagebox.showerror("Error", f"JSON inválido:\n{str(e)}\n\nAsegúrate de copiar el JSON completo de Claude.")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB: NICHOS ADYACENTES (NUEVO)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_nichos_adyacentes(self):
        """Tab para descubrir nichos adyacentes - VERSIÓN DEEP RESEARCH."""
        tab = tk.Frame(self.notebook, bg=THEME["bg_dark"])
        self.notebook.add(tab, text="🔍 Nichos Adyacentes")
        
        # Canvas con scroll
        canvas = tk.Canvas(tab, bg=THEME["bg_dark"], highlightthickness=0)
        scrollbar = tk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=THEME["bg_dark"])
        
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        main = scrollable
        
        # Título
        tk.Label(main, text="🔍 INVESTIGAR NICHOS ADYACENTES", bg=THEME["bg_dark"], 
                fg=THEME["accent_cyan"], font=FONTS["title"]).pack(pady=15)
        
        # Explicación
        explain = tk.Frame(main, bg=THEME["bg_medium"], padx=15, pady=10)
        explain.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(explain, text="💡 ¿QUÉ ES ESTO?", bg=THEME["bg_medium"],
                fg=THEME["accent_yellow"], font=FONTS["heading"]).pack(anchor=tk.W)
        tk.Label(explain, text="Claude usará DEEP RESEARCH para buscar en YouTube:", bg=THEME["bg_medium"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(explain, text="• Nichos SIMILARES al tuyo donde puedas 'robar' ideas", bg=THEME["bg_medium"],
                fg=THEME["text_secondary"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(explain, text="• Canales TOP en esos nichos para estudiar", bg=THEME["bg_medium"],
                fg=THEME["text_secondary"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(explain, text="• Videos OUTLIERS (virales) que puedas adaptar a tu canal", bg=THEME["bg_medium"],
                fg=THEME["text_secondary"], font=FONTS["body"]).pack(anchor=tk.W)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 1: TU NICHO
        # ═══════════════════════════════════════════════════════════════
        paso1 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso1.pack(fill=tk.X, padx=20, pady=10)
        
        header1 = tk.Frame(paso1, bg=THEME["bg_light"])
        header1.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header1, text="1", bg=THEME["accent_purple"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header1, text="DESCRIBE TU NICHO", bg=THEME["bg_light"], 
                fg=THEME["accent_purple"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        tk.Button(header1, text="🔄 Cargar desde Perfil", command=self._cargar_formula_desde_perfil,
                 bg=THEME["accent_cyan"], fg=THEME["bg_dark"],
                 font=FONTS["small"], cursor="hand2").pack(side=tk.RIGHT)
        
        # Campos
        row1 = tk.Frame(paso1, bg=THEME["bg_light"])
        row1.pack(fill=tk.X, pady=5)
        
        tk.Label(row1, text="Tu nicho:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=15, anchor="w").pack(side=tk.LEFT)
        self.entry_nicho_adj = tk.Entry(row1, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                         font=FONTS["body"], width=40)
        self.entry_nicho_adj.pack(side=tk.LEFT, padx=10)
        
        tk.Label(row1, text="(ej: 'Fútbol Análisis', 'Fútbol Análisis')", bg=THEME["bg_light"],
                fg=THEME["text_muted"], font=FONTS["small"]).pack(side=tk.LEFT)
        
        row2 = tk.Frame(paso1, bg=THEME["bg_light"])
        row2.pack(fill=tk.X, pady=5)
        
        tk.Label(row2, text="Tipo contenido:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=15, anchor="w").pack(side=tk.LEFT)
        self.combo_tipo_adj = ttk.Combobox(row2, values=[
            "What Ifs/Escenarios", "Análisis/Explicaciones", "Rankings/Tops",
            "Tutoriales/Guías", "Teorías", "Comparaciones", "Reviews", "Otro"
        ], width=25)
        self.combo_tipo_adj.pack(side=tk.LEFT, padx=10)
        
        tk.Label(row2, text="Audiencia:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT, padx=(20, 0))
        self.combo_audiencia_adj = ttk.Combobox(row2, values=[
            "Casual/General", "Fans/Conocedores", "Hardcore/Expertos", 
            "Niños/Jóvenes", "Adultos", "Gamers"
        ], width=18)
        self.combo_audiencia_adj.pack(side=tk.LEFT, padx=10)
        
        row3 = tk.Frame(paso1, bg=THEME["bg_light"])
        row3.pack(fill=tk.X, pady=5)
        
        tk.Label(row3, text="Idioma:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=15, anchor="w").pack(side=tk.LEFT)
        self.combo_idioma_adj = ttk.Combobox(row3, values=["español", "inglés", "ambos"], width=15)
        self.combo_idioma_adj.pack(side=tk.LEFT, padx=10)
        self.combo_idioma_adj.set("español")
        
        # Fórmula
        row4 = tk.Frame(paso1, bg=THEME["bg_light"])
        row4.pack(fill=tk.X, pady=5)
        
        tk.Label(row4, text="Tu fórmula:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=15, anchor="w").pack(side=tk.LEFT)
        self.txt_formula_adj = tk.Entry(row4, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                         font=FONTS["body"], width=70)
        self.txt_formula_adj.pack(side=tk.LEFT, padx=10)
        
        tk.Label(paso1, text="(ej: 'Personaje acumula poderes progresivamente hasta ser OP')",
                bg=THEME["bg_light"], fg=THEME["text_muted"], font=FONTS["small"]).pack(anchor=tk.W, padx=(125, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 2: GENERAR PROMPT
        # ═══════════════════════════════════════════════════════════════
        paso2 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso2.pack(fill=tk.X, padx=20, pady=10)
        
        header2 = tk.Frame(paso2, bg=THEME["bg_light"])
        header2.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header2, text="2", bg=THEME["accent_green"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header2, text="GENERA Y COPIA EL PROMPT", bg=THEME["bg_light"], 
                fg=THEME["accent_green"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        btn_row = tk.Frame(paso2, bg=THEME["bg_light"])
        btn_row.pack(fill=tk.X, pady=10)
        
        tk.Button(btn_row, text="📋 GENERAR PROMPT", command=self._generar_prompt_nichos,
                 bg=THEME["accent_purple"], fg="white",
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT)
        
        tk.Button(btn_row, text="📋 COPIAR PROMPT", command=self._copiar_prompt_nichos,
                 bg=THEME["accent_orange"], fg=THEME["bg_dark"],
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT, padx=10)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 3: USAR DEEP RESEARCH
        # ═══════════════════════════════════════════════════════════════
        paso3 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso3.pack(fill=tk.X, padx=20, pady=10)
        
        header3 = tk.Frame(paso3, bg=THEME["bg_light"])
        header3.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header3, text="3", bg=THEME["accent_orange"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header3, text="USA DEEP RESEARCH EN CLAUDE", bg=THEME["bg_light"], 
                fg=THEME["accent_orange"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        # Instrucciones visuales
        instr = tk.Frame(paso3, bg=THEME["bg_medium"], padx=15, pady=10)
        instr.pack(fill=tk.X, pady=5)
        
        tk.Label(instr, text="📱 EN CLAUDE:", bg=THEME["bg_medium"],
                fg=THEME["accent_yellow"], font=FONTS["heading"]).pack(anchor=tk.W)
        
        steps = [
            "1. Pega el prompt",
            "2. Antes de enviar, activa el modo 'Investigación' (Research)",
            "3. Espera 2-5 minutos mientras Claude busca en YouTube",
            "4. Recibirás: Nichos + Canales + Videos outliers para adaptar"
        ]
        for step in steps:
            tk.Label(instr, text=f"   {step}", bg=THEME["bg_medium"],
                    fg=THEME["text_primary"], font=FONTS["body"]).pack(anchor=tk.W)
        
        # Imagen/indicador visual
        tip_row = tk.Frame(paso3, bg=THEME["bg_light"])
        tip_row.pack(fill=tk.X, pady=10)
        
        tk.Label(tip_row, text="💡 El botón de Research está debajo del campo de texto en Claude", 
                bg=THEME["bg_light"], fg=THEME["accent_cyan"], font=FONTS["body"]).pack(side=tk.LEFT)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 4: RESULTADOS
        # ═══════════════════════════════════════════════════════════════
        paso4 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso4.pack(fill=tk.X, padx=20, pady=10)
        
        header4 = tk.Frame(paso4, bg=THEME["bg_light"])
        header4.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header4, text="4", bg=THEME["accent_cyan"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header4, text="PEGA LOS RESULTADOS (opcional)", bg=THEME["bg_light"], 
                fg=THEME["accent_cyan"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        self.txt_resultado_nichos = scrolledtext.ScrolledText(paso4, bg=THEME["bg_input"],
                                                               fg=THEME["text_primary"], font=FONTS["mono_small"],
                                                               height=10, wrap=tk.WORD)
        self.txt_resultado_nichos.pack(fill=tk.X, pady=10)
        
        # Qué hacer después
        next_frame = tk.Frame(main, bg=THEME["bg_medium"], padx=15, pady=10)
        next_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(next_frame, text="✅ SIGUIENTE PASO:", bg=THEME["bg_medium"],
                fg=THEME["accent_green"], font=FONTS["heading"]).pack(anchor=tk.W)
        tk.Label(next_frame, text="Cuando encuentres un video outlier interesante, ve a 'Evaluar Outlier' para ver si encaja con tu canal", 
                bg=THEME["bg_medium"], fg=THEME["text_primary"], font=FONTS["body"]).pack(anchor=tk.W)
        
        self.prompt_nichos = ""
    
    def _cargar_formula_desde_perfil(self):
        """Carga la fórmula del perfil activo."""
        if self.perfil_actual:
            formula = self.perfil_actual.get("formula_resumen", "")
            nicho = self.perfil_actual.get("nicho", "")
            
            self.txt_formula_adj.delete(0, tk.END)
            self.txt_formula_adj.insert(0, formula)
            
            self.entry_nicho_adj.delete(0, tk.END)
            self.entry_nicho_adj.insert(0, nicho)
            
            messagebox.showinfo("Cargado", f"Fórmula cargada desde perfil '{self.perfil_nombre}'")
        else:
            messagebox.showwarning("Aviso", "No hay perfil cargado. Ve a Perfiles y carga uno.")
    
    def _generar_prompt_nichos(self):
        """Genera el prompt para encontrar nichos adyacentes."""
        nicho = self.entry_nicho_adj.get().strip()
        tipo = self.combo_tipo_adj.get()
        audiencia = self.combo_audiencia_adj.get()
        idioma = self.combo_idioma_adj.get()
        formula = self.txt_formula_adj.get().strip()
        
        if not nicho:
            messagebox.showwarning("Aviso", "Escribe tu nicho (ej: 'Fútbol Análisis')")
            return
        
        if "Se llenará" in formula or not formula:
            formula = "No especificada - analizar basándose en el nicho"
        
        self.prompt_nichos = PROMPT_NICHOS_ADYACENTES.format(
            nicho=nicho,
            tipo_contenido=tipo or "No especificado",
            audiencia=audiencia or "General",
            idioma=idioma,
            formula_resumen=formula
        )
        
        messagebox.showinfo("✅ Prompt Generado para Deep Research",
            "Prompt generado.\n\n"
            "IMPORTANTE:\n"
            "1. Copia el prompt\n"
            "2. Ve a Claude\n"
            "3. Activa el modo 'Investigación' (Research)\n"
            "4. Pega el prompt y envía\n\n"
            "Claude buscará en YouTube nichos, canales y outliers para ti.")
    
    def _copiar_prompt_nichos(self):
        """Copia el prompt de nichos adyacentes."""
        if self.prompt_nichos:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.prompt_nichos)
            messagebox.showinfo("Copiado", "Prompt copiado.")
        else:
            messagebox.showwarning("Aviso", "Primero genera el prompt")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB: EVALUAR OUTLIER (NUEVO)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_evaluar_outlier(self):
        """Tab para evaluar si un outlier encaja - VERSIÓN GUIADA."""
        tab = tk.Frame(self.notebook, bg=THEME["bg_dark"])
        self.notebook.add(tab, text="⚡ Evaluar Outlier")
        
        # Canvas con scroll
        canvas = tk.Canvas(tab, bg=THEME["bg_dark"], highlightthickness=0)
        scrollbar = tk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=THEME["bg_dark"])
        
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        main = scrollable
        
        # Título
        tk.Label(main, text="⚡ EVALUAR SI UN OUTLIER ENCAJA CON TU CANAL", bg=THEME["bg_dark"], 
                fg=THEME["accent_cyan"], font=FONTS["title"]).pack(pady=15)
        
        # Explicación
        explain = tk.Frame(main, bg=THEME["bg_medium"], padx=15, pady=10)
        explain.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(explain, text="💡 ¿QUÉ ES UN OUTLIER?", bg=THEME["bg_medium"],
                fg=THEME["accent_yellow"], font=FONTS["heading"]).pack(anchor=tk.W)
        tk.Label(explain, text="Un video que tiene MUCHAS MÁS VIEWS que el promedio del canal.", bg=THEME["bg_medium"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(explain, text="Aquí evaluamos si ese concepto ENCAJA con TU fórmula antes de adaptarlo.", bg=THEME["bg_medium"],
                fg=THEME["text_secondary"], font=FONTS["body"]).pack(anchor=tk.W)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 1: VERIFICAR PERFIL
        # ═══════════════════════════════════════════════════════════════
        paso1 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso1.pack(fill=tk.X, padx=20, pady=10)
        
        header1 = tk.Frame(paso1, bg=THEME["bg_light"])
        header1.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header1, text="1", bg=THEME["accent_purple"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header1, text="VERIFICA TU PERFIL", bg=THEME["bg_light"], 
                fg=THEME["accent_purple"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        perfil_row = tk.Frame(paso1, bg=THEME["bg_light"])
        perfil_row.pack(fill=tk.X, pady=5)
        
        tk.Label(perfil_row, text="Perfil activo:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT)
        
        self.lbl_perfil_outlier = tk.Label(perfil_row, text="⚠️ Ninguno - Ve a 'Extraer Fórmula' primero",
                                            bg=THEME["bg_light"], fg=THEME["accent_red"],
                                            font=FONTS["heading"])
        self.lbl_perfil_outlier.pack(side=tk.LEFT, padx=10)
        
        tk.Button(perfil_row, text="📂 Cargar Perfil", command=lambda: self._ir_a_tab("Perfiles"),
                 bg=THEME["accent_cyan"], fg=THEME["bg_dark"],
                 font=FONTS["small"], cursor="hand2").pack(side=tk.RIGHT)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 2: DATOS DEL OUTLIER
        # ═══════════════════════════════════════════════════════════════
        paso2 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso2.pack(fill=tk.X, padx=20, pady=10)
        
        header2 = tk.Frame(paso2, bg=THEME["bg_light"])
        header2.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header2, text="2", bg=THEME["accent_green"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header2, text="DESCRIBE EL OUTLIER QUE ENCONTRASTE", bg=THEME["bg_light"], 
                fg=THEME["accent_green"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        # Título del outlier
        row1 = tk.Frame(paso2, bg=THEME["bg_light"])
        row1.pack(fill=tk.X, pady=5)
        
        tk.Label(row1, text="Título del video:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=15, anchor="w").pack(side=tk.LEFT)
        self.entry_titulo_outlier = tk.Entry(row1, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                              font=FONTS["body"], width=60)
        self.entry_titulo_outlier.pack(side=tk.LEFT, padx=10)
        
        # Views y Canal
        row2 = tk.Frame(paso2, bg=THEME["bg_light"])
        row2.pack(fill=tk.X, pady=5)
        
        tk.Label(row2, text="Views:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=15, anchor="w").pack(side=tk.LEFT)
        self.entry_views_outlier = tk.Entry(row2, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                             font=FONTS["body"], width=15)
        self.entry_views_outlier.pack(side=tk.LEFT, padx=10)
        
        tk.Label(row2, text="Canal:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT, padx=(20, 0))
        self.entry_canal_outlier = tk.Entry(row2, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                             font=FONTS["body"], width=25)
        self.entry_canal_outlier.pack(side=tk.LEFT, padx=10)
        
        # Nicho del canal
        row3 = tk.Frame(paso2, bg=THEME["bg_light"])
        row3.pack(fill=tk.X, pady=5)
        
        tk.Label(row3, text="Nicho del canal:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=15, anchor="w").pack(side=tk.LEFT)
        self.entry_nicho_outlier = tk.Entry(row3, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                             font=FONTS["body"], width=30)
        self.entry_nicho_outlier.pack(side=tk.LEFT, padx=10)
        
        tk.Label(row3, text="(ej: 'Baloncesto Teorías')", bg=THEME["bg_light"],
                fg=THEME["text_muted"], font=FONTS["small"]).pack(side=tk.LEFT)
        
        # ═══ NUEVOS CAMPOS v18: Datos para detección trending/evergreen ═══
        datos_extra = tk.Frame(paso2, bg=THEME["bg_light"])
        datos_extra.pack(fill=tk.X, pady=10)
        
        tk.Label(datos_extra, text="📊 DATOS ADICIONALES (mejora la precisión):", 
                bg=THEME["bg_light"], fg=THEME["accent_cyan"], font=FONTS["heading"]).pack(anchor=tk.W)
        
        row_extra = tk.Frame(datos_extra, bg=THEME["bg_light"])
        row_extra.pack(fill=tk.X, pady=5)
        
        # Fecha publicación
        tk.Label(row_extra, text="Fecha publicación:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT)
        self.entry_fecha_outlier = tk.Entry(row_extra, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                             font=FONTS["body"], width=15)
        self.entry_fecha_outlier.pack(side=tk.LEFT, padx=5)
        self.entry_fecha_outlier.insert(0, "DD/MM/AAAA")
        self.entry_fecha_outlier.bind("<FocusIn>", lambda e: self._clear_placeholder_outlier(self.entry_fecha_outlier, "DD/"))
        
        # Promedio del canal
        tk.Label(row_extra, text="Promedio canal:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT, padx=(15, 0))
        self.entry_promedio_outlier = tk.Entry(row_extra, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                                font=FONTS["body"], width=12)
        self.entry_promedio_outlier.pack(side=tk.LEFT, padx=5)
        self.entry_promedio_outlier.insert(0, "ej: 50000")
        self.entry_promedio_outlier.bind("<FocusIn>", lambda e: self._clear_placeholder_outlier(self.entry_promedio_outlier, "ej:"))
        
        # Multiplicador
        tk.Label(row_extra, text="Multiplicador:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT, padx=(15, 0))
        self.entry_multiplicador_outlier = tk.Entry(row_extra, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                                     font=FONTS["body"], width=8)
        self.entry_multiplicador_outlier.pack(side=tk.LEFT, padx=5)
        self.entry_multiplicador_outlier.insert(0, "ej: 10x")
        self.entry_multiplicador_outlier.bind("<FocusIn>", lambda e: self._clear_placeholder_outlier(self.entry_multiplicador_outlier, "ej:"))
        
        tk.Label(datos_extra, text="💡 Tip: Estos datos ayudan a detectar si el outlier funcionó por TIMING (trending) o por CONCEPTO (evergreen)", 
                bg=THEME["bg_light"], fg=THEME["text_muted"], font=FONTS["small"]).pack(anchor=tk.W, pady=(5, 0))
        
        # Descripción
        row4 = tk.Frame(paso2, bg=THEME["bg_light"])
        row4.pack(fill=tk.X, pady=5)
        
        tk.Label(row4, text="Concepto/Idea:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=15, anchor="nw").pack(side=tk.LEFT)
        self.txt_descripcion_outlier = scrolledtext.ScrolledText(row4, bg=THEME["bg_input"],
                                                                  fg=THEME["text_primary"], font=FONTS["body"],
                                                                  height=3, wrap=tk.WORD, width=55)
        self.txt_descripcion_outlier.pack(side=tk.LEFT, padx=10)
        
        tk.Label(paso2, text="(ej: '¿Por qué el Barça de Guardiola fue IMBATIBLE?')",
                bg=THEME["bg_light"], fg=THEME["text_muted"], font=FONTS["small"]).pack(anchor=tk.W, padx=(125, 0))
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 3: GENERAR Y COPIAR
        # ═══════════════════════════════════════════════════════════════
        paso3 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso3.pack(fill=tk.X, padx=20, pady=10)
        
        header3 = tk.Frame(paso3, bg=THEME["bg_light"])
        header3.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header3, text="3", bg=THEME["accent_orange"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header3, text="GENERA Y COPIA EL PROMPT", bg=THEME["bg_light"], 
                fg=THEME["accent_orange"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        btn_row = tk.Frame(paso3, bg=THEME["bg_light"])
        btn_row.pack(fill=tk.X, pady=10)
        
        tk.Button(btn_row, text="📋 GENERAR PROMPT", command=self._generar_prompt_outlier,
                 bg=THEME["accent_purple"], fg="white",
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT)
        
        tk.Button(btn_row, text="📋 COPIAR PROMPT", command=self._copiar_prompt_outlier,
                 bg=THEME["accent_orange"], fg=THEME["bg_dark"],
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT, padx=10)
        
        tk.Label(btn_row, text="→ Claude te dirá si puedes adaptarlo", bg=THEME["bg_light"],
                fg=THEME["text_muted"], font=FONTS["body"]).pack(side=tk.LEFT, padx=10)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 4: RESULTADO
        # ═══════════════════════════════════════════════════════════════
        paso4 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso4.pack(fill=tk.X, padx=20, pady=10)
        
        header4 = tk.Frame(paso4, bg=THEME["bg_light"])
        header4.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header4, text="4", bg=THEME["accent_cyan"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header4, text="PEGA EL RESULTADO", bg=THEME["bg_light"], 
                fg=THEME["accent_cyan"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        self.txt_resultado_outlier = scrolledtext.ScrolledText(paso4, bg=THEME["bg_input"],
                                                                fg=THEME["text_primary"], font=FONTS["mono_small"],
                                                                height=8, wrap=tk.WORD)
        self.txt_resultado_outlier.pack(fill=tk.X, pady=10)
        
        # Leyenda de veredictos
        leyenda = tk.Frame(main, bg=THEME["bg_medium"], padx=15, pady=10)
        leyenda.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(leyenda, text="📊 VEREDICTOS POSIBLES:", bg=THEME["bg_medium"],
                fg=THEME["accent_yellow"], font=FONTS["heading"]).pack(anchor=tk.W)
        tk.Label(leyenda, text="• ✅ ENCAJA - Adapta el concepto a tu nicho directamente", bg=THEME["bg_medium"],
                fg=THEME["accent_green"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(leyenda, text="• ⚠️ PARCIAL - Necesita ajustes, Claude te dirá cuáles", bg=THEME["bg_medium"],
                fg=THEME["accent_orange"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(leyenda, text="• ❌ NO ENCAJA - Busca otro outlier, este no va con tu audiencia", bg=THEME["bg_medium"],
                fg=THEME["accent_red"], font=FONTS["body"]).pack(anchor=tk.W)
        
        # Leyenda temporal (NUEVO v18)
        tk.Label(leyenda, text="", bg=THEME["bg_medium"]).pack(anchor=tk.W, pady=5)
        tk.Label(leyenda, text="🕐 CLASIFICACIÓN TEMPORAL:", bg=THEME["bg_medium"],
                fg=THEME["accent_cyan"], font=FONTS["heading"]).pack(anchor=tk.W)
        tk.Label(leyenda, text="• 🔥 TRENDING - Funcionó por un evento/momento específico", bg=THEME["bg_medium"],
                fg=THEME["text_secondary"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(leyenda, text="• 🌲 EVERGREEN - Funciona independiente de la fecha", bg=THEME["bg_medium"],
                fg=THEME["text_secondary"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(leyenda, text="• 📅 ESTACIONAL - Funciona en ciertas épocas del año", bg=THEME["bg_medium"],
                fg=THEME["text_secondary"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(leyenda, text="• 🔀 HÍBRIDO - El momento ayudó + concepto fuerte", bg=THEME["bg_medium"],
                fg=THEME["text_secondary"], font=FONTS["body"]).pack(anchor=tk.W)
        
        self.prompt_outlier = ""
    
    def _generar_prompt_outlier(self):
        """Genera prompt para evaluar outlier."""
        if not self.perfil_actual:
            messagebox.showwarning("Aviso", "Carga un perfil primero (pestaña Perfiles)")
            return
        
        titulo = self.entry_titulo_outlier.get().strip()
        views = self.entry_views_outlier.get().strip()
        canal = self.entry_canal_outlier.get().strip()
        nicho = self.entry_nicho_outlier.get().strip()
        descripcion = self.txt_descripcion_outlier.get(1.0, tk.END).strip()
        
        if not titulo:
            messagebox.showwarning("Aviso", "Escribe al menos el título del outlier")
            return
        
        self.prompt_outlier = PROMPT_EVALUAR_OUTLIER.format(
            perfil_json=json.dumps(self.perfil_actual, indent=2, ensure_ascii=False),
            titulo_outlier=titulo,
            views_outlier=views or "No especificado",
            canal_origen=canal or "No especificado",
            nicho_origen=nicho or "No especificado",
            descripcion_outlier=descripcion or "No especificada",
            fecha_publicacion=self._get_campo_outlier(self.entry_fecha_outlier, "DD/"),
            promedio_canal=self._get_campo_outlier(self.entry_promedio_outlier, "ej:"),
            multiplicador=self._get_campo_outlier(self.entry_multiplicador_outlier, "ej:")
        )
        
        self.lbl_perfil_outlier.config(text=f"✅ {self.perfil_nombre}", fg=THEME["accent_green"])
        messagebox.showinfo("Prompt Generado", "Copia el prompt y pégalo en Claude.")
    
    def _copiar_prompt_outlier(self):
        """Copia prompt de evaluación de outlier."""
        if self.prompt_outlier:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.prompt_outlier)
            messagebox.showinfo("Copiado", "Prompt copiado.")
        else:
            messagebox.showwarning("Aviso", "Primero genera el prompt")
    
    def _clear_placeholder_outlier(self, entry, prefix):
        """Limpia placeholder de campos de outlier."""
        if entry.get().startswith(prefix):
            entry.delete(0, tk.END)
    
    def _get_campo_outlier(self, entry, placeholder_prefix):
        """Obtiene valor de campo, devuelve 'No especificado' si es placeholder."""
        valor = entry.get().strip()
        if valor.startswith(placeholder_prefix) or not valor:
            return "No especificado"
        return valor
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB: VALIDAR IDEA
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_validar_idea(self):
        """Tab para validar una idea contra el perfil - VERSIÓN GUIADA."""
        tab = tk.Frame(self.notebook, bg=THEME["bg_dark"])
        self.notebook.add(tab, text="✅ Validar Idea")
        
        # Canvas con scroll
        canvas = tk.Canvas(tab, bg=THEME["bg_dark"], highlightthickness=0)
        scrollbar = tk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=THEME["bg_dark"])
        
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        main = scrollable
        
        # Título
        tk.Label(main, text="✅ VALIDAR SI UNA IDEA ENCAJA CON TU CANAL", bg=THEME["bg_dark"], 
                fg=THEME["accent_cyan"], font=FONTS["title"]).pack(pady=15)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 1: VERIFICAR PERFIL
        # ═══════════════════════════════════════════════════════════════
        paso1 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso1.pack(fill=tk.X, padx=20, pady=10)
        
        header1 = tk.Frame(paso1, bg=THEME["bg_light"])
        header1.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header1, text="1", bg=THEME["accent_purple"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header1, text="VERIFICA TU PERFIL", bg=THEME["bg_light"], 
                fg=THEME["accent_purple"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        perfil_row = tk.Frame(paso1, bg=THEME["bg_light"])
        perfil_row.pack(fill=tk.X, pady=5)
        
        tk.Label(perfil_row, text="Perfil activo:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT)
        
        self.lbl_perfil_validar = tk.Label(perfil_row, text="⚠️ Ninguno - Ve a 'Extraer Fórmula' primero",
                                            bg=THEME["bg_light"], fg=THEME["accent_red"],
                                            font=FONTS["heading"])
        self.lbl_perfil_validar.pack(side=tk.LEFT, padx=10)
        
        tk.Button(perfil_row, text="📂 Cargar Perfil", command=lambda: self._ir_a_tab("Perfiles"),
                 bg=THEME["accent_cyan"], fg=THEME["bg_dark"],
                 font=FONTS["small"], cursor="hand2").pack(side=tk.RIGHT)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 2: ESCRIBE TU IDEA
        # ═══════════════════════════════════════════════════════════════
        paso2 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso2.pack(fill=tk.X, padx=20, pady=10)
        
        header2 = tk.Frame(paso2, bg=THEME["bg_light"])
        header2.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header2, text="2", bg=THEME["accent_green"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header2, text="ESCRIBE LA IDEA QUE QUIERES VALIDAR", bg=THEME["bg_light"], 
                fg=THEME["accent_green"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        # Concepto
        row1 = tk.Frame(paso2, bg=THEME["bg_light"])
        row1.pack(fill=tk.X, pady=8)
        
        tk.Label(row1, text="Concepto/Idea:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=18, anchor="w").pack(side=tk.LEFT)
        self.entry_idea_validar = tk.Entry(row1, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                            font=FONTS["body"], width=60)
        self.entry_idea_validar.pack(side=tk.LEFT, padx=10)
        
        tk.Label(paso2, text="(ej: '¿Qué hubiera pasado si Messi fichara por el Madrid?')",
                bg=THEME["bg_light"], fg=THEME["text_muted"], font=FONTS["small"]).pack(anchor=tk.W, padx=(140, 0))
        
        # Título propuesto
        row2 = tk.Frame(paso2, bg=THEME["bg_light"])
        row2.pack(fill=tk.X, pady=8)
        
        tk.Label(row2, text="Título propuesto:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=18, anchor="w").pack(side=tk.LEFT)
        self.entry_titulo_validar = tk.Entry(row2, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                              font=FONTS["body"], width=60)
        self.entry_titulo_validar.pack(side=tk.LEFT, padx=10)
        
        tk.Label(row2, text="(opcional)", bg=THEME["bg_light"],
                fg=THEME["text_muted"], font=FONTS["small"]).pack(side=tk.LEFT)
        
        # Contexto
        row3 = tk.Frame(paso2, bg=THEME["bg_light"])
        row3.pack(fill=tk.X, pady=8)
        
        tk.Label(row3, text="Contexto:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=18, anchor="w").pack(side=tk.LEFT)
        self.entry_contexto_validar = tk.Entry(row3, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                                font=FONTS["body"], width=60)
        self.entry_contexto_validar.pack(side=tk.LEFT, padx=10)
        
        tk.Label(row3, text="(ej: 'Es trending ahora')", bg=THEME["bg_light"],
                fg=THEME["text_muted"], font=FONTS["small"]).pack(side=tk.LEFT)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 3: GENERAR Y COPIAR
        # ═══════════════════════════════════════════════════════════════
        paso3 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso3.pack(fill=tk.X, padx=20, pady=10)
        
        header3 = tk.Frame(paso3, bg=THEME["bg_light"])
        header3.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header3, text="3", bg=THEME["accent_orange"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header3, text="GENERA Y COPIA EL PROMPT", bg=THEME["bg_light"], 
                fg=THEME["accent_orange"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        btn_row = tk.Frame(paso3, bg=THEME["bg_light"])
        btn_row.pack(fill=tk.X, pady=10)
        
        tk.Button(btn_row, text="📋 GENERAR PROMPT", command=self._generar_prompt_validar,
                 bg=THEME["accent_purple"], fg="white",
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT)
        
        tk.Button(btn_row, text="📋 COPIAR PROMPT", command=self._copiar_prompt_validar,
                 bg=THEME["accent_orange"], fg=THEME["bg_dark"],
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT, padx=10)
        
        tk.Label(btn_row, text="→ Pégalo en Claude y te dirá si la idea ENCAJA o NO", bg=THEME["bg_light"],
                fg=THEME["text_muted"], font=FONTS["body"]).pack(side=tk.LEFT, padx=10)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 4: RESULTADO
        # ═══════════════════════════════════════════════════════════════
        paso4 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso4.pack(fill=tk.X, padx=20, pady=10)
        
        header4 = tk.Frame(paso4, bg=THEME["bg_light"])
        header4.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header4, text="4", bg=THEME["accent_cyan"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header4, text="PEGA EL RESULTADO (opcional, para guardar)", bg=THEME["bg_light"], 
                fg=THEME["accent_cyan"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        self.txt_resultado_validar = scrolledtext.ScrolledText(paso4, bg=THEME["bg_input"],
                                                                fg=THEME["text_primary"], font=FONTS["mono_small"],
                                                                height=8, wrap=tk.WORD)
        self.txt_resultado_validar.pack(fill=tk.X, pady=10)
        
        # Explicación resultados
        explain = tk.Frame(main, bg=THEME["bg_medium"], padx=15, pady=10)
        explain.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(explain, text="📊 RESULTADOS POSIBLES:", bg=THEME["bg_medium"],
                fg=THEME["accent_yellow"], font=FONTS["heading"]).pack(anchor=tk.W)
        tk.Label(explain, text="• ✅ ENCAJA - La idea va con tu fórmula, hazla", bg=THEME["bg_medium"],
                fg=THEME["accent_green"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(explain, text="• ⚠️ PARCIAL - Necesita ajustes para encajar", bg=THEME["bg_medium"],
                fg=THEME["accent_orange"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(explain, text="• ❌ NO ENCAJA - Busca otra idea", bg=THEME["bg_medium"],
                fg=THEME["accent_red"], font=FONTS["body"]).pack(anchor=tk.W)
        
        self.prompt_validar = ""
    
    def _generar_prompt_validar(self):
        """Genera prompt de validación."""
        if not self.perfil_actual:
            messagebox.showwarning("Aviso", "Carga un perfil primero (pestaña Perfiles)")
            return
        
        idea = self.entry_idea_validar.get().strip()
        titulo = self.entry_titulo_validar.get().strip() or "No especificado"
        contexto = self.entry_contexto_validar.get().strip() or "Sin contexto adicional"
        
        if not idea:
            messagebox.showwarning("Aviso", "Escribe la idea a validar")
            return
        
        self.prompt_validar = PROMPT_VALIDAR_IDEA.format(
            perfil_json=json.dumps(self.perfil_actual, indent=2, ensure_ascii=False),
            idea=idea,
            titulo=titulo,
            contexto=contexto
        )
        
        self.lbl_perfil_validar.config(text=f"✅ {self.perfil_nombre}", fg=THEME["accent_green"])
        messagebox.showinfo("Prompt Generado", "Copia el prompt y pégalo en Claude.")
    
    def _copiar_prompt_validar(self):
        """Copia prompt de validación."""
        if self.prompt_validar:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.prompt_validar)
            messagebox.showinfo("Copiado", "Prompt copiado.")
        else:
            messagebox.showwarning("Aviso", "Primero genera el prompt")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB: GENERAR IDEAS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_generar_ideas(self):
        """Tab para generar ideas nuevas - VERSIÓN GUIADA."""
        tab = tk.Frame(self.notebook, bg=THEME["bg_dark"])
        self.notebook.add(tab, text="🚀 Generar Ideas")
        
        # Canvas con scroll
        canvas = tk.Canvas(tab, bg=THEME["bg_dark"], highlightthickness=0)
        scrollbar = tk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=THEME["bg_dark"])
        
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        main = scrollable
        
        # Título
        tk.Label(main, text="🚀 GENERAR IDEAS PARA TU CANAL", bg=THEME["bg_dark"], 
                fg=THEME["accent_cyan"], font=FONTS["title"]).pack(pady=15)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 1: VERIFICAR PERFIL
        # ═══════════════════════════════════════════════════════════════
        paso1 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso1.pack(fill=tk.X, padx=20, pady=10)
        
        header1 = tk.Frame(paso1, bg=THEME["bg_light"])
        header1.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header1, text="1", bg=THEME["accent_purple"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header1, text="VERIFICA TU PERFIL", bg=THEME["bg_light"], 
                fg=THEME["accent_purple"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        perfil_row = tk.Frame(paso1, bg=THEME["bg_light"])
        perfil_row.pack(fill=tk.X, pady=5)
        
        tk.Label(perfil_row, text="Perfil activo:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT)
        
        self.lbl_perfil_generar = tk.Label(perfil_row, text="⚠️ Ninguno - Ve a 'Extraer Fórmula' primero",
                                            bg=THEME["bg_light"], fg=THEME["accent_red"],
                                            font=FONTS["heading"])
        self.lbl_perfil_generar.pack(side=tk.LEFT, padx=10)
        
        tk.Button(perfil_row, text="📂 Cargar Perfil", command=lambda: self._ir_a_tab("Perfiles"),
                 bg=THEME["accent_cyan"], fg=THEME["bg_dark"],
                 font=FONTS["small"], cursor="hand2").pack(side=tk.RIGHT)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 2: CONFIGURAR
        # ═══════════════════════════════════════════════════════════════
        paso2 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso2.pack(fill=tk.X, padx=20, pady=10)
        
        header2 = tk.Frame(paso2, bg=THEME["bg_light"])
        header2.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header2, text="2", bg=THEME["accent_green"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header2, text="CONFIGURA LA GENERACIÓN", bg=THEME["bg_light"], 
                fg=THEME["accent_green"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        # Fila cantidad y tipo
        row1 = tk.Frame(paso2, bg=THEME["bg_light"])
        row1.pack(fill=tk.X, pady=8)
        
        tk.Label(row1, text="¿Cuántas ideas?", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT)
        self.spin_cantidad = ttk.Spinbox(row1, from_=3, to=10, width=5)
        self.spin_cantidad.pack(side=tk.LEFT, padx=10)
        self.spin_cantidad.set("5")
        
        tk.Label(row1, text="¿Qué tipo?", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT, padx=(30, 0))
        self.combo_tipo_ideas = ttk.Combobox(row1, values=[
            "Mixto (evergreen + trending)",
            "Solo Evergreen (siempre relevantes)",
            "Solo Trending (actualidad)",
            "Seguras (bajo riesgo)",
            "Innovadoras (expandir audiencia)"
        ], width=30)
        self.combo_tipo_ideas.pack(side=tk.LEFT, padx=10)
        self.combo_tipo_ideas.set("Mixto (evergreen + trending)")
        
        # Fila contexto
        row2 = tk.Frame(paso2, bg=THEME["bg_light"])
        row2.pack(fill=tk.X, pady=8)
        
        tk.Label(row2, text="Contexto/Tendencias (opcional):", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT)
        self.entry_contexto_generar = tk.Entry(row2, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                                font=FONTS["body"], width=50)
        self.entry_contexto_generar.pack(side=tk.LEFT, padx=10)
        
        tk.Label(row2, text="(ej: 'Acaba de salir el cap 1000', 'Es navidad')", bg=THEME["bg_light"],
                fg=THEME["text_muted"], font=FONTS["small"]).pack(side=tk.LEFT)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 3: GENERAR Y COPIAR
        # ═══════════════════════════════════════════════════════════════
        paso3 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso3.pack(fill=tk.X, padx=20, pady=10)
        
        header3 = tk.Frame(paso3, bg=THEME["bg_light"])
        header3.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header3, text="3", bg=THEME["accent_orange"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header3, text="GENERA Y COPIA EL PROMPT", bg=THEME["bg_light"], 
                fg=THEME["accent_orange"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        btn_row = tk.Frame(paso3, bg=THEME["bg_light"])
        btn_row.pack(fill=tk.X, pady=10)
        
        tk.Button(btn_row, text="📋 GENERAR PROMPT", command=self._generar_prompt_ideas,
                 bg=THEME["accent_purple"], fg="white",
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT)
        
        tk.Button(btn_row, text="📋 COPIAR PROMPT", command=self._copiar_prompt_ideas,
                 bg=THEME["accent_orange"], fg=THEME["bg_dark"],
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT, padx=10)
        
        tk.Label(btn_row, text="→ Pégalo en Claude", bg=THEME["bg_light"],
                fg=THEME["text_muted"], font=FONTS["body"]).pack(side=tk.LEFT, padx=10)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 4: PEGAR RESULTADO
        # ═══════════════════════════════════════════════════════════════
        paso4 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso4.pack(fill=tk.X, padx=20, pady=10)
        
        header4 = tk.Frame(paso4, bg=THEME["bg_light"])
        header4.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header4, text="4", bg=THEME["accent_cyan"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header4, text="PEGA LAS IDEAS DE CLAUDE (opcional, para guardar)", bg=THEME["bg_light"], 
                fg=THEME["accent_cyan"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        self.txt_resultado_ideas = scrolledtext.ScrolledText(paso4, bg=THEME["bg_input"],
                                                              fg=THEME["text_primary"], font=FONTS["mono_small"],
                                                              height=10, wrap=tk.WORD)
        self.txt_resultado_ideas.pack(fill=tk.X, pady=10)
        
        # Tip final
        tip = tk.Frame(main, bg=THEME["bg_medium"], padx=15, pady=10)
        tip.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(tip, text="💡 TIP: Una vez tengas tus ideas, usa 'Validar Idea' para asegurarte de que encajan con tu fórmula", 
                bg=THEME["bg_medium"], fg=THEME["accent_yellow"], font=FONTS["body"]).pack()
        
        self.prompt_ideas = ""
    
    def _generar_prompt_ideas(self):
        """Genera prompt para crear ideas."""
        if not self.perfil_actual:
            messagebox.showwarning("Aviso", "Carga un perfil primero")
            return
        
        cantidad = self.spin_cantidad.get()
        tipo = self.combo_tipo_ideas.get()
        contexto = self.entry_contexto_generar.get().strip() or "Sin contexto específico"
        
        self.prompt_ideas = PROMPT_GENERAR_IDEAS.format(
            perfil_json=json.dumps(self.perfil_actual, indent=2, ensure_ascii=False),
            cantidad=cantidad,
            tipo_ideas=tipo,
            contexto=contexto
        )
        
        self.lbl_perfil_generar.config(text=f"✅ {self.perfil_nombre}", fg=THEME["accent_green"])
        messagebox.showinfo("Prompt Generado", "Copia el prompt y pégalo en Claude.")
    
    def _copiar_prompt_ideas(self):
        """Copia prompt de ideas."""
        if self.prompt_ideas:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.prompt_ideas)
            messagebox.showinfo("Copiado", "Prompt copiado.")
        else:
            messagebox.showwarning("Aviso", "Primero genera el prompt")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB: CANAL NUEVO
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_canal_nuevo(self):
        """Tab para canal nuevo - VERSIÓN GUIADA PASO A PASO."""
        tab = tk.Frame(self.notebook, bg=THEME["bg_dark"])
        self.notebook.add(tab, text="🆕 Canal Nuevo")
        
        # Canvas con scroll
        canvas = tk.Canvas(tab, bg=THEME["bg_dark"], highlightthickness=0)
        scrollbar = tk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=THEME["bg_dark"])
        
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        main = scrollable
        
        # Título
        tk.Label(main, text="🆕 EMPEZAR UN CANAL NUEVO", bg=THEME["bg_dark"], 
                fg=THEME["accent_cyan"], font=FONTS["title"]).pack(pady=15)
        
        # Explicación
        explain = tk.Frame(main, bg=THEME["bg_medium"], padx=15, pady=10)
        explain.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(explain, text="💡 ¿PARA QUIÉN ES ESTO?", bg=THEME["bg_medium"],
                fg=THEME["accent_yellow"], font=FONTS["heading"]).pack(anchor=tk.W)
        tk.Label(explain, text="Para ti si NO tienes canal o tu canal tiene POCOS videos/audiencia.", bg=THEME["bg_medium"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(explain, text="La estrategia: Copiar la FÓRMULA de un canal exitoso que quieras 'ser'.", bg=THEME["bg_medium"],
                fg=THEME["text_secondary"], font=FONTS["body"]).pack(anchor=tk.W)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 1: ELIGE TU REFERENCIA
        # ═══════════════════════════════════════════════════════════════
        paso1 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso1.pack(fill=tk.X, padx=20, pady=10)
        
        header1 = tk.Frame(paso1, bg=THEME["bg_light"])
        header1.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header1, text="1", bg=THEME["accent_purple"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header1, text="ELIGE UN CANAL DE REFERENCIA", bg=THEME["bg_light"], 
                fg=THEME["accent_purple"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        tk.Label(paso1, text="Este es el canal que quieres 'copiar' o 'ser como él'",
                bg=THEME["bg_light"], fg=THEME["text_muted"], font=FONTS["small"]).pack(anchor=tk.W)
        
        # Campos del canal de referencia
        row1 = tk.Frame(paso1, bg=THEME["bg_light"])
        row1.pack(fill=tk.X, pady=8)
        
        tk.Label(row1, text="Nombre del canal:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=18, anchor="w").pack(side=tk.LEFT)
        self.entry_ref_nombre = tk.Entry(row1, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                          font=FONTS["body"], width=30)
        self.entry_ref_nombre.pack(side=tk.LEFT, padx=10)
        
        tk.Label(row1, text="(ej: @FutbolTacticas)", bg=THEME["bg_light"],
                fg=THEME["text_muted"], font=FONTS["small"]).pack(side=tk.LEFT)
        
        row2 = tk.Frame(paso1, bg=THEME["bg_light"])
        row2.pack(fill=tk.X, pady=8)
        
        tk.Label(row2, text="Su nicho:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=18, anchor="w").pack(side=tk.LEFT)
        self.entry_ref_nicho = tk.Entry(row2, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                         font=FONTS["body"], width=25)
        self.entry_ref_nicho.pack(side=tk.LEFT, padx=10)
        
        tk.Label(row2, text="Suscriptores:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT, padx=(20, 0))
        self.entry_ref_subs = tk.Entry(row2, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                        font=FONTS["body"], width=12)
        self.entry_ref_subs.pack(side=tk.LEFT, padx=10)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 2: SUS VIDEOS TOP
        # ═══════════════════════════════════════════════════════════════
        paso2 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso2.pack(fill=tk.X, padx=20, pady=10)
        
        header2 = tk.Frame(paso2, bg=THEME["bg_light"])
        header2.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header2, text="2", bg=THEME["accent_green"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header2, text="COPIA SUS 3-5 VIDEOS MÁS EXITOSOS", bg=THEME["bg_light"], 
                fg=THEME["accent_green"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        tk.Label(paso2, text="Ve a su canal → Ordena por 'Más populares' → Copia los títulos y views",
                bg=THEME["bg_light"], fg=THEME["text_muted"], font=FONTS["small"]).pack(anchor=tk.W)
        
        self.txt_ref_videos = scrolledtext.ScrolledText(paso2, bg=THEME["bg_input"],
                                                         fg=THEME["text_primary"], font=FONTS["body"],
                                                         height=5, wrap=tk.WORD)
        self.txt_ref_videos.pack(fill=tk.X, pady=10)
        self.txt_ref_videos.insert(tk.END, 
            "Ejemplo:\n"
            "1. Por qué el Madrid SIEMPRE gana la Champions - 861K\n"
            "2. Los 10 mejores goles de la historia - 650K\n"
            "3. ...")
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 3: TU CANAL
        # ═══════════════════════════════════════════════════════════════
        paso3 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso3.pack(fill=tk.X, padx=20, pady=10)
        
        header3 = tk.Frame(paso3, bg=THEME["bg_light"])
        header3.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header3, text="3", bg=THEME["accent_orange"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header3, text="DEFINE TU CANAL", bg=THEME["bg_light"], 
                fg=THEME["accent_orange"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        row3 = tk.Frame(paso3, bg=THEME["bg_light"])
        row3.pack(fill=tk.X, pady=8)
        
        tk.Label(row3, text="Tu nicho:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=18, anchor="w").pack(side=tk.LEFT)
        self.entry_mi_nicho = tk.Entry(row3, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                        font=FONTS["body"], width=30)
        self.entry_mi_nicho.pack(side=tk.LEFT, padx=10)
        
        tk.Label(row3, text="(puede ser igual o similar)", bg=THEME["bg_light"],
                fg=THEME["text_muted"], font=FONTS["small"]).pack(side=tk.LEFT)
        
        row4 = tk.Frame(paso3, bg=THEME["bg_light"])
        row4.pack(fill=tk.X, pady=8)
        
        tk.Label(row4, text="Idioma:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=18, anchor="w").pack(side=tk.LEFT)
        self.combo_mi_idioma = ttk.Combobox(row4, values=["español", "inglés"], width=12)
        self.combo_mi_idioma.pack(side=tk.LEFT, padx=10)
        self.combo_mi_idioma.set("español")
        
        row5 = tk.Frame(paso3, bg=THEME["bg_light"])
        row5.pack(fill=tk.X, pady=8)
        
        tk.Label(row5, text="¿En qué te diferencias?", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"], width=18, anchor="w").pack(side=tk.LEFT)
        self.entry_diferenciacion = tk.Entry(row5, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                              font=FONTS["body"], width=50)
        self.entry_diferenciacion.pack(side=tk.LEFT, padx=10)
        
        tk.Label(paso3, text="(ej: 'Enfocado en villanos', 'Estilo más humor', 'Otro idioma') - Opcional",
                bg=THEME["bg_light"], fg=THEME["text_muted"], font=FONTS["small"]).pack(anchor=tk.W, padx=(145, 0))
        
        # Advertencia
        warn = tk.Frame(paso3, bg=THEME["accent_yellow"], padx=10, pady=8)
        warn.pack(fill=tk.X, pady=10)
        tk.Label(warn, text="⚠️ EVITA LA CAJA PEQUEÑA: No te encasilles tanto que luego no puedas crecer",
                bg=THEME["accent_yellow"], fg=THEME["bg_dark"], font=FONTS["body"]).pack()
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 4: GENERAR
        # ═══════════════════════════════════════════════════════════════
        paso4 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso4.pack(fill=tk.X, padx=20, pady=10)
        
        header4 = tk.Frame(paso4, bg=THEME["bg_light"])
        header4.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header4, text="4", bg=THEME["accent_cyan"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header4, text="GENERA Y COPIA EL PROMPT", bg=THEME["bg_light"], 
                fg=THEME["accent_cyan"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        btn_row = tk.Frame(paso4, bg=THEME["bg_light"])
        btn_row.pack(fill=tk.X, pady=10)
        
        tk.Button(btn_row, text="📋 GENERAR PROMPT", command=self._generar_prompt_nuevo,
                 bg=THEME["accent_purple"], fg="white",
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT)
        
        tk.Button(btn_row, text="📋 COPIAR PROMPT", command=self._copiar_prompt_nuevo,
                 bg=THEME["accent_orange"], fg=THEME["bg_dark"],
                 font=FONTS["heading"], cursor="hand2", padx=30, pady=8).pack(side=tk.LEFT, padx=10)
        
        tk.Label(btn_row, text="→ Pégalo en Claude", bg=THEME["bg_light"],
                fg=THEME["text_muted"], font=FONTS["body"]).pack(side=tk.LEFT, padx=10)
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 5: RESULTADO
        # ═══════════════════════════════════════════════════════════════
        paso5 = tk.Frame(main, bg=THEME["bg_light"], padx=20, pady=15)
        paso5.pack(fill=tk.X, padx=20, pady=10)
        
        header5 = tk.Frame(paso5, bg=THEME["bg_light"])
        header5.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header5, text="5", bg=THEME["accent_green"], fg="white",
                font=("Segoe UI", 16, "bold"), width=3).pack(side=tk.LEFT)
        tk.Label(header5, text="PEGA EL RESULTADO Y GUARDA COMO PERFIL", bg=THEME["bg_light"], 
                fg=THEME["accent_green"], font=FONTS["heading"]).pack(side=tk.LEFT, padx=10)
        
        self.txt_resultado_nuevo = scrolledtext.ScrolledText(paso5, bg=THEME["bg_input"],
                                                              fg=THEME["text_primary"], font=FONTS["mono_small"],
                                                              height=8, wrap=tk.WORD)
        self.txt_resultado_nuevo.pack(fill=tk.X, pady=10)
        
        # Guardar como perfil
        save_row = tk.Frame(paso5, bg=THEME["bg_light"])
        save_row.pack(fill=tk.X, pady=5)
        
        tk.Label(save_row, text="Nombre del perfil:", bg=THEME["bg_light"],
                fg=THEME["text_primary"], font=FONTS["body"]).pack(side=tk.LEFT)
        self.entry_nombre_perfil_nuevo = tk.Entry(save_row, bg=THEME["bg_input"], fg=THEME["text_primary"],
                                                   font=FONTS["body"], width=25)
        self.entry_nombre_perfil_nuevo.pack(side=tk.LEFT, padx=10)
        
        tk.Button(save_row, text="💾 GUARDAR COMO PERFIL", command=self._guardar_perfil_nuevo,
                 bg=THEME["accent_green"], fg="white",
                 font=FONTS["heading"], cursor="hand2", padx=20, pady=5).pack(side=tk.LEFT, padx=10)
        
        # Qué hacer después
        next_frame = tk.Frame(main, bg=THEME["bg_medium"], padx=15, pady=10)
        next_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(next_frame, text="✅ UNA VEZ GUARDADO:", bg=THEME["bg_medium"],
                fg=THEME["accent_green"], font=FONTS["heading"]).pack(anchor=tk.W)
        tk.Label(next_frame, text="• Podrás usar 'Generar Ideas' para crear ideas basadas en la fórmula del canal de referencia", 
                bg=THEME["bg_medium"], fg=THEME["text_primary"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Label(next_frame, text="• Podrás usar 'Validar Idea' para comprobar si tus ideas encajan", 
                bg=THEME["bg_medium"], fg=THEME["text_primary"], font=FONTS["body"]).pack(anchor=tk.W)
        
        self.prompt_nuevo = ""
    
    def _guardar_perfil_nuevo(self):
        """Guarda el resultado del canal nuevo como perfil."""
        texto = self.txt_resultado_nuevo.get(1.0, tk.END).strip()
        
        if not texto:
            messagebox.showwarning("Aviso", "Pega el JSON del análisis primero")
            return
        
        nombre_perfil = self.entry_nombre_perfil_nuevo.get().strip()
        if not nombre_perfil:
            messagebox.showwarning("Aviso", "Escribe un nombre para el perfil")
            return
        
        try:
            # Limpiar JSON
            if "```json" in texto:
                texto = texto.split("```json")[1].split("```")[0]
            elif "```" in texto:
                texto = texto.split("```")[1].split("```")[0]
            
            data = json.loads(texto.strip())
            
            nombre = nombre_perfil.replace(" ", "_").lower()
            
            path = PERFILES_DIR / f"{nombre}.json"
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.perfil_actual = data
            self.perfil_nombre = nombre
            self.lbl_perfil_actual.config(text=f"✅ {nombre}", fg=THEME["accent_green"])
            self.lbl_perfil_validar.config(text=f"✅ {nombre}", fg=THEME["accent_green"])
            self.lbl_perfil_generar.config(text=f"✅ {nombre}", fg=THEME["accent_green"])
            self.lbl_perfil_outlier.config(text=f"✅ {nombre}", fg=THEME["accent_green"])
            self.lbl_perfil_header.config(text=f"✅ Perfil: {nombre}", fg=THEME["accent_green"])
            
            self._cargar_lista_perfiles()
            
            messagebox.showinfo("✅ Guardado", 
                f"Perfil '{nombre}' guardado.\n\n"
                "Ahora puedes ir a:\n"
                "• 'Generar Ideas' para crear ideas\n"
                "• 'Validar Idea' para comprobar si encajan")
            
        except json.JSONDecodeError as e:
            messagebox.showerror("Error", f"JSON inválido:\n{str(e)}")
    
    def _generar_prompt_nuevo(self):
        """Genera prompt para canal nuevo."""
        nombre_ref = self.entry_ref_nombre.get().strip()
        nicho_ref = self.entry_ref_nicho.get().strip()
        subs = self.entry_ref_subs.get().strip() or "Desconocido"
        videos = self.txt_ref_videos.get(1.0, tk.END).strip()
        mi_nicho = self.entry_mi_nicho.get().strip()
        mi_idioma = self.combo_mi_idioma.get()
        diff = self.entry_diferenciacion.get().strip() or "Sin diferenciación específica"
        
        if not nombre_ref:
            messagebox.showwarning("Aviso", "Escribe el nombre del canal de referencia (Paso 1)")
            return
        
        if not mi_nicho:
            messagebox.showwarning("Aviso", "Escribe tu nicho (Paso 3)")
            return
        
        if "Ejemplo:" in videos:
            videos = "No especificados - buscar en el canal"
        
        self.prompt_nuevo = PROMPT_CANAL_NUEVO.format(
            nombre_referencia=nombre_ref,
            nicho=nicho_ref or mi_nicho,
            subs=subs,
            tipo_contenido="Ver videos TOP",
            videos_top=videos,
            mi_nicho=mi_nicho,
            mi_idioma=mi_idioma,
            diferenciacion=diff
        )
        
        messagebox.showinfo("✅ Prompt Generado",
            "Prompt generado.\n\n"
            "Siguiente paso:\n"
            "1. Clic en 'COPIAR PROMPT'\n"
            "2. Ve a Claude y pégalo\n"
            "3. Copia el JSON que te devuelve\n"
            "4. Pégalo en el Paso 5\n"
            "5. Guarda como perfil")
    
    def _copiar_prompt_nuevo(self):
        """Copia prompt de canal nuevo."""
        if self.prompt_nuevo:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.prompt_nuevo)
            messagebox.showinfo("Copiado", "Prompt copiado.")
        else:
            messagebox.showwarning("Aviso", "Primero genera el prompt")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TAB: INSTRUCCIONES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _crear_tab_instrucciones(self):
        """Tab con instrucciones de uso."""
        tab = tk.Frame(self.notebook, bg=THEME["bg_dark"])
        self.notebook.add(tab, text="❓ Instrucciones")
        
        texto = """
═══════════════════════════════════════════════════════════════════════════════
IDEA FINDER v2.0 - INSTRUCCIONES
═══════════════════════════════════════════════════════════════════════════════

Este módulo te ayuda a encontrar IDEAS DE VIDEO que funcionarán para TU audiencia.

CONCEPTO CLAVE: Las ideas no son "buenas" o "malas" universalmente.
Son buenas o malas PARA UNA AUDIENCIA ESPECÍFICA.

═══════════════════════════════════════════════════════════════════════════════
FLUJO A: YA TENGO CANAL CON AUDIENCIA
═══════════════════════════════════════════════════════════════════════════════

1. Ve a "🔬 Extraer Fórmula"
2. Rellena los datos de tu canal
3. Escribe tus 3-5 videos TOP (los que mejor funcionaron)
4. Genera el prompt → Cópialo → Pégalo en Claude
5. Claude te devuelve la FÓRMULA GANADORA de tu canal
6. Guarda como perfil

AHORA PUEDES:
- Validar nuevas ideas contra tu fórmula (pestaña "✅ Validar Idea")
- Generar ideas que sigan tu fórmula (pestaña "🚀 Generar Ideas")
- Encontrar nichos relacionados para buscar (pestaña "🔍 Nichos Adyacentes")
- Evaluar outliers antes de copiarlos (pestaña "⚡ Evaluar Outlier")

═══════════════════════════════════════════════════════════════════════════════
🆕 NICHOS ADYACENTES (NUEVO)
═══════════════════════════════════════════════════════════════════════════════

¿De dónde sacar ideas FRESCAS? De NICHOS RELACIONADOS.

EJEMPLO:
- Tu nicho: "Fútbol Análisis"
- Nichos adyacentes: Baloncesto Análisis, Tenis Análisis, F1 Análisis
- MISMO formato, audiencia SIMILAR, ideas DIFERENTES

1. Ve a "🔍 Nichos Adyacentes"
2. Escribe tu nicho y tipo de contenido
3. Claude te dice dónde buscar ideas que funcionarán para tu audiencia

═══════════════════════════════════════════════════════════════════════════════
🆕 EVALUAR OUTLIER (NUEVO)
═══════════════════════════════════════════════════════════════════════════════

⚠️ NO todos los outliers funcionan para TU canal.

Un video con 5M views en otro canal puede FRACASAR en el tuyo si no encaja
con tu fórmula y audiencia.

1. Encuentra un outlier (VidIQ, otro canal, etc.)
2. Ve a "⚡ Evaluar Outlier"
3. Pega los datos del outlier
4. Claude te dice:
   - ✅ ENCAJA → Adaptar directamente
   - ⚠️ PARCIAL → Necesita cambios
   - ❌ NO_ENCAJA → Descartar o transformar mucho

═══════════════════════════════════════════════════════════════════════════════
FLUJO B: CANAL NUEVO (SIN AUDIENCIA)
═══════════════════════════════════════════════════════════════════════════════

1. Ve a "🆕 Canal Nuevo"
2. Indica un CANAL DE REFERENCIA (el que quieres "ser")
3. Escribe los videos TOP de ese canal
4. Indica tu nicho y diferenciación
5. Genera el prompt → Claude te dice:
   - Qué funciona con ESE tipo de audiencia
   - Cómo adaptarlo a tu nicho
   - Cómo evitar "encasillarte" en una caja pequeña

═══════════════════════════════════════════════════════════════════════════════
⚠️ EVITAR LA CAJA PEQUEÑA
═══════════════════════════════════════════════════════════════════════════════

Si tu nicho es MUY específico:
- "Tácticas del Barça de Guardiola" → Muy limitado
- "Tácticas de fútbol" → Más flexible
- "Análisis deportivo" → Aún más flexible

Empieza con algo que te permita PIVOTAR si es necesario.

═══════════════════════════════════════════════════════════════════════════════
FLUJO COMPLETO RECOMENDADO
═══════════════════════════════════════════════════════════════════════════════

1. EXTRAER FÓRMULA → Entender qué funciona en tu canal
2. NICHOS ADYACENTES → Dónde buscar ideas frescas
3. EVALUAR OUTLIER → ¿Este viral encaja con mi audiencia?
4. VALIDAR IDEA → ¿Mi idea tiene potencial?
5. GENERAR IDEAS → Crear ideas que sigan la fórmula

═══════════════════════════════════════════════════════════════════════════════
APRENDIZAJES INTEGRADOS
═══════════════════════════════════════════════════════════════════════════════

✅ Ver el TOP 1 del canal permite predecir al 70%+
✅ Cada canal tiene su PROPIA fórmula (no hay universal)
✅ Timing vs Evergreen importa según el tipo de canal
✅ Las colaboraciones multiplican views (factor no visible)
✅ La audiencia quiere CONSISTENCIA pero acepta variaciones
✅ Los nichos adyacentes son fuente de ideas frescas
✅ No todos los outliers encajan con todas las audiencias
"""
        
        text_widget = scrolledtext.ScrolledText(tab, bg=THEME["bg_dark"], fg=THEME["text_primary"],
                                                 font=FONTS["mono"], wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        text_widget.insert(tk.END, texto)
        text_widget.config(state=tk.DISABLED)


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES PARA STUD.I.A
# ═══════════════════════════════════════════════════════════════════════════════

def crear_modulo(parent_frame, root):
    """Crea el módulo embebido en STUD.I.A."""
    return IdeaFinderGUI(root, embedded=True, parent_frame=parent_frame)


def main():
    """Punto de entrada standalone."""
    root = tk.Tk()
    root.title(f"Idea Finder v{VERSION}")
    root.geometry("1400x900")
    root.configure(bg=THEME["bg_dark"])
    
    app = IdeaFinderGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
