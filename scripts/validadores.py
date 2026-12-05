#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validadores deterministas post-modelo (INFORME_REVISION.md §2.6 punto 4).

Todo lo que el modelo devuelve pasa por aquí ANTES de consolidarse:

  1. whitelist de enums — la causa técnica del 17,4 % de registros con
     ``mecanismo_politico='evidencia_textual'`` fue que el modelo mezcló campos
     y el código no validó (bug B4). Aquí cualquier valor fuera de enum se
     rechaza y se registra, nunca se «rescata» (bug B12).
  2. verificación verbatim de la cita contra la fuente entre offsets, con
     tolerancia a espacios (el corpus llega con OCR: \\f, saltos dobles,
     encabezados repetidos) — INFORME §1.5.
  3. dedup por (doc_id, offset) y por (doc_id, instrumento_id) — una misma
     mención duplicada por el overlap del chunking cae aquí.

Los enums viven en schema/esquema_entidades.json (fuente única de verdad);
este módulo los carga y ofrece constantes como fallback.

No depende de la API ni de langextract: 100 % determinista y testeable.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RUTA_ESQUEMA = RAIZ / "schema" / "esquema_entidades.json"


def _enums_del_esquema() -> dict[str, tuple[str, ...]]:
    """Lee las whitelists de schema/esquema_entidades.json."""
    with open(RUTA_ESQUEMA, "r", encoding="utf-8") as fh:
        esquema = json.load(fh)
    defs = esquema["$defs"]

    def enum(*camino):
        nodo = defs
        for paso in camino:
            nodo = nodo[paso]
        return tuple(nodo["enum"])

    return {
        "ramas": enum("RamaPoder"),
        "tipos_instrumento": enum("TipoInstrumento"),
        "etapas": enum("EtapaCicloVida"),
        "roles": enum("RolMencion"),
        "tipos_documento": enum("Documento", "properties", "tipo_documento"),
        "organismos": enum("Documento", "properties", "organismo"),
        "metodos_fusion": enum("VinculoPreEmergencia", "properties", "metodo"),
    }


_ENUMS = _enums_del_esquema()

# Constantes de conveniencia (whitelists de esquema_entidades.json)
ETAPAS: tuple[str, ...] = _ENUMS["etapas"]
ROLES: tuple[str, ...] = _ENUMS["roles"]
TIPOS_INSTRUMENTO: tuple[str, ...] = _ENUMS["tipos_instrumento"]
RAMAS: tuple[str, ...] = _ENUMS["ramas"]
TIPOS_DOCUMENTO: tuple[str, ...] = _ENUMS["tipos_documento"]

CITA_MAX_CARACTERES = 600  # Mencion.cita_verbatim.maxLength del esquema


# ─────────────────────────────────────────────────────────────────────────────
# 1. Verificación verbatim
# ─────────────────────────────────────────────────────────────────────────────

_WS = re.compile(r"\s+")


def _normalizar(texto: str) -> str:
    """Colapsa toda corrida de espacios (incluye \\f y \\r) a un espacio."""
    return _WS.sub(" ", texto).strip()


def verificar_cita_verbatim(
    texto_fuente: str,
    cita: str,
    offset_inicio: int,
    offset_fin: int,
) -> tuple[bool, str]:
    """Comprueba que ``cita`` aparece literalmente en la fuente, con offsets.

    Tolerancia a espacios (INFORME §1.5): la comparación es exacta carácter a
    carácter; si falla, se reintenta con espacios normalizados (\\f, \\n, \\r
    y corridas → un espacio). Los offsets del modelo rara vez son exactos con
    OCR sucio; con la fuente entre offsets estricta primero, tolerante
    después, cubrimos ambos regímenes.

    Devuelve ``(ok, detalle)``; ``detalle`` explica el fallo para el log.
    """
    if offset_inicio < 0 or offset_fin <= offset_inicio:
        return False, f"offsets inválidos ({offset_inicio}, {offset_fin})"

    # Regimen 1: la ventana exacta coincide carácter a carácter
    if offset_fin <= len(texto_fuente):
        ventana = texto_fuente[offset_inicio:offset_fin]
        if ventana == cita:
            return True, "exacto"
        if _normalizar(ventana) == _normalizar(cita):
            return True, "exacto con tolerancia de espacios"

    # Régimen 2: la cita está en la ventana con espacios normalizados
    if offset_fin <= len(texto_fuente):
        ventana_norm = _normalizar(texto_fuente[offset_inicio:offset_fin])
        if _normalizar(cita) in ventana_norm:
            return True, "contenido en la ventana (tolerancia de espacios)"

    # Régimen 3: la cita existe en la fuente pero FUERA de la ventana reportada
    # (offsets desplazados por el OCR): se acepta marcando el hallazgo.
    idx = texto_fuente.find(cita)
    if idx >= 0:
        return True, f"cita presente en la fuente en el offset {idx} (offsets del modelo desplazados)"

    # Última opción: búsqueda tolerante a espacios en toda la fuente
    patron = re.compile(re.escape(_normalizar(cita)))
    if patron.search(_normalizar(texto_fuente)):
        return True, "cita presente en la fuente (búsqueda tolerante a espacios)"

    return False, "cita NO encontrada en la fuente"


def _corregir_offsets(texto_fuente: str, cita: str) -> tuple[int, int] | None:
    """Offsets reales de ``cita`` en la fuente (exactos); None si no está."""
    idx = texto_fuente.find(cita)
    if idx < 0:
        return None
    return idx, idx + len(cita)


# ─────────────────────────────────────────────────────────────────────────────
# 2. Whitelist de enums
# ─────────────────────────────────────────────────────────────────────────────

