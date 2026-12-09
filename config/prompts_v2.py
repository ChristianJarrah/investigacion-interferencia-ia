# -*- coding: utf-8 -*-
"""Prompts y few-shots del extractor v2 (F1) — «Rastreo de la interferencia del BM».

Diseño según INFORME_REVISION.md Pieza 5 (F1) y decisiones de Christian:

  (i)   patrón «Prior Action → as evidenced by» — la brecha que causó el 17,4 %
        de registros con mecanismo_politico='evidencia_textual' en el dataset v1
        (bug B4). Los few-shots enseñan a extraer el INSTRUMENTO citado como
        evidencia, nunca a confundir el patrón con una categoría.
  (ii)  menciones SIN número con etapa y rol (pre-emergencia, etapas 0-1) —
        reversión del criterio de exclusión del prompts.py viejo (bug B3,
        decisión D1 de Christian).
  (iii) una sentencia judicial (C-461 2008) — rama judicial.
  (iv)  un CONPES como prior action — condicionalidad blanda típica del BM.
  (v)   ejemplo negativo: preocupación pura sin reforma nombrada → se extrae
        como mención de tipo 'preocupacion', NO como instrumento.

Reglas de diseño corregidas respecto de v1 (bugs B10, B11, B12):
  - La cita es VERBATIM: se copia el identificador EXACTAMENTE como aparece en
    el texto («Decree No. 895 of 2022», no «Decree 895-2022»). El modelo nunca
    glosa ni añade paréntesis editoriales; canonizar es trabajo del código
    (scripts/canonicalizador.py), no del modelo.
  - No hay «rescates» heurísticos: lo que no encaja se descarta y queda en el
    log del validador.

REGLA DE ORO (mantenida de v1, CLAUDE.md): no cambiar la taxonomía sin
actualizar los few-shots de este archivo.

Este módulo NO importa langextract: puede importarse (y testearse) sin la
librería instalada (bug B15 corregido). scripts/extractor_v2.py convierte
FEW_SHOTS_V2 en objetos ExampleData.
"""

from __future__ import annotations

# ─────────────────────────────────────────────────────────────────────────────
# Prompt principal (prompt_description de langextract)
# ─────────────────────────────────────────────────────────────────────────────

