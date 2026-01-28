#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    🎬 GENERADOR DE GUIONES VIRALES v3.0 🎬                     ║
║                    SISTEMA DE BLOQUES + REPARACIÓN JSON                        ║
║                    MÓDULO STUD.I.A ULTIMATE                                    ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import customtkinter as ctk
import json
import os
import re
import threading
import time
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Callable

# Importar sistema compartido
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Sistema de logging
try:
    from shared.logger import get_logger
    logger = get_logger("guiones")
except ImportError:
    import logging
    logger = logging.getLogger(__name__)

try:
    from shared.config import config, get_claude_key, get_deepseek_key
    from shared.data import shared_data, set_current_guion
    from shared.theme import THEME, FONTS
    STANDALONE = False
except ImportError:
    STANDALONE = True

# Notificaciones Telegram
try:
    from shared.telegram_bot import telegram_notify, telegram_error
except ImportError:
    def telegram_notify(*args, **kwargs): pass
    def telegram_error(*args, **kwargs): pass

# Cliente Ollama para LLMs locales
try:
    from shared.ollama_client import ollama_generate, ollama_available, check_ollama_setup
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    def ollama_generate(*args, **kwargs): return ""
    def ollama_available(): return False
    def check_ollama_setup(): return {"running": False, "models": []}

# Cola de tareas global
try:
    from shared.task_queue import task_add, task_update, task_complete, task_fail
except ImportError:
    def task_add(*args, **kwargs): return None
    def task_update(*args, **kwargs): pass
    def task_complete(*args, **kwargs): pass
    def task_fail(*args, **kwargs): pass

# Importar sistema de historial
try:
    from modules.guiones_historial import (
        historial_guiones, 
        estilos_asistente, 
        guardar_guion_auto,
        obtener_defaults,
        guardar_estilo_rapido
    )
    HISTORIAL_DISPONIBLE = True
except ImportError:
    HISTORIAL_DISPONIBLE = False
    historial_guiones = None
    estilos_asistente = None

# Importar conocimiento viral completo
try:
    from modules.viral_knowledge import (
        EXPERTOS_YOUTUBE, FILOSOFIA_EXITO_YOUTUBE, METODOLOGIA_OUTLIER,
        FORMULAS_TITULOS_VIRALES, PRINCIPIOS_MINIATURAS_PRO,
        TECNICAS_RETENCION_AVANZADAS, FRAMEWORK_CATCH_RETAIN,
        ANGULOS_UNICOS, CURVAS_NEUROQUIMICAS, VARIABLE_REWARDS,
        AUTHENTICITY_MARKERS, FRASES_CLAVE_EXPERTOS,
        USING_KNOWLEDGE_BASE
    )
    VIRAL_KNOWLEDGE_DISPONIBLE = True
except ImportError:
    VIRAL_KNOWLEDGE_DISPONIBLE = False
    USING_KNOWLEDGE_BASE = False

# Importar sistema de scoring
try:
    from modules.shorts_scorer import evaluar_short_rapido, validar_titulo_62b
    SCORER_DISPONIBLE = True
except ImportError:
    SCORER_DISPONIBLE = False
    evaluar_short_rapido = None
    validar_titulo_62b = None
    # Fallback si se ejecuta standalone
    THEME = {
        "bg_dark": "#0f0f1a", "bg_medium": "#12121a", "bg_light": "#1a1a2e",
        "bg_input": "#16213e", "accent_cyan": "#00d4ff", "accent_purple": "#8b5cf6",
        "text_primary": "#ffffff", "text_secondary": "#888888", "text_muted": "#666666",
    }
    FONTS = {"body": ("Segoe UI", 10), "heading": ("Segoe UI", 12, "bold")}

# Callback para comunicar con otros módulos
on_guion_completado: Optional[Callable[[str], None]] = None

# ═══════════════════════════════════════════════════════════════════════════════
# COLORES MODERNOS CUSTOMTKINTER
# ═══════════════════════════════════════════════════════════════════════════════
COLORS = {
    # Fondos (compatibles con #0f0f1a existente)
    "bg_dark": "#09090b",
    "bg_medium": "#0f0f12",
    "bg_light": "#18181b",
    "bg_card": "#1e1e23",
    "bg_card_alt": "#252530",
    "bg_input": "#0c0c0f",
    # Colores primarios (compatible con #8b5cf6 existente)
    "primary": "#8B5CF6",
    "primary_hover": "#A78BFA",
    # Estados
    "success": "#10B981",
    "warning": "#F59E0B",
    "error": "#EF4444",
    "info": "#06B6D4",
    # Acentos (compatible con #00d4ff existente)
    "cyan": "#00d4ff",
    "pink": "#ec4899",
    # Texto
    "text": "#ffffff",
    "text_secondary": "#a1a1aa",
    "text_muted": "#71717a",
}

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN SISTEMA DE BLOQUES v3.0
# ═══════════════════════════════════════════════════════════════════════════════

PALABRAS_POR_BLOQUE = 180      # ~72 segundos por bloque
PALABRAS_MIN_BLOQUE = 150      # 60 segundos mínimo
PALABRAS_MAX_BLOQUE = 225      # 90 segundos máximo
UMBRAL_BLOQUES = 800           # Activa sistema de bloques si >800 palabras

# Parámetros API optimizados para bloques (basado en papers académicos)
API_PARAMS_BLOQUES = {
    "temperature": 0.8,        # Más creatividad
    "top_p": 0.9,
    "frequency_penalty": 0.4,  # Reduce repeticiones
    "presence_penalty": 0.3,   # Fomenta nuevos temas
    "max_tokens": 2000         # Para contenido de bloque individual
}

# Tokens extra para planes grandes (100 tokens por bloque aprox)
MAX_TOKENS_PLAN_BASE = 2000
MAX_TOKENS_POR_BLOQUE_PLAN = 120  # ~120 tokens por bloque en el JSON del plan
MAX_BLOQUES_POR_PLAN = 25  # Si hay más, dividir en partes

# Lista negra: frases típicas de IA a evitar
LISTA_NEGRA_FRASES_IA = [
    # Español
    "sin lugar a dudas", "es importante destacar", "cabe destacar",
    "es fundamental", "no es ningún secreto", "pero eso no es todo",
    "prepárate porque", "te va a volar la cabeza", "esto lo cambia todo",
    "lo que viene a continuación", "y aquí viene lo bueno",
    "en este sentido", "en primer lugar", "por último pero no menos importante",
    "dicho esto", "habiendo dicho esto", "sin más preámbulos",
    "como era de esperar", "sorprendentemente", "curiosamente",
    "interesantemente", "en realidad", "de hecho",
    "básicamente", "literalmente", "definitivamente",
    "absolutamente", "totalmente", "completamente",
    "increíblemente", "asombrosamente", "verdaderamente",
    "innegablemente", "indudablemente", "claramente",
    "obviamente", "evidentemente", "naturalmente",
    "ciertamente", "seguramente", "probablemente",
    "posiblemente", "aparentemente", "supuestamente",
    "en el mundo de", "en el ámbito de", "en el contexto de",
    "a lo largo de la historia", "desde tiempos inmemoriales",
    "en la era moderna", "en la actualidad",
    # Inglés (por si acaso)
    "it's important to note", "it's worth mentioning", "let's dive in",
    "without further ado", "buckle up", "here's the thing",
    "the truth is", "at the end of the day", "in conclusion",
    "to sum up", "in summary", "all in all",
    "last but not least", "needless to say", "it goes without saying",
    # Conectores sobreusados
    "además", "asimismo", "por otro lado", "por otra parte",
    "sin embargo", "no obstante", "a pesar de",
    "por consiguiente", "por lo tanto", "en consecuencia",
]

# Patrones regex adicionales para detectar escritura IA
PATRONES_IA_REGEX = [
    r"¿[^?]+\?\s*(?:El resultado|La respuesta|Pues bien)",  # Pregunta-respuesta inmediata
    r"(?:claro|limpio),?\s*(?:conciso)\s*y\s*(?:convincente)",  # Tricolon típico
    r"no\s+(?:solo|sólo)\s+[^,]+,\s*sino\s+(?:también|que)",  # No solo X sino también Y
    r"(?:imagina|imagínate|piensa)\s+(?:por un momento|esto)",  # Imperativos genéricos
]

# ═══════════════════════════════════════════════════════════════════════════════
# SISTEMA DE VERIFICACIÓN FACTUAL v1.0
# ═══════════════════════════════════════════════════════════════════════════════

SECCION_VERIFICACION_FACTUAL = """
═══════════════════════════════════════════════════════════════════════════════
🔍 VERIFICACIÓN FACTUAL OBLIGATORIA (ANTI-ERRORES)
═══════════════════════════════════════════════════════════════════════════════

⚠️ ANTES DE ESCRIBIR CUALQUIER DATO, APLICA ESTE PROTOCOLO:

1. DATOS VERIFICABLES - Para cada hecho específico que menciones:
   • Nombres de personajes → ¿Está bien escrito? ¿Es el nombre correcto?
   • Eventos/Batallas → ¿Quién participó REALMENTE? ¿Contra quién?
   • Fechas/Números → ¿Son precisos o aproximados?
   • Técnicas/Habilidades → ¿El nombre es correcto en el idioma original?
   • Citas textuales → ¿Son reales o parafraseadas?

2. NIVEL DE CERTEZA - Clasifica cada dato:
   ✅ VERIFICADO: Dato canónico/oficial que conoces con certeza
   ⚠️ APROXIMADO: Dato que puede tener variaciones (usa "aproximadamente", "se estima")
   🎭 ESPECULATIVO: Teorías de fans/interpretaciones (indica "según las teorías", "algunos creen")
   ❌ INVENTADO: NO incluir datos inventados como si fueran reales

3. REGLA DE ORO FACTUAL:
   - Si NO estás 100% seguro de un dato específico → GENERALIZA o usa lenguaje especulativo
   - Es mejor decir "una de las batallas más épicas" que inventar detalles incorrectos
   - Los fans DETECTAN errores inmediatamente → Destruye credibilidad

4. EJEMPLOS DE ERRORES COMUNES A EVITAR:
   ❌ Confundir quién luchó contra quién
   ❌ Atribuir técnicas/frases al personaje equivocado  
   ❌ Mezclar eventos de diferentes arcos/temporadas
   ❌ Inventar nombres de episodios/capítulos
   ❌ Confundir doblaje latino vs español vs japonés
   ❌ Fechas de lanzamiento incorrectas

5. CUANDO TENGAS DUDA:
   - Usa lenguaje general: "en una batalla legendaria" vs "en el capítulo 434"
   - Atribuye correctamente: "según se reveló" vs inventar el momento exacto
   - Sé honesto: puedes ser épico SIN inventar datos falsos

RECORDATORIO FINAL:
Tu audiencia son FANS que conocen el tema mejor que tú.
Un solo error grave = comentarios negativos + pérdida de credibilidad.
90% información precisa + 10% especulación señalizada = FÓRMULA SEGURA.
"""

ADVERTENCIA_VERIFICACION_CLIPBOARD = """
════════════════════════════════════════════════════════════════════════════════
⚠️ ADVERTENCIA DE VERIFICACIÓN FACTUAL ⚠️
════════════════════════════════════════════════════════════════════════════════

ANTES DE USAR ESTE GUIÓN, REVISA:
□ Nombres de personajes correctos
□ Eventos/batallas con participantes correctos  
□ Fechas y números verificados
□ Técnicas/habilidades con nombres originales correctos
□ Citas textuales reales (no inventadas)

🔴 Los fans detectan errores INMEDIATAMENTE
🔴 Un error grave = pérdida de credibilidad del canal

TIP: Si la IA genera algo que no reconoces, BUSCA en la wiki oficial antes de usarlo.

════════════════════════════════════════════════════════════════════════════════
"""

# ═══════════════════════════════════════════════════════════════════════════════
# SISTEMA DE 7 FICHAS PARA SHORTS v7.0 - BASADO EN 3.3B VIEWS
# ═══════════════════════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════════════════════
# BENCHMARKS REALES DE SHORTS - Datos de pruebas reales (Enero 2026)
# ═══════════════════════════════════════════════════════════════════════════════

SECCION_BENCHMARKS_REALES = """
═══════════════════════════════════════════════════════════════════════════════════════════
⚠️ BENCHMARKS REALES DE SHORTS (datos probados, no teoría)
═══════════════════════════════════════════════════════════════════════════════════════════

📊 MÉTRICAS MÍNIMAS PARA NO FRACASAR:
┌─────────────┬─────────────┬─────────────┐
│ Nivel       │ Swipe Away  │ Retención   │
├─────────────┼─────────────┼─────────────┤
│ FRACASO     │ <80%        │ <90%        │
│ MÍNIMO      │ 80%         │ 90%         │
│ BUENO       │ 85%         │ 95%         │
│ VIRAL       │ 85-90%      │ 100%        │
└─────────────┴─────────────┴─────────────┘

⚠️ OJO: 75-80% de retención NO es "bueno" - es FRACASO en shorts.

═══════════════════════════════════════════════════════════════════════════════════════════
🔥 QUÉ FUNCIONA (datos reales de videos 200K-600K views):
═══════════════════════════════════════════════════════════════════════════════════════════

✅ CONTROVERSIA CONSTANTE (no solo en hook):
   - "Oda comete el mismo error una y otra vez" → 425K views, 93% ret
   - "Vegapunk no es diferente, es mejor manipulando" → 238K views, 88% ret
   - El contenido ENTERO debe mantener la tensión, no solo el hook

✅ DESCUBRIMIENTO + ESPECIFICIDAD:
   - "Minuto 18:48 hay un mensaje en árabe" → 599K views, 90% ret
   - Datos ESPECÍFICOS (números exactos, timestamps) dan credibilidad
   - Humor genuino (easter eggs reales) funciona

✅ GENERA DOS BANDOS:
   - Videos que hacen que la gente DISCUTA en comentarios
   - "Los del manga vs los del anime"
   - "Los que defienden a X vs los que critican"

═══════════════════════════════════════════════════════════════════════════════════════════
❌ QUÉ NO FUNCIONA (datos reales de videos <50K views):
═══════════════════════════════════════════════════════════════════════════════════════════

❌ HISTORIAS BONITAS/REDENCIÓN:
   - "Django encontró redención bailando para niños" → 24K views, 83% ret
   - "Ace ayudó a reunir una familia" → 12K views, 80% ret
   - Contenido emotivo/bonito = la gente no comenta ni comparte

❌ HOOK AGRESIVO + CONTENIDO BONITO:
   - "Si crees X estás equivocado" → luego "villanos tiernos con perritos" → 49K views
   - El hook NO salva si el resto del video es "qué bonito"

❌ PERSONAJES NICHO:
   - Gedatsu, Django, personajes que pocos recuerdan → fracaso
   - Personajes populares (Zoro, Vegapunk, villanos principales) → funciona

❌ DATOS CURIOSOS SIN OPINIÓN:
   - "Nadie habla de la historia de X" + contar historia sin take → fracaso
   - Necesita OPINIÓN FUERTE o CRÍTICA, no solo información

═══════════════════════════════════════════════════════════════════════════════════════════
"""

SECCION_DETECTOR_CONTENIDO = """
═══════════════════════════════════════════════════════════════════════════════════════════
🚨 AUTO-DETECCIÓN: ¿ES CONTENIDO "BONITO"?
═══════════════════════════════════════════════════════════════════════════════════════════

ANTES DE ESCRIBIR, pregúntate:

1. ¿El contenido genera DEBATE o solo "qué interesante"?
   - Si es "qué interesante" → AÑADE CONTROVERSIA
   
2. ¿Alguien va a DEFENDER o ATACAR algo en comentarios?
   - Si no → el video NO va a funcionar
   
3. ¿Hay un VILLANO o una CRÍTICA clara?
   - "Oda se equivocó", "Los fans ignoran", "Esto está sobrevalorado"
   - Si no hay crítica → AÑÁDELA

4. ¿El final es REVELACIÓN/GIRO o es "qué bonita historia"?
   - Si es bonito → CAMBIA EL ÁNGULO

⚠️ SEÑALES DE ALARMA (tu guion va a fracasar si tiene esto):
- "Encontró redención"
- "Historia emotiva/conmovedora"
- "Oda protegió nuestros corazones"
- "Lección sobre segundas oportunidades"
- "Transformación hermosa"
- Cualquier cosa que suene a Disney

✅ CÓMO ARREGLARLO:
Mismo tema + ángulo crítico:

❌ "Django encontró redención bailando para niños"
✅ "Django es la prueba de que Oda no sabe qué hacer con sus villanos"

❌ "Ace ayudó a reunir una familia"  
✅ "Oda ocultó esta historia de Ace porque sabía que haría su muerte INSOPORTABLE"

═══════════════════════════════════════════════════════════════════════════════════════════
"""

SECCION_HOOKS_ESTRICTOS = """
═══════════════════════════════════════════════════════════════════════════════════════════
📝 REGLAS DE HOOKS - VERSIÓN ESTRICTA
═══════════════════════════════════════════════════════════════════════════════════════════

MÁXIMO 12 PALABRAS. Sin excepciones.

⚠️ ELIMINAR SIEMPRE:
- "Los desarrolladores de X" → "Nos trollearon en X"
- "Lo que nadie sabe es que" → "Nadie sabe que"
- "La verdad es que" → (eliminar)
- "En realidad" → (eliminar)
- "sus propios" → (redundante)
- "completamente" → (relleno)
- "básicamente" → (relleno)
- "literalmente" → (solo si es necesario)

FÓRMULA: [ACCIÓN/ACUSACIÓN] + [TEMA] + [GANCHO]

✅ BUENOS (≤12 palabras):
- "Nos trollearon en los juegos de One Piece y nadie lo sabe" (12)
- "Oda comete el mismo error con todos sus villanos" (9)
- "Vegapunk NO es el científico bueno. Están equivocados." (9)
- "Los animadores escondieron esto en la pelea de Zoro" (9)

❌ MALOS (relleno):
- "Los desarrolladores de One Piece nos trollearon en sus propios juegos" (10 pero con relleno)
- "¿Sabías que existe una historia secreta que nadie conoce?" (genérico)
- "Lo que nadie te contó sobre la verdadera historia de X" (vago)

REGLA: Si puedes decir lo mismo con menos palabras, USA MENOS PALABRAS.
═══════════════════════════════════════════════════════════════════════════════════════════
"""

SECCION_EXPANSION_AUDIENCIA = """
═══════════════════════════════════════════════════════════════════════════════════════════
🎯 ENFOQUE DE MÁXIMO ALCANCE (OBLIGATORIO EN TODO)
═══════════════════════════════════════════════════════════════════════════════════════════

⚠️ INSTRUCCIÓN FUNDAMENTAL:
TODO guion debe crearse con el ENFOQUE de máximo alcance desde el principio.
El objetivo es que el contenido sea entretenido para CUALQUIER persona del género,
no solo para fans hardcore.

Misma información + Enfoque A = 50K views
Misma información + Enfoque B = 5M views

═══════════════════════════════════════════════════════════════════════════════════════════
🧠 MENTALIDAD DE CREACIÓN:
═══════════════════════════════════════════════════════════════════════════════════════════

SIEMPRE preguntarte: "¿Cómo expongo esta información para que le interese al 
MÁXIMO número de personas dentro del género?"

NO: Crear guion → Ver si es nicho → Avisar
SÍ: Crear guion DESDE EL PRINCIPIO con enfoque de máximo alcance

═══════════════════════════════════════════════════════════════════════════════════════════
📐 TÉCNICAS DE MÁXIMO ALCANCE:
═══════════════════════════════════════════════════════════════════════════════════════════

1. CONECTAR CON ELEMENTO ULTRA-CONOCIDO:
   ❌ "Paco de los Palotes, defensa del Madrid, tiene números increíbles"
   ✅ "Este defensa que NADIE conoce podría parar a Cristiano Ronaldo"
   
2. CREAR COMPETICIÓN/COMPARACIÓN CON ÍCONO:
   ❌ "Las técnicas de este personaje secundario"
   ✅ "Este personaje tiene técnicas MÁS FUERTES que Goku"

3. USAR MOMENTO ICÓNICO COMO ANCLA:
   ❌ "Lo que pasó en Water 7 después del arco"
   ✅ "¿Recuerdas cuando murió el Merry? Mira qué pasó DESPUÉS"

4. CONVERTIR DATO EN EMOCIÓN UNIVERSAL:
   ❌ "Historia oculta de las cover stories"
   ✅ "Oda OCULTÓ esto porque sabía que haría la muerte de Ace INSOPORTABLE"

5. HACER QUE EL CASUAL DIGA "HOSTIA":
   El fan casual debe poder reaccionar con:
   - "Hostia, qué interesante"
   - "Hostia, qué divertido"  
   - "Hostia, qué impresionante"
   
   Si solo el hardcore puede apreciarlo → MAL ENFOQUE

═══════════════════════════════════════════════════════════════════════════════════════════
✅ CHECKLIST DE MÁXIMO ALCANCE (aplicar SIEMPRE):
═══════════════════════════════════════════════════════════════════════════════════════════

□ ¿El hook conecta con algo que CUALQUIER fan casual reconoce?
□ ¿Un espectador que no ha visto la serie en años lo disfrutaría?
□ ¿Estoy exponiendo desde el ángulo más AMPLIO posible?
□ ¿He conectado el tema con un elemento ultra-famoso si es posible?
□ ¿El contenido es entretenido para el público general del género?

═══════════════════════════════════════════════════════════════════════════════════════════
⚠️ RECUERDA: 
- Monetización por views = necesitas MÁXIMA exposición
- El contenido debe ser digerible para CUALQUIERA del género
- Mismo contenido, diferente enfoque = diferente techo de views
- SIEMPRE buscar el punto de vista con mayor posibilidad de viralidad
═══════════════════════════════════════════════════════════════════════════════════════════
"""

SECCION_SHORTS_FICHAS = """
═══════════════════════════════════════════════════════════════════════════════════════════
🎯 SISTEMA DE 7 FICHAS PARA SHORTS v7.0 - REGLAS OBLIGATORIAS
Basado en análisis de 3.3 mil millones de views (Estudio Paddy Galloway 2024)
═══════════════════════════════════════════════════════════════════════════════════════════

IMPORTANTE: El guión DEBE pasar las 7 fichas para maximizar viralidad.
⚠️ Fichas 1 y 2 son CRÍTICAS - si fallan, el short será FLOP automático.

═══════════════════════════════════════════════════════════════════════════════════════════
📋 FICHA 1: HOOK CAPTURE (0-3 segundos) - CRÍTICA
═══════════════════════════════════════════════════════════════════════════════════════════

OBJETIVO: Retención >70% en primeros 3 segundos (VVSA - Viewed vs Swiped Away)

✅ HOOKS QUE DEBES USAR (por efectividad):

1. PREGUNTA CURIOSA (85-92% capture):
   "¿Sabías que [dato sorprendente]?"
   "¿Por qué [personaje] nunca [acción esperada]?"
   "¿Cuál es el [superlativo] de [categoría]?"

2. COMPARATIVA/VS (88-94% capture):
   "[X] vs [Y]: ¿Cuál es realmente mejor?"
   "La diferencia entre [A] y [B] que nadie te dice"

3. REVELACIÓN/SECRETO (86-93% capture):
   "Lo que nadie te contó sobre [tema]"
   "Nadie habla de esto pero [revelación]"
   "El secreto que [grupo] no quiere que sepas"

4. CONTRADICCIÓN (84-91% capture):
   "Te mintieron sobre [tema]"
   "[Creencia común] es completamente FALSO"

5. RANKING/LISTA (82-89% capture):
   "Los 5 [elementos] más [adjetivo] de [categoría]"
   "El más [superlativo] de todos los tiempos"

❌ HOOKS PROHIBIDOS (causan 20-35% skip rate - MUERTE DEL VIDEO):
- "Hola", "Bienvenidos", "Qué tal" → 35% skip
- "[Personaje] NO sabe..." → 24% skip  
- "El ERROR de..." → 22% skip
- "Por qué [X] es MALO..." → 26% skip
- "El FALLO de..." → 21% skip
- "Lo PEOR de..." → 25% skip
- "Antes de empezar..." → 28% skip
- "En este video vamos a..." → 25% skip

🎯 REGLA DE ORO: POSITIVO > NEGATIVO siempre
✅ "El más INFRAVALORADO" > ❌ "El más SOBREVALORADO"
✅ "Lo que NADIE sabe" > ❌ "Lo que todos IGNORAN"
✅ "El SECRETO detrás" > ❌ "El PROBLEMA con"

═══════════════════════════════════════════════════════════════════════════════════════════
📋 FICHA 2: RETENTION (Estructura del guión) - CRÍTICA
═══════════════════════════════════════════════════════════════════════════════════════════

OBJETIVO: Curva de retención PLANA (no descendente) - mínimo 70% completion

🎣 SISTEMA DE CEBOS (información nueva cada 8-10 segundos):
- 30 seg = 3 cebos mínimo
- 45 seg = 4-5 cebos mínimo
- 60 seg = 6 cebos mínimo
- 90 seg = 9 cebos mínimo

📈 PROGRESIÓN ASCENDENTE OBLIGATORIA:
CEBO 1 (seg 3-10): Dato interesante → Engancha
CEBO 2 (seg 10-20): Dato más impactante → Construye
CEBO 3 (seg 20-30): Dato sorprendente → Eleva
CEBO 4 (seg 30-40): Revelación parcial → Tensión
CEBO 5 (seg 40-50): Giro inesperado → Pico
CEBO 6 (seg 50-60): Clímax + Cierre loop → Satisfacción

⚠️ ERROR FATAL: Dar el mejor dato al principio y decaer

🔄 TÉCNICA DE OPEN LOOPS (+40% retention):
- Abrir curiosidad al principio: "Y lo más loco viene al final..."
- Mantener loop abierto durante el video
- Cerrar loop en los últimos 5 segundos

❌ PALABRAS/FRASES DE RELLENO PROHIBIDAS:
- "La cosa es que..." → -8% retención
- "Básicamente..." → -6% retención
- "Resulta que..." → -5% retención
- "Lo que pasa es..." → -7% retención
- "Como ya sabes..." → -9% retención
- "Obviamente..." → -5% retención
- "O sea..." → -3% retención
- "En realidad..." → -4% retención

📊 VELOCIDAD ÓPTIMA: 2.5-3.0 palabras/segundo
- 30 seg = 75-90 palabras
- 60 seg = 150-180 palabras
- 90 seg = 225-270 palabras

🔀 PATTERN INTERRUPTS (insertar cada 15-20 segundos):
- "Pero aquí viene lo interesante..."
- "Y esto es donde se pone loco..."
- "Espera porque esto cambia todo..."
- "Pero ojo con esto..."

═══════════════════════════════════════════════════════════════════════════════════════════
📋 FICHA 3: ENGAGEMENT (Potencial de comentarios)
═══════════════════════════════════════════════════════════════════════════════════════════

OBJETIVO: Generar debate y participación activa

📊 CATEGORÍAS POR POTENCIAL (elige la mejor para tu tema):
- Power Scaling: 400-800 comentarios ("¿Quién ganaría: X vs Y?")
- Rankings polémicos: 350-700 comentarios ("Top 5 más fuertes...")
- Injusticia Narrativa: 300-600 comentarios ("X merecía más...")
- Teorías: 250-500 comentarios ("¿Y si X en realidad...?")
- Revelaciones: 200-400 comentarios ("Dato oculto que nadie vio")
- Crítica: 150-300 comentarios ("Lo que falló en...")
- Educativo puro: 50-150 comentarios (EVITAR si es posible)

🎯 TRIGGERS DE ENGAGEMENT (incluir al menos 1 al final):
- "¿Tú qué opinas? ¿[Opción A] o [Opción B]?"
- "Déjame en comentarios si estás de acuerdo"
- "¿Cuál es tu [elemento] favorito?"
- "Esto va a generar debate pero..."
- "La mayoría está equivocada sobre esto"

═══════════════════════════════════════════════════════════════════════════════════════════
📋 FICHA 4: LOOP/REPLAY (Replay rate >10%)
═══════════════════════════════════════════════════════════════════════════════════════════

TÉCNICAS PARA GENERAR REPLAYS:

1. GIRO FINAL SORPRESA: Revelación que recontextualiza todo el video
   "Pero solo UNA de estas fue prohibida..."
   "Y lo más loco es que nadie se dio cuenta..."
   "Esto cambia TODO lo que creías saber..."

2. DATOS DENSOS: Información que requiere re-ver para procesar
   - Números específicos
   - Listas rápidas
   - Comparativas visuales

3. CONEXIÓN INICIO-FIN: Final que conecta con el hook inicial

═══════════════════════════════════════════════════════════════════════════════════════════
📋 FICHA 5: FORMATO TÉCNICO
═══════════════════════════════════════════════════════════════════════════════════════════

DURACIÓN ÓPTIMA POR TIPO:
- Dato rápido: 15-25 seg
- Explicación: 45-60 seg (SWEET SPOT - mayor viralidad)
- Historia/Narrativa: 50-60 seg
- Ranking/Lista: 45-60 seg
- Comparativa: 30-45 seg

ESTRUCTURA TEMPORAL (60 seg):
[0-3s]   HOOK - Captura inmediata (máx 15 palabras)
[3-10s]  CONTEXTO - Setup rápido
[10-25s] DESARROLLO 1 - Primer bloque de valor
[25-40s] DESARROLLO 2 - Escalada + pattern interrupt
[40-52s] CLÍMAX - Punto más alto de tensión/revelación
[52-58s] RESOLUCIÓN - Cierre del loop
[58-60s] CTA - Pregunta para comentarios

═══════════════════════════════════════════════════════════════════════════════════════════
📋 FICHA 6: ORIGINALIDAD
═══════════════════════════════════════════════════════════════════════════════════════════

DIFERENCIACIÓN vs COMPETENCIA:
1. Ángulo único: Misma información, perspectiva diferente
2. Dato exclusivo: Algo que otros no mencionan
3. Conexión inesperada: Relacionar con tema diferente

EVITAR:
- Enfoques genéricos que todos usan
- Copiar estructura exacta de otros creadores
- Afirmaciones obvias sin valor añadido

═══════════════════════════════════════════════════════════════════════════════════════════
📋 FICHA 7: ESTRUCTURA NARRATIVA
═══════════════════════════════════════════════════════════════════════════════════════════

STORYTELLING EFECTIVO:
1. INICIO: Hook directo, SIN introducción ni saludos
2. DESARROLLO: Escalada progresiva de tensión/interés
3. CLÍMAX: Momento de máximo impacto (segundo 40-52)
4. CIERRE: Resolución + invitación a engagement

NUNCA:
- Empezar con contexto innecesario
- Revelar el clímax antes de tiempo
- Terminar sin punch o call to action
- Usar transiciones largas entre puntos

═══════════════════════════════════════════════════════════════════════════════════════════
✅ CHECKLIST FINAL ANTES DE ENTREGAR EL GUIÓN:
═══════════════════════════════════════════════════════════════════════════════════════════

FICHA 1 - HOOK:
□ ¿Hook en primeros 3 segundos?
□ ¿Tipo positivo (curiosidad) no negativo (crítica)?
□ ¿Promete valor sin revelar todo?
□ ¿Sin saludos ni introducciones?

FICHA 2 - RETENTION:
□ ¿Cebo nuevo cada 8-10 segundos?
□ ¿Progresión ascendente de impacto?
□ ¿Sin palabras de relleno?
□ ¿Open loop que cierra al final?
□ ¿Velocidad 2.5-3.0 palabras/seg?
□ ¿Pattern interrupts cada 15-20 seg?

FICHA 3 - ENGAGEMENT:
□ ¿Tema genera debate natural?
□ ¿Invitación a comentar al final?

FICHA 4 - LOOP:
□ ¿Giro/revelación sorpresa al final?

FICHA 5 - FORMATO:
□ ¿Duración óptima para el tipo de contenido?

FICHA 6 - ORIGINALIDAD:
□ ¿Ángulo único vs competencia?

FICHA 7 - ESTRUCTURA:
□ ¿Narrativa inicio-desarrollo-clímax-cierre?

═══════════════════════════════════════════════════════════════════════════════════════════
📊 PREDICCIÓN DE RESULTADOS:
- 7/7 fichas = 🔥 VIRAL (1M-5M+ views)
- 6/7 fichas = ✅ SOLID-VIRAL (700K-1M views)
- 5/7 fichas = ✅ SOLID (400-700K views)
- 4/7 fichas = ⚠️ AVERAGE (200-400K views)
- 3/7 fichas = ❌ BAJO (100-200K views)
- <3 fichas = ❌ FLOP (<100K views)
═══════════════════════════════════════════════════════════════════════════════════════════

🔄 EJEMPLO DE TRANSFORMACIÓN:

❌ ANTES (FLOP - 50K views):
"Hola chicos, hoy vamos a hablar de los Hokages. La cosa es que cada uno tiene 
su técnica especial. Básicamente, Hashirama creó..."

✅ DESPUÉS (VIRAL - 4M views):
"¿Cuál es el jutsu más DEVASTADOR de cada Hokage? Algunos son tan bestias que 
están PROHIBIDOS. Hashirama creó el Shin Suusenju - miles de brazos que 
aplastaron al Susano perfecto de Madara. Tobirama inventó el Edo Tensei - 
literalmente trae muertos de vuelta. Pero solo UNA técnica fue prohibida 
para su propio creador... ¿Cuál crees que es?"

Diferencias clave:
✅ Hook de pregunta + superlativo
✅ Sin saludo ni introducción
✅ Sin relleno ("básicamente", "la cosa es que")
✅ Cebo cada 8-10 segundos
✅ Giro final sorpresa
✅ Pregunta para engagement
═══════════════════════════════════════════════════════════════════════════════════════════
"""

# ═══════════════════════════════════════════════════════════════════════════════
# DATACLASSES PARA SISTEMA DE BLOQUES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class BloqueGuion:
    """Representa un bloque individual del guión."""
    numero: int
    seccion: str
    objetivo: str
    palabras_objetivo: int
    elementos_clave: List[str]
    emocion_objetivo: str
    conecta_con_siguiente: str
    contenido: str = ""
    resumen: str = ""
    neurotransmisor: str = ""


@dataclass
class PlanGuion:
    """Plan estructurado para generar el guión por bloques."""
    titulo: str
    tema: str
    estructura: str
    arco: str
    duracion: str
    bloques: List[BloqueGuion] = field(default_factory=list)
    total_palabras: int = 0
    curva_neuro: str = ""
    dual_story: Dict = field(default_factory=dict)

# ═══════════════════════════════════════════════════════════════════════════════
# DATOS SIMPLIFICADOS CON NOMBRES CLAROS
# ═══════════════════════════════════════════════════════════════════════════════

HOOKS = {
    "🔍 Curiosidad": {
        "id": "curiosidad",
        "desc": "Crea intriga que OBLIGA a seguir viendo",
        "mejor_para": "Educativo, tutoriales, revelaciones",
        "ejemplo": "Esto es lo que nadie te cuenta sobre..."
    },
    "⚡ Controversia": {
        "id": "controversia",
        "desc": "Desafía creencias, genera debate (+63% CTR)",
        "mejor_para": "Opiniones, desmitificación, polémicas",
        "ejemplo": "Todo lo que te dijeron sobre X está mal..."
    },
    "📖 Historia Personal": {
        "id": "historia_personal",
        "desc": "Conecta emocionalmente, reduce objeciones",
        "mejor_para": "Transformaciones, lecciones de vida",
        "ejemplo": "Hace 3 años, yo estaba arruinado..."
    },
    "👥 Prueba Social": {
        "id": "prueba_social",
        "desc": "Muestra que otros ya lo hacen (FOMO)",
        "mejor_para": "Tendencias, productos, comunidades",
        "ejemplo": "5 millones ya descubrieron esto..."
    },
    "⏰ Urgencia": {
        "id": "urgencia_escasez",
        "desc": "Crea sensación de tiempo limitado",
        "mejor_para": "Ofertas, oportunidades, lanzamientos",
        "ejemplo": "Última oportunidad para..."
    },
    "🦋 Transformación": {
        "id": "transformacion",
        "desc": "Promete un cambio significativo",
        "mejor_para": "Tutoriales, fitness, desarrollo personal",
        "ejemplo": "Cómo pasar de 0 a 10K en 30 días..."
    },
    "🔢 Número Específico": {
        "id": "numero_especifico",
        "desc": "Números = credibilidad + expectativas claras",
        "mejor_para": "Listicles, rankings, tutoriales",
        "ejemplo": "7 errores que están arruinando tu..."
    },
    "❓ Pregunta": {
        "id": "pregunta_retorica",
        "desc": "El cerebro NO puede ignorar preguntas",
        "mejor_para": "Reflexión, problemas comunes",
        "ejemplo": "¿Estás cometiendo este error con...?"
    },
    "🔓 Secreto": {
        "id": "secreto_revelado",
        "desc": "Información exclusiva, insider knowledge",
        "mejor_para": "Nichos específicos, hacks, trucos",
        "ejemplo": "El secreto que X no quiere que sepas..."
    },
    "🤝 Empatía": {
        "id": "empatia_identificacion",
        "desc": "El espectador se siente comprendido",
        "mejor_para": "Nicho específico, comunidades",
        "ejemplo": "Si eres X, esto es para ti..."
    }
}

ESTRUCTURAS = {
    "🎭 3 Actos (Simple)": {
        "id": "tres_actos",
        "desc": "Inicio → Desarrollo → Final. La más fácil.",
        "mejor_para": "Cualquier duración, principiantes",
        "beats": "Setup (25%) → Confrontación (50%) → Resolución (25%)",
        "distribucion": {
            "Hook": 5,
            "Acto 1 - Setup/Intro": 20,
            "Acto 2 - Desarrollo/Confrontación": 50,
            "Acto 3 - Resolución/Climax": 20,
            "CTA/Cierre": 5
        }
    },
    "💢 PAS (Problema-Solución)": {
        "id": "pas",
        "desc": "Problema → Amplifica dolor → Solución",
        "mejor_para": "Ventas, tutoriales, shorts",
        "beats": "Problema (30%) → Agitar (40%) → Solución (30%)",
        "distribucion": {
            "Hook": 5,
            "PROBLEMA - Identificar el dolor": 25,
            "AGITAR - Amplificar consecuencias": 30,
            "SOLUCIÓN - Presentar la respuesta": 30,
            "CTA/Cierre": 10
        }
    },
    "📢 AIDA (Marketing)": {
        "id": "aida",
        "desc": "Atención → Interés → Deseo → Acción",
        "mejor_para": "Promociones, productos, CTAs fuertes",
        "beats": "Atención (15%) → Interés (30%) → Deseo (35%) → Acción (20%)",
        "distribucion": {
            "ATENCIÓN - Hook impactante": 15,
            "INTERÉS - Desarrollar curiosidad": 30,
            "DESEO - Crear necesidad": 35,
            "ACCIÓN - CTA directo": 20
        }
    },
    "⭕ Story Circle (8 pasos)": {
        "id": "story_circle",
        "desc": "Viaje circular del protagonista (Dan Harmon)",
        "mejor_para": "Videos medios (5-15 min), episodios, narrativas",
        "beats": "Zona confort → Necesidad → Viaje → Búsqueda → Encuentra → Paga → Regresa → Cambiado",
        "distribucion": {
            "1. Zona de Confort": 10,
            "2. Necesidad/Deseo": 10,
            "3. Cruzar el Umbral": 10,
            "4. Camino de Búsqueda": 15,
            "5. Encontrar lo Buscado": 20,
            "6. Pagar el Precio": 15,
            "7. Regresar": 10,
            "8. Cambiado + CTA": 10
        }
    },
    "🐱 Save the Cat (15 beats)": {
        "id": "save_the_cat",
        "desc": "Estructura Hollywood completa",
        "mejor_para": "Videos largos (10+ min), documentales, what if épicos",
        "beats": "Opening → Theme → Setup → Catalyst → Debate → Break2 → BStory → Fun&Games → Midpoint → BadGuys → AllLost → DarkNight → Break3 → Finale → FinalImage",
        "distribucion": {
            "1. Opening Image": 2,
            "2. Theme Stated": 3,
            "3. Setup": 8,
            "4. Catalyst": 5,
            "5. Debate": 8,
            "6. Break into Two": 3,
            "7. B Story": 5,
            "8. Fun and Games": 15,
            "9. Midpoint": 5,
            "10. Bad Guys Close In": 12,
            "11. All Is Lost": 5,
            "12. Dark Night of Soul": 8,
            "13. Break into Three": 3,
            "14. Finale": 13,
            "15. Final Image + CTA": 5
        }
    },
    "🦸 Viaje del Héroe (12 etapas)": {
        "id": "heros_journey",
        "desc": "El monomito universal de Campbell",
        "mejor_para": "Documentales épicos, inspiracional, what if largos",
        "beats": "Mundo Ordinario → Llamada → Rechazo → Mentor → Umbral → Pruebas → Acercamiento → Calvario → Recompensa → Camino de Vuelta → Resurrección → Retorno",
        "distribucion": {
            "1. Mundo Ordinario": 8,
            "2. Llamada a la Aventura": 5,
            "3. Rechazo de la Llamada": 5,
            "4. Encuentro con el Mentor": 7,
            "5. Cruce del Umbral": 5,
            "6. Pruebas/Aliados/Enemigos": 15,
            "7. Acercamiento a la Cueva": 8,
            "8. Calvario - Prueba Suprema": 12,
            "9. Recompensa": 10,
            "10. Camino de Regreso": 8,
            "11. Resurrección": 10,
            "12. Retorno con Elixir + CTA": 7
        }
    },
    "🌉 BAB (Antes-Después)": {
        "id": "bab",
        "desc": "Antes → Después → Cómo llegar",
        "mejor_para": "Transformaciones, testimonios, tutoriales",
        "beats": "Estado Antes (30%) → Estado Después (40%) → El Puente (30%)",
        "distribucion": {
            "Hook": 5,
            "ANTES - Estado inicial/problema": 25,
            "DESPUÉS - Resultado deseado": 35,
            "PUENTE - Cómo llegar ahí": 30,
            "CTA": 5
        }
    },
    "🎌 Kishotenketsu (Sin conflicto)": {
        "id": "kishotenketsu",
        "desc": "Estructura japonesa con giro sorpresa",
        "mejor_para": "Slice-of-life, explicaciones, comparaciones, anime",
        "beats": "Intro (25%) → Desarrollo (25%) → GIRO (25%) → Conclusión (25%)",
        "distribucion": {
            "KI - Introducción": 25,
            "SHO - Desarrollo": 25,
            "TEN - GIRO/Twist sorpresa": 25,
            "KETSU - Conclusión + CTA": 25
        }
    },
    "📚 StoryBrand (Cliente héroe)": {
        "id": "storybrand",
        "desc": "El CLIENTE es el héroe, TÚ eres el guía",
        "mejor_para": "Videos de marca, empresas, ventas",
        "beats": "Cliente quiere → Problema bloquea → Tú guías → Plan → CTA → Fracaso si no → Éxito si sí",
        "distribucion": {
            "1. Cliente tiene DESEO": 10,
            "2. PROBLEMA le bloquea": 15,
            "3. Aparece GUÍA (tú)": 15,
            "4. Le da un PLAN": 20,
            "5. Llamada a ACCIÓN": 10,
            "6. Evita el FRACASO": 15,
            "7. Consigue ÉXITO + CTA": 15
        }
    }
}

ARCOS = {
    "🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN": {
        "id": "man_in_hole",
        "desc": "Cae en problema → Sale victorioso. 40% del contenido viral usa esto.",
        "trayectoria": "Empieza bien → Cae → Se recupera → Triunfa",
        "mejor_para": "CASI TODO: tutoriales, historias, problema-solución"
    },
    "📈 Ascenso Continuo (⬆️)": {
        "id": "rags_to_riches",
        "desc": "Todo mejora progresivamente",
        "trayectoria": "Empieza mal → Mejora → Mejora más → Éxito total",
        "mejor_para": "Motivación, éxito, tutoriales de mejora"
    },
    "👸 Cenicienta (⬆️⬇️⬆️)": {
        "id": "cinderella",
        "desc": "Mejora → Retroceso → Triunfo final. Montaña rusa.",
        "trayectoria": "Mejora → Algo sale mal → Se recupera y triunfa",
        "mejor_para": "Transformaciones complejas, drama, romance"
    },
    "🪽 Ícaro (⬆️⬇️)": {
        "id": "icarus",
        "desc": "Éxito → Caída. Advertencia sobre el exceso.",
        "trayectoria": "Todo va bien → Éxito → Colapso total",
        "mejor_para": "Advertencias, análisis de fracasos, lecciones"
    },
    "📉 Tragedia (⬇️)": {
        "id": "tragedy",
        "desc": "Todo empeora progresivamente",
        "trayectoria": "Empieza bien → Empeora → Empeora más → Final trágico",
        "mejor_para": "Documentales de crisis, concienciación"
    },
    "👁️ Edipo (⬇️⬆️⬇️)": {
        "id": "oedipus",
        "desc": "Esperanza frustrada. Muy dramático.",
        "trayectoria": "Cae → Se recupera → Vuelve a caer",
        "mejor_para": "Tragedias, dramas complejos"
    }
}

DURACIONES = {
    "⚡ Short 30s (Ultra-corto)": {
        "id": "short_30s",
        "desc": "El formato más rápido - un solo punto de impacto",
        "estructura": "Hook 0-2s → Punto único 2-22s → Climax 22-27s → CTA 27-30s",
        "tips": "UN solo mensaje. Sin rodeos. Pattern interrupt cada 2 segundos.",
        "plataformas": "TikTok, Instagram Reels, YouTube Shorts",
        "retencion_objetivo": "85%+ para boost algorítmico",
        "pattern_interrupts": "Cada 2 segundos (cambios rápidos, muy dinámico)",
        "palabras_minimo": 90,
        "palabras_maximo": 110,
        "caracteres_aprox": "450-600 caracteres",
        "errores_comunes": [
            "Intentar meter demasiada información",
            "Hook >2 segundos",
            "No ser directo al punto"
        ],
        "mejor_para": "Clips virales, un dato impactante, momentos WTF"
    },
    "⚡ Short 60s (TikTok/Reels/Shorts)": {
        "id": "short_60s",
        "desc": "Máximo impacto en mínimo tiempo",
        "estructura": "Hook 0-3s → Setup 3-10s → Core 10-45s → Climax 45-52s → CTA 52-60s",
        "tips": "Pattern interrupt cada 2-3 segundos. 75%+ retención para boost.",
        "plataformas": "TikTok, Instagram Reels, YouTube Shorts, Facebook Reels",
        "retencion_objetivo": "75%+ para que el algoritmo lo empuje",
        "pattern_interrupts": "Cada 2-3 segundos (cambio de plano, zoom, texto, sonido)",
        "palabras_minimo": 170,
        "palabras_maximo": 200,
        "caracteres_aprox": "900-1,200 caracteres",
        "errores_comunes": [
            "Hook demasiado largo (>3s = scroll)",
            "No llegar al punto rápido",
            "Sin CTA al final",
            "Pocas interrupciones visuales"
        ],
        "mejor_para": "Viralidad rápida, contenido de consumo inmediato, ganar seguidores"
    },
    "⚡ Short 90s (1:30)": {
        "id": "short_90s",
        "desc": "Short extendido - 2-3 puntos rápidos",
        "estructura": "Hook 0-3s → Punto 1 (3-30s) → Punto 2 (30-60s) → Punto 3/Climax (60-80s) → CTA (80-90s)",
        "tips": "Pattern interrupt cada 3-4 segundos. Ideal para 'top 3' rápidos.",
        "plataformas": "TikTok, Instagram Reels, YouTube Shorts",
        "retencion_objetivo": "70%+ para boost",
        "pattern_interrupts": "Cada 3-4 segundos",
        "palabras_minimo": 250,
        "palabras_maximo": 300,
        "caracteres_aprox": "1,600-2,000 caracteres",
        "errores_comunes": [
            "Demasiado lento para el formato",
            "Transiciones largas entre puntos",
            "No mantener energía alta"
        ],
        "mejor_para": "Mini tutoriales, top 3 rápido, comparativas express"
    },
    "⚡ Short 2 Min": {
        "id": "short_2min",
        "desc": "Short largo - storytelling rápido o 4-5 puntos",
        "estructura": "Hook 0-3s → Setup 3-15s → Core 15-90s → Climax 90-105s → CTA 105-120s",
        "tips": "Pattern interrupt cada 5-7 segundos. Necesita mantener ritmo alto.",
        "plataformas": "TikTok, YouTube Shorts, Instagram",
        "retencion_objetivo": "60-70%",
        "pattern_interrupts": "Cada 5-7 segundos",
        "palabras_minimo": 320,
        "palabras_maximo": 400,
        "caracteres_aprox": "1,800-2,400 caracteres",
        "errores_comunes": [
            "Perder ritmo a mitad del video",
            "Demasiadas pausas",
            "Introducción larga"
        ],
        "mejor_para": "Storytime corto, tutoriales rápidos, explicaciones con ejemplos"
    },
    "📱 Video 3 Min": {
        "id": "short_3min",
        "desc": "YouTube corto, TikTok extendido",
        "estructura": "Hook → Problema → Promesa → Punto 1 → Punto 2 → Punto 3 → Climax → CTA",
        "tips": "Pattern interrupt cada 10-15 segundos. 50-60% retención.",
        "plataformas": "YouTube (shorts largos), TikTok extendido, Instagram",
        "retencion_objetivo": "50-60% promedio",
        "pattern_interrupts": "Cada 10-15 segundos (transiciones, B-roll, zoom)",
        "palabras_minimo": 480,
        "palabras_maximo": 560,
        "caracteres_aprox": "2,500-3,200 caracteres",
        "errores_comunes": [
            "Introducción muy larga",
            "No estructurar en puntos claros",
            "Monotonía visual",
            "Olvidar el CTA"
        ],
        "mejor_para": "Reviews rápidos, tutoriales cortos, listicles de 3-5 puntos"
    },
    "📺 Video 8-10 Min (YouTube)": {
        "id": "medium_10min",
        "desc": "Formato YouTube estándar con ads (8+ min para mid-rolls)",
        "estructura": "Hook → Intro → 3-4 secciones principales → Climax → CTA",
        "tips": "Pattern interrupt cada 20-30 segundos. 40-50% retención.",
        "plataformas": "YouTube (formato ideal para monetización)",
        "retencion_objetivo": "40-50% (muy bueno), 50%+ (excelente)",
        "pattern_interrupts": "Cada 20-30 segundos (cambios de sección, preguntas, datos)",
        "palabras_minimo": 1200,
        "palabras_maximo": 1500,
        "caracteres_aprox": "8,000-10,000 caracteres",
        "errores_comunes": [
            "No estructurar en secciones claras",
            "Sin cliffhangers entre secciones",
            "Introducción >1 minuto",
            "No variar ritmo/energía"
        ],
        "mejor_para": "Tutoriales completos, análisis, reviews detallados"
    },
    "🎬 Video 15-20 Min": {
        "id": "medium_20min",
        "desc": "Análisis profundo, what if desarrollado",
        "estructura": "Hook → Intro → Acto 1 (setup) → Acto 2 (desarrollo) → Acto 3 (resolución) → CTA",
        "tips": "Dividir en 3-4 capítulos claros. Pattern interrupt cada 30-45 segundos.",
        "plataformas": "YouTube",
        "retencion_objetivo": "35-45% (bueno para este formato)",
        "pattern_interrupts": "Cada 30-45 segundos + transiciones entre capítulos",
        "palabras_minimo": 2200,
        "palabras_maximo": 3000,
        "caracteres_aprox": "15,000-20,000 caracteres",
        "errores_comunes": [
            "No dividir en capítulos visuales",
            "Desarrollo plano sin picos emocionales",
            "Sin mini-clímax cada 5-7 minutos",
            "Introducción >90 segundos"
        ],
        "mejor_para": "What if anime, teorías desarrolladas, análisis de personajes"
    },
    "🎥 Video 30 Min": {
        "id": "long_30min",
        "desc": "Documentales cortos, análisis extenso",
        "estructura": "Hook → Intro → Capítulo 1 → Capítulo 2 → Capítulo 3 → Climax → Cierre",
        "tips": "Cada capítulo es un mini-video de 8-10 min con su propio arco.",
        "plataformas": "YouTube (documentales)",
        "retencion_objetivo": "30-40% (muy bueno para formato largo)",
        "pattern_interrupts": "Cada 30-60 segundos + divisiones por capítulos",
        "palabras_minimo": 4200,
        "palabras_maximo": 4800,
        "caracteres_aprox": "28,000-32,000 caracteres",
        "errores_comunes": [
            "No dividir en capítulos claros",
            "Ritmo monótono todo el video",
            "Sin mini-clímax cada 10 min",
            "Olvidar recapitular puntos clave"
        ],
        "mejor_para": "Documentales, icebergs nivel medio, what if extendido"
    },
    "🎥 Video 40 Min": {
        "id": "long_40min",
        "desc": "Documental medio-largo, iceberg desarrollado",
        "estructura": "Hook → Intro → 4 Capítulos de 10 min cada uno → Gran Climax → Cierre",
        "tips": "4 capítulos bien definidos. Cada uno con su mini-arco. Cliffhangers entre capítulos.",
        "plataformas": "YouTube (documentales, análisis)",
        "retencion_objetivo": "28-38%",
        "pattern_interrupts": "Cada 40-50 segundos + transiciones de capítulo claras",
        "palabras_minimo": 5600,
        "palabras_maximo": 6400,
        "caracteres_aprox": "37,000-43,000 caracteres",
        "errores_comunes": [
            "Capítulos desbalanceados en duración",
            "Sin transiciones claras entre secciones",
            "No mantener tensión narrativa",
            "Olvidar recapitulaciones"
        ],
        "mejor_para": "Icebergs nivel 5-7, what if desarrollados, análisis de temporadas"
    },
    "🎞️ Video 45 Min": {
        "id": "long_45min",
        "desc": "Documental medio, iceberg completo",
        "estructura": "Hook → Intro → 4-5 Capítulos con arcos propios → Gran Climax → Cierre épico",
        "tips": "Estructura de 4-5 capítulos de ~9 min cada uno. Cada capítulo tiene hook-desarrollo-clímax.",
        "plataformas": "YouTube (documentales, icebergs)",
        "retencion_objetivo": "25-35%",
        "pattern_interrupts": "Cada 45-60 segundos + transiciones de capítulo",
        "palabras_minimo": 6300,
        "palabras_maximo": 7200,
        "caracteres_aprox": "42,000-48,000 caracteres",
        "errores_comunes": [
            "No mantener tensión entre capítulos",
            "Capítulos sin cliffhanger al final",
            "No variar el ritmo emocional",
            "Información demasiado densa sin pausas"
        ],
        "mejor_para": "Icebergs completos, documentales de misterio, análisis exhaustivo"
    },
    "🎞️ Video 50 Min": {
        "id": "long_50min",
        "desc": "Documental largo, iceberg extendido",
        "estructura": "Hook → Intro → 5 Capítulos de 10 min cada uno → Gran Climax → Cierre épico",
        "tips": "5 capítulos bien estructurados. Cada uno con arco propio. Transiciones épicas entre capítulos.",
        "plataformas": "YouTube (documentales premium)",
        "retencion_objetivo": "22-32%",
        "pattern_interrupts": "Cada 50-60 segundos + transiciones de capítulo",
        "palabras_minimo": 7000,
        "palabras_maximo": 8000,
        "caracteres_aprox": "47,000-53,000 caracteres",
        "errores_comunes": [
            "Capítulos demasiado largos sin pausas",
            "Perder el hilo narrativo principal",
            "No variar intensidad entre capítulos",
            "Sin cliffhangers entre secciones"
        ],
        "mejor_para": "Icebergs nivel 8-10, documentales de investigación, what if complejos"
    },
    "🎬 Video 1 Hora": {
        "id": "ultra_1h",
        "desc": "Documental largo, iceberg profundo, what if épico",
        "estructura": "PARTE 1 (20 min) → PARTE 2 (20 min) → PARTE 3 (20 min) - Cada parte con 2-3 capítulos",
        "tips": "Dividir en 3 PARTES principales. Cada parte funciona casi como video independiente. Cliffhangers FUERTES entre partes.",
        "plataformas": "YouTube (documentales premium)",
        "retencion_objetivo": "20-30% (excelente para 1 hora)",
        "pattern_interrupts": "Cada 45-60 segundos + transiciones de capítulo + separadores de parte",
        "palabras_minimo": 8400,
        "palabras_maximo": 9600,
        "caracteres_aprox": "56,000-64,000 caracteres",
        "errores_comunes": [
            "No dividir en partes claras",
            "Perder al espectador en la mitad",
            "Sin ganchos para retener entre partes",
            "Densidad de información constante (agota)",
            "No incluir momentos de 'respiro' emocional"
        ],
        "mejor_para": "Icebergs profundos, documentales completos, what if épicos multi-escenario"
    },
    "🏆 Video 2 Horas (Documental Épico)": {
        "id": "epic_2h",
        "desc": "Documental cinematográfico, iceberg legendario, saga what if",
        "estructura": "6 ACTOS de 20 min cada uno. Cada acto tiene: Hook → 3 capítulos → Mini-clímax. Estructura de película.",
        "tips": "Tratar como PELÍCULA. 6 actos con estructura de 3 actos dentro de cada uno. Necesita momentos de humor/respiro para no agotar. Cliffhangers de película entre actos.",
        "plataformas": "YouTube (contenido premium, cult following)",
        "retencion_objetivo": "15-25% (muy bueno para 2 horas)",
        "pattern_interrupts": "Cada 60 segundos + transiciones + separadores de acto con recapitulación",
        "palabras_minimo": 16800,
        "palabras_maximo": 19200,
        "caracteres_aprox": "112,000-128,000 caracteres",
        "errores_comunes": [
            "No estructurar como película (6 actos)",
            "Densidad constante sin momentos ligeros",
            "Sin recapitulaciones periódicas",
            "Perder el hilo narrativo principal",
            "No recompensar al espectador periódicamente",
            "Olvidar que el espectador necesita 'descansos' emocionales"
        ],
        "mejor_para": "Icebergs legendarios (nivel 10+), documentales cinematográficos, sagas what if completas, contenido de culto"
    },
    "🎖️ Video 3 Horas (Saga)": {
        "id": "saga_3h",
        "desc": "Saga épica, iceberg de niveles masivos, documental definitivo",
        "estructura": "3 PARTES de 1 hora cada una. Cada parte tiene 3 actos de 20 min. Total: 9 actos con estructura propia.",
        "tips": "Cada PARTE funciona como película independiente pero conectada. Recapitulación obligatoria entre partes. Música épica en transiciones.",
        "plataformas": "YouTube (contenido de culto, maratones)",
        "retencion_objetivo": "10-20%",
        "pattern_interrupts": "Cada 60-90 segundos + separadores de parte con recap",
        "palabras_minimo": 25200,
        "palabras_maximo": 28800,
        "caracteres_aprox": "168,000-192,000 caracteres",
        "errores_comunes": [
            "No estructurar en 3 partes claras",
            "Sin recapitulaciones entre partes",
            "Densidad constante que agota",
            "Olvidar recompensar al espectador cada 30-40 min"
        ],
        "mejor_para": "Icebergs nivel 15+, sagas what if multiverse, documentales definitivos"
    },
    "👑 Video 4 Horas (Opus)": {
        "id": "opus_4h",
        "desc": "La obra maestra definitiva - contenido de culto absoluto",
        "estructura": "4 PARTES de 1 hora cada una. Cada parte es una película completa con 3 actos. Total: 12 actos.",
        "tips": "Solo para contenido que REALMENTE lo justifique. Cada hora debe poder verse independiente. Timestamps obligatorios. Momentos de respiro cada 20 min.",
        "plataformas": "YouTube (cult following, eventos especiales)",
        "retencion_objetivo": "8-15%",
        "pattern_interrupts": "Cada 60-90 segundos + separadores de parte épicos",
        "palabras_minimo": 33600,
        "palabras_maximo": 38400,
        "caracteres_aprox": "224,000-256,000 caracteres",
        "errores_comunes": [
            "Hacer 4 horas sin justificación real",
            "No dividir en partes independientes",
            "Olvidar timestamps",
            "No dar descansos emocionales",
            "Información constante sin pausas"
        ],
        "mejor_para": "SOLO para: Icebergs legendarios (20+ niveles), documentales históricos definitivos, sagas épicas que lo justifiquen"
    }
}

ACTIVADORES = {
    "🔍 Curiosidad": {
        "id": "curiosidad",
        "nivel": "⚡⚡⚡ Alta",
        "efecto": "NECESITAN saber más",
        "base_cientifica": "Information Gap Theory (Loewenstein, 1994). Activa el núcleo caudado - misma zona que adicciones.",
        "como_activar": [
            "Promete información sin revelarla: 'Hay algo que nadie te ha contado...'",
            "Usa pronombres sin antecedente: 'ESTO cambió todo'",
            "Datos parciales: 'El 90% falla en esto...'",
            "Preguntas abiertas: '¿Sabías que...?'"
        ],
        "ejemplos": [
            "Esto es lo que nadie te cuenta sobre [tema]",
            "La razón oculta por la que [problema]",
            "Descubrí algo que cambió todo"
        ],
        "combina_bien_con": ["🤯 Asombro", "🔮 Misterio (cliffhanger)", "🔍 Curiosity Gap (título)"],
        "cuando_usar": "SIEMPRE es buena opción. Funciona para cualquier tipo de contenido.",
        "cuando_no_usar": "Si ya revelaste todo en el título/thumbnail, no hay curiosidad que generar."
    },
    "🤯 Asombro": {
        "id": "asombro",
        "nivel": "⚡⚡⚡⚡ MUY ALTA",
        "efecto": "+30% viralidad, LA MÁS COMPARTIDA",
        "base_cientifica": "Berger & Milkman (2012) analizaron 7,000 artículos del NYT. El asombro (awe) es la emoción que MÁS se comparte.",
        "como_activar": [
            "Datos contraintuitivos: 'El 99% no sabe que...'",
            "Escala impresionante: 'Goku puede destruir 12 universos'",
            "Transformaciones dramáticas: 'De 0 a 1M en 6 meses'",
            "Revelaciones inesperadas: 'Kishimoto admitió que...'"
        ],
        "ejemplos": [
            "Lo que descubrí te va a dejar en shock",
            "Esto es IMPOSIBLE pero pasó",
            "Nadie esperaba este resultado"
        ],
        "combina_bien_con": ["😤 Ira", "🔍 Curiosidad", "⚡ Controversia (hook)"],
        "cuando_usar": "Contenido viral, revelaciones, transformaciones, datos impactantes.",
        "cuando_no_usar": "Tutoriales técnicos serios. Si exageras sin sustancia, pierdes credibilidad."
    },
    "😤 Ira": {
        "id": "ira",
        "nivel": "⚡⚡⚡⚡ MUY ALTA",
        "efecto": "+34% viralidad, genera comentarios",
        "base_cientifica": "Berger & Milkman: La ira genera +34% más compartidos que contenido neutral. Se procesa profundamente.",
        "como_activar": [
            "Exponer injusticias: 'Esto es lo que X nos oculta'",
            "Presentar villanos: 'Los responsables de que...'",
            "Indignación moral: '¿Cómo pueden hacer esto?'",
            "Desafiar creencias: 'Te han mentido sobre...'"
        ],
        "ejemplos": [
            "La MENTIRA que todos creen sobre [tema]",
            "Por qué [autoridad] está ARRUINANDO [cosa]",
            "Esto es INACEPTABLE y nadie habla de ello"
        ],
        "combina_bien_con": ["🤯 Asombro", "⚡ Controversia (hook)", "💬 Comentarios (CTA)"],
        "cuando_usar": "Debates, exponer problemas, contenido polémico. GENERA MUCHOS COMENTARIOS.",
        "cuando_no_usar": "Contenido positivo, tutoriales, marcas que quieren imagen amable. No abuses o cansan."
    },
    "⏳ FOMO": {
        "id": "fomo",
        "nivel": "⚡⚡⚡ Alta",
        "efecto": "60% compras impulsivas",
        "base_cientifica": "Przybylski (2013): 69% de millennials experimentan FOMO. Causa 60% de compras impulsivas.",
        "como_activar": [
            "Mostrar lo que otros logran: 'Miles ya están haciendo esto'",
            "Tiempo limitado: 'Esta oportunidad no durará'",
            "Exclusividad: 'Solo unos pocos saben esto'",
            "Tendencias: 'Todo el mundo está hablando de...'"
        ],
        "ejemplos": [
            "Todos están haciendo esto menos TÚ",
            "La tendencia de 2024 que no puedes ignorar",
            "Si no empiezas ahora, será demasiado tarde"
        ],
        "combina_bien_con": ["💸 Aversión Pérdida", "⚡ Escasez (Cialdini)", "⏰ Urgencia (título)"],
        "cuando_usar": "Ventas, tendencias, oportunidades, lanzamientos, productos.",
        "cuando_no_usar": "Contenido educativo atemporal. Si no hay urgencia real, parece manipulador."
    },
    "💸 Aversión Pérdida": {
        "id": "aversion_perdida",
        "nivel": "⚡⚡⚡ Alta",
        "efecto": "Pérdidas duelen 2x más que ganancias",
        "base_cientifica": "Kahneman & Tversky (1979) Prospect Theory: Las pérdidas duelen el DOBLE que las ganancias equivalentes.",
        "como_activar": [
            "Enmarcar como evitar pérdida: 'Estás PERDIENDO dinero si...'",
            "Mostrar qué pierden: 'Cada día sin hacer esto te cuesta...'",
            "Costos ocultos: 'Lo que realmente te está costando...'",
            "Oportunidades perdidas: 'Mientras tú dudas, otros...'"
        ],
        "ejemplos": [
            "El error que te está costando [cantidad] al mes",
            "Deja de PERDER tiempo/dinero con [cosa]",
            "Lo que pierdes por no saber esto"
        ],
        "combina_bien_con": ["⏳ FOMO", "⚠️ Negativo (título)", "⚡ Escasez (Cialdini)"],
        "cuando_usar": "Ventas, errores comunes, contenido de mejora, ahorro de dinero.",
        "cuando_no_usar": "Contenido puramente positivo/inspiracional. Demasiado negativo puede deprimir."
    },
    "😰 Ansiedad": {
        "id": "ansiedad",
        "nivel": "⚡⚡⚡ Alta",
        "efecto": "+21% viralidad",
        "base_cientifica": "Berger & Milkman: La ansiedad aumenta +21% los compartidos. La tensión motiva buscar resolución.",
        "como_activar": [
            "Amenazas relevantes: 'Esto podría pasarte a ti'",
            "Loops abiertos: 'Pero hay un problema...'",
            "Stakes claros: 'Si no actúas ahora...'",
            "Incertidumbre: '¿Y si todo sale mal?'"
        ],
        "ejemplos": [
            "El peligro oculto de [cosa común]",
            "Por qué deberías preocuparte por [tema]",
            "Esto podría arruinar todo"
        ],
        "combina_bien_con": ["🔍 Curiosidad", "⚠️ Peligro (cliffhanger)", "😱 Terror (música)"],
        "cuando_usar": "Contenido de advertencia, seguridad, prevención. SIEMPRE dar resolución.",
        "cuando_no_usar": "Sin ofrecer solución. Ansiedad sin resolución = experiencia negativa."
    },
    "❤️ Empatía": {
        "id": "empatia",
        "nivel": "⚡⚡ Media",
        "efecto": "Conexión profunda con la audiencia",
        "base_cientifica": "Paul Zak: Las historias liberan oxitocina, hormona de conexión. Reduce contra-argumentación.",
        "como_activar": [
            "Personajes vulnerables: 'Yo también pasé por esto'",
            "Struggles universales: 'Todos hemos sentido...'",
            "Mostrar humanidad: 'Fallé muchas veces'",
            "Validar emociones: 'Sé que es frustrante...'"
        ],
        "ejemplos": [
            "Sé exactamente cómo te sientes",
            "Yo también estuve ahí",
            "Para todos los que luchan con [problema]"
        ],
        "combina_bien_con": ["📖 Historia Personal (hook)", "😊 Simpatía (Cialdini)", "💔 Emotivo (música)"],
        "cuando_usar": "Storytime, transformaciones personales, contenido de nicho específico.",
        "cuando_no_usar": "Contenido técnico/objetivo. Si no es auténtico, se nota forzado."
    },
    "🏆 Orgullo": {
        "id": "orgullo",
        "nivel": "⚡⚡⚡ Alta",
        "efecto": "Se sienten especiales e inteligentes",
        "base_cientifica": "El ego drive es un motivador muy fuerte. A la gente le gusta sentirse inteligente/especial.",
        "como_activar": [
            "Posicionar como inteligente: 'Solo los verdaderos fans saben...'",
            "Conocimiento exclusivo: 'El 99% no entiende esto'",
            "Validar su identidad: 'Si entiendes esto, eres de los nuestros'",
            "Logros: 'Ahora sabes más que la mayoría'"
        ],
        "ejemplos": [
            "Solo los verdaderos expertos entienden esto",
            "Si sabes esto, estás en el top 1%",
            "Esto te hará quedar como un genio"
        ],
        "combina_bien_con": ["🤝 Unidad (Cialdini)", "🔓 Secreto (hook)", "❤️ Likes/Saves (CTA)"],
        "cuando_usar": "Contenido de nicho, fans, educativo avanzado, comunidades.",
        "cuando_no_usar": "Si suena condescendiente. Debe empoderar, no insultar a otros."
    },
    "😢 Tristeza ⚠️": {
        "id": "tristeza",
        "nivel": "⚡ BAJA - CUIDADO",
        "efecto": "⚠️ REDUCE shares -16%",
        "base_cientifica": "Berger & Milkman: La tristeza tiene baja activación y REDUCE los compartidos -16%.",
        "como_activar": [
            "Historias de pérdida",
            "Momentos emotivos",
            "Despedidas",
            "Reflexiones melancólicas"
        ],
        "ejemplos": [
            "El momento más triste de [serie]",
            "Nunca superé esta escena",
            "Esto me hizo llorar"
        ],
        "combina_bien_con": ["❤️ Empatía", "💔 Emotivo (música)", "👸 Cenicienta (arco) para terminar positivo"],
        "cuando_usar": "Compilaciones emotivas, despedidas de personajes, momentos memorables.",
        "cuando_no_usar": "Como emoción principal. SIEMPRE combinar con resolución positiva o asombro."
    }
}

CIALDINI = {
    "🎁 Reciprocidad": {
        "id": "reciprocidad",
        "efecto": "Da valor gratis → Te devuelven",
        "base_cientifica": "Estudio de mentas en restaurantes: 1 menta = +3% propina, 2 mentas = +14%, personalizada = +23%",
        "como_aplicar": [
            "Da valor ANTES de pedir nada",
            "Ofrece información útil gratuita",
            "Comparte recursos, plantillas, guías",
            "Ayuda genuinamente primero"
        ],
        "ejemplos_en_video": [
            "'Te voy a dar el método completo GRATIS'",
            "'Aquí tienes la plantilla que uso yo'",
            "'Este truco me costó aprenderlo, te lo regalo'"
        ],
        "combina_bien_con": ["🎓 Autoridad", "📚 Tutorial (preset)", "❤️ Likes/Saves (CTA)"],
        "cuando_usar": "Tutoriales, contenido educativo, generar confianza antes de vender.",
        "cuando_no_usar": "Si pides algo antes de dar valor. Debe ser genuino."
    },
    "✅ Compromiso": {
        "id": "compromiso",
        "efecto": "Pequeño sí → Grande sí después",
        "base_cientifica": "Freedman & Fraser: Gente que aceptó poner un cartel pequeño = 4x más probable que acepte uno grande después.",
        "como_aplicar": [
            "Pide pequeños compromisos primero (like, comentario)",
            "Haz que se identifiquen: '¿Eres de los que...?'",
            "Preguntas de sí fácil: '¿Te ha pasado que...?'",
            "Micro-compromisos: 'Si estás de acuerdo, dale like'"
        ],
        "ejemplos_en_video": [
            "'Dale like si estás de acuerdo'",
            "'Comenta SI si te ha pasado'",
            "'Si llegaste hasta aquí, ya eres diferente'"
        ],
        "combina_bien_con": ["💬 Comentarios (CTA)", "🤝 Unidad", "❓ Pregunta (hook)"],
        "cuando_usar": "Construir comunidad, aumentar engagement, preparar para CTAs mayores.",
        "cuando_no_usar": "Si pides compromisos muy grandes de entrada."
    },
    "👥 Prueba Social": {
        "id": "prueba_social",
        "efecto": "Otros lo hacen → Yo también",
        "base_cientifica": "Milgram: 1 persona mirando arriba = 4% siguen. 15 personas = 40% siguen. Escala exponencialmente.",
        "como_aplicar": [
            "Muestra números: 'Ya somos 100K+'",
            "Testimonios: 'Mira lo que logró María'",
            "Tendencias: 'Todo el mundo está haciendo esto'",
            "Especificidad: '75% de MIS suscriptores ya...'"
        ],
        "ejemplos_en_video": [
            "'5 millones ya vieron este video'",
            "'El 90% de mi comunidad hace esto'",
            "'Únete a los miles que ya descubrieron...'"
        ],
        "combina_bien_con": ["⏳ FOMO", "👥 Prueba Social (hook)", "🔔 Suscripción (CTA)"],
        "cuando_usar": "CASI SIEMPRE. Especialmente si tienes números que mostrar.",
        "cuando_no_usar": "Si no tienes prueba real. Números falsos se detectan."
    },
    "🎓 Autoridad": {
        "id": "autoridad",
        "efecto": "Experto dice → Le creo",
        "base_cientifica": "Estudios muestran que credenciales aumentan +20% las citas y credibilidad.",
        "como_aplicar": [
            "Credenciales temprano: 'Como creador con 3 años...'",
            "Citar expertos: 'Según Kishimoto...'",
            "Datos y estudios: 'Un estudio de Harvard...'",
            "Experiencia: 'Después de probar 50 productos...'"
        ],
        "ejemplos_en_video": [
            "'Según los datos oficiales...'",
            "'Como alguien que lleva 3 años haciendo esto...'",
            "'El autor confirmó que...'"
        ],
        "combina_bien_con": ["🔍 Curiosidad", "📚 Tutorial (preset)", "🎓 Autoridad (Cialdini)"],
        "cuando_usar": "Contenido educativo, reviews, análisis, cualquier cosa que requiera credibilidad.",
        "cuando_no_usar": "Si no tienes autoridad real en el tema. Mejor reconocerlo."
    },
    "😊 Simpatía": {
        "id": "simpatia",
        "efecto": "Me cae bien → Le digo sí",
        "base_cientifica": "Nos gustan personas similares a nosotros, que nos hacen cumplidos, y que cooperan con nosotros.",
        "como_aplicar": [
            "Ser relatable: 'Yo también empecé así'",
            "Humor apropiado",
            "Mostrar vulnerabilidad: 'También cometí este error'",
            "Cumplidos genuinos a la audiencia"
        ],
        "ejemplos_en_video": [
            "'Sé que esto es frustrante, yo pasé lo mismo'",
            "'Ustedes son los mejores, siempre atentos'",
            "'No soy perfecto, también la cagué aquí'"
        ],
        "combina_bien_con": ["❤️ Empatía", "📖 Historia Personal (hook)", "😭 Storytime (preset)"],
        "cuando_usar": "Storytime, contenido personal, construir conexión con audiencia.",
        "cuando_no_usar": "Si suena forzado o falso. La autenticidad es clave."
    },
    "⚡ Escasez": {
        "id": "escasez",
        "efecto": "Poco disponible → Más valioso",
        "base_cientifica": "Worchel (1975): Galletas en frasco casi vacío = más deseables que en frasco lleno.",
        "como_aplicar": [
            "Tiempo limitado: 'Solo hasta mañana'",
            "Cantidad limitada: 'Solo quedan 5 plazas'",
            "Información exclusiva: 'Pocos saben esto'",
            "Doble escasez = 3x más efectivo"
        ],
        "ejemplos_en_video": [
            "'Esta información no la encuentras en otro lado'",
            "'Pocos creadores hablan de esto'",
            "'Antes de que lo borren/cambien...'"
        ],
        "combina_bien_con": ["⏳ FOMO", "💸 Aversión Pérdida", "⏰ Urgencia (título/hook)"],
        "cuando_usar": "Ventas, oportunidades, lanzamientos, contenido exclusivo.",
        "cuando_no_usar": "Si no hay escasez real. Escasez falsa destruye confianza."
    },
    "🤝 Unidad": {
        "id": "unidad",
        "efecto": "Somos del mismo grupo → Confianza total",
        "base_cientifica": "Cialdini (Pre-Suasion, 2016): La identidad compartida es más fuerte que la similitud.",
        "como_aplicar": [
            "'Nosotros' vs 'ellos': 'Los que sabemos de anime...'",
            "Identidad compartida: 'Como fans de Naruto...'",
            "Comunidad: 'Somos una familia aquí'",
            "Enemigo común: 'Contra los que dicen que...'"
        ],
        "ejemplos_en_video": [
            "'Los verdaderos fans de One Piece saben que...'",
            "'Nosotros entendemos lo que otros no'",
            "'Esta comunidad es diferente'"
        ],
        "combina_bien_con": ["🏆 Orgullo", "🤝 Empatía (hook)", "💬 Comentarios (CTA)"],
        "cuando_usar": "Contenido de nicho, comunidades, fans, crear pertenencia.",
        "cuando_no_usar": "Si excluyes de forma ofensiva. Debe ser inclusivo para el target."
    }
}

TITULOS = {
    "🔍 Curiosity Gap": {
        "id": "curiosidad_gap",
        "ejemplo": "Esto es lo que pasa cuando...",
        "base_cientifica": "Loewenstein (1994): La brecha de información crea tensión que NECESITA resolverse.",
        "templates": [
            "Esto es lo que pasa cuando [acción]",
            "La razón oculta por la que [fenómeno]",
            "Lo que nadie te cuenta sobre [tema]",
            "Descubrí por qué [resultado inesperado]"
        ],
        "cuando_usar": "VERSÁTIL. Funciona para casi todo: educativo, entretenimiento, revelaciones.",
        "cuando_no_usar": "Si el contenido no tiene una revelación real. Clickbait vacío = abandonos.",
        "combina_bien_con": ["🔍 Curiosidad (activador)", "🔓 Revelación (cliffhanger)"]
    },
    "📋 Número + Lista": {
        "id": "numero_lista",
        "ejemplo": "7 errores que arruinan tu...",
        "base_cientifica": "BuzzSumo: 10, 5, 15, 7 son los números con mejor rendimiento. Impares parecen más auténticos. +36% CTR.",
        "templates": [
            "[N] errores que arruinan tu [área]",
            "[N] cosas que no sabías sobre [tema]",
            "Top [N] [elementos] de [categoría]",
            "[N] razones por las que [fenómeno]"
        ],
        "cuando_usar": "Listicles, rankings, tutoriales estructurados, compilaciones.",
        "cuando_no_usar": "Historias narrativas, contenido emocional donde números suenan fríos.",
        "combina_bien_con": ["🔢 Número Específico (hook)", "📈 Ascenso (arco)"]
    },
    "⚠️ Negativo (+63% CTR)": {
        "id": "negativo",
        "ejemplo": "Deja de hacer X ahora mismo",
        "base_cientifica": "Robertson et al. (2023) Nature Human Behaviour: Superlativos NEGATIVOS = +63% CTR vs positivos (-29%).",
        "templates": [
            "Deja de hacer [acción] AHORA",
            "[N] errores que están arruinando tu [área]",
            "Por qué [cosa popular] es TERRIBLE",
            "Lo PEOR que puedes hacer con [tema]"
        ],
        "cuando_usar": "Errores comunes, advertencias, contenido polémico. MÁS CLICKS garantizados.",
        "cuando_no_usar": "Contenido puramente positivo, marcas que quieren imagen amable.",
        "combina_bien_con": ["⚡ Controversia (hook)", "😤 Ira (activador)", "💸 Aversión Pérdida"]
    },
    "📚 How-To": {
        "id": "how_to",
        "ejemplo": "Cómo lograr X en Y tiempo",
        "base_cientifica": "Los tutoriales tienen alta retención porque prometen valor concreto y medible.",
        "templates": [
            "Cómo [resultado] en [tiempo]",
            "Cómo [acción] paso a paso",
            "La guía definitiva para [objetivo]",
            "Cómo [logro] (incluso si [obstáculo])"
        ],
        "cuando_usar": "Tutoriales, educativo, contenido práctico, guías.",
        "cuando_no_usar": "Entretenimiento puro, contenido emocional, storytime.",
        "combina_bien_con": ["🔍 Curiosidad (hook)", "💢 PAS (estructura)", "❤️ Likes/Saves (CTA)"]
    },
    "🦋 Transformación": {
        "id": "transformacion",
        "ejemplo": "De 0 a 100K: el método exacto",
        "base_cientifica": "BuzzSumo 100M artículos: 'Will make you' = 8,961 interacciones promedio (TOP performer).",
        "templates": [
            "De [estado A] a [estado B] en [tiempo]",
            "Cómo pasé de [malo] a [bueno]",
            "El método que transformó mi [área]",
            "Esto cambiará tu [área] para siempre"
        ],
        "cuando_usar": "Casos de estudio, resultados, fitness, desarrollo personal, monetización.",
        "cuando_no_usar": "Si no tienes una transformación real que mostrar.",
        "combina_bien_con": ["🦋 Transformación (hook)", "👸 Cenicienta (arco)", "📊 Caso de Estudio (preset)"]
    },
    "🔄 Contrarian": {
        "id": "contrarian",
        "ejemplo": "Por qué X es terrible consejo",
        "base_cientifica": "Desafiar creencias establecidas activa el sesgo de negatividad y genera debate.",
        "templates": [
            "Por qué [consejo popular] es TERRIBLE",
            "[N] mentiras sobre [tema]",
            "La verdad incómoda sobre [tema]",
            "Todo lo que crees sobre [tema] está MAL"
        ],
        "cuando_usar": "Opiniones fuertes, desmitificación, generar debate, diferenciarte.",
        "cuando_no_usar": "Si no tienes argumentos sólidos. Contrarian vacío = hate.",
        "combina_bien_con": ["⚡ Controversia (hook)", "😤 Ira (activador)", "🔥 Drama (preset)"]
    },
    "❓ Pregunta": {
        "id": "pregunta",
        "ejemplo": "¿Estás cometiendo este error?",
        "base_cientifica": "El cerebro NO PUEDE ignorar preguntas directas. Activa procesamiento obligatorio.",
        "templates": [
            "¿Estás cometiendo este error con [tema]?",
            "¿Por qué [fenómeno extraño]?",
            "¿Qué pasaría si [escenario]?",
            "¿Sabías que [dato sorprendente]?"
        ],
        "cuando_usar": "Reflexión, problemas relatables, what if, curiosidades.",
        "cuando_no_usar": "Preguntas con respuesta obvia o poco interesante.",
        "combina_bien_con": ["❓ Pregunta (hook)", "🔍 Curiosidad (activador)"]
    },
    "⏰ Urgencia": {
        "id": "urgencia",
        "ejemplo": "Antes de que sea tarde...",
        "base_cientifica": "La urgencia combina FOMO + Aversión a la pérdida. Doble motivador.",
        "templates": [
            "Antes de que sea tarde...",
            "Por qué necesitas [acción] AHORA",
            "La ventana se está cerrando para [oportunidad]",
            "Última oportunidad: [tema]"
        ],
        "cuando_usar": "Tendencias, oportunidades temporales, lanzamientos, cambios.",
        "cuando_no_usar": "Contenido evergreen donde no hay urgencia real.",
        "combina_bien_con": ["⏰ Urgencia (hook)", "⏳ FOMO", "⚡ Escasez (Cialdini)"]
    }
}

CLIFFHANGERS = {
    "🔓 Revelación": {
        "id": "revelacion",
        "ejemplo": "Y entonces descubrí algo... pero antes...",
        "base_cientifica": "Crea un loop abierto que el cerebro NECESITA cerrar. Aumenta retención dramáticamente.",
        "como_usar": [
            "Anuncia que vas a revelar algo importante",
            "Luego di 'pero antes necesitas saber...'",
            "Construye contexto antes de revelar",
            "Usa en transiciones entre secciones"
        ],
        "ejemplos_concretos": [
            "'Y entonces descubrí algo que cambió todo... pero antes de contártelo...'",
            "'Hay una razón por la que esto funciona... te la digo en un momento'",
            "'El secreto está en... bueno, llegaremos a eso'"
        ],
        "cuando_usar": "Transiciones, antes de la parte más importante, mantener tensión.",
        "combina_bien_con": ["🔍 Curiosidad", "🔮 Misterio (instrumental)", "⭕ Story Circle (estructura)"]
    },
    "⚠️ Peligro": {
        "id": "peligro",
        "ejemplo": "Todo estaba perfecto. Hasta que...",
        "base_cientifica": "Activa respuesta de amenaza. El cerebro prioriza información sobre peligros.",
        "como_usar": [
            "Establece un estado positivo primero",
            "Introduce el problema con 'Hasta que...'",
            "Deja la resolución para después",
            "Crea tensión sobre consecuencias"
        ],
        "ejemplos_concretos": [
            "'Todo iba perfecto... hasta que cometí este error'",
            "'Parecía el plan perfecto. Pero había un problema'",
            "'Lo tenía todo controlado. O eso creía'"
        ],
        "cuando_usar": "Historias de fracaso, advertencias, momentos de tensión.",
        "combina_bien_con": ["😰 Ansiedad", "👻 Terror (instrumental)", "🪽 Ícaro (arco)"]
    },
    "🔀 Decisión": {
        "id": "decision",
        "ejemplo": "Tenía dos opciones. Y la que elegí...",
        "base_cientifica": "Las decisiones crean tensión narrativa. El espectador quiere saber qué eligió y por qué.",
        "como_usar": [
            "Presenta un dilema con opciones claras",
            "Explica los stakes de cada opción",
            "Retrasa revelar cuál elegiste",
            "Muestra las consecuencias después"
        ],
        "ejemplos_concretos": [
            "'Tenía dos caminos: arriesgar todo o jugar seguro...'",
            "'Podía callarme o decir la verdad. Elegí...'",
            "'La decisión que tomé cambió todo'"
        ],
        "cuando_usar": "Storytime, puntos de inflexión, momentos de cambio.",
        "combina_bien_con": ["📖 Historia Personal (hook)", "👸 Cenicienta (arco)", "😭 Storytime (preset)"]
    },
    "🔮 Misterio": {
        "id": "misterio",
        "ejemplo": "Hay algo que no te he contado...",
        "base_cientifica": "El misterio activa la misma curiosidad que los secretos. Información oculta = más valiosa.",
        "como_usar": [
            "Sugiere que hay más de lo que parece",
            "Introduce preguntas sin respuesta",
            "Crea capas de información",
            "Deja pistas sin resolver"
        ],
        "ejemplos_concretos": [
            "'Hay algo que todavía no te he contado...'",
            "'Pero esto no es todo. Hay más...'",
            "'Lo que nadie menciona es...'"
        ],
        "cuando_usar": "Contenido con múltiples revelaciones, icebergs, teorías.",
        "combina_bien_con": ["🔓 Secreto (hook)", "🔮 Misterio (instrumental)", "😱 Terror (preset)"]
    },
    "🎁 Promesa": {
        "id": "promesa",
        "ejemplo": "Y lo mejor está por venir...",
        "base_cientifica": "Anticipación positiva. Promete recompensa futura para mantener viendo.",
        "como_usar": [
            "Después de dar valor, promete más",
            "Anuncia la mejor parte como futura",
            "Crea expectativa de recompensa",
            "Usa para transicionar a CTAs"
        ],
        "ejemplos_concretos": [
            "'Y lo mejor está por venir...'",
            "'Pero espera, que viene lo bueno'",
            "'Esto no es nada comparado con lo siguiente'"
        ],
        "cuando_usar": "Transiciones, antes del climax, preparar para CTA.",
        "combina_bien_con": ["📈 Ascenso (arco)", "🎁 Reciprocidad (Cialdini)", "🔔 Suscripción (CTA)"]
    }
}

CTAS = {
    "💬 Comentarios": {
        "id": "comentarios",
        "ejemplo": "¿Qué opinas? Cuéntame abajo",
        "por_que_funciona": "Los comentarios aumentan engagement, señalizan al algoritmo, y crean comunidad.",
        "templates": [
            "¿Qué opinas? Cuéntame en comentarios",
            "¿De acuerdo o no? Debatamos abajo",
            "¿Cuál es tu favorito? Dímelo",
            "¿Te ha pasado? Comparte tu experiencia"
        ],
        "mejores_practicas": [
            "Haz preguntas ESPECÍFICAS, no genéricas",
            "Preguntas polémicas = más comentarios",
            "Responde a los primeros comentarios",
            "Pide opinión, no solo 'comenta'"
        ],
        "cuando_usar": "Contenido de opinión, debates, preguntas abiertas. MEJOR PARA ENGAGEMENT.",
        "combina_bien_con": ["😤 Ira (activador)", "⚡ Controversia (hook)", "✅ Compromiso (Cialdini)"]
    },
    "🔔 Suscripción": {
        "id": "suscripcion",
        "ejemplo": "Únete a los 100K+ que ya están",
        "por_que_funciona": "Convierte viewers en seguidores. Crecimiento a largo plazo.",
        "templates": [
            "Suscríbete para más contenido como este",
            "Únete a los [N]+ que ya están",
            "Activa la campanita para no perderte nada",
            "Si te gustó, ya sabes qué hacer"
        ],
        "mejores_practicas": [
            "Usa prueba social: menciona suscriptores",
            "Promete valor futuro específico",
            "Hazlo al final, después de dar valor",
            "No lo pidas más de 1-2 veces por video"
        ],
        "cuando_usar": "Videos de valor donde quieres crecimiento. Al final del contenido.",
        "combina_bien_con": ["👥 Prueba Social (Cialdini)", "🎁 Reciprocidad", "🎁 Promesa (cliffhanger)"]
    },
    "❤️ Likes/Saves": {
        "id": "likes_saves",
        "ejemplo": "Guarda esto para cuando lo necesites",
        "por_que_funciona": "Saves = señal MUY fuerte al algoritmo. Indica contenido de referencia.",
        "templates": [
            "Guarda esto para cuando lo necesites",
            "Dale like si aprendiste algo",
            "Guárdalo antes de que se te olvide",
            "Like si quieres más contenido así"
        ],
        "mejores_practicas": [
            "Saves funcionan mejor que likes para algoritmo",
            "Pídelo para contenido ÚTIL/educativo",
            "Menciona por qué lo necesitarán después",
            "Funciona mejor en tutoriales"
        ],
        "cuando_usar": "Tutoriales, guías, contenido de referencia, tips.",
        "combina_bien_con": ["🎁 Reciprocidad (Cialdini)", "📚 Tutorial (preset)", "📚 How-To (título)"]
    },
    "📤 Compartir": {
        "id": "shares",
        "ejemplo": "Comparte con alguien que lo necesite",
        "por_que_funciona": "Compartidos = máxima viralidad. Expande alcance exponencialmente.",
        "templates": [
            "Comparte con alguien que lo necesite",
            "Envíaselo a ese amigo que [situación]",
            "Si conoces a alguien que [problema], pásaselo",
            "Comparte para salvar a un amigo"
        ],
        "mejores_practicas": [
            "Sé ESPECÍFICO: '...a ese amigo que siempre dice X'",
            "Humor funciona: 'Comparte para salvar a alguien'",
            "Identifica situaciones relatables",
            "Más difícil de conseguir que likes"
        ],
        "cuando_usar": "Contenido viral, problemas comunes, humor, advertencias.",
        "combina_bien_con": ["🤯 Asombro (activador)", "🤝 Unidad (Cialdini)", "⚡ SHORT (preset)"]
    }
}

INSTRUMENTALES = {
    "🎭 Tensión/Drama": {
        "id": "tension_drama",
        "prompt": "Cinematic orchestral tension, building suspense, minor key, deep cello, pulsing rhythm, dark ambient, no vocals",
        "descripcion": "Música cinematográfica que construye tensión y suspense",
        "mejor_para": ["Revelaciones", "Momentos dramáticos", "Polémicas", "Cliffhangers"],
        "cuando_usar": "Contenido de controversia, debates, momentos de tensión, revelaciones importantes.",
        "combina_bien_con": ["⚡ Controversia (hook)", "😤 Ira (activador)", "🔥 Drama (preset)"],
        "ejemplo_uso": "Video: 'La verdad sobre [tema polémico]'"
    },
    "🏔️ Épico/Inspiracional": {
        "id": "epico",
        "prompt": "Epic orchestral inspiring, rising crescendo, triumphant horns, powerful drums, cinematic, motivational, no vocals",
        "descripcion": "Música épica con crescendos y trompetas triunfales",
        "mejor_para": ["Transformaciones", "Victorias", "Momentos de superación", "Inspiracional"],
        "cuando_usar": "Casos de éxito, transformaciones, contenido motivacional, momentos de triunfo.",
        "combina_bien_con": ["🦋 Transformación (hook)", "📈 Ascenso (arco)", "💵 Monetización (preset)"],
        "ejemplo_uso": "Video: 'Cómo pasé de 0 a 100K'"
    },
    "🔮 Misterio": {
        "id": "misterio",
        "prompt": "Mysterious ambient electronic, subtle tension, curious melody, synth pads, investigative mood, no vocals",
        "descripcion": "Ambiente misterioso y electrónico con tensión sutil",
        "mejor_para": ["Teorías", "Curiosidades", "Investigaciones", "Secretos"],
        "cuando_usar": "Teorías, explicaciones de lore, contenido investigativo, secretos.",
        "combina_bien_con": ["🔓 Secreto (hook)", "🔮 Misterio (cliffhanger)", "📖 Explicación (preset)"],
        "ejemplo_uso": "Video: 'Los secretos ocultos de [tema]'"
    },
    "⚡ Energía/Acción": {
        "id": "energia",
        "prompt": "High energy electronic, driving beat, synth bass, upbeat tempo 130bpm, no vocals",
        "descripcion": "Música electrónica de alta energía y ritmo rápido",
        "mejor_para": ["Shorts", "Reviews", "Rankings", "Contenido rápido"],
        "cuando_usar": "Shorts, contenido energético, unboxings, rankings, top lists.",
        "combina_bien_con": ["⚡ SHORT (preset)", "🛒 Review (preset)", "🏆 Ranking (preset)"],
        "ejemplo_uso": "Video: 'Top 10 productos de AliExpress'"
    },
    "💔 Emotivo": {
        "id": "emotivo",
        "prompt": "Emotional piano ballad, gentle strings, melancholic but hopeful, soft dynamics, no vocals",
        "descripcion": "Balada de piano emotiva con cuerdas suaves",
        "mejor_para": ["Storytime", "Momentos tristes", "Reflexiones", "Despedidas"],
        "cuando_usar": "Historias personales, momentos emotivos, contenido sentimental.",
        "combina_bien_con": ["📖 Historia Personal (hook)", "❤️ Empatía (activador)", "😭 Storytime (preset)"],
        "ejemplo_uso": "Video: 'Lo que aprendí cuando perdí todo'"
    },
    "😄 Comedia": {
        "id": "comedia",
        "prompt": "Quirky upbeat, playful melody, pizzicato strings, comedic underscore, no vocals",
        "descripcion": "Música juguetona con pizzicato y melodía divertida",
        "mejor_para": ["Humor", "Fails", "Contenido ligero", "Parodias"],
        "cuando_usar": "Contenido humorístico, fails, skits, parodias.",
        "combina_bien_con": ["Tono humorístico", "⚠️ ESTAFA (preset)", "Reviews divertidos"],
        "ejemplo_uso": "Video: 'Los peores productos de AliExpress'"
    },
    "👻 Terror": {
        "id": "terror",
        "prompt": "Dark horror ambient, dissonant strings, creepy atmosphere, low drones, no vocals",
        "descripcion": "Ambiente de terror con cuerdas disonantes y drones graves",
        "mejor_para": ["Terror", "Icebergs", "Misterios oscuros", "Creepypastas"],
        "cuando_usar": "Contenido de terror, icebergs, historias de miedo, misterios oscuros.",
        "combina_bien_con": ["😱 Terror (preset)", "😰 Ansiedad (activador)", "📉 Tragedia (arco)"],
        "ejemplo_uso": "Video: 'El iceberg de [tema perturbador]'"
    },
    "🌙 Lo-Fi/Relajado": {
        "id": "lofi",
        "prompt": "Lofi hip hop, chill beats, jazzy chords, vinyl crackle, study music, no vocals, 85bpm",
        "descripcion": "Lo-fi hip hop relajado con beats chill",
        "mejor_para": ["Tutoriales", "Explicaciones", "Contenido largo", "Fondos"],
        "cuando_usar": "Tutoriales, explicaciones técnicas, contenido educativo tranquilo.",
        "combina_bien_con": ["📚 Tutorial (preset)", "🔍 Curiosidad (hook)", "📖 Explicación (preset)"],
        "ejemplo_uso": "Video: 'Guía completa de [tema técnico]'"
    },
    "🤖 Tech/Futurista": {
        "id": "tech",
        "prompt": "Futuristic electronic, sci-fi synths, digital textures, tech vibes, no vocals",
        "descripcion": "Música electrónica futurista con sintetizadores sci-fi",
        "mejor_para": ["Tecnología", "IA", "Ciencia ficción", "Gadgets"],
        "cuando_usar": "Tutoriales de tecnología, IA, herramientas digitales, contenido tech.",
        "combina_bien_con": ["🤖 IA/Tech (preset)", "Reviews de gadgets", "Tutoriales de software"],
        "ejemplo_uso": "Video: 'Cómo usar [herramienta de IA]'"
    },
    "🎌 Anime Épico": {
        "id": "anime",
        "prompt": "Epic anime soundtrack, orchestral with electronic, Japanese instruments, battle theme, no vocals",
        "descripcion": "Soundtrack épico de anime con elementos orquestales y electrónicos",
        "mejor_para": ["Anime", "Manga", "What If", "Batallas"],
        "cuando_usar": "Todo el contenido de anime: teorías, what if, batallas, análisis.",
        "combina_bien_con": ["🎌 ANIME (presets)", "⚔️ Batallas", "📖 Lore"],
        "ejemplo_uso": "Video: 'Qué pasaría si Naruto tuviera el Rinnegan'"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# SISTEMA DE ÁNGULOS ÚNICOS - Anti-saturación
# ═══════════════════════════════════════════════════════════════════════════════

ANGULOS_UNICOS = {
    "🔥 Contrarian": {
        "id": "contrarian",
        "desc": "Desafía la opinión popular sobre el tema",
        "plantilla": "Por qué [TEMA] está SOBREVALORADO/INFRAVALORADO",
        "ejemplo": "Por qué Itachi está SOBREVALORADO y nadie lo admite",
        "activador_principal": "😤 Ira",
        "efectividad_saturacion": "Alta - diferencia inmediatamente"
    },
    "🤔 Error Común": {
        "id": "error_comun",
        "desc": "Señala un error que todos cometen al analizar el tema",
        "plantilla": "El error que TODOS cometen al [analizar/hablar de] [TEMA]",
        "ejemplo": "El error que todos cometen al comparar Uzumaki con Senju",
        "activador_principal": "🔍 Curiosidad",
        "efectividad_saturacion": "Alta - reenmarca el debate"
    },
    "🔍 Detalle Oculto": {
        "id": "detalle_oculto",
        "desc": "Revela algo que pasó desapercibido",
        "plantilla": "El detalle que [AUTOR/TODOS] escondió sobre [TEMA]",
        "ejemplo": "El detalle que Kishimoto escondió sobre los Uzumaki",
        "activador_principal": "🤯 Asombro",
        "efectividad_saturacion": "Media-Alta - requiere investigación real"
    },
    "📊 Análisis de Datos": {
        "id": "analisis_datos",
        "desc": "Enfoque cuantitativo/objetivo del tema",
        "plantilla": "Analizamos TODOS los [elementos] de [TEMA] - Los resultados son...",
        "ejemplo": "Analizamos TODOS los jutsus Uzumaki - Los resultados son impactantes",
        "activador_principal": "🔍 Curiosidad",
        "efectividad_saturacion": "Alta - diferente formato"
    },
    "⚔️ Versus Inesperado": {
        "id": "versus_inesperado",
        "desc": "Comparación que nadie ha hecho",
        "plantilla": "[TEMA] vs [ELEMENTO INESPERADO] - ¿Quién gana REALMENTE?",
        "ejemplo": "Hashirama vs el Sistema Ninja - ¿Quién destruyó más vidas?",
        "activador_principal": "🔍 Curiosidad",
        "efectividad_saturacion": "Muy Alta - ángulo completamente nuevo"
    },
    "🕳️ Formato Iceberg": {
        "id": "iceberg",
        "desc": "Estructura de niveles de profundidad",
        "plantilla": "El iceberg de [TEMA] que nadie ha explorado",
        "ejemplo": "El iceberg de los Uzumaki - Del nivel 1 al nivel 10",
        "activador_principal": "🔍 Curiosidad",
        "efectividad_saturacion": "Alta - formato diferenciador"
    },
    "😱 What If Extremo": {
        "id": "what_if",
        "desc": "Escenario hipotético que cambia todo",
        "plantilla": "¿Qué pasaría si [TEMA] [CAMBIO DRÁSTICO]?",
        "ejemplo": "¿Qué pasaría si Naruto NO fuera Uzumaki?",
        "activador_principal": "🔍 Curiosidad",
        "efectividad_saturacion": "Media - depende de originalidad del what if"
    },
    "🎭 Perspectiva Nueva": {
        "id": "perspectiva",
        "desc": "El tema desde otro punto de vista",
        "plantilla": "[TEMA] desde la perspectiva de [PERSONAJE/GRUPO INESPERADO]",
        "ejemplo": "Los Uzumaki desde la perspectiva de los VILLANOS",
        "activador_principal": "🔍 Curiosidad",
        "efectividad_saturacion": "Muy Alta - contenido único"
    },
    "⏰ Timeline/Historia Real": {
        "id": "timeline",
        "desc": "Cronología o historia que el contenido original omitió",
        "plantilla": "La historia REAL de [TEMA] que [MEDIO] omitió",
        "ejemplo": "La historia REAL de los Uzumaki que el anime omitió",
        "activador_principal": "🔍 Curiosidad",
        "efectividad_saturacion": "Alta - contenido de valor añadido"
    },
    "💀 Lado Oscuro": {
        "id": "lado_oscuro",
        "desc": "Aspectos negativos o controversiales del tema",
        "plantilla": "El lado OSCURO de [TEMA] que nadie menciona",
        "ejemplo": "El lado oscuro del clan Uzumaki que nadie menciona",
        "activador_principal": "😤 Ira",
        "efectividad_saturacion": "Alta - genera debate"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# NEUROQUÍMICA NARRATIVA - Secuencia de neurotransmisores
# ═══════════════════════════════════════════════════════════════════════════════

CURVAS_NEUROQUIMICAS = {
    "🎢 Montaña Rusa (Estándar)": {
        "id": "montana_rusa",
        "desc": "Alternancia equilibrada - funciona para casi todo",
        "secuencia": [
            {"fase": "0-15%", "neurotransmisor": "DOPAMINA", "instruccion": "Hook potente + anticipación. Promete algo sin revelarlo."},
            {"fase": "15-40%", "neurotransmisor": "CORTISOL", "instruccion": "Tensión + stakes. Introduce el problema/conflicto."},
            {"fase": "40-70%", "neurotransmisor": "OXITOCINA", "instruccion": "Conexión emocional. Historia personal, empatía, identificación."},
            {"fase": "70-90%", "neurotransmisor": "CORTISOL", "instruccion": "Tensión máxima. Clímax del conflicto."},
            {"fase": "90-100%", "neurotransmisor": "ENDORFINAS", "instruccion": "Resolución satisfactoria. Payoff, revelación, recompensa."}
        ],
        "mejor_para": "Videos medios (8-20 min), what if, análisis"
    },
    "⚡ Impacto Frontal (Shorts)": {
        "id": "impacto_frontal",
        "desc": "Controversia/impacto inmediato - ideal para shorts",
        "secuencia": [
            {"fase": "0-10%", "neurotransmisor": "CORTISOL+DOPAMINA", "instruccion": "Take polémico INMEDIATO. Declaración que genera reacción."},
            {"fase": "10-60%", "neurotransmisor": "DOPAMINA", "instruccion": "Argumentos que respaldan. Cada punto es una mini-revelación."},
            {"fase": "60-85%", "neurotransmisor": "OXITOCINA", "instruccion": "Matiz/equilibrio. Muestra que no es blanco y negro."},
            {"fase": "85-100%", "neurotransmisor": "ENDORFINAS", "instruccion": "Conclusión memorable + CTA directo."}
        ],
        "mejor_para": "Shorts, contenido polémico, opiniones"
    },
    "🔥 Adrenalina Pura (Terror/Iceberg)": {
        "id": "adrenalina",
        "desc": "Cortisol dominante - para contenido oscuro/misterioso",
        "secuencia": [
            {"fase": "0-10%", "neurotransmisor": "DOPAMINA", "instruccion": "Hook misterioso. Sugiere algo perturbador."},
            {"fase": "10-30%", "neurotransmisor": "CORTISOL", "instruccion": "Establecer la amenaza/misterio."},
            {"fase": "30-50%", "neurotransmisor": "CORTISOL+", "instruccion": "Escalada de tensión. Cada nivel más oscuro."},
            {"fase": "50-75%", "neurotransmisor": "CORTISOL++", "instruccion": "Tensión máxima sostenida. Revelaciones perturbadoras."},
            {"fase": "75-90%", "neurotransmisor": "CORTISOL", "instruccion": "Clímax del horror/misterio."},
            {"fase": "90-100%", "neurotransmisor": "DOPAMINA", "instruccion": "Cierre abierto o resolución parcial. Deja preguntas."}
        ],
        "mejor_para": "Icebergs, terror, misterios, teorías oscuras"
    },
    "🌅 Slow Burn (Documental)": {
        "id": "slow_burn",
        "desc": "Construcción gradual - para contenido largo y profundo",
        "secuencia": [
            {"fase": "0-5%", "neurotransmisor": "DOPAMINA", "instruccion": "Hook sutil pero intrigante."},
            {"fase": "5-25%", "neurotransmisor": "DOPAMINA", "instruccion": "Construcción de contexto. Cada dato aumenta interés."},
            {"fase": "25-50%", "neurotransmisor": "OXITOCINA", "instruccion": "Conexión con personajes/temas. Humanizar."},
            {"fase": "50-75%", "neurotransmisor": "CORTISOL", "instruccion": "Complicación gradual. Introduce conflicto."},
            {"fase": "75-90%", "neurotransmisor": "CORTISOL+OXITOCINA", "instruccion": "Clímax emocional."},
            {"fase": "90-100%", "neurotransmisor": "ENDORFINAS", "instruccion": "Resolución catártica + reflexión."}
        ],
        "mejor_para": "Documentales, videos largos (30+ min), biografías"
    },
    "💪 Épico Heroico (What If/Batallas)": {
        "id": "epico",
        "desc": "Arco de héroe condensado - para contenido épico",
        "secuencia": [
            {"fase": "0-10%", "neurotransmisor": "DOPAMINA", "instruccion": "Presentar el desafío épico."},
            {"fase": "10-30%", "neurotransmisor": "OXITOCINA", "instruccion": "Establecer al protagonista. Generar empatía."},
            {"fase": "30-50%", "neurotransmisor": "CORTISOL", "instruccion": "Primeros obstáculos. Las cosas se complican."},
            {"fase": "50-70%", "neurotransmisor": "CORTISOL++", "instruccion": "Todo parece perdido. Momento más oscuro."},
            {"fase": "70-90%", "neurotransmisor": "DOPAMINA+ENDORFINAS", "instruccion": "El giro. La victoria épica."},
            {"fase": "90-100%", "neurotransmisor": "ENDORFINAS", "instruccion": "Celebración del triunfo + reflexión."}
        ],
        "mejor_para": "What if épicos, batallas, transformaciones"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# VARIABLE REWARDS - Sistema de recompensas variables (Nir Eyal)
# ═══════════════════════════════════════════════════════════════════════════════

VARIABLE_REWARDS = {
    "🏆 TRIBE (Social)": {
        "id": "tribe",
        "desc": "Recompensa de pertenencia al grupo",
        "ejemplos": [
            "Los verdaderos fans de [X] saben que...",
            "Si entiendes esto, eres de los pocos...",
            "Esto es algo que solo nuestra comunidad aprecia...",
            "Los que llegaron hasta aquí son los que realmente entienden..."
        ],
        "cuando_usar": "Cada 20-30% del video para reforzar identidad de grupo"
    },
    "🔍 HUNT (Información)": {
        "id": "hunt",
        "desc": "Recompensa de descubrimiento de información",
        "ejemplos": [
            "Aquí viene el dato que nadie menciona...",
            "El detalle que cambia TODO...",
            "Esto es lo que estabas esperando...",
            "La información que [autoridad] no quiere que sepas..."
        ],
        "cuando_usar": "Principal driver - cada 15-20% del video"
    },
    "🎯 SELF (Maestría)": {
        "id": "self",
        "desc": "Recompensa de crecimiento personal/conocimiento",
        "ejemplos": [
            "Ahora puedes explicar esto mejor que el 99%...",
            "Con esto ya tienes las herramientas para...",
            "Acabas de aprender algo que te tomó a [experto] años descubrir...",
            "Ya sabes más sobre esto que la mayoría de creadores..."
        ],
        "cuando_usar": "Al final de secciones importantes y en el cierre"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# AUTHENTICITY MARKERS - Señales de autenticidad
# ═══════════════════════════════════════════════════════════════════════════════

AUTHENTICITY_MARKERS = {
    "💭 Opinión Personal": {
        "id": "opinion",
        "ejemplos": [
            "Personalmente creo que...",
            "En mi opinión...",
            "Después de investigar esto, pienso que...",
            "Mi take es que..."
        ]
    },
    "🤷 Admisión de Limitación": {
        "id": "limitacion",
        "ejemplos": [
            "Esto es debatible, pero...",
            "Puedo estar equivocado, sin embargo...",
            "No soy experto en todo, pero...",
            "Hay quienes no estarán de acuerdo..."
        ]
    },
    "📖 Anécdota Personal": {
        "id": "anecdota",
        "ejemplos": [
            "Cuando vi esto por primera vez...",
            "Recuerdo que pensé...",
            "Esto me hizo cambiar de opinión sobre...",
            "La primera vez que investigué esto..."
        ]
    },
    "❓ Pregunta Genuina": {
        "id": "pregunta",
        "ejemplos": [
            "¿Alguien más se preguntó esto?",
            "¿Ustedes qué piensan?",
            "¿Soy el único que notó...?",
            "Déjame en los comentarios si..."
        ]
    },
    "⚖️ Matiz/Equilibrio": {
        "id": "matiz",
        "ejemplos": [
            "Aunque también hay que reconocer que...",
            "Para ser justos...",
            "El otro lado del argumento es...",
            "No todo es blanco y negro aquí..."
        ]
    }
}
# ═══════════════════════════════════════════════════════════════════════════════
# 🎯 INVESTIGACIÓN DE 8 EXPERTOS YOUTUBE - DATOS PARA STUDIA v21
# ═══════════════════════════════════════════════════════════════════════════════
# Fuentes: @wono_strategy, @wannercashcow, @Richard_YTS, @1of10media, 
#          @nexlevio, @natecurtiss_yt, @ImVictorGuardia, @zzzRubi_
# ═══════════════════════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════════════════════
# 📊 EXPERTOS YOUTUBE - PERFILES Y CREDENCIALES
# ═══════════════════════════════════════════════════════════════════════════════

EXPERTOS_YOUTUBE = {
    "wono_strategy": {
        "nombre": "Wono",
        "experiencia": "13+ años en YouTube",
        "especialidad": "Micro-economía de atención, teoría de algoritmo",
        "credenciales": "Ex-trader, framework teórico del algoritmo",
        "insight_clave": "La retención NO causa vistas - REMARKABILITY las causa",
        "twitter": "@wono_strategy"
    },
    "wannercashcow": {
        "nombre": "Wanner",
        "experiencia": "19+ años (desde los 6 años)",
        "especialidad": "YouTube Automation, canales faceless",
        "credenciales": "€6-7M+ generados, $100K+/mes en AdSense",
        "insight_clave": "High RPM = videos largos + optimización TV + nicho correcto",
        "twitter": "@wannercashcow"
    },
    "Richard_YTS": {
        "nombre": "Richard",
        "experiencia": "Trabajó con MrBeast",
        "especialidad": "Títulos virales, thumbnails, metodología outlier",
        "credenciales": "Co-fundador de 1of10, consultor top creators",
        "insight_clave": "70% del éxito = idea + packaging (título + miniatura)",
        "twitter": "@Richard_YTS"
    },
    "1of10media": {
        "nombre": "1of10 (Riad + Richard)",
        "experiencia": "Billones de vistas analizadas",
        "especialidad": "Herramientas de optimización YouTube",
        "credenciales": "$1.4M+ en ingresos con 4,000 seguidores",
        "insight_clave": "Outliers son la inspiración - buscar 2x-10x sobre promedio",
        "twitter": "@1of10media"
    },
    "nexlevio": {
        "nombre": "Noah Morris",
        "experiencia": "Múltiples canales faceless exitosos",
        "especialidad": "Escalamiento, nichos rentables, equipos",
        "credenciales": "$200K+/mes en AdSense, $5M+/año",
        "insight_clave": "Encontrar contenido de baja calidad con muchas vistas → 10X la calidad",
        "twitter": "@nexlevio"
    },
    "natecurtiss_yt": {
        "nombre": "Nate Curtis",
        "experiencia": "30M+ vistas para clientes",
        "especialidad": "Hooks, primeros 10 segundos, scripting",
        "credenciales": "Consultor de YouTube, creador de contenido",
        "insight_clave": "Máximo 3 oraciones para el hook, llegar al punto en <10 segundos",
        "twitter": "@natecurtiss_yt"
    },
    "ImVictorGuardia": {
        "nombre": "Víctor Guardia",
        "experiencia": "10M+ seguidores combinados",
        "especialidad": "Contenido faceless, psicología de atención",
        "credenciales": "Billones de vistas en canales faceless",
        "insight_clave": "Entender cómo funciona la atención humana es el fundamento",
        "twitter": "@ImVictorGuardia"
    },
    "zzzRubi_": {
        "nombre": "Rubi",
        "experiencia": "Creador de contenido",
        "especialidad": "Estrategia YouTube, crecimiento",
        "credenciales": "Comunidad activa de creadores",
        "insight_clave": "Consistencia estratégica sobre frecuencia ciega",
        "twitter": "@zzzRubi_"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# 🧠 FILOSOFÍA DEL ÉXITO EN YOUTUBE (Consenso de 8 expertos)
# ═══════════════════════════════════════════════════════════════════════════════

FILOSOFIA_EXITO_YOUTUBE = {
    "distribucion_exito": {
        "concepto_idea": 70,  # %
        "packaging_titulo_miniatura": 15,  # %
        "hook_primeros_10_seg": 10,  # %
        "retencion_edicion": 5,  # %
        "descripcion": "El 70-85% del éxito depende de la IDEA y el PACKAGING, no de técnicas de edición"
    },
    "mito_retencion_desmentido": {
        "falso": "Mayor retención = Más vistas",
        "verdad": "REMARKABILITY (ser extraordinario) = Más vistas",
        "explicacion": "La retención alta es CORRELACIÓN, no CAUSACIÓN. Un documental perfecto sobre tema aburrido fracasará.",
        "fuente": "@wono_strategy"
    },
    "paradoja_viral": {
        "fenomeno": "Videos más exitosos tienen CTR y retención MÁS BAJOS",
        "razon": "Cuanto más viral, YouTube recomienda a audiencias más frías donde menos personas hacen clic",
        "implicacion": "No optimizar obsesivamente métricas - optimizar REMARKABILITY"
    },
    "suma_cero": {
        "estadistica": "Solo 0.77% de videos obtienen 100K+ vistas",
        "ley_potencias": True,
        "implicacion": "Para ganar, OTROS deben perder. No hay lugar para contenido 'promedio'."
    },
    "regla_de_oro": {
        "principio": "El secreto es encontrar contenido de BAJA CALIDAD que mucha gente ya ve → 10X la calidad",
        "fuente": "@nexlevio (Noah Morris)"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# 🎯 METODOLOGÍA OUTLIER - El Framework Más Importante
# ═══════════════════════════════════════════════════════════════════════════════

METODOLOGIA_OUTLIER = {
    "definicion": "Videos que superan masivamente el promedio del canal (2x, 10x, 20x)",
    "importancia": "Los outliers demuestran éxito independiente del nicho",
    "regla_fundamental": "NO copies - entiende POR QUÉ funcionaron",
    
    "como_encontrar_outliers": {
        "paso_1": "Crear cuenta burner de YouTube viendo videos de competidores",
        "paso_2": "Usar extensión 1of10 para identificar conceptos outlier en homepage",
        "paso_3": "Filtrar últimos 6 meses, buscar 2x outlier o mayor",
        "paso_4": "Establecer conteo mínimo de vistas según nicho",
        "paso_5": "Crear video basado en conceptos validados"
    },
    
    "vectores_virales": {
        "definicion": "Factores específicos que llevaron a la viralidad",
        "proceso": [
            "Buscar 2-5 videos outlier recientes con conceptos similares",
            "Identificar los 'vectores virales' - qué factores causaron éxito",
            "Detectar conceptos alcanzando saturación (muchos títulos similares = desgaste)",
            "Plug and play diferentes conceptos con vectores probados"
        ]
    },
    
    "casos_exito_documentados": [
        {"creador": "Brandon Voloch", "inspiracion": "Video llantas sin aire (18M, 6x)", "resultado": "Bicicleta sin aire → 2.6M vistas, 185.7x outlier"},
        {"creador": "Emma Hubbard", "inspiracion": "Un formato outlier", "resultado": "3.1M vistas en 3 videos duplicando formato"},
        {"creador": "Mike Shake", "inspiracion": "Framework repetible", "resultado": "14.3M vistas en UN video"}
    ],
    
    "cross_nicho": {
        "consejo": "La inspiración entre nichos es valiosa",
        "ejemplo": "Video de Navy SEALs puede inspirar video de aprendizaje de idiomas",
        "principio": "Buscar paralelismos entre nichos para nuevos ángulos"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# 📝 FÓRMULAS DE TÍTULOS VIRALES (30+ fórmulas probadas)
# ═══════════════════════════════════════════════════════════════════════════════

FORMULAS_TITULOS_VIRALES = {
    # 17 formatos principales de @Richard_YTS
    "principales": [
        {
            "nombre": "Desafío Extremo + Resultado",
            "formula": "[Desafío Extremo], Esto es lo que pasó",
            "ejemplo": "No comí por 7 días: Esto es lo que pasó",
            "efectividad": "Muy Alta",
            "mejor_para": ["Experimentos", "Retos", "Transformaciones"]
        },
        {
            "nombre": "Probé Todo",
            "formula": "Probé [Sujeto] de cada [Alcance]",
            "ejemplo": "Probé comida de cada estado de América",
            "efectividad": "Muy Alta",
            "mejor_para": ["Reviews", "Comparativas", "Viajes"]
        },
        {
            "nombre": "Superlativo Mundial",
            "formula": "El [Adjetivo] más [Extremo] del mundo",
            "ejemplo": "EL ASIENTO DE PRIMERA CLASE MÁS CARO DEL MUNDO",
            "efectividad": "Muy Alta",
            "mejor_para": ["Lujo", "Récords", "Curiosidades"]
        },
        {
            "nombre": "Autoridad + Resultado",
            "formula": "[Figura de autoridad] sobre cómo [Resultado poderoso]",
            "ejemplo": "Neurocirujano revela cómo eliminar ansiedad",
            "efectividad": "Alta",
            "mejor_para": ["Educativo", "Salud", "Finanzas"]
        },
        {
            "nombre": "Récord Temporal",
            "formula": "[Acción] Lo más [Sujeto] en [Período de tiempo]",
            "ejemplo": "Comí la mayor cantidad de pizza en 24 horas",
            "efectividad": "Alta",
            "mejor_para": ["Retos", "Comida", "Experimentos"]
        },
        {
            "nombre": "Supervivencia",
            "formula": "Sobreviví [Tiempo] en [Ubicación/Escenario]",
            "ejemplo": "Sobreviví 50 horas en Alcatraz",
            "efectividad": "Muy Alta",
            "mejor_para": ["Aventura", "Retos extremos", "Documentales"]
        },
        {
            "nombre": "Versus Extremos",
            "formula": "[Extremo] vs [Opuesto extremo]",
            "ejemplo": "RUEDA BARATA VS RUEDA CARA",
            "efectividad": "Muy Alta",
            "mejor_para": ["Comparativas", "Reviews", "Productos"]
        },
        {
            "nombre": "Investigación",
            "formula": "Investigué [Situación extrema]",
            "ejemplo": "Investigué el lado oscuro de Dubai",
            "efectividad": "Alta",
            "mejor_para": ["Documentales", "Misterios", "Exposés"]
        },
        {
            "nombre": "Valor Específico",
            "formula": "Por qué [Sujeto] vale $[valor]",
            "ejemplo": "Por qué este reloj vale $2,000,000",
            "efectividad": "Alta",
            "mejor_para": ["Lujo", "Coleccionables", "Tech"]
        },
        {
            "nombre": "La Regla De",
            "formula": "La regla de [algo] que [Resuelve problema]",
            "ejemplo": "La regla de 2 minutos que cambió mi productividad",
            "efectividad": "Alta",
            "mejor_para": ["Productividad", "Self-help", "Tutoriales"]
        },
        {
            "nombre": "Qué Pasó Con",
            "formula": "Qué pasó con [Sujeto]",
            "ejemplo": "Qué pasó con el niño más inteligente del mundo",
            "efectividad": "Alta",
            "mejor_para": ["Documentales", "Celebridades", "Misterios"]
        },
        {
            "nombre": "Actividad Con Giro",
            "formula": "[Actividad] Pero, [Giro interesante]",
            "ejemplo": "Jugando Minecraft pero la gravedad se invierte",
            "efectividad": "Alta",
            "mejor_para": ["Gaming", "Retos", "Comedia"]
        },
        {
            "nombre": "Cuestionamiento Valor",
            "formula": "¿[Algo] REALMENTE vale la pena?",
            "ejemplo": "¿El iPhone 15 REALMENTE vale la pena?",
            "efectividad": "Alta",
            "mejor_para": ["Reviews", "Tech", "Productos"]
        },
        {
            "nombre": "Probar No Es Suerte",
            "formula": "[Algo desafiante] para probar que no es suerte",
            "ejemplo": "Gané $1M en trading para probar que no es suerte",
            "efectividad": "Alta",
            "mejor_para": ["Finanzas", "Habilidades", "Retos"]
        },
        {
            "nombre": "Todo Lo Que Necesitas",
            "formula": "[Algo] Todo lo que necesitas saber",
            "ejemplo": "ChatGPT: Todo lo que necesitas saber",
            "efectividad": "Media-Alta",
            "mejor_para": ["Tutoriales", "Guías", "Educativo"]
        },
        {
            "nombre": "Precio Barato vs Caro",
            "formula": "$[Barato] vs $[Caro]",
            "ejemplo": "$1 vs $1,000,000 Casa",
            "efectividad": "Muy Alta",
            "mejor_para": ["Comparativas", "Lujo", "Lifestyle"]
        },
        {
            "nombre": "Transformación Personal",
            "formula": "Cómo pasé de [Indeseable] a [Deseable]",
            "ejemplo": "Cómo pasé de 0 a 1M de suscriptores",
            "efectividad": "Alta",
            "mejor_para": ["Inspiracional", "Tutoriales", "Fitness"]
        }
    ],
    
    # 13 formatos adicionales de alto rendimiento
    "adicionales": [
        {"formula": "Sobreviví [TIEMPO] con [PERSONA/SITUACIÓN]", "uso": "Colaboraciones, retos"},
        {"formula": "Probé [NÚMERO] años de [SUJETO]", "uso": "Ahorra tiempo a las personas"},
        {"formula": "Probé cada [SUJETO]", "uso": "Exhaustivo pero entretenido"},
        {"formula": "La [SUJETO] Tier List", "uso": "Invita opiniones y debate"},
        {"formula": "[SUJETO] que no creerás que existen", "uso": "Despierta curiosidad"},
        {"formula": "Nunca [ACCIÓN] Haz esto en su lugar", "uso": "Audaz y urgente"},
        {"formula": "[PRECIO BAJO] VS [PRECIO ALTO] [SUJETO]", "uso": "Comparativas clásicas"},
        {"formula": "No compres [SUJETO] hasta [CONDICIÓN]", "uso": "Formato advertencia"},
        {"formula": "Construí el [más grande/pequeño] del mundo [SUJETO]", "uso": "Récords creativos"},
        {"formula": "[NÚMERO] cosas que desearía saber [SUJETO]", "uso": "Personal y útil"},
        {"formula": "Si estás [CONDICIÓN], mira este video", "uso": "Enfoque dirigido"},
        {"formula": "Si [ACCIONAS] esto, yo lo pago", "uso": "Desafío con recompensa"},
        {"formula": "Pregunté a 100 [SUJETO] [PREGUNTA]", "uso": "Rango de opiniones"}
    ],
    
    # Fórmula IMPACT de @1of10media
    "formula_impact": {
        "I": {"nombre": "Immediate Hook", "desc": "Gancho inmediato en primeras palabras"},
        "M": {"nombre": "Measurable Outcome", "desc": "Resultado medible y específico"},
        "P": {"nombre": "Personal/Proof Element", "desc": "Elemento personal o prueba"},
        "A": {"nombre": "Audience Clarification", "desc": "Clarificar para quién es"},
        "C": {"nombre": "Curiosity/Controversy", "desc": "Elemento de curiosidad o controversia"},
        "T": {"nombre": "Timeframe", "desc": "Marco temporal definido"}
    },
    
    # Palabras de alto impacto para iniciar
    "palabras_inicio_poder": {
        "Stop": {"efecto": "Aversión a la pérdida", "ejemplo": "Stop haciendo esto con tu dinero"},
        "Why": {"efecto": "Brecha de curiosidad", "ejemplo": "Why nadie habla de esto"},
        "How": {"efecto": "Promesa de solución", "ejemplo": "How ganar $10K/mes"},
        "The": {"efecto": "Autoridad", "ejemplo": "The secreto de los millonarios"},
        "Secret": {"efecto": "Exclusividad", "ejemplo": "Secret que YouTube no quiere que sepas"},
        "Proven": {"efecto": "Credibilidad", "ejemplo": "Proven método para crecer"}
    },
    
    # Reglas técnicas - ACTUALIZADO CON ESTUDIO 62B VIEWS (323K videos analizados)
    "reglas_tecnicas": {
        "keywords_temprano": "Incluir keywords al INICIO del título - YouTube da más peso",
        "longitud_palabras": {
            "optimo": 5,  # 65K median views
            "maximo": 6,  # Después cae drásticamente
            "datos_62b": {5: 65000, 6: 60000, 10: 43000, 15: 37000},
            "regla": "Cada palabra extra = fricción cognitiva = menos clicks"
        },
        "longitud_caracteres": {
            "optimo": 30,  # +60% views vs 70 chars
            "aceptable": 50,
            "maximo": 60,  # YouTube corta después de esto
            "datos_62b": {30: 70000, 50: 55000, 70: 40000, 87: 18000}
        },
        "numeros_en_titulo": {
            "usar": False,  # -11% views promedio
            "excepciones": ["Precios extremos ($1 vs $1M)", "Años específicos (2024)"],
            "datos_62b": {"sin_numeros": 48081, "con_numeros": 43301, "con_año": 38141}
        },
        "sentimiento_optimo": {
            "ranking": ["negativo", "neutral", "positivo"],
            "datos_62b": {"negativo": 52529, "neutral": 46147, "positivo": 43154},
            "insight": "Negativo = +22% views vs positivo"
        },
        "palabras_urgencia": ["Ahora", "Rápido", "Hoy", "Último", "Antes de que"],
        "no_repetir": "NO repetir texto de miniatura en título",
        "diferenciacion": "Título = keywords/SEO; Miniatura = palabras intrigantes/teaser"
    },
    
    # Umbral del clickbait (@wono_strategy)
    "umbral_clickbait": {
        "advertencia": "Existe un nivel umbral donde 'captar atención' pasa a clickbait",
        "consecuencia": "Video deja de recomendarse si audiencia se siente manipulada",
        "solucion": "El contenido DEBE entregar lo que título/miniatura prometen"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# 📊 ESTUDIO 62B VIEWS - DATOS COMPLETOS (Richard_YTS / 1of10.com)
# Fuente: 323,000 videos, 52,000 canales, 62+ Billion views analizadas
# Inversión: $10,000 | 300+ data points por video
# ═══════════════════════════════════════════════════════════════════════════════

ESTUDIO_62B_TITULOS = {
    "palabras": {
        "optimo": 5,
        "maximo_recomendado": 6,
        "datos_median_views": {
            5: 65000,
            6: 60000,
            7: 52000,
            10: 43000,
            15: 37000
        },
        "regla": "Cada palabra extra = fricción cognitiva = menos clicks",
        "por_tipo": {
            "entertainment": "Títulos CORTOS críticos (clicks por impulso)",
            "educational": "Más tolerancia (intent-driven viewing)"
        }
    },
    "caracteres": {
        "optimo": 30,  # +60% views vs 70 chars
        "aceptable": 50,
        "maximo": 60,  # YouTube corta después
        "datos_median_views": {
            30: 70000,
            50: 55000,
            60: 45000,
            70: 40000,
            87: 18000
        }
    },
    "numeros": {
        "usar": False,
        "penalizacion": "-11% views promedio",
        "datos": {
            "sin_numeros": 48081,
            "con_numeros": 44596,
            "con_dolares": 43301,
            "con_año": 38141
        },
        "excepciones_validas": [
            "$1 vs $1,000,000 (extremos dramáticos)",
            "Años cuando es relevante (2024, 2025)"
        ],
        "insight": "Números señalan listas/tutoriales = menos emoción = menos clicks"
    },
    "sentimiento": {
        "ranking": ["negativo", "neutral", "positivo"],
        "datos_median_views": {
            "negativo": 52529,
            "neutral": 46147,
            "positivo": 43154
        },
        "boost_negativo": "+22% vs positivo",
        "por_tipo": {
            "educational": {"negativo": 42943, "positivo": 35210},
            "entertainment": {"negativo": 56947, "positivo": 49709}
        },
        "por_nicho": {
            "gaming": "negativo (+30%)",
            "art": "negativo",
            "movies_tv": "POSITIVO (excepción)",
            "makeup": "negativo (aunque usan positivo)"
        }
    },
    "emociones_ranking": {
        # Ordenado por median views (mayor a menor)
        "joy_funny": {
            "views": 61381,
            "posicion": 1,
            "uso": "Hook divertido, situación absurda, reacción cómica",
            "ejemplo": "buying CRINGE Fortnite merch for my friends!"
        },
        "controversy": {
            "views": 55469,
            "posicion": 2,
            "uso": "Debate, opinión polarizante, dato polémico (X2 ACIDEZ)",
            "ejemplo": "*NEW* Accelerator Wingman is a HUGE PROBLEM"
        },
        "anger": {
            "views": 53586,
            "posicion": 3,
            "uso": "Indignación, injusticia, frustración compartida",
            "ejemplo": "$15,000 in Repairs... And It STILL Has the SAME Problem!"
        },
        "fear": {
            "views": 45531,
            "posicion": 4,
            "uso": "Consecuencias, advertencia, amenaza"
        },
        "nostalgia": {
            "views": 44222,
            "posicion": 5,
            "uso": "Recuerdos, 'antes vs ahora', era dorada"
        },
        "curiosity": {
            "views": 41597,
            "posicion": 6,
            "uso": "Misterio, dato oculto, pregunta sin respuesta"
        },
        "relatable": {
            "views": 41257,
            "posicion": 7,
            "uso": "Situación identificable, 'esto me pasa'"
        },
        "sad": {
            "views": 39237,
            "posicion": 8,
            "uso": "Tragedia, pérdida, momento emotivo"
        },
        "desire": {
            "views": 30867,
            "posicion": 9,
            "uso": "EVITAR - aspiracional sin gancho emocional"
        }
    },
    "readability": {
        "optimo": 100,  # Flesch score 100+
        "datos_median_views": {
            31: 44206,  # Difícil de leer
            56: 39000,
            100: 54620,  # Muy fácil
            106: 54620
        },
        "boost": "+20% views con readability alto",
        "regla": "Palabras cortas + frases simples = más clicks",
        "ejemplos": {
            "malo": "Continuing coverage: Wichita flight collides with military helicopter (16K, score 1)",
            "bueno": "$100 vs $10,000 Plane ASMR (554K, score 117)"
        }
    },
    "insight_clave": "El trabajo del título es crear DESEQUILIBRIO EMOCIONAL que el click resuelve"
}

ESTUDIO_62B_THUMBNAILS = {
    "caras": {
        "distribucion": {
            "sin_cara": 24,
            "1_cara": 38,
            "2_caras": 18,
            "3_caras": 9,
            "4_mas": 11
        },
        "median_views": {
            0: 45769,
            1: 42353,  # ❌ PEOR rendimiento
            2: 50218,  # ✅ +19% vs 1 cara
            3: 51203,  # ✅ +21% vs 1 cara
            4: 51389   # ✅ +21% vs 1 cara
        },
        "regla": "0 caras o 2-3+ caras. EVITAR 1 sola cara.",
        "insight": "Múltiples caras = challenges, collabs, reacciones, alta producción",
        "por_tamaño_canal": {
            "menos_20k": {"cara_boost": "0%"},
            "20k_100k": {"cara_boost": "+4%"},
            "100k_200k": {"cara_boost": "+3%"},
            "200k_mas": {"cara_boost": "+4%"}
        },
        "nota": "Caras solo ayudan significativamente a canales 200K+",
        "por_nicho": {
            "usar_cara": {
                "finance": "+36%",
                "lifestyle_vlog": "+38%",
                "makeup_beauty": "+19%"
            },
            "no_usar_cara": {
                "gaming": "-5%",
                "movies_tv": "-14%",
                "business": "-21%",
                "health_fitness": "-12%",
                "art": "-16%",
                "music": "-11%",
                "tech": "-8%"
            }
        },
        "por_intent": {
            "educational": {"con_cara": 38675, "sin_cara": 36284, "mejor": "cara"},
            "entertainment": {"con_cara": 54651, "sin_cara": 56646, "mejor": "sin_cara"}
        }
    },
    "texto": {
        "con_vs_sin": {
            "sin_texto": 55951,
            "con_texto": 44747,
            "diferencia": "-19% con texto"
        },
        "distribucion": {
            "sin_texto": 15.8,
            "con_texto": 84.2
        },
        "caracteres_optimos": {
            0: 56000,
            4: 61000,  # ✅ PEAK - 4 caracteres
            9: 58000,
            15: 52000,
            21: 47000,
            28: 44000,
            37: 42000,
            51: 39000,
            87: 33000
        },
        "regla_caracteres": "Si usas texto: <10 caracteres. Óptimo: 4 chars.",
        "ratio_area": {
            "0%": 58000,
            "1-6%": 57000,  # ✅ Óptimo si hay texto
            "7-15%": 47000,
            "15%+": 34000
        },
        "regla_ratio": "Texto debe ocupar <7% del área del thumbnail",
        "combinacion_optima": {
            "mejor": "<10 chars + <7% área = 62,215 views",
            "segunda": "<10 chars + 7-15% área = 56,349 views",
            "tercera": "Sin texto = 55,473 views"
        },
        "por_intent": {
            "educational": {"con_texto": 37215, "sin_texto": 40892},
            "entertainment": {"con_texto": 52481, "sin_texto": 60640}
        },
        "insight": "84% ponen texto pero reciben -19% views. Sin texto = mejor."
    },
    "colores": {
        "ranking_completo": [
            {"color": "cyan", "views": 62853, "vs_avg": "+36%"},
            {"color": "green", "views": 62099, "vs_avg": "+34%"},
            {"color": "orange", "views": 54662, "vs_avg": "+18%"},
            {"color": "pink", "views": 52175, "vs_avg": "+13%"},
            {"color": "purple", "views": 50015, "vs_avg": "+8%"},
            {"color": "brown", "views": 48185, "vs_avg": "+4%"},
            {"color": "blue", "views": 48249, "vs_avg": "+4%"},
            {"color": "white", "views": 47100, "vs_avg": "+2%"},
            {"color": "black", "views": 45123, "vs_avg": "-3%"},
            {"color": "yellow", "views": 44104, "vs_avg": "-5%"},
            {"color": "red", "views": 43852, "vs_avg": "-5%"}
        ],
        "top_3": ["cyan", "green", "orange"],
        "evitar": ["red", "yellow", "black"],
        "insight": "Cyan/Green destacan en feed neutro + preservan contraste tras compresión YouTube"
    },
    "brillo": {
        "optimo": [100, 110],  # Escala 0-255
        "datos_median_views": {
            43: 42500,   # Muy oscuro
            58: 44000,
            67: 44500,
            74: 44500,
            80: 44500,
            86: 46000,
            92: 47000,
            99: 49500,
            109: 53000,  # ✅ PEAK
            126: 48500   # Demasiado brillante
        },
        "regla": "Brillo 100-110 = óptimo. Evitar <80 (oscuro) o >120 (quemado)",
        "insight": "Oscuro = menos contraste = menos clicks"
    }
}

ESTUDIO_62B_NICHOS = {
    # Organizados por median views (mayor a menor)
    "gaming": {
        "median_views": 62000,
        "vs_promedio": "+31%",
        "outlier_score": 1.55,  # Bajo - muy saturado
        "duracion_optima_min": 18,
        "titulo_sentimiento": "negativo",
        "thumbnail": {
            "cara": False,
            "texto": "poco, colorido",
            "estilo": "colorido, sin caras"
        },
        "insight": "Máximas views pero bajo potencial viral (saturación extrema)"
    },
    "broad_entertainment": {
        "median_views": 57500,
        "vs_promedio": "+24%",
        "porcentaje_videos": 6.3,
        "outlier_score": 1.7,
        "duracion_optima_min": 15,
        "subcategorias": {
            "challenges": {
                "porcentaje": 16,
                "median_views": 88200,
                "vs_promedio": "+90%"  # ✅ MEJOR subcategoría
            },
            "spectacles": {
                "porcentaje": 67,
                "median_views": 53700,
                "vs_promedio": "+16%"
            }
        }
    },
    "movies_tv": {
        "median_views": 55000,
        "outlier_score": 2.2,  # Alto potencial viral
        "titulo_sentimiento": "positivo",  # ⚠️ EXCEPCIÓN
        "thumbnail": {"cara": False, "penalizacion_cara": "-14%"},
        "insight": "Balance perfecto: buenas views + alto potencial outlier"
    },
    "food": {
        "median_views": 52000,
        "vs_promedio": "+13%",
        "duracion_optima_min": 18,
        "titulo_sentimiento": "positivo",
        "thumbnail": {"cara": False}
    },
    "music": {
        "median_views": 48000,
        "outlier_score": 2.4,  # Muy alto potencial viral
        "insight": "Alto potencial de breakout por tendencias externas"
    },
    "other": {
        "median_views": 48000,
        "outlier_score": 2.0,
        "subcategorias_top": ["animals", "politics", "history"],
        "insight": "Categoría comodín con buen potencial"
    },
    "engineering_diy": {
        "median_views": 46000,
        "outlier_score": 1.8
    },
    "sports": {
        "median_views": 42000,
        "outlier_score": 1.95,
        "duracion_optima_min": 11.2,  # -24% más corto que mediana
        "thumbnail": {"cara": True, "texto": True}
    },
    "lifestyle_vlog": {
        "median_views": 38000,
        "outlier_score": 1.55,
        "thumbnail": {"cara": True, "boost_cara": "+38%"}
    },
    "health_fitness": {
        "median_views": 36000,
        "outlier_score": 2.3,  # Alto
        "duracion_optima_min": 22,
        "thumbnail": {"cara": False, "penalizacion_cara": "-12%"}
    },
    "tech": {
        "median_views": 36000,
        "outlier_score": 1.85,
        "thumbnail": {"cara": False, "penalizacion_cara": "-8%"}
    },
    "art": {
        "median_views": 36000,
        "outlier_score": 1.95,
        "titulo_sentimiento": "negativo",
        "thumbnail": {"cara": False, "penalizacion_cara": "-16%"}
    },
    "makeup_beauty": {
        "median_views": 34000,
        "outlier_score": 1.75,
        "duracion_optima_min": 8,
        "titulo_sentimiento": "negativo",  # Aunque usan positivo
        "thumbnail": {"cara": True, "boost_cara": "+19%", "estilo": "brillante, poco texto"}
    },
    "miscellaneous_education": {
        "median_views": 33000,
        "outlier_score": 1.7
    },
    "business": {
        "median_views": 32000,
        "vs_promedio": "-32%",
        "outlier_score": 2.15,
        "duracion_optima_min": 27,
        "thumbnail": {"cara": False, "penalizacion_cara": "-21%", "texto": "+27% más que avg"}
    },
    "finance": {
        "median_views": 28000,
        "vs_promedio": "-40%",
        "outlier_score": 1.6,
        "duracion_optima_min": 2,  # Ultra corto
        "thumbnail": {"cara": True, "boost_cara": "+36%"}
    }
}

ESTUDIO_62B_DURACION = {
    "general": {
        "optimo": "18-24 minutos",
        "peak_absoluto": {"duracion": "165-175 min (3h)", "views": 80000},
        "danger_zone": "30-60 min (ni corto ni largo)",
        "nota": "52% videos son <12 min, pero largos rinden mejor"
    },
    "por_intent": {
        "entertainment": {
            "median_views": 53447,
            "duracion_peak": "20-22 min",
            "vs_educational": "+44%"
        },
        "educational": {
            "median_views": 37507,
            "duracion_peak": "20-22 min"
        }
    },
    "por_nicho": {
        "gaming": 18,
        "broad_entertainment": 15,
        "food": 18,
        "health_fitness": 22,
        "makeup_beauty": 8,
        "business": 27,
        "finance": 2
    },
    "insight": "Videos 1h+ también funcionan bien (recommendation algorithm boost)"
}

# ═══════════════════════════════════════════════════════════════════════════════
# 🎨 PRINCIPIOS DE MINIATURAS PROFESIONALES
# ═══════════════════════════════════════════════════════════════════════════════

PRINCIPIOS_MINIATURAS_PRO = {
    "principios_fundamentales": {
        "glance_test": "Los espectadores deciden en fracciones de segundo",
        "claridad_sobre_caos": "Menos trabajo para entender = más probabilidad de clic",
        "emocion_magnetica": "Shock, alegría, miedo, confusión obtienen más clics",
        "contraste_clave": {
            "colores_62b": {
                "top_3": ["CYAN (+36%)", "GREEN (+34%)", "ORANGE (+18%)"],
                "buenos": ["Pink (+13%)", "Purple (+8%)", "Blue (+4%)"],
                "evitar": ["RED (-5%)", "YELLOW (-5%)", "BLACK (-3%)"],
                "datos": {
                    "cyan": 62853, "green": 62099, "orange": 54662,
                    "pink": 52175, "purple": 50015, "blue": 48249,
                    "black": 45123, "yellow": 44104, "red": 43852
                }
            },
            "brillo_optimo": {
                "rango": "100-110 en escala 0-255",
                "datos": {43: 42500, 86: 46000, 99: 49500, 109: 53000, 126: 48500},
                "insight": "Brillo 109 = +25% views vs oscuro (43)"
            }
        },
        "texto_thumbnail_62b": {
            "optimo": "0 caracteres (sin texto) o <10 caracteres",
            "con_vs_sin": {"sin_texto": 55951, "con_texto": 44747},
            "penalizacion": "-19% views CON texto vs SIN texto",
            "si_usas_texto": {
                "max_caracteres": 10,
                "caracteres_peak": 4,  # Máximo rendimiento
                "ratio_area": "<7% del thumbnail",
                "datos": {0: 56000, 4: 61000, 9: 58000, 15: 52000, 87: 33000}
            }
        },
        "caras_62b": {
            "optimo": [0, 2, 3, 4],  # Ninguna o múltiples
            "evitar": [1],  # UNA sola cara = PEOR rendimiento
            "datos": {0: 45769, 1: 42353, 2: 50218, 3: 51203, 4: 51389},
            "insight": "2-3 caras = +19% views vs 1 cara",
            "por_nicho": {
                "usa_cara": ["finance +36%", "lifestyle +38%", "makeup +19%"],
                "no_usa_cara": ["gaming -5%", "movies_tv -14%", "business -21%", "health -12%"]
            }
        }
    },
    
    "6_tipos_alto_ctr": {
        "colores_audaces": {
            "descripcion": "Estilo MrBeast - miniaturas que destacan en el feed",
            "cuando_usar": "Contenido de entretenimiento, retos, experimentos",
            "colores_62b": ["CYAN (#00FFFF)", "Verde brillante (#00FF00)", "Naranja (#FF6B35)"],
            "colores_evitar": ["Rojo saturado", "Amarillo puro", "Negro dominante"],
            "insight": "CYAN = +36% views vs promedio, RED = -5%"
        },
        "antes_despues": {
            "descripcion": "Mini historia en un frame",
            "cuando_usar": "Transformaciones, tutoriales, comparativas",
            "boost_ctr": "+35% vs miniaturas estáticas"
        },
        "miniaturas_producto": {
            "descripcion": "Específicas y construyen confianza",
            "cuando_usar": "Reviews, unboxings, tech",
            "elemento_clave": "Producto claramente visible y protagonista"
        },
        "miedo_terror": {
            "descripcion": "Activa detección de amenazas evolutiva",
            "cuando_usar": "Terror, icebergs, misterios, true crime",
            "psicologia": "Cerebro prioriza procesar amenazas potenciales"
        },
        "reaccion": {
            "descripcion": "Las emociones son contagiosas",
            "cuando_usar": "Reacciones, drama, noticias impactantes",
            "expresion_ideal": "Sorpresa genuina, ojos abiertos, boca abierta"
        },
        "nostalgia": {
            "descripcion": "Conexión emocional profunda",
            "cuando_usar": "Retro, gaming clásico, música antigua",
            "elementos": "Estética de época, colores desaturados"
        }
    },
    
    "insights_david_altizer": {
        "credenciales": "Diseñador de $100K/año en thumbnails",
        "principios_core": [
            "Alto contraste y emoción son esenciales",
            "Mostrar reacciones faciales genuinas",
            "Usar fuentes claras y grandes",
            "Crear puntos focales claros",
            "Cada frame debe expresar el mood del video"
        ],
        "one_image_test": "Si mostrara esta miniatura sin título, ¿haría que alguien deje de scrollear?",
        "zoom_out_rule": "Siempre hacer zoom out al 10-15% antes de finalizar - así aparecen en YouTube",
        "precios": {
            "miniatura_principal": "$500-600",
            "variante_ab_test": "$250 (mitad de precio)"
        }
    },
    
    "inspiracion_fuera_youtube": {
        "posters_peliculas": "Para layout y drama",
        "fotografia": "Para luz, composición, emoción",
        "anuncios_impresos": "Para visuales audaces y copy simple"
    },
    
    "filosofia_noah_morris": {
        "consejo": "Diseña TUS propias miniaturas inicialmente antes de externalizar",
        "razon": "La mayoría de diseñadores, incluso talentosos, no entienden realmente el CTR",
        "proceso": "Experimenta hasta descubrir qué responde tu audiencia, luego enseña ese estilo",
        "error_comun": "Usar TEXTO para dar feedback sobre VISUALES - usar ejemplos visuales en su lugar"
    },
    
    "especificaciones_tecnicas": {
        "resolucion": "1280 x 720 píxeles (mínimo ancho 640px)",
        "aspect_ratio": "16:9",
        "tamano_archivo": "Bajo 2MB",
        "zona_segura_texto": "Área central de 1235 x 338 píxeles"
    },
    
    "advertencia_ab_testing": {
        "fuente": "@wono_strategy",
        "problema": "La función de A/B test de YouTube está 'completamente rota'",
        "realidad": "Lo que 'debería' funcionar no siempre funciona",
        "consejo": "La percepción del espectador es impredecible - testear en producción real"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# ⚡ TÉCNICAS DE RETENCIÓN AVANZADAS
# ═══════════════════════════════════════════════════════════════════════════════

TECNICAS_RETENCION_AVANZADAS = {
    "primeros_10_segundos": {
        "importancia": "Territorio sagrado - decide si se quedan o se van",
        "estructura_nate_curtis": {
            "formula": "Hook → Problema → Solución",
            "reglas": [
                "Máximo 3 oraciones para el hook",
                "Llegar al punto en menos de 10 segundos",
                "Comenzar con talking head, luego colocar footage encima en 2 segundos"
            ],
            "advertencia": "Cuando espectadores no pasan la intro, son espectadores perdidos PARA SIEMPRE"
        },
        "loop_confianza": {
            "principio": "Si miniatura muestra algo impactante, primeros 5-10 segundos deben CONFIRMARLO",
            "efecto": "Construye confianza inmediata y mantiene viendo",
            "regla": "El video debe coincidir con la miniatura, no al revés"
        }
    },
    
    "proceso_retencion_nexlevio": {
        "metodo": "Enviar canales competidores a guionistas con instrucciones",
        "pasos": [
            "Leer los comentarios",
            "Revisar las gráficas de retención de audiencia",
            "¿Qué dicen las personas?",
            "¿Dónde abandonan?",
            "¿Qué los mantiene viendo?"
        ],
        "objetivo": "Crear contenido que cautiva de principio a fin basado en datos reales"
    },
    
    "tecnicas_pacing_edicion": {
        "pacing_dinamico": "Coincidir con la energía del contenido",
        "cortar_espacio_muerto": True,
        "efectos_visuales": "Usar estratégicamente - NO gratuitamente",
        "edicion_ritmica": "Alinear cortes con beats auditivos para sostener atención",
        "estructura_predecible": "Repetición con micro-variación mantiene espectadores en flow",
        "regla_frame": "Cada frame debe expresar el mood del sonido/video"
    },
    
    "hook_meta_evolution": {
        "origen": "Emergió ~2016 a gran escala",
        "definicion": "Creadores provocando el contenido del video al inicio",
        "estado_actual": "Ahora es técnica estándar",
        "fuente": "@wono_strategy"
    },
    
    "scripting_con_ia": {
        "metodo_wono": {
            "descripcion": "70% prompt engineering + 30% edición manual",
            "proceso": [
                "Crear ~20 prompts diferentes para el hook",
                "Mezclar y añadir toque personal",
                "Romper el 'GPT taint' - patrón reconocible de IA",
                "Construir ESQUELETO de historia primero, luego párrafo por párrafo"
            ],
            "resultado": "Video de 1M vistas en 3 semanas"
        }
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# 🎭 FRAMEWORK CATCH vs RETAIN (@wono_strategy)
# ═══════════════════════════════════════════════════════════════════════════════

FRAMEWORK_CATCH_RETAIN = {
    "catch_attention": {
        "funcion": "Hace que hagan CLICK",
        "elementos": ["Título", "Thumbnail", "Hook inicial"],
        "naturaleza": "TARGET MÓVIL - cambia constantemente con tendencias",
        "reto": "Lo que funciona hoy puede no funcionar mañana"
    },
    "retain_attention": {
        "funcion": "Hace que se QUEDEN",
        "elementos": ["Contenido", "Storytelling", "Pacing", "Edición"],
        "naturaleza": "TARGET ESTÁTICO - principios se aprenden y aplican",
        "ventaja": "Una vez dominado, es transferible entre proyectos"
    },
    "convert_attention": {
        "funcion": "Transforma vistas en valor",
        "elementos": ["Suscripciones", "Ventas", "Comunidad", "Engagement"],
        "objetivo": "Que quieran MÁS de ti, no solo del video"
    },
    "good_vs_bad_attention": {
        "bad_attention": {
            "descripcion": "Colador - vienen pero NO vuelven",
            "caracteristicas": ["Contenido no original", "Views perecederas", "Sin conexión"],
            "ejemplo_extremo": "Shorts = forma más pura de bad attention"
        },
        "good_attention": {
            "descripcion": "Provees valor - quieren MÁS",
            "caracteristicas": ["Único", "Atado a identidad", "Construye RELACIÓN"],
            "objetivo": "Que no puedan obtener esto en otro lugar"
        }
    },
    "matematicas_atencion": {
        "cine": {"watch_time_promedio": "90-100 min", "creadores_por_sesion": 1},
        "youtube_longform": {"watch_time_promedio": "4:15 min", "creadores_por_sesion": 21},
        "tiktok_shorts": {"watch_time_promedio": "~10 seg", "creadores_por_sesion": 540},
        "pregunta_clave": "¿Puedes construir relación cuando compites con 540 creadores por hora?"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# 💰 NICHOS Y RPM - DATOS REALES DE MONETIZACIÓN
# ═══════════════════════════════════════════════════════════════════════════════

NICHOS_RPM_COMPARATIVA = {
    "tier_1_premium": {
        "descripcion": "RPM $15-50+",
        "nichos": [
            {"nombre": "Finanzas Personales", "cpm": "$51.50", "rpm_estimado": "$14+", "500k_vistas": "$7,000+"},
            {"nombre": "Real Estate", "rpm_maximo": "$75 (US)", "dificultad": "Alta"},
            {"nombre": "Seguros", "rpm_estimado": "$20-40", "audiencia": "US principalmente"},
            {"nombre": "Inversiones/Trading", "rpm": "$15-30", "afiliados_extra": "Alto potencial"}
        ]
    },
    "tier_2_alto": {
        "descripcion": "RPM $8-15",
        "nichos": [
            {"nombre": "Tech/Gadgets", "rpm": "$10-12.50", "ejemplo": "Doug DeMuro $1M/año en ads"},
            {"nombre": "Digital Marketing", "cpm": "$1.60-5+", "potencial": "$3K+/mes"},
            {"nombre": "Educación/Tutoriales", "rpm": "$8-20", "dependiendo_tema": True},
            {"nombre": "Salud/Fitness", "rpm": "$10-15", "afiliados": "Muy buenos"}
        ]
    },
    "tier_3_medio": {
        "descripcion": "RPM $3-8",
        "nichos": [
            {"nombre": "Comida/Cocina", "rpm": "$4-8", "visual_driven": True},
            {"nombre": "DIY/Manualidades", "rpm": "$5-10", "afiliados_amazon": "Buenos"},
            {"nombre": "Mascotas", "mercado_us": "90.5M familias", "rpm": "$3-7"}
        ]
    },
    "tier_4_bajo": {
        "descripcion": "RPM $1-4",
        "nichos": [
            {"nombre": "Gaming", "cpm": "$3.99", "rpm": "~$1.85", "500k_vistas": "~$920"},
            {"nombre": "Entretenimiento General", "rpm": "$2-5", "volumen": "Muy alto"},
            {"nombre": "Vlogs", "rpm": "$2-4", "depende_de": "Audiencia demográfica"}
        ]
    },
    "estrategia_high_rpm_wannercashcow": {
        "principio_1": "Hacer videos LARGOS = más mid-roll ads = más $$$",
        "principio_2": "Optimizar para TV (57% US ve con 2+ personas, mayor AVD)",
        "principio_3": "Videos de 'sleep/background content' → RPM $15-50",
        "bonus_tip": "Habilitar ads de alcohol/gambling para boost de RPM (según nicho)",
        "formula": "2 videos = 2M vistas X $15-25 RPM = $30,000-50,000"
    },
    "nichos_faceless_rentables": {
        "documentados": [
            {"nombre": "Deportes (documentales)", "potencial": "Alto", "tipo": "Documentales, análisis"},
            {"nombre": "Celebridades (drama)", "potencial": "Alto", "tipo": "Noticias, drama"},
            {"nombre": "Crime 3D", "ejemplo": "Canal 'Fern'", "ingresos": "$80K+/mes"},
            {"nombre": "Bodybuilding", "potencial": "Hasta $20K/mes", "tipo": "Documentales"}
        ],
        "nota_q4": "En Q4 algunos canales alcanzan $14-15 RPM"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# 🔄 SISTEMA YOUTUBE AUTOMATION EXPLICADO
# ═══════════════════════════════════════════════════════════════════════════════

YOUTUBE_AUTOMATION_FRAMEWORK = {
    "por_que_funciona": {
        "proteccion_privacidad": "Sin necesidad de revelar detalles personales",
        "escalabilidad": "Construir múltiples canales en diferentes nichos",
        "externalizacion": "Mucho del trabajo se puede externalizar económicamente",
        "contenido_evergreen": "El contenido sigue generando vistas por años",
        "alcance_global": "Más fácil repurposear a través de idiomas"
    },
    "costos_escalamiento": {
        "scripts": "$15-200/video",
        "edicion": "$40-210/video",
        "voiceovers": "$15-570/video",
        "inversion_90_dias": "$100-120K para escalar agresivamente",
        "regla_publicacion": "3x+ por semana construye momentum"
    },
    "canales_aged_strategy": {
        "fuente": "@wannercashcow",
        "que_son": "Canales de 2006-2009 comprados sin videos",
        "uso_principal": "YouTube Shorts",
        "ventaja": "Más confianza con YouTube, shorts no se marcan si subes muchos",
        "casos_uso": "Canales con contenido más 'riesgoso' como crimen o dashcams"
    },
    "framework_10k_mes": {
        "fuente": "@nexlevio",
        "requisitos_nicho": [
            "Primeros 3 canales comenzados en últimos 3 meses",
            "NO basado en 1 outlier sino vistas CONSISTENTES",
            "Formato claro y razón para el éxito",
            "2-3 canales con formato similar explotando en primeros 10 videos",
            "Fácil de escalar producción",
            "Algún tipo de MOAT (calidad, conocimiento, humor, información)",
            "Canal más grande en nicho hace al menos 3x los ingresos que buscas",
            "No depende mucho de contenido reutilizado"
        ]
    },
    "exitos_documentados": [
        "Monetización en 1 mes (nuevo canal)",
        "$50K/mes después de 14 meses",
        "€0 a €20K/mes en 3 meses",
        "Primer mes de $5K después de meses en $2K"
    ]
}

# ═══════════════════════════════════════════════════════════════════════════════
# 🛠️ HERRAMIENTAS RECOMENDADAS POR EXPERTOS
# ═══════════════════════════════════════════════════════════════════════════════

HERRAMIENTAS_EXPERTOS = {
    "1of10": {
        "creadores": "Richard + Riad",
        "funciones": [
            "Generador de miniaturas con IA (45 segundos)",
            "Generador de títulos (100+ ideas por prompt)",
            "Buscador de outliers",
            "Extensión Chrome para ver outliers en YouTube",
            "Plugin Photoshop para preview de miniaturas",
            "Vision Board para miniaturas guardadas"
        ],
        "url": "1of10.com"
    },
    "nexlev": {
        "creador": "Noah Morris",
        "funciones": [
            "Buscador de nichos con IA",
            "Predictor de RPM",
            "Extensión Chrome (28+ funciones)",
            "Tracking de canales/analytics"
        ],
        "url": "nexlev.io"
    },
    "diseno": {
        "photoshop_beta": "Generative Fill para miniaturas",
        "magnific": "AI upscaling de imágenes",
        "midjourney": "Generar avatares y elementos visuales",
        "canva": "Alternativa accesible para miniaturas"
    },
    "scripting": {
        "chatgpt": "Ideación de temas y desarrollo de scripts",
        "claude": "Análisis y estructuración de contenido",
        "tip": "70% prompt engineering + 30% edición manual"
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# 📋 CHECKLIST INTEGRADO PARA STUDIA
# ═══════════════════════════════════════════════════════════════════════════════

CHECKLIST_PRE_PRODUCCION = {
    "concepto": [
        "¿Es un outlier potencial? (2x+ sobre promedio del nicho)",
        "¿Es REMARKABLE (extraordinario) o solo 'bueno'?",
        "¿Existe demanda probada? (otros videos similares con vistas)",
        "¿Puedo hacerlo 10X mejor que lo que ya existe?",
        "¿Evita saturación? (no hay 50 videos con mismo título)"
    ],
    "titulo": [
        "¿Keywords al inicio del título?",
        "¿Menos de 60 caracteres?",
        "¿Usa fórmula probada de las 30?",
        "¿NO repite texto de miniatura?",
        "¿Crea curiosity gap sin ser clickbait?"
    ],
    "miniatura": [
        "¿Pasa el 'glance test' (entendible en 0.5 seg)?",
        "¿Máximo 3-5 palabras de texto?",
        "¿Alto contraste y colores que destacan?",
        "¿Emoción clara y genuina?",
        "¿Complementa título (no duplica)?",
        "¿Funciona al 10-15% del tamaño?"
    ],
    "hook_primeros_10_seg": [
        "¿Máximo 3 oraciones?",
        "¿Confirma lo que miniatura prometió?",
        "¿Llega al punto inmediatamente?",
        "¿Pattern interrupt efectivo?"
    ],
    "retencion": [
        "¿Estudiaste dónde abandonan en videos similares?",
        "¿Pacing dinámico que coincide con contenido?",
        "¿Sin espacio muerto innecesario?",
        "¿Estructura predecible con micro-variación?"
    ]
}

# ═══════════════════════════════════════════════════════════════════════════════
# 💡 FRASES CLAVE DE LOS EXPERTOS
# ═══════════════════════════════════════════════════════════════════════════════

FRASES_CLAVE_EXPERTOS = {
    "wono_strategy": [
        "Higher retention = More views es 100% FALSO",
        "YouTube es un mercado de suma cero",
        "Solo 0.77% de videos obtienen 100K+ vistas",
        "La retención es correlación, no causación",
        "Videos más virales tienen CTR y retención MÁS BAJOS"
    ],
    "wannercashcow": [
        "Videos largos = más mid-roll ads = más $$$",
        "Optimiza para TV - 57% ve con 2+ personas",
        "El nicho correcto puede hacer diferencia de 20x en ingresos",
        "Canales aged tienen más confianza con YouTube"
    ],
    "richard_yts": [
        "70% del éxito = idea + packaging",
        "Los outliers son la mejor inspiración",
        "Claridad vence al caos en miniaturas",
        "Máximo 3-5 palabras en thumbnail"
    ],
    "nexlevio": [
        "Encuentra contenido de baja calidad que mucha gente ya ve → 10X la calidad",
        "Diseña TUS propias miniaturas antes de externalizar",
        "La mayoría de diseñadores no entienden CTR",
        "Estudia lo que los 'pequeños' están haciendo"
    ],
    "natecurtiss": [
        "Máximo 3 oraciones para el hook",
        "Llegar al punto en menos de 10 segundos",
        "Errores en script = errores en edición o regrabación",
        "Espectadores que no pasan la intro son perdidos PARA SIEMPRE"
    ]
}

# ═══════════════════════════════════════════════════════════════════════════════
# 🚀 FUNCIONES v21 - INTEGRACIÓN DE DATOS DE 8 EXPERTOS
# ═══════════════════════════════════════════════════════════════════════════════

def generar_titulos_virales(tema, nicho="", cantidad=10):
    """
    Genera títulos virales usando las 30 fórmulas probadas de los expertos.
    """
    import random
    
    formulas = [
        {"formula": "[Desafío], Esto es lo que pasó", "template": f"{tema}: Esto es lo que pasó", "tipo": "Desafío"},
        {"formula": "Probé [X] de cada [Y]", "template": f"Probé cada {tema}", "tipo": "Exhaustivo"},
        {"formula": "El más [extremo] del mundo", "template": f"El {tema} más EXTREMO del mundo", "tipo": "Superlativo"},
        {"formula": "Sobreviví [tiempo] en [lugar]", "template": f"Sobreviví 24 horas con {tema}", "tipo": "Supervivencia"},
        {"formula": "[Barato] vs [Caro]", "template": f"$1 vs $10,000 {tema}", "tipo": "Versus"},
        {"formula": "Investigué [situación]", "template": f"Investigué {tema} y esto descubrí", "tipo": "Investigación"},
        {"formula": "Por qué [X] vale $[Y]", "template": f"Por qué {tema} vale millones", "tipo": "Valor"},
        {"formula": "La regla de [X]", "template": f"La regla de {tema} que cambiará tu vida", "tipo": "Regla"},
        {"formula": "Qué pasó con [X]", "template": f"Qué pasó con {tema}", "tipo": "Misterio"},
        {"formula": "[Actividad] Pero [giro]", "template": f"{tema} pero con un GIRO inesperado", "tipo": "Giro"},
        {"formula": "¿[X] REALMENTE vale la pena?", "template": f"¿{tema} REALMENTE vale la pena?", "tipo": "Cuestionamiento"},
        {"formula": "Cómo pasé de [A] a [B]", "template": f"Cómo {tema} me cambió la vida", "tipo": "Transformación"},
        {"formula": "Probé [N] años de [X]", "template": f"Probé 10 años de {tema} en 1 video", "tipo": "Resumen"},
        {"formula": "[X] Tier List", "template": f"{tema} Tier List DEFINITIVA", "tipo": "Ranking"},
        {"formula": "[X] que no creerás que existen", "template": f"{tema} que NO creerás que existen", "tipo": "Incredulidad"},
        {"formula": "Nunca [X] Haz esto", "template": f"Nunca hagas esto con {tema}", "tipo": "Advertencia"},
        {"formula": "No compres [X] hasta...", "template": f"No compres {tema} hasta ver esto", "tipo": "Consejo"},
        {"formula": "Construí el más [X]", "template": f"Construí el {tema} más grande del mundo", "tipo": "Creación"},
        {"formula": "[N] cosas que desearía saber", "template": f"7 cosas que desearía saber sobre {tema}", "tipo": "Lista"},
        {"formula": "Si estás [condición], mira esto", "template": f"Si te interesa {tema}, TIENES que ver esto", "tipo": "Dirigido"},
        {"formula": "Pregunté a 100 [X]", "template": f"Pregunté a 100 expertos sobre {tema}", "tipo": "Encuesta"},
        {"formula": "Last to [X] Wins $[Y]", "template": f"El último en dejar {tema} gana $10,000", "tipo": "MrBeast"},
        {"formula": "I Gave/Spent $[X]", "template": f"Gasté $1,000,000 en {tema}", "tipo": "MrBeast"},
        {"formula": "World's [Superlativo]", "template": f"El {tema} más LOCO del mundo", "tipo": "MrBeast"},
        {"formula": "El ERROR que TODOS cometen", "template": f"El ERROR que todos cometen con {tema}", "tipo": "Negativo"},
        {"formula": "Por qué [X] está SOBREVALORADO", "template": f"Por qué {tema} está SOBREVALORADO", "tipo": "Contrarian"},
        {"formula": "La VERDAD sobre [X]", "template": f"La VERDAD sobre {tema} que nadie cuenta", "tipo": "Revelación"},
        {"formula": "STOP haciendo esto", "template": f"STOP: Deja de hacer esto con {tema}", "tipo": "Urgencia"},
        {"formula": "El lado OSCURO de [X]", "template": f"El lado OSCURO de {tema}", "tipo": "Misterio"},
    ]
    
    seleccionadas = random.sample(formulas, min(cantidad, len(formulas)))
    return [{"titulo": f["template"], "formula": f["formula"], "tipo": f["tipo"], "longitud": len(f["template"])} for f in seleccionadas]


def generar_sugerencias_miniatura(tema, tono=""):
    """Genera sugerencias de miniatura basadas en los principios de los 8 expertos."""
    return {
        "opciones": {
            "opcion_1_emocion": f"Cara con expresión de SORPRESA mirando a {tema} | Fondo de alto contraste | 2-3 palabras",
            "opcion_2_contraste": f"Antes/Después o VS de {tema} | División clara | Colores opuestos",
            "opcion_3_producto": f"{tema} como protagonista central con efecto 'hero shot' | Iluminación dramática"
        },
        "principios": {
            "glance_test": "¿Se entiende en 0.5 segundos?",
            "texto_max": "3-5 palabras MÁXIMO",
            "elementos_max": "3 elementos visuales",
            "no_repetir": "NO duplicar el título"
        },
        "expresiones_efectivas": {
            "tristeza": "2.3M vistas promedio (MÁS ALTA)",
            "sorpresa": "2.1M vistas promedio",
            "miedo": "1.9M vistas promedio"
        },
        "colores_recomendados": {
            "urgencia": "Rojo + Amarillo",
            "confianza": "Azul + Blanco", 
            "crecimiento": "Verde + Dorado",
            "misterio": "Morado + Negro"
        }
    }


def calcular_rpm_estimado(nicho):
    """Calcula el RPM estimado basado en datos reales de los expertos."""
    rpm_db = {
        "finanzas": {"rpm_min": 14, "rpm_max": 50, "tier": "Premium"},
        "inversiones": {"rpm_min": 15, "rpm_max": 40, "tier": "Premium"},
        "real estate": {"rpm_min": 20, "rpm_max": 75, "tier": "Premium"},
        "tech": {"rpm_min": 8, "rpm_max": 15, "tier": "Alto"},
        "marketing": {"rpm_min": 8, "rpm_max": 20, "tier": "Alto"},
        "salud": {"rpm_min": 8, "rpm_max": 15, "tier": "Medio-Alto"},
        "fitness": {"rpm_min": 8, "rpm_max": 15, "tier": "Medio-Alto"},
        "educacion": {"rpm_min": 5, "rpm_max": 12, "tier": "Medio"},
        "comida": {"rpm_min": 4, "rpm_max": 10, "tier": "Medio"},
        "gaming": {"rpm_min": 1, "rpm_max": 5, "tier": "Bajo"},
        "anime": {"rpm_min": 2, "rpm_max": 6, "tier": "Bajo-Medio"},
        "entretenimiento": {"rpm_min": 2, "rpm_max": 6, "tier": "Bajo-Medio"},
        "true crime": {"rpm_min": 5, "rpm_max": 15, "tier": "Medio-Alto"},
        "documentales": {"rpm_min": 6, "rpm_max": 18, "tier": "Alto"},
        "sleep": {"rpm_min": 15, "rpm_max": 50, "tier": "Premium"},
    }
    
    nicho_lower = nicho.lower().strip()
    for key, value in rpm_db.items():
        if key in nicho_lower or nicho_lower in key:
            value["nicho_match"] = key
            value["proyeccion_100k"] = f"${value['rpm_min']*100:,} - ${value['rpm_max']*100:,}"
            value["proyeccion_1m"] = f"${value['rpm_min']*1000:,} - ${value['rpm_max']*1000:,}"
            return value
    
    return {"rpm_min": 3, "rpm_max": 8, "tier": "Desconocido", "nicho_match": "genérico",
            "proyeccion_100k": "$300 - $800", "proyeccion_1m": "$3,000 - $8,000"}


def generar_checklist_preproduccion():
    """Genera un checklist completo de pre-producción."""
    return {
        "concepto_70%": [
            "☐ ¿Es outlier potencial? (2x+ sobre promedio)",
            "☐ ¿Es REMARKABLE o solo 'bueno'?",
            "☐ ¿Demanda probada? (videos similares con vistas)",
            "☐ ¿Puedo hacerlo 10X mejor?",
            "☐ ¿Evita saturación?"
        ],
        "titulo_15%": [
            "☐ Keywords al INICIO",
            "☐ Menos de 60 caracteres",
            "☐ Usa fórmula probada",
            "☐ NO repite miniatura",
            "☐ Crea curiosity gap"
        ],
        "miniatura_15%": [
            "☐ Pasa glance test (0.5 seg)",
            "☐ Máximo 3-5 palabras",
            "☐ Alto contraste",
            "☐ Emoción clara",
            "☐ Complementa título"
        ],
        "hook_10%": [
            "☐ Máximo 3 oraciones",
            "☐ Confirma promesa de miniatura",
            "☐ Punto en <10 segundos",
            "☐ Pattern interrupt"
        ]
    }


# Secciones adicionales para el prompt
SECCION_TITULOS_EXPERTOS = """
═══════════════════════════════════════════════════════════════════════════════
📝 REGLAS DE TÍTULOS VIRALES - ESTUDIO 62B VIEWS (323K videos analizados)
═══════════════════════════════════════════════════════════════════════════════

⚠️ REGLAS CRÍTICAS BASADAS EN DATOS REALES:

1. LONGITUD PALABRAS:
   • ÓPTIMO: 5 palabras = 65,000 median views
   • MÁXIMO: 6 palabras = 60,000 views
   • EVITAR: 10+ palabras = 43,000 views (-35%)
   → Cada palabra extra = fricción cognitiva

2. LONGITUD CARACTERES:
   • ÓPTIMO: ≤30 caracteres = 70,000 views (+60% vs 70 chars)
   • ACEPTABLE: 31-50 caracteres
   • MÁXIMO: 60 caracteres (YouTube corta después)

3. NÚMEROS EN TÍTULO:
   • EVITAR: -11% views promedio
   • EXCEPCIONES: "$1 vs $1,000,000" (extremos dramáticos)
   • Números señalan listas/tutoriales = menos emoción

4. SENTIMIENTO:
   • NEGATIVO: 52,529 views (+22% vs positivo) ✅
   • NEUTRAL: 46,147 views
   • POSITIVO: 43,154 views ❌
   • EXCEPCIÓN: Movies/TV = positivo funciona mejor

5. EMOCIONES TOP 3 (por views):
   • #1 JOY/FUNNY: 61,381 views - Situación absurda, humor
   • #2 CONTROVERSY: 55,469 views - Debate, polémica (X2 ACIDEZ)
   • #3 ANGER: 53,586 views - Indignación, injusticia
   • EVITAR: Desire (30,867 views) - Aspiracional sin gancho

FÓRMULAS MÁS EFECTIVAS:
1. SUPERLATIVOS: "El [X] más [EXTREMO] del mundo"
2. VERSUS: "$[Barato] vs $[Caro]"  
3. INVESTIGACIÓN: "Investigué [situación extrema]"
4. TRANSFORMACIÓN: "Cómo pasé de [A] a [B]"

EJEMPLO APLICADO:
❌ MALO: "Por qué el nuevo jutsu de Boruto en el capítulo 293 es increíble" (11 palabras, 68 chars, positivo)
✅ BUENO: "Boruto superó a Naruto" (4 palabras, 22 chars, controversial)
"""

SECCION_MINIATURA_EXPERTOS = """
═══════════════════════════════════════════════════════════════════════════════
🎨 REGLAS DE THUMBNAILS - ESTUDIO 62B VIEWS (323K videos analizados)
═══════════════════════════════════════════════════════════════════════════════

🎯 ENFOQUE DE MÁXIMO ALCANCE EN MINIATURAS:
La miniatura también debe diseñarse para el MÁXIMO público posible.
- Mostrar personajes/elementos que CUALQUIER fan casual reconozca
- Si el video habla de un personaje secundario, usa un personaje famoso como ancla visual
- La miniatura debe hacer que incluso un fan casual diga "quiero ver esto"

Ejemplo:
❌ Miniatura de "Paco defensa del Madrid" → Solo fans del Madrid
✅ Miniatura de "Paco VS Cristiano" con Cristiano destacado → Cualquiera

⚠️ DATOS REALES - NO SUPOSICIONES:

1. TEXTO EN THUMBNAIL:
   • SIN TEXTO: 55,951 views ✅
   • CON TEXTO: 44,747 views (-19%) ❌
   • Si usas texto: MÁXIMO 10 caracteres (óptimo: 4 chars)
   • Ratio área: <7% del thumbnail

2. CARAS:
   • 0 caras: 45,769 views (OK)
   • 1 cara: 42,353 views (PEOR ❌)
   • 2-3 caras: 50,218-51,203 views (+19%) ✅
   → REGLA: 0 caras o 2+ caras. EVITAR 1 sola cara.
   
   Por nicho:
   • USAR cara: Finance (+36%), Lifestyle (+38%), Makeup (+19%)
   • NO usar cara: Gaming (-5%), Movies (-14%), Business (-21%)

3. COLORES DOMINANTES (ranking por views):
   • #1 CYAN: 62,853 (+36%) ✅✅
   • #2 GREEN: 62,099 (+34%) ✅✅
   • #3 ORANGE: 54,662 (+18%) ✅
   • EVITAR: Red (-5%), Yellow (-5%), Black (-3%)

4. BRILLO:
   • ÓPTIMO: 100-110 (escala 0-255)
   • Brillo 109 = +25% views vs oscuro (43)
   • Evitar thumbnails oscuros

CHECKLIST RÁPIDO:
□ ¿La miniatura atrae a fans CASUALES, no solo hardcore?
□ ¿Usa personajes/elementos ultra-conocidos como ancla visual?
□ ¿Sin texto o <10 caracteres?
□ ¿0 caras o 2-3 caras? (no 1 sola)
□ ¿Color dominante CYAN/GREEN/ORANGE?
□ ¿Brillo alto (no oscuro)?
"""

SECCION_OUTLIER_EXPERTOS = """
═══════════════════════════════════════════════════════════════════════════════
🎯 VALIDACIÓN OUTLIER (@Richard_YTS, @nexlevio)
═══════════════════════════════════════════════════════════════════════════════

REGLA DE ORO: "Encontrar contenido de BAJA CALIDAD que mucha gente ya ve → 10X la calidad"

✅ SEÑALES OUTLIER:
• Videos similares recientes con 2x-10x más vistas que promedio
• Ángulo único no explorado
• Posibilidad de hacer 10X mejor

❌ SEÑALES ALERTA:
• Muchos videos con títulos idénticos (saturación)
• Tendencia bajista en videos recientes
"""

# ═══════════════════════════════════════════════════════════════════════════════
# SECCIONES ADICIONALES DE CONOCIMIENTO EXPERTO (de viral_knowledge.py)
# ═══════════════════════════════════════════════════════════════════════════════

SECCION_EXPERTOS_YOUTUBE = """
═══════════════════════════════════════════════════════════════════════════════
🎓 CONOCIMIENTO DE EXPERTOS YOUTUBE (Fuentes Verificadas)
═══════════════════════════════════════════════════════════════════════════════

📺 PADDY GALLOWAY (Consultor 100M+ subs):
• "El título es el 80% del éxito del video"
• "Outlier hunting: busca videos que superan 10x el promedio del canal"
• "La miniatura debe ser leíble en un móvil pequeño"
• Framework: Idea (50%) → Packaging (30%) → Ejecución (20%)

📺 JENNY HOYOS (Experta en Shorts):
• "Los primeros 0.5 segundos deciden todo"
• "Hook visual antes que verbal"
• "Shorts = entretenimiento puro, no educación"
• "Tasa de swipe: si pierdes atención, perdiste para siempre"

📺 MR. BEAST (Fundamentos):
• "Haz que cada segundo sea imposible de abandonar"
• "Si puedes quitar algo sin perder valor, quítalo"
• "El título debe crear curiosidad que SOLO el video satisface"
• "Reinvierte todo en mejorar la calidad"

📺 FILM BOOTH (Storytelling):
• "Toda buena historia tiene: Setup → Conflicto → Resolución"
• "El conflicto es el motor de la retención"
• "Introduce tensión en los primeros 30 segundos"

📺 VERITASIUM (Educativo viral):
• "Empieza con la conclusión más sorprendente"
• "Desafía lo que la gente CREE que sabe"
• "El conocimiento nuevo sin contexto es aburrido"
"""

SECCION_RETENCION_AVANZADA = """
═══════════════════════════════════════════════════════════════════════════════
📈 TÉCNICAS DE RETENCIÓN AVANZADAS (Basado en datos)
═══════════════════════════════════════════════════════════════════════════════

🧠 FRAMEWORK CATCH-RETAIN-REWARD:
1. CATCH (0-3s): Captura atención con visuales impactantes
2. RETAIN (3s-80%): Mantén curiosidad con loops abiertos
3. REWARD (80%-fin): Entrega valor + CTA satisfactorio

⚡ PATTERN INTERRUPTS (Cada 30-45 segundos):
• Cambio de ángulo de cámara
• Efecto de sonido
• Texto en pantalla
• Cambio de ritmo de voz
• B-roll inesperado
• Pregunta directa al espectador

🔄 LOOPS ABIERTOS:
• Introduce pregunta/misterio → NO respondas inmediatamente
• "Pero antes de contarte eso, necesitas saber..."
• "Lo que pasó después te va a sorprender..."
• Mínimo 2-3 loops abiertos simultáneos

📊 CURVA DE RETENCIÓN IDEAL:
• 0-30s: 90%+ (hook fuerte)
• 30s-2min: 70-80% (desarrollo enganchante)
• 2min-fin: 60-70% (payoff satisfactorio)
• Caída >15% en cualquier punto = problema

🎯 VARIABLE REWARDS (Dopamina):
• Alternar entre información esperada e inesperada
• Revelaciones graduales (no todo de golpe)
• Micro-sorpresas cada 15-20 segundos
• El cerebro busca patrones → rompe patrones estratégicamente
"""

SECCION_ANGULOS_UNICOS = """
═══════════════════════════════════════════════════════════════════════════════
🔍 ÁNGULOS ÚNICOS DE CONTENIDO
═══════════════════════════════════════════════════════════════════════════════

❌ ÁNGULOS SATURADOS (Evitar):
• "Todo sobre X" → Demasiado genérico
• "Reacción a X" → Saturado
• "Tier list de X" → Requiere autoridad
• "Historia completa de X" → Muy largo

✅ ÁNGULOS DIFERENCIADORES:
• CONTRARIAN: "Por qué [opinión popular] está mal"
• INVESTIGACIÓN: "Investigué [tema oscuro] durante [tiempo]"
• PERSONAL: "Gasté $X en [cosa] y esto pasó"
• COMPARACIÓN EXTREMA: "$1 vs $10,000 [producto]"
• PREDICCIÓN: "Esto va a pasar con [tema] en [año]"
• REVELACIÓN: "Lo que nadie te cuenta sobre [tema]"
• RANKING POLÉMICO: "[Personaje] es mejor que [otro personaje]"

🎯 FÓRMULA ÁNGULO ÚNICO:
[Tema popular] + [Perspectiva no explorada] + [Evidencia/Experiencia personal]

Ejemplo:
❌ "Los mejores momentos de Goku"
✅ "Gasté $500 descubriendo el secreto de Goku"
"""

SECCION_CURVAS_NEUROQUIMICAS = """
═══════════════════════════════════════════════════════════════════════════════
🧬 CURVAS NEUROQUÍMICAS (Ciencia del Engagement)
═══════════════════════════════════════════════════════════════════════════════

💉 DOPAMINA (Anticipación/Recompensa):
• Pico: Promesa de información valiosa
• Mantener: Revelar información gradualmente
• Técnica: "Loops abiertos" - promete sin resolver inmediatamente
• Ejemplo: "Pero lo que descubrí después cambió todo..."

😰 CORTISOL (Tensión/Urgencia):
• Pico: Amenaza, pérdida inminente, conflicto
• Usar con moderación: demasiado = abandono
• Técnica: Stakes claros - ¿qué está en juego?
• Ejemplo: "Si no haces esto, perderás X"

🤝 OXITOCINA (Conexión/Confianza):
• Pico: Historias personales, vulnerabilidad
• Técnica: Compartir fracasos, momentos reales
• Ejemplo: "Yo también fallé en esto, y así lo superé..."

⚡ ADRENALINA (Excitación/Acción):
• Pico: Momentos de alta intensidad
• Técnica: Cambios de ritmo, revelaciones impactantes
• Ejemplo: Subir tono de voz, música épica

📊 SECUENCIA IDEAL:
1. DOPAMINA (promesa) → 2. CORTISOL (tensión) →
3. OXITOCINA (conexión) → 4. ADRENALINA (payoff)
"""

SECCION_FRASES_CLAVE = """
═══════════════════════════════════════════════════════════════════════════════
💬 FRASES CLAVE DE EXPERTOS (Aplicar directamente)
═══════════════════════════════════════════════════════════════════════════════

🎯 SOBRE IDEAS:
• "Una buena idea mal ejecutada > Mala idea bien ejecutada" - Paddy Galloway
• "Si tienes que explicar por qué tu video es interesante, no lo es" - MrBeast
• "El outlier hunting es el 90% del éxito" - Richard @nexlevio

📝 SOBRE TÍTULOS:
• "El título debe crear una pregunta que SOLO el video responde" - Film Booth
• "5 palabras máximo, sentimiento negativo, sin números" - Estudio 62B
• "Tu título compite con Netflix, no con otros YouTubers" - Paddy Galloway

🖼️ SOBRE MINIATURAS:
• "Si no pasa el test del móvil pequeño, no sirve" - Jenny Hoyos
• "La miniatura y el título deben contar historias DIFERENTES" - Film Booth
• "Cyan y verde = +35% views vs rojo y amarillo" - Estudio 62B

🎬 SOBRE RETENCIÓN:
• "Cada segundo debe justificar su existencia" - MrBeast
• "Pattern interrupt cada 30 segundos o mueres" - Film Booth
• "El hook tiene 0.5 segundos para funcionar" - Jenny Hoyos

💰 SOBRE ESTRATEGIA:
• "Sube 1 video bueno, no 5 videos mediocres" - Paddy Galloway
• "Estudia tus analytics más que a tu competencia" - VidIQ
• "La consistencia sin calidad es ruido" - Richard @nexlevio
"""

SECCION_FORMULAS_TITULOS_COMPLETAS = """
═══════════════════════════════════════════════════════════════════════════════
📝 FÓRMULAS DE TÍTULOS VIRALES COMPLETAS (20+ Templates)
═══════════════════════════════════════════════════════════════════════════════

🔥 CATEGORÍA 1: CURIOSIDAD EXTREMA
1. "Lo que nadie te cuenta sobre [TEMA]"
2. "La verdad oculta de [TEMA/PERSONA]"
3. "Descubrí el secreto de [TEMA]"
4. "[TEMA] tiene un problema que nadie ve"
5. "Por qué [COSA POPULAR] no funciona"

🔥 CATEGORÍA 2: CONTROVERSIA/OPINIÓN
6. "[PERSONAJE/COSA] está SOBREVALORADO"
7. "[PERSONAJE A] es mejor que [PERSONAJE B]"
8. "Por qué [OPINIÓN CONTRARIAN]"
9. "[COSA POPULAR] es una MENTIRA"
10. "Nadie quiere admitir que [VERDAD INCÓMODA]"

🔥 CATEGORÍA 3: EXPERIENCIA PERSONAL
11. "Gasté $[CANTIDAD] en [COSA] y esto pasó"
12. "Probé [COSA EXTREMA] durante [TIEMPO]"
13. "Viví como [PERSONA/SITUACIÓN] por [TIEMPO]"
14. "Compré [COSA CARA/RARA] para ver si vale la pena"
15. "Hice [COSA LOCA] y me arrepiento"

🔥 CATEGORÍA 4: COMPARACIÓN/VS
16. "$1 vs $1,000,000 [PRODUCTO]"
17. "[COSA BARATA] vs [COSA CARA]"
18. "[PERSONAJE A] vs [PERSONAJE B] - ¿Quién gana?"
19. "[AMATEUR] vs [PROFESIONAL]"
20. "[VIEJO] vs [NUEVO] - ¿Cuál es mejor?"

🔥 CATEGORÍA 5: INVESTIGACIÓN/REVELACIÓN
21. "Investigué [TEMA OSCURO] durante [TIEMPO]"
22. "Lo que [EMPRESA/PERSONA] no quiere que sepas"
23. "La historia REAL de [TEMA]"
24. "Encontré [COSA RARA/SECRETA]"
25. "Así funciona REALMENTE [TEMA]"

⚠️ REGLAS AL USAR FÓRMULAS:
• Máximo 5-6 palabras
• Sentimiento negativo/controversial > positivo
• Sin números (excepto comparaciones $1 vs $X)
• Debe crear curiosidad que SOLO el video satisface
"""

SECCION_FRAMEWORK_STORYTELLING = """
═══════════════════════════════════════════════════════════════════════════════
📖 FRAMEWORK DE STORYTELLING VIRAL (Estructura Narrativa)
═══════════════════════════════════════════════════════════════════════════════

🎭 ESTRUCTURA CLÁSICA (3 ACTOS):
ACTO 1 - SETUP (25%):
• Introduce personaje/situación
• Establece stakes (¿qué está en juego?)
• Planta semillas de conflicto
• Hook que promete algo

ACTO 2 - CONFLICTO (50%):
• Obstáculos crecientes
• Momentos de duda/fracaso
• Plot twists (giros inesperados)
• Tensión escalando

ACTO 3 - RESOLUCIÓN (25%):
• Climax emocional
• Payoff de las promesas
• Lección/revelación final
• CTA natural integrado

🔄 ESTRUCTURA PROBLEM-AGITATE-SOLVE (PAS):
1. PROBLEM: "¿Te ha pasado que [problema común]?"
2. AGITATE: "Y lo peor es que [consecuencia del problema]..."
3. SOLVE: "Descubrí que [solución] lo cambia todo"

⚡ ESTRUCTURA IN MEDIA RES:
1. Empezar en el MOMENTO más intenso
2. Flashback: "¿Cómo llegué aquí?"
3. Construir hacia ese momento
4. Payoff cuando se reconecta

🎯 ESTRUCTURA MISTERIO:
1. Presenta el misterio/pregunta
2. Teorías falsas (red herrings)
3. Pistas graduales
4. Revelación que conecta todo

📊 PORCENTAJES DE RETENCIÓN POR ESTRUCTURA:
• Hook visual + verbal: +15% retención
• Conflicto claro en 30s: +20% retención
• Pattern interrupt cada 30s: +10% retención
• Payoff satisfactorio: +25% watch time
"""

SECCION_SHORTS_ESPECIFICO = """
═══════════════════════════════════════════════════════════════════════════════
📱 GUÍA ESPECÍFICA PARA SHORTS (30s-3min)
═══════════════════════════════════════════════════════════════════════════════

⚡ DIFERENCIAS CLAVE SHORTS VS LONG-FORM:
• Shorts = ENTRETENIMIENTO PURO (no educación)
• Atención máxima = 0.5 segundos para hook visual
• Sin introducciones, directo al grano
• Tasa de swipe determina todo
• Un solo concepto por short

🎯 ESTRUCTURA SHORTS VIRAL:
0-0.5s: HOOK VISUAL (imagen/movimiento que detiene scroll)
0.5-3s: HOOK VERBAL (promesa/curiosidad)
3-15s: DESARROLLO RÁPIDO (información condensada)
15-25s: PAYOFF (revelación/reacción)
25-30s: LOOP/CTA (invita a volver a ver)

📊 MÉTRICAS CLAVE SHORTS:
• Retention 0-3s: >80% o estás muerto
• Retention completa: >50% = viral potencial
• Loop rate: si vuelven a ver = algoritmo te ama
• Shares: métrica más importante

🔥 HOOKS VISUALES QUE FUNCIONAN:
• Movimiento rápido/caótico
• Cara con expresión extrema
• Objeto inusual/raro
• Texto grande impactante
• Contraste de colores fuerte

❌ ERRORES COMUNES EN SHORTS:
• Empezar hablando a cámara sin gancho visual
• Introducción larga ("Hola, en este video...")
• Explicar demasiado (mostrar, no contar)
• Final sin payoff satisfactorio
• Texto pequeño ilegible

✅ FÓRMULAS SHORTS PROBADAS:
1. POV: "POV: [situación relatabe]"
2. STORYTIME: "La vez que [cosa loca que pasó]"
3. REVEAL: "[Setup] → [Revelación impactante]"
4. RANKING: "[Cosa] es [tier S/F/etc]"
5. REACCIÓN: "Mi cara cuando [situación]"
"""

SECCION_CHECKLIST_FINAL = """
═══════════════════════════════════════════════════════════════════════════════
✅ CHECKLIST FINAL ANTES DE ENTREGAR (Obligatorio)
═══════════════════════════════════════════════════════════════════════════════

📝 TÍTULO:
□ ¿Tiene máximo 5-6 palabras?
□ ¿Crea curiosidad que SOLO el video satisface?
□ ¿Evita números (excepto comparaciones $X vs $Y)?
□ ¿Tiene sentimiento negativo/controversial?
□ ¿Pasa el test: "¿Haría click yo en esto?"

🎣 HOOK (primeros 3-5 segundos):
□ ¿Es visual ANTES que verbal?
□ ¿Confirma la promesa del título?
□ ¿Tiene stakes claros (¿qué está en juego)?
□ ¿Crea un loop abierto?
□ ¿Es imposible hacer scroll sin saber más?

📊 ESTRUCTURA:
□ ¿Sigue los beats de la estructura elegida?
□ ¿Tiene pattern interrupts cada 30-45 segundos?
□ ¿Hay 2-3 loops abiertos simultáneos?
□ ¿El payoff cumple la promesa del hook?
□ ¿El CTA está integrado naturalmente?

💬 LENGUAJE:
□ ¿Suena humano, no IA?
□ ¿Usa más comas que puntos?
□ ¿Tiene opiniones reales/acidez?
□ ¿Incluye imperfecciones naturales?
□ ¿Evita frases genéricas de YouTube?

📏 LONGITUD:
□ ¿Cumple el mínimo de palabras requerido?
□ ¿Cada sección tiene el contenido COMPLETO?
□ ¿Es palabra por palabra, no resumen?
□ ¿Se puede leer en voz alta y tiene sentido?

🎨 MINIATURA (sugerencia):
□ ¿Atrae a fans CASUALES, no solo hardcore?
□ ¿Sin texto o máximo 4-10 caracteres?
□ ¿Colores CYAN/GREEN/ORANGE dominantes?
□ ¿0 caras o 2-3 caras (no 1 sola)?
□ ¿Complementa el título sin repetirlo?
"""

SECCION_NICHOS_ESPECIFICOS = """
═══════════════════════════════════════════════════════════════════════════════
🎯 GUÍAS POR NICHO ESPECÍFICO (Adapta según tu contenido)
═══════════════════════════════════════════════════════════════════════════════

🎮 GAMING:
• Hook: Gameplay impactante primero, luego voz
• Títulos: Superlativos ("El MEJOR momento", "Nadie esperaba esto")
• Retención: Clips de 3-5s intercalados con comentario
• Evitar: Tutoriales largos, explicaciones técnicas extensas
• CTA: "Suscríbete para más clips épicos"
• RPM estimado: $2-5 (bajo, compensa con volumen)

🎬 ANIME/MANGA:
• Hook: Escena icónica + opinión controversial
• Títulos: "[Personaje] vs [Personaje]", "Por qué [X] es el mejor"
• Retención: Intercalar clips del anime con facecam
• Evitar: Spoilers en título, resúmenes sin opinión
• CTA: "¿Quién gana? Comenta"
• RPM estimado: $3-7 (medio)

💰 FINANZAS:
• Hook: Número impactante ("Gané $X haciendo esto")
• Títulos: Resultados específicos, no promesas vagas
• Retención: Gráficos, capturas de pantalla reales
• Evitar: Promesas de dinero fácil (YouTube penaliza)
• CTA: "Link en descripción" (cuidado con afiliados)
• RPM estimado: $15-40 (muy alto)

📚 EDUCATIVO:
• Hook: Dato sorprendente que contradice creencia común
• Títulos: "Por qué [creencia común] está mal"
• Retención: Visuales que acompañen cada concepto
• Evitar: Explicaciones lineales sin giros
• CTA: "Aprende más en mi curso/canal"
• RPM estimado: $8-15 (alto)

🍿 ENTRETENIMIENTO:
• Hook: Visual caótico + expresión facial
• Títulos: Emocionales, curiosidad extrema
• Retención: Cambios de escena cada 2-3 segundos
• Evitar: Contenido estático, monólogos largos
• CTA: "Sígueme para más locuras"
• RPM estimado: $5-10 (medio-alto)

🎵 MÚSICA:
• Hook: Sample del mejor momento de la canción
• Títulos: Nombre artista + emoción/reacción
• Retención: Sincronizar edición con beats
• Evitar: Audio de mala calidad, canciones completas
• CTA: "Playlist completa en descripción"
• RPM estimado: $1-3 (bajo, restricciones copyright)

🏋️ FITNESS:
• Hook: Transformación visual (antes/después)
• Títulos: Resultados específicos ("Perdí Xkg en Y semanas")
• Retención: Demostración + explicación intercaladas
• Evitar: Solo hablar sin mostrar ejercicios
• CTA: "Rutina completa en mi programa"
• RPM estimado: $10-20 (alto, afiliados)

🎨 ARTE/CREATIVIDAD:
• Hook: Resultado final primero (satisfying)
• Títulos: "Dibujé [X] en [tiempo/condición]"
• Retención: Time-lapse con comentarios intercalados
• Evitar: Proceso sin editar, sin voz
• CTA: "Tutoriales completos en mi perfil"
• RPM estimado: $5-12 (medio-alto)

📊 DATOS IMPORTANTES POR NICHO:
• Gaming: Mejor hora 16:00-22:00 (tarde-noche)
• Anime: Viernes-domingo (tiempo libre fans)
• Finanzas: Martes-jueves (días laborales)
• Entretenimiento: 24/7 (sin patrón claro)
"""

SECCION_EJEMPLOS_REALES = """
═══════════════════════════════════════════════════════════════════════════════
📚 EJEMPLOS REALES DE GUIONES VIRALES (Analiza y Adapta)
═══════════════════════════════════════════════════════════════════════════════

🎬 EJEMPLO 1 - HOOK CURIOSIDAD (MrBeast style):
"Enterré $100,000 en algún lugar de este parque, y le di a estos extraños un mapa para encontrarlo. [PATTERN INTERRUPT - mostrar mapa] Pero hay un problema... el mapa tiene una trampa, y ninguno de ellos lo sabe todavía."

Por qué funciona:
✓ Cantidad extrema que genera interés
✓ Situación absurda (enterrar dinero)
✓ Loop abierto (¿cuál es la trampa?)
✓ Stakes claros ($100,000 en juego)

🎬 EJEMPLO 2 - HOOK CONTROVERSIA (Opinión fuerte):
"Voy a decir algo que va a enfadar a mucha gente: Goku perdería contra Batman. Y antes de que cierres el video, escúchame, porque tengo pruebas de los propios creadores."

Por qué funciona:
✓ Declaración controvertida inmediata
✓ Anticipa objeción ("antes de que cierres")
✓ Promete evidencia (autoridad)
✓ Genera debate en comentarios

🎬 EJEMPLO 3 - HOOK PERSONAL (Historia):
"Me gasté 3.000€ en cartas de Pokémon hace un mes. Mi novia casi me deja. Pero esta mañana descubrí que una de ellas vale... [PAUSA DRAMÁTICA] mira esto."

Por qué funciona:
✓ Cantidad específica (3.000€, no "mucho dinero")
✓ Consecuencia real (novia enfadada)
✓ Giro positivo prometido
✓ Cliffhanger visual

🎬 EJEMPLO 4 - DESARROLLO CON TENSION:
"[Después del hook] Y aquí es donde la cosa se pone rara, porque cuando abrí la primera caja... [PATTERN INTERRUPT] bueno, mejor te lo enseño. [Muestra resultado] ¿Ves esto? Según la guía de precios, esto no debería existir. Literalmente. Llamé al fabricante y no me creían."

Por qué funciona:
✓ "La cosa se pone rara" = aumenta curiosidad
✓ Muestra en vez de contar
✓ Añade misterio (no debería existir)
✓ Validación externa (llamó al fabricante)

🎬 EJEMPLO 5 - PAYOFF SATISFACTORIO:
"Así que después de 6 meses investigando, 47 emails ignorados, y una multa por entrar donde no debía... finalmente tengo la respuesta. Y es peor de lo que pensaba. [Revela información] Esto significa que cada vez que haces [cosa común], estás literalmente [consecuencia]. De nada por arruinarte el día."

Por qué funciona:
✓ Esfuerzo demostrado (6 meses, 47 emails)
✓ Sacrificio personal (multa)
✓ Payoff prometido cumplido
✓ Humor al final (rompe tensión)
✓ Conexión con el viewer (cosa común que hacen)
"""

SECCION_AUTHENTICITY_MARKERS = """
═══════════════════════════════════════════════════════════════════════════════
✨ MARCADORES DE AUTENTICIDAD (Sonar Humano, No IA)
═══════════════════════════════════════════════════════════════════════════════

🚫 EVITAR ABSOLUTAMENTE (Detectan IA):
• "Hoy vamos a hablar de..."
• "Es importante destacar que..."
• "En este video exploraremos..."
• "Antes de empezar, déjame explicar..."
• "Como bien sabemos..."
• "Cabe mencionar que..."
• "Sin más preámbulos..."
• Frases perfectamente estructuradas sin errores

✅ INCLUIR PARA SONAR HUMANO:
• Interrupciones naturales: "espera, ¿qué?"
• Reacciones genuinas: "esto es una locura", "no me jodas"
• Tangentes breves: "por cierto, esto me recuerda a..."
• Dudas naturales: "no sé si esto tiene sentido pero..."
• Auto-correcciones: "bueno, en realidad no es exactamente así"
• Frases incompletas que el viewer completa mentalmente
• Opiniones con matices: "personalmente creo que... aunque también..."

🎭 TÉCNICAS DE NATURALIDAD:
1. USA MÁS COMAS QUE PUNTOS:
   ❌ "Esto es brutal. Nadie lo cuenta. Flipas."
   ✅ "Esto es brutal, porque nadie lo cuenta, y cuando lo descubres, flipas"

2. INCLUYE IMPERFECCIONES CONTROLADAS:
   • Repeticiones estratégicas
   • "Eh", "mmm" ocasionales
   • Cambios de dirección naturales

3. OPINIONES REALES CON ACIDEZ:
   • "Los que dicen X simplemente no saben de qué hablan"
   • "Me gasté X euros en esto y mi [persona] me llamó idiota"
   • "Si no sabías esto, has vivido en una cueva"

4. VULNERABILIDAD ESTRATÉGICA:
   • Admitir errores pasados
   • Compartir dudas genuinas
   • Mostrar proceso, no solo resultado

🔥 EJEMPLO TRANSFORMACIÓN:
❌ IA: "En este video vamos a analizar los mejores momentos de Naruto. Es importante destacar que esta serie ha tenido un gran impacto cultural."

✅ HUMANO: "Mirad, llevo 15 años viendo Naruto y hay una escena que, no sé por qué, nadie habla de ella. Y es que cuando [escena], tío, es que me puse a llorar como un crío. Literal."
"""

# ═══════════════════════════════════════════════════════════════════════════════
# PEAK-END TIMESTAMPS - Cálculo automático de momentos clave
# ═══════════════════════════════════════════════════════════════════════════════

def calcular_peak_end(duracion_segundos):
    """Calcula los timestamps óptimos para peak y end según la duración."""
    if duracion_segundos <= 60:  # Shorts
        return {
            "peak_inicio": int(duracion_segundos * 0.55),
            "peak_fin": int(duracion_segundos * 0.75),
            "end_inicio": int(duracion_segundos * 0.90),
            "end_fin": duracion_segundos,
            "descripcion": f"Peak: {int(duracion_segundos * 0.55)}-{int(duracion_segundos * 0.75)}s | End: últimos {int(duracion_segundos * 0.10)}s"
        }
    elif duracion_segundos <= 180:  # 3 min
        return {
            "peak_inicio": int(duracion_segundos * 0.50),
            "peak_fin": int(duracion_segundos * 0.70),
            "end_inicio": int(duracion_segundos * 0.88),
            "end_fin": duracion_segundos,
            "descripcion": f"Peak: {int(duracion_segundos * 0.50)/60:.1f}-{int(duracion_segundos * 0.70)/60:.1f}min | End: últimos {int(duracion_segundos * 0.12)}s"
        }
    elif duracion_segundos <= 600:  # 10 min
        return {
            "peak_inicio": int(duracion_segundos * 0.60),
            "peak_fin": int(duracion_segundos * 0.75),
            "end_inicio": int(duracion_segundos * 0.92),
            "end_fin": duracion_segundos,
            "descripcion": f"Peak: minuto {int(duracion_segundos * 0.60)/60:.0f}-{int(duracion_segundos * 0.75)/60:.0f} | End: últimos 30-45s"
        }
    elif duracion_segundos <= 1200:  # 20 min
        return {
            "peak_inicio": int(duracion_segundos * 0.55),
            "peak_fin": int(duracion_segundos * 0.70),
            "end_inicio": int(duracion_segundos * 0.93),
            "end_fin": duracion_segundos,
            "descripcion": f"Peak: minuto {int(duracion_segundos * 0.55)/60:.0f}-{int(duracion_segundos * 0.70)/60:.0f} | End: últimos 60-90s"
        }
    elif duracion_segundos <= 1800:  # 30 min
        return {
            "peak_inicio": int(duracion_segundos * 0.60),
            "peak_fin": int(duracion_segundos * 0.75),
            "end_inicio": int(duracion_segundos * 0.94),
            "end_fin": duracion_segundos,
            "descripcion": f"Peak: minuto {int(duracion_segundos * 0.60)/60:.0f}-{int(duracion_segundos * 0.75)/60:.0f} | End: últimos 2 min"
        }
    else:  # 30+ min
        return {
            "peak_inicio": int(duracion_segundos * 0.65),
            "peak_fin": int(duracion_segundos * 0.78),
            "end_inicio": int(duracion_segundos * 0.95),
            "end_fin": duracion_segundos,
            "descripcion": f"Peak: minuto {int(duracion_segundos * 0.65)/60:.0f}-{int(duracion_segundos * 0.78)/60:.0f} | End: últimos 3-5 min"
        }

# ═══════════════════════════════════════════════════════════════════════════════
# DUAL STORY ARCHITECTURE - Historia superficial + historia oculta
# ═══════════════════════════════════════════════════════════════════════════════

DUAL_STORY_TEMPLATES = {
    "🎭 Análisis → Reflexión Personal": {
        "id": "analisis_reflexion",
        "historia_superficial": "Análisis objetivo del tema",
        "historia_oculta": "Por qué esto importa para TI (el espectador)",
        "conexion_final": "Conectar el análisis con una verdad universal sobre el espectador",
        "ejemplo": {
            "superficial": "Por qué Itachi mató a su clan",
            "oculta": "Qué harías TÚ si tuvieras que elegir entre tu familia y millones de vidas",
            "conexion": "Itachi nos muestra que a veces las decisiones 'correctas' nos destruyen"
        }
    },
    "⚔️ Versus → Filosofía": {
        "id": "versus_filosofia",
        "historia_superficial": "Quién ganaría en una pelea",
        "historia_oculta": "Qué representa cada personaje y qué dice de nosotros",
        "conexion_final": "La pelea es una metáfora de un conflicto interno universal",
        "ejemplo": {
            "superficial": "Goku vs Saitama - análisis de poder",
            "oculta": "Esfuerzo infinito vs talento natural - ¿cuál vale más?",
            "conexion": "Esta pelea es TU debate interno sobre si el trabajo duro supera al talento"
        }
    },
    "📖 Historia → Lección": {
        "id": "historia_leccion",
        "historia_superficial": "Contar lo que pasó",
        "historia_oculta": "La lección aplicable a la vida real",
        "conexion_final": "Revelar que la historia era una metáfora todo el tiempo",
        "ejemplo": {
            "superficial": "La caída del clan Uzumaki",
            "oculta": "Cómo el miedo destruye lo que no entiende",
            "conexion": "Los Uzumaki nos enseñan que ser 'demasiado poderoso' genera enemigos"
        }
    },
    "🔍 Misterio → Verdad Incómoda": {
        "id": "misterio_verdad",
        "historia_superficial": "Investigar un misterio/teoría",
        "historia_oculta": "Una verdad incómoda sobre el tema o la audiencia",
        "conexion_final": "El misterio revela algo que preferíamos no saber",
        "ejemplo": {
            "superficial": "¿Por qué Kishimoto nunca exploró a los Uzumaki?",
            "oculta": "Los creadores a veces abandonan sus mejores ideas",
            "conexion": "La verdad incómoda: incluso los genios cometen errores narrativos"
        }
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# DIFERENCIADOR DE GUIONES - Reglas para evitar duplicación
# ═══════════════════════════════════════════════════════════════════════════════

PARAMETROS_DIFERENCIACION = [
    "estructura",      # 3 Actos vs PAS vs Story Circle, etc.
    "arco_emocional",  # Man in Hole vs Icarus vs Cinderella, etc.
    "hook_tipo",       # Curiosidad vs Controversia vs Pregunta, etc.
    "angulo",          # Contrarian vs Error Común vs Detalle Oculto, etc.
    "tono",            # Serio vs Humorístico vs Dramático, etc.
    "formato"          # Narrativo vs Listicle vs Comparativa vs Iceberg
]

def verificar_diferenciacion(guion1_params, guion2_params):
    """Verifica que dos guiones sean suficientemente diferentes (mínimo 3 de 6 parámetros)."""
    diferencias = 0
    detalles = []
    
    for param in PARAMETROS_DIFERENCIACION:
        if guion1_params.get(param) != guion2_params.get(param):
            diferencias += 1
            detalles.append(f"✓ {param}: {guion1_params.get(param)} vs {guion2_params.get(param)}")
        else:
            detalles.append(f"✗ {param}: IGUAL ({guion1_params.get(param)})")
    
    es_suficiente = diferencias >= 3
    return {
        "es_suficiente": es_suficiente,
        "diferencias": diferencias,
        "minimo_requerido": 3,
        "detalles": detalles,
        "mensaje": f"{'✅ Suficientemente diferente' if es_suficiente else '⚠️ Muy similar - cambiar al menos ' + str(3 - diferencias) + ' parámetros más'}"
    }

# ═══════════════════════════════════════════════════════════════════════════════
# PRESETS - COMBINACIONES RECOMENDADAS (1 CLIC)
# ═══════════════════════════════════════════════════════════════════════════════

PRESETS = {
    # ═══════════════════════════════════════════════════════════════════════════════
    # ANIME / MANGA / FICCIÓN
    # ═══════════════════════════════════════════════════════════════════════════════
    "🎌 ANIME: What If / Teorías": {
        "descripcion": "Para videos de anime: qué pasaría si, teorías, análisis de personajes",
        "hook": "⚡ Controversia",
        "estructura": "🎭 3 Actos (Simple)",
        "arco": "👸 Cenicienta (⬆️⬇️⬆️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "🔍 Curiosity Gap",
        "cta": "💬 Comentarios",
        "instrumental": "🎌 Anime Épico",
        "activadores": ["🔍 Curiosidad", "🤯 Asombro", "😤 Ira"],
        "cialdini": ["👥 Prueba Social", "🤝 Unidad"],
        "cliffhangers": ["🔓 Revelación", "🔮 Misterio"]
    },
    "⚔️ ANIME: Batallas / Poder": {
        "descripcion": "Para videos de peleas, niveles de poder, quién ganaría",
        "hook": "❓ Pregunta",
        "estructura": "🎭 3 Actos (Simple)",
        "arco": "🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "❓ Pregunta",
        "cta": "💬 Comentarios",
        "instrumental": "🎌 Anime Épico",
        "activadores": ["🤯 Asombro", "😤 Ira", "🔍 Curiosidad"],
        "cialdini": ["🎓 Autoridad", "🤝 Unidad"],
        "cliffhangers": ["🔓 Revelación", "⚠️ Peligro"]
    },
    "📖 ANIME: Explicación / Lore": {
        "descripcion": "Para explicar sistemas de poder, historia, worldbuilding",
        "hook": "🔍 Curiosidad",
        "estructura": "💢 PAS (Problema-Solución)",
        "arco": "📈 Ascenso Continuo (⬆️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "📚 How-To",
        "cta": "❤️ Likes/Saves",
        "instrumental": "🔮 Misterio",
        "activadores": ["🔍 Curiosidad", "🏆 Orgullo"],
        "cialdini": ["🎓 Autoridad", "🎁 Reciprocidad"],
        "cliffhangers": ["🎁 Promesa", "🔮 Misterio"]
    },
    "😭 ANIME: Momentos Tristes": {
        "descripcion": "Para compilaciones de momentos tristes, muertes, despedidas",
        "hook": "📖 Historia Personal",
        "estructura": "🎭 3 Actos (Simple)",
        "arco": "👁️ Edipo (⬇️⬆️⬇️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "🔍 Curiosity Gap",
        "cta": "💬 Comentarios",
        "instrumental": "💔 Emotivo",
        "activadores": ["❤️ Empatía", "🤯 Asombro"],
        "cialdini": ["🤝 Unidad", "😊 Simpatía"],
        "cliffhangers": ["⚠️ Peligro", "🔓 Revelación"]
    },
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # PRODUCTOS / REVIEWS / AFILIADOS
    # ═══════════════════════════════════════════════════════════════════════════════
    "🛒 REVIEW: Producto AliExpress/Amazon": {
        "descripcion": "Para reviews de productos, unboxings, pruebas",
        "hook": "🦋 Transformación",
        "estructura": "📢 AIDA (Marketing)",
        "arco": "📈 Ascenso Continuo (⬆️)",
        "duracion": "📱 Video 3 Min",
        "titulo": "🦋 Transformación",
        "cta": "🔔 Suscripción",
        "instrumental": "⚡ Energía/Acción",
        "activadores": ["⏳ FOMO", "🤯 Asombro"],
        "cialdini": ["⚡ Escasez", "👥 Prueba Social", "🎁 Reciprocidad"],
        "cliffhangers": ["🎁 Promesa"]
    },
    "💸 TOP X: Mejores Productos": {
        "descripcion": "Para listicles: top 5, top 10, mejores productos de X",
        "hook": "🔢 Número Específico",
        "estructura": "🎭 3 Actos (Simple)",
        "arco": "📈 Ascenso Continuo (⬆️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "📋 Número + Lista",
        "cta": "❤️ Likes/Saves",
        "instrumental": "⚡ Energía/Acción",
        "activadores": ["🔍 Curiosidad", "⏳ FOMO", "💸 Aversión Pérdida"],
        "cialdini": ["🎓 Autoridad", "👥 Prueba Social"],
        "cliffhangers": ["🎁 Promesa", "🔓 Revelación"]
    },
    "⚠️ ESTAFA/FAIL: Producto Malo": {
        "descripcion": "Para exponer productos malos, estafas, fails de compras",
        "hook": "⚡ Controversia",
        "estructura": "💢 PAS (Problema-Solución)",
        "arco": "🪽 Ícaro (⬆️⬇️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "⚠️ Negativo (+63% CTR)",
        "cta": "💬 Comentarios",
        "instrumental": "🎭 Tensión/Drama",
        "activadores": ["😤 Ira", "💸 Aversión Pérdida", "🤯 Asombro"],
        "cialdini": ["🎓 Autoridad", "👥 Prueba Social"],
        "cliffhangers": ["⚠️ Peligro", "🔓 Revelación"]
    },
    "🆚 COMPARATIVA: X vs Y": {
        "descripcion": "Para comparar dos productos, servicios o cosas",
        "hook": "❓ Pregunta",
        "estructura": "🎌 Kishotenketsu (Sin conflicto)",
        "arco": "🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "❓ Pregunta",
        "cta": "💬 Comentarios",
        "instrumental": "🎭 Tensión/Drama",
        "activadores": ["🔍 Curiosidad", "🏆 Orgullo"],
        "cialdini": ["🎓 Autoridad"],
        "cliffhangers": ["🔓 Revelación", "🎁 Promesa"]
    },
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # SHORTS / TIKTOK / REELS
    # ═══════════════════════════════════════════════════════════════════════════════
    "⚡ SHORT: Viral General": {
        "descripcion": "Para TikTok, Reels, Shorts de 60 segundos - máximo impacto",
        "hook": "⚡ Controversia",
        "estructura": "💢 PAS (Problema-Solución)",
        "arco": "🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN",
        "duracion": "⚡ Short 60s (TikTok/Reels/Shorts)",
        "titulo": "⚠️ Negativo (+63% CTR)",
        "cta": "💬 Comentarios",
        "instrumental": "⚡ Energía/Acción",
        "activadores": ["🤯 Asombro", "😤 Ira", "🔍 Curiosidad"],
        "cialdini": ["👥 Prueba Social"],
        "cliffhangers": ["🔓 Revelación"]
    },
    "📱 SHORT: Tutorial Rápido": {
        "descripcion": "Para enseñar algo en 60 segundos",
        "hook": "🔢 Número Específico",
        "estructura": "💢 PAS (Problema-Solución)",
        "arco": "📈 Ascenso Continuo (⬆️)",
        "duracion": "⚡ Short 60s (TikTok/Reels/Shorts)",
        "titulo": "📚 How-To",
        "cta": "❤️ Likes/Saves",
        "instrumental": "⚡ Energía/Acción",
        "activadores": ["🔍 Curiosidad", "🏆 Orgullo"],
        "cialdini": ["🎁 Reciprocidad"],
        "cliffhangers": ["🎁 Promesa"]
    },
    "🎌 SHORT: Anime/Manga": {
        "descripcion": "Para shorts de anime: datos, curiosidades, clips",
        "hook": "🔍 Curiosidad",
        "estructura": "💢 PAS (Problema-Solución)",
        "arco": "🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN",
        "duracion": "⚡ Short 60s (TikTok/Reels/Shorts)",
        "titulo": "🔍 Curiosity Gap",
        "cta": "💬 Comentarios",
        "instrumental": "🎌 Anime Épico",
        "activadores": ["🤯 Asombro", "🔍 Curiosidad"],
        "cialdini": ["🤝 Unidad"],
        "cliffhangers": ["🔓 Revelación"]
    },
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # MONETIZACIÓN / NEGOCIOS / DINERO
    # ═══════════════════════════════════════════════════════════════════════════════
    "💵 MONETIZACIÓN: Cómo Ganar Dinero": {
        "descripcion": "Para videos sobre monetización, ganar dinero online, side hustles",
        "hook": "🦋 Transformación",
        "estructura": "💢 PAS (Problema-Solución)",
        "arco": "📈 Ascenso Continuo (⬆️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "🦋 Transformación",
        "cta": "🔔 Suscripción",
        "instrumental": "🏔️ Épico/Inspiracional",
        "activadores": ["⏳ FOMO", "🤯 Asombro", "💸 Aversión Pérdida"],
        "cialdini": ["👥 Prueba Social", "🎓 Autoridad", "⚡ Escasez"],
        "cliffhangers": ["🔓 Revelación", "🎁 Promesa"]
    },
    "📊 CASO DE ESTUDIO: Mi Experiencia": {
        "descripcion": "Para mostrar tus resultados, caso de estudio, behind the scenes",
        "hook": "📖 Historia Personal",
        "estructura": "⭕ Story Circle (8 pasos)",
        "arco": "👸 Cenicienta (⬆️⬇️⬆️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "🦋 Transformación",
        "cta": "💬 Comentarios",
        "instrumental": "🏔️ Épico/Inspiracional",
        "activadores": ["🔍 Curiosidad", "🤯 Asombro", "❤️ Empatía"],
        "cialdini": ["😊 Simpatía", "🎓 Autoridad", "👥 Prueba Social"],
        "cliffhangers": ["🔓 Revelación", "⚠️ Peligro", "🎁 Promesa"]
    },
    "📈 TENDENCIA: Oportunidad de Negocio": {
        "descripcion": "Para presentar tendencias, oportunidades, nichos rentables",
        "hook": "⏰ Urgencia",
        "estructura": "📢 AIDA (Marketing)",
        "arco": "📈 Ascenso Continuo (⬆️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "⏰ Urgencia",
        "cta": "🔔 Suscripción",
        "instrumental": "⚡ Energía/Acción",
        "activadores": ["⏳ FOMO", "💸 Aversión Pérdida", "🔍 Curiosidad"],
        "cialdini": ["⚡ Escasez", "👥 Prueba Social"],
        "cliffhangers": ["🔓 Revelación", "🎁 Promesa"]
    },
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # TUTORIALES / EDUCACIÓN
    # ═══════════════════════════════════════════════════════════════════════════════
    "📚 TUTORIAL: Paso a Paso": {
        "descripcion": "Para enseñar algo: tutoriales, how-to, explicaciones",
        "hook": "🔍 Curiosidad",
        "estructura": "💢 PAS (Problema-Solución)",
        "arco": "🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "📚 How-To",
        "cta": "❤️ Likes/Saves",
        "instrumental": "🌙 Lo-Fi/Relajado",
        "activadores": ["🔍 Curiosidad", "🏆 Orgullo"],
        "cialdini": ["🎓 Autoridad", "🎁 Reciprocidad"],
        "cliffhangers": ["🎁 Promesa"]
    },
    "🚫 ERRORES: Lo Que NO Debes Hacer": {
        "descripcion": "Para videos de errores comunes, lo que evitar",
        "hook": "⚡ Controversia",
        "estructura": "💢 PAS (Problema-Solución)",
        "arco": "🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "⚠️ Negativo (+63% CTR)",
        "cta": "❤️ Likes/Saves",
        "instrumental": "🎭 Tensión/Drama",
        "activadores": ["💸 Aversión Pérdida", "😤 Ira", "🔍 Curiosidad"],
        "cialdini": ["🎓 Autoridad", "🎁 Reciprocidad"],
        "cliffhangers": ["⚠️ Peligro", "🔓 Revelación"]
    },
    "🤯 DATO CURIOSO: Sabías Que...": {
        "descripcion": "Para videos de curiosidades, datos interesantes, fun facts",
        "hook": "❓ Pregunta",
        "estructura": "🎭 3 Actos (Simple)",
        "arco": "📈 Ascenso Continuo (⬆️)",
        "duracion": "📱 Video 3 Min",
        "titulo": "🔍 Curiosity Gap",
        "cta": "📤 Compartir",
        "instrumental": "🔮 Misterio",
        "activadores": ["🤯 Asombro", "🔍 Curiosidad"],
        "cialdini": ["🎓 Autoridad"],
        "cliffhangers": ["🔓 Revelación", "🎁 Promesa"]
    },
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # HISTORIAS / STORYTIME
    # ═══════════════════════════════════════════════════════════════════════════════
    "😭 STORYTIME: Mi Historia": {
        "descripcion": "Para contar tu historia, transformación personal",
        "hook": "📖 Historia Personal",
        "estructura": "⭕ Story Circle (8 pasos)",
        "arco": "👸 Cenicienta (⬆️⬇️⬆️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "🦋 Transformación",
        "cta": "💬 Comentarios",
        "instrumental": "💔 Emotivo",
        "activadores": ["❤️ Empatía", "🤯 Asombro"],
        "cialdini": ["😊 Simpatía", "🤝 Unidad"],
        "cliffhangers": ["🔓 Revelación", "⚠️ Peligro", "🔀 Decisión"]
    },
    "🔥 DRAMA: Conflicto/Polémica": {
        "descripcion": "Para generar controversia y muchos comentarios",
        "hook": "⚡ Controversia",
        "estructura": "🎭 3 Actos (Simple)",
        "arco": "🪽 Ícaro (⬆️⬇️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "🔄 Contrarian",
        "cta": "💬 Comentarios",
        "instrumental": "🎭 Tensión/Drama",
        "activadores": ["😤 Ira", "🔍 Curiosidad", "🤯 Asombro"],
        "cialdini": ["🎓 Autoridad"],
        "cliffhangers": ["🔓 Revelación", "🔮 Misterio"]
    },
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # LARGOS / DOCUMENTALES
    # ═══════════════════════════════════════════════════════════════════════════════
    "🎬 DOCUMENTAL: Análisis Profundo (20-30 min)": {
        "descripcion": "Para videos de 20-30 minutos, análisis profundo",
        "hook": "🔍 Curiosidad",
        "estructura": "🐱 Save the Cat (15 beats)",
        "arco": "🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN",
        "duracion": "🎥 Video 30 Min",
        "titulo": "🔍 Curiosity Gap",
        "cta": "🔔 Suscripción",
        "instrumental": "🎭 Tensión/Drama",
        "activadores": ["🔍 Curiosidad", "🤯 Asombro", "😰 Ansiedad"],
        "cialdini": ["🎓 Autoridad", "👥 Prueba Social"],
        "cliffhangers": ["🔓 Revelación", "🔮 Misterio", "🎁 Promesa"]
    },
    "🎞️ ICEBERG: Completo (45 min)": {
        "descripcion": "Para icebergs completos, 5+ niveles de profundidad",
        "hook": "🔓 Secreto",
        "estructura": "🐱 Save the Cat (15 beats)",
        "arco": "📉 Tragedia (⬇️)",
        "duracion": "🎞️ Video 45 Min",
        "titulo": "🔍 Curiosity Gap",
        "cta": "🔔 Suscripción",
        "instrumental": "🔮 Misterio",
        "activadores": ["🔍 Curiosidad", "😰 Ansiedad", "🤯 Asombro"],
        "cialdini": ["🎓 Autoridad", "✅ Compromiso"],
        "cliffhangers": ["🔮 Misterio", "⚠️ Peligro", "🔓 Revelación"]
    },
    "🎬 WHAT IF ÉPICO (1 hora)": {
        "descripcion": "Para what if extensos con múltiples escenarios y consecuencias",
        "hook": "❓ Pregunta",
        "estructura": "⭕ Story Circle (8 pasos)",
        "arco": "👸 Cenicienta (⬆️⬇️⬆️)",
        "duracion": "🎬 Video 1 Hora",
        "titulo": "🔍 Curiosity Gap",
        "cta": "🔔 Suscripción",
        "instrumental": "🏔️ Épico/Inspiracional",
        "activadores": ["🔍 Curiosidad", "🤯 Asombro", "❤️ Empatía"],
        "cialdini": ["🎓 Autoridad", "🤝 Unidad", "✅ Compromiso"],
        "cliffhangers": ["🔓 Revelación", "🔀 Decisión", "🎁 Promesa"]
    },
    "🎥 DOCUMENTAL CINEMATOGRÁFICO (1 hora)": {
        "descripcion": "Para documentales estilo película, investigación profunda",
        "hook": "📖 Historia Personal",
        "estructura": "🐱 Save the Cat (15 beats)",
        "arco": "🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN",
        "duracion": "🎬 Video 1 Hora",
        "titulo": "🦋 Transformación",
        "cta": "🔔 Suscripción",
        "instrumental": "🎭 Tensión/Drama",
        "activadores": ["🔍 Curiosidad", "❤️ Empatía", "🤯 Asombro"],
        "cialdini": ["🎓 Autoridad", "👥 Prueba Social", "😊 Simpatía"],
        "cliffhangers": ["🔓 Revelación", "⚠️ Peligro", "🔮 Misterio"]
    },
    "🏆 ICEBERG LEGENDARIO (2 horas)": {
        "descripcion": "Para icebergs de 10+ niveles, contenido de culto",
        "hook": "🔓 Secreto",
        "estructura": "🐱 Save the Cat (15 beats)",
        "arco": "📉 Tragedia (⬇️)",
        "duracion": "🏆 Video 2 Horas (Documental Épico)",
        "titulo": "🔍 Curiosity Gap",
        "cta": "🔔 Suscripción",
        "instrumental": "👻 Terror",
        "activadores": ["🔍 Curiosidad", "😰 Ansiedad", "🤯 Asombro"],
        "cialdini": ["🎓 Autoridad", "✅ Compromiso", "🤝 Unidad"],
        "cliffhangers": ["🔮 Misterio", "⚠️ Peligro", "🔓 Revelación"]
    },
    "🎬 SAGA WHAT IF (2 horas)": {
        "descripcion": "Para sagas completas de what if con universos alternativos",
        "hook": "❓ Pregunta",
        "estructura": "⭕ Story Circle (8 pasos)",
        "arco": "👸 Cenicienta (⬆️⬇️⬆️)",
        "duracion": "🏆 Video 2 Horas (Documental Épico)",
        "titulo": "🦋 Transformación",
        "cta": "🔔 Suscripción",
        "instrumental": "🎌 Anime Épico",
        "activadores": ["🔍 Curiosidad", "🤯 Asombro", "❤️ Empatía", "🏆 Orgullo"],
        "cialdini": ["🤝 Unidad", "🎓 Autoridad", "✅ Compromiso"],
        "cliffhangers": ["🔓 Revelación", "🔀 Decisión", "🎁 Promesa", "🔮 Misterio"]
    },
    "😱 TERROR: Iceberg/Misterio": {
        "descripcion": "Para contenido de terror, misterios, icebergs cortos",
        "hook": "🔓 Secreto",
        "estructura": "🎭 3 Actos (Simple)",
        "arco": "📉 Tragedia (⬇️)",
        "duracion": "🎬 Video 15-20 Min",
        "titulo": "🔍 Curiosity Gap",
        "cta": "💬 Comentarios",
        "instrumental": "👻 Terror",
        "activadores": ["🔍 Curiosidad", "😰 Ansiedad"],
        "cialdini": ["🎓 Autoridad"],
        "cliffhangers": ["⚠️ Peligro", "🔮 Misterio", "🔓 Revelación"]
    },
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # ESPECIALES
    # ═══════════════════════════════════════════════════════════════════════════════
    "🏆 RANKING: Top X de Algo": {
        "descripcion": "Para rankings, tier lists, clasificaciones",
        "hook": "🔢 Número Específico",
        "estructura": "🎭 3 Actos (Simple)",
        "arco": "📈 Ascenso Continuo (⬆️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "📋 Número + Lista",
        "cta": "💬 Comentarios",
        "instrumental": "⚡ Energía/Acción",
        "activadores": ["🔍 Curiosidad", "😤 Ira", "🤯 Asombro"],
        "cialdini": ["🎓 Autoridad", "🤝 Unidad"],
        "cliffhangers": ["🔓 Revelación", "🎁 Promesa"]
    },
    "📰 NOTICIA: Actualidad/Reacción": {
        "descripcion": "Para reaccionar a noticias, eventos actuales",
        "hook": "⚡ Controversia",
        "estructura": "💢 PAS (Problema-Solución)",
        "arco": "🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN",
        "duracion": "📱 Video 3 Min",
        "titulo": "⚠️ Negativo (+63% CTR)",
        "cta": "💬 Comentarios",
        "instrumental": "🎭 Tensión/Drama",
        "activadores": ["😤 Ira", "🤯 Asombro", "⏳ FOMO"],
        "cialdini": ["👥 Prueba Social", "🎓 Autoridad"],
        "cliffhangers": ["🔓 Revelación"]
    },
    "🎮 GAMING: Review/Análisis": {
        "descripcion": "Para videos de videojuegos, reviews, gameplay",
        "hook": "🔍 Curiosidad",
        "estructura": "🎭 3 Actos (Simple)",
        "arco": "🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "🔍 Curiosity Gap",
        "cta": "💬 Comentarios",
        "instrumental": "⚡ Energía/Acción",
        "activadores": ["🔍 Curiosidad", "🤯 Asombro", "🏆 Orgullo"],
        "cialdini": ["🎓 Autoridad", "🤝 Unidad"],
        "cliffhangers": ["🔓 Revelación", "🎁 Promesa"]
    },
    "🧪 EXPERIMENTO: Probé X por Y Días": {
        "descripcion": "Para videos de retos, experimentos, pruebas",
        "hook": "📖 Historia Personal",
        "estructura": "⭕ Story Circle (8 pasos)",
        "arco": "👸 Cenicienta (⬆️⬇️⬆️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "🦋 Transformación",
        "cta": "💬 Comentarios",
        "instrumental": "🏔️ Épico/Inspiracional",
        "activadores": ["🔍 Curiosidad", "🤯 Asombro", "❤️ Empatía"],
        "cialdini": ["😊 Simpatía", "👥 Prueba Social"],
        "cliffhangers": ["🔓 Revelación", "⚠️ Peligro", "🎁 Promesa"]
    },
    "🤖 IA/TECH: Tutorial Herramienta": {
        "descripcion": "Para tutoriales de IA, herramientas, tecnología",
        "hook": "🦋 Transformación",
        "estructura": "💢 PAS (Problema-Solución)",
        "arco": "📈 Ascenso Continuo (⬆️)",
        "duracion": "📺 Video 8-10 Min (YouTube)",
        "titulo": "📚 How-To",
        "cta": "❤️ Likes/Saves",
        "instrumental": "🤖 Tech/Futurista",
        "activadores": ["🔍 Curiosidad", "⏳ FOMO", "🏆 Orgullo"],
        "cialdini": ["🎓 Autoridad", "🎁 Reciprocidad"],
        "cliffhangers": ["🎁 Promesa", "🔓 Revelación"]
    }
}


# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

class GuionViralAppV3:
    def __init__(self, root, embedded=False, parent_frame=None):
        """
        Args:
            root: Ventana principal o root de Tk
            embedded: Si está embebido en STUD.I.A ULTIMATE
            parent_frame: Frame padre si está embebido
        """
        self.root = root
        self.embedded = embedded
        self.parent_frame = parent_frame or root
        
        if not embedded:
            self.root.title("🎬 Generador de Guiones Virales v3.0 - Sistema de Bloques")
            self.root.geometry("1500x950")
            self.root.configure(bg='#0f0f1a')
        
        # Archivo de configuración
        self.config_file = os.path.join(os.path.expanduser('~'), '.guion_viral_config.json')
        
        # Variables originales
        self.activadores_vars = {}
        self.cialdini_vars = {}
        self.cliffhangers_vars = {}
        self.last_recommendations = ""  # Para el asistente
        
        # === NUEVAS VARIABLES v3.0 - Sistema de Bloques ===
        self.generacion_en_curso = False
        self.plan_actual = None  # PlanGuion
        self.bloques_generados = []  # Lista de BloqueGuion
        self.fase_actual = ""
        self.cancelar_generacion = False
        self.usar_bloques = tk.BooleanVar(value=True)
        self.mostrar_plan = tk.BooleanVar(value=True)
        
        # Crear interfaz
        self.create_interface()
        
        # Cargar configuración guardada (API key, etc.)
        self.load_saved_config()
    
    def get_api_key_from_config(self):
        """Obtiene la API key desde la config compartida si está disponible."""
        if not STANDALONE:
            provider = self.provider.get()
            if provider == "Claude":
                key = get_claude_key()
            elif "Ollama" in provider:
                # Ollama no necesita API key
                return "ollama_local"
            else:
                key = get_deepseek_key()
            if key:
                return key
        return self.api_key.get().strip()
    
    def enviar_a_prompts(self):
        """Envía el guion generado al módulo de prompts."""
        content = self.output.get('1.0', 'end-1c')
        if not content.strip():
            messagebox.showwarning("Aviso", "No hay guion para enviar")
            return
        
        if not STANDALONE:
            set_current_guion(content)
            shared_data.log_action("guiones", "enviar_a_prompts", f"{len(content)} caracteres")
            messagebox.showinfo("Enviado", "✅ Guion enviado al módulo de Prompts.\n\nVe a la pestaña Prompts para generar las imágenes.")
        
        # Callback externo si está definido
        if on_guion_completado:
            on_guion_completado(content)

    def mostrar_titulos_virales(self):
        """Genera y muestra títulos virales basados en el tema actual."""
        tema = self.tema.get().strip()
        if not tema:
            messagebox.showwarning("Aviso", "Por favor, introduce un TEMA primero para generar títulos.")
            return

        nicho = self.nicho.get().strip()
        titulos = generar_titulos_virales(tema, nicho, cantidad=10)

        resultado = f"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    📝 TÍTULOS VIRALES GENERADOS                                ║
╚═══════════════════════════════════════════════════════════════════════════════╝

Tema: {tema}
Nicho: {nicho if nicho else 'General'}

════════════════════════════════════════════════════════════════════════════════
"""
        for i, titulo_info in enumerate(titulos, 1):
            resultado += f"""
{i}. {titulo_info['titulo']}
   Fórmula: {titulo_info['formula']}
   Tipo: {titulo_info['tipo']} | Longitud: {titulo_info['longitud']} caracteres
"""

        resultado += """
════════════════════════════════════════════════════════════════════════════════
💡 TIPS PARA ELEGIR:
   • Elige títulos de 5-6 palabras (óptimo para YouTube)
   • Máximo 60 caracteres (YouTube corta después)
   • El sentimiento NEGATIVO genera +22% más vistas
   • Evita números (excepto extremos como "$1 vs $1,000,000")
════════════════════════════════════════════════════════════════════════════════
"""
        self.output.delete('1.0', 'end')
        self.output.insert('1.0', resultado)

    def load_saved_config(self):
        """Carga la configuración guardada (API key, modelo, etc.)."""
        try:
            # Primero intentar config compartida
            if not STANDALONE:
                claude_key = get_claude_key()
                deepseek_key = get_deepseek_key()
                if claude_key:
                    self.api_key.delete(0, 'end')
                    self.api_key.insert(0, claude_key)
                elif deepseek_key:
                    self.api_key.delete(0, 'end')
                    self.api_key.insert(0, deepseek_key)
                    self.provider.set("DeepSeek")
                return
            
            # Fallback a config local
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    cfg = json.load(f)
                    if cfg.get('api_key'):
                        self.api_key.delete(0, 'end')
                        self.api_key.insert(0, cfg['api_key'])
                    if cfg.get('provider'):
                        self.provider.set(cfg['provider'])
        except Exception as e:
            pass  # Si falla, simplemente no carga nada
    
    def save_config(self, event=None):
        """Guarda la configuración actual."""
        try:
            api_key = self.api_key.get().strip()
            # Cargar config existente para no perder datos
            existing_config = {}
            if os.path.exists(self.config_file):
                try:
                    with open(self.config_file, 'r') as f:
                        existing_config = json.load(f)
                except Exception as e:
                    logger.error(f"Error al cargar config existente: {e}")

            # Actualizar con nuevos valores
            if api_key:
                existing_config['api_key'] = api_key
                existing_config['provider'] = self.provider.get()
            
            with open(self.config_file, 'w') as f:
                json.dump(existing_config, f, indent=2)
        except Exception as e:
            pass  # Si falla, no pasa nada
    
    def save_assistant_config(self, event=None):
        """Guarda la configuración del asistente (dropdowns)."""
        try:
            # Cargar config existente
            existing_config = {}
            if os.path.exists(self.config_file):
                try:
                    with open(self.config_file, 'r') as f:
                        existing_config = json.load(f)
                except Exception as e:
                    logger.error(f"Error al cargar config del asistente: {e}")

            # Guardar valores del asistente usando .get() (CTkOptionMenu)
            existing_config['assistant'] = {
                'objetivo': self.assistant_objetivo.get(),
                'plataforma': self.assistant_plataforma_tipo.get(),
                'duracion': self.assistant_duracion.get(),
                'formato': self.assistant_formato.get(),
                'tono': self.assistant_tono.get(),
                'audiencia': self.assistant_audiencia.get(),
                'nicho': self.assistant_nicho.get(),
                'idioma': self.assistant_idioma.get()
            }

            with open(self.config_file, 'w') as f:
                json.dump(existing_config, f, indent=2)

            return True
        except Exception as e:
            logger.error(f"Error guardando config asistente: {e}")
            return False
    
    def load_assistant_config(self):
        """Carga la configuración guardada del asistente."""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    cfg = json.load(f)
                    if 'assistant' in cfg:
                        asst = cfg['assistant']
                        # Usar .set() para CTkOptionMenu
                        if 'objetivo' in asst and asst['objetivo']:
                            self.assistant_objetivo.set(asst['objetivo'])
                        if 'plataforma' in asst and asst['plataforma']:
                            self.assistant_plataforma_tipo.set(asst['plataforma'])
                        if 'duracion' in asst and asst['duracion']:
                            self.assistant_duracion.set(asst['duracion'])
                        if 'formato' in asst and asst['formato']:
                            self.assistant_formato.set(asst['formato'])
                        if 'tono' in asst and asst['tono']:
                            self.assistant_tono.set(asst['tono'])
                        if 'audiencia' in asst and asst['audiencia']:
                            self.assistant_audiencia.set(asst['audiencia'])
                        if 'nicho' in asst and asst['nicho']:
                            self.assistant_nicho.set(asst['nicho'])
                        if 'idioma' in asst and asst['idioma']:
                            self.assistant_idioma.set(asst['idioma'])
        except Exception as e:
            pass  # Si falla, usar valores por defecto
        
    def create_interface(self):
        """Crea la interfaz principal con CustomTkinter."""
        # Usar parent_frame si está embebido
        container = self.parent_frame if self.embedded else self.root

        # Configurar apariencia de CTk
        ctk.set_appearance_mode("dark")

        # Frame contenedor principal
        self.main_container = ctk.CTkFrame(container, fg_color=COLORS["bg_dark"])
        self.main_container.pack(fill='both', expand=True)

        # TabView moderno
        self.tabview = ctk.CTkTabview(
            self.main_container,
            fg_color=COLORS["bg_medium"],
            segmented_button_fg_color=COLORS["bg_card"],
            segmented_button_selected_color=COLORS["primary"],
            segmented_button_selected_hover_color=COLORS["primary_hover"],
            segmented_button_unselected_color=COLORS["bg_card"],
            segmented_button_unselected_hover_color=COLORS["bg_card_alt"],
            text_color=COLORS["text"],
            corner_radius=12
        )
        self.tabview.pack(fill='both', expand=True, padx=10, pady=10)

        # Crear pestañas - ASISTENTE PRIMERO (es el primer paso)
        self.tab_assistant = self.tabview.add("🚀 EMPEZAR AQUÍ")
        self.tab_generator = self.tabview.add("🎬 Generador")
        # REMOVIDO: Historial y Presets (no se usan)

        # Construir contenido de cada pestaña
        self.create_assistant_tab()   # 1. Asistente - configura todo
        self.create_generator_tab()   # 2. Generador - crea el guion
        
    def create_generator_tab(self):
        """Pestaña principal del generador - MODERNIZADA CTk."""
        # Scrollable frame moderno
        scrollable = ctk.CTkScrollableFrame(
            self.tab_generator,
            fg_color=COLORS["bg_dark"],
            scrollbar_button_color=COLORS["bg_card"],
            scrollbar_button_hover_color=COLORS["primary"]
        )
        scrollable.pack(fill='both', expand=True, padx=5, pady=5)

        main = ctk.CTkFrame(scrollable, fg_color="transparent")
        main.pack(fill='both', expand=True, padx=20, pady=20)

        # Título
        title = ctk.CTkLabel(
            main, text="🎬 GENERADOR DE GUIONES VIRALES",
            font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"),
            text_color=COLORS["primary"]
        )
        title.pack(pady=(0, 5))

        subtitle = ctk.CTkLabel(
            main, text="Escribe el tema y genera. Configuracion avanzada mas abajo.",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS["text_secondary"]
        )
        subtitle.pack(pady=(0, 15))

        # ═══════════════════════════════════════════════════════════════
        # BARRA DE ACCIONES RAPIDAS (lo que mas se usa)
        # ═══════════════════════════════════════════════════════════════
        quick_actions = ctk.CTkFrame(main, fg_color=COLORS["bg_card"], corner_radius=12)
        quick_actions.pack(fill='x', pady=(0, 15))

        quick_inner = ctk.CTkFrame(quick_actions, fg_color="transparent")
        quick_inner.pack(fill='x', padx=20, pady=15)

        # Tema rapido
        tema_frame = ctk.CTkFrame(quick_inner, fg_color="transparent")
        tema_frame.pack(fill='x', pady=(0, 10))

        ctk.CTkLabel(tema_frame, text="📌 Tema:",
                    font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                    text_color=COLORS["text"]).pack(side='left', padx=(0, 10))

        self.tema = ctk.CTkEntry(tema_frame, width=500,
                                 fg_color=COLORS["bg_input"], border_color=COLORS["primary"],
                                 border_width=2, text_color=COLORS["text"],
                                 placeholder_text="Ej: Los 5 errores que cometen todos los emprendedores",
                                 font=ctk.CTkFont(family="Segoe UI", size=12))
        self.tema.pack(side='left', fill='x', expand=True, padx=(0, 15))

        # Los 3 botones principales
        self.btn_generar = ctk.CTkButton(tema_frame, text="🚀 GENERAR GUION", command=self.generate,
                                        fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                                        text_color="white", font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                                        corner_radius=10, height=40, width=180)
        self.btn_generar.pack(side='left', padx=5)

        self.btn_copiar_prompt = ctk.CTkButton(tema_frame, text="📋 COPIAR PROMPT", command=self.copiar_prompt_completo,
                                              fg_color=COLORS["warning"], hover_color="#d97706",
                                              text_color=COLORS["bg_dark"], font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                                              corner_radius=10, height=40, width=150)
        self.btn_copiar_prompt.pack(side='left', padx=5)

        ctk.CTkButton(tema_frame, text="💾 GUARDAR", command=self.save_output,
                     fg_color=COLORS["success"], hover_color="#16a34a",
                     text_color="white", font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                     corner_radius=10, height=40, width=120).pack(side='left', padx=5)

        # Botones secundarios en fila aparte
        secondary_btns = ctk.CTkFrame(quick_inner, fg_color="transparent")
        secondary_btns.pack(fill='x')

        self.btn_continuar = ctk.CTkButton(secondary_btns, text="▶️ Continuar", command=self.continuar_generacion,
                                          fg_color=COLORS["bg_card_alt"], hover_color=COLORS["success"],
                                          text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11),
                                          corner_radius=8, height=32, width=100, state='disabled')
        self.btn_continuar.pack(side='left', padx=(0, 5))

        self.btn_cancelar = ctk.CTkButton(secondary_btns, text="⏹️ Cancelar", command=self.cancelar_gen,
                                         fg_color=COLORS["bg_card_alt"], hover_color=COLORS["error"],
                                         text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11),
                                         corner_radius=8, height=32, width=100, state='disabled')
        self.btn_cancelar.pack(side='left', padx=5)

        ctk.CTkButton(secondary_btns, text="📋 Copiar Output", command=self.copy_output,
                     fg_color=COLORS["bg_card_alt"], hover_color=COLORS["bg_card"],
                     text_color=COLORS["text_muted"], font=ctk.CTkFont(family="Segoe UI", size=10),
                     corner_radius=6, height=32, width=100).pack(side='left', padx=5)

        ctk.CTkLabel(secondary_btns, text="Sin API = copia el prompt a Claude.ai",
                    font=ctk.CTkFont(family="Segoe UI", size=10),
                    text_color=COLORS["text_muted"]).pack(side='right')

        # ═══════════════════════════════════════════════════════════════
        # OUTPUT (justo despues de acciones)
        # ═══════════════════════════════════════════════════════════════
        ctk.CTkLabel(main, text="📄 OUTPUT:",
                    font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                    text_color=COLORS["primary"]).pack(anchor='w', pady=(10, 5))

        self.output = ctk.CTkTextbox(main, width=800, height=350,
                                    fg_color=COLORS["bg_input"], border_color=COLORS["bg_card"],
                                    text_color="#00ff00", font=ctk.CTkFont(family="Consolas", size=11),
                                    corner_radius=10, border_width=1)
        self.output.pack(fill='both', expand=True)
        self.output.insert('1.0', self.get_welcome_message())

        # ═══════════════════════════════════════════════════════════════
        # CONFIGURACION AVANZADA (colapsable)
        # ═══════════════════════════════════════════════════════════════
        config_header = ctk.CTkFrame(main, fg_color="transparent")
        config_header.pack(fill='x', pady=(20, 10))

        ctk.CTkLabel(config_header, text="⚙️ CONFIGURACION AVANZADA",
                    font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                    text_color=COLORS["text_secondary"]).pack(side='left')

        ctk.CTkLabel(config_header, text="(opcional - el sistema usa valores por defecto inteligentes)",
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text_muted"]).pack(side='left', padx=10)

        # Frame principal con columnas
        cols_frame = ctk.CTkFrame(main, fg_color="transparent")
        cols_frame.pack(fill='x')
        
        # ═══════════════════════════════════════════════════════════════
        # COLUMNA 1: Configuración Básica
        # ═══════════════════════════════════════════════════════════════
        col1 = ctk.CTkFrame(cols_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        col1.pack(side='left', fill='both', expand=True, padx=10, pady=5)

        col1_inner = ctk.CTkFrame(col1, fg_color="transparent")
        col1_inner.pack(fill='both', expand=True, padx=15, pady=15)

        ctk.CTkLabel(col1_inner, text="⚙️ CONFIGURACIÓN BÁSICA",
                    font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                    text_color=COLORS["primary"]).pack(anchor='w', pady=(0, 15))

        # API Key
        ctk.CTkLabel(col1_inner, text="🔑 API Key (opcional):",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text"]).pack(anchor='w')
        self.api_key = ctk.CTkEntry(col1_inner, width=300, show='*',
                                   fg_color=COLORS["bg_input"], border_color=COLORS["bg_card_alt"],
                                   text_color=COLORS["text"], placeholder_text="sk-...")
        self.api_key.pack(fill='x', pady=(0, 5))
        self.api_key.bind('<FocusOut>', self.save_config)
        self.api_key.bind('<Return>', self.save_config)
        ctk.CTkLabel(col1_inner, text="Sin API = genera prompt para copiar | ✅ Se guarda automáticamente",
                    font=ctk.CTkFont(family="Segoe UI", size=10),
                    text_color=COLORS["text_muted"]).pack(anchor='w', pady=(0, 10))

        # Provider
        ctk.CTkLabel(col1_inner, text="🤖 Modelo de IA:",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text"]).pack(anchor='w')
        self.provider = ctk.CTkOptionMenu(col1_inner, values=["Claude", "DeepSeek", "Ollama (Local)"],
                                         fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
                                         button_hover_color=COLORS["primary_hover"],
                                         dropdown_fg_color=COLORS["bg_card"],
                                         dropdown_hover_color=COLORS["bg_card_alt"],
                                         text_color=COLORS["text"])
        self.provider.set("Claude")
        self.provider.pack(fill='x', pady=(0, 10))
        self.provider.configure(command=lambda x: self.save_config())

        # (Tema ya esta en la barra de acciones rapidas arriba)

        # Nicho (mismo que en Empezar Aquí)
        ctk.CTkLabel(col1_inner, text="🎯 Nicho:",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text"]).pack(anchor='w')
        self.nicho = ctk.CTkOptionMenu(col1_inner, width=300, values=[
            "⚽ Deportes/Fútbol", "🎮 Gaming", "💻 Tecnología", "📈 Finanzas",
            "🎬 Entretenimiento", "📚 Educación", "🍳 Lifestyle", "💪 Fitness",
            "🎵 Música", "🛒 Ecommerce", "🍽️ Cocina", "✈️ Viajes", "🎥 Cine/Series",
            "🔬 Ciencia", "📜 Historia", "👗 Moda/Belleza", "🚗 Automóviles",
            "🐾 Mascotas", "🛠️ DIY", "💰 Cripto", "🏠 Inmobiliaria",
            "💼 Negocios", "🌟 Motivación", "🔧 Otro"
        ], fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
           button_hover_color=COLORS["primary_hover"], dropdown_fg_color=COLORS["bg_card"],
           dropdown_hover_color=COLORS["bg_card_alt"], text_color=COLORS["text"])
        self.nicho.set("🎬 Entretenimiento")
        self.nicho.pack(fill='x', pady=(0, 10))

        # Tono (mismo que en Empezar Aquí)
        ctk.CTkLabel(col1_inner, text="🎭 Tono:",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text"]).pack(anchor='w')
        self.tono = ctk.CTkOptionMenu(col1_inner, width=300, values=[
            "😎 Conversacional", "🔥 Energético", "🎭 Dramático", "📚 Profesional",
            "😄 Humorístico", "💪 Motivacional", "🌟 Inspiracional", "⚡ Urgente",
            "💝 Íntimo/Personal", "😏 Sarcástico", "📖 Storytelling", "🔥 Polémico",
            "🕰️ Nostálgico", "🎓 Educativo", "🔮 Misterioso"
        ], fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
           button_hover_color=COLORS["primary_hover"], dropdown_fg_color=COLORS["bg_card"],
           dropdown_hover_color=COLORS["bg_card_alt"], text_color=COLORS["text"])
        self.tono.set("😎 Conversacional")
        self.tono.pack(fill='x', pady=(0, 10))

        # Guion bruto
        ctk.CTkLabel(col1_inner, text="📄 Guion bruto (opcional):",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text"]).pack(anchor='w')
        self.guion_bruto = ctk.CTkTextbox(col1_inner, width=300, height=80,
                                         fg_color=COLORS["bg_input"], border_color=COLORS["bg_card_alt"],
                                         text_color=COLORS["text"], corner_radius=8)
        self.guion_bruto.pack(fill='x', pady=(0, 5))

        # Botón para analizar guion bruto
        ctk.CTkButton(col1_inner, text="📖 ANALIZAR GUION BRUTO",
                     command=self.analizar_guion_bruto,
                     fg_color=COLORS["bg_card_alt"], hover_color=COLORS["primary"],
                     text_color=COLORS["text"], corner_radius=8,
                     font=ctk.CTkFont(family="Segoe UI", size=11)).pack(anchor='w', pady=(0, 5))
        ctk.CTkLabel(col1_inner, text="Analiza el guion y rellena Tema, Nicho y Tono",
                    font=ctk.CTkFont(family="Segoe UI", size=10),
                    text_color=COLORS["text_muted"]).pack(anchor='w', pady=(0, 10))
        
        # ═══════════════════════════════════════════════════════════════
        # COLUMNA 2: Elementos Narrativos
        # ═══════════════════════════════════════════════════════════════
        col2 = ctk.CTkFrame(cols_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        col2.pack(side='left', fill='both', expand=True, padx=10, pady=5)

        col2_inner = ctk.CTkFrame(col2, fg_color="transparent")
        col2_inner.pack(fill='both', expand=True, padx=15, pady=15)

        ctk.CTkLabel(col2_inner, text="📐 ELEMENTOS NARRATIVOS",
                    font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                    text_color=COLORS["primary"]).pack(anchor='w', pady=(0, 15))

        # Hook
        ctk.CTkLabel(col2_inner, text="🔍 Tipo de Hook:",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text"]).pack(anchor='w')
        self.hook = ctk.CTkOptionMenu(col2_inner, values=list(HOOKS.keys()),
                                     fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
                                     button_hover_color=COLORS["primary_hover"],
                                     dropdown_fg_color=COLORS["bg_card"],
                                     dropdown_hover_color=COLORS["bg_card_alt"],
                                     text_color=COLORS["text"], dynamic_resizing=False, width=280)
        self.hook.set("🔍 Curiosidad")
        self.hook.pack(fill='x', pady=(0, 2))
        self.hook_desc = ctk.CTkLabel(col2_inner, text="", font=ctk.CTkFont(family="Segoe UI", size=10),
                                     text_color=COLORS["text_secondary"], wraplength=280)
        self.hook_desc.pack(anchor='w', pady=(0, 8))
        self.hook.configure(command=lambda x: self.update_hook_desc())
        self.update_hook_desc()

        # Estructura
        ctk.CTkLabel(col2_inner, text="📐 Estructura:",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text"]).pack(anchor='w')
        self.estructura = ctk.CTkOptionMenu(col2_inner, values=list(ESTRUCTURAS.keys()),
                                           fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
                                           button_hover_color=COLORS["primary_hover"],
                                           dropdown_fg_color=COLORS["bg_card"],
                                           dropdown_hover_color=COLORS["bg_card_alt"],
                                           text_color=COLORS["text"], dynamic_resizing=False, width=280)
        self.estructura.set("🎭 3 Actos (Simple)")
        self.estructura.pack(fill='x', pady=(0, 2))
        self.estructura_desc = ctk.CTkLabel(col2_inner, text="", font=ctk.CTkFont(family="Segoe UI", size=10),
                                           text_color=COLORS["text_secondary"], wraplength=280)
        self.estructura_desc.pack(anchor='w', pady=(0, 8))
        self.estructura.configure(command=lambda x: self.update_estructura_desc())
        self.update_estructura_desc()

        # Arco
        ctk.CTkLabel(col2_inner, text="📈 Arco Emocional:",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text"]).pack(anchor='w')
        self.arco = ctk.CTkOptionMenu(col2_inner, values=list(ARCOS.keys()),
                                     fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
                                     button_hover_color=COLORS["primary_hover"],
                                     dropdown_fg_color=COLORS["bg_card"],
                                     dropdown_hover_color=COLORS["bg_card_alt"],
                                     text_color=COLORS["text"], dynamic_resizing=False, width=280)
        self.arco.set("🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN")
        self.arco.pack(fill='x', pady=(0, 2))
        self.arco_desc = ctk.CTkLabel(col2_inner, text="", font=ctk.CTkFont(family="Segoe UI", size=10),
                                     text_color=COLORS["text_secondary"], wraplength=280)
        self.arco_desc.pack(anchor='w', pady=(0, 8))
        self.arco.configure(command=lambda x: self.update_arco_desc())
        self.update_arco_desc()

        # Duración
        ctk.CTkLabel(col2_inner, text="⏱️ Duración:",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text"]).pack(anchor='w')
        self.duracion = ctk.CTkOptionMenu(col2_inner, values=list(DURACIONES.keys()),
                                         fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
                                         button_hover_color=COLORS["primary_hover"],
                                         dropdown_fg_color=COLORS["bg_card"],
                                         dropdown_hover_color=COLORS["bg_card_alt"],
                                         text_color=COLORS["text"], dynamic_resizing=False, width=280)
        self.duracion.set("📺 Video 8-10 Min (YouTube)")
        self.duracion.pack(fill='x', pady=(0, 2))
        self.duracion_desc = ctk.CTkLabel(col2_inner, text="", font=ctk.CTkFont(family="Segoe UI", size=10),
                                         text_color=COLORS["text_secondary"], wraplength=280)
        self.duracion_desc.pack(anchor='w', pady=(0, 8))
        self.duracion.configure(command=lambda x: self.update_duracion_desc())
        self.update_duracion_desc()

        # Título
        ctk.CTkLabel(col2_inner, text="📝 Fórmula de Título:",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text"]).pack(anchor='w')
        self.titulo = ctk.CTkOptionMenu(col2_inner, values=list(TITULOS.keys()),
                                       fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
                                       button_hover_color=COLORS["primary_hover"],
                                       dropdown_fg_color=COLORS["bg_card"],
                                       dropdown_hover_color=COLORS["bg_card_alt"],
                                       text_color=COLORS["text"], dynamic_resizing=False, width=280)
        self.titulo.set("🔍 Curiosity Gap")
        self.titulo.pack(fill='x', pady=(0, 10))

        # CTA
        ctk.CTkLabel(col2_inner, text="📢 Call-to-Action:",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text"]).pack(anchor='w')
        self.cta = ctk.CTkOptionMenu(col2_inner, values=list(CTAS.keys()),
                                    fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
                                    button_hover_color=COLORS["primary_hover"],
                                    dropdown_fg_color=COLORS["bg_card"],
                                    dropdown_hover_color=COLORS["bg_card_alt"],
                                    text_color=COLORS["text"], dynamic_resizing=False, width=280)
        self.cta.set("💬 Comentarios")
        self.cta.pack(fill='x', pady=(0, 10))

        # Instrumental
        ctk.CTkLabel(col2_inner, text="🎵 Música:",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text"]).pack(anchor='w')
        self.instrumental = ctk.CTkOptionMenu(col2_inner, values=list(INSTRUMENTALES.keys()),
                                             fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
                                             button_hover_color=COLORS["primary_hover"],
                                             dropdown_fg_color=COLORS["bg_card"],
                                             dropdown_hover_color=COLORS["bg_card_alt"],
                                             text_color=COLORS["text"], dynamic_resizing=False, width=280)
        self.instrumental.set("🎭 Tensión/Drama")
        self.instrumental.pack(fill='x', pady=(0, 10))
        
        # ═══════════════════════════════════════════════════════════════
        # SISTEMAS AVANZADOS (dentro de col2)
        # ═══════════════════════════════════════════════════════════════

        # Separador visual
        sep_frame = ctk.CTkFrame(col2_inner, fg_color=COLORS["bg_card_alt"], height=2)
        sep_frame.pack(fill='x', pady=10)

        ctk.CTkLabel(col2_inner, text="🧠 SISTEMAS AVANZADOS",
                    font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                    text_color=COLORS["warning"]).pack(anchor='w', pady=(5, 10))

        # Ángulo único
        ctk.CTkLabel(col2_inner, text="🎯 Ángulo Único:",
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text"]).pack(anchor='w')
        angulos_list = ["🔄 Automático (según tema)"] + list(ANGULOS_UNICOS.keys())
        self.angulo = ctk.CTkOptionMenu(col2_inner, values=angulos_list,
                                       fg_color=COLORS["bg_input"], button_color=COLORS["warning"],
                                       button_hover_color=COLORS["primary"],
                                       dropdown_fg_color=COLORS["bg_card"],
                                       dropdown_hover_color=COLORS["bg_card_alt"],
                                       text_color=COLORS["text"], dynamic_resizing=False, width=280)
        self.angulo.set("🔄 Automático (según tema)")
        self.angulo.pack(fill='x', pady=(0, 2))
        self.angulo_desc = ctk.CTkLabel(col2_inner, text="Sistema anti-saturación: diferencia tu contenido",
                                       font=ctk.CTkFont(family="Segoe UI", size=10),
                                       text_color=COLORS["text_secondary"], wraplength=280)
        self.angulo_desc.pack(anchor='w', pady=(0, 8))
        self.angulo.configure(command=lambda x: self.update_angulo_desc())

        # Curva Neuroquímica
        ctk.CTkLabel(col2_inner, text="🧪 Curva Neuroquímica:",
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text"]).pack(anchor='w')
        curvas_list = ["🔄 Automática (según duración)"] + list(CURVAS_NEUROQUIMICAS.keys())
        self.curva_neuro = ctk.CTkOptionMenu(col2_inner, values=curvas_list,
                                            fg_color=COLORS["bg_input"], button_color=COLORS["warning"],
                                            button_hover_color=COLORS["primary"],
                                            dropdown_fg_color=COLORS["bg_card"],
                                            dropdown_hover_color=COLORS["bg_card_alt"],
                                            text_color=COLORS["text"], dynamic_resizing=False, width=280)
        self.curva_neuro.set("🔄 Automática (según duración)")
        self.curva_neuro.pack(fill='x', pady=(0, 2))
        self.curva_desc = ctk.CTkLabel(col2_inner, text="Secuencia de dopamina→cortisol→oxitocina→endorfinas",
                                      font=ctk.CTkFont(family="Segoe UI", size=10),
                                      text_color=COLORS["text_secondary"], wraplength=280)
        self.curva_desc.pack(anchor='w', pady=(0, 8))
        self.curva_neuro.configure(command=lambda x: self.update_curva_desc())

        # Dual Story
        ctk.CTkLabel(col2_inner, text="🎭 Dual Story:",
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text"]).pack(anchor='w')
        dual_list = ["❌ Desactivado"] + list(DUAL_STORY_TEMPLATES.keys())
        self.dual_story = ctk.CTkOptionMenu(col2_inner, values=dual_list,
                                           fg_color=COLORS["bg_input"], button_color=COLORS["warning"],
                                           button_hover_color=COLORS["primary"],
                                           dropdown_fg_color=COLORS["bg_card"],
                                           dropdown_hover_color=COLORS["bg_card_alt"],
                                           text_color=COLORS["text"], dynamic_resizing=False, width=280)
        self.dual_story.set("❌ Desactivado")
        self.dual_story.pack(fill='x', pady=(0, 2))
        self.dual_desc = ctk.CTkLabel(col2_inner, text="Historia superficial + historia oculta (técnica Hitchcock)",
                                     font=ctk.CTkFont(family="Segoe UI", size=10),
                                     text_color=COLORS["text_secondary"], wraplength=280)
        self.dual_desc.pack(anchor='w', pady=(0, 8))
        self.dual_story.configure(command=lambda x: self.update_dual_desc())

        # Checkboxes avanzados
        self.acidez_frontal = tk.BooleanVar(value=True)
        ctk.CTkCheckBox(col2_inner, text="🔥 Acidez Frontal (controversia en hook)",
                       variable=self.acidez_frontal,
                       fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                       text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11)).pack(anchor='w', pady=2)

        self.authenticity = tk.BooleanVar(value=True)
        ctk.CTkCheckBox(col2_inner, text="✨ Markers de Autenticidad",
                       variable=self.authenticity,
                       fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                       text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11)).pack(anchor='w', pady=2)

        self.variable_rewards = tk.BooleanVar(value=True)
        ctk.CTkCheckBox(col2_inner, text="🎰 Variable Rewards (Tribe/Hunt/Self)",
                       variable=self.variable_rewards,
                       fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                       text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11)).pack(anchor='w', pady=2)

        self.peak_end = tk.BooleanVar(value=True)
        ctk.CTkCheckBox(col2_inner, text="📈 Peak-End Optimization",
                       variable=self.peak_end,
                       fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                       text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11)).pack(anchor='w', pady=2)
        
        # ═══════════════════════════════════════════════════════════════
        # COLUMNA 3: Activadores
        # ═══════════════════════════════════════════════════════════════
        col3 = ctk.CTkFrame(cols_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        col3.pack(side='left', fill='both', expand=True, padx=10, pady=5)

        col3_inner = ctk.CTkFrame(col3, fg_color="transparent")
        col3_inner.pack(fill='both', expand=True, padx=15, pady=15)

        ctk.CTkLabel(col3_inner, text="❤️ ACTIVADORES EMOCIONALES",
                    font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                    text_color=COLORS["primary"]).pack(anchor='w', pady=(0, 5))
        ctk.CTkLabel(col3_inner, text="Selecciona 2-3 para mejor resultado",
                    font=ctk.CTkFont(family="Segoe UI", size=10),
                    text_color=COLORS["text_muted"]).pack(anchor='w', pady=(0, 10))

        for name, data in ACTIVADORES.items():
            frame = ctk.CTkFrame(col3_inner, fg_color="transparent")
            frame.pack(fill='x', pady=2)
            var = tk.BooleanVar(value=name in ["🔍 Curiosidad", "🤯 Asombro"])
            self.activadores_vars[name] = var
            cb = ctk.CTkCheckBox(frame, text=name, variable=var,
                                fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                                text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11))
            cb.pack(side='left')
            ctk.CTkLabel(frame, text=data['nivel'], font=ctk.CTkFont(family="Segoe UI", size=10),
                        text_color=COLORS["text_muted"]).pack(side='right')

        # Cialdini
        ctk.CTkLabel(col3_inner, text="🧠 PRINCIPIOS CIALDINI",
                    font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                    text_color=COLORS["primary"]).pack(anchor='w', pady=(15, 5))
        ctk.CTkLabel(col3_inner, text="Técnicas de persuasión científicas",
                    font=ctk.CTkFont(family="Segoe UI", size=10),
                    text_color=COLORS["text_muted"]).pack(anchor='w', pady=(0, 10))

        for name, data in CIALDINI.items():
            frame = ctk.CTkFrame(col3_inner, fg_color="transparent")
            frame.pack(fill='x', pady=2)
            var = tk.BooleanVar(value=name in ["👥 Prueba Social", "🎓 Autoridad"])
            self.cialdini_vars[name] = var
            cb = ctk.CTkCheckBox(frame, text=name, variable=var,
                                fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                                text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11))
            cb.pack(side='left')

        # ═══════════════════════════════════════════════════════════════
        # COLUMNA 4: Cliffhangers
        # ═══════════════════════════════════════════════════════════════
        col4 = ctk.CTkFrame(cols_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        col4.pack(side='left', fill='both', expand=True, padx=10, pady=5)

        col4_inner = ctk.CTkFrame(col4, fg_color="transparent")
        col4_inner.pack(fill='both', expand=True, padx=15, pady=15)

        ctk.CTkLabel(col4_inner, text="🎯 CLIFFHANGERS",
                    font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                    text_color=COLORS["primary"]).pack(anchor='w', pady=(0, 5))
        ctk.CTkLabel(col4_inner, text="Mantienen la atención durante el video",
                    font=ctk.CTkFont(family="Segoe UI", size=10),
                    text_color=COLORS["text_muted"]).pack(anchor='w', pady=(0, 10))

        for name, data in CLIFFHANGERS.items():
            var = tk.BooleanVar(value=name in ["🔓 Revelación", "🎁 Promesa"])
            self.cliffhangers_vars[name] = var
            cb = ctk.CTkCheckBox(col4_inner, text=name, variable=var,
                                fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                                text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11))
            cb.pack(anchor='w', pady=2)
            ctk.CTkLabel(col4_inner, text=f"   {data['ejemplo']}",
                        font=ctk.CTkFont(family="Segoe UI", size=10),
                        text_color=COLORS["text_muted"], wraplength=200).pack(anchor='w')
        
        # ═══════════════════════════════════════════════════════════════
        # SISTEMA DE BLOQUES v3.0
        # ═══════════════════════════════════════════════════════════════
        bloques_frame = ctk.CTkFrame(main, fg_color=COLORS["bg_card"], corner_radius=10)
        bloques_frame.pack(fill='x', pady=(15, 5), padx=5)

        bloques_inner = ctk.CTkFrame(bloques_frame, fg_color="transparent")
        bloques_inner.pack(fill='x', padx=15, pady=10)

        ctk.CTkLabel(bloques_inner, text="🧱 SISTEMA DE BLOQUES v3.0:",
                    font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                    text_color=COLORS["primary"]).pack(side='left', padx=(0, 15))

        cb_bloques = ctk.CTkCheckBox(bloques_inner, text="Usar sistema de bloques (>800 palabras)",
                                    variable=self.usar_bloques,
                                    fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                                    text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11))
        cb_bloques.pack(side='left', padx=5)

        cb_plan = ctk.CTkCheckBox(bloques_inner, text="Mostrar plan antes de generar",
                                 variable=self.mostrar_plan,
                                 fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                                 text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11))
        cb_plan.pack(side='left', padx=15)

        ctk.CTkLabel(bloques_inner, text="(Para guiones largos: genera por partes con memoria)",
                    font=ctk.CTkFont(family="Segoe UI", size=10, slant="italic"),
                    text_color=COLORS["text_muted"]).pack(side='left', padx=10)

        # (Botones y output ya estan arriba en la seccion de acciones rapidas)
    
    def create_assistant_tab(self):
        """Pestaña del Asistente IA que recomienda configuración - MODERNIZADA CTk."""
        # Scrollable frame moderno
        scrollable = ctk.CTkScrollableFrame(
            self.tab_assistant,
            fg_color=COLORS["bg_dark"],
            scrollbar_button_color=COLORS["bg_card"],
            scrollbar_button_hover_color=COLORS["primary"]
        )
        scrollable.pack(fill='both', expand=True, padx=5, pady=5)

        main = ctk.CTkFrame(scrollable, fg_color="transparent")
        main.pack(fill='both', expand=True, padx=30, pady=20)

        # Título
        ctk.CTkLabel(main, text="🧙 ASISTENTE DE CONFIGURACIÓN",
                    font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
                    text_color=COLORS["primary"]).pack(pady=(0, 5))
        ctk.CTkLabel(main, text="El PRIMER PASO: describe tu video y te configuro todo automáticamente",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text_secondary"]).pack(pady=(0, 20))

        # Frame principal con dos columnas
        content = ctk.CTkFrame(main, fg_color="transparent")
        content.pack(fill='both', expand=True)

        # Columna izquierda - Input
        left_col = ctk.CTkFrame(content, fg_color="transparent")
        left_col.pack(side='left', fill='both', expand=True, padx=(0, 15))

        # Card de input
        input_card = ctk.CTkFrame(left_col, fg_color=COLORS["bg_card"], corner_radius=12)
        input_card.pack(fill='x', pady=5)

        input_inner = ctk.CTkFrame(input_card, fg_color="transparent")
        input_inner.pack(fill='x', padx=20, pady=20)

        # ═══════════════════════════════════════════════════════════════
        # PASO 1: DESCRIBE TU IDEA
        # ═══════════════════════════════════════════════════════════════
        header1 = ctk.CTkFrame(input_inner, fg_color="transparent")
        header1.pack(fill='x', pady=(0, 10))

        ctk.CTkLabel(header1, text=" 1 ", fg_color=COLORS["primary"],
                    font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                    text_color="white", corner_radius=4, width=30).pack(side='left')
        ctk.CTkLabel(header1, text="DESCRIBE TU IDEA",
                    font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                    text_color=COLORS["primary"]).pack(side='left', padx=10)

        ctk.CTkLabel(input_inner, text="¿De qué trata tu video? Sé específico:",
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text_secondary"]).pack(anchor='w')
        self.assistant_idea = ctk.CTkTextbox(input_inner, width=400, height=80,
                                            fg_color=COLORS["bg_input"], border_color=COLORS["bg_card_alt"],
                                            text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11),
                                            corner_radius=8)
        self.assistant_idea.pack(fill='x', pady=5)
        self.assistant_idea.insert('1.0', 'Ej: Por qué el Madrid gana tantas Champions')
        
        # ═══════════════════════════════════════════════════════════════
        # PASO 2: CONFIGURA
        # ═══════════════════════════════════════════════════════════════
        header2 = ctk.CTkFrame(input_inner, fg_color="transparent")
        header2.pack(fill='x', pady=(15, 10))

        ctk.CTkLabel(header2, text=" 2 ", fg_color=COLORS["success"],
                    font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                    text_color="white", corner_radius=4, width=30).pack(side='left')
        ctk.CTkLabel(header2, text="CONFIGURA TU VIDEO",
                    font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                    text_color=COLORS["success"]).pack(side='left', padx=10)

        # Grid de configuración
        config_grid = ctk.CTkFrame(input_inner, fg_color="transparent")
        config_grid.pack(fill='x', pady=5)

        # Fila 1: Objetivo + Plataforma
        row1 = ctk.CTkFrame(config_grid, fg_color="transparent")
        row1.pack(fill='x', pady=3)

        ctk.CTkLabel(row1, text="Objetivo:", width=80,
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text_secondary"]).pack(side='left')
        self.assistant_objetivo = ctk.CTkOptionMenu(row1, width=220, values=[
            "💰 VENDER - Producto/servicio",
            "📚 EDUCAR - Tutorial, how-to",
            "🎭 ENTRETENER - Views, viral",
            "🔥 DEBATIR - Comentarios",
            "👥 COMUNIDAD - Suscriptores",
            "😱 IMPACTAR - Asombrar"
        ], fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
           button_hover_color=COLORS["primary_hover"], dropdown_fg_color=COLORS["bg_card"],
           text_color=COLORS["text"], dynamic_resizing=False)
        self.assistant_objetivo.pack(side='left', padx=(5, 15))
        self.assistant_objetivo.set("🎭 ENTRETENER - Views, viral")

        ctk.CTkLabel(row1, text="Plataforma:",
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text_secondary"]).pack(side='left')
        self.assistant_plataforma_tipo = ctk.CTkOptionMenu(row1, width=160, values=[
            "📱 YouTube Shorts", "📱 TikTok", "📱 Instagram Reels",
            "📺 YouTube Largo", "🎬 Documental"
        ], fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
           button_hover_color=COLORS["primary_hover"], dropdown_fg_color=COLORS["bg_card"],
           text_color=COLORS["text"], dynamic_resizing=False)
        self.assistant_plataforma_tipo.pack(side='left', padx=5)
        self.assistant_plataforma_tipo.set("📺 YouTube Largo")

        # Fila 2: Duración + Formato
        row2 = ctk.CTkFrame(config_grid, fg_color="transparent")
        row2.pack(fill='x', pady=3)

        ctk.CTkLabel(row2, text="Duración:", width=80,
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text_secondary"]).pack(side='left')
        self.assistant_duracion = ctk.CTkOptionMenu(row2, width=280, values=list(DURACIONES.keys()),
           fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
           button_hover_color=COLORS["primary_hover"], dropdown_fg_color=COLORS["bg_card"],
           text_color=COLORS["text"], dynamic_resizing=False)
        self.assistant_duracion.pack(side='left', padx=(5, 15))
        self.assistant_duracion.set("📺 Video 8-10 Min (YouTube)")

        ctk.CTkLabel(row2, text="Formato:",
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text_secondary"]).pack(side='left')
        self.assistant_formato = ctk.CTkOptionMenu(row2, width=150, values=[
            "📺 Horizontal 16:9", "📱 Vertical 9:16"
        ], fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
           button_hover_color=COLORS["primary_hover"], dropdown_fg_color=COLORS["bg_card"],
           text_color=COLORS["text"], dynamic_resizing=False)
        self.assistant_formato.pack(side='left', padx=5)
        self.assistant_formato.set("📺 Horizontal 16:9")

        # Fila 3: Tono + Audiencia
        row3 = ctk.CTkFrame(config_grid, fg_color="transparent")
        row3.pack(fill='x', pady=3)

        ctk.CTkLabel(row3, text="Tono:", width=80,
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text_secondary"]).pack(side='left')
        self.assistant_tono = ctk.CTkOptionMenu(row3, width=200, values=[
            "😎 Conversacional", "🔥 Energético", "🎭 Dramático", "📚 Profesional",
            "😄 Humorístico", "💪 Motivacional", "🌟 Inspiracional", "⚡ Urgente",
            "💝 Íntimo/Personal", "😏 Sarcástico", "📖 Storytelling", "🔥 Polémico",
            "🕰️ Nostálgico", "🎓 Educativo", "🔮 Misterioso"
        ], fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
           button_hover_color=COLORS["primary_hover"], dropdown_fg_color=COLORS["bg_card"],
           text_color=COLORS["text"], dynamic_resizing=False)
        self.assistant_tono.pack(side='left', padx=(5, 15))
        self.assistant_tono.set("😎 Conversacional")

        ctk.CTkLabel(row3, text="Audiencia:",
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text_secondary"]).pack(side='left')
        self.assistant_audiencia = ctk.CTkOptionMenu(row3, width=150, values=[
            "🌍 General", "👶 Jóvenes", "👨 Adultos", "🎓 Expertos", "💼 Profesionales"
        ], fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
           button_hover_color=COLORS["primary_hover"], dropdown_fg_color=COLORS["bg_card"],
           text_color=COLORS["text"], dynamic_resizing=False)
        self.assistant_audiencia.pack(side='left', padx=5)
        self.assistant_audiencia.set("🌍 General")

        # Fila 4: Nicho + Idioma
        row4 = ctk.CTkFrame(config_grid, fg_color="transparent")
        row4.pack(fill='x', pady=3)

        ctk.CTkLabel(row4, text="Nicho:", width=80,
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text_secondary"]).pack(side='left')
        self.assistant_nicho = ctk.CTkOptionMenu(row4, width=200, values=[
            "⚽ Deportes/Fútbol", "🎮 Gaming", "💻 Tecnología", "📈 Finanzas",
            "🎬 Entretenimiento", "📚 Educación", "🍳 Lifestyle", "💪 Fitness",
            "🎵 Música", "🛒 Ecommerce", "🍽️ Cocina", "✈️ Viajes", "🎥 Cine/Series",
            "🔬 Ciencia", "📜 Historia", "👗 Moda/Belleza", "🚗 Automóviles",
            "🐾 Mascotas", "🛠️ DIY", "💰 Cripto", "🏠 Inmobiliaria",
            "💼 Negocios", "🌟 Motivación", "🔧 Otro"
        ], fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
           button_hover_color=COLORS["primary_hover"], dropdown_fg_color=COLORS["bg_card"],
           text_color=COLORS["text"], dynamic_resizing=False)
        self.assistant_nicho.pack(side='left', padx=(5, 15))
        self.assistant_nicho.set("⚽ Deportes/Fútbol")

        ctk.CTkLabel(row4, text="Idioma:",
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text_secondary"]).pack(side='left')
        self.assistant_idioma = ctk.CTkOptionMenu(row4, width=150, values=[
            "🇪🇸 Español", "🇺🇸 Inglés", "🇵🇹 Portugués", "🇫🇷 Francés",
            "🇩🇪 Alemán", "🇮🇹 Italiano", "🇯🇵 Japonés", "🇰🇷 Coreano",
            "🇨🇳 Chino", "🇸🇦 Árabe", "🇮🇳 Hindi", "🇷🇺 Ruso"
        ], fg_color=COLORS["bg_input"], button_color=COLORS["primary"],
           button_hover_color=COLORS["primary_hover"], dropdown_fg_color=COLORS["bg_card"],
           text_color=COLORS["text"], dynamic_resizing=False)
        self.assistant_idioma.pack(side='left', padx=5)
        self.assistant_idioma.set("🇪🇸 Español")
        
        # ═══════════════════════════════════════════════════════════════
        # BOTÓN GUARDAR CONFIGURACIÓN
        # ═══════════════════════════════════════════════════════════════
        save_row = ctk.CTkFrame(input_inner, fg_color="transparent")
        save_row.pack(fill='x', pady=(15, 5))

        self.btn_guardar_config = ctk.CTkButton(save_row, text="💾 GUARDAR CONFIGURACIÓN",
                                               command=self.guardar_config_asistente,
                                               fg_color=COLORS["success"], hover_color="#059669",
                                               text_color="white", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                                               corner_radius=8, height=35, width=200)
        self.btn_guardar_config.pack(side='left')

        self.label_config_status = ctk.CTkLabel(save_row, text="",
                                               font=ctk.CTkFont(family="Segoe UI", size=10),
                                               text_color=COLORS["success"])
        self.label_config_status.pack(side='left', padx=10)

        # Configurar callbacks para detectar cambios
        self.assistant_objetivo.configure(command=lambda x: self.on_assistant_change())
        self.assistant_plataforma_tipo.configure(command=lambda x: self.on_assistant_change())
        self.assistant_duracion.configure(command=lambda x: self.on_assistant_change())
        self.assistant_formato.configure(command=lambda x: self.on_assistant_change())
        self.assistant_tono.configure(command=lambda x: self.on_assistant_change())
        self.assistant_audiencia.configure(command=lambda x: self.on_assistant_change())
        self.assistant_nicho.configure(command=lambda x: self.on_assistant_change())
        self.assistant_idioma.configure(command=lambda x: self.on_assistant_change())

        # Cargar configuración guardada del asistente
        self.root.after(100, self.load_assistant_config)

        # ═══════════════════════════════════════════════════════════════
        # PASO 3: ANALIZAR
        # ═══════════════════════════════════════════════════════════════
        header3 = ctk.CTkFrame(input_inner, fg_color="transparent")
        header3.pack(fill='x', pady=(20, 10))

        ctk.CTkLabel(header3, text=" 3 ", fg_color=COLORS["warning"],
                    font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                    text_color="white", corner_radius=4, width=30).pack(side='left')
        ctk.CTkLabel(header3, text="GENERA RECOMENDACIONES",
                    font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                    text_color=COLORS["warning"]).pack(side='left', padx=10)

        btn_frame = ctk.CTkFrame(input_inner, fg_color="transparent")
        btn_frame.pack(fill='x')

        ctk.CTkButton(btn_frame, text="🧙 ANALIZAR Y RECOMENDAR",
                     command=self.analyze_idea,
                     fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                     text_color="white", font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                     corner_radius=10, height=45, width=220).pack(side='left')

        ctk.CTkButton(btn_frame, text="🗑️ LIMPIAR",
                     command=self.limpiar_asistente,
                     fg_color=COLORS["error"], hover_color="#dc2626",
                     text_color="white", font=ctk.CTkFont(family="Segoe UI", size=11),
                     corner_radius=8, height=45, width=100).pack(side='left', padx=(10, 0))

        # Nota
        ctk.CTkLabel(input_inner, text="⚠️ Requiere API key configurada en el Generador",
                    font=ctk.CTkFont(family="Segoe UI", size=10),
                    text_color=COLORS["warning"]).pack(anchor='w', pady=(10, 0))

        # Columna derecha - Output
        right_col = ctk.CTkFrame(content, fg_color="transparent")
        right_col.pack(side='left', fill='both', expand=True, padx=(15, 0))

        # Card de recomendaciones
        rec_card = ctk.CTkFrame(right_col, fg_color=COLORS["bg_card"], corner_radius=12)
        rec_card.pack(fill='both', expand=True, pady=5)

        rec_inner = ctk.CTkFrame(rec_card, fg_color="transparent")
        rec_inner.pack(fill='both', expand=True, padx=20, pady=20)

        ctk.CTkLabel(rec_inner, text="✨ RECOMENDACIONES",
                    font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                    text_color=COLORS["primary"]).pack(anchor='w', pady=(0, 10))

        self.assistant_output = ctk.CTkTextbox(rec_inner, width=500, height=400,
                                              fg_color=COLORS["bg_input"], border_color=COLORS["bg_card_alt"],
                                              text_color="#00ff00", font=ctk.CTkFont(family="Consolas", size=11),
                                              corner_radius=10, border_width=1)
        self.assistant_output.pack(fill='both', expand=True)
        self.assistant_output.insert('1.0', self.get_assistant_welcome())

        # Frame para botones del lado derecho
        btn_frame_right = ctk.CTkFrame(rec_inner, fg_color="transparent")
        btn_frame_right.pack(fill='x', pady=(15, 0))

        ctk.CTkButton(btn_frame_right, text="✅ APLICAR RECOMENDACIONES AL GENERADOR",
                     command=self.apply_recommendations,
                     fg_color=COLORS["success"], hover_color="#059669",
                     text_color="white", font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                     corner_radius=10, height=45, width=320).pack(side='left')

        ctk.CTkButton(btn_frame_right, text="🗑️ LIMPIAR",
                     command=self.limpiar_asistente,
                     fg_color=COLORS["error"], hover_color="#dc2626",
                     text_color="white", font=ctk.CTkFont(family="Segoe UI", size=11),
                     corner_radius=8, height=45, width=100).pack(side='left', padx=(10, 0))
    
    def get_assistant_welcome(self):
        return """
╔═══════════════════════════════════════════════════════════════╗
║              📋 PEGA AQUÍ LA RESPUESTA DE CLAUDE 📋            ║
╚═══════════════════════════════════════════════════════════════╝

FLUJO SIN API (Copiar-Pegar):

1️⃣ DESCRIBE tu idea a la izquierda

2️⃣ CONFIGURA los parámetros

3️⃣ Clic en "COPIAR PROMPT"

4️⃣ Ve a Claude.ai y PEGA el prompt

5️⃣ COPIA la respuesta de Claude

6️⃣ PEGA AQUÍ (borra este texto y pega)

7️⃣ Clic en "APLICAR RECOMENDACIONES"

═══════════════════════════════════════════════════════════════

Claude te dará formato así (el sistema lo parseará):

TEMA: [tema]
HOOK: 🔍 Curiosidad
ESTRUCTURA: 🎭 3 Actos Clásico
ARCO: 🕳️ Man in a Hole
ACTIVADORES: 🔍 Curiosidad, 🤯 Asombro
CIALDINI: 🎓 Autoridad
CLIFFHANGERS: 🔓 Revelación
...etc

═══════════════════════════════════════════════════════════════
"""
    
    def clear_placeholder(self, event, widget):
        if widget.get('1.0', 'end-1c').startswith('Ejemplo:'):
            widget.delete('1.0', 'end')
    
    def guardar_config_asistente(self):
        """Guarda la configuración del asistente con feedback visual."""
        if self.save_assistant_config():
            self.label_config_status.configure(text="✅ Configuración guardada", text_color=COLORS["success"])
            # Limpiar mensaje después de 3 segundos
            self.root.after(3000, lambda: self.label_config_status.configure(text=""))
        else:
            self.label_config_status.configure(text="❌ Error al guardar", text_color=COLORS["error"])

    def on_assistant_change(self, event=None):
        """Se llama cuando cambia cualquier dropdown del asistente."""
        # Indicar que hay cambios sin guardar
        self.label_config_status.configure(text="● Cambios sin guardar", text_color=COLORS["warning"])
    
    def get_assistant_prompt(self):
        """Genera el prompt para el asistente - COMPLETO CON BASE DE CONOCIMIENTO."""
        idea = self.assistant_idea.get('1.0', 'end-1c').strip()
        objetivo = self.assistant_objetivo.get()
        duracion = self.assistant_duracion.get()
        tono = self.assistant_tono.get()
        plataforma = self.assistant_plataforma_tipo.get()
        nicho = self.assistant_nicho.get()
        
        # Detectar si es SHORT
        es_short = "Short" in duracion or "30s" in duracion or "60s" in duracion or "90s" in duracion or "TikTok" in plataforma
        
        # Sección adicional para shorts
        seccion_shorts = ""
        if es_short:
            seccion_shorts = f"""

{SECCION_BENCHMARKS_REALES}

{SECCION_DETECTOR_CONTENIDO}

{SECCION_HOOKS_ESTRICTOS}

{SECCION_EXPANSION_AUDIENCIA}

⚠️ IMPORTANTE PARA SHORTS:
- El hook DEBE tener máximo 12 palabras
- NO recomiendes contenido "bonito" sin controversia - FRACASARÁ
- Necesita generar DOS BANDOS en comentarios
- La acidez debe mantenerse TODO el video, no solo en el hook
- EVALÚA si el tema tiene expansión masiva o es nicho
- Si es nicho, SUGIERE cómo reexponer para hacerlo masivo
"""
        
        return f"""Eres un experto en contenido viral con conocimiento profundo de neurociencia, psicología de persuasión y algoritmos de plataformas. Analiza esta idea de video y recomienda la mejor configuración.

## IDEA DEL VIDEO:
{idea}

## CONFIGURACIÓN BASE:
- Objetivo: {objetivo}
- Duración: {duracion}
- Tono: {tono}
- Plataforma: {plataforma}
- Nicho: {nicho}
{seccion_shorts}

═══════════════════════════════════════════════════════════════════════════════
📚 CONOCIMIENTO CIENTÍFICO BASE (usa esto para justificar recomendaciones)
═══════════════════════════════════════════════════════════════════════════════

### NEUROCIENCIA DEL ENGAGEMENT:
- Dopamina: Se libera con ANTICIPACIÓN de recompensa, no con la recompensa. Cada promesa/teaser activa dopamina.
- Cortisol: Hormona de estrés. Controversia, peligro, tensión lo disparan. Mantiene atención pero necesita resolución.
- Oxitocina: Conexión social. Historias personales, vulnerabilidad, "nosotros vs ellos" la activan.
- Endorfinas: Satisfacción. Se liberan con resolución, humor, victorias. Críticas para el final.

### DATOS DE VIRALIDAD (Berger & Milkman, Wharton):
- Emociones de ALTA ACTIVACIÓN viralizan más:
  - Asombro: +30% probabilidad de ser compartido
  - Ira/Indignación: +34% probabilidad de ser compartido  
  - Ansiedad: +21% probabilidad de ser compartido
- Emociones de BAJA ACTIVACIÓN matan viralidad:
  - Tristeza: -16% probabilidad de ser compartido (EVITAR como emoción dominante)
- Contenido PRÁCTICO: +30% shares (la gente comparte lo que les hace parecer útiles)

### PRINCIPIOS DE CIALDINI (respaldados por décadas de investigación):
- Reciprocidad: Dar valor gratis primero aumenta conversión 23%
- Prueba Social: 70% de personas confían en reseñas de extraños
- Escasez: Ofertas limitadas aumentan conversión 226%
- Autoridad: Mencionar credenciales aumenta persuasión 60%
- Compromiso: Pequeños "síes" llevan a grandes "síes" (técnica foot-in-the-door)

### RETENCIÓN Y ALGORITMO 2024-2025:
- Primeros 3 segundos: Determina 80% de si el video se ve completo
- Hook fuerte: +3-5% retención promedio
- Cliffhangers internos: Cada uno añade 5-15 segundos de watch time
- Patrón ideal: Pico de engagement antes del 70% del video + final fuerte (Peak-End Rule de Kahneman)
- El cerebro recuerda: El PICO emocional + Los ÚLTIMOS segundos (no el promedio)

### CTR Y TÍTULOS (datos de análisis de millones de videos):
- Títulos negativos: +63% CTR vs positivos ("Deja de hacer X" > "Haz X")
- Números específicos: +36% CTR ("7 errores" > "Varios errores")
- Curiosity Gap: Prometer información sin revelarla aumenta clics 40%
- Palabras poder: "Secreto", "Verdad", "Nadie habla de", "Error" aumentan CTR

### FÓRMULA X2 DE ACIDEZ (probada en millones de views):
- 90% información precisa + 10% take polémico/ácido
- El take ácido debe ir en: Hook (primeros 5 segundos) + Título + Thumbnail
- Genera debate en comentarios = señal de engagement para algoritmo
- NO clickbait: La polémica debe ser DEFENDIBLE con argumentos

═══════════════════════════════════════════════════════════════════════════════
🎯 ELEMENTOS DISPONIBLES PARA RECOMENDAR
═══════════════════════════════════════════════════════════════════════════════

### HOOKS (elige 1 principal):
- 🔍 Curiosidad: Crea intriga que OBLIGA a seguir viendo
- ⚡ Controversia: Desafía creencias, genera debate (+63% CTR)
- 📖 Historia Personal: Conecta emocionalmente, reduce objeciones
- 👥 Prueba Social: Muestra que otros ya lo hacen (FOMO)
- ⏰ Urgencia: Crea sensación de tiempo limitado
- 🦋 Transformación: Promete un cambio significativo
- 🔢 Número Específico: Números = credibilidad
- ❓ Pregunta: El cerebro NO puede ignorar preguntas
- 🔓 Secreto: Información exclusiva
- 🤝 Empatía: El espectador se siente comprendido

### ESTRUCTURAS (elige 1):
- 🎭 3 Actos Clásico: Inicio → Desarrollo → Final (la más simple)
- 💢 PAS (Problema-Agitar-Solución): Ideal para ventas
- 📢 AIDA: Atención → Interés → Deseo → Acción (marketing)
- ⭕ Story Circle: 8 pasos de Dan Harmon (historias)
- 🐱 Save the Cat: 15 beats (videos largos)

### ARCOS EMOCIONALES (elige 1):
- 🕳️ Man in a Hole: Cae en problema → Sale victorioso (40% del contenido viral usa esto)
- 👸 Cenicienta: Sube → Cae → Triunfa (transformaciones)
- 📈 Ascenso Continuo: Solo sube (tutoriales, listas)
- 🪽 Ícaro: Sube → Cae (advertencias, errores)
- 📉 Tragedia: Baja continua (terror, drama)

### ACTIVADORES EMOCIONALES (elige 2-3):
- 🔍 Curiosidad (Alta): NECESITAN saber más
- 🤯 Asombro (MUY ALTA): +30% viralidad, LA MÁS COMPARTIDA
- 😤 Ira (MUY ALTA): +34% viralidad, genera comentarios
- ⏳ FOMO (Alta): 60% compras impulsivas
- 💸 Aversión Pérdida (Alta): Pérdidas duelen 2x más
- 😰 Ansiedad (Alta): +21% viralidad
- ❤️ Empatía (Media): Conexión profunda
- 🏆 Orgullo (Alta): Se sienten especiales

### PRINCIPIOS DE CIALDINI (elige 2-3):
- 🎁 Reciprocidad: Da valor gratis → Te devuelven
- ✅ Compromiso: Pequeño sí → Grande sí después
- 👥 Prueba Social: Otros lo hacen → Yo también
- 🎓 Autoridad: Experto dice → Le creo
- 😊 Simpatía: Me cae bien → Le digo sí
- ⛔ Escasez: Poco disponible → Más valioso
- 🤝 Unidad: Somos del mismo grupo → Confianza

### CLIFFHANGERS (elige 2-3 tipos):
- 🔓 Revelación: "Y entonces descubrí algo... pero antes..."
- ⚠️ Peligro: "Todo estaba perfecto. Hasta que..."
- 🔀 Decisión: "Tenía dos opciones. Y la que elegí..."
- 🔮 Misterio: "Hay algo que no te he contado..."
- 🎁 Promesa: "Y lo mejor está por venir..."

### FÓRMULAS DE TÍTULO (elige 1):
- 🔍 Curiosity Gap: "Esto es lo que pasa cuando..."
- 📋 Número + Lista: "7 errores que arruinan tu..."
- ⚠️ Negativo (+63% CTR): "Deja de hacer X ahora mismo"
- 📚 How-To: "Cómo lograr X en Y tiempo"
- 🦋 Transformación: "De 0 a 100K: el método exacto"
- 🔄 Contrarian: "Por qué X es terrible consejo"

### CTA (elige 1):
- 💬 Comentarios: Para engagement y debate
- 🔔 Suscripción: Para crecimiento
- ❤️ Likes/Saves: Para contenido útil
- 📤 Compartir: Para viralidad

### MÚSICA/INSTRUMENTAL (elige 1):
- 🎭 Tensión/Drama: Revelaciones, polémicas
- 🏔️ Épico/Inspiracional: Transformaciones, victorias
- ⚡ Energía/Acción: Shorts, reviews, rankings
- 💔 Emotivo: Storytime, momentos tristes
- 🔮 Misterio: Teorías, secretos, investigaciones
- 🎌 Anime Épico: Contenido de anime/manga

═══════════════════════════════════════════════════════════════════════════════
🧠 SISTEMAS AVANZADOS (RECOMIENDA LOS QUE APLIQUEN)
═══════════════════════════════════════════════════════════════════════════════

### ÁNGULOS ÚNICOS (Anti-Saturación):
- 🔥 Contrarian: "Por qué [TEMA] está SOBREVALORADO"
- 🤔 Error Común: "El error que TODOS cometen con [TEMA]"
- 🔍 Detalle Oculto: "El detalle que nadie notó sobre [TEMA]"
- 📊 Análisis Datos: "Analizamos TODOS los [X] de [TEMA]"
- ⚔️ Versus Inesperado: "[TEMA] vs [ALGO INESPERADO]"
- 🕳️ Iceberg: "El iceberg de [TEMA]"
- 😱 What If: "¿Qué pasaría si [TEMA] [CAMBIO]?"
- 🎭 Perspectiva Nueva: "[TEMA] desde perspectiva de [X]"
- ⏰ Timeline: "La historia REAL de [TEMA]"
- 💀 Lado Oscuro: "El lado OSCURO de [TEMA]"

### CURVAS NEUROQUÍMICAS:
- 🎢 Montaña Rusa (8-20 min): Dopamina→Cortisol→Oxitocina→Endorfinas
- ⚡ Impacto Frontal (SHORTS <90s): Cortisol+Dopamina inmediato
- 🔥 Adrenalina Pura: Cortisol dominante, picos cada 60-90s
- 🌅 Slow Burn (+30 min): Construcción gradual
- 💪 Épico Heroico (10-30 min): Desafío→Obstáculos→Victoria

### DUAL STORY (técnica Hitchcock):
- 🎭 Análisis → Reflexión Personal
- ⚔️ Versus → Filosofía
- 📖 Historia → Lección
- 🔍 Misterio → Verdad Incómoda

### OPCIONES ADICIONALES:
- 🔥 Acidez Frontal: Take polémico en primeros 5 segundos
- ✨ Markers Autenticidad: Frases que suenan genuinas
- 🎰 Variable Rewards: Recompensas variadas (Tribe/Hunt/Self)
- 📈 Peak-End: Pico emocional al 60-80% + final memorable

═══════════════════════════════════════════════════════════════════════════════
📝 FORMATO DE RESPUESTA REQUERIDO (para que pueda parsearlo)
═══════════════════════════════════════════════════════════════════════════════

TEMA: [describe el tema en 1-2 frases cortas]
NICHO: [audiencia específica]
TONO: [conversacional/formal/humorístico/dramático/misterioso/energético]

HOOK: [emoji + nombre exacto de la lista]
ESTRUCTURA: [emoji + nombre exacto de la lista]
ARCO: [emoji + nombre exacto de la lista]
ACTIVADORES: [lista con emojis]
CIALDINI: [lista con emojis]
CLIFFHANGERS: [lista con emojis]
TITULO: [emoji + nombre exacto de la lista]
CTA: [emoji + nombre exacto de la lista]
MUSICA: [emoji + nombre exacto de la lista]

EJEMPLO DE HOOK (primeras 2-3 frases, máximo 12 palabras en la primera):
"[hook completo - SIN palabras de relleno]"

EJEMPLO DE TÍTULOS (3 opciones):
1. [título]
2. [título]
3. [título]

EXPANSIÓN DE AUDIENCIA:
- Nivel: [🟢 MASIVO / 🟡 MEDIO / 🔴 NICHO]
- ¿Fan casual lo entendería?: [Sí/No]
- Personajes/momentos: [¿Son icónicos o solo para hardcore?]
- Si es NICHO, sugerencia de reexposición: [Cómo hacerlo más accesible]

POR QUÉ ESTA CONFIGURACIÓN:
[Explica brevemente por qué esta combinación funciona para esta idea, citando datos científicos]

ADVERTENCIAS:
[Qué NO hacer con esta idea]
[Si el contenido tiende a ser "bonito" sin controversia, ADVERTIR que fracasará]
[Si es muy nicho, ADVERTIR del techo de views]
"""
    
    def analizar_guion_bruto(self):
        """Analiza el guion bruto y extrae tema, nicho y tono."""
        guion = self.guion_bruto.get('1.0', 'end-1c').strip()
        
        if not guion or len(guion) < 50:
            messagebox.showwarning("Atención", "Por favor, pega un guion bruto con al menos 50 caracteres.")
            return
        
        api_key = self.api_key.get().strip()
        
        # Prompt para analizar el guion
        prompt_analisis = f"""Analiza este guion/texto y extrae la información básica.

GUION A ANALIZAR:
{guion[:3000]}  

RESPONDE EXACTAMENTE en este formato (sin explicaciones adicionales):

TEMA: [describe el tema principal del video en 1-2 frases cortas]
NICHO: [audiencia objetivo, ej: "Fans de anime", "Emprendedores", "Gamers"]
TONO: [uno de: conversacional, formal, humorístico, dramático, misterioso, energético]

Solo responde con esas 3 líneas, nada más."""

        if api_key:
            # Usar IA
            try:
                modelo = self.provider.get()
                if modelo == "Claude":
                    result = self.call_claude_assistant(api_key, prompt_analisis)
                else:
                    result = self.call_deepseek_assistant(api_key, prompt_analisis)
                
                # Parsear resultado
                self.parsear_y_rellenar_guion(result)
                messagebox.showinfo("Análisis Completado", "✅ Se han rellenado Tema, Nicho y Tono basándose en el guion.")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al analizar: {str(e)}\n\nUsa el prompt manual.")
                self.mostrar_prompt_guion_manual(prompt_analisis)
        else:
            # Sin API - mostrar prompt para copiar
            self.mostrar_prompt_guion_manual(prompt_analisis)
    
    def mostrar_prompt_guion_manual(self, prompt):
        """Muestra ventana con prompt para copiar manualmente."""
        # Crear ventana emergente
        popup = tk.Toplevel(self.root)
        popup.title("📋 Prompt para Analizar Guion")
        popup.geometry("700x500")
        popup.configure(bg='#0f0f1a')
        
        tk.Label(popup, text="📋 COPIA ESTE PROMPT", bg='#0f0f1a', fg='#8b5cf6', 
                font=('Segoe UI', 14, 'bold')).pack(pady=10)
        
        tk.Label(popup, text="Pégalo en Claude.ai o ChatGPT, luego copia la respuesta y pégala abajo:", 
                bg='#0f0f1a', fg='#888888', font=('Segoe UI', 10)).pack(pady=5)
        
        # Prompt para copiar
        prompt_text = scrolledtext.ScrolledText(popup, width=80, height=10, bg='#1a1a2e', fg='white')
        prompt_text.pack(padx=10, pady=5, fill='x')
        prompt_text.insert('1.0', prompt)
        
        def copiar_prompt():
            self.root.clipboard_clear()
            self.root.clipboard_append(prompt)
            messagebox.showinfo("Copiado", "✅ Prompt copiado al portapapeles")
        
        tk.Button(popup, text="📋 COPIAR PROMPT", command=copiar_prompt,
                 bg='#8b5cf6', fg='white', font=('Segoe UI', 10, 'bold'),
                 padx=20, pady=5).pack(pady=10)
        
        tk.Label(popup, text="Pega aquí la respuesta de la IA:", 
                bg='#0f0f1a', fg='white', font=('Segoe UI', 10)).pack(pady=5)
        
        # Campo para pegar respuesta
        respuesta_text = scrolledtext.ScrolledText(popup, width=80, height=8, bg='#1a1a2e', fg='white')
        respuesta_text.pack(padx=10, pady=5, fill='x')
        
        def aplicar_respuesta():
            respuesta = respuesta_text.get('1.0', 'end-1c').strip()
            if respuesta:
                self.parsear_y_rellenar_guion(respuesta)
                popup.destroy()
                messagebox.showinfo("Aplicado", "✅ Se han rellenado Tema, Nicho y Tono")
            else:
                messagebox.showwarning("Vacío", "Pega la respuesta de la IA primero")
        
        tk.Button(popup, text="✅ APLICAR RESPUESTA", command=aplicar_respuesta,
                 bg='#10b981', fg='white', font=('Segoe UI', 10, 'bold'),
                 padx=20, pady=5).pack(pady=10)
    
    def parsear_y_rellenar_guion(self, respuesta):
        """Parsea la respuesta y rellena los campos."""
        import re
        
        # Buscar TEMA
        tema_match = re.search(r'TEMA:\s*(.+?)(?:\n|$)', respuesta, re.IGNORECASE)
        if tema_match:
            tema = tema_match.group(1).strip()
            self.tema.delete(0, 'end')
            self.tema.insert(0, tema)
        
        # Buscar NICHO
        nicho_match = re.search(r'NICHO:\s*(.+?)(?:\n|$)', respuesta, re.IGNORECASE)
        if nicho_match:
            nicho = nicho_match.group(1).strip()
            self.nicho.delete(0, 'end')
            self.nicho.insert(0, nicho)
        
        # Buscar TONO
        tono_match = re.search(r'TONO:\s*(.+?)(?:\n|$)', respuesta, re.IGNORECASE)
        if tono_match:
            tono_detectado = tono_match.group(1).strip().lower()
            
            # Mapear a opciones disponibles
            tonos_map = {
                'conversacional': 'conversacional',
                'formal': 'formal',
                'humorístico': 'humorístico',
                'humoristico': 'humorístico',
                'dramático': 'dramático',
                'dramatico': 'dramático',
                'misterioso': 'misterioso',
                'energético': 'energético',
                'energetico': 'energético'
            }
            
            for key, value in tonos_map.items():
                if key in tono_detectado:
                    self.tono.set(value)
                    break

    def limpiar_asistente(self):
        """Limpia las secciones de idea y recomendaciones del asistente."""
        # Limpiar campo de idea
        self.assistant_idea.delete('1.0', 'end')
        
        # Limpiar campo de recomendaciones y poner mensaje de bienvenida
        self.assistant_output.delete('1.0', 'end')
        self.assistant_output.insert('1.0', self.get_assistant_welcome())

    def analyze_idea(self):
        """Analiza la idea y genera recomendaciones."""
        idea = self.assistant_idea.get('1.0', 'end-1c').strip()
        
        if not idea or idea.startswith('Ejemplo:'):
            messagebox.showwarning("Atención", "Por favor, describe tu idea de video primero.")
            return
        
        api_key = self.api_key.get().strip()
        
        if api_key:
            # Usar IA
            self.assistant_output.delete('1.0', 'end')
            self.assistant_output.insert('1.0', "🔄 Analizando tu idea...\n\nEsto puede tardar unos segundos...")
            self.root.update()
            
            prompt = self.get_assistant_prompt()
            
            try:
                modelo = self.provider.get()
                if modelo == "Claude":
                    result = self.call_claude_assistant(api_key, prompt)
                else:
                    result = self.call_deepseek_assistant(api_key, prompt)
                
                self.assistant_output.delete('1.0', 'end')
                self.assistant_output.insert('1.0', result)
                self.last_recommendations = result  # Guardar para aplicar después
                
            except Exception as e:
                self.assistant_output.delete('1.0', 'end')
                self.assistant_output.insert('1.0', f"❌ Error: {str(e)}\n\n💡 Verifica tu API key en la pestaña Generador")
        else:
            # Sin API - mostrar mensaje de error
            self.assistant_output.delete('1.0', 'end')
            self.assistant_output.insert('1.0', """
╔═══════════════════════════════════════════════════════════════╗
║           ⚠️ API KEY REQUERIDA                                ║
╚═══════════════════════════════════════════════════════════════╝

Para usar el asistente necesitas configurar una API key.

PASOS:
1. Ve a la pestaña "Generador"
2. En "Configuración Básica" introduce tu API key
3. Vuelve aquí y haz clic en "ANALIZAR Y RECOMENDAR"

═══════════════════════════════════════════════════════════════

¿No tienes API key?
• Claude: https://console.anthropic.com
• DeepSeek: https://platform.deepseek.com
""")
    
    def call_claude_assistant(self, api_key, prompt):
        """Llama a Claude para el asistente."""
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=api_key)
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=8000,
                messages=[{"role": "user", "content": prompt}]
            )
            if response.content and len(response.content) > 0:
                return response.content[0].text
            raise Exception("Respuesta de Claude vacía o con formato inesperado")
        except ImportError:
            raise Exception("Librería 'anthropic' no instalada. Ejecuta: pip install anthropic")
        except anthropic.APIConnectionError:
            raise Exception("Error de conexión. Verifica tu internet.")
        except anthropic.AuthenticationError:
            raise Exception("API Key inválida. Verifica tu clave de Anthropic.")
        except anthropic.RateLimitError:
            raise Exception("Límite de uso alcanzado. Espera un momento.")
        except Exception as e:
            raise Exception(f"Error API: {type(e).__name__} - {str(e)}")
    
    def call_deepseek_assistant(self, api_key, prompt):
        """Llama a DeepSeek para el asistente."""
        try:
            import openai
            client = openai.OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=8000
            )
            return response.choices[0].message.content
        except ImportError:
            raise Exception("Librería 'openai' no instalada. Ejecuta INSTALAR_IA.bat")
    
    def copy_assistant_prompt(self):
        """Copia el prompt del asistente al portapapeles."""
        idea = self.assistant_idea.get('1.0', 'end-1c').strip()
        
        if not idea or idea.startswith('Ejemplo:'):
            messagebox.showwarning("Atención", "Por favor, describe tu idea de video primero.")
            return
        
        prompt = self.get_assistant_prompt()
        self.root.clipboard_clear()
        self.root.clipboard_append(prompt)
        messagebox.showinfo("Copiado", "✅ Prompt copiado al portapapeles!\n\nPégalo en Claude.ai o ChatGPT")

    def ir_directo_al_generador(self):
        """Transfiere los valores del asistente al generador directamente (sin Claude)."""
        # Obtener idea del asistente
        idea = self.assistant_idea.get('1.0', 'end-1c').strip()

        if not idea or idea.startswith('Ejemplo:'):
            messagebox.showwarning("Sin Idea",
                                  "⚠️ Primero describe tu idea de video en el campo de texto.")
            return

        # Transferir TEMA (la idea)
        self.tema.delete(0, 'end')
        self.tema.insert(0, idea)

        # Transferir NICHO
        nicho = self.assistant_nicho.get()
        if nicho:
            self.nicho.delete(0, 'end')
            self.nicho.insert(0, nicho)

        # Transferir DURACIÓN (buscar coincidencia)
        duracion_asistente = self.assistant_duracion.get()
        duraciones_gen = list(DURACIONES.keys())
        for dur in duraciones_gen:
            # Buscar coincidencia parcial
            if any(x in dur.lower() for x in duracion_asistente.lower().split()):
                self.duracion.set(dur)
                self.update_duracion_desc()
                break

        # Transferir TONO
        tono_asistente = self.assistant_tono.get()
        tonos_disponibles = ["conversacional", "formal", "humorístico", "dramático", "misterioso", "energético", "educativo", "inspirador", "provocador"]
        for tono in tonos_disponibles:
            if tono.lower() in tono_asistente.lower():
                self.tono.set(tono.capitalize())
                break

        # Cambiar a pestaña del generador
        self.tabview.set("🎬 Generador")

        # Notificar
        messagebox.showinfo("Configuración Transferida",
                           "✅ Valores básicos transferidos al generador:\n\n"
                           f"• Tema: {idea[:50]}{'...' if len(idea) > 50 else ''}\n"
                           f"• Nicho: {nicho}\n"
                           f"• Duración: {self.duracion.get()}\n\n"
                           "Ahora puedes ajustar Hook, Estructura, Arco, etc.\n"
                           "y hacer clic en 'COPIAR PROMPT' para obtener el mega prompt.")

    def apply_recommendations(self):
        """Aplica las recomendaciones del asistente al generador automáticamente."""
        # Obtener el texto de recomendaciones
        recommendations = self.assistant_output.get('1.0', 'end-1c').strip()
        
        # Verificar que no sea el mensaje de bienvenida o esté vacío
        mensajes_default = ["EMPIEZA AQUÍ", "CÓMO FUNCIONA", "PROMPT LISTO PARA COPIAR", "PRIMER PASO PARA CREAR"]
        es_default = any(msg in recommendations for msg in mensajes_default)
        
        if not recommendations or es_default:
            messagebox.showwarning("Sin Recomendaciones", 
                                  "⚠️ Pega aquí la respuesta de Claude.ai\n\n"
                                  "1. Clic en 'COPIAR PROMPT'\n"
                                  "2. Pegar en Claude.ai\n"
                                  "3. Copiar la respuesta de Claude\n"
                                  "4. Pegar en este cuadro verde\n"
                                  "5. Clic en 'APLICAR RECOMENDACIONES'")
            return
        
        # Parsear las recomendaciones
        parsed = self.parse_recommendations(recommendations)
        
        if not parsed:
            messagebox.showwarning("Error de Parseo", 
                                  "⚠️ No se pudieron extraer las recomendaciones.\n"
                                  "Asegúrate de que el asistente haya generado el análisis.")
            return
        
        # Cambiar a pestaña del generador
        self.tabview.set("🎬 Generador")

        applied = []

        # ═══════════════════════════════════════════════════════════════
        # PASO 1: Copiar TODOS los valores del asistente al generador
        # ═══════════════════════════════════════════════════════════════

        # TEMA - usar idea del asistente o lo parseado
        if parsed.get('tema'):
            self.tema.delete(0, 'end')
            self.tema.insert(0, parsed['tema'])
            applied.append(f"✓ Tema: {parsed['tema'][:40]}...")
        else:
            idea = self.assistant_idea.get('1.0', 'end-1c').strip()
            if idea and not idea.startswith('Ejemplo:'):
                self.tema.delete(0, 'end')
                self.tema.insert(0, idea)
                applied.append(f"✓ Tema: {idea[:40]}...")

        # NICHO - copiar directamente
        nicho_assistant = self.assistant_nicho.get()
        if nicho_assistant:
            self.nicho.set(nicho_assistant)
            applied.append(f"✓ Nicho: {nicho_assistant}")

        # TONO - copiar directamente
        tono_assistant = self.assistant_tono.get()
        if tono_assistant:
            self.tono.set(tono_assistant)
            applied.append(f"✓ Tono: {tono_assistant}")

        # DURACIÓN - copiar directamente
        duracion_assistant = self.assistant_duracion.get()
        if duracion_assistant:
            self.duracion.set(duracion_assistant)
            self.update_duracion_desc()
            applied.append(f"✓ Duración: {duracion_assistant}")

        # ═══════════════════════════════════════════════════════════════
        # PASO 2: Configurar SISTEMAS AVANZADOS automáticamente
        # ═══════════════════════════════════════════════════════════════

        # Determinar si es SHORT o video largo
        plataforma = self.assistant_plataforma_tipo.get()
        es_short = "Short" in duracion_assistant or "TikTok" in plataforma or "Reels" in plataforma or "30s" in duracion_assistant or "60s" in duracion_assistant

        # CURVA NEUROQUÍMICA - auto según duración
        if es_short:
            self.curva_neuro.set("⚡ Impacto Frontal (Shorts)")
            applied.append("✓ Curva: Impacto Frontal (auto-shorts)")
        elif "8-10" in duracion_assistant or "5-7" in duracion_assistant:
            self.curva_neuro.set("🎢 Montaña Rusa (Estándar)")
            applied.append("✓ Curva: Montaña Rusa (auto-estándar)")
        elif "15" in duracion_assistant or "20" in duracion_assistant or "Documental" in duracion_assistant:
            self.curva_neuro.set("🌅 Slow Burn (Documental)")
            applied.append("✓ Curva: Slow Burn (auto-largo)")

        # ÁNGULO - según objetivo
        objetivo = self.assistant_objetivo.get()
        if "DEBATIR" in objetivo or "IMPACTAR" in objetivo:
            self.angulo.set("🔥 Contrarian")
            applied.append("✓ Ángulo: Contrarian (auto-debate)")
        elif "EDUCAR" in objetivo:
            self.angulo.set("🤔 Error Común")
            applied.append("✓ Ángulo: Error Común (auto-educar)")
        elif "ENTRETENER" in objetivo:
            self.angulo.set("🎭 Perspectiva Nueva")
            applied.append("✓ Ángulo: Perspectiva Nueva (auto-entretener)")

        # ACIDEZ FRONTAL - activar si es para debate/impacto
        if "DEBATIR" in objetivo or "IMPACTAR" in objetivo:
            self.acidez_frontal.set(True)

        # ═══════════════════════════════════════════════════════════════
        # PASO 3: Aplicar recomendaciones parseadas de la IA (si hay)
        # ═══════════════════════════════════════════════════════════════

        # Hook
        if parsed.get('hook'):
            matched = self.find_best_match(parsed['hook'], list(HOOKS.keys()))
            if matched:
                self.hook.set(matched)
                self.update_hook_desc()
                applied.append(f"✓ Hook: {matched}")

        # Estructura
        if parsed.get('estructura'):
            matched = self.find_best_match(parsed['estructura'], list(ESTRUCTURAS.keys()))
            if matched:
                self.estructura.set(matched)
                self.update_estructura_desc()
                applied.append(f"✓ Estructura: {matched}")

        # Arco Emocional
        if parsed.get('arco'):
            matched = self.find_best_match(parsed['arco'], list(ARCOS.keys()))
            if matched:
                self.arco.set(matched)
                self.update_arco_desc()
                applied.append(f"✓ Arco: {matched}")
            applied.append(f"✓ Duración: {duracion_selected}")
        
        # Título
        if parsed.get('titulo'):
            matched = self.find_best_match(parsed['titulo'], list(TITULOS.keys()))
            if matched:
                self.titulo.set(matched)
                applied.append(f"✓ Título: {matched}")
        
        # CTA
        if parsed.get('cta'):
            matched = self.find_best_match(parsed['cta'], list(CTAS.keys()))
            if matched:
                self.cta.set(matched)
                applied.append(f"✓ CTA: {matched}")
        
        # Música
        if parsed.get('musica'):
            matched = self.find_best_match(parsed['musica'], list(INSTRUMENTALES.keys()))
            if matched:
                self.instrumental.set(matched)
                applied.append(f"✓ Música: {matched}")
        
        # Tono - copiar directamente del asistente al generador
        tono_assistant = self.assistant_tono.get()
        if tono_assistant:
            self.tono.set(tono_assistant)
            applied.append(f"✓ Tono: {tono_assistant}")
        
        # Activadores - PRIMERO resetear todos, luego marcar solo los recomendados
        # FIX: Antes no se desmarcaban los que ya estaban marcados
        for key in self.activadores_vars:
            self.activadores_vars[key].set(False)  # Reset ALL first
        
        if parsed.get('activadores'):
            count = 0
            for key in parsed['activadores']:
                if key in self.activadores_vars:
                    self.activadores_vars[key].set(True)
                    count += 1
            if count > 0:
                applied.append(f"✓ Activadores: {count} seleccionados")
        
        # Cialdini - PRIMERO resetear todos, luego marcar solo los recomendados
        # FIX: Antes no se desmarcaban los que ya estaban marcados
        for key in self.cialdini_vars:
            self.cialdini_vars[key].set(False)  # Reset ALL first
        
        if parsed.get('cialdini'):
            count = 0
            for key in parsed['cialdini']:
                if key in self.cialdini_vars:
                    self.cialdini_vars[key].set(True)
                    count += 1
            if count > 0:
                applied.append(f"✓ Cialdini: {count} seleccionados")
        
        # Cliffhangers - PRIMERO resetear todos, luego marcar solo los recomendados
        # FIX: Antes no se desmarcaban los que ya estaban marcados
        for key in self.cliffhangers_vars:
            self.cliffhangers_vars[key].set(False)  # Reset ALL first
        
        if parsed.get('cliffhangers'):
            count = 0
            for key in parsed['cliffhangers']:
                if key in self.cliffhangers_vars:
                    self.cliffhangers_vars[key].set(True)
                    count += 1
            if count > 0:
                applied.append(f"✓ Cliffhangers: {count} seleccionados")
        
        # ═══════════════════════════════════════════════════════════════
        # SISTEMAS AVANZADOS
        # ═══════════════════════════════════════════════════════════════
        
        # Ángulo Único
        if parsed.get('angulo'):
            angulos_list = list(ANGULOS_UNICOS.keys())
            matched = self.find_best_match(parsed['angulo'], angulos_list)
            if matched:
                self.angulo.set(matched)
                self.update_angulo_desc()
                applied.append(f"✓ Ángulo: {matched}")
        
        # Curva Neuroquímica
        if parsed.get('curva_neuro'):
            curvas_list = list(CURVAS_NEUROQUIMICAS.keys())
            matched = self.find_best_match(parsed['curva_neuro'], curvas_list)
            if matched:
                self.curva_neuro.set(matched)
                self.update_curva_desc()
                applied.append(f"✓ Curva: {matched}")
        
        # Dual Story
        if parsed.get('dual_story'):
            dual_list = list(DUAL_STORY_TEMPLATES.keys())
            matched = self.find_best_match(parsed['dual_story'], dual_list)
            if matched:
                self.dual_story.set(matched)
                self.update_dual_desc()
                applied.append(f"✓ Dual Story: {matched}")
        
        # Checkboxes de sistemas avanzados - Parser más flexible
        text_lower = recommendations.lower()
        
        # Función auxiliar para detectar Sí/No de forma flexible
        def detectar_si_no(texto, keyword):
            """Busca si después del keyword hay un Sí o No."""
            import re
            # Buscar el keyword y lo que viene después
            patterns = [
                rf'{keyword}[:\s\*]*\**\s*(sí|si|yes|activar|activado|recomendado)',
                rf'{keyword}[:\s\*-]*\s*(sí|si|yes)',
            ]
            for pattern in patterns:
                if re.search(pattern, texto, re.IGNORECASE):
                    return True
            # También buscar si dice "No" explícitamente
            patterns_no = [
                rf'{keyword}[:\s\*]*\**\s*(no|desactivar|desactivado|evitar)',
            ]
            for pattern in patterns_no:
                if re.search(pattern, texto, re.IGNORECASE):
                    return False
            return None  # No encontrado
        
        # Acidez Frontal
        acidez_val = detectar_si_no(text_lower, 'acidez frontal')
        if acidez_val is not None:
            self.acidez_frontal.set(acidez_val)
            if acidez_val:
                applied.append("✓ Acidez Frontal: Activada")
        
        # Markers Autenticidad
        auth_val = detectar_si_no(text_lower, 'autenticidad') or detectar_si_no(text_lower, 'markers autenticidad')
        if auth_val is not None:
            self.authenticity.set(auth_val)
            if auth_val:
                applied.append("✓ Autenticidad: Activada")
        
        # Variable Rewards
        rewards_val = detectar_si_no(text_lower, 'variable rewards') or detectar_si_no(text_lower, 'rewards')
        if rewards_val is not None:
            self.variable_rewards.set(rewards_val)
            if rewards_val:
                applied.append("✓ Variable Rewards: Activado")
        
        # Peak-End
        peak_val = detectar_si_no(text_lower, 'peak-end') or detectar_si_no(text_lower, 'peak end')
        if peak_val is not None:
            self.peak_end.set(peak_val)
            if peak_val:
                applied.append("✓ Peak-End: Activado")
        
        # Mostrar resumen
        if applied:
            messagebox.showinfo("Recomendaciones Aplicadas", 
                              f"✅ Se aplicaron las siguientes configuraciones:\n\n" + 
                              "\n".join(applied) +
                              "\n\n💡 Ahora solo introduce/ajusta el TEMA y haz clic en GENERAR.")
        else:
            messagebox.showwarning("Aplicación Parcial", 
                                  "⚠️ No se pudieron aplicar algunas recomendaciones.\n"
                                  "Revisa manualmente la configuración.")
    
    def parse_recommendations(self, text):
        """Parsea el texto de recomendaciones del asistente."""
        import re
        result = {}
        
        # Patrones para extraer información
        patterns = {
            'tema': [
                r'\*\*?TEMA[:\*]*\*?\s*(.+?)(?:\n|$)',
                r'- TEMA[:\s]+(.+?)(?:\n|$)',
                r'TEMA[:\s]+(.+?)(?:\n|$)',
            ],
            'nicho': [
                r'\*\*?NICHO[:\*]*\*?\s*(.+?)(?:\n|$)',
                r'- NICHO[:\s]+(.+?)(?:\n|$)',
                r'NICHO[:\s]+(.+?)(?:\n|$)',
            ],
            'tono': [
                r'\*\*?TONO RECOMENDADO[:\*]*\*?\s*(.+?)(?:\s*-|\n|$)',
                r'- TONO RECOMENDADO[:\s]+(.+?)(?:\s*-|\n|$)',
                r'TONO[:\s]+(conversacional|formal|humorístico|humoristico|dramático|dramatico|misterioso|energético|energetico)',
            ],
            'hook': [
                r'\*\*hook principal[:\*]*\*?\s*([^\n\-]+)',
                r'hook principal[:\s]+([^\n\-]+)',
                r'hook[:\s]+([🔍⚡📖👥⏰🦋🔢❓🔓🤝][^\n\-]+)',
            ],
            'estructura': [
                r'\*\*estructura[:\*]*\*?\s*([^\n\-]+)',
                r'estructura[:\s]+([^\n\-]+)',
                r'estructura[:\s]+([🎭💢📢⭕🐱🦸🌉🎌][^\n\-]+)',
            ],
            'arco': [
                r'\*\*arco emocional[:\*]*\*?\s*([^\n\-]+)',
                r'arco emocional[:\s]+([^\n\-]+)',
                r'arco[:\s]+([🕳️📈📉👸🎭⬆️⬇️][^\n\-]+)',
            ],
            'titulo': [
                r'\*\*f[óo]rmula de t[íi]tulo[:\*]*\*?\s*([^\n\-]+)',
                r'f[óo]rmula[:\s]+([^\n]+)',
                r't[íi]tulo[:\s]+([🔍⚠️📋📚🦋❓][^\n\-]+)',
            ],
            'cta': [
                r'\*\*cta[:\*]*\*?\s*([^\n\-]+)',
                r'call.to.action[:\s]+([^\n\-]+)',
                r'cta[:\s]+([💬🔔❤️📤][^\n\-]+)',
            ],
            'musica': [
                r'\*\*m[úu]sica[:\*]*\*?\s*([^\n\-]+)',
                r'm[úu]sica[:\s]+([^\n\-]+)',
                r'instrumental[:\s]+([🎭🏔️⚡💔🔮🎌👻🤖][^\n\-]+)',
            ],
        }
        
        # Extraer valores individuales
        for key, pattern_list in patterns.items():
            for pattern in pattern_list:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    result[key] = match.group(1).strip()
                    break
        
        # Extraer listas buscando directamente las opciones conocidas en el texto
        text_lower = text.lower()
        
        # Activadores - buscar cada opción conocida en el texto
        activadores_keywords = {
            '🔍 Curiosidad': ['curiosidad', '🔍'],
            '🤯 Asombro': ['asombro', '🤯'],
            '😤 Ira': ['ira', '😤', 'rabia', 'enfado'],
            '⏳ FOMO': ['fomo', '⏳', 'miedo a perderse'],
            '💸 Aversión Pérdida': ['aversión', 'pérdida', '💸', 'aversion', 'perdida'],
            '😰 Ansiedad': ['ansiedad', '😰'],
            '❤️ Empatía': ['empatía', '❤️', 'empatia'],
            '🏆 Orgullo': ['orgullo', '🏆'],
            '😢 Tristeza': ['tristeza', '😢']
        }
        result['activadores'] = []
        for key, keywords in activadores_keywords.items():
            if any(kw in text_lower or kw in text for kw in keywords):
                result['activadores'].append(key)
        
        # Cialdini - buscar cada opción conocida en el texto
        cialdini_keywords = {
            '🎁 Reciprocidad': ['reciprocidad', '🎁'],
            '✅ Compromiso': ['compromiso', '✅', 'consistencia'],
            '👥 Prueba Social': ['prueba social', '👥', 'social proof'],
            '🎓 Autoridad': ['autoridad', '🎓'],
            '😊 Simpatía': ['simpatía', '😊', 'simpatia'],
            '⛔ Escasez': ['escasez', '⛔', '⚡'],
            '🤝 Unidad': ['unidad', '🤝']
        }
        result['cialdini'] = []
        for key, keywords in cialdini_keywords.items():
            if any(kw in text_lower or kw in text for kw in keywords):
                result['cialdini'].append(key)
        
        # Cliffhangers - buscar cada opción conocida en el texto
        cliffhangers_keywords = {
            '🔓 Revelación': ['revelación', '🔓', 'revelacion'],
            '⚠️ Peligro': ['peligro', '⚠️'],
            '🔀 Decisión': ['decisión', '🔀', 'decision'],
            '🔮 Misterio': ['misterio', '🔮'],
            '🎁 Promesa': ['promesa', '🎁']
        }
        result['cliffhangers'] = []
        for key, keywords in cliffhangers_keywords.items():
            if any(kw in text_lower or kw in text for kw in keywords):
                result['cliffhangers'].append(key)
        
        # ═══════════════════════════════════════════════════════════════
        # SISTEMAS AVANZADOS
        # ═══════════════════════════════════════════════════════════════
        
        # Ángulo Único - buscar patrones
        angulo_patterns = [
            r'\*\*[áa]ngulo [úu]nico[:\*]*\*?\s*([^\n\-]+)',
            r'[áa]ngulo[:\s]+([🔥🤔🔍📊⚔️🕳️😱🎭⏰💀][^\n\-]+)',
        ]
        for pattern in angulo_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                result['angulo'] = match.group(1).strip()
                break
        
        # Curva Neuroquímica - buscar patrones
        curva_patterns = [
            r'\*\*curva neuroqu[íi]mica[:\*]*\*?\s*([^\n\-]+)',
            r'curva[:\s]+([🎢⚡🔥🌅💪][^\n\-]+)',
        ]
        for pattern in curva_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                result['curva_neuro'] = match.group(1).strip()
                break
        
        # Dual Story - buscar patrones
        dual_patterns = [
            r'\*\*dual story[:\*]*\*?\s*([^\n\-]+)',
            r'dual story[:\s]+([🎭⚔️📖🔍][^\n\-]+)',
        ]
        for pattern in dual_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                result['dual_story'] = match.group(1).strip()
                break
        
        return result
    
    def extract_list_items(self, text):
        """Extrae items de una lista del texto (legacy, ya no se usa)."""
        return []
    
    def normalize_text(self, text):
        """Normaliza texto para comparación."""
        import unicodedata
        if not text:
            return ""
        # Remover acentos y convertir a minúsculas
        text = text.lower().strip()
        # Mantener emojis pero normalizar texto
        result = ""
        for char in text:
            if unicodedata.category(char).startswith('So'):  # Symbol, other (emojis)
                result += char
            else:
                try:
                    result += unicodedata.normalize('NFD', char).encode('ascii', 'ignore').decode('ascii')
                except Exception:
                    result += char  # Mantener caracter original si falla normalización
        return result
    
    def find_best_match(self, search_text, options):
        """Encuentra la mejor coincidencia en una lista de opciones."""
        if not search_text:
            return None
        
        search_normalized = self.normalize_text(search_text)
        
        # Primero buscar coincidencia exacta de emoji
        for option in options:
            # Extraer emoji del texto de búsqueda
            search_emojis = [c for c in search_text if ord(c) > 127]
            option_emojis = [c for c in option if ord(c) > 127]
            
            if search_emojis and option_emojis:
                if search_emojis[0] == option_emojis[0]:
                    return option
        
        # Buscar por palabras clave
        keywords = {
            'curiosidad': '🔍 Curiosidad',
            'controversia': '⚡ Controversia',
            'historia': '📖 Historia Personal',
            'prueba social': '👥 Prueba Social',
            'urgencia': '⏰ Urgencia',
            'transformacion': '🦋 Transformación',
            'numero': '🔢 Número Específico',
            'pregunta': '❓ Pregunta',
            'secreto': '🔓 Secreto',
            'empatia': '🤝 Empatía',
            '3 actos': '🎭 3 Actos (Simple)',
            'tres actos': '🎭 3 Actos (Simple)',
            'pas': '💢 PAS (Problema-Solución)',
            'problema': '💢 PAS (Problema-Solución)',
            'aida': '📢 AIDA (Marketing)',
            'story circle': '⭕ Story Circle (8 pasos)',
            'save the cat': '🐱 Save the Cat (15 beats)',
            'heroe': '🦸 Viaje del Héroe (12 etapas)',
            'bab': '🌉 BAB (Antes-Después)',
            'kishotenketsu': '🎌 Kishotenketsu (Sin conflicto)',
            'man in a hole': '🕳️ Man in a Hole (⬇️⬆️) - EL MÁS COMÚN',
            'ascenso': '📈 Ascenso Continuo (⬆️)',
            'tragedia': '📉 Tragedia (⬇️)',
            'cenicienta': '👸 Cenicienta (⬆️⬇️⬆️)',
            'ovidio': '🎭 Ovidio (⬆️⬇️)',
            'curiosity gap': '🔍 Curiosity Gap',
            'negativo': '⚠️ Negativo (+63% CTR)',
            'lista': '📋 Número + Lista',
            'how-to': '📚 How-To',
            'comentarios': '💬 Comentarios',
            'suscripcion': '🔔 Suscripción',
            'likes': '❤️ Likes/Saves',
            'compartir': '📤 Compartir',
            'tension': '🎭 Tensión/Drama',
            'drama': '🎭 Tensión/Drama',
            'epico': '🏔️ Épico/Inspiracional',
            'inspiracional': '🏔️ Épico/Inspiracional',
            'energia': '⚡ Energía/Acción',
            'accion': '⚡ Energía/Acción',
            'emotivo': '💔 Emotivo',
            'misterio': '🔮 Misterio',
            'anime': '🎌 Anime Épico',
            'terror': '👻 Terror',
            'tech': '🤖 Tech/Futurista',
            'asombro': '🤯 Asombro',
            'ira': '😤 Ira',
            'fomo': '⏳ FOMO',
            'ansiedad': '😰 Ansiedad',
            'orgullo': '🏆 Orgullo',
            'tristeza': '😢 Tristeza',
            'reciprocidad': '🎁 Reciprocidad',
            'compromiso': '✅ Compromiso',
            'autoridad': '🎓 Autoridad',
            'simpatia': '😊 Simpatía',
            'escasez': '⛔ Escasez',
            'unidad': '🤝 Unidad',
            'revelacion': '🔓 Revelación',
            'peligro': '⚠️ Peligro',
            'decision': '🔀 Decisión',
            'promesa': '🎁 Promesa',
        }
        
        for keyword, value in keywords.items():
            if keyword in search_normalized and value in options:
                return value
        
        # Buscar coincidencia parcial
        for option in options:
            option_normalized = self.normalize_text(option)
            if search_normalized in option_normalized or option_normalized in search_normalized:
                return option
        
        return None

    # ═══════════════════════════════════════════════════════════════════════════
    # PESTAÑA HISTORIAL
    # ═══════════════════════════════════════════════════════════════════════════
    
    def create_historial_tab(self):
        """Pestaña de historial de guiones generados - MODERNIZADA CTk."""
        # Scrollable frame moderno
        scrollable = ctk.CTkScrollableFrame(
            self.tab_historial,
            fg_color=COLORS["bg_dark"],
            scrollbar_button_color=COLORS["bg_card"],
            scrollbar_button_hover_color=COLORS["primary"]
        )
        scrollable.pack(fill='both', expand=True, padx=5, pady=5)

        main = ctk.CTkFrame(scrollable, fg_color="transparent")
        main.pack(fill='both', expand=True, padx=20, pady=20)

        # Header
        header = ctk.CTkFrame(main, fg_color="transparent")
        header.pack(fill='x', pady=(0, 20))

        ctk.CTkLabel(header, text="📚 HISTORIAL DE GUIONES",
                    font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"),
                    text_color=COLORS["primary"]).pack(side='left')

        # Botón refrescar
        ctk.CTkButton(header, text="🔄 Actualizar", command=self._refrescar_historial,
                     fg_color=COLORS["bg_card"], hover_color=COLORS["bg_card_alt"],
                     text_color=COLORS["text"], font=ctk.CTkFont(family="Segoe UI", size=11),
                     corner_radius=8, height=35, width=120).pack(side='right')

        # Verificar disponibilidad
        if not HISTORIAL_DISPONIBLE:
            ctk.CTkLabel(main, text="⚠️ Sistema de historial no disponible",
                        font=ctk.CTkFont(family="Segoe UI", size=14),
                        text_color=COLORS["error"]).pack(pady=20)
            ctk.CTkLabel(main, text="Verifica que guiones_historial.py esté en modules/",
                        font=ctk.CTkFont(family="Segoe UI", size=11),
                        text_color=COLORS["text_secondary"]).pack()
            return

        # Estadísticas
        stats_frame = ctk.CTkFrame(main, fg_color=COLORS["bg_card"], corner_radius=10)
        stats_frame.pack(fill='x', pady=(0, 15))

        stats_inner = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_inner.pack(fill='x', padx=20, pady=15)

        self.historial_stats_label = ctk.CTkLabel(stats_inner, text="Cargando estadísticas...",
                                                  font=ctk.CTkFont(family="Segoe UI", size=12),
                                                  text_color=COLORS["cyan"])
        self.historial_stats_label.pack(anchor='w')

        # Card para lista de guiones
        lista_card = ctk.CTkFrame(main, fg_color=COLORS["bg_card"], corner_radius=12)
        lista_card.pack(fill='both', expand=True, pady=10)

        lista_header = ctk.CTkLabel(lista_card, text=" Guiones Recientes ",
                                   font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                                   text_color=COLORS["cyan"])
        lista_header.pack(anchor='w', padx=15, pady=(10, 5))

        # Frame interno para Treeview (se mantiene ttk porque CTk no tiene equivalente)
        lista_frame = ctk.CTkFrame(lista_card, fg_color=COLORS["bg_input"], corner_radius=8)
        lista_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Treeview para la lista - columnas ampliadas
        columns = ('fecha', 'hora', 'tema', 'nicho', 'estructura', 'palabras', 'duracion', 'prediccion')
        self.historial_tree = ttk.Treeview(lista_frame, columns=columns, show='headings', height=15)

        self.historial_tree.heading('fecha', text='Fecha')
        self.historial_tree.heading('hora', text='Hora')
        self.historial_tree.heading('tema', text='Tema')
        self.historial_tree.heading('nicho', text='Nicho')
        self.historial_tree.heading('estructura', text='Estructura')
        self.historial_tree.heading('palabras', text='Palabras')
        self.historial_tree.heading('duracion', text='Duracion')
        self.historial_tree.heading('prediccion', text='Prediccion')

        self.historial_tree.column('fecha', width=90)
        self.historial_tree.column('hora', width=60)
        self.historial_tree.column('tema', width=200)
        self.historial_tree.column('nicho', width=100)
        self.historial_tree.column('estructura', width=100)
        self.historial_tree.column('palabras', width=70)
        self.historial_tree.column('duracion', width=70)
        self.historial_tree.column('prediccion', width=90)
        
        tree_scroll = ttk.Scrollbar(lista_frame, orient="vertical", command=self.historial_tree.yview)
        self.historial_tree.configure(yscrollcommand=tree_scroll.set)
        
        self.historial_tree.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        tree_scroll.pack(side='right', fill='y')
        
        # Botones de accion - primera fila
        btn_frame = ctk.CTkFrame(main, fg_color="transparent")
        btn_frame.pack(fill='x', pady=10)

        ctk.CTkButton(btn_frame, text="👁️ Ver Guion", command=self._ver_guion_historial,
                     fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                     text_color="white", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                     corner_radius=8, height=38, width=120).pack(side='left', padx=5)

        ctk.CTkButton(btn_frame, text="📋 Copiar", command=self._copiar_guion_historial,
                     fg_color=COLORS["cyan"], hover_color=COLORS["info"],
                     text_color="black", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                     corner_radius=8, height=38, width=100).pack(side='left', padx=5)

        ctk.CTkButton(btn_frame, text="⚙️ Cargar Config", command=self._cargar_config_historial,
                     fg_color=COLORS["success"], hover_color="#059669",
                     text_color="black", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                     corner_radius=8, height=38, width=130).pack(side='left', padx=5)

        ctk.CTkButton(btn_frame, text="🗑️ Eliminar", command=self._eliminar_guion_historial,
                     fg_color=COLORS["error"], hover_color="#dc2626",
                     text_color="white", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                     corner_radius=8, height=38, width=100).pack(side='right', padx=5)

        # Botones de exportacion - segunda fila
        export_frame = ctk.CTkFrame(main, fg_color="transparent")
        export_frame.pack(fill='x', pady=(0, 10))

        ctk.CTkLabel(export_frame, text="Exportar historial:",
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS["text_secondary"]).pack(side='left', padx=5)

        ctk.CTkButton(export_frame, text="📤 JSON", command=self._exportar_historial_json,
                     fg_color=COLORS["warning"], hover_color="#d97706",
                     text_color="black", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                     corner_radius=8, height=38, width=100).pack(side='left', padx=5)

        ctk.CTkButton(export_frame, text="📄 TXT", command=self._exportar_historial_txt,
                     fg_color=COLORS["warning"], hover_color="#d97706",
                     text_color="black", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                     corner_radius=8, height=38, width=100).pack(side='left', padx=5)

        ctk.CTkButton(export_frame, text="📥 Seleccionado", command=self._exportar_guion_individual,
                     fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                     text_color="white", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                     corner_radius=8, height=38, width=140).pack(side='left', padx=5)
        
        # Cargar datos iniciales
        self._refrescar_historial()
    
    def _refrescar_historial(self):
        """Actualiza la lista de guiones del historial."""
        if not HISTORIAL_DISPONIBLE:
            return
        
        # Limpiar lista
        for item in self.historial_tree.get_children():
            self.historial_tree.delete(item)
        
        # Obtener estadisticas
        stats = historial_guiones.obtener_estadisticas()
        self.historial_stats_label.configure(
            text=f"Total: {stats['total_guiones']} guiones | "
                 f"Publicados: {stats['publicados']} | "
                 f"Con metricas: {stats['con_metricas']}"
        )
        
        # Cargar guiones
        guiones = historial_guiones.listar_guiones(limite=50)
        for guion in guiones:
            # Fecha y hora separadas
            fecha_completa = guion.get('fecha', '')
            if fecha_completa:
                fecha = fecha_completa[:10]  # YYYY-MM-DD
                hora = fecha_completa[11:16] if len(fecha_completa) > 16 else ''  # HH:MM
            else:
                fecha = 'N/A'
                hora = ''

            tema = guion['config'].get('tema', 'Sin tema')[:35]
            nicho = guion['config'].get('nicho', '-')[:15]
            estructura = guion['config'].get('estructura', 'N/A')[:12]
            palabras = guion.get('palabras', 0)

            # Calcular duracion estimada
            duracion_min = palabras // 150
            duracion_seg = (palabras % 150) * 60 // 150
            duracion = f"{duracion_min}m {duracion_seg}s"

            # Prediccion
            pred = guion.get('prediccion')
            if pred:
                pred_text = pred.get('resultado', 'N/A')[:10]
            else:
                pred_text = '-'

            self.historial_tree.insert('', 'end', iid=guion['id'],
                                       values=(fecha, hora, tema, nicho, estructura, palabras, duracion, pred_text))

    def _get_selected_guion_id(self):
        """Obtiene el ID del guión seleccionado."""
        selection = self.historial_tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecciona un guión de la lista")
            return None
        return selection[0]
    
    def _ver_guion_historial(self):
        """Muestra el guion seleccionado en una ventana con informacion detallada."""
        guion_id = self._get_selected_guion_id()
        if not guion_id:
            return

        guion = historial_guiones.obtener_guion(guion_id)
        if not guion:
            return

        config = guion.get('config', {})
        palabras = guion.get('palabras', 0)
        duracion_min = palabras // 150
        duracion_seg = (palabras % 150) * 60 // 150

        # Crear ventana
        ventana = tk.Toplevel(self.root)
        ventana.title(f"Guion: {config.get('tema', 'Sin tema')[:50]}")
        ventana.geometry("900x700")
        ventana.configure(bg='#0f0f1a')

        # Header con titulo
        header = tk.Frame(ventana, bg='#1a1a2e', padx=15, pady=10)
        header.pack(fill='x', padx=10, pady=(10, 5))

        tk.Label(header, text=config.get('tema', 'Sin tema'),
                bg='#1a1a2e', fg='#8b5cf6', font=('Segoe UI', 14, 'bold'),
                wraplength=800).pack(anchor='w')

        # Info detallada - primera fila
        info1 = tk.Frame(ventana, bg='#1a1a2e', padx=15, pady=8)
        info1.pack(fill='x', padx=10, pady=2)

        fecha_str = guion.get('fecha', 'N/A')[:19]
        tk.Label(info1, text=f"Fecha: {fecha_str}", bg='#1a1a2e', fg='#00d4ff',
                font=('Segoe UI', 10)).pack(side='left')
        tk.Label(info1, text=f"Palabras: {palabras}", bg='#1a1a2e', fg='#888888',
                font=('Segoe UI', 10)).pack(side='left', padx=20)
        tk.Label(info1, text=f"Duracion: {duracion_min}m {duracion_seg}s", bg='#1a1a2e', fg='#888888',
                font=('Segoe UI', 10)).pack(side='left', padx=20)

        # Info detallada - segunda fila
        info2 = tk.Frame(ventana, bg='#1a1a2e', padx=15, pady=8)
        info2.pack(fill='x', padx=10, pady=2)

        nicho = config.get('nicho', '-')
        estructura = config.get('estructura', '-')
        hook = config.get('hook', '-')

        tk.Label(info2, text=f"Nicho: {nicho}", bg='#1a1a2e', fg='#22c55e',
                font=('Segoe UI', 10)).pack(side='left')
        tk.Label(info2, text=f"Estructura: {estructura}", bg='#1a1a2e', fg='#f59e0b',
                font=('Segoe UI', 10)).pack(side='left', padx=20)
        tk.Label(info2, text=f"Hook: {hook[:25]}..." if len(hook) > 25 else f"Hook: {hook}",
                bg='#1a1a2e', fg='#a855f7', font=('Segoe UI', 10)).pack(side='left', padx=20)

        # Prediccion si existe
        pred = guion.get('prediccion')
        if pred:
            info3 = tk.Frame(ventana, bg='#1a1a2e', padx=15, pady=8)
            info3.pack(fill='x', padx=10, pady=2)

            resultado = pred.get('resultado', 'N/A')
            fichas = f"{pred.get('fichas_pasadas', 0)}/{pred.get('fichas_total', 7)}"

            # Color segun resultado
            if 'VIRAL' in resultado.upper():
                color_pred = '#22c55e'
            elif 'SOLID' in resultado.upper():
                color_pred = '#f59e0b'
            else:
                color_pred = '#ef4444'

            tk.Label(info3, text=f"Prediccion: {resultado}", bg='#1a1a2e', fg=color_pred,
                    font=('Segoe UI', 10, 'bold')).pack(side='left')
            tk.Label(info3, text=f"Fichas: {fichas}", bg='#1a1a2e', fg='#888888',
                    font=('Segoe UI', 10)).pack(side='left', padx=20)

            if pred.get('views_min') and pred.get('views_max'):
                tk.Label(info3, text=f"Views est.: {pred.get('views_min'):,} - {pred.get('views_max'):,}",
                        bg='#1a1a2e', fg='#00d4ff', font=('Segoe UI', 10)).pack(side='left', padx=20)

        # Separador
        tk.Frame(ventana, bg='#333', height=2).pack(fill='x', padx=10, pady=10)

        # Texto del guion
        text = scrolledtext.ScrolledText(ventana, bg='#16213e', fg='white',
                                         font=('Consolas', 11), wrap='word')
        text.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        text.insert('1.0', guion.get('guion', 'Sin contenido'))
        text.config(state='disabled')
    
    def _copiar_guion_historial(self):
        """Copia el guión seleccionado al portapapeles."""
        guion_id = self._get_selected_guion_id()
        if not guion_id:
            return
        
        guion = historial_guiones.obtener_guion(guion_id)
        if guion:
            self.root.clipboard_clear()
            self.root.clipboard_append(guion.get('guion', ''))
            messagebox.showinfo("Copiado", "✅ Guión copiado al portapapeles")
    
    def _cargar_config_historial(self):
        """Carga la configuración del guión seleccionado en el asistente."""
        guion_id = self._get_selected_guion_id()
        if not guion_id:
            return
        
        guion = historial_guiones.obtener_guion(guion_id)
        if not guion:
            return
        
        config = guion.get('config', {})
        
        # Cargar tema
        if hasattr(self, 'assistant_tema') and config.get('tema'):
            self.assistant_tema.delete(0, tk.END)
            self.assistant_tema.insert(0, config['tema'])
        
        messagebox.showinfo("Cargado", "✅ Configuración cargada en el asistente.\n\nVe a la pestaña '🚀 EMPEZAR AQUÍ'")
        self.tabview.set("🚀 EMPEZAR AQUÍ")  # Ir al asistente
    
    def _eliminar_guion_historial(self):
        """Elimina el guion seleccionado."""
        guion_id = self._get_selected_guion_id()
        if not guion_id:
            return

        if messagebox.askyesno("Confirmar", "Eliminar este guion del historial?"):
            if historial_guiones.eliminar_guion(guion_id):
                self._refrescar_historial()
                messagebox.showinfo("Eliminado", "Guion eliminado correctamente")

    def _exportar_historial_json(self):
        """Exporta todo el historial a un archivo JSON."""
        if not HISTORIAL_DISPONIBLE:
            messagebox.showerror("Error", "Sistema de historial no disponible")
            return

        from tkinter import filedialog
        import json
        from datetime import datetime

        # Obtener todos los guiones
        guiones = historial_guiones.listar_guiones(limite=500)

        if not guiones:
            messagebox.showwarning("Aviso", "No hay guiones en el historial para exportar")
            return

        # Dialogo para guardar archivo
        fecha_actual = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_default = f"historial_guiones_{fecha_actual}.json"

        archivo = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("Archivos JSON", "*.json"), ("Todos los archivos", "*.*")],
            initialfile=nombre_default,
            title="Exportar historial a JSON"
        )

        if not archivo:
            return

        try:
            # Preparar datos para exportacion
            datos_export = {
                "exportado": datetime.now().isoformat(),
                "total_guiones": len(guiones),
                "estadisticas": historial_guiones.obtener_estadisticas(),
                "guiones": guiones
            }

            with open(archivo, 'w', encoding='utf-8') as f:
                json.dump(datos_export, f, ensure_ascii=False, indent=2)

            messagebox.showinfo(
                "Exportacion completada",
                f"Historial exportado correctamente\n\n"
                f"Archivo: {archivo}\n"
                f"Guiones exportados: {len(guiones)}"
            )
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {e}")

    def _exportar_historial_txt(self):
        """Exporta todo el historial a un archivo TXT legible."""
        if not HISTORIAL_DISPONIBLE:
            messagebox.showerror("Error", "Sistema de historial no disponible")
            return

        from tkinter import filedialog
        from datetime import datetime

        # Obtener todos los guiones
        guiones = historial_guiones.listar_guiones(limite=500)

        if not guiones:
            messagebox.showwarning("Aviso", "No hay guiones en el historial para exportar")
            return

        # Dialogo para guardar archivo
        fecha_actual = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_default = f"historial_guiones_{fecha_actual}.txt"

        archivo = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")],
            initialfile=nombre_default,
            title="Exportar historial a TXT"
        )

        if not archivo:
            return

        try:
            with open(archivo, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("HISTORIAL DE GUIONES - STUD.I.A\n")
                f.write(f"Exportado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total de guiones: {len(guiones)}\n")
                f.write("=" * 80 + "\n\n")

                for i, guion in enumerate(guiones, 1):
                    # Informacion del guion
                    fecha = guion.get('fecha', 'N/A')[:19]
                    config = guion.get('config', {})
                    tema = config.get('tema', 'Sin tema')
                    nicho = config.get('nicho', '-')
                    estructura = config.get('estructura', '-')
                    palabras = guion.get('palabras', 0)
                    duracion_min = palabras // 150
                    duracion_seg = (palabras % 150) * 60 // 150

                    f.write("-" * 80 + "\n")
                    f.write(f"GUION #{i}\n")
                    f.write("-" * 80 + "\n")
                    f.write(f"ID: {guion.get('id', 'N/A')}\n")
                    f.write(f"Fecha: {fecha}\n")
                    f.write(f"Tema: {tema}\n")
                    f.write(f"Nicho: {nicho}\n")
                    f.write(f"Estructura: {estructura}\n")
                    f.write(f"Palabras: {palabras}\n")
                    f.write(f"Duracion estimada: {duracion_min}m {duracion_seg}s\n")

                    # Prediccion si existe
                    pred = guion.get('prediccion')
                    if pred:
                        f.write(f"Prediccion: {pred.get('resultado', 'N/A')}\n")
                        f.write(f"Fichas: {pred.get('fichas_pasadas', 0)}/{pred.get('fichas_total', 7)}\n")

                    f.write("\n--- CONTENIDO DEL GUION ---\n\n")
                    f.write(guion.get('guion', 'Sin contenido'))
                    f.write("\n\n")

            messagebox.showinfo(
                "Exportacion completada",
                f"Historial exportado correctamente\n\n"
                f"Archivo: {archivo}\n"
                f"Guiones exportados: {len(guiones)}"
            )
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {e}")

    def _exportar_guion_individual(self):
        """Exporta el guion seleccionado a JSON o TXT."""
        guion_id = self._get_selected_guion_id()
        if not guion_id:
            return

        guion = historial_guiones.obtener_guion(guion_id)
        if not guion:
            messagebox.showerror("Error", "No se pudo obtener el guion")
            return

        from tkinter import filedialog
        import json
        from datetime import datetime

        # Preparar nombre del archivo
        tema = guion['config'].get('tema', 'guion')[:30]
        tema_limpio = "".join(c for c in tema if c.isalnum() or c in (' ', '-', '_')).strip()
        tema_limpio = tema_limpio.replace(' ', '_')

        archivo = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[
                ("Archivo JSON", "*.json"),
                ("Archivo de texto", "*.txt"),
                ("Todos los archivos", "*.*")
            ],
            initialfile=f"guion_{tema_limpio}",
            title="Exportar guion"
        )

        if not archivo:
            return

        try:
            # Calcular duracion
            palabras = guion.get('palabras', 0)
            duracion_min = palabras // 150
            duracion_seg = (palabras % 150) * 60 // 150

            if archivo.endswith('.json'):
                # Exportar como JSON
                datos = {
                    "exportado": datetime.now().isoformat(),
                    "guion": guion,
                    "info_adicional": {
                        "duracion_estimada": f"{duracion_min}m {duracion_seg}s",
                        "palabras": palabras
                    }
                }
                with open(archivo, 'w', encoding='utf-8') as f:
                    json.dump(datos, f, ensure_ascii=False, indent=2)
            else:
                # Exportar como TXT
                config = guion.get('config', {})
                with open(archivo, 'w', encoding='utf-8') as f:
                    f.write("=" * 60 + "\n")
                    f.write("GUION EXPORTADO - STUD.I.A\n")
                    f.write("=" * 60 + "\n\n")
                    f.write(f"Fecha de creacion: {guion.get('fecha', 'N/A')[:19]}\n")
                    f.write(f"Tema: {config.get('tema', 'Sin tema')}\n")
                    f.write(f"Nicho: {config.get('nicho', '-')}\n")
                    f.write(f"Estructura: {config.get('estructura', '-')}\n")
                    f.write(f"Palabras: {palabras}\n")
                    f.write(f"Duracion estimada: {duracion_min}m {duracion_seg}s\n")

                    pred = guion.get('prediccion')
                    if pred:
                        f.write(f"\nPrediccion: {pred.get('resultado', 'N/A')}\n")

                    f.write("\n" + "-" * 60 + "\n")
                    f.write("CONTENIDO\n")
                    f.write("-" * 60 + "\n\n")
                    f.write(guion.get('guion', 'Sin contenido'))

            messagebox.showinfo(
                "Exportacion completada",
                f"Guion exportado correctamente\n\nArchivo: {archivo}"
            )
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {e}")

    def _guardar_en_historial(self, guion_texto: str, prediccion: dict = None, notificar: bool = True):
        """Guarda el guión actual en el historial.

        Args:
            guion_texto: El texto del guion a guardar
            prediccion: Diccionario con la prediccion del scorer (opcional)
            notificar: Si True, muestra notificacion al usuario
        """
        if not HISTORIAL_DISPONIBLE:
            return

        # Recopilar configuración actual
        config_actual = {
            'tema': self.assistant_tema.get() if hasattr(self, 'assistant_tema') else '',
            'estructura': self.estructura_var.get() if hasattr(self, 'estructura_var') else '',
            'hook': self.hook_var.get() if hasattr(self, 'hook_var') else '',
            'arco': self.arco_var.get() if hasattr(self, 'arco_var') else '',
            'nicho': self.assistant_nicho.get() if hasattr(self, 'assistant_nicho') else '',
        }

        try:
            guion_id = historial_guiones.guardar_guion(config_actual, guion_texto, prediccion)
            logger.info(f"Guion guardado en historial: {guion_id}")

            # Notificar al usuario
            if notificar:
                palabras = len(guion_texto.split())
                duracion_min = palabras // 150
                duracion_seg = (palabras % 150) * 60 // 150
                tema = config_actual.get('tema', 'Sin tema')[:30]

                # Mostrar notificacion no bloqueante
                self._mostrar_notificacion_historial(
                    f"Guion guardado en historial\n"
                    f"Tema: {tema}...\n"
                    f"Palabras: {palabras} | Duracion: {duracion_min}m {duracion_seg}s"
                )

            # Refrescar historial si existe
            if hasattr(self, 'historial_tree'):
                self._refrescar_historial()

        except Exception as e:
            logger.warning(f"Error guardando en historial: {e}")

    def _mostrar_notificacion_historial(self, mensaje: str, duracion: int = 3000):
        """Muestra una notificacion temporal no bloqueante.

        Args:
            mensaje: Texto a mostrar
            duracion: Tiempo en milisegundos antes de cerrar automaticamente
        """
        notif = tk.Toplevel(self.root)
        notif.overrideredirect(True)  # Sin bordes de ventana
        notif.configure(bg='#22c55e')

        # Posicionar en esquina inferior derecha
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        notif.geometry(f"+{screen_width - 350}+{screen_height - 150}")

        # Contenido
        frame = tk.Frame(notif, bg='#22c55e', padx=15, pady=10)
        frame.pack()

        tk.Label(frame, text="Historial", bg='#22c55e', fg='white',
                font=('Segoe UI', 10, 'bold')).pack(anchor='w')
        tk.Label(frame, text=mensaje, bg='#22c55e', fg='white',
                font=('Segoe UI', 9), justify='left').pack(anchor='w', pady=(5, 0))

        # Auto-cerrar despues de la duracion
        notif.after(duracion, notif.destroy)
    
    def guardar_en_historial_manual(self):
        """
        Guarda el guión del output en el historial CON VALIDACIÓN COMPLETA.
        - Valida título con datos 62B
        - Evalúa guion con sistema 7 Fichas
        - Muestra resumen de predicción
        - Guarda todo en historial
        """
        # Obtener contenido del output
        contenido = self.output.get('1.0', 'end-1c').strip()
        
        if not contenido or len(contenido) < 100:
            messagebox.showwarning("Aviso", "No hay guión suficiente para guardar.\n\nPega tu guión generado en el área de OUTPUT.")
            return
        
        if not HISTORIAL_DISPONIBLE:
            messagebox.showerror("Error", "Sistema de historial no disponible.\n\nVerifica que guiones_historial.py esté en modules/")
            return
        
        # ═══════════════════════════════════════════════════════════════════
        # EXTRAER TÍTULO
        # ═══════════════════════════════════════════════════════════════════
        titulo = ""
        
        # Intentar extraer del output (buscar "TÍTULO PRINCIPAL:" o similar)
        import re
        titulo_match = re.search(r'(?:TÍTULO PRINCIPAL|TÍTULO|Title)[:\s]*\n?([^\n]+)', contenido, re.IGNORECASE)
        if titulo_match:
            titulo = titulo_match.group(1).strip()
        
        # Si no, usar el campo del asistente
        if not titulo and hasattr(self, 'assistant_tema'):
            titulo = self.assistant_tema.get().strip()
        
        # Si aún no hay, pedir al usuario
        if not titulo:
            from tkinter import simpledialog
            titulo = simpledialog.askstring("Título", 
                "No encontré el título. Escríbelo para validar:",
                parent=self.root)
            if not titulo:
                titulo = "Sin título"
        
        # ═══════════════════════════════════════════════════════════════════
        # EXTRAER GUIÓN LIMPIO (para análisis)
        # ═══════════════════════════════════════════════════════════════════
        guion_limpio = contenido
        
        # Buscar sección "GUION LIMPIO PARA AUDIO" si existe
        guion_audio_match = re.search(r'GUION LIMPIO PARA AUDIO[:\s]*\n(.+?)(?:\n\n📺|$)', contenido, re.DOTALL | re.IGNORECASE)
        if guion_audio_match:
            guion_limpio = guion_audio_match.group(1).strip()
        else:
            # Buscar sección de GUION COMPLETO
            guion_completo_match = re.search(r'GUION COMPLETO[:\s]*\n(.+?)(?:\n\n🎨|ESTRUCTURA VISUAL|$)', contenido, re.DOTALL | re.IGNORECASE)
            if guion_completo_match:
                guion_limpio = guion_completo_match.group(1).strip()
        
        # ═══════════════════════════════════════════════════════════════════
        # DETECTAR SI ES SHORT O LARGO
        # ═══════════════════════════════════════════════════════════════════
        palabras = len(guion_limpio.split())
        es_short = palabras < 400  # Menos de 400 palabras = SHORT
        
        # También detectar por estructura
        if hasattr(self, 'estructura_var'):
            estructura = self.estructura_var.get()
            if 'SHORT' in estructura.upper():
                es_short = True
        
        # ═══════════════════════════════════════════════════════════════════
        # VALIDAR TÍTULO CON 62B
        # ═══════════════════════════════════════════════════════════════════
        titulo_validacion = None
        if SCORER_DISPONIBLE and validar_titulo_62b:
            nicho = ""
            if hasattr(self, 'assistant_nicho'):
                try:
                    nicho = self.assistant_nicho.get()
                except Exception:
                    pass  # Ignorar error al obtener nicho del widget
            titulo_validacion = validar_titulo_62b(titulo, nicho)
        
        # ═══════════════════════════════════════════════════════════════════
        # EVALUAR CON 7 FICHAS (solo shorts)
        # ═══════════════════════════════════════════════════════════════════
        prediccion = None
        if es_short and SCORER_DISPONIBLE and evaluar_short_rapido:
            nicho = ""
            if hasattr(self, 'assistant_nicho'):
                try:
                    nicho = self.assistant_nicho.get()
                except Exception:
                    pass  # Ignorar error al obtener nicho del widget
            prediccion = evaluar_short_rapido(guion_limpio, titulo, nicho)

        # ═══════════════════════════════════════════════════════════════════
        # DETECTAR CATALIZADOR VIRAL Y POSICIÓN DEL HOOK
        # ═══════════════════════════════════════════════════════════════════
        catalizador = None
        posicion_hook = None
        try:
            from modules.predictor_evolutivo.analizador_guion import detectar_catalizador, detectar_posicion_hook
            catalizador = detectar_catalizador(titulo, guion_limpio)
            posicion_hook = detectar_posicion_hook(guion_limpio)
            # Añadir a predicción si existe
            if prediccion:
                prediccion["catalizador"] = catalizador
                prediccion["posicion_hook"] = posicion_hook
        except Exception:
            pass  # Ignorar si no se puede importar
        
        # ═══════════════════════════════════════════════════════════════════
        # CONSTRUIR RESUMEN DE VALIDACIÓN
        # ═══════════════════════════════════════════════════════════════════
        resumen = f"""
═══════════════════════════════════════════════════════════════
📊 VALIDACIÓN AUTOMÁTICA - STUD.I.A
═══════════════════════════════════════════════════════════════

📝 TÍTULO: "{titulo}"
"""
        
        # Añadir validación 62B del título
        if titulo_validacion:
            score = titulo_validacion.get('score', 0)
            if score >= 90:
                emoji = "🟢"
                estado = "EXCELENTE"
            elif score >= 75:
                emoji = "🟡"
                estado = "BUENO"
            elif score >= 60:
                emoji = "🟠"
                estado = "MEJORABLE"
            else:
                emoji = "🔴"
                estado = "DÉBIL"
            
            metricas = titulo_validacion.get('metricas', {})
            resumen += f"""
{emoji} Score 62B: {score}/100 - {estado}
   • Palabras: {metricas.get('palabras', '?')} (óptimo: 5-6)
   • Caracteres: {metricas.get('caracteres', '?')} (óptimo: ≤30)
   • Tiene número: {'Sí ⚠️' if metricas.get('tiene_numero') else 'No ✅'}
   • Tiene pregunta: {'Sí ✅' if metricas.get('tiene_pregunta') else 'No'}
"""
            
            # Issues del título
            issues = titulo_validacion.get('issues', [])
            if issues:
                resumen += "\n   Análisis:\n"
                for issue in issues[:5]:
                    resumen += f"   {issue}\n"
        
        # Añadir predicción 7 Fichas (si es SHORT)
        if prediccion:
            resumen += f"""
═══════════════════════════════════════════════════════════════
🎯 PREDICCIÓN 7 FICHAS (SHORT)
═══════════════════════════════════════════════════════════════

{'🔥' if 'VIRAL' in prediccion.get('resultado', '') else '✅' if 'SOLID' in prediccion.get('resultado', '') else '⚠️'} Resultado: {prediccion.get('resultado', 'N/A')}
📊 Fichas: {prediccion.get('fichas_pasadas', 0)}/{prediccion.get('fichas_total', 7)}
👁️ Views estimadas: {prediccion.get('views_min', 0):,} - {prediccion.get('views_max', 0):,}
💬 Comentarios: {prediccion.get('comentarios_min', 0)} - {prediccion.get('comentarios_max', 0)}
🎣 Hook Capture: {prediccion.get('hook_capture', 0):.1f}%
📈 Retention: {prediccion.get('retention', 0):.1f}%
"""
            
            # Sugerencias
            sugerencias = prediccion.get('sugerencias', [])
            if sugerencias:
                resumen += "\n💡 Sugerencias:\n"
                for sug in sugerencias[:5]:
                    resumen += f"   • {sug}\n"

        # Añadir sección de catalizador (si está disponible)
        if catalizador:
            resumen += f"""
═══════════════════════════════════════════════════════════════
🧬 CATALIZADOR VIRAL
═══════════════════════════════════════════════════════════════

"""
            if catalizador.get("tiene_catalizador"):
                resumen += f"""✅ Tipo: {catalizador.get('tipo', 'N/A')}
📊 Score: {catalizador.get('score', 0)}/100
🎯 En título: {'SÍ (óptimo)' if catalizador.get('en_titulo') else 'NO - moverlo al título aumentaría engagement'}
🔍 Detectado: {', '.join(catalizador.get('encontrados', [])[:3])}
"""
            else:
                resumen += """⚠️ SIN CATALIZADOR VIRAL

Los shorts virales usan verbos de destrucción, exclusiones o
comparaciones extremas EN EL TÍTULO:

   • "X DESTRUYE todo lo que creías"
   • "TODOS murieron menos UNO"
   • "El PEOR personaje... y no está ni cerca"

💡 Añadir un catalizador puede aumentar +34% compartidos.
"""

        # Añadir sección de posición del hook (si está disponible)
        if posicion_hook:
            resumen += f"""
═══════════════════════════════════════════════════════════════
🎯 POSICIÓN DEL HOOK (dato validado: 616K vs 240K)
═══════════════════════════════════════════════════════════════

"""
            if posicion_hook.get("hook_al_inicio"):
                resumen += f"""✅ HOOK AL INICIO (patrón de 600K+ views)
📊 Score inicio: {posicion_hook.get('score_inicio', 0)}/100 | Score final: {posicion_hook.get('score_final', 0)}/100
"""
                if posicion_hook.get("tiene_tribal"):
                    resumen += "✅ Validación tribal detectada ('fans tienen razón')\n"
            else:
                problema = posicion_hook.get("problema", "Hook mal posicionado")
                sugerencia = posicion_hook.get("sugerencia", "")
                resumen += f"""⚠️ {problema}
📊 Score inicio: {posicion_hook.get('score_inicio', 0)}/100 | Score final: {posicion_hook.get('score_final', 0)}/100

💡 {sugerencia}

Ejemplo viral (616K):
"Kishimoto introdujo técnicas rotas y las mandó al olvido. Sin explicación."
"""

        if not prediccion:
            resumen += f"""
═══════════════════════════════════════════════════════════════
📄 INFO DEL GUION
═══════════════════════════════════════════════════════════════

📊 Palabras: {palabras}
⏱️ Duración estimada: {palabras // 150} min {(palabras % 150) * 60 // 150} seg
📺 Tipo: {'SHORT' if es_short else 'LARGO'}
"""
        
        # ═══════════════════════════════════════════════════════════════════
        # GUARDAR EN HISTORIAL
        # ═══════════════════════════════════════════════════════════════════
        config_actual = {
            'tema': titulo,
            'estructura': self.estructura_var.get() if hasattr(self, 'estructura_var') else ('SHORT' if es_short else 'LARGO'),
            'hook': self.hook_var.get() if hasattr(self, 'hook_var') else '',
            'arco': self.arco_var.get() if hasattr(self, 'arco_var') else '',
            'nicho': self.assistant_nicho.get() if hasattr(self, 'assistant_nicho') else '',
        }
        
        try:
            guion_id = historial_guiones.guardar_guion(config_actual, contenido, prediccion)
            resumen += f"""
═══════════════════════════════════════════════════════════════
✅ GUARDADO EN HISTORIAL
═══════════════════════════════════════════════════════════════

ID: {guion_id}
Fecha: {guion_id.split('_')[0]}

Ve a la pestaña 📚 Historial para ver todos tus guiones.
"""
        except Exception as e:
            resumen += f"\n\n❌ Error guardando: {e}"
        
        # ═══════════════════════════════════════════════════════════════════
        # MOSTRAR RESUMEN
        # ═══════════════════════════════════════════════════════════════════
        
        # Crear ventana de resumen
        ventana = tk.Toplevel(self.root)
        ventana.title("📊 Validación y Guardado - STUD.I.A")
        ventana.geometry("700x600")
        ventana.configure(bg='#0f0f1a')
        
        # Header
        tk.Label(ventana, text="📊 VALIDACIÓN COMPLETA", bg='#0f0f1a', fg='#8b5cf6',
                font=('Segoe UI', 16, 'bold')).pack(pady=15)
        
        # Texto del resumen
        texto = scrolledtext.ScrolledText(ventana, bg='#16213e', fg='#00ff00',
                                          font=('Consolas', 10), wrap='word')
        texto.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        texto.insert('1.0', resumen)
        texto.config(state='disabled')
        
        # Botones
        btn_frame = tk.Frame(ventana, bg='#0f0f1a')
        btn_frame.pack(fill='x', padx=15, pady=(0, 15))
        
        tk.Button(btn_frame, text="📋 Copiar Resumen", 
                 command=lambda: [self.root.clipboard_clear(), self.root.clipboard_append(resumen)],
                 bg='#00d4ff', fg='black', font=('Segoe UI', 10, 'bold'),
                 padx=15, pady=8).pack(side='left')
        
        tk.Button(btn_frame, text="✅ Cerrar", command=ventana.destroy,
                 bg='#22c55e', fg='black', font=('Segoe UI', 10, 'bold'),
                 padx=15, pady=8).pack(side='right')
        
        # Refrescar historial si está visible
        if hasattr(self, 'historial_tree'):
            self._refrescar_historial()
    
    def create_presets_tab(self):
        """Pestaña de presets recomendados - MODERNIZADA CTk."""
        # Scrollable frame moderno
        scrollable = ctk.CTkScrollableFrame(
            self.tab_presets,
            fg_color=COLORS["bg_dark"],
            scrollbar_button_color=COLORS["bg_card"],
            scrollbar_button_hover_color=COLORS["primary"]
        )
        scrollable.pack(fill='both', expand=True, padx=5, pady=5)

        main = ctk.CTkFrame(scrollable, fg_color="transparent")
        main.pack(fill='both', expand=True, padx=20, pady=20)

        ctk.CTkLabel(main, text="⭐ PRESETS RECOMENDADOS",
                    font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"),
                    text_color=COLORS["primary"]).pack(pady=(0, 5))
        ctk.CTkLabel(main, text="Haz clic en un preset para cargar la configuración completa automáticamente",
                    font=ctk.CTkFont(family="Segoe UI", size=12),
                    text_color=COLORS["text_secondary"]).pack(pady=(0, 20))

        # Grid de presets
        for name, preset in PRESETS.items():
            card = ctk.CTkFrame(main, fg_color=COLORS["bg_card"], corner_radius=12)
            card.pack(fill='x', pady=8)

            card_inner = ctk.CTkFrame(card, fg_color="transparent")
            card_inner.pack(fill='x', padx=20, pady=15)

            # Header
            header = ctk.CTkFrame(card_inner, fg_color="transparent")
            header.pack(fill='x')

            ctk.CTkLabel(header, text=name,
                        font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
                        text_color=COLORS["primary"]).pack(side='left')

            btn = ctk.CTkButton(header, text="📥 CARGAR PRESET",
                               command=lambda p=preset, n=name: self.load_preset(p, n),
                               fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                               text_color="white", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                               corner_radius=8, height=35, width=150)
            btn.pack(side='right')

            # Descripción
            ctk.CTkLabel(card_inner, text=preset['descripcion'],
                        font=ctk.CTkFont(family="Segoe UI", size=11),
                        text_color=COLORS["text_secondary"]).pack(anchor='w', pady=(5, 10))

            # Detalles
            details = ctk.CTkFrame(card_inner, fg_color="transparent")
            details.pack(fill='x')

            col1 = ctk.CTkFrame(details, fg_color="transparent")
            col1.pack(side='left', fill='both', expand=True)

            ctk.CTkLabel(col1, text=f"Hook: {preset['hook']}",
                        font=ctk.CTkFont(family="Segoe UI", size=10),
                        text_color=COLORS["text_muted"]).pack(anchor='w')
            ctk.CTkLabel(col1, text=f"Estructura: {preset['estructura']}",
                        font=ctk.CTkFont(family="Segoe UI", size=10),
                        text_color=COLORS["text_muted"]).pack(anchor='w')
            ctk.CTkLabel(col1, text=f"Arco: {preset['arco']}",
                        font=ctk.CTkFont(family="Segoe UI", size=10),
                        text_color=COLORS["text_muted"]).pack(anchor='w')

            col2 = ctk.CTkFrame(details, fg_color="transparent")
            col2.pack(side='left', fill='both', expand=True)

            ctk.CTkLabel(col2, text=f"Activadores: {', '.join(preset['activadores'])}",
                        font=ctk.CTkFont(family="Segoe UI", size=10),
                        text_color=COLORS["text_muted"], wraplength=400).pack(anchor='w')
            ctk.CTkLabel(col2, text=f"Cialdini: {', '.join(preset['cialdini'])}",
                        font=ctk.CTkFont(family="Segoe UI", size=10),
                        text_color=COLORS["text_muted"], wraplength=400).pack(anchor='w')
    
    def create_info_tabs(self):
        """Crea pestañas informativas con toda la documentación."""
        # Hooks
        self.create_info_tab("🔍 Hooks", HOOKS, ['desc', 'mejor_para', 'ejemplo'])
        # Estructuras  
        self.create_info_tab("📐 Estructuras", ESTRUCTURAS, ['desc', 'mejor_para', 'beats'])
        # Arcos
        self.create_info_tab("📈 Arcos", ARCOS, ['desc', 'trayectoria', 'mejor_para'])
        # Activadores - ahora con más campos
        self.create_info_tab("❤️ Activadores", ACTIVADORES, 
                            ['nivel', 'efecto', 'base_cientifica', 'como_activar', 'ejemplos', 'combina_bien_con', 'cuando_usar', 'cuando_no_usar'])
        # Cialdini - ahora con más campos
        self.create_info_tab("🧠 Cialdini", CIALDINI,
                            ['efecto', 'base_cientifica', 'como_aplicar', 'ejemplos_en_video', 'combina_bien_con', 'cuando_usar', 'cuando_no_usar'])
        # Títulos
        self.create_info_tab("📝 Títulos", TITULOS,
                            ['ejemplo', 'base_cientifica', 'templates', 'cuando_usar', 'cuando_no_usar', 'combina_bien_con'])
        # Cliffhangers
        self.create_info_tab("🎯 Cliffhangers", CLIFFHANGERS,
                            ['ejemplo', 'base_cientifica', 'como_usar', 'ejemplos_concretos', 'cuando_usar', 'combina_bien_con'])
        # CTAs
        self.create_info_tab("📢 CTAs", CTAS,
                            ['ejemplo', 'por_que_funciona', 'templates', 'mejores_practicas', 'cuando_usar', 'combina_bien_con'])
        # Duraciones
        self.create_info_tab("⏱️ Duración", DURACIONES, 
                            ['desc', 'estructura', 'plataformas', 'retencion_objetivo', 'pattern_interrupts', 'errores_comunes', 'mejor_para'])
        # Instrumentales
        self.create_info_tab("🎵 Música", INSTRUMENTALES,
                            ['descripcion', 'mejor_para', 'cuando_usar', 'combina_bien_con', 'ejemplo_uso', 'prompt'])
        
        # ═══════════════════════════════════════════════════════════════
        # NUEVA: Pestaña de Sistemas Avanzados
        # ═══════════════════════════════════════════════════════════════
        self.create_sistemas_avanzados_tab()
        
        # ═══════════════════════════════════════════════════════════════
        # NUEVA v21: Pestaña de Estrategia YouTube (8 Expertos)
        # ═══════════════════════════════════════════════════════════════
        self.create_estrategia_youtube_tab()
    
    def create_info_tab(self, tab_name, data, fields):
        """Crea una pestaña informativa con formato mejorado."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text=tab_name)
        
        canvas = tk.Canvas(tab, bg='#0f0f1a', highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable = ttk.Frame(canvas)
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        main = ttk.Frame(scrollable)
        main.pack(fill='both', expand=True, padx=20, pady=20)
        
        tk.Label(main, text=tab_name.upper(), bg='#0f0f1a', fg='#8b5cf6', 
                font=('Segoe UI', 18, 'bold')).pack(pady=(0, 20))
        
        for name, item in data.items():
            # Card principal
            card = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
            card.pack(fill='x', pady=8)
            
            # Nombre del elemento
            tk.Label(card, text=name, bg='#1a1a2e', fg='#8b5cf6', 
                    font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 10))
            
            # Mostrar cada campo
            for field in fields:
                if field in item:
                    value = item[field]
                    
                    # Formatear nombre del campo
                    field_display = field.replace('_', ' ').title()
                    
                    # Color del label según tipo de campo
                    label_color = '#8b5cf6'  # Morado para títulos de sección
                    if field in ['cuando_no_usar', 'errores_comunes']:
                        label_color = '#ff6b6b'  # Rojo para advertencias
                    elif field in ['cuando_usar', 'mejor_para', 'combina_bien_con']:
                        label_color = '#4ade80'  # Verde para recomendaciones
                    
                    # Label del campo
                    tk.Label(card, text=f"▸ {field_display}:", bg='#1a1a2e', fg=label_color, 
                            font=('Segoe UI', 10, 'bold')).pack(anchor='w', pady=(8, 2))
                    
                    # Contenido - manejar listas y strings
                    if isinstance(value, list):
                        for item_val in value:
                            tk.Label(card, text=f"   • {item_val}", bg='#1a1a2e', fg='#dddddd', 
                                    font=('Segoe UI', 10), wraplength=1100, justify='left').pack(anchor='w')
                    else:
                        tk.Label(card, text=f"   {value}", bg='#1a1a2e', fg='#dddddd', 
                                font=('Segoe UI', 10), wraplength=1100, justify='left').pack(anchor='w')
    
    def create_sistemas_avanzados_tab(self):
        """Crea la pestaña especial de Sistemas Avanzados con explicación detallada."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text='🧠 Sistemas Avanzados')
        
        canvas = tk.Canvas(tab, bg='#0f0f1a', highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable = ttk.Frame(canvas)
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        main = ttk.Frame(scrollable)
        main.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Título principal
        tk.Label(main, text="🧠 SISTEMAS AVANZADOS", bg='#0f0f1a', fg='#f59e0b', 
                font=('Segoe UI', 22, 'bold')).pack(pady=(0, 5))
        tk.Label(main, text="Basados en neurociencia y psicología del engagement", bg='#0f0f1a', fg='#888888', 
                font=('Segoe UI', 12)).pack(pady=(0, 20))
        
        # ═══════════════════════════════════════════════════════════════
        # 1. ÁNGULOS ÚNICOS
        # ═══════════════════════════════════════════════════════════════
        section1 = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
        section1.pack(fill='x', pady=10)
        
        tk.Label(section1, text="🎯 ÁNGULOS ÚNICOS (Sistema Anti-Saturación)", bg='#1a1a2e', fg='#f59e0b', 
                font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 10))
        
        tk.Label(section1, text="""¿QUÉ ES?
El problema de la saturación: si hay 500 videos sobre "Hashirama vs Madara", tu video compite contra contenido que ya satisfizo esa demanda.
Este sistema te da ÁNGULOS alternativos para hacer tu contenido ÚNICO aunque el tema sea común.

¿CUÁNDO USARLO?
• Cuando el tema es popular/común
• Cuando notas que tus videos no consiguen impresiones
• Cuando el CTR es bajo aunque el contenido sea bueno""", 
                bg='#1a1a2e', fg='#cccccc', font=('Segoe UI', 10), justify='left', wraplength=1100).pack(anchor='w', pady=(0, 15))
        
        for angulo_name, angulo_data in ANGULOS_UNICOS.items():
            frame = tk.Frame(section1, bg='#252540', padx=10, pady=8)
            frame.pack(fill='x', pady=3)
            tk.Label(frame, text=f"{angulo_name}", bg='#252540', fg='#8b5cf6', 
                    font=('Segoe UI', 11, 'bold')).pack(anchor='w')
            tk.Label(frame, text=f"{angulo_data['desc']}", bg='#252540', fg='#aaaaaa', 
                    font=('Segoe UI', 9)).pack(anchor='w')
            tk.Label(frame, text=f"📝 Plantilla: {angulo_data['plantilla']}", bg='#252540', fg='#888888', 
                    font=('Segoe UI', 9, 'italic')).pack(anchor='w')
            tk.Label(frame, text=f"💡 Ejemplo: {angulo_data['ejemplo']}", bg='#252540', fg='#666666', 
                    font=('Segoe UI', 9)).pack(anchor='w')
        
        # ═══════════════════════════════════════════════════════════════
        # 2. CURVAS NEUROQUÍMICAS
        # ═══════════════════════════════════════════════════════════════
        section2 = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
        section2.pack(fill='x', pady=10)
        
        tk.Label(section2, text="🧪 CURVAS NEUROQUÍMICAS", bg='#1a1a2e', fg='#f59e0b', 
                font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 10))
        
        tk.Label(section2, text="""¿QUÉ ES?
El cerebro responde a diferentes estímulos liberando neurotransmisores:
• DOPAMINA → Anticipación, curiosidad, "quiero saber más"
• CORTISOL → Tensión, estrés, "¿qué va a pasar?"  
• OXITOCINA → Conexión emocional, empatía, "me identifico"
• ENDORFINAS → Satisfacción, recompensa, "valió la pena"

Este sistema te dice CUÁNDO activar cada uno para máximo engagement.""", 
                bg='#1a1a2e', fg='#cccccc', font=('Segoe UI', 10), justify='left', wraplength=1100).pack(anchor='w', pady=(0, 15))
        
        for curva_name, curva_data in CURVAS_NEUROQUIMICAS.items():
            frame = tk.Frame(section2, bg='#252540', padx=10, pady=8)
            frame.pack(fill='x', pady=3)
            tk.Label(frame, text=f"{curva_name}", bg='#252540', fg='#8b5cf6', 
                    font=('Segoe UI', 11, 'bold')).pack(anchor='w')
            tk.Label(frame, text=f"{curva_data['desc']} | Mejor para: {curva_data['mejor_para']}", 
                    bg='#252540', fg='#aaaaaa', font=('Segoe UI', 9)).pack(anchor='w')
            
            # Mostrar secuencia
            secuencia_text = " → ".join([f"{s['fase']}: {s['neurotransmisor']}" for s in curva_data['secuencia']])
            tk.Label(frame, text=f"📊 {secuencia_text}", bg='#252540', fg='#666666', 
                    font=('Segoe UI', 8), wraplength=1000).pack(anchor='w')
        
        # ═══════════════════════════════════════════════════════════════
        # 3. DUAL STORY
        # ═══════════════════════════════════════════════════════════════
        section3 = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
        section3.pack(fill='x', pady=10)
        
        tk.Label(section3, text="🎭 DUAL STORY ARCHITECTURE (Técnica Hitchcock)", bg='#1a1a2e', fg='#f59e0b', 
                font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 10))
        
        tk.Label(section3, text="""¿QUÉ ES?
Una historia tiene DOS niveles:
• HISTORIA SUPERFICIAL → Lo que el espectador CREE que está viendo
• HISTORIA OCULTA → Lo que REALMENTE estás comunicando

Al final, conectas ambas historias y el espectador tiene un momento "¡AJÁ!" que multiplica el impacto.

Ejemplo: "Por qué Itachi mató a su clan" (superficial) + "Qué harías TÚ si tuvieras que elegir" (oculta)""", 
                bg='#1a1a2e', fg='#cccccc', font=('Segoe UI', 10), justify='left', wraplength=1100).pack(anchor='w', pady=(0, 15))
        
        for dual_name, dual_data in DUAL_STORY_TEMPLATES.items():
            frame = tk.Frame(section3, bg='#252540', padx=10, pady=8)
            frame.pack(fill='x', pady=3)
            tk.Label(frame, text=f"{dual_name}", bg='#252540', fg='#8b5cf6', 
                    font=('Segoe UI', 11, 'bold')).pack(anchor='w')
            tk.Label(frame, text=f"Superficial: {dual_data['historia_superficial']} → Oculta: {dual_data['historia_oculta']}", 
                    bg='#252540', fg='#aaaaaa', font=('Segoe UI', 9)).pack(anchor='w')
            ejemplo = dual_data.get('ejemplo', {})
            if ejemplo:
                tk.Label(frame, text=f"💡 Ej: \"{ejemplo.get('superficial', '')}\" + \"{ejemplo.get('oculta', '')}\"", 
                        bg='#252540', fg='#666666', font=('Segoe UI', 9, 'italic'), wraplength=1000).pack(anchor='w')
        
        # ═══════════════════════════════════════════════════════════════
        # 4. OTROS SISTEMAS
        # ═══════════════════════════════════════════════════════════════
        section4 = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
        section4.pack(fill='x', pady=10)
        
        tk.Label(section4, text="⚡ OTROS SISTEMAS", bg='#1a1a2e', fg='#f59e0b', 
                font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 15))
        
        # Acidez Frontal
        sub1 = tk.Frame(section4, bg='#252540', padx=10, pady=10)
        sub1.pack(fill='x', pady=5)
        tk.Label(sub1, text="🔥 ACIDEZ FRONTAL (Tu fórmula X2)", bg='#252540', fg='#8b5cf6', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w')
        tk.Label(sub1, text="""El take polémico debe estar en el HOOK, no al final.
❌ "Hoy analizamos X... [8 min después] ...y por eso está sobrevalorado"
✅ "X está SOBREVALORADO y te voy a demostrar por qué en 3 puntos"
Esto activa IRA (+34% viralidad) inmediatamente y genera debate desde el segundo 1.""", 
                bg='#252540', fg='#aaaaaa', font=('Segoe UI', 9), justify='left', wraplength=1000).pack(anchor='w')
        
        # Markers de Autenticidad
        sub2 = tk.Frame(section4, bg='#252540', padx=10, pady=10)
        sub2.pack(fill='x', pady=5)
        tk.Label(sub2, text="✨ MARKERS DE AUTENTICIDAD", bg='#252540', fg='#8b5cf6', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w')
        tk.Label(sub2, text="""Elementos que hacen el contenido sonar HUMANO, no IA:
• "Personalmente creo que..." (opinión personal)
• "Puedo estar equivocado, pero..." (admisión de limitación)
• "Cuando vi esto por primera vez..." (anécdota)
• "¿Alguien más se preguntó esto?" (pregunta genuina)
• "Aunque también hay que reconocer que..." (matiz/equilibrio)""", 
                bg='#252540', fg='#aaaaaa', font=('Segoe UI', 9), justify='left', wraplength=1000).pack(anchor='w')
        
        # Variable Rewards
        sub3 = tk.Frame(section4, bg='#252540', padx=10, pady=10)
        sub3.pack(fill='x', pady=5)
        tk.Label(sub3, text="🎰 VARIABLE REWARDS (Sistema de Nir Eyal)", bg='#252540', fg='#8b5cf6', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w')
        tk.Label(sub3, text="""3 tipos de recompensas distribuidas en INTERVALOS IRREGULARES:
🏆 TRIBE (Social): "Los verdaderos fans saben..." → Pertenencia al grupo
🔍 HUNT (Información): "El dato que nadie menciona..." → Descubrimiento
🎯 SELF (Maestría): "Ahora sabes más que el 99%..." → Crecimiento personal

Distribución: [HUNT] → [TRIBE] → [HUNT] → [SELF] → [HUNT] → [TRIBE] → [SELF]
Los intervalos IMPREDECIBLES mantienen la dopamina alta.""", 
                bg='#252540', fg='#aaaaaa', font=('Segoe UI', 9), justify='left', wraplength=1000).pack(anchor='w')
        
        # Peak-End
        sub4 = tk.Frame(section4, bg='#252540', padx=10, pady=10)
        sub4.pack(fill='x', pady=5)
        tk.Label(sub4, text="📈 PEAK-END OPTIMIZATION (Regla de Kahneman)", bg='#252540', fg='#8b5cf6', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w')
        tk.Label(sub4, text="""El espectador SOLO recuerda dos cosas:
1. El MOMENTO MÁS INTENSO (peak) del video
2. El FINAL

La DURACIÓN se ignora completamente en la memoria.

Implicación práctica:
• Coloca tu revelación más impactante al 60-75% del video (peak)
• Diseña el final para dejar una impresión positiva duradera
• Un video de 3 min con buen peak/end > video de 15 min sin ellos""", 
                bg='#252540', fg='#aaaaaa', font=('Segoe UI', 9), justify='left', wraplength=1000).pack(anchor='w')
        
        # ═══════════════════════════════════════════════════════════════
        # CUÁNDO USAR CADA UNO
        # ═══════════════════════════════════════════════════════════════
        section5 = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
        section5.pack(fill='x', pady=10)
        
        tk.Label(section5, text="📋 GUÍA RÁPIDA: ¿CUÁNDO USAR CADA SISTEMA?", bg='#1a1a2e', fg='#f59e0b', 
                font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 15))
        
        guia_text = """
┌─────────────────────────────────────────────────────────────────────────────────┐
│ SITUACIÓN                          │ SISTEMAS RECOMENDADOS                       │
├─────────────────────────────────────────────────────────────────────────────────┤
│ Tema SATURADO (muchos videos)      │ 🎯 Ángulo Único (obligatorio)               │
│ Short < 90 segundos                │ ⚡ Impacto Frontal + 🔥 Acidez Frontal       │
│ Video polémico/debate              │ 🔥 Acidez Frontal + 😤 Ira como activador   │
│ Video largo > 20 min               │ 🌅 Slow Burn + 🎰 Variable Rewards          │
│ Iceberg / Terror / Misterio        │ 🔥 Adrenalina Pura                          │
│ What If / Batalla épica            │ 💪 Épico Heroico                            │
│ Análisis profundo                  │ 🎭 Dual Story + 📈 Peak-End                 │
│ Contenido educativo                │ 🎢 Montaña Rusa + ✨ Autenticidad           │
│ SIEMPRE (cualquier video)          │ 📈 Peak-End + ✨ Autenticidad               │
└─────────────────────────────────────────────────────────────────────────────────┘
        """
        tk.Label(section5, text=guia_text, bg='#1a1a2e', fg='#cccccc', 
                font=('Consolas', 9), justify='left').pack(anchor='w')
    
    def create_estrategia_youtube_tab(self):
        """Crea la pestaña de Estrategia YouTube con datos de 8 expertos."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text='🎯 Estrategia YouTube')
        
        canvas = tk.Canvas(tab, bg='#0f0f1a', highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable = ttk.Frame(canvas)
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        main = ttk.Frame(scrollable)
        main.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Título principal
        tk.Label(main, text="🎯 ESTRATEGIA YOUTUBE - INVESTIGACIÓN DE 8 EXPERTOS", 
                bg='#0f0f1a', fg='#8b5cf6', font=('Segoe UI', 18, 'bold')).pack(pady=(0, 5))
        tk.Label(main, text="@wono_strategy | @wannercashcow | @Richard_YTS | @1of10media | @nexlevio | @natecurtiss_yt | @ImVictorGuardia | @zzzRubi_", 
                bg='#0f0f1a', fg='#666666', font=('Segoe UI', 9)).pack(pady=(0, 20))
        
        # ═══════════════════════════════════════════════════════════════
        # SECCIÓN 1: LA VERDAD SOBRE EL ÉXITO
        # ═══════════════════════════════════════════════════════════════
        section1 = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
        section1.pack(fill='x', pady=10)
        
        tk.Label(section1, text="💡 LA VERDAD SOBRE EL ÉXITO EN YOUTUBE (Consenso de 8 expertos)", 
                bg='#1a1a2e', fg='#f59e0b', font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 15))
        
        verdad_text = """
╔═══════════════════════════════════════════════════════════════════════════════════════╗
║  DISTRIBUCIÓN REAL DEL ÉXITO DE UN VIDEO:                                             ║
║                                                                                        ║
║  🎯 CONCEPTO/IDEA ........................... 70%  ← La mayoría ignora esto           ║
║  📦 PACKAGING (Título + Miniatura) .......... 15%                                      ║
║  ⚡ HOOK (Primeros 10 segundos) .............. 10%                                      ║
║  📊 RETENCIÓN/EDICIÓN ....................... 5%   ← Los "gurus" solo hablan de esto  ║
║                                                                                        ║
╚═══════════════════════════════════════════════════════════════════════════════════════╝

⚠️ MITO DESMENTIDO: "Mayor retención = Más vistas" es 100% FALSO (@wono_strategy)
   La retención alta es CORRELACIÓN, no CAUSACIÓN.
   Un documental perfecto sobre un tema aburrido FRACASARÁ inevitablemente.

✅ LA VERDAD: REMARKABILITY (ser extraordinario) = Más vistas
   Solo el 0.77% de videos obtienen 100K+ vistas (Ley de Potencias)
   Para ganar, OTROS deben perder - no hay lugar para contenido "promedio"

🔑 REGLA DE ORO (@nexlevio - Noah Morris, $200K+/mes):
   "Encuentra contenido de BAJA CALIDAD que mucha gente ya ve → 10X la calidad"
"""
        tk.Label(section1, text=verdad_text, bg='#1a1a2e', fg='#dddddd', 
                font=('Consolas', 9), justify='left').pack(anchor='w')
        
        # ═══════════════════════════════════════════════════════════════
        # SECCIÓN 2: METODOLOGÍA OUTLIER
        # ═══════════════════════════════════════════════════════════════
        section2 = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
        section2.pack(fill='x', pady=10)
        
        tk.Label(section2, text="🎯 METODOLOGÍA OUTLIER (@Richard_YTS, @1of10media)", 
                bg='#1a1a2e', fg='#4ade80', font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 15))
        
        outlier_text = """
DEFINICIÓN: Outliers = Videos que superan 2x-10x-20x el promedio del canal

PROCESO PARA ENCONTRAR OUTLIERS:
1. Crear cuenta burner de YouTube viendo videos de competidores
2. Usar extensión 1of10 para identificar conceptos outlier en homepage
3. Filtrar últimos 6 meses, buscar 2x outlier o mayor
4. Analizar: ¿POR QUÉ funcionó? ¿Qué vectores virales tiene?
5. Adaptar el concepto a tu estilo (NO copiar, ENTENDER)

CASOS DE ÉXITO DOCUMENTADOS:
┌─────────────────────┬────────────────────────────────┬──────────────────────────────┐
│ Creador             │ Inspiración Outlier            │ Resultado                    │
├─────────────────────┼────────────────────────────────┼──────────────────────────────┤
│ Brandon Voloch      │ Video llantas sin aire (18M)   │ 2.6M vistas, 185.7x outlier  │
│ Emma Hubbard        │ Un formato outlier             │ 3.1M vistas en 3 videos      │
│ Mike Shake          │ Framework repetible            │ 14.3M vistas en UN video     │
└─────────────────────┴────────────────────────────────┴──────────────────────────────┘

💡 TIP: La inspiración CROSS-NICHO es valiosa
   Un video de Navy SEALs puede inspirar un video de aprendizaje de idiomas
"""
        tk.Label(section2, text=outlier_text, bg='#1a1a2e', fg='#dddddd', 
                font=('Consolas', 9), justify='left').pack(anchor='w')
        
        # ═══════════════════════════════════════════════════════════════
        # SECCIÓN 3: FÓRMULAS DE TÍTULOS
        # ═══════════════════════════════════════════════════════════════
        section3 = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
        section3.pack(fill='x', pady=10)
        
        tk.Label(section3, text="📝 30 FÓRMULAS DE TÍTULOS VIRALES (@Richard_YTS)", 
                bg='#1a1a2e', fg='#00d4ff', font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 15))
        
        titulos_text = """
REGLAS CRÍTICAS:
• Keywords al INICIO del título (YouTube da más peso)
• MÁXIMO 60 caracteres para visibilidad móvil
• NO repetir texto de la miniatura
• Palabras de poder: Stop, Why, How, The, Secret, Proven

TOP 10 FÓRMULAS MÁS EFECTIVAS:
1. SUPERLATIVOS: "El [X] más [EXTREMO] del mundo"
2. VERSUS: "$[Barato] vs $[Caro]" o "[A] vs [B]"  
3. SUPERVIVENCIA: "Sobreviví [tiempo] en [lugar]"
4. INVESTIGACIÓN: "Investigué [situación extrema]"
5. TRANSFORMACIÓN: "Cómo pasé de [A] a [B]"
6. CUESTIONAMIENTO: "¿[X] REALMENTE vale la pena?"
7. QUÉ PASÓ: "Qué pasó con [X]"
8. TIER LIST: "[X] Tier List DEFINITIVA"
9. LISTA: "[N] cosas que desearía saber sobre [X]"
10. DESAFÍO: "[X]: Esto es lo que pasó"

⚠️ FÓRMULAS NEGATIVAS (MÁS EFECTIVAS +40-65% CTR):
• "El ERROR que TODOS cometen con [X]"
• "Por qué [X] está SOBREVALORADO"
• "La VERDAD sobre [X] que nadie cuenta"
• "STOP: Deja de hacer esto con [X]"
• "Nunca hagas esto con [X]"
"""
        tk.Label(section3, text=titulos_text, bg='#1a1a2e', fg='#dddddd', 
                font=('Consolas', 9), justify='left').pack(anchor='w')
        
        # ═══════════════════════════════════════════════════════════════
        # SECCIÓN 4: MINIATURAS
        # ═══════════════════════════════════════════════════════════════
        section4 = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
        section4.pack(fill='x', pady=10)
        
        tk.Label(section4, text="🎨 MINIATURAS DE ALTO CTR (@1of10media, David Altizer $100K/año)", 
                bg='#1a1a2e', fg='#ff6b6b', font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 15))
        
        miniaturas_text = """
PRINCIPIOS CRÍTICOS:
• GLANCE TEST: ¿Se entiende en 0.5 segundos?
• MÁXIMO 3-5 palabras de texto
• MÁXIMO 3 elementos visuales
• ALTO CONTRASTE (rojo/amarillo sobre oscuro)
• NO repetir el título
• Previsualizar al 10-15% del tamaño

EXPRESIONES MÁS EFECTIVAS (por vistas promedio):
┌─────────────────────┬─────────────────────┬─────────────────────────────────┐
│ Expresión           │ Vistas Promedio     │ Cuándo Usar                     │
├─────────────────────┼─────────────────────┼─────────────────────────────────┤
│ 😢 Tristeza         │ 2.3M (MÁS ALTA)     │ Historias emotivas, documentales│
│ 😲 Sorpresa         │ 2.1M                │ Revelaciones, descubrimientos   │
│ 😰 Miedo            │ 1.9M                │ Terror, advertencias, peligros  │
│ 😕 Confusión        │ 1.8M                │ Misterios, explicaciones        │
│ 😊 Alegría          │ 1.7M                │ Celebraciones, logros, comedia  │
└─────────────────────┴─────────────────────┴─────────────────────────────────┘

6 TIPOS DE MINIATURA DE ALTO CTR:
1. COLORES AUDACES: Estilo MrBeast - amarillo/rojo saturados
2. ANTES/DESPUÉS: Mini historia en un frame
3. PRODUCTO: Hero shot con iluminación dramática
4. MIEDO/TERROR: Activa detección de amenazas evolutiva
5. REACCIÓN: Las emociones son contagiosas
6. NOSTALGIA: Conexión emocional profunda
"""
        tk.Label(section4, text=miniaturas_text, bg='#1a1a2e', fg='#dddddd', 
                font=('Consolas', 9), justify='left').pack(anchor='w')
        
        # ═══════════════════════════════════════════════════════════════
        # SECCIÓN 5: HOOK Y RETENCIÓN
        # ═══════════════════════════════════════════════════════════════
        section5 = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
        section5.pack(fill='x', pady=10)
        
        tk.Label(section5, text="⚡ HOOK Y RETENCIÓN (@natecurtiss_yt, @wono_strategy)", 
                bg='#1a1a2e', fg='#a855f7', font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 15))
        
        hook_text = """
PRIMEROS 10 SEGUNDOS (Territorio Sagrado):
• Máximo 3 oraciones para el hook
• Llegar al punto en MENOS de 10 segundos
• Confirmar INMEDIATAMENTE lo que la miniatura prometió
• Pattern interrupt efectivo

"Espectadores que no pasan la intro son perdidos PARA SIEMPRE" - @natecurtiss_yt

PROCESO DE RETENCIÓN (@nexlevio - Noah Morris):
1. Leer los comentarios de videos similares
2. Revisar las gráficas de retención de audiencia
3. ¿Qué dicen las personas?
4. ¿DÓNDE abandonan?
5. ¿Qué los mantiene viendo?

FRAMEWORK CATCH vs RETAIN (@wono_strategy):
┌─────────────────────┬─────────────────────────────────────────────────────────┐
│ CATCH (Captar)      │ Título + Thumbnail + Hook = Hace que hagan CLICK       │
│                     │ TARGET MÓVIL - cambia constantemente con tendencias    │
├─────────────────────┼─────────────────────────────────────────────────────────┤
│ RETAIN (Retener)    │ Contenido + Storytelling = Hace que se QUEDEN          │
│                     │ TARGET ESTÁTICO - principios se aprenden una vez       │
└─────────────────────┴─────────────────────────────────────────────────────────┘

⚠️ MATEMÁTICAS DE ATENCIÓN:
• Cine: 90-100 min con 1 creador
• YouTube Long-form: 4:15 min promedio con ~21 creadores
• Shorts/TikTok: ~10 seg promedio con ~540 creadores por hora
Pregunta: ¿Puedes construir relación compitiendo con 540 creadores por hora?
"""
        tk.Label(section5, text=hook_text, bg='#1a1a2e', fg='#dddddd', 
                font=('Consolas', 9), justify='left').pack(anchor='w')
        
        # ═══════════════════════════════════════════════════════════════
        # SECCIÓN 6: RPM Y MONETIZACIÓN
        # ═══════════════════════════════════════════════════════════════
        section6 = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
        section6.pack(fill='x', pady=10)
        
        tk.Label(section6, text="💰 RPM Y MONETIZACIÓN (@wannercashcow, @nexlevio)", 
                bg='#1a1a2e', fg='#22c55e', font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 15))
        
        rpm_text = """
COMPARATIVA DE RPM POR NICHO (datos reales):
┌─────────────────────────┬─────────────┬─────────────────────────────────────────┐
│ Nicho                   │ RPM         │ 500K vistas =                           │
├─────────────────────────┼─────────────┼─────────────────────────────────────────┤
│ 💎 Finanzas/Inversiones │ $14-50      │ $7,000 - $25,000                        │
│ 💎 Real Estate (US)     │ $20-75      │ $10,000 - $37,500                       │
│ 💎 Sleep/Ambient        │ $15-50      │ $7,500 - $25,000                        │
│ ✅ Tech/Gadgets         │ $8-15       │ $4,000 - $7,500                         │
│ ✅ Marketing/Negocios   │ $8-20       │ $4,000 - $10,000                        │
│ ✅ Documentales         │ $6-18       │ $3,000 - $9,000                         │
│ 📊 Salud/Fitness        │ $8-15       │ $4,000 - $7,500                         │
│ 📊 Educación            │ $5-12       │ $2,500 - $6,000                         │
│ ⚠️ Anime/Manga          │ $2-6        │ $1,000 - $3,000                         │
│ ⚠️ Gaming               │ $1-5        │ $500 - $2,500                           │
└─────────────────────────┴─────────────┴─────────────────────────────────────────┘

ESTRATEGIA HIGH RPM (@wannercashcow):
1. Videos LARGOS = más mid-roll ads = más $$$
2. Optimizar para TV (57% US ve con 2+ personas, mayor AVD)
3. Sleep/background content → RPM $15-50
4. BONUS: Habilitar ads de alcohol/gambling (según nicho)

Fórmula: 2 videos = 2M vistas × $15-25 RPM = $30,000-50,000

NICHOS FACELESS MÁS RENTABLES:
• True Crime 3D (ej: canal "Fern") → $80K+/mes
• Documentales de deportes/celebridades
• Bodybuilding documentales → hasta $20K/mes
• En Q4 algunos canales alcanzan $14-15 RPM
"""
        tk.Label(section6, text=rpm_text, bg='#1a1a2e', fg='#dddddd', 
                font=('Consolas', 9), justify='left').pack(anchor='w')
        
        # ═══════════════════════════════════════════════════════════════
        # SECCIÓN 7: CHECKLIST
        # ═══════════════════════════════════════════════════════════════
        section7 = tk.Frame(main, bg='#1a1a2e', padx=20, pady=15)
        section7.pack(fill='x', pady=10)
        
        tk.Label(section7, text="✅ CHECKLIST PRE-PRODUCCIÓN (Antes de crear cualquier video)", 
                bg='#1a1a2e', fg='#f59e0b', font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 15))
        
        checklist_text = """
🎯 CONCEPTO (70% del éxito):
□ ¿Es outlier potencial? (2x+ sobre promedio del nicho)
□ ¿Es REMARKABLE (extraordinario) o solo 'bueno'?
□ ¿Existe demanda probada? (otros videos similares con vistas)
□ ¿Puedo hacerlo 10X mejor que lo que ya existe?
□ ¿Evita saturación? (no hay 50 videos con mismo título)

📝 TÍTULO (parte del 15% packaging):
□ ¿Keywords al INICIO del título?
□ ¿Menos de 60 caracteres?
□ ¿Usa fórmula probada?
□ ¿NO repite texto de miniatura?
□ ¿Crea curiosity gap sin ser clickbait?

🎨 MINIATURA (parte del 15% packaging):
□ ¿Pasa el 'glance test' (entendible en 0.5 seg)?
□ ¿Máximo 3-5 palabras de texto?
□ ¿Alto contraste y colores que destacan?
□ ¿Emoción clara y genuina (si hay cara)?
□ ¿Complementa título (NO duplica)?

⚡ HOOK (10% del éxito):
□ ¿Máximo 3 oraciones?
□ ¿Confirma lo que miniatura prometió?
□ ¿Llega al punto en <10 segundos?
□ ¿Pattern interrupt efectivo?
"""
        tk.Label(section7, text=checklist_text, bg='#1a1a2e', fg='#dddddd', 
                font=('Consolas', 9), justify='left').pack(anchor='w')
    
    def update_hook_desc(self, event=None):
        hook = HOOKS.get(self.hook.get(), {})
        self.hook_desc.configure(text=f"{hook.get('desc', '')} | {hook.get('mejor_para', '')}")

    def update_estructura_desc(self, event=None):
        est = ESTRUCTURAS.get(self.estructura.get(), {})
        self.estructura_desc.configure(text=f"{est.get('desc', '')} | {est.get('mejor_para', '')}")

    def update_arco_desc(self, event=None):
        arco = ARCOS.get(self.arco.get(), {})
        self.arco_desc.configure(text=f"{arco.get('desc', '')}")

    def update_duracion_desc(self, event=None):
        dur = DURACIONES.get(self.duracion.get(), {})
        self.duracion_desc.configure(text=f"{dur.get('desc', '')} | {dur.get('tips', '')}")

    def update_angulo_desc(self, event=None):
        angulo = ANGULOS_UNICOS.get(self.angulo.get(), {})
        if angulo:
            self.angulo_desc.configure(text=f"{angulo.get('desc', '')} | Efectividad: {angulo.get('efectividad_saturacion', '')}")
        else:
            self.angulo_desc.configure(text="Sistema anti-saturación: diferencia tu contenido automáticamente")

    def update_curva_desc(self, event=None):
        curva = CURVAS_NEUROQUIMICAS.get(self.curva_neuro.get(), {})
        if curva:
            self.curva_desc.configure(text=f"{curva.get('desc', '')} | {curva.get('mejor_para', '')}")
        else:
            self.curva_desc.configure(text="Secuencia de dopamina→cortisol→oxitocina→endorfinas automática")

    def update_dual_desc(self, event=None):
        dual = DUAL_STORY_TEMPLATES.get(self.dual_story.get(), {})
        if dual:
            self.dual_desc.configure(text=f"{dual.get('historia_superficial', '')} + {dual.get('historia_oculta', '')}")
        else:
            self.dual_desc.configure(text="Historia superficial + historia oculta (técnica Hitchcock)")
    
    def load_preset(self, preset, name):
        """Carga un preset en la configuración."""
        # Cambiar a pestaña generador
        self.tabview.set("🎬 Generador")
        
        # Cargar valores
        self.hook.set(preset['hook'])
        self.estructura.set(preset['estructura'])
        self.arco.set(preset['arco'])
        self.duracion.set(preset['duracion'])
        self.titulo.set(preset['titulo'])
        self.cta.set(preset['cta'])
        self.instrumental.set(preset['instrumental'])
        
        # Actualizar descripciones
        self.update_hook_desc()
        self.update_estructura_desc()
        self.update_arco_desc()
        self.update_duracion_desc()
        
        # Checkboxes activadores
        for key in self.activadores_vars:
            self.activadores_vars[key].set(key in preset['activadores'])
        
        # Checkboxes cialdini
        for key in self.cialdini_vars:
            self.cialdini_vars[key].set(key in preset['cialdini'])
        
        # Checkboxes cliffhangers
        for key in self.cliffhangers_vars:
            self.cliffhangers_vars[key].set(key in preset['cliffhangers'])
        
        messagebox.showinfo("Preset Cargado", f"✅ Preset '{name}' cargado correctamente.\n\nAhora solo introduce el TEMA y haz clic en GENERAR.")
    
    def get_config(self):
        """Obtiene la configuración actual."""
        return {
            'tema': self.tema.get(),
            'nicho': self.nicho.get(),
            'tono': self.tono.get(),
            'hook': self.hook.get(),
            'hook_id': HOOKS.get(self.hook.get(), {}).get('id', ''),
            'estructura': self.estructura.get(),
            'estructura_id': ESTRUCTURAS.get(self.estructura.get(), {}).get('id', ''),
            'arco': self.arco.get(),
            'arco_id': ARCOS.get(self.arco.get(), {}).get('id', ''),
            'duracion': self.duracion.get(),
            'duracion_id': DURACIONES.get(self.duracion.get(), {}).get('id', ''),
            'titulo': self.titulo.get(),
            'titulo_id': TITULOS.get(self.titulo.get(), {}).get('id', ''),
            'cta': self.cta.get(),
            'cta_id': CTAS.get(self.cta.get(), {}).get('id', ''),
            'instrumental': self.instrumental.get(),
            'instrumental_id': INSTRUMENTALES.get(self.instrumental.get(), {}).get('id', ''),
            'activadores': [k for k, v in self.activadores_vars.items() if v.get()],
            'cialdini': [k for k, v in self.cialdini_vars.items() if v.get()],
            'cliffhangers': [k for k, v in self.cliffhangers_vars.items() if v.get()],
            'guion_bruto': self.guion_bruto.get('1.0', 'end-1c'),
            # Nuevos sistemas avanzados
            'angulo': self.angulo.get(),
            'curva_neuro': self.curva_neuro.get(),
            'dual_story': self.dual_story.get(),
            'acidez_frontal': self.acidez_frontal.get(),
            'authenticity': self.authenticity.get(),
            'variable_rewards': self.variable_rewards.get(),
            'peak_end': self.peak_end.get()
        }
    
    def build_prompt(self, config):
        """Construye el prompt completo - VERSIÓN COMPLETA."""
        hook_data = HOOKS.get(config['hook'], {})
        estructura_data = ESTRUCTURAS.get(config['estructura'], {})
        arco_data = ARCOS.get(config['arco'], {})
        duracion_data = DURACIONES.get(config['duracion'], {})
        titulo_data = TITULOS.get(config['titulo'], {})
        cta_data = CTAS.get(config['cta'], {})
        instrumental_data = INSTRUMENTALES.get(config['instrumental'], {})
        
        # Calcular requisitos de longitud
        palabras_min = duracion_data.get('palabras_minimo', 1500)
        palabras_max = duracion_data.get('palabras_maximo', 1800)
        palabras_promedio = (palabras_min + palabras_max) // 2
        caracteres_aprox = duracion_data.get('caracteres_aprox', '10,000 caracteres')
        
        # Detectar si es SHORT
        duracion_id = duracion_data.get('id', '')
        es_short = duracion_id in ["short_30s", "short_60s", "short_90s", "short_2min", "short_3min"]
        
        # Calcular distribución de palabras según estructura
        distribucion = estructura_data.get('distribucion', {})
        distribucion_texto = ""
        if distribucion:
            distribucion_texto = "DISTRIBUCIÓN DE PALABRAS POR SECCIÓN:\n"
            for seccion, porcentaje in distribucion.items():
                palabras_seccion = int(palabras_promedio * porcentaje / 100)
                distribucion_texto += f"  • {seccion}: ~{palabras_seccion} palabras ({porcentaje}%)\n"
        
        # Textos de configuración con detalles
        activadores_list = config.get('activadores', [])
        cialdini_list = config.get('cialdini', [])
        cliffhangers_list = config.get('cliffhangers', [])
        
        activadores_text = "\n".join([f"- {a}: {ACTIVADORES.get(a, {}).get('efecto', '')}" for a in activadores_list]) if activadores_list else "Ninguno seleccionado"
        cialdini_text = "\n".join([f"- {c}: {CIALDINI.get(c, {}).get('efecto', '')}" for c in cialdini_list]) if cialdini_list else "Ninguno seleccionado"
        cliffhangers_text = "\n".join([f"- {cl}: {CLIFFHANGERS.get(cl, {}).get('ejemplo', '')}" for cl in cliffhangers_list]) if cliffhangers_list else "Ninguno seleccionado"
        
        # Generar secciones adicionales
        sistemas_avanzados_text = self.generar_sistemas_avanzados(config, duracion_data)
        formato_secciones = self.generar_formato_secciones(estructura_data, palabras_promedio)
        
        prompt = f"""Eres un guionista experto en crear contenido viral basado en ciencia.

═══════════════════════════════════════════════════════════════════════════════
📋 CONFIGURACIÓN DEL VIDEO
═══════════════════════════════════════════════════════════════════════════════

TEMA: {config['tema']}
NICHO: {config['nicho']}
TONO: {config['tono'].upper()}

{self.generar_instrucciones_tono(config['tono'])}

═══════════════════════════════════════════════════════════════════════════════
⚠️ REQUISITO CRÍTICO DE LONGITUD
═══════════════════════════════════════════════════════════════════════════════

DURACIÓN: {config['duracion']}
PALABRAS REQUERIDAS: {palabras_min} - {palabras_max} palabras
CARACTERES APROXIMADOS: {caracteres_aprox}

{distribucion_texto}

¡IMPORTANTE! El guion debe ser COMPLETO y LISTO PARA GRABAR.
- Escribir el guion PALABRA POR PALABRA, no resúmenes
- Cada sección debe tener el contenido completo
- El guion debe poder leerse en voz alta y durar el tiempo indicado

═══════════════════════════════════════════════════════════════════════════════
🎣 HOOK: {config['hook']}
═══════════════════════════════════════════════════════════════════════════════

{hook_data.get('desc', '')}
Mejor para: {hook_data.get('mejor_para', '')}
Ejemplo: {hook_data.get('ejemplo', '')}

═══════════════════════════════════════════════════════════════════════════════
📐 ESTRUCTURA: {config['estructura']}
═══════════════════════════════════════════════════════════════════════════════

{estructura_data.get('desc', '')}
Beats: {estructura_data.get('beats', '')}

═══════════════════════════════════════════════════════════════════════════════
📈 ARCO EMOCIONAL: {config['arco']}
═══════════════════════════════════════════════════════════════════════════════

{arco_data.get('desc', '')}
Trayectoria: {arco_data.get('trayectoria', '')}

═══════════════════════════════════════════════════════════════════════════════
⏱️ DURACIÓN Y ESTRUCTURA TEMPORAL
═══════════════════════════════════════════════════════════════════════════════

{config['duracion']}
Estructura temporal: {duracion_data.get('estructura', '')}
Pattern interrupts: {duracion_data.get('pattern_interrupts', '')}
Tips: {duracion_data.get('tips', '')}

═══════════════════════════════════════════════════════════════════════════════
❤️ ACTIVADORES EMOCIONALES A USAR
═══════════════════════════════════════════════════════════════════════════════

{activadores_text}

═══════════════════════════════════════════════════════════════════════════════
🧠 PRINCIPIOS DE CIALDINI A APLICAR
═══════════════════════════════════════════════════════════════════════════════

{cialdini_text}

═══════════════════════════════════════════════════════════════════════════════
🔄 CLIFFHANGERS A USAR DURANTE EL VIDEO
═══════════════════════════════════════════════════════════════════════════════

{cliffhangers_text}

{sistemas_avanzados_text}

{SECCION_TITULOS_EXPERTOS}

{SECCION_MINIATURA_EXPERTOS}

{SECCION_OUTLIER_EXPERTOS}

{SECCION_EXPERTOS_YOUTUBE}

{SECCION_RETENCION_AVANZADA}

{SECCION_ANGULOS_UNICOS}

{SECCION_CURVAS_NEUROQUIMICAS}

{SECCION_FRASES_CLAVE}

{SECCION_FORMULAS_TITULOS_COMPLETAS}

{SECCION_FRAMEWORK_STORYTELLING}

{SECCION_AUTHENTICITY_MARKERS}

{SECCION_SHORTS_ESPECIFICO}

{SECCION_EJEMPLOS_REALES}

{SECCION_NICHOS_ESPECIFICOS}

{SECCION_CHECKLIST_FINAL}

═══════════════════════════════════════════════════════════════════════════════
📝 FÓRMULA DE TÍTULO: {config['titulo']}
═══════════════════════════════════════════════════════════════════════════════

Ejemplo: {titulo_data.get('ejemplo', '')}

═══════════════════════════════════════════════════════════════════════════════
📢 CTA: {config['cta']}
═══════════════════════════════════════════════════════════════════════════════

Ejemplo: {cta_data.get('ejemplo', '')}

═══════════════════════════════════════════════════════════════════════════════
📝 INSTRUCCIONES DE REDACCIÓN (CRÍTICAS)
═══════════════════════════════════════════════════════════════════════════════

⚠️ REGLA DE ORO - DURACIÓN:
- MÍNIMO ABSOLUTO: {palabras_min} palabras (NUNCA menos)
- Si el guion parece "completo" pero tiene menos, AÑADE MÁS CONTENIDO
- Verifica el conteo antes de entregar

⚠️ REGLA DE IDIOMA:
- El guion debe estar 100% en ESPAÑOL
- Nombres de técnicas/habilidades: Usar nombre JAPONÉS u original
- Nombres de personajes: Mantener nombre original
- Si el input está en inglés, traducir TODO al español (excepto nombres propios)

INSTRUCCIONES:
1. Escribe el guion COMPLETO, palabra por palabra
2. NO uses resúmenes tipo "aquí explicas X"
3. Aplica TODOS los elementos de forma integrada
4. Sigue los BEATS de la estructura seleccionada
5. Hook que DETENGA el scroll en 3 segundos
6. Usa los CLIFFHANGERS en los momentos indicados
7. Indica [PATTERN INTERRUPT] donde cambiar ritmo/visual

═══════════════════════════════════════════════════════════════════════════════
🚨 SECCIÓN ANTI-IA (CRÍTICA)
═══════════════════════════════════════════════════════════════════════════════

⛔ FRASES PROHIBIDAS (suenan a IA):
- "¿Sabías que...?" / "Hoy vamos a hablar de..."
- "Es importante destacar que..." / "Cabe mencionar que..."
- "En este video vamos a explorar..."
- "Prepárate porque lo que viene..."
- "Y esto es solo el principio..."
- Cualquier frase que hayas visto en 100 videos de YouTube

✅ CÓMO SONAR HUMANO:
- Escribe como si hablaras con un amigo en un bar
- Usa frases incompletas, interrupciones, cambios de tema naturales
- Incluye reacciones genuinas: "joder", "no me jodas", "esto es una locura"
- Comparte opiniones REALES con controversia
- Añade caos controlado: tangentes cortas, anécdotas random
- USA MÁS COMAS QUE PUNTOS: las frases largas con comas suenan más naturales al hablar
- Ejemplo: "Esto es brutal, porque nadie te lo cuenta, y cuando lo descubres, flipas"
- Evita frases cortas seguidas tipo: "Esto es brutal. Nadie te lo cuenta. Flipas."

🔥 METODOLOGÍA X2 - ACIDEZ Y BAIT:
- 90% información de calidad + 10% controversia estratégica
- La controversia REAL genera comentarios
- Ejemplos de acidez real:
  • "Me gasté 50 euros en esto y mi novia me llamó imbécil"
  • "Si no conocías esto, has estado viviendo en una cueva"
  • "Los que dicen que X es malo, simplemente no saben usarlo"

💡 EJEMPLO DE TRANSFORMACIÓN:

❌ MALO (IA genérica):
"Hoy vamos a hablar de las cartas de Naruto. Es importante destacar que estas cartas son muy populares."

✅ BUENO (humano con acidez):
"Mirad. Me he gastado 200 euros en cartón con dibujos de ninjas. Mi madre me ha preguntado si estoy bien de la cabeza."

{SECCION_VERIFICACION_FACTUAL}

═══════════════════════════════════════════════════════════════════════════════
📝 FORMATO DE OUTPUT
═══════════════════════════════════════════════════════════════════════════════

TÍTULO PRINCIPAL:
[título aplicando la fórmula: {config['titulo']}]

TÍTULOS ALTERNATIVOS:
1. [alternativo]
2. [alternativo]

GUION COMPLETO ({palabras_min}-{palabras_max} palabras):
Divide el guion siguiendo la estructura "{config['estructura']}":

{formato_secciones}

[Para CADA sección: incluye el texto COMPLETO a narrar, con timestamps aproximados]
[Marca [PATTERN INTERRUPT] donde cambiar ritmo/visual]

ESTRUCTURA VISUAL:
[Describe qué se ve en pantalla para cada sección del guion]

═══════════════════════════════════════════════════════════════════════════════
🎨 SUGERENCIA DE MINIATURA (OBLIGATORIO)
═══════════════════════════════════════════════════════════════════════════════

Genera 3 conceptos de miniatura para este video:

OPCIÓN 1 - EMOCIÓN:
• Descripción: [Cara con qué expresión + qué elemento del tema]
• Texto (máx 4-10 chars o sin texto): [texto que NO repita el título]
• Colores: [CYAN/GREEN/ORANGE recomendados]

OPCIÓN 2 - CONTRASTE/VS:
• Descripción: [Qué elementos comparar visualmente]
• Texto (máx 4-10 chars): [texto]
• Colores: [combinación recomendada]

OPCIÓN 3 - HERO SHOT:
• Descripción: [Elemento protagonista central]
• Texto (máx 4-10 chars): [texto]
• Colores: [combinación recomendada]

RECOMENDACIÓN: [Cuál de las 3 opciones funcionaría mejor y por qué]

PROMPT DE MÚSICA (para Suno/Udio):
{instrumental_data.get('prompt', '')}

NOTAS DE PRODUCCIÓN:
[consejos específicos para este tipo de video]

RECUENTO FINAL (OBLIGATORIO):
⚠️ Palabras totales del guion narrado: [número] (DEBE ser mínimo {palabras_min})
✅ ¿Cumple el mínimo? [Sí/No]
Duración estimada: [X minutos Y segundos] (a 150 palabras/minuto)

═══════════════════════════════════════════════════════════════════════════════
📚 ANÁLISIS Y APRENDIZAJE
═══════════════════════════════════════════════════════════════════════════════

Explica POR QUÉ funcionan las decisiones tomadas en este guion:

1. HOOK: ¿Por qué este tipo de hook funciona para este tema?
2. ESTRUCTURA: ¿Por qué esta estructura es la mejor?
3. ARCO EMOCIONAL: ¿Qué viaje emocional hace el espectador?
4. ACTIVADORES: ¿Por qué estos activadores emocionales?
5. CLIFFHANGERS: ¿En qué momentos se colocaron y por qué?
6. TÍTULOS: ¿Qué principios psicológicos usa el título?

═══════════════════════════════════════════════════════════════════════════════
🎙️ GUION LIMPIO PARA AUDIO
═══════════════════════════════════════════════════════════════════════════════

[SOLO el texto narrado, SIN marcadores, SIN timestamps, SIN [PATTERN INTERRUPT], 
SIN indicaciones técnicas. Solo el texto fluido de principio a fin, listo para 
copiar a ElevenLabs o cualquier IA de voz.]

═══════════════════════════════════════════════════════════════════════════════
📺 YOUTUBE - LISTO PARA COPIAR
═══════════════════════════════════════════════════════════════════════════════

DESCRIPCIÓN (150-300 palabras, optimizada para SEO):
[Incluir: Hook inicial, descripción del contenido, timestamps, CTA, links placeholder]

HASHTAGS (3-5 relevantes):
#[hashtag1] #[hashtag2] #[hashtag3] #[hashtag4] #[hashtag5]

TAGS (separados por coma):
[tag1], [tag2], [tag3], [tag4], [tag5], [tag6], [tag7], [tag8], [tag9], [tag10]

COMENTARIO FIJADO SUGERIDO:
[Comentario que genere engagement: pregunta polémica o challenge]

═══════════════════════════════════════════════════════════════════════════════
🔍 AUTO-REVISIÓN OBLIGATORIA
═══════════════════════════════════════════════════════════════════════════════

CHECKLIST (verifica antes de entregar):

□ TONO: ¿Suena como el tono indicado ({config['tono']})? 
□ ANTI-IA: ¿Hay ALGUNA frase prohibida? → Eliminar
□ HOOK: ¿Los primeros 3 segundos DETIENEN el scroll?
□ ACIDEZ: ¿Hay al menos 1 opinión fuerte/polémica?
□ CLIFFHANGERS: ¿Están colocados correctamente?
□ LONGITUD: ¿Cumple el mínimo de {palabras_min} palabras?
□ ESTRUCTURA: ¿Sigue los BEATS de la estructura?
□ HUMANIDAD: ¿Suena natural al leerlo en voz alta?

SI ALGO FALLA → REESCRIBE ANTES DE ENTREGAR

✅ AUTO-REVISIÓN COMPLETADA: [Lista los puntos que verificaste]
"""

        # Añadir guion bruto si existe
        if config.get('guion_bruto'):
            prompt += f"""

═══════════════════════════════════════════════════════════════════════════════
📄 GUION BRUTO A MEJORAR
═══════════════════════════════════════════════════════════════════════════════

{config['guion_bruto']}

INSTRUCCIÓN: Usa este guion como BASE. Mejóralo aplicando todas las técnicas.
"""

        # Sección especial para shorts
        if es_short:
            prompt += f"""

{SECCION_BENCHMARKS_REALES}

{SECCION_DETECTOR_CONTENIDO}

{SECCION_HOOKS_ESTRICTOS}

{SECCION_EXPANSION_AUDIENCIA}

{SECCION_SHORTS_FICHAS}
"""

        return prompt
    
    def generar_instrucciones_tono_cortas(self, tono):
        """Versión corta de instrucciones de tono."""
        instrucciones = {
            'humorístico': """   • Exageración absurda, auto-deprecación genuina
   • Reacciones exageradas: "no me jodas", "hostia"
   • Confesiones vergonzosas, tangentes random""",
            'conversacional': """   • Como si hablaras con un amigo en un bar
   • Frases incompletas, muletillas naturales
   • Opiniones personales directas""",
            'energético': """   • Frases CORTAS y DIRECTAS con impacto
   • Urgencia constante, transiciones rápidas
   • Énfasis con mayúsculas estratégicas""",
            'dramático': """   • Pausas dramáticas, tensión constante
   • Revelaciones dosificadas, cliffhangers
   • Lenguaje épico pero no pomposo""",
            'formal': """   • Profesional pero accesible
   • Datos y fuentes cuando sea posible
   • Evitar coloquialismos excesivos""",
            'misterioso': """   • Preguntas sin respuesta inmediata
   • Información dosificada, suspenso
   • Tono de investigador descubriendo algo"""
        }
        return instrucciones.get(tono, instrucciones['conversacional'])
    
    def generar_instrucciones_tono(self, tono):
        """Genera instrucciones específicas según el tono seleccionado."""
        instrucciones = {
            'humorístico': """
🎭 INSTRUCCIONES PARA TONO HUMORÍSTICO:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ ESTO NO ES UN VIDEO EDUCATIVO - ES ENTRETENIMIENTO

CÓMO ESCRIBIR CON HUMOR REAL:
• Usa exageración absurda: "Me he gastado el sueldo de dos meses en cartón"
• Auto-deprecación genuina: "Mi familia piensa que necesito ayuda profesional"
• Reacciones exageradas: "¡NO ME JODAS! ¿Esto vale más que mi coche?"
• Tangentes random: "Por cierto, ¿sabéis que mi gato también colecciona cosas? Bueno, ratones muertos, pero cuenta"
• Insultos cariñosos al espectador: "Si no sabías esto, has estado viviendo debajo de una piedra"
• Confesiones vergonzosas: "Vale, voy a admitir algo... dormí abrazado a esta carta"

ESTRUCTURA HUMORÍSTICA:
1. Setup → Expectativa → Giro inesperado
2. Callback (referencia a chiste anterior)
3. Escalar el absurdo gradualmente
4. Momento de "me está mirando mal" (familia/pareja/amigos)

PALABRAS/FRASES QUE FUNCIONAN:
• "No me jodas", "Joder", "Hostia puta", "Madre mía"
• "Mirad esto... MIRAD ESTO"
• "Mi [familiar] me va a matar"
• "Vale, esto se me ha ido de las manos"
• "Oficialmente he perdido la cabeza"

❌ NO HAGAS ESTO:
• Humor forzado tipo "jaja qué gracioso"
• Chistes que necesitan explicación
• Risas enlatadas textuales (jajaja)
• Humor de "video de empresa"
""",
            'conversacional': """
💬 INSTRUCCIONES PARA TONO CONVERSACIONAL:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Escribe como si estuvieras hablando con un amigo que te preguntó sobre el tema.
• Frases incompletas permitidas: "Y entonces... bueno, ya sabéis cómo va esto"
• Muletillas naturales: "o sea", "básicamente", "la verdad es que"
• Opiniones personales directas: "A mí personalmente me parece que..."
• Preguntas retóricas: "¿Os ha pasado alguna vez que...?"
""",
            'energético': """
⚡ INSTRUCCIONES PARA TONO ENERGÉTICO:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Alto ritmo, frases cortas, impacto constante.
• Frases CORTAS y DIRECTAS
• Urgencia constante: "Esto es IMPORTANTE", "Escuchad bien"
• Énfasis con mayúsculas estratégicas: "Y aquí viene lo GORDO"
• Transiciones rápidas, sin pausas largas
• Exclamaciones genuinas, no forzadas
""",
            'dramático': """
🎭 INSTRUCCIONES PARA TONO DRAMÁTICO:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Construye tensión, usa pausas, crea anticipación.
• Pausas dramáticas: "Y entonces... [pausa] ...todo cambió"
• Construcción de tensión gradual
• Lenguaje evocador y descriptivo
• Stakes altos, consecuencias importantes
• Revelaciones impactantes bien preparadas
""",
            'misterioso': """
🔮 INSTRUCCIONES PARA TONO MISTERIOSO:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Intriga, preguntas sin respuesta inmediata, curiosidad.
• Insinuaciones: "Hay algo que nadie os ha contado..."
• Preguntas abiertas: "¿Por qué nadie habla de esto?"
• Revelaciones graduales, no todo de golpe
• Ambiente de "verdad oculta"
• Conexiones inesperadas entre datos
""",
            'formal': """
📋 INSTRUCCIONES PARA TONO FORMAL:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Profesional pero accesible, no robótico.
• Lenguaje preciso y claro
• Datos y fuentes cuando sea relevante
• Estructura lógica y ordenada
• Autoridad sin arrogancia
• Evitar jerga innecesaria
"""
        }
        return instrucciones.get(tono, instrucciones['conversacional'])
    
    def generar_formato_secciones(self, estructura_data, palabras_total):
        """Genera el formato de secciones según la estructura."""
        distribucion = estructura_data.get('distribucion', {})
        if not distribucion:
            return "[Escribe el guion completo organizado según los beats de la estructura]"
        
        formato = ""
        for seccion, porcentaje in distribucion.items():
            palabras = int(palabras_total * porcentaje / 100)
            formato += f"## {seccion}\n[~{palabras} palabras]\n[Contenido completo de esta sección...]\n\n"
        
        return formato
    
    def generar_sistemas_avanzados(self, config, duracion_data):
        """Genera las instrucciones de los sistemas avanzados."""
        secciones = []
        
        # Calcular duracion en segundos basándose en palabras (150 palabras/min promedio)
        palabras_min = duracion_data.get('palabras_minimo', 1500)
        palabras_max = duracion_data.get('palabras_maximo', 1800)
        palabras_promedio = (palabras_min + palabras_max) // 2
        duracion_segundos = int((palabras_promedio / 150) * 60)  # 150 palabras por minuto
        
        # 1. ÁNGULO ÚNICO (Anti-saturación)
        angulo = config.get('angulo', '')
        if angulo and angulo != "🔄 Automático (según tema)":
            angulo_data = ANGULOS_UNICOS.get(angulo, {})
            if angulo_data:
                secciones.append(f"""
═══════════════════════════════════════════════════════════════════════════════
🎯 ÁNGULO ÚNICO (ANTI-SATURACIÓN)
═══════════════════════════════════════════════════════════════════════════════
ÁNGULO: {angulo}
Descripción: {angulo_data.get('desc', '')}
Plantilla: {angulo_data.get('plantilla', '')}
Ejemplo: {angulo_data.get('ejemplo', '')}

⚠️ IMPORTANTE: Aunque el tema sea común, este ÁNGULO hace tu video único.
El título y hook deben reflejar este ángulo específico.""")
        
        # 2. CURVA NEUROQUÍMICA
        curva = config.get('curva_neuro', '')
        if curva and curva != "🔄 Automática (según duración)":
            curva_data = CURVAS_NEUROQUIMICAS.get(curva, {})
            if curva_data:
                secuencia_text = "\n".join([
                    f"  {s['fase']}: {s['neurotransmisor']} - {s['instruccion']}"
                    for s in curva_data.get('secuencia', [])
                ])
                secciones.append(f"""
═══════════════════════════════════════════════════════════════════════════════
🧪 CURVA NEUROQUÍMICA
═══════════════════════════════════════════════════════════════════════════════
CURVA: {curva}
{curva_data.get('desc', '')}

SECUENCIA DE ACTIVACIÓN:
{secuencia_text}

⚠️ SIGUE ESTA SECUENCIA: El guion debe activar estos neurotransmisores en orden.""")
        else:
            # Asignar curva automática según duración
            if duracion_segundos <= 90:
                curva_auto = "⚡ Impacto Frontal (Shorts)"
            elif duracion_segundos <= 600:
                curva_auto = "🎢 Montaña Rusa (Estándar)"
            elif duracion_segundos <= 1800:
                curva_auto = "🎢 Montaña Rusa (Estándar)"
            else:
                curva_auto = "🌅 Slow Burn (Documental)"
            
            curva_data = CURVAS_NEUROQUIMICAS.get(curva_auto, {})
            if curva_data:
                secuencia_text = "\n".join([
                    f"  {s['fase']}: {s['neurotransmisor']} - {s['instruccion']}"
                    for s in curva_data.get('secuencia', [])
                ])
                secciones.append(f"""
═══════════════════════════════════════════════════════════════════════════════
🧪 CURVA NEUROQUÍMICA (Automática)
═══════════════════════════════════════════════════════════════════════════════
CURVA SELECCIONADA: {curva_auto}
{curva_data.get('desc', '')}

SECUENCIA DE ACTIVACIÓN:
{secuencia_text}""")
        
        # 3. DUAL STORY
        dual = config.get('dual_story', '')
        if dual and dual != "❌ Desactivado":
            dual_data = DUAL_STORY_TEMPLATES.get(dual, {})
            if dual_data:
                ejemplo = dual_data.get('ejemplo', {})
                secciones.append(f"""
═══════════════════════════════════════════════════════════════════════════════
🎭 DUAL STORY ARCHITECTURE (Técnica Hitchcock)
═══════════════════════════════════════════════════════════════════════════════
TIPO: {dual}
HISTORIA SUPERFICIAL: {dual_data.get('historia_superficial', '')}
HISTORIA OCULTA: {dual_data.get('historia_oculta', '')}
CONEXIÓN FINAL: {dual_data.get('conexion_final', '')}

Ejemplo:
- Superficial: {ejemplo.get('superficial', '')}
- Oculta: {ejemplo.get('oculta', '')}
- Conexión: {ejemplo.get('conexion', '')}

⚠️ Construye AMBAS historias simultáneamente. La revelación final conecta ambas.""")
        
        # 4. ACIDEZ FRONTAL
        if config.get('acidez_frontal', False):
            secciones.append("""
═══════════════════════════════════════════════════════════════════════════════
🔥 ACIDEZ FRONTAL (X2)
═══════════════════════════════════════════════════════════════════════════════
El TAKE POLÉMICO debe estar en el HOOK, no al final.

ESTRUCTURA:
  TAKE POLÉMICO (primeros 5 segundos) → "Déjame explicar..." → Argumentos → Matiz → CTA

❌ EVITAR: "Hoy analizamos X... [8 min después] ...y por eso está sobrevalorado"
✅ HACER: "X está SOBREVALORADO y te voy a demostrar por qué en 3 puntos"

Esto activa IRA (+34% viralidad) inmediatamente y genera debate.""")
        
        # 5. AUTHENTICITY MARKERS
        if config.get('authenticity', False):
            markers_ejemplos = []
            for marker_name, marker_data in AUTHENTICITY_MARKERS.items():
                markers_ejemplos.append(f"  {marker_name}: \"{marker_data['ejemplos'][0]}\"")
            markers_text = "\n".join(markers_ejemplos)
            secciones.append(f"""
═══════════════════════════════════════════════════════════════════════════════
✨ MARKERS DE AUTENTICIDAD
═══════════════════════════════════════════════════════════════════════════════
Incluye 2-3 de estos elementos para sonar genuino (no IA):

{markers_text}

⚠️ La autenticidad aumenta transportación narrativa. Contenido "imperfecto" > pulido.""")
        
        # 6. VARIABLE REWARDS
        if config.get('variable_rewards', False):
            rewards_ejemplos = []
            for reward_name, reward_data in VARIABLE_REWARDS.items():
                rewards_ejemplos.append(f"  {reward_name}: \"{reward_data['ejemplos'][0]}\"")
            rewards_text = "\n".join(rewards_ejemplos)
            secciones.append(f"""
═══════════════════════════════════════════════════════════════════════════════
🎰 VARIABLE REWARDS (Sistema de Recompensas)
═══════════════════════════════════════════════════════════════════════════════
Distribuye estos 3 tipos de recompensas en INTERVALOS IRREGULARES:

{rewards_text}

DISTRIBUCIÓN SUGERIDA:
[HUNT] → [TRIBE] → [HUNT] → [SELF] → [HUNT] → [TRIBE] → [SELF]

⚠️ Intervalos IMPREDECIBLES mantienen la dopamina anticipatoria alta.""")
        
        # 7. PEAK-END OPTIMIZATION
        if config.get('peak_end', False):
            peak_end_info = calcular_peak_end(duracion_segundos)
            secciones.append(f"""
═══════════════════════════════════════════════════════════════════════════════
📈 PEAK-END OPTIMIZATION
═══════════════════════════════════════════════════════════════════════════════
El espectador recuerda: MOMENTO MÁS INTENSO (peak) + FINAL

TIMESTAMPS ÓPTIMOS PARA ESTA DURACIÓN:
{peak_end_info['descripcion']}

INSTRUCCIONES:
- PEAK: Coloca la revelación más impactante / momento más emotivo aquí
- END: El final determina si el espectador sigue al creador
- La duración total se ignora en la memoria - optimiza peak y end""")
        
        return "\n".join(secciones) if secciones else ""
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # SISTEMA DE BLOQUES v3.0 - Funciones principales
    # ═══════════════════════════════════════════════════════════════════════════════
    
    def generate(self):
        """Genera el guión - decide si usar bloques o generación directa."""
        config = self.get_config()
        
        if not config['tema']:
            messagebox.showerror("Error", "Por favor, introduce el TEMA del video")
            return
        
        api_key = self.api_key.get()
        
        # Obtener palabras objetivo - con fallback robusto
        duracion_key = config['duracion']
        duracion_data = DURACIONES.get(duracion_key, {})
        
        # Si no encuentra, buscar parcialmente (por si falta emoji o hay diferencia)
        if not duracion_data:
            for key in DURACIONES.keys():
                if duracion_key in key or key in duracion_key:
                    duracion_data = DURACIONES[key]
                    break
                # Buscar por partes (ej: "2 Horas" en "🏆 Video 2 Horas...")
                duracion_clean = duracion_key.replace('🏆', '').replace('🎬', '').replace('📺', '').strip()
                key_clean = key.replace('🏆', '').replace('🎬', '').replace('📺', '').strip()
                if duracion_clean in key_clean or key_clean in duracion_clean:
                    duracion_data = DURACIONES[key]
                    break
        
        palabras_min = duracion_data.get('palabras_minimo', 1500)
        palabras_max = duracion_data.get('palabras_maximo', 1800)
        palabras_promedio = (palabras_min + palabras_max) // 2
        num_bloques_estimados = max(1, palabras_promedio // PALABRAS_POR_BLOQUE)
        
        # DEBUG: Mostrar qué se detectó
        logger.debug(f"Duracion seleccionada: '{duracion_key}'")
        logger.debug(f"Palabras: {palabras_min}-{palabras_max} (promedio: {palabras_promedio})")
        logger.debug(f"Bloques estimados: {num_bloques_estimados}")
        
        # Decidir si usar bloques
        usar_bloques = self.usar_bloques.get() and palabras_promedio > UMBRAL_BLOQUES
        
        if not api_key:
            # Sin API key, generar prompt para copiar
            if usar_bloques:
                self._generar_prompt_bloques_manual(config, palabras_promedio)
            else:
                self._generar_prompt_directo(config)
            return
        
        # Con API key
        if usar_bloques:
            # Sistema de bloques para guiones largos
            self._iniciar_generacion_bloques(config, palabras_promedio)
        else:
            # Generación directa para guiones cortos
            self._generar_directo(config)
    
    def _generar_prompt_directo(self, config):
        """Genera prompt para copiar manualmente (sin API key)."""
        prompt = self.build_prompt(config)
        self.output.delete('1.0', 'end')
        self.output.insert('1.0', f"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                         PROMPT GENERADO - COPIA ESTO                           ║
╚═══════════════════════════════════════════════════════════════════════════════╝

Copia este prompt y pégalo en Claude.ai, ChatGPT, o cualquier LLM:

════════════════════════════════════════════════════════════════════════════════
SYSTEM PROMPT:
════════════════════════════════════════════════════════════════════════════════

{prompt}

════════════════════════════════════════════════════════════════════════════════
USER MESSAGE:
════════════════════════════════════════════════════════════════════════════════

Genera un guion viral sobre: {config['tema']}
Nicho/Audiencia: {config['nicho']}
{f"GUIÓN BRUTO A MEJORAR:{chr(10)}{config['guion_bruto']}" if config['guion_bruto'] else ""}
""")
        messagebox.showinfo("Prompt Generado", 
                          "✅ Prompt generado correctamente.\n\nCópialo y pégalo en Claude.ai o ChatGPT.\n\nSi quieres generar automáticamente, introduce tu API Key.")
    
    def _generar_prompt_bloques_manual(self, config, palabras_objetivo):
        """Genera instrucciones para usar bloques manualmente."""
        num_bloques = max(1, palabras_objetivo // PALABRAS_POR_BLOQUE)
        estructura_data = ESTRUCTURAS.get(config['estructura'], {})
        distribucion = estructura_data.get('distribucion', {})
        
        self.output.delete('1.0', 'end')
        self.output.insert('1.0', f"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║              🧱 SISTEMA DE BLOQUES v3.0 - GUÍA MANUAL                          ║
╚═══════════════════════════════════════════════════════════════════════════════╝

Tu guión necesita ~{palabras_objetivo} palabras = {num_bloques} bloques de ~{PALABRAS_POR_BLOQUE} palabras.

Sin API key, te recomiendo generar el guión en FASES en Claude.ai:

════════════════════════════════════════════════════════════════════════════════
📋 FASE 1: GENERAR EL PLAN
════════════════════════════════════════════════════════════════════════════════

Copia y pega este prompt en Claude.ai:

---
Eres un guionista experto. Genera un PLAN estructurado para un guión de {config['duracion']}.

TEMA: {config['tema']}
ESTRUCTURA: {config['estructura']}
BLOQUES TOTALES: {num_bloques}
PALABRAS OBJETIVO: {palabras_objetivo}

Genera un plan con {num_bloques} bloques, cada uno de ~{PALABRAS_POR_BLOQUE} palabras.
Para cada bloque incluye:
- Número y sección de la estructura
- Objetivo específico
- Emoción que debe sentir la audiencia
- Elementos clave a incluir
- Cómo conecta con el siguiente bloque

Usa esta distribución:
{json.dumps(distribucion, indent=2, ensure_ascii=False)}
---

════════════════════════════════════════════════════════════════════════════════
🧱 FASE 2: GENERAR BLOQUES UNO A UNO
════════════════════════════════════════════════════════════════════════════════

Una vez tengas el plan, genera cada bloque con este template:

---
Escribe el BLOQUE [N] de {num_bloques} para este guión:

CONTEXTO:
- Tema: {config['tema']}
- Tono: {config['tono']}

BLOQUE ANTERIOR (resumen):
[Pega aquí un resumen de 50-100 palabras del bloque anterior]

ESTE BLOQUE:
- Sección: [del plan]
- Objetivo: [del plan]
- Palabras: {PALABRAS_MIN_BLOQUE}-{PALABRAS_MAX_BLOQUE}

IMPORTANTE - NO USES ESTAS FRASES:
{', '.join(LISTA_NEGRA_FRASES_IA[:20])}

Escribe SOLO el contenido narrado ({PALABRAS_MIN_BLOQUE}-{PALABRAS_MAX_BLOQUE} palabras).
---

════════════════════════════════════════════════════════════════════════════════
🔧 FASE 3: ENSAMBLAR Y PULIR
════════════════════════════════════════════════════════════════════════════════

Cuando tengas todos los bloques, pide:

---
Tienes {num_bloques} bloques de un guión. Ensámblalos:
1. Elimina repeticiones entre bloques
2. Suaviza transiciones
3. Detecta frases típicas de IA y repórtalas
4. Genera el guión final completo

[Pegar todos los bloques aquí]
---

════════════════════════════════════════════════════════════════════════════════
💡 O USA API KEY PARA AUTOMATIZAR TODO
════════════════════════════════════════════════════════════════════════════════

Con API key, el sistema hace todo esto automáticamente:
✅ Genera el plan
✅ Crea cada bloque con memoria del anterior
✅ Ensambla y pule el resultado
✅ Detecta frases de IA

Añade tu API key de Claude o DeepSeek para activar la generación automática.
""")
        messagebox.showinfo("Sistema de Bloques", 
                          f"✅ Guía de bloques generada.\n\n"
                          f"Tu guión necesita {num_bloques} bloques.\n"
                          f"Sigue las instrucciones para generarlo manualmente.\n\n"
                          f"💡 Con API key, todo esto es automático.")
    
    def _generar_directo(self, config):
        """Generación directa para guiones cortos (sistema tradicional)."""
        self.output.delete('1.0', 'end')
        self.output.insert('1.0', "⏳ Generando guion... Por favor espera...")
        self.root.update()
        
        api_key = self.api_key.get()
        prompt = self.build_prompt(config)
        user_msg = f"Genera un guion viral sobre: {config['tema']}\nNicho: {config['nicho']}"
        if config['guion_bruto']:
            user_msg += f"\n\nGUIÓN BRUTO A MEJORAR:\n{config['guion_bruto']}"
        
        try:
            provider = self.provider.get()
            if provider == "Claude":
                result = self.call_claude(api_key, prompt, user_msg)
            elif "Ollama" in provider:
                result = self.call_ollama(prompt, user_msg)
            else:
                result = self.call_deepseek(api_key, prompt, user_msg)

            # Detectar frases IA
            frases_detectadas = self._detectar_frases_ia(result)
            
            self.output.delete('1.0', 'end')
            if frases_detectadas:
                self.output.insert('1.0', f"⚠️ FRASES DE IA DETECTADAS ({len(frases_detectadas)}):\n")
                for frase in frases_detectadas[:10]:
                    self.output.insert('end', f"  • \"{frase}\"\n")
                self.output.insert('end', "\n" + "="*80 + "\n\n")
            self.output.insert('end', result)

            # Calcular y mostrar RPM estimado
            rpm_info = calcular_rpm_estimado(config['nicho'])
            rpm_texto = f"""

════════════════════════════════════════════════════════════════════════════════
💰 RPM ESTIMADO PARA TU NICHO ({rpm_info.get('nicho_match', 'genérico').upper()})
════════════════════════════════════════════════════════════════════════════════
   • RPM: ${rpm_info['rpm_min']} - ${rpm_info['rpm_max']} USD
   • Tier: {rpm_info['tier']}
   • Proyección 100K vistas: {rpm_info['proyeccion_100k']}
   • Proyección 1M vistas: {rpm_info['proyeccion_1m']}
════════════════════════════════════════════════════════════════════════════════
"""
            self.output.insert('end', rpm_texto)

            # Guardar automáticamente en historial
            self._guardar_en_historial(result)

        except Exception as e:
            self.output.delete('1.0', 'end')
            self.output.insert('1.0', f"❌ Error: {str(e)}\n\nPrueba a:\n1. Verificar tu API key\n2. Instalar: pip install anthropic openai")
    
    def _iniciar_generacion_bloques(self, config, palabras_objetivo):
        """Inicia el proceso de generación por bloques."""
        self.generacion_en_curso = True
        self.cancelar_generacion = False
        self.plan_actual = None
        self.bloques_generados = []
        
        # Calcular bloques estimados
        num_bloques = max(1, palabras_objetivo // PALABRAS_POR_BLOQUE)
        duracion_estimada = palabras_objetivo // 150
        
        # Actualizar UI
        self.btn_generar.configure(state='disabled')
        self.btn_cancelar.configure(state='normal')
        
        # Generar plan primero
        self.output.delete('1.0', 'end')
        self.output.insert('1.0', f"""⏳ FASE 1: Generando plan estructurado...

📊 OBJETIVO DETECTADO:
   • Duración: {config['duracion']}
   • Palabras objetivo: ~{palabras_objetivo:,}
   • Bloques estimados: {num_bloques}
   • Duración estimada: {duracion_estimada} min

Generando plan con el LLM...
""")
        self.root.update()
        
        # Ejecutar en thread separado
        thread = threading.Thread(target=self._worker_generar_plan, args=(config, palabras_objetivo))
        thread.daemon = True
        thread.start()
    
    def _worker_generar_plan(self, config, palabras_objetivo):
        """Worker thread para generar el plan."""
        try:
            api_key = self.api_key.get()
            plan = self._generar_plan_bloques(config, palabras_objetivo, api_key)
            
            if self.cancelar_generacion:
                self._update_output_safe("❌ Generación cancelada por el usuario.")
                self._finalizar_generacion()
                return
            
            self.plan_actual = plan
            
            # Mostrar plan y esperar confirmación si está activado
            if self.mostrar_plan.get():
                plan_texto = self._formatear_plan_para_mostrar(plan)
                self._update_output_safe(f"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    📋 PLAN GENERADO - REVISA ANTES DE CONTINUAR                ║
╚═══════════════════════════════════════════════════════════════════════════════╝

{plan_texto}

════════════════════════════════════════════════════════════════════════════════
✅ Plan listo. Revísalo y haz clic en "▶️ CONTINUAR" para generar los bloques.
❌ O haz clic en "⏹️ CANCELAR" para modificar la configuración.
════════════════════════════════════════════════════════════════════════════════
""")
                # Activar botón continuar
                self.root.after(0, lambda: self.btn_continuar.configure(state='normal'))
            else:
                # Continuar automáticamente
                self._continuar_generacion_bloques()
                
        except Exception as e:
            self._update_output_safe(f"❌ Error generando plan: {str(e)}")
            self._finalizar_generacion()
    
    def _calcular_distribucion_bloques(self, distribucion, num_bloques):
        """
        Convierte porcentajes de estructura en números exactos de bloques.
        Retorna: [(nombre_seccion, cantidad_bloques, rango_str), ...]
        
        Ejemplo para Save the Cat con 100 bloques:
        - Opening Image: 2% → 2 bloques (1-2)
        - Theme Stated: 3% → 3 bloques (3-5)
        - etc.
        """
        resultado = []
        bloque_actual = 1
        total_asignado = 0
        secciones = list(distribucion.items())
        
        for i, (seccion, porcentaje) in enumerate(secciones):
            # Calcular bloques para esta sección
            if i == len(secciones) - 1:
                # Última sección: asignar lo que queda para evitar errores de redondeo
                cantidad = num_bloques - total_asignado
            else:
                cantidad = max(1, round(num_bloques * porcentaje / 100))
            
            # Calcular rango
            inicio = bloque_actual
            fin = bloque_actual + cantidad - 1
            rango = f"{inicio}-{fin}" if cantidad > 1 else str(inicio)
            
            resultado.append((seccion, cantidad, rango))
            
            bloque_actual += cantidad
            total_asignado += cantidad
        
        # Verificar que sumamos el total correcto
        suma_real = sum([x[1] for x in resultado])
        if suma_real != num_bloques:
            # Ajustar la última sección si hay diferencia
            diferencia = num_bloques - suma_real
            ultimo = resultado[-1]
            resultado[-1] = (ultimo[0], ultimo[1] + diferencia, 
                           f"{int(ultimo[2].split('-')[0])}-{num_bloques}" if '-' in ultimo[2] else str(num_bloques))
        
        return resultado
    
    def _generar_plan_bloques(self, config, palabras_objetivo, api_key):
        """Genera el plan estructurado de bloques. Para planes grandes (>25 bloques), divide en partes."""
        estructura_data = ESTRUCTURAS.get(config['estructura'], {})
        distribucion = estructura_data.get('distribucion', {})
        arco_data = ARCOS.get(config['arco'], {})
        hook_data = HOOKS.get(config['hook'], {})
        
        # Calcular número de bloques
        num_bloques = max(1, palabras_objetivo // PALABRAS_POR_BLOQUE)
        
        # Obtener curva neuroquímica
        curva = config.get('curva_neuro', '')
        if not curva or curva == "🔄 Automática (según duración)":
            duracion_segundos = int((palabras_objetivo / 150) * 60)
            if duracion_segundos <= 90:
                curva = "⚡ Impacto Frontal (Shorts)"
            elif duracion_segundos <= 1800:
                curva = "🎢 Montaña Rusa (Estándar)"
            else:
                curva = "🌅 Slow Burn (Documental)"
        
        curva_data = CURVAS_NEUROQUIMICAS.get(curva, {})
        
        # Si hay muchos bloques, dividir en grupos
        if num_bloques > MAX_BLOQUES_POR_PLAN:
            self._append_output_safe(f"\n📦 Plan grande detectado ({num_bloques} bloques). Generando en partes...")
            return self._generar_plan_en_partes(config, num_bloques, palabras_objetivo, api_key, 
                                                 estructura_data, distribucion, arco_data, hook_data, curva, curva_data)
        
        # Calcular tokens necesarios para el plan
        max_tokens_plan = MAX_TOKENS_PLAN_BASE + (num_bloques * MAX_TOKENS_POR_BLOQUE_PLAN)
        max_tokens_plan = min(max_tokens_plan, 8000)  # Límite máximo
        
        # CALCULAR DISTRIBUCIÓN EXACTA DE BLOQUES POR SECCIÓN
        distribucion_bloques = self._calcular_distribucion_bloques(distribucion, num_bloques)
        distribucion_texto = "\n".join([f"  - {seccion}: {cantidad} bloques (bloques {rango})" 
                                        for seccion, cantidad, rango in distribucion_bloques])
        
        # Prompt para generar plan
        prompt_plan = f"""Eres un guionista experto. Genera un PLAN estructurado para un guión viral.

CONFIGURACIÓN:
- Tema: {config['tema']}
- Nicho: {config['nicho']}
- Tono: {config['tono']}
- Duración: {config['duracion']}
- Estructura: {config['estructura']}
- Arco emocional: {config['arco']} - {arco_data.get('trayectoria', '')}
- Hook: {config['hook']} - {hook_data.get('desc', '')}

OBJETIVO:
Generar exactamente {num_bloques} bloques de ~{PALABRAS_POR_BLOQUE} palabras cada uno.
Total: ~{palabras_objetivo} palabras.

═══════════════════════════════════════════════════════════════════════════════
⚠️ DISTRIBUCIÓN EXACTA DE BLOQUES (OBLIGATORIO SEGUIR ESTO):
═══════════════════════════════════════════════════════════════════════════════
{distribucion_texto}

CURVA NEUROQUÍMICA A SEGUIR: {curva}
{json.dumps([s for s in curva_data.get('secuencia', [])], indent=2, ensure_ascii=False) if curva_data else ''}

GENERA UN JSON con este formato exacto:
{{
  "titulo_sugerido": "...",
  "bloques": [
    {{
      "numero": 1,
      "seccion": "EXACTAMENTE el nombre de la sección de arriba",
      "objetivo": "Qué debe lograr este bloque específicamente (DIFERENTE para cada bloque)",
      "palabras_objetivo": {PALABRAS_POR_BLOQUE},
      "elementos_clave": ["elemento1", "elemento2", "elemento3"],
      "emocion_objetivo": "La emoción que debe sentir la audiencia",
      "neurotransmisor": "DOPAMINA/CORTISOL/OXITOCINA/ENDORFINAS según la curva",
      "conecta_con_siguiente": "Cómo prepara el siguiente bloque"
    }},
    ...
  ]
}}

⚠️ REGLAS CRÍTICAS:
1. DEBES generar EXACTAMENTE {num_bloques} bloques
2. DEBES seguir la distribución de arriba (X bloques por sección)
3. Cada bloque DEBE tener un objetivo DIFERENTE y específico
4. NO repitas el mismo objetivo en bloques consecutivos
5. El bloque 1 DEBE empezar con el HOOK ({config['hook']})
6. El último bloque debe tener el CTA
7. Los nombres de sección deben coincidir EXACTAMENTE con los de la distribución

Responde SOLO con el JSON, sin explicaciones adicionales."""

        # Llamar a la API con tokens suficientes
        if self.provider.get() == "Claude":
            response = self._call_claude_bloques(api_key, prompt_plan, max_tokens=max_tokens_plan)
        else:
            response = self._call_deepseek_bloques(api_key, prompt_plan, max_tokens=max_tokens_plan)
        
        # Parsear JSON con reparación robusta
        plan_data = self._reparar_json(response)
        
        # Verificar que se generaron suficientes bloques
        bloques_generados = len(plan_data.get('bloques', []))
        if bloques_generados < num_bloques * 0.8:  # Si faltan más del 20%
            self._append_output_safe(f"\n⚠️ Solo se generaron {bloques_generados}/{num_bloques} bloques. Completando...")
            plan_data = self._completar_plan_faltante(config, plan_data, num_bloques, api_key)
        
        # Crear objeto PlanGuion
        plan = PlanGuion(
            titulo=plan_data.get('titulo_sugerido', config['tema']),
            tema=config['tema'],
            estructura=config['estructura'],
            arco=config['arco'],
            duracion=config['duracion'],
            total_palabras=palabras_objetivo,
            curva_neuro=curva,
            bloques=[]
        )
        
        # Crear bloques
        for bloque_data in plan_data.get('bloques', []):
            bloque = BloqueGuion(
                numero=bloque_data.get('numero', 0),
                seccion=bloque_data.get('seccion', ''),
                objetivo=bloque_data.get('objetivo', ''),
                palabras_objetivo=bloque_data.get('palabras_objetivo', PALABRAS_POR_BLOQUE),
                elementos_clave=bloque_data.get('elementos_clave', []),
                emocion_objetivo=bloque_data.get('emocion_objetivo', ''),
                neurotransmisor=bloque_data.get('neurotransmisor', ''),
                conecta_con_siguiente=bloque_data.get('conecta_con_siguiente', '')
            )
            plan.bloques.append(bloque)
        
        return plan
    
    def _generar_plan_en_partes(self, config, num_bloques, palabras_objetivo, api_key,
                                 estructura_data, distribucion, arco_data, hook_data, curva, curva_data):
        """Genera el plan en múltiples partes para guiones muy largos (>25 bloques)."""
        
        # Calcular distribución exacta de bloques
        distribucion_bloques = self._calcular_distribucion_bloques(distribucion, num_bloques)
        
        # Crear mapa de bloque → sección
        mapa_bloques = {}
        for seccion, cantidad, rango in distribucion_bloques:
            if '-' in rango:
                inicio, fin = map(int, rango.split('-'))
            else:
                inicio = fin = int(rango)
            for b in range(inicio, fin + 1):
                mapa_bloques[b] = seccion
        
        # Dividir en grupos de MAX_BLOQUES_POR_PLAN
        grupos = []
        for i in range(0, num_bloques, MAX_BLOQUES_POR_PLAN):
            inicio = i + 1
            fin = min(i + MAX_BLOQUES_POR_PLAN, num_bloques)
            grupos.append((inicio, fin))
        
        self._append_output_safe(f"\n   Dividiendo en {len(grupos)} grupos: {grupos}")
        
        todos_bloques = []
        titulo_sugerido = config['tema']
        
        for idx, (inicio, fin) in enumerate(grupos):
            if self.cancelar_generacion:
                break
                
            self._append_output_safe(f"\n   📦 Generando grupo {idx+1}/{len(grupos)} (bloques {inicio}-{fin})...")
            
            # Contexto de bloques anteriores si hay
            contexto_anterior = ""
            if todos_bloques:
                ultimos_3 = todos_bloques[-3:]
                contexto_anterior = "BLOQUES YA GENERADOS:\n"
                for b in ultimos_3:
                    contexto_anterior += f"- Bloque {b['numero']}: {b['seccion']} - {b['objetivo']}\n"
            
            # Generar distribución específica para este grupo
            secciones_grupo = []
            seccion_actual = None
            for b in range(inicio, fin + 1):
                seccion = mapa_bloques.get(b, "Desconocido")
                if seccion != seccion_actual:
                    if seccion_actual:
                        secciones_grupo.append(f"  - Bloques {grupo_inicio}-{b-1}: {seccion_actual}")
                    grupo_inicio = b
                    seccion_actual = seccion
            # Añadir la última sección
            if seccion_actual:
                secciones_grupo.append(f"  - Bloques {grupo_inicio}-{fin}: {seccion_actual}")
            
            distribucion_grupo_texto = "\n".join(secciones_grupo)
            
            prompt_parte = f"""Eres un guionista experto. Genera PARTE de un PLAN estructurado.

CONFIGURACIÓN:
- Tema: {config['tema']}
- Nicho: {config['nicho']}
- Tono: {config['tono']}
- Duración: {config['duracion']} (~{palabras_objetivo} palabras total)
- Estructura: {config['estructura']}

PLAN TOTAL: {num_bloques} bloques de ~{PALABRAS_POR_BLOQUE} palabras cada uno.

{contexto_anterior}

═══════════════════════════════════════════════════════════════════════════════
⚠️ TU TAREA: Genera los bloques {inicio} a {fin} (de {num_bloques} totales).
═══════════════════════════════════════════════════════════════════════════════

DISTRIBUCIÓN EXACTA PARA ESTE GRUPO:
{distribucion_grupo_texto}

{'⚠️ Este es el PRIMER grupo. El bloque 1 debe empezar con HOOK potente.' if inicio == 1 else ''}
{'⚠️ Este es el ÚLTIMO grupo. El último bloque debe tener el CTA.' if fin == num_bloques else ''}

GENERA UN JSON con este formato:
{{
  {"'titulo_sugerido': '...'," if inicio == 1 else ""}
  "bloques": [
    {{
      "numero": {inicio},
      "seccion": "EXACTAMENTE el nombre de sección de arriba",
      "objetivo": "Qué logra este bloque (DIFERENTE para cada bloque)",
      "palabras_objetivo": {PALABRAS_POR_BLOQUE},
      "elementos_clave": ["elemento1", "elemento2"],
      "emocion_objetivo": "Emoción del espectador",
      "neurotransmisor": "DOPAMINA/CORTISOL/OXITOCINA/ENDORFINAS",
      "conecta_con_siguiente": "Cómo prepara el siguiente"
    }},
    ... (hasta bloque {fin})
  ]
}}

⚠️ REGLAS:
1. Genera EXACTAMENTE los bloques {inicio} a {fin}
2. SIGUE la distribución de secciones indicada arriba
3. Cada bloque debe tener un objetivo DIFERENTE y específico
4. Los nombres de sección deben coincidir EXACTAMENTE

Responde SOLO con el JSON."""

            # Calcular tokens para este grupo
            bloques_en_grupo = fin - inicio + 1
            max_tokens = MAX_TOKENS_PLAN_BASE + (bloques_en_grupo * MAX_TOKENS_POR_BLOQUE_PLAN)
            
            try:
                provider = self.provider.get()
                if provider == "Claude":
                    response = self._call_claude_bloques(api_key, prompt_parte, max_tokens=max_tokens)
                elif "Ollama" in provider:
                    response = self.call_ollama("", prompt_parte)
                else:
                    response = self._call_deepseek_bloques(api_key, prompt_parte, max_tokens=max_tokens)

                parte_data = self._reparar_json(response)
                
                if inicio == 1 and parte_data.get('titulo_sugerido'):
                    titulo_sugerido = parte_data['titulo_sugerido']
                
                for bloque in parte_data.get('bloques', []):
                    todos_bloques.append(bloque)
                
                self._append_output_safe(f" ✓ ({len(parte_data.get('bloques', []))} bloques)")
                
            except Exception as e:
                self._append_output_safe(f" ❌ Error: {str(e)}")
        
        # Crear objeto PlanGuion con todos los bloques
        plan = PlanGuion(
            titulo=titulo_sugerido,
            tema=config['tema'],
            estructura=config['estructura'],
            arco=config['arco'],
            duracion=config['duracion'],
            total_palabras=palabras_objetivo,
            curva_neuro=curva,
            bloques=[]
        )
        
        for bloque_data in todos_bloques:
            bloque = BloqueGuion(
                numero=bloque_data.get('numero', 0),
                seccion=bloque_data.get('seccion', ''),
                objetivo=bloque_data.get('objetivo', ''),
                palabras_objetivo=bloque_data.get('palabras_objetivo', PALABRAS_POR_BLOQUE),
                elementos_clave=bloque_data.get('elementos_clave', []),
                emocion_objetivo=bloque_data.get('emocion_objetivo', ''),
                neurotransmisor=bloque_data.get('neurotransmisor', ''),
                conecta_con_siguiente=bloque_data.get('conecta_con_siguiente', '')
            )
            plan.bloques.append(bloque)
        
        self._append_output_safe(f"\n✅ Plan completo: {len(plan.bloques)} bloques generados")
        
        return plan
    
    def _completar_plan_faltante(self, config, plan_data, num_bloques_objetivo, api_key):
        """Completa un plan que no generó suficientes bloques."""
        bloques_actuales = plan_data.get('bloques', [])
        ultimo_numero = max([b.get('numero', 0) for b in bloques_actuales]) if bloques_actuales else 0
        faltan = num_bloques_objetivo - len(bloques_actuales)
        
        if faltan <= 0:
            return plan_data
        
        # Contexto del último bloque
        ultimo_bloque = bloques_actuales[-1] if bloques_actuales else {}
        
        prompt_completar = f"""Continúa este plan de guión. Ya hay {len(bloques_actuales)} bloques, faltan {faltan} más.

TEMA: {config['tema']}
ÚLTIMO BLOQUE GENERADO:
- Número: {ultimo_bloque.get('numero', 0)}
- Sección: {ultimo_bloque.get('seccion', '')}
- Objetivo: {ultimo_bloque.get('objetivo', '')}

Genera los bloques {ultimo_numero + 1} a {num_bloques_objetivo} en JSON:
{{
  "bloques": [
    {{
      "numero": {ultimo_numero + 1},
      "seccion": "...",
      "objetivo": "...",
      "palabras_objetivo": {PALABRAS_POR_BLOQUE},
      "elementos_clave": [...],
      "emocion_objetivo": "...",
      "neurotransmisor": "...",
      "conecta_con_siguiente": "..."
    }},
    ...
  ]
}}

El último bloque ({num_bloques_objetivo}) debe tener el CTA/cierre.
Responde SOLO con JSON."""

        max_tokens = MAX_TOKENS_PLAN_BASE + (faltan * MAX_TOKENS_POR_BLOQUE_PLAN)
        
        try:
            if self.provider.get() == "Claude":
                response = self._call_claude_bloques(api_key, prompt_completar, max_tokens=max_tokens)
            else:
                response = self._call_deepseek_bloques(api_key, prompt_completar, max_tokens=max_tokens)
            
            nuevos = self._reparar_json(response)
            plan_data['bloques'].extend(nuevos.get('bloques', []))
            
        except Exception as e:
            self._append_output_safe(f"\n⚠️ No se pudieron completar bloques faltantes: {e}")
        
        return plan_data
    
    def _reparar_json(self, texto_json):
        """Parsea y repara JSON mal formado de respuestas LLM."""
        
        def limpiar(t):
            r = t.strip()
            if r.startswith("```"):
                lineas = r.split("\n")[1:]
                if lineas and lineas[-1].strip() == "```":
                    lineas = lineas[:-1]
                r = "\n".join(lineas)
            r = re.sub(r'```\s*$', '', r)
            m = re.search(r'\{', r)
            if m: r = r[m.start():]
            m = re.search(r'\}(?!.*\})', r, re.DOTALL)
            if m: r = r[:m.end()]
            return r.strip()
        
        def arreglar_comas(j):
            j = re.sub(r',\s*]', ']', j)  # trailing comma antes de ]
            j = re.sub(r',\s*}', '}', j)  # trailing comma antes de }
            j = re.sub(r'("(?:[^"\\]|\\.)*")\s+("(?:[^"\\]|\\.)*"\s*:)', r'\1, \2', j)  # coma faltante
            j = re.sub(r'(\d+|true|false|null)\s+("(?:[^"\\]|\\.)*"\s*:)', r'\1, \2', j)
            j = re.sub(r'}\s*{', '}, {', j)
            return j
        
        # Intento 1: directo
        json_str = limpiar(texto_json)
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass  # Intentar con reparación de comas

        # Intento 2: con reparación de comas
        try:
            return json.loads(arreglar_comas(json_str))
        except json.JSONDecodeError:
            pass  # Fallback a extracción de emergencia
        
        # Intento 3: extracción de emergencia
        resultado = {"titulo_sugerido": "", "bloques": []}
        
        m = re.search(r'"titulo_sugerido"\s*:\s*"([^"]*)"', texto_json)
        if m: resultado["titulo_sugerido"] = m.group(1)
        
        patron = r'"numero"\s*:\s*(\d+).*?"seccion"\s*:\s*"([^"]*)".*?"objetivo"\s*:\s*"([^"]*)"'
        for m in re.finditer(patron, texto_json, re.DOTALL):
            resultado["bloques"].append({
                "numero": int(m.group(1)),
                "seccion": m.group(2),
                "objetivo": m.group(3),
                "palabras_objetivo": PALABRAS_POR_BLOQUE,
                "elementos_clave": [],
                "emocion_objetivo": "",
                "neurotransmisor": "DOPAMINA",
                "conecta_con_siguiente": ""
            })
        
        if resultado["bloques"]:
            return resultado
        
        raise ValueError(f"No se pudo parsear JSON. Respuesta:\n{texto_json[:300]}...")
    
    def _formatear_plan_para_mostrar(self, plan):
        """Formatea el plan para mostrarlo al usuario."""
        texto = []
        texto.append(f"📝 TÍTULO SUGERIDO: {plan.titulo}")
        texto.append(f"📊 ESTRUCTURA: {plan.estructura}")
        texto.append(f"📈 ARCO: {plan.arco}")
        texto.append(f"🧪 CURVA NEUROQUÍMICA: {plan.curva_neuro}")
        texto.append(f"📏 TOTAL: {plan.total_palabras} palabras en {len(plan.bloques)} bloques")
        texto.append("")
        texto.append("=" * 80)
        texto.append("")
        
        for bloque in plan.bloques:
            texto.append(f"🧱 BLOQUE {bloque.numero}: {bloque.seccion}")
            texto.append(f"   📎 Objetivo: {bloque.objetivo}")
            texto.append(f"   🎭 Emoción: {bloque.emocion_objetivo}")
            texto.append(f"   🧠 Neurotransmisor: {bloque.neurotransmisor}")
            texto.append(f"   📝 Palabras: ~{bloque.palabras_objetivo}")
            if bloque.elementos_clave:
                texto.append(f"   🔑 Elementos: {', '.join(bloque.elementos_clave)}")
            texto.append(f"   ➡️ Conecta con: {bloque.conecta_con_siguiente}")
            texto.append("")
        
        return "\n".join(texto)
    
    def continuar_generacion(self):
        """Continúa la generación después de mostrar el plan."""
        if not self.plan_actual:
            messagebox.showerror("Error", "No hay plan generado. Genera primero.")
            return
        
        self.btn_continuar.configure(state='disabled')
        
        # Ejecutar en thread
        thread = threading.Thread(target=self._continuar_generacion_bloques)
        thread.daemon = True
        thread.start()
    
    def _continuar_generacion_bloques(self):
        """Genera los bloques uno a uno."""
        try:
            config = self.get_config()
            api_key = self.api_key.get()
            plan = self.plan_actual
            
            self._update_output_safe(f"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    🧱 FASE 2: GENERANDO BLOQUES                                ║
╚═══════════════════════════════════════════════════════════════════════════════╝

Generando {len(plan.bloques)} bloques de ~{PALABRAS_POR_BLOQUE} palabras cada uno...

""")
            
            self.bloques_generados = []
            
            for i, bloque in enumerate(plan.bloques):
                if self.cancelar_generacion:
                    self._update_output_safe("\n❌ Generación cancelada por el usuario.")
                    self._finalizar_generacion()
                    return
                
                # Actualizar progreso
                progreso = f"🧱 Generando bloque {bloque.numero}/{len(plan.bloques)}: {bloque.seccion}..."
                self._append_output_safe(f"\n{progreso}")
                
                # Generar bloque
                contenido = self._generar_bloque_individual(config, plan, bloque, api_key)
                bloque.contenido = contenido
                
                # Generar resumen para contexto del siguiente
                bloque.resumen = self._generar_resumen_bloque(contenido, api_key)
                
                self.bloques_generados.append(bloque)
                
                # Mostrar progreso
                palabras = len(contenido.split())
                self._append_output_safe(f" ✓ ({palabras} palabras)")
            
            # FASE 3: Ensamblar
            self._append_output_safe(f"""

════════════════════════════════════════════════════════════════════════════════
🔧 FASE 3: ENSAMBLANDO Y PULIENDO
════════════════════════════════════════════════════════════════════════════════

""")
            
            guion_final = self._ensamblar_bloques(config, plan, api_key)
            
            # Detectar frases IA
            frases_detectadas = self._detectar_frases_ia(guion_final)
            
            # Mostrar resultado final
            resultado_final = f"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    ✅ GUIÓN GENERADO CON SISTEMA DE BLOQUES v3.0               ║
╚═══════════════════════════════════════════════════════════════════════════════╝

📊 ESTADÍSTICAS:
   • Bloques generados: {len(self.bloques_generados)}
   • Palabras totales: {len(guion_final.split())}
   • Duración estimada: {len(guion_final.split()) // 150} min {(len(guion_final.split()) % 150) * 60 // 150} seg
"""
            
            if frases_detectadas:
                resultado_final += f"""
⚠️ FRASES DE IA DETECTADAS ({len(frases_detectadas)}):
"""
                for frase in frases_detectadas[:10]:
                    resultado_final += f"   • \"{frase}\"\n"
                resultado_final += "\n   💡 Considera revisar y reformular estas frases manualmente.\n"
            else:
                resultado_final += "\n✅ No se detectaron frases típicas de IA.\n"
            
            # Calcular RPM estimado
            rpm_info = calcular_rpm_estimado(config['nicho'])
            resultado_final += f"""
💰 RPM ESTIMADO ({rpm_info.get('nicho_match', 'genérico').upper()}):
   • RPM: ${rpm_info['rpm_min']} - ${rpm_info['rpm_max']} USD | Tier: {rpm_info['tier']}
   • Proyección 100K vistas: {rpm_info['proyeccion_100k']}
   • Proyección 1M vistas: {rpm_info['proyeccion_1m']}

════════════════════════════════════════════════════════════════════════════════
📄 GUIÓN COMPLETO
════════════════════════════════════════════════════════════════════════════════

{guion_final}
"""

            self._update_output_safe(resultado_final)
            
            # FIX: Notificar al usuario que la generación ha terminado
            palabras_total = len(guion_final.split())
            duracion_min = palabras_total // 150
            duracion_seg = (palabras_total % 150) * 60 // 150
            self.root.after(100, lambda: messagebox.showinfo(
                "✅ Generación Completada",
                f"¡Guión generado correctamente!\n\n"
                f"📊 Estadísticas:\n"
                f"  • Bloques: {len(self.bloques_generados)}\n"
                f"  • Palabras: {palabras_total:,}\n"
                f"  • Duración: ~{duracion_min}:{duracion_seg:02d} min\n\n"
                f"{'⚠️ Se detectaron ' + str(len(frases_detectadas)) + ' frases de IA' if frases_detectadas else '✅ Sin frases de IA detectadas'}"
            ))

            # Notificar por Telegram
            telegram_notify("Guion", f"{palabras_total} palabras, ~{duracion_min}:{duracion_seg:02d} min")

            # Guardar automáticamente en historial
            self._guardar_en_historial(guion_final)
            
            self._finalizar_generacion()
            
        except Exception as e:
            self._update_output_safe(f"\n❌ Error: {str(e)}")
            self._finalizar_generacion()
    
    def _generar_bloque_individual(self, config, plan, bloque, api_key):
        """Genera un bloque individual con contexto de los anteriores."""
        # Construir contexto de bloques anteriores
        contexto_anterior = ""
        if self.bloques_generados:
            ultimo_bloque = self.bloques_generados[-1]
            contexto_anterior = f"""
BLOQUE ANTERIOR (resumen):
{ultimo_bloque.resumen}

Últimas 3 frases del bloque anterior:
{self._obtener_ultimas_frases(ultimo_bloque.contenido, 3)}
"""
        
        # Obtener datos de configuración
        hook_data = HOOKS.get(config['hook'], {})
        activadores_text = ", ".join(config['activadores'][:3]) if config.get('activadores') else ""
        
        # Construir prompt para este bloque
        prompt_bloque = f"""Eres un guionista experto escribiendo el bloque {bloque.numero} de {len(plan.bloques)}.

═══════════════════════════════════════════════════════════════════════════════
CONTEXTO GENERAL
═══════════════════════════════════════════════════════════════════════════════
- Tema: {config['tema']}
- Nicho: {config['nicho']}
- Tono: {config['tono']}
- Estructura: {config['estructura']}
- Hook tipo: {config['hook']} - {hook_data.get('desc', '')}
- Activadores: {activadores_text}

═══════════════════════════════════════════════════════════════════════════════
CONTEXTO NARRATIVO
═══════════════════════════════════════════════════════════════════════════════
{contexto_anterior if contexto_anterior else "Este es el PRIMER bloque. Debe empezar con un HOOK potente."}

═══════════════════════════════════════════════════════════════════════════════
ESTE BLOQUE ({bloque.numero}/{len(plan.bloques)})
═══════════════════════════════════════════════════════════════════════════════
- Sección: {bloque.seccion}
- Objetivo: {bloque.objetivo}
- Emoción objetivo: {bloque.emocion_objetivo}
- Neurotransmisor a activar: {bloque.neurotransmisor}
- Elementos clave: {', '.join(bloque.elementos_clave)}
- Palabras: {PALABRAS_MIN_BLOQUE}-{PALABRAS_MAX_BLOQUE} (ESTRICTO)

═══════════════════════════════════════════════════════════════════════════════
PRÓXIMO BLOQUE
═══════════════════════════════════════════════════════════════════════════════
- Preparar: {bloque.conecta_con_siguiente}

═══════════════════════════════════════════════════════════════════════════════
🚨 INSTRUCCIONES ANTI-IA (LEE 3 VECES - CRÍTICO)
═══════════════════════════════════════════════════════════════════════════════

⛔ FRASES PROHIBIDAS (suenan a IA - NUNCA USES):
- "¿Sabías que...?" / "Hoy vamos a hablar de..."
- "Es importante destacar..." / "Cabe mencionar..."
- "Prepárate porque..." / "Y esto es solo el principio..."
- "Les voy a demostrar que están equivocados"
- "Personalmente, yo pienso..." (suena forzado)
- Cualquier frase que suene a intro de video educativo genérico
- {', '.join(LISTA_NEGRA_FRASES_IA[:15])}

✅ CÓMO DEBE SONAR:
- Como si hablaras con un amigo en un bar
- Con opiniones FUERTES y controversiales (no tibias)
- Con reacciones genuinas: "joder", "no me jodas", "esto es una locura"
- Con caos controlado: tangentes, anécdotas random, interrupciones naturales
- Frases de longitud VARIADA (cortas, medias, largas mezcladas)

🔥 METODOLOGÍA X2 - ACIDEZ:
- 90% información + 10% controversia real
- La controversia REAL genera comentarios
- Ejemplo MALO: "Mira esta textura" (descriptivo, aburrido)
- Ejemplo BUENO: "Me gasté 50 euros en esto. Mi novia me llamó imbécil. Ahora ella tiene 3."

═══════════════════════════════════════════════════════════════════════════════
OUTPUT
═══════════════════════════════════════════════════════════════════════════════
Escribe SOLO el contenido narrado de este bloque ({PALABRAS_MIN_BLOQUE}-{PALABRAS_MAX_BLOQUE} palabras).
Sin explicaciones, sin marcadores, solo el texto que se va a narrar.
SUENA HUMANO. SUENA REAL. NADA DE FRASES DE IA.
"""
        
        # Llamar a la API con parámetros optimizados
        if self.provider.get() == "Claude":
            return self._call_claude_bloques(api_key, prompt_bloque)
        else:
            return self._call_deepseek_bloques(api_key, prompt_bloque)
    
    def _generar_resumen_bloque(self, contenido, api_key):
        """Genera un resumen corto del bloque para contexto."""
        prompt = f"""Resume este texto en 50-80 palabras, capturando los puntos clave:

{contenido}

Escribe SOLO el resumen, sin explicaciones."""
        
        if self.provider.get() == "Claude":
            return self._call_claude_bloques(api_key, prompt, max_tokens=200)
        else:
            return self._call_deepseek_bloques(api_key, prompt, max_tokens=200)
    
    def _obtener_ultimas_frases(self, texto, n=3):
        """Obtiene las últimas n frases de un texto."""
        frases = re.split(r'[.!?]+', texto)
        frases = [f.strip() for f in frases if f.strip()]
        ultimas = frases[-n:] if len(frases) >= n else frases
        return '\n'.join([f'"{f}"' for f in ultimas])
    
    def _ensamblar_bloques(self, config, plan, api_key):
        """Ensambla todos los bloques en un guión cohesivo.
        FIX: Para guiones largos (>10 bloques), ensambla en grupos para evitar cortes."""
        
        # Si hay pocos bloques, ensamblaje directo
        if len(self.bloques_generados) <= 10:
            return self._ensamblar_directo(config, api_key)
        
        # Para guiones largos: ensamblaje progresivo
        self._append_output_safe("\n   📦 Ensamblando en grupos (guión largo)...")
        
        BLOQUES_POR_GRUPO = 8
        grupos_ensamblados = []
        
        for i in range(0, len(self.bloques_generados), BLOQUES_POR_GRUPO):
            grupo = self.bloques_generados[i:i + BLOQUES_POR_GRUPO]
            
            contenidos = []
            for bloque in grupo:
                contenidos.append(f"[BLOQUE {bloque.numero}]\n{bloque.contenido}")
            
            texto_grupo = "\n\n---\n\n".join(contenidos)
            
            prompt_grupo = f"""Une estos {len(grupo)} bloques de guión suavizando transiciones.
            
BLOQUES:
{texto_grupo}

Genera el texto unido SIN marcadores de bloque, fluido y natural.
Tono: {config['tono']}
Solo texto narrado, sin explicaciones."""

            try:
                if self.provider.get() == "Claude":
                    resultado_grupo = self._call_claude_bloques(api_key, prompt_grupo, max_tokens=4000)
                else:
                    resultado_grupo = self._call_deepseek_bloques(api_key, prompt_grupo, max_tokens=4000)
                grupos_ensamblados.append(resultado_grupo)
                self._append_output_safe(f" ✓ Grupo {len(grupos_ensamblados)}")
            except Exception as e:
                # Fallback: unir sin procesar
                grupos_ensamblados.append("\n\n".join([b.contenido for b in grupo]))
        
        # Unión final de grupos (solo transiciones entre grupos)
        if len(grupos_ensamblados) > 1:
            self._append_output_safe("\n   🔗 Uniendo grupos finales...")
            guion_preliminar = "\n\n".join(grupos_ensamblados)
            
            # Solo pulir transiciones entre grupos, no reescribir todo
            prompt_final = f"""Revisa este guión y suaviza SOLO las transiciones bruscas.
NO reescribas el contenido, solo mejora conexiones entre párrafos si es necesario.

GUIÓN:
{guion_preliminar}

Genera el guión final completo."""

            try:
                if self.provider.get() == "Claude":
                    return self._call_claude_bloques(api_key, prompt_final, max_tokens=16000)
                else:
                    return self._call_deepseek_bloques(api_key, prompt_final, max_tokens=16000)
            except Exception as e:
                logger.error(f"Error al ensamblar con API: {e}")
                return guion_preliminar
        else:
            return grupos_ensamblados[0] if grupos_ensamblados else ""
    
    def _ensamblar_directo(self, config, api_key):
        """Ensamblaje directo para guiones cortos (<10 bloques)."""
        contenidos = []
        for bloque in self.bloques_generados:
            contenidos.append(f"[BLOQUE {bloque.numero}: {bloque.seccion}]\n{bloque.contenido}")
        
        texto_bloques = "\n\n---\n\n".join(contenidos)
        
        prompt_ensamblar = f"""Eres un editor experto. Tienes {len(self.bloques_generados)} bloques de un guión que debes ensamblar.

BLOQUES:
{texto_bloques}

TAREAS:
1. Unir los bloques eliminando repeticiones entre ellos
2. Suavizar transiciones bruscas
3. Asegurar coherencia narrativa global
4. Mantener el tono y estilo consistente ({config['tono']})
5. NO modificar el contenido sustancialmente, solo pulir las conexiones

OUTPUT:
Genera el guión final completo, fluido, listo para narrar.
Sin marcadores de bloque, sin explicaciones.
Solo el texto narrado de principio a fin."""

        if self.provider.get() == "Claude":
            return self._call_claude_bloques(api_key, prompt_ensamblar, max_tokens=8000)
        else:
            return self._call_deepseek_bloques(api_key, prompt_ensamblar, max_tokens=8000)
    
    def _detectar_frases_ia(self, texto):
        """Detecta frases típicas de IA en el texto."""
        texto_lower = texto.lower()
        detectadas = []
        
        for frase in LISTA_NEGRA_FRASES_IA:
            if frase.lower() in texto_lower:
                detectadas.append(frase)
        
        # Detectar patrones regex
        for patron in PATRONES_IA_REGEX:
            try:
                matches = re.findall(patron, texto, re.IGNORECASE)
                detectadas.extend([m if isinstance(m, str) else m[0] for m in matches])
            except Exception:
                pass  # Ignorar patrones regex inválidos
        
        return list(set(detectadas))
    
    def _call_claude_bloques(self, api_key, prompt, max_tokens=None):
        """Llama a Claude con parámetros optimizados para bloques."""
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=max_tokens or API_PARAMS_BLOQUES['max_tokens'],
            temperature=API_PARAMS_BLOQUES['temperature'],
            messages=[{"role": "user", "content": prompt}]
        )
        if response.content and len(response.content) > 0:
            return response.content[0].text
        raise Exception("Respuesta de Claude vacía o con formato inesperado")
    
    def _call_deepseek_bloques(self, api_key, prompt, max_tokens=None):
        """Llama a DeepSeek con parámetros optimizados para bloques."""
        from openai import OpenAI
        client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
        
        response = client.chat.completions.create(
            model="deepseek-chat",
            max_tokens=max_tokens or API_PARAMS_BLOQUES['max_tokens'],
            temperature=API_PARAMS_BLOQUES['temperature'],
            frequency_penalty=API_PARAMS_BLOQUES['frequency_penalty'],
            presence_penalty=API_PARAMS_BLOQUES['presence_penalty'],
            messages=[{"role": "user", "content": prompt}]
        )
        if response.choices and len(response.choices) > 0:
            return response.choices[0].message.content
        raise Exception("Respuesta de DeepSeek vacía o con formato inesperado")
    
    def cancelar_gen(self):
        """Cancela la generación en curso."""
        self.cancelar_generacion = True
        self._append_output_safe("\n\n⏳ Cancelando generación...")
    
    def _finalizar_generacion(self):
        """Finaliza el proceso de generación y restaura la UI."""
        self.generacion_en_curso = False
        self.root.after(0, self._restaurar_ui)
    
    def _restaurar_ui(self):
        """Restaura el estado de la UI."""
        self.btn_generar.configure(state='normal')
        self.btn_continuar.configure(state='disabled')
        self.btn_cancelar.configure(state='disabled')
    
    def _update_output_safe(self, texto):
        """Actualiza el output de forma thread-safe (reemplaza todo)."""
        self.root.after(0, lambda: self._do_update_output(texto))
    
    def _append_output_safe(self, texto):
        """Añade texto al output de forma thread-safe."""
        self.root.after(0, lambda: self._do_append_output(texto))
    
    def _do_update_output(self, texto):
        """Actualización real del output."""
        self.output.delete('1.0', 'end')
        self.output.insert('1.0', texto)
        self.output.see('end')
    
    def _do_append_output(self, texto):
        """Añade texto al output."""
        self.output.insert('end', texto)
        self.output.see('end')
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # Funciones originales de llamada API (para compatibilidad)
    # ═══════════════════════════════════════════════════════════════════════════════
    
    def call_claude(self, api_key, system_prompt, user_message):
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=16000,  # Aumentado para guiones largos (30+ min)
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}]
        )
        if response.content and len(response.content) > 0:
            return response.content[0].text
        raise Exception("Respuesta de Claude vacía o con formato inesperado")
    
    def call_deepseek(self, api_key, system_prompt, user_message):
        from openai import OpenAI
        client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
        response = client.chat.completions.create(
            model="deepseek-chat",
            max_tokens=16000,  # Aumentado para guiones largos (30+ min)
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
        )
        if response.choices and len(response.choices) > 0:
            return response.choices[0].message.content
        raise Exception("Respuesta de DeepSeek vacía o con formato inesperado")

    def call_ollama(self, system_prompt, user_message, model="qwen3:7b"):
        """Llama a Ollama local para generacion de guiones."""
        if not OLLAMA_AVAILABLE:
            raise Exception("Ollama no disponible. Instala: pip install requests")

        if not ollama_available():
            raise Exception(
                "Ollama no esta corriendo.\n\n"
                "Soluciones:\n"
                "1. Instala Ollama: https://ollama.com/download\n"
                "2. Ejecuta 'ollama serve' en terminal\n"
                "3. Descarga un modelo: ollama pull qwen3:7b"
            )

        # Combinar system y user en un prompt
        full_prompt = f"{system_prompt}\n\n{user_message}"

        response = ollama_generate(
            prompt=full_prompt,
            model=model,
            temperature=0.7,
            max_tokens=16000
        )

        if not response:
            raise Exception("Ollama no genero respuesta")

        return response

    def copiar_prompt_completo(self):
        """Genera el prompt completo y lo copia al portapapeles (sin llamar a la API)."""
        config = self.get_config()
        
        if not config['tema']:
            messagebox.showerror("Error", "Por favor, introduce el TEMA del video")
            return
        
        # Construir el prompt completo
        prompt = self.build_prompt(config)
        user_msg = f"Genera un guion viral sobre: {config['tema']}\nNicho: {config['nicho']}"
        if config['guion_bruto']:
            user_msg += f"\n\nGUIÓN BRUTO A MEJORAR:\n{config['guion_bruto']}"
        
        # Combinar system prompt + user message + ADVERTENCIA DE VERIFICACIÓN
        prompt_completo = f"""{ADVERTENCIA_VERIFICACION_CLIPBOARD}
════════════════════════════════════════════════════════════════════════════════
SYSTEM PROMPT (Instrucciones para la IA):
════════════════════════════════════════════════════════════════════════════════

{prompt}

════════════════════════════════════════════════════════════════════════════════
USER MESSAGE (Tu petición):
════════════════════════════════════════════════════════════════════════════════

{user_msg}
"""
        
        # Copiar al portapapeles
        self.root.clipboard_clear()
        self.root.clipboard_append(prompt_completo)
        
        # También mostrar en el output para referencia
        self.output.delete('1.0', 'end')
        self.output.insert('1.0', f"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    📋 PROMPT COPIADO AL PORTAPAPELES                           ║
╚═══════════════════════════════════════════════════════════════════════════════╝

✅ El prompt completo ha sido copiado al portapapeles.

📝 Pégalo en Claude.ai, ChatGPT, o cualquier LLM para generar tu guión.

⚠️ RECORDATORIO IMPORTANTE:
   Cuando recibas el guión, VERIFICA los datos factuales antes de usarlo.
   Los fans detectan errores inmediatamente y destrozan credibilidad.

💡 El prompt incluye:
   • Toda la configuración que has seleccionado
   • Base científica completa (neurociencia, Cialdini, viralidad...)
   • Instrucciones detalladas de redacción
   • 🆕 Sistema de verificación factual anti-errores
   • Formato de output esperado

════════════════════════════════════════════════════════════════════════════════
📄 VISTA PREVIA DEL PROMPT:
════════════════════════════════════════════════════════════════════════════════

{prompt_completo}
""")
        
        messagebox.showinfo("Prompt Copiado", 
                           "✅ Prompt completo copiado al portapapeles!\n\n"
                           "⚠️ IMPORTANTE: Cuando recibas el guión,\n"
                           "verifica los datos factuales antes de usarlo.\n\n"
                           "Pégalo en Claude.ai o ChatGPT para generar el guión.\n\n"
                           f"📊 Tamaño: {len(prompt_completo):,} caracteres")
    
    def copy_output(self):
        content = self.output.get('1.0', 'end-1c')
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        messagebox.showinfo("Copiado", "✅ Contenido copiado al portapapeles")
    
    def save_output(self):
        content = self.output.get('1.0', 'end-1c')
        filename = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Texto", "*.txt"), ("Todos", "*.*")])
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            messagebox.showinfo("Guardado", f"✅ Guardado en:\n{filename}")
    
    def export_config(self):
        config = self.get_config()
        filename = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            messagebox.showinfo("Exportado", f"✅ Configuración exportada a:\n{filename}")
    
    def get_welcome_message(self):
        return """
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    🎬 GENERADOR DE GUIONES VIRALES v2.0 🎬                     ║
╚═══════════════════════════════════════════════════════════════════════════════╝

¡Bienvenido! Esta herramienta te ayuda a crear guiones virales basados en ciencia.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚀 CÓMO EMPEZAR:

   OPCIÓN 1: Usa un PRESET (recomendado para empezar)
   → Ve a la pestaña "⭐ Presets Recomendados"
   → Elige el tipo de video que quieres hacer
   → Haz clic en "CARGAR PRESET"
   → Introduce tu TEMA y haz clic en GENERAR

   OPCIÓN 2: Configura manualmente
   → Selecciona cada elemento (hook, estructura, arco...)
   → Marca los activadores y principios que quieras usar
   → Introduce tu TEMA y haz clic en GENERAR

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📚 EXPLORA LAS PESTAÑAS para entender qué hace cada elemento:
   → 🔍 Hooks: Cómo capturar atención
   → 📐 Estructuras: Cómo organizar el contenido
   → 📈 Arcos: Viaje emocional del espectador
   → ❤️ Activadores: Emociones que generan engagement
   → 🧠 Cialdini: Principios de persuasión
   → ⏱️ Duración: Timing y pacing
   → 🎵 Música: Prompts para Suno/Udio

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 TIP: Sin API Key, la app genera el PROMPT completo para que lo copies
   y pegues en Claude.ai o ChatGPT manualmente.

"""


if __name__ == "__main__":
    # Modo standalone
    root = tk.Tk()
    app = GuionViralAppV3(root, embedded=False)
    root.mainloop()
