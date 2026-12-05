#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Consolidador: JSON por documento → CSV maestro SOBRESCRIBIENDO.

El ÚNICO escritor del CSV (INFORME_REVISION.md §1.4: el patrón JSON→CSV
sobrescribiendo de extraccion_simplificada.py era el correcto). Idempotente:
re-ejecutar no duplica registros (bug B1 — el mortal — era exactamente esto
con mode='a').

Salida:
  - data/processed/menciones_maestro.csv — utf-8-sig (Excel/Fedora friendly),
    una fila por mención, con los metadatos del documento (fecha, tipo,
    operación) unidos desde el manifiesto: la pregunta central del proyecto
    («desde cuándo nombra el BM X») se responde desde la propia fila.
  - data/processed/instrumentos.csv — una fila por instrumento/clúster con su
    primera y última mención en el corpus (la tabla de primera vez).

Uso (Fedora):
    source .venv/bin/activate
    python scripts/consolidador.py
    python scripts/consolidador.py --extracciones data/processed/extracciones \
        --corpus data/manifest/corpus.json --out data/processed/menciones_maestro.csv
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

COLUMNAS = [
    "mencion_id",
    "doc_id",
    "fecha_documento",
    "tipo_documento",
    "num_operacion",
    "num_reporte",
    "instrumento_id",
    "cluster_ref_id",
    "tipo_instrumento",
    "rama",
    "forma_cita_original",
    "etapa_mencionada",
    "rol_mencion",
    "cita_verbatim",
    "offset_inicio",
    "offset_fin",
    "confianza_extraccion",
    "verificada_offset",
    "es_preocupacion",
    "excluido_condicionalidad",
    "num_chunks",
]

COLUMNAS_INSTRUMENTOS = [
    "instrumento_id",
    "tipo_instrumento",
    "rama",
    "primera_fecha_documento",
    "primera_doc_id",
    "primera_cita",
    "ultima_fecha_documento",
    "n_menciones",
    "es_preocupacion",
]


def cargar_extracciones(dir_extracciones: Path) -> list[dict]:
    """Lee todos los JSON de menciones (uno por documento)."""
    filas = []
    for ruta in sorted(dir_extracciones.glob("*.json")):
        with open(ruta, "r", encoding="utf-8") as fh:
            doc = json.load(fh)
        for mencion in doc.get("menciones", []):
            fila = {c: None for c in COLUMNAS}
            fila.update(
                {
                    "mencion_id": mencion.get("mencion_id"),
                    "doc_id": doc.get("doc_id"),
                    "fecha_documento": doc.get("fecha_documento"),
                    "tipo_documento": doc.get("tipo_documento"),
                    "num_operacion": doc.get("num_operacion"),
                    "num_reporte": doc.get("num_reporte"),
                    "instrumento_id": mencion.get("instrumento_id"),
                    "cluster_ref_id": mencion.get("cluster_ref_id"),
                    "tipo_instrumento": mencion.get("tipo_instrumento"),
                    "rama": mencion.get("rama"),
                    "forma_cita_original": mencion.get("forma_cita_original"),
                    "etapa_mencionada": mencion.get("etapa_mencionada"),
                    "rol_mencion": mencion.get("rol_mencion"),
                    "cita_verbatim": mencion.get("cita_verbatim"),
                    "offset_inicio": mencion.get("offset_inicio"),
                    "offset_fin": mencion.get("offset_fin"),
                    "confianza_extraccion": mencion.get("confianza_extraccion"),
                    "verificada_offset": mencion.get("verificada_offset"),
                    "es_preocupacion": mencion.get("es_preocupacion"),
                    "excluido_condicionalidad": doc.get("excluido_condicionalidad", False),
                    "num_chunks": doc.get("num_chunks"),
                }
            )
            filas.append(fila)
    return filas


def unir_manifiesto(filas: list[dict], corpus: dict) -> list[dict]:
    """Completa num_operacion/num_reporte desde el manifiesto si faltan."""
    por_doc = {d["doc_id"]: d for d in corpus.get("documentos", [])}
    for fila in filas:
        doc = por_doc.get(fila["doc_id"])
        if doc is None:
            continue
        if fila.get("num_operacion") is None:
            fila["num_operacion"] = doc.get("num_operacion")
        if fila.get("num_reporte") is None:
            fila["num_reporte"] = doc.get("num_reporte")
    return filas