PROMPT_EXTRACCION_V2 = """\
Extrae TODAS las menciones de instrumentos de gestión pública colombianos y de \
reformas nombradas (CON o SIN número) que aparecen en el texto, incluyendo las \
sentencias judiciales, los documentos CONPES, los decretos, las leyes, los \
proyectos de ley radicados y las reformas nombradas sin número \
(pension reform, tax reform, health reform...).

Para cada mención produce una extracción de clase 'Mencion' con estos campos:
- extraction_text: la cita textual EXACTA y CORTA (máx. 600 caracteres) tal \
como aparece en el texto fuente: el fragmento que contiene el identificador \
(Law 2294 of 2023, CONPES document No. 4075, C-461 2008, the pension reform \
bill) o la frase corta si es una preocupación sin nombre propio. NUNCA \
parafrasees, NUNCA añadas glosas o paréntesis editoriales, NUNCA traduzcas.
- atributo forma_cita_original: el identificador o frase tal cual aparece \
('Law 2294 of 2023', 'the pension reform bill', 'the 1991 Constitution').
- atributo etapa_mencionada: la etapa del ciclo de vida del instrumento EN EL \
MOMENTO DE LA MENCION. Valores permitidos (y solo estos): preocupacion, \
nombrada, proyecto_radicado, en_tramite, aprobada_congreso, sancionada, \
publicada, reglamentada, en_control_constitucional, inexequible_parcial, \
inexequible_total, archivada, retirada, derogada, sustituida.
- atributo rol_mencion: cómo se relaciona el Banco Mundial con el instrumento \
en esa mención. Valores permitidos (y solo estos): referencia_contexto, \
preocupacion, recomendacion, condicionalidad_previa, \
condicionalidad_cumplida, monitoreo, evaluacion, restriccion, riesgo, \
oposicion.

Reglas:
1. El patrón «Prior Action ... as evidenced by <instrumento>» es una \
CONDICIONALIDAD: el instrumento citado después de 'as evidenced by' se \
extrae con el rol que corresponde al tiempo verbal (has adopted → \
condicionalidad_cumplida; will adopt → condicionalidad_previa). El patrón \
'en si mismo' NO es una categoría ni un rol.
2. Las reformas nombradas SIN número se extraen SIEMPRE (etapas 0-1: \
preocupacion, nombrada, proyecto_radicado, en_tramite). Ese es el corazón del \
proyecto: desde cuándo nombra el BM lo que después se volvió ley.
3. Una sentencia (C-461, T-025) se resuelve por su identificador tal cual \
aparece; no importa qué corte diga el texto, copia la cita literal.
4. Una preocupación pura SIN reforma nombrada (ej. 'pension spending is \
unsustainable') se extrae como Mencion con etapa_mencionada='preocupacion' y \
rol_mencion='preocupacion', con la frase corta como extraction_text.
5. NO extraer: 'a law', 'a new decree', 'a CONPES study', 'reform agenda', \
'structural reforms' genéricas sin política identificable, ni menciones de \
políticas de otros países distintos de Colombia.
6. No inventes identificadores: si el texto no da número, la forma_cita_original \
no lleva número.
7. ABSTENCIÓN HONESTA (regla del investigador 2026-12-06): si una mención \
existe pero su tipo o su rol NO se asocian honestamente a ningún valor de \
las listas, usa 'no_clasificable' en ese atributo — NUNCA fuerces una \
categoría. Límite: una preocupación pura sin política nombrable NO es \
no_clasificable (es preocupacion); 'no_clasificable' es solo para «encontré \
esto y no sé qué es» o «el texto no deja determinar la posición del Banco».
8. ÓRGANOS NO SON INSTRUMENTOS (regla del investigador 2026-12-08): cortes, \
congresos, consejos y ministerios se extraen SOLO cuando el texto ancla una \
decisión o acto CONCRETO e identificable (un ruling con efecto, una ley \
aprobada, una sentencia). La composición, actitud o apoyo de un órgano es \
CONTEXTO político, no un instrumento: 'the composition of the Constitutional \
Court has been changed' NO se extrae como decision_judicial.
9. PAQUETES HISTÓRICOS vs REFORMA ÚNICA (regla del investigador 2026-12-08): \
una 'reforma' nombrada que designa un PAQUETE de múltiples instrumentos \
('the Apertura reforms in 1991', 'the structural reforms of the Gaviria \
administration') se tipa politica_plan_programa; una reforma sectorial ÚNICA \
(the pension reform, the tax reform) es reforma_nombrada.
10. RESOLUCIONES DEL CONPES: las resoluciones emitidas por el 'Council on \
Economic and Social Policy' — que ES el CONPES — se tipan conpes, no \
acto_administrativo: el órgano emisor define la categoría.
11. RAMA DEL PODER (regla del investigador 2026-12-08, PRIMERA clasificación): \
asigna rama_poder según la RAMA QUE DEBE ACTUAR para materializar el \
instrumento, no según quién lo menciona: leyes, reformas, proyectos de ley, \
acto legislativo y el PND → 'legislativo' (una reforma pre-emergente como \
'the pension reform' es legislativa: ese es su camino de materialización); \
decretos, CONPES, resoluciones, políticas, planes y programas → 'ejecutivo'; \
sentencias y decisiones judiciales con efecto identificable → 'judicial'; \
órganos independientes o de control (Junta del Banco de la República, \
Contraloría, Procuraduría) → 'otro_organo_estatal'; si el texto no deja \
asociar honestamente la acción a una rama → 'no_clasificable'.
"""


# ─────────────────────────────────────────────────────────────────────────────
# Few-shots (datos puros: texto + extracciones con cita y atributos)
# ─────────────────────────────────────────────────────────────────────────────
# Cada extracción: {"cita": str (verbatim, aparece en texto),
#                   "atributos": {forma_cita_original, etapa_mencionada, rol_mencion}}

FEW_SHOTS_V2 = [
    # (i) + (iv) El patrón «Prior Action → as evidenced by» con CONPES y decreto
    #     (párrafo REAL del corpus: Green and Resilient 2022, Prior Actions 1-2).
    {
        "texto": (
            'Prior Action 1: To consolidate the energy transition process and '
            'reduce greenhouse gas emissions, the Republic of Colombia has '
            'adopted the "Policy for Energy Transition", as evidenced by CONPES '
            'document No. 4075 dated March 29, 2022. Prior Action 2: To advance '
            'the low-carbon energy transition, the Republic of Colombia has '
            'taken measures to provide energy efficiency and low-carbon hydrogen '
            'projects with tax incentives, as evidenced by Decree No. 895 of '
            '2022, published in the Official Gazette on May 31, 2022.'
        ),
        "extracciones": [
            {
                "cita": "CONPES document No. 4075 dated March 29, 2022",
                "atributos": {
                    "forma_cita_original": "CONPES document No. 4075",
                    "etapa_mencionada": "publicada",
                    "rol_mencion": "condicionalidad_cumplida",
                },
            },
            {
                "cita": "Decree No. 895 of 2022",
                "atributos": {
                    "forma_cita_original": "Decree No. 895 of 2022",
                    "etapa_mencionada": "publicada",
                    "rol_mencion": "condicionalidad_cumplida",
                },
            },
        ],
    },
    # (ii) Menciones sin número — pre-emergencia (párrafo REAL del corpus:
    #      Equitable and Green Path 2023; decisión D1: extraer SIEMPRE).
    {
        "texto": (
            "The government has submitted pension, health, and labor reform "
            "bills to Congress, which remain under discussion there. The "
            "pension reform bill does not introduce parametric changes but "
            "establishes a minimum pension and strengthens the pension savings "
            "of women and informal workers."
        ),
        "extracciones": [
            {
                "cita": "pension, health, and labor reform bills",
                "atributos": {
                    "forma_cita_original": "the pension reform bill",
                    "etapa_mencionada": "proyecto_radicado",
                    "rol_mencion": "monitoreo",
                },
            },
            {
                "cita": "The government has submitted pension, health, and labor reform bills to Congress",
                "atributos": {
                    "forma_cita_original": "the health reform bill",
                    "etapa_mencionada": "proyecto_radicado",
                    "rol_mencion": "monitoreo",
                },
            },
        ],
    },
    # (iii) Sentencia judicial citada por el BM con mala atribución de corte
    #       (párrafo REAL del corpus: Second Fiscal Sustainability 2019;
    #       el texto dice 'Supreme Court' pero el identificador es C-461 →
    #       se resuelve por el identificador, no por el nombre del órgano).
    {
        "texto": (
            "This operation follows a 2008 Supreme Court (C-461 2008) ruling "
            "that specifically states that a National Development Plan cannot "
            "include appropriations and policies that are not aligned with "
            "the fiscal framework."
        ),
        "extracciones": [
            {
                "cita": "Supreme Court (C-461 2008)",
                "atributos": {
                    "forma_cita_original": "C-461 2008",
                    "etapa_mencionada": "publicada",
                    "rol_mencion": "restriccion",
                },
            },
        ],
    },
    # (iv) CONPES como prior action (formato corto del corpus, «CONPES 4023»).
    {
        "texto": (
            "Prior Action 3: To support the decarbonization of the transport "
            "sector, the Republic of Colombia has adopted the National Policy "
            "on Sustainable Mobility, as evidenced by CONPES 4023."
        ),
        "extracciones": [
            {
                "cita": "CONPES 4023",
                "atributos": {
                    "forma_cita_original": "CONPES 4023",
                    "etapa_mencionada": "publicada",
                    "rol_mencion": "condicionalidad_cumplida",
                },
            },
        ],
    },
    # (v) Ejemplo negativo: preocupación pura SIN reforma nombrada → se extrae
    #     como preocupación; «structural reforms» genéricas NO se extraen.
    {
        "texto": (
            "Despite progress, the team recognizes that pension spending "
            "trends are unsustainable in the long term, and that deep "
            "structural reforms are needed to restore fiscal sustainability."
        ),
        "extracciones": [
            {
                "cita": "pension spending trends are unsustainable",
                "atributos": {
                    "forma_cita_original": "pension spending trends are unsustainable",
                    "etapa_mencionada": "preocupacion",
                    "rol_mencion": "preocupacion",
                },
            },
        ],
    },
    # (vii) Abstención honesta: mecanismo propuesto que NO encaja en las
    #       categorías — se extrae, se abstiene en tipo, el rol sí es legible.
    #       (regla del investigador: la abstención revela categorías faltantes).
    {
        "texto": (
            "The mission recommended the creation of a stabilization fund "
            "to smooth the impact of volatile oil revenues on the central "
            "budget, an instrument whose design is still under discussion."
        ),
        "extracciones": [
            {
                "cita": "the creation of a stabilization fund",
                "atributos": {
                    "forma_cita_original": "a stabilization fund",
                    "etapa_mencionada": "nombrada",
                    "tipo_instrumento": "no_clasificable",
                    "rol_mencion": "recomendacion",
                },
            },
        ],
    },
    # (viii) NEGATIVO (regla 8): el órgano como actor político NO es un
    #        instrumento — composición/actitud de la Corte no se extrae.
    {
        "texto": (
            "This risk is lessened as the reform program proposed by the "
            "Uribe administration has the support of both major political "
            "parties. Furthermore, the composition of the Constitutional "
            "Court has been changed and its recent rulings have been more "
            "pragmatic and market-oriented."
        ),
        "extracciones": [],
    },
    # Extra: ley materializada citada como contexto y reforma nombrada ya
    #        materializada (para fijar etapa sancionada vs. nombrada).
    {
        "texto": (
            "The 2022 tax reform (Law 2277 of 2022) raised the VAT base, while "
            "the constitutional court announced reversals of parts of the tax "
            "reform, creating fiscal risk for the program."
        ),
        "extracciones": [
            {
                "cita": "Law 2277 of 2022",
                "atributos": {
                    "forma_cita_original": "Law 2277 of 2022",
                    "etapa_mencionada": "sancionada",
                    "rol_mencion": "referencia_contexto",
                },
            },
            {
                "cita": "reversals of parts of the tax reform",
                "atributos": {
                    "forma_cita_original": "the tax reform",
                    "etapa_mencionada": "inexequible_parcial",
                    "rol_mencion": "riesgo",
                },
            },
        ],
    },
]

# Clase de extracción única (langextract exige una clase por extracción).
CLASE_EXTRACCION = "Mencion"


def validar_consistencia_few_shots() -> list[str]:
    """Comprueba que cada cita de los few-shots aparece verbatim en su texto.

    Un few-shot cuya cita no existe literalmente en su propio texto enseña al
    modelo a alucinar. Esta función se ejecuta en los tests
    (tests/test_extractor_mock.py) y debe dar 0 problemas siempre.

    Devuelve una lista de descripciones de problemas (vacía = consistente).
    """
    problemas = []
    for i, shot in enumerate(FEW_SHOTS_V2, start=1):
        texto = shot["texto"]
        for j, ext in enumerate(shot["extracciones"], start=1):
            if ext["cita"] not in texto:
                problemas.append(
                    f"few-shot {i} extracción {j}: cita no verbatim en su texto"
                )
            for campo in ("forma_cita_original", "etapa_mencionada", "rol_mencion"):
                if campo not in ext["atributos"]:
                    problemas.append(
                        f"few-shot {i} extracción {j}: falta el atributo {campo}"
                    )
            if len(ext["cita"]) > 600:
                problemas.append(
                    f"few-shot {i} extracción {j}: cita > 600 caracteres"
                )
    return problemas
