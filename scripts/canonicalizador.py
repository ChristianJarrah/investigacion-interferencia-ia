#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Canonicalizador determinista — tabla de regex de taxonomia_instrumentos.md §4.

Resuelve cada forma de cita a un ``id_canonico`` estable:

  Law 2294 of 2023            → CO-LEY-2294-2023
  Decree No. 895 of 2022      → CO-DEC-895-2022
  Decree 895-2022 (formato raro) → CO-DEC-895-2022
  CONPES document No. 4075    → CO-CONPES-4075
  Supreme Court (C-461 2008)  → CO-SENT-C-461-2008   (¡por el identificador,
                                                        no por el nombre del
                                                        órgano!)
  the 1991 Constitution       → CO-CONST-1991
  the pension reform          → CO-REF-pensiones     (clúster pre-emergente)

Reglas anti-embudo (INFORME_REVISION.md §4.5):
  - PND ↔ Ley del PND: si el span cita una ley y a la vez «National Development
    Plan», la LEY manda y el PND queda como alias del mismo instrumento
    (el corpus usa ambas formas para la Ley 2294 de 2023).
  - Sentencias: el corpus llama «Supreme Court» a la Corte Constitucional; se
    resuelve por el identificador C-/T-/SU-, nunca por el nombre del órgano.
  - Exclusiones deliberadas (taxonomia_instrumentos.md §4): «a law», «a new
    decree», «a CONPES study», «reform agenda», «structural reforms» genéricas
    → None (se extraen como preocupación, no como instrumento).

Umbrales de fusión (regla_fusion del esquema): ≥0,90 automático; 0,60-0,89 cola
de revisión humana; <0,60 sin fusión. Excepción: referencia_textual_explicita
se acepta a cualquier confianza porque la fuente se auto-atestigua.

No depende de la API ni de langextract: 100 % determinista y testeable.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# ─────────────────────────────────────────────────────────────────────────────
# Tabla maestra de normalización (taxonomia_instrumentos.md §4)
# Orden de aplicación = prioridad: sentencia > acto legislativo > ley >
# decreto > CONPES > proyecto > reforma nombrada > constitución.
# Las reglas se aplican sobre el span citado, no sobre el párrafo completo.
# ─────────────────────────────────────────────────────────────────────────────

RE_SENTENCIA = re.compile(
    r"\b(C|T|SU)-(\d{1,3}[A-Z]?)\s*(?:of|de|,|/|)?\s*((?:19|20)\d{2})\b",
    re.IGNORECASE,
)
RE_ACTO_LEGISLATIVO = re.compile(
    r"\b(?:legislative act|acto legislativo)\s*(?:no\.?\s*)?(\d{1,2})\s*(?:of|de)\s*((?:19|20)\d{2})\b",
    re.IGNORECASE,
)
RE_LEY = re.compile(
    r"\b(?:law|ley)\s*(?:no\.?\s*)?(\d{1,4})\s*(?:of|de|/|-)\s*((?:19|20)\d{2})\b",
    re.IGNORECASE,
)
RE_DECRETO_ESPECIFICO = re.compile(
    r"\b(?:decree-law|decree\s+legislative|decreto-ley|decreto\s+legislativo)"
    r"\s*(?:no\.?\s*)?(\d{1,4})\s*(?:of|de|/|-)\s*((?:19|20)\d{2})\b",
    re.IGNORECASE,
)
RE_DECRETO = re.compile(
    r"\b(?:decree(?:-law| legislative)?|decreto(?:-ley| legislativo)?)"
    r"\s*(?:no\.?\s*)?(\d{1,4})\s*(?:of|de|/|-)\s*((?:19|20)\d{2})\b",
    re.IGNORECASE,
)
RE_DECRETO_RARO = re.compile(
    r"\bdecree\s*(\d{1,4})-((?:19|20)\d{2})\b", re.IGNORECASE
)
RE_CONPES = re.compile(
    r"\bCONPES\s*(?:document(?:\s*No\.?)?\s*)?(\d{3,4})\b", re.IGNORECASE
)
# Alias del CONPES en el corpus EN: sus resoluciones citadas como
# "Resolutions 51, 52 and 53 of the Council on Economic( and) Social Policy"
# (hallazgo del investigador revisando el Excel del CAS 2002, 2026-12-08).
RE_CONPES_RESOLUCION = re.compile(
    r"\bResolutions?\s+(\d{1,4})(?:\s*(?:,|and)\s*\d{1,4})*\s+of\s+the\s+Council\s+on\s+Economic\s*(?:and\s*)?Social\s*Polic(?:y|ies)",
    re.IGNORECASE,
)
RE_PROYECTO = re.compile(
    r"\b(?:bill|proyecto de ley)\s*(?:no\.?\s*)?(\d{1,3})(?:\s*(?:of|de|/|-)\s*((?:19|20)\d{2}))?\b",
    re.IGNORECASE,
)
RE_REFORMA_NOMBRADA = re.compile(
    r"\b(?:the\s+)?(pension|health|tax|labor|labour|judicial|political|education)"
    r"\s+reform(?:s|\s+bill)?\b",
    re.IGNORECASE,
)
RE_CONSTITUCION = re.compile(r"\b(?:1991\s+)?constitution\b", re.IGNORECASE)

