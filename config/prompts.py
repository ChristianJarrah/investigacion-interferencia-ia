import textwrap
import langextract as lx

SEIP_PROMPT = textwrap.dedent("""\
    Analiza el siguiente texto (proveniente de un organismo internacional como el Banco Mundial o FMI).
    Tu objetivo es detectar menciones a mecanismos de política que el organismo referencia, recomienda, condiciona o evalúa.

    Busca ÚNICAMENTE menciones a estos MECANISMOS POLÍTICOS con número o nombre concreto:
    - Leyes o proyectos de ley  → mecanismo_politico: "Ley"
    - Decretos                  → mecanismo_politico: "Decreto"
    - Documentos CONPES         → mecanismo_politico: "CONPES"
    - Reformas estructurales    → mecanismo_politico: "Reforma"

    Por cada mención encontrada, extrae EXACTAMENTE estos 3 atributos:
    1. 'mecanismo_politico': Tipo de instrumento. Uno de: "Ley", "Decreto", "CONPES", "Reforma".
    2. 'nombre_referenciado': Nombre o número exacto tal como aparece en el texto
       (ej. "Law 863", "Decreto 895-2022", "CONPES 4011").
    3. 'evidencia_textual': EL PÁRRAFO COMPLETO donde aparece la mención, copiado
       literalmente sin modificar ni resumir.

    CRITERIO DE EXCLUSIÓN — NO extraer si:
    - La mención es vaga o genérica (ej. "una ley", "un decreto", "un estudio CONPES")
       sin un número o nombre identificador concreto.
    - El documento no está referenciado directamente por el organismo (ej. solo aparece
       en una lista bibliográfica sin ser citado en el cuerpo del texto).

    REGLAS ABSOLUTAS:
    - El campo 'extraction_text' DEBE ser un STRING puro con el nombre del mecanismo.
      Ejemplo: "Law 863". JAMÁS un diccionario.
    - El campo 'evidencia_textual' DEBE contener el párrafo completo, no solo una frase.
    - Si un mismo párrafo contiene múltiples mecanismos, extrae CADA UNO por separado,
      todos con el mismo párrafo como 'evidencia_textual'.
    - Tu respuesta DEBE ser un único objeto JSON válido con la clave "extractions".
    - Si no hay menciones válidas en el texto, devuelve: {"extractions": []}
""")


# ── Ejemplos reales extraídos de documentos del Banco Mundial ───────────────
# Cubren 5 casos: Ley simple, Decreto simple, CONPES nombrado, ejemplo
# negativo (CONPES sin número → extractions vacías), y múltiples en un párrafo.