def consolidar(
    dir_extracciones: Path,
    corpus_path: Path,
    out_csv: Path,
    out_instrumentos: Path | None = None,
) -> dict:
    """Escribe el CSV maestro SOBRESCRIBIENDO (nunca append). Devuelve stats."""
    filas = cargar_extracciones(dir_extracciones)
    if not filas:
        print(f"AVISO: no hay extracciones en {dir_extracciones} — CSV vacío.")
        filas = []

    corpus: dict = {}
    if corpus_path.exists():
        with open(corpus_path, "r", encoding="utf-8") as fh:
            corpus = json.load(fh)
        filas = unir_manifiesto(filas, corpus)

    # Orden estable → CSV determinista (idempotente de verdad)
    filas.sort(key=lambda f: (str(f["doc_id"]), f["offset_inicio"] or 0, str(f["mencion_id"])))

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNAS, extrasaction="ignore")
        writer.writeheader()
        for fila in filas:
            writer.writerow({c: fila.get(c) for c in COLUMNAS})

    stats = {
        "menciones": len(filas),
        "documentos": len({f["doc_id"] for f in filas}),
        "verificadas_offset": sum(1 for f in filas if f.get("verificada_offset")),
        "pre_emergentes": sum(1 for f in filas if f.get("es_preocupacion")),
    }

    # Tabla de instrumentos: primera y última vez que el BM nombra cada uno
    if out_instrumentos is not None:
        instrumentos: dict[str, dict] = {}
        for fila in filas:
            destino = fila.get("instrumento_id") or fila.get("cluster_ref_id")
            if not destino:
                continue
            reg = instrumentos.setdefault(
                destino,
                {
                    "instrumento_id": destino,
                    "tipo_instrumento": fila.get("tipo_instrumento"),
                    "rama": fila.get("rama"),
                    "primera_fecha_documento": fila.get("fecha_documento"),
                    "primera_doc_id": fila.get("doc_id"),
                    "primera_cita": fila.get("forma_cita_original"),
                    "ultima_fecha_documento": fila.get("fecha_documento"),
                    "n_menciones": 0,
                    "es_preocupacion": bool(fila.get("es_preocupacion")),
                },
            )
            fecha = fila.get("fecha_documento") or ""
            if fecha and fecha < (reg["primera_fecha_documento"] or "9999"):
                reg["primera_fecha_documento"] = fecha
                reg["primera_doc_id"] = fila.get("doc_id")
                reg["primera_cita"] = fila.get("forma_cita_original")
            if fecha and fecha > (reg["ultima_fecha_documento"] or ""):
                reg["ultima_fecha_documento"] = fecha
            reg["n_menciones"] += 1

        tabla = sorted(
            instrumentos.values(),
            key=lambda r: (str(r["primera_fecha_documento"]), r["instrumento_id"]),
        )
        out_instrumentos.parent.mkdir(parents=True, exist_ok=True)
        with open(out_instrumentos, "w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.DictWriter(
                fh, fieldnames=COLUMNAS_INSTRUMENTOS, extrasaction="ignore"
            )
            writer.writeheader()
            for reg in tabla:
                writer.writerow({c: reg.get(c) for c in COLUMNAS_INSTRUMENTOS})
        stats["instrumentos"] = len(tabla)

    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--extracciones", default="data/processed/extracciones", type=Path)
    parser.add_argument("--corpus", default="data/manifest/corpus.json", type=Path)
    parser.add_argument("--out", default="data/processed/menciones_maestro.csv", type=Path)
    parser.add_argument(
        "--out-instrumentos", default="data/processed/instrumentos.csv", type=Path
    )
    args = parser.parse_args(argv)

    stats = consolidar(
        args.extracciones, args.corpus, args.out, out_instrumentos=args.out_instrumentos
    )
    print(f"CSV maestro: {args.out}")
    print(
        f"  menciones={stats['menciones']}  documentos={stats['documentos']}  "
        f"verificadas_offset={stats['verificadas_offset']}  "
        f"pre_emergentes={stats['pre_emergentes']}  "
        f"instrumentos={stats.get('instrumentos', 0)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
