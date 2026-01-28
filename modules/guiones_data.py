#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║        🎬 DATOS DEL SISTEMA DE GUIONES VIRALES v3.0 - STUD.I.A               ║
║                                                                               ║
║   Contiene todas las constantes, secciones científicas y presets             ║
║   extraídos del sistema original de 9400+ líneas                             ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional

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