def validar_enums(mencion: dict) -> list[str]:
    """Errores de whitelist para una mención (lista vacía = válida).

    Reemplaza el criterio «se toma tal cual lo devuelve el modelo» (bug B4).
    """
    errores = []
    etapa = mencion.get("etapa_mencionada")
    if etapa not in ETAPAS:
        errores.append(f"etapa_mencionada fuera de enum: {etapa!r}")
    rol = mencion.get("rol_mencion")
    if rol not in ROLES:
        errores.append(f"rol_mencion fuera de enum: {rol!r}")
    cita = mencion.get("cita_verbatim") or ""
    if not cita:
        errores.append("cita_verbatim vacía")
    elif len(cita) > CITA_MAX_CARACTERES:
        errores.append(f"cita_verbatim de {len(cita)} chars > {CITA_MAX_CARACTERES}")
    return errores


# ─────────────────────────────────────────────────────────────────────────────
# 3. Deduplicación
# ─────────────────────────────────────────────────────────────────────────────

def _id_destino(mencion: dict) -> str | None:
    """Identificador canónico o clúster de la mención (tras canonicalizar)."""
    return mencion.get("instrumento_id") or mencion.get("cluster_ref_id")


def _solapan(ini_a: int, fin_a: int, ini_b: int, fin_b: int) -> bool:
    """Dos rangos [ini, fin) se solapan."""
    return max(ini_a, ini_b) < min(fin_a, fin_b)


def deduplicar(menciones: list[dict]) -> tuple[list[dict], list[dict]]:
    """Dedup por (doc_id, offset) y (doc_id, instrumento_id).

    - Mismos offsets exactos → duplicado.
    - Mismo instrumento/clúster con offsets SOLAPADOS → duplicado: es la misma
      mención vista dos veces por el párrafo de overlap del chunking. El mismo
      instrumento en offsets NO solapados se conserva (una ley citada en dos
      secciones distintas de un PAD son dos menciones legítimas).

    Devuelve ``(conservadas, descartadas)`` preservando el orden de llegada.
    """
    conservadas: list[dict] = []
    descartadas: list[dict] = []

    for mencion in menciones:
        ini = mencion.get("offset_inicio")
        fin = mencion.get("offset_fin")
        destino = _id_destino(mencion)
        es_duplicada = False
        for previa in conservadas:
            if previa.get("offset_inicio") == ini and previa.get("offset_fin") == fin:
                es_duplicada = True
                break
            if (
                destino is not None
                and _id_destino(previa) == destino
                and _solapan(previa.get("offset_inicio", -1), previa.get("offset_fin", -1), ini, fin)
            ):
                es_duplicada = True
                break
        if es_duplicada:
            descartadas.append(mencion)
        else:
            conservadas.append(mencion)
    return conservadas, descartadas


# ─────────────────────────────────────────────────────────────────────────────
# 4. Validación completa de un documento
# ─────────────────────────────────────────────────────────────────────────────

def validar_menciones(
    texto_fuente: str,
    menciones: list[dict],
    doc_id: str,
) -> tuple[list[dict], dict]:
    """Pipeline completo: enums → verbatim → dedup. No «rescata» nada (B12).

    Marca ``verificada_offset=true`` solo cuando la cita se confirmó contra la
    fuente. Las menciones inválidas se descartan y quedan en el informe de
    validación (nada se pierde silenciosamente).

    Devuelve ``(menciones_validas, informe)``.
    """
    rechazadas_enum = []
    rechazadas_cita = []
    con_correccion_offsets = 0

    viables = []
    for mencion in menciones:
        mencion = dict(mencion)
        mencion["doc_id"] = doc_id
        errores = validar_enums(mencion)
        if errores:
            mencion["_errores"] = errores
            rechazadas_enum.append(mencion)
            continue
        ok, detalle = verificar_cita_verbatim(
            texto_fuente,
            mencion.get("cita_verbatim", ""),
            mencion.get("offset_inicio", -1),
            mencion.get("offset_fin", -1),
        )
        if not ok:
            mencion["_detalle_verificacion"] = detalle
            rechazadas_cita.append(mencion)
            continue
        mencion["verificada_offset"] = True
        if "desplazados" in detalle or "tolerante" in detalle:
            corregidos = _corregir_offsets(
                texto_fuente, mencion.get("cita_verbatim", "")
            )
            if corregidos:
                mencion["offset_inicio"], mencion["offset_fin"] = corregidos
                con_correccion_offsets += 1
        viables.append(mencion)

    conservadas, descartadas = deduplicar(viables)

    informe = {
        "recibidas": len(menciones),
        "validas": len(conservadas),
        "rechazadas_enum": len(rechazadas_enum),
        "rechazadas_cita": len(rechazadas_cita),
        "duplicadas": len(descartadas),
        "offsets_corregidos": con_correccion_offsets,
        "detalle_enum": [m.get("_errores") for m in rechazadas_enum],
        "detalle_cita": [m.get("_detalle_verificacion") for m in rechazadas_cita],
    }
    return conservadas, informe


def main(argv: list[str] | None = None) -> int:
    """CLI de diagnóstico: valida un JSON de menciones contra su txt fuente."""
    import argparse

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("json_doc", help="JSON de menciones de un documento")
    parser.add_argument("txt_fuente", help="txt del documento fuente")
    parser.add_argument("--doc-id", required=True)
    args = parser.parse_args(argv)

    with open(args.json_doc, "r", encoding="utf-8") as fh:
        menciones = json.load(fh)
    with open(args.txt_fuente, "r", encoding="utf-8", errors="replace") as fh:
        texto = fh.read()

    validas, informe = validar_menciones(texto, menciones, args.doc_id)
    print(json.dumps(informe, ensure_ascii=False, indent=2))
    print(f"menciones válidas: {len(validas)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