# Traducción de temas de reforma → slug del clúster CO-REF-{slug}
TEMAS_REFORMA = {
    "pension": "pensiones",
    "health": "salud",
    "tax": "tributaria",
    "labor": "laboral",
    "labour": "laboral",
    "judicial": "judicial",
    "political": "politica",
    "education": "educacion",
}

# Corte por prefijo de sentencia: el identificador manda, no el nombre del
# órgano que da el texto del BM (que a veces se equivoca de corte).
CORTE_POR_PREFIJO = {
    "C": "corte_constitucional",
    "T": "corte_constitucional",
    "SU": "corte_constitucional",
}

# Alias estructurales (anti-embudo PND ↔ Ley del PND)
RE_PND = re.compile(r"national development plan", re.IGNORECASE)

# Exclusiones deliberadas: genéricas sin política identificable
EXCLUSIONES_GENERICAS = re.compile(
    r"^(?:a|the)?\s*(?:law|decree|conpes study|reform agenda|structural reforms?)\s*$",
    re.IGNORECASE,
)


@dataclass
class Canon:
    """Resultado de canonizar un span citado."""

    instrumento_id: str | None = None
    cluster_ref_id: str | None = None
    rama: str | None = None
    tipo: str | None = None
    numero: int | None = None
    anio: int | None = None
    es_cluster_pre_emergente: bool = False
    corte: str | None = None
    alias: list[str] = field(default_factory=list)
    motivo: str | None = None


def canonizar(span: str) -> Canon | None:
    """Resuelve un span citado a id canónico / clúster / None.

    Prioridad fija (taxonomia_instrumentos.md §4): sentencia > acto
    legislativo > ley > decreto > CONPES > proyecto > reforma nombrada >
    constitución. Evita que «Law 1523 of 2012» se trague «Decree 1523» o
    viceversa porque las reglas se aplican en orden sobre el span citado.
    """
    span = span.strip()
    if not span:
        return None

    # Exclusiones deliberadas (genéricas): no son instrumento
    if EXCLUSIONES_GENERICAS.match(span):
        return None

    # 1. Sentencia — por identificador C-/T-/SU-, IGNORA el nombre del órgano
    m = RE_SENTENCIA.search(span)
    if m:
        prefijo = m.group(1).upper()
        return Canon(
            instrumento_id=f"CO-SENT-{prefijo}-{int(m.group(2))}-{int(m.group(3))}",
            rama="judicial",
            tipo="sentencia",
            numero=int(m.group(2)),
            anio=int(m.group(3)),
            corte=CORTE_POR_PREFIJO.get(prefijo),
            motivo="resuelto por identificador de sentencia, no por nombre del órgano",
        )

    # 2. Acto legislativo
    m = RE_ACTO_LEGISLATIVO.search(span)
    if m:
        return Canon(
            instrumento_id=f"CO-AL-{int(m.group(1))}-{int(m.group(2))}",
            rama="legislativa",
            tipo="acto_legislativo",
            numero=int(m.group(1)),
            anio=int(m.group(2)),
        )

    # 3. Decreto-ley / decreto legislativo — ANTES que la ley: el span
    #    «Decree-Law 111 of 1996» contiene «Law 111 of 1996» y la regla
    #    genérica de ley se lo tragaría. Lo específico manda sobre lo general.
    m = RE_DECRETO_ESPECIFICO.search(span)
    if m:
        numero, anio = int(m.group(1)), int(m.group(2))
        prefijo = m.group(0).lower()
        if "legislative" in prefijo or "legislativo" in prefijo:
            return Canon(
                instrumento_id=f"CO-DEC-LEG-{numero}-{anio}",
                rama="ejecutiva", tipo="decreto_legislativo", numero=numero, anio=anio,
            )
        return Canon(
            instrumento_id=f"CO-DEC-LEY-{numero}-{anio}",
            rama="ejecutiva", tipo="decreto_ley", numero=numero, anio=anio,
        )

    # 4. Ley — y regla anti-embudo PND↔Ley del PND en el MISMO span
    m = RE_LEY.search(span)
    if m:
        canon = Canon(
            instrumento_id=f"CO-LEY-{int(m.group(1))}-{int(m.group(2))}",
            rama="legislativa",
            tipo="ley",
            numero=int(m.group(1)),
            anio=int(m.group(2)),
        )
        if RE_PND.search(span):
            canon.alias.append("Plan Nacional de Desarrollo")
            canon.tipo = "plan_nacional_desarrollo"
        return canon

    # 5. Decreto reglamentario (general) + formato raro «Decree NNNN-AAAA»
    m = RE_DECRETO.search(span)
    if m:
        numero, anio = int(m.group(1)), int(m.group(2))
        if re.search(r"emergency\s+decree", span, re.IGNORECASE):
            return Canon(
                instrumento_id=f"CO-DEC-LEG-{numero}-{anio}",
                rama="ejecutiva", tipo="decreto_legislativo", numero=numero, anio=anio,
            )
        return Canon(
            instrumento_id=f"CO-DEC-{numero}-{anio}",
            rama="ejecutiva", tipo="decreto_reglamentario", numero=numero, anio=anio,
        )
    m = RE_DECRETO_RARO.search(span)
    if m:  # «Decree 895-2022», formato raro verificado en el corpus v1
        return Canon(
            instrumento_id=f"CO-DEC-{int(m.group(1))}-{int(m.group(2))}",
            rama="ejecutiva",
            tipo="decreto_reglamentario",
            numero=int(m.group(1)),
            anio=int(m.group(2)),
            motivo="formato raro «Decree NNNN-AAAA» normalizado",
        )

    # 6. CONPES — condicionalidad blanda, política acordada (no norma)
    m_res = RE_CONPES_RESOLUCION.search(span)
    if m_res:
        return Canon(
            instrumento_id=f"CO-CONPES-RES-{int(m_res.group(1))}",
            rama="ejecutiva",
            tipo="conpes",
            motivo="resolucion del CONPES ('Council on Economic and Social Policy' = CONPES; regla del investigador 2026-12-08)",
        )
    m = RE_CONPES.search(span)
    if m:
        return Canon(
            instrumento_id=f"CO-CONPES-{int(m.group(1))}",
            rama="ejecutiva", tipo="conpes", numero=int(m.group(1)), anio=None,
        )

    # 7. Proyecto de ley con número de radicación
    m = RE_PROYECTO.search(span)
    if m and m.group(2):
        return Canon(
            instrumento_id=f"CO-PROY-{int(m.group(1))}-{int(m.group(2))}",
            rama="legislativa",
            tipo="proyecto_ley",
            numero=int(m.group(1)),
            anio=int(m.group(2)),
        )

    # 8. Reforma nombrada SIN número → clúster pre-emergente CO-REF-{tema}
    #    (decisión D1: las menciones sin número son el corazón del proyecto)
    m = RE_REFORMA_NOMBRADA.search(span)
    if m:
        tema = TEMAS_REFORMA[m.group(1).lower()]
        return Canon(
            instrumento_id=None,
            cluster_ref_id=f"CO-REF-{tema}",
            rama="legislativa",
            tipo="ley",
            es_cluster_pre_emergente=True,
            motivo=f"clúster pre-emergente por tema ({tema})",
        )

    # 9. Constitución de 1991
    m = RE_CONSTITUCION.search(span)
    if m:
        return Canon(
            instrumento_id="CO-CONST-1991",
            rama="legislativa",
            tipo="reforma_constitucional",
            anio=1991,
            motivo="Constitución Política de 1991",
        )

    # PND sin ley en el mismo span → clúster pre-emergente del PND
    if RE_PND.search(span):
        return Canon(
            instrumento_id=None,
            cluster_ref_id="CO-REF-plan-nacional-desarrollo",
            rama="legislativa",
            tipo="plan_nacional_desarrollo",
            es_cluster_pre_emergente=True,
            motivo="PND citado sin número de ley → clúster (alias de la ley al canonizarse)",
        )

    return None


# ─────────────────────────────────────────────────────────────────────────────
# Umbrales de fusión (regla_fusion de esquema_entidades.json)
# ─────────────────────────────────────────────────────────────────────────────

UMBRAL_AUTO = 0.90
UMBRAL_COLA_HUMANA = 0.60
METODOS_FUSION = (
    "tema_compartido",
    "co_ocurrencia_descriptores",
    "referencia_textual_explicita",
    "revision_humana",
)


def clasificar_fusion(confianza: float, metodo: str) -> str:
    """Veredicto de fusión para un vínculo pre-emergente.

    Devuelve 'auto', 'cola_humana' o 'no_fusion'. La excepción documentada:
    referencia_textual_explicita se acepta a CUALQUIER confianza porque la
    fuente se auto-atestigua («building on the failed 2018 attempt»).
    """
    if metodo not in METODOS_FUSION:
        raise ValueError(f"método de fusión desconocido: {metodo!r}")
    if metodo == "referencia_textual_explicita":
        return "auto"
    if confianza >= UMBRAL_AUTO:
        return "auto"
    if confianza >= UMBRAL_COLA_HUMANA:
        return "cola_humana"
    return "no_fusion"


def main(argv: list[str] | None = None) -> int:
    """CLI de diagnóstico: canoniza cada argumento y imprime el resultado."""
    import argparse

    parser = argparse.ArgumentParser(description="Canoniza formas de cita")
    parser.add_argument("spans", nargs="+", help="Forma de cita, p. ej. 'Law 2294 of 2023'")
    parser.add_argument("--confianza", type=float, help="Confianza de un vínculo para clasificar fusión")
    parser.add_argument("--metodo", choices=METODOS_FUSION, help="Método del vínculo")
    args = parser.parse_args(argv)

    for span in args.spans:
        canon = canonizar(span)
        if canon is None:
            print(f"{span!r}  →  (exclusión deliberada / sin instrumento)")
            continue
        destino = canon.instrumento_id or canon.cluster_ref_id
        print(f"{span!r}  →  {destino}  rama={canon.rama} tipo={canon.tipo}"
              + (f"  [{canon.motivo}]" if canon.motivo else ""))
    if args.confianza is not None and args.metodo:
        print(
            f"fusión(conf={args.confianza}, metodo={args.metodo}) → "
            f"{clasificar_fusion(args.confianza, args.metodo)}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