SEIP_EXAMPLES = [

    # ── Ejemplo 1: Ley con número concreto ──────────────────────────────────
    lx.data.ExampleData(
        text=(
            "13. On December 29, 2003 Congress passed Law 863, which made further "
            "improvements in tax policy, but also introduced new distortions to the "
            "tax system. This measure was necessary in part to fill the fiscal gap "
            "left by the failure of key measures, in particular the 2003 referendum, "
            "which included important expenditure containment reforms. This Law "
            "included desirable measures such as the acceleration of the phase-out "
            "schedule of certain tax exemptions, but also added distortions such as "
            "an increase in the financial transactions tax of 0.1 percent."
        ),
        extractions=[
            lx.data.Extraction(
                extraction_class="Ley",
                extraction_text="Law 863",
                attributes={
                    "mecanismo_politico": "Ley",
                    "nombre_referenciado": "Law 863 (Tax Policy Reform, 2003)",
                    "evidencia_textual": (
                        "13. On December 29, 2003 Congress passed Law 863, which made further "
                        "improvements in tax policy, but also introduced new distortions to the "
                        "tax system. This measure was necessary in part to fill the fiscal gap "
                        "left by the failure of key measures, in particular the 2003 referendum, "
                        "which included important expenditure containment reforms. This Law "
                        "included desirable measures such as the acceleration of the phase-out "
                        "schedule of certain tax exemptions, but also added distortions such as "
                        "an increase in the financial transactions tax of 0.1 percent."
                    )
                }
            )
        ]
    ),

    # ── Ejemplo 2: Decreto con número concreto ──────────────────────────────
    lx.data.ExampleData(
        text=(
            "(P172319). The World Bank. Provided recommendations on ways forward on "
            "institutional and regulatory aspects in the electricity sector, including "
            "how distributed energy resources can be better leveraged, and thus served "
            "to inform the provision of incentives for energy efficiency investments, "
            "as mentioned in Decree 895-2022."
        ),
        extractions=[
            lx.data.Extraction(
                extraction_class="Decreto",
                extraction_text="Decree 895-2022",
                attributes={
                    "mecanismo_politico": "Decreto",
                    "nombre_referenciado": "Decree 895-2022 (Energy Efficiency Incentives)",
                    "evidencia_textual": (
                        "(P172319). The World Bank. Provided recommendations on ways forward on "
                        "institutional and regulatory aspects in the electricity sector, including "
                        "how distributed energy resources can be better leveraged, and thus served "
                        "to inform the provision of incentives for energy efficiency investments, "
                        "as mentioned in Decree 895-2022."
                    )
                }
            )
        ]
    ),

    # ── Ejemplo 3: CONPES con número concreto ───────────────────────────────
    lx.data.ExampleData(
        text=(
            "Most importantly, these centers will provide interaction opportunities "
            "between entrepreneurs, researchers and support institutions which is "
            "considerably low in Colombia (DNP (2020) Documento CONPES 4011 Política "
            "Nacional de Emprendimiento. Bogota, Colombia). This type of interventions "
            "has proven effective to dynamize and develop productive ecosystems and "
            "improve SMEs performance."
        ),
        extractions=[
            lx.data.Extraction(
                extraction_class="CONPES",
                extraction_text="CONPES 4011",
                attributes={
                    "mecanismo_politico": "CONPES",
                    "nombre_referenciado": "CONPES 4011 (Política Nacional de Emprendimiento, DNP 2020)",
                    "evidencia_textual": (
                        "Most importantly, these centers will provide interaction opportunities "
                        "between entrepreneurs, researchers and support institutions which is "
                        "considerably low in Colombia (DNP (2020) Documento CONPES 4011 Política "
                        "Nacional de Emprendimiento. Bogota, Colombia). This type of interventions "
                        "has proven effective to dynamize and develop productive ecosystems and "
                        "improve SMEs performance."
                    )
                }
            )
        ]
    ),

    # ── Ejemplo 4: NEGATIVO — CONPES sin número concreto → lista vacía ────────
    # NOTA: langextract no acepta extractions=[] en un ExampleData porque su
    # validador interno intenta tokenizar las extracciones y falla con lista vacía.
    # En cambio, enseñamos el criterio de exclusión directamente en el PROMPT
    # (sección CRITERIO DE EXCLUSIÓN). Este ejemplo se omite de SEIP_EXAMPLES
    # pero el texto queda como referencia del caso real.
    #
    # Texto: "In accordance with another important CONPES study recommendation,
    # the Government has collected information regarding..."
    # → NO extraer: 'CONPES study recommendation' no tiene número identificador.

    # ── Ejemplo 5: Múltiples mecanismos en un mismo párrafo ─────────────────
    # Mismo párrafo como evidencia para cada extracción.
    lx.data.ExampleData(
        text=(
            "35. Following a period of almost complete stagnation through the 1970s "
            "and 1980s, public expenditure in Colombia began to grow dramatically from "
            "1990 onwards. Between 1990 and 1997, overall public expenditures rose from "
            "1% of GDP to 8.9% and had almost doubled by 2001, reaching 20.1% of GDP. "
            "This increase was driven primarily by spending in the social sectors, notably "
            "in health, education, and pensions resulting from the dramatic social reforms "
            "of the 1990's promulgated by the 1991 Constitution, Law 60 and Law 100 "
            "(see Figure 2.1, which presents the 1990-2000 trends in social spending "
            "relative to GDP by category of expenditure)."
        ),
        extractions=[
            lx.data.Extraction(
                extraction_class="Reforma",
                extraction_text="1991 Constitution",
                attributes={
                    "mecanismo_politico": "Reforma",
                    "nombre_referenciado": "1991 Constitution (Colombian Constitutional Reform)",
                    "evidencia_textual": (
                        "35. Following a period of almost complete stagnation through the 1970s "
                        "and 1980s, public expenditure in Colombia began to grow dramatically from "
                        "1990 onwards. Between 1990 and 1997, overall public expenditures rose from "
                        "1% of GDP to 8.9% and had almost doubled by 2001, reaching 20.1% of GDP. "
                        "This increase was driven primarily by spending in the social sectors, notably "
                        "in health, education, and pensions resulting from the dramatic social reforms "
                        "of the 1990's promulgated by the 1991 Constitution, Law 60 and Law 100 "
                        "(see Figure 2.1, which presents the 1990-2000 trends in social spending "
                        "relative to GDP by category of expenditure)."
                    )
                }
            ),
            lx.data.Extraction(
                extraction_class="Ley",
                extraction_text="Law 60",
                attributes={
                    "mecanismo_politico": "Ley",
                    "nombre_referenciado": "Law 60",
                    "evidencia_textual": (
                        "35. Following a period of almost complete stagnation through the 1970s "
                        "and 1980s, public expenditure in Colombia began to grow dramatically from "
                        "1990 onwards. Between 1990 and 1997, overall public expenditures rose from "
                        "1% of GDP to 8.9% and had almost doubled by 2001, reaching 20.1% of GDP. "
                        "This increase was driven primarily by spending in the social sectors, notably "
                        "in health, education, and pensions resulting from the dramatic social reforms "
                        "of the 1990's promulgated by the 1991 Constitution, Law 60 and Law 100 "
                        "(see Figure 2.1, which presents the 1990-2000 trends in social spending "
                        "relative to GDP by category of expenditure)."
                    )
                }
            ),
            lx.data.Extraction(
                extraction_class="Ley",
                extraction_text="Law 100",
                attributes={
                    "mecanismo_politico": "Ley",
                    "nombre_referenciado": "Law 100",
                    "evidencia_textual": (
                        "35. Following a period of almost complete stagnation through the 1970s "
                        "and 1980s, public expenditure in Colombia began to grow dramatically from "
                        "1990 onwards. Between 1990 and 1997, overall public expenditures rose from "
                        "1% of GDP to 8.9% and had almost doubled by 2001, reaching 20.1% of GDP. "
                        "This increase was driven primarily by spending in the social sectors, notably "
                        "in health, education, and pensions resulting from the dramatic social reforms "
                        "of the 1990's promulgated by the 1991 Constitution, Law 60 and Law 100 "
                        "(see Figure 2.1, which presents the 1990-2000 trends in social spending "
                        "relative to GDP by category of expenditure)."
                    )
                }
            ),
        ]
    ),
]