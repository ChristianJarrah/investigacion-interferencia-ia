#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Construye el manifiesto del corpus (corpus.json) — F1, paso 0.

Recorre ``data/raw/<serie>/``, calcula el sha256 de cada archivo txt, extrae
del propio texto la fecha del reporte (la del cover interno, NO la fecha de
descarga), el número de operación y el número de reporte, y deriva un
``doc_id`` estable del tipo ``BM-CO-P180033-2022``.

Marcas obligatorias (decisiones D3/D4 de Christian):
  - duplicados: dos capturas del mismo reporte del BM (mismo ``num_reporte``,
    p. ej. las dos capturas del Report 176312-CO) reciben doc_ids distintos
    (sufijo -02) y se marcan ``excluido_condicionalidad=true`` — se conservan
    como evidencia, no se borran.
  - intruso: los Program-for-Results (p. ej. PROMISE, PAD4613) se marcan
    ``tipo_documento=pad_pforr`` y ``excluido_condicionalidad=true`` porque
    evalúan Program Action Results, no prior actions de condicionalidad.

El manifiesto es IDEMPOTENTE y determinista: no lleva marcas de tiempo; la
salida es una función pura del contenido de ``data/raw`` (mismos archivos →
mismo JSON). Los archivos descargados por scripts/cosechar.py pueden traer un
sidecar ``.meta.json`` con metadatos de la API del archivo del BM; ese sidecar
tiene prioridad sobre lo que se pueda leer del texto (los OCR viejos no
siempre conservan el cover).

Uso (Fedora):
    source .venv/bin/activate
    python scripts/manifiesto.py                       # data/raw → data/manifest/corpus.json
    python scripts/manifiesto.py --serie world_bank    # una sola serie
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

# Constantes de tipos de documento (esquema_entidades.json → Documento.tipo_documento)
TIPOS_DOCUMENTO = (
    "pad_dpf",
    "pad_dpl",
    "pad_pforr",
    "pad_ipf",
    "program_document",
    "dlp",
    "perf",
    "otro",
)

MESES = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11,
    "december": 12,
}

RE_FECHA = re.compile(
    r"\b(January|February|March|April|May|June|July|August|September|"
    r"October|November|December)\s+(\d{1,2}),\s*((?:19|20)\d{2})\b",
    re.IGNORECASE,
)
RE_REPORTE = re.compile(r"\bReport\s+No\.?\s*:?\s*([A-Z]{2,5}[0-9]{0,5}(?:-CO)?|[0-9]{4,7}-CO)\b")
RE_OPERACION = re.compile(r"\bP(\d{6})\b")
RE_ANIO_ARCHIVO = re.compile(r"^(\d{4})-")

CARACTERES_COVER = 6000  # el cover del PAD (reporte, título y fecha) vive al inicio
CARACTERES_OPERACION = 60000  # algunos PAD citan su P-number después del cover


def sha256_archivo(ruta: Path) -> str:
    """sha256 hexadecimal del contenido del archivo."""
    h = hashlib.sha256()
    with open(ruta, "rb") as fh:
        for bloque in iter(lambda: fh.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def _leer_cabecera(ruta: Path, caracteres: int = CARACTERES_COVER) -> str:
    """Primeros ``caracteres`` del txt (el cover, para fecha/reporte/tipo)."""
    from texto import leer_texto
    texto, _enc = leer_texto(ruta)  # encoding verificado, no a ciegas
    return texto[:caracteres]


def _buscar_operacion(ruta: Path) -> str | None:
    """Primer número de operación P###### del documento.

    Se busca en una ventana más ancha que el cover: algunos PAD citan su
    P-number después de la portada (el de Second Fiscal Sustainability
    aparece a los ~16k chars). Regla determinista: primera aparición.
    """
    from texto import leer_texto
    texto, _enc = leer_texto(ruta)  # encoding verificado, no a ciegas
    texto = texto[:CARACTERES_OPERACION]
    m = RE_OPERACION.search(texto)
    return "P" + m.group(1) if m else None


def extraer_metadatos_texto(texto: str) -> dict:
    """Fecha, número de reporte, operación y tipo de documento leídos del cover.

    La fecha es la del propio documento (cover del PAD), no la de descarga —
    sin ella el rastreo retroactivo es imposible (INFORME_REVISION.md §4.4).
    """
    fecha = None
    m = RE_FECHA.search(texto)
    if m:
        mes, dia, anio = MESES[m.group(1).lower()], int(m.group(2)), int(m.group(3))
        fecha = f"{anio:04d}-{mes:02d}-{dia:02d}"

    reporte = None
    m = RE_REPORTE.search(texto)
    if m:
        reporte = m.group(1)

    operacion = None
    m = RE_OPERACION.search(texto)
    if m:
        operacion = "P" + m.group(1)

    tipo = clasificar_tipo_documento(texto)
    return {"fecha_documento": fecha, "num_reporte": reporte,
            "num_operacion": operacion, "tipo_documento": tipo}


def clasificar_tipo_documento(texto: str) -> str:
    """Clasifica el documento a partir de su cover.

    Orden de reglas: Program-for-Results > DPF > DPL > program document.
    Un PforR mezclado con los DPF distorsiona cualquier agregado de
    condicionalidad (INFORME_REVISION.md §1.1) — por eso se detecta primero.
    """
    t = texto.upper()
    if "PROGRAM-FOR-RESULTS" in t or "PFORR" in t:
        return "pad_pforr"
    if "DEVELOPMENT POLICY FINANCING" in t or "DEVELOPMENT POLICY OPERATION" in t:
        return "pad_dpf"
    if "DEVELOPMENT POLICY LOAN" in t:
        return "pad_dpl"
    if "PROGRAM DOCUMENT" in t:
        return "program_document"
    return "otro"


def slug_a_anio(nombre: str) -> int | None:
    """Año prefijo del nombre de archivo cosechado (``1949-colombia-...``)."""
    m = RE_ANIO_ARCHIVO.match(nombre)
    return int(m.group(1)) if m else None


def doc_id_para(num_operacion: str | None, anio: int | None, sufijo: int = 0) -> str:
    """doc_id ``BM-CO-P<op>-<año>`` con sufijo opcional ``-NN`` para duplicados."""
    if not num_operacion or anio is None:
        raise ValueError(
            f"no se puede derivar doc_id sin operación y año: op={num_operacion!r} año={anio!r}"
        )
    base = f"BM-CO-{num_operacion}-{anio:04d}"
    return base if sufijo <= 1 else f"{base}-{sufijo:02d}"


def cargar_sidecar(ruta_txt: Path) -> dict:
    """Metadatos guardados por cosechar.py junto al archivo descargado."""
    sidecar = ruta_txt.with_suffix(".meta.json")
    if sidecar.exists():
        try:
            with open(sidecar, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def construir_manifiesto(raw_dir: Path, serie: str = "world_bank") -> dict:
    """Manifiesto completo de una serie de documentos.

    Devuelve un dict conforme a Documento (schema/esquema_entidades.json) por
    archivo, con las marcas de duplicado e intruso PforR, más un resumen.
    Determinista: sin marcas de tiempo, orden de archivos estable.
    """
    documentos = []
    dir_serie = raw_dir / serie
    archivos = sorted(p for p in dir_serie.glob("*.txt") if p.is_file())
    if not archivos:
        raise SystemExit(f"ERROR: no hay txt en {dir_serie}")

    vistos_por_reporte: dict[str, list[dict]] = {}

    for ruta in archivos:
        texto = _leer_cabecera(ruta)
        meta = extraer_metadatos_texto(texto)
        sidecar = cargar_sidecar(ruta)
        # El sidecar de la cosecha manda sobre el texto (los OCR viejos pierden
        # el cover); el texto manda para los 16 PAD originales (sin sidecar).
        fecha = sidecar.get("fecha_documento") or meta["fecha_documento"]
        operacion = sidecar.get("num_operacion") or meta["num_operacion"]
        if operacion is None:
            operacion = _buscar_operacion(ruta)  # ventana ancha (P-number fuera del cover)
        reporte = sidecar.get("num_reporte") or meta["num_reporte"]
        tipo = sidecar.get("tipo_documento") or meta["tipo_documento"]
        # Series sin número de operación (estrategias de país, diagnósticos):
        # la clave estable es el número de reporte (R17107…), no un P-number.
        if operacion is None and reporte:
            operacion = f"R{reporte}"

        anio: int | None = None
        if fecha:
            anio = int(fecha[:4])
        if anio is None:
            anio = slug_a_anio(ruta.name)
        if anio is None:
            print(
                f"AVISO: {ruta.name} sin fecha ni año en el nombre; se omite del manifiesto",
                file=sys.stderr,
            )
            continue

        entrada = {
            "doc_id": None,  # se fija tras detectar duplicados
            "titulo": sidecar.get("titulo") or ruta.stem,
            "fecha_documento": fecha,
            "tipo_documento": tipo if tipo in TIPOS_DOCUMENTO else "otro",
            "num_operacion": operacion,
            "num_reporte": reporte,
            "organismo": "BM",
            "pais": "CO",
            "ruta_relativa": str(ruta.relative_to(raw_dir)),
            "hash_sha256": sha256_archivo(ruta),
            "estado_limpieza": "raw_ocr",
            "es_duplicado": False,
            "duplicado_de": None,
            "excluido_condicionalidad": False,
            "motivo_exclusion": None,
        }
        if sidecar.get("origen") == "ocr":
            entrada["estado_limpieza"] = "raw_ocr"
        if sidecar.get("url_origen"):
            entrada["url_origen"] = sidecar["url_origen"]
        documentos.append(entrada)
        if reporte:
            vistos_por_reporte.setdefault(reporte, []).append(entrada)

    # Duplicados: mismo número de reporte en archivos con hashes distintos
    # (las dos capturas del Report 176312-CO). Se marcan, no se borran (D4).
    for reporte, entradas in vistos_por_reporte.items():
        hashes = {e["hash_sha256"] for e in entradas}
        if len(entradas) > 1 and len(hashes) > 1:
            entradas.sort(key=lambda e: e["ruta_relativa"])
            primera = entradas[0]
            for n, entrada in enumerate(entradas):
                entrada["es_duplicado"] = True
                entrada["duplicado_de"] = primera["ruta_relativa"] if n else None
                entrada["excluido_condicionalidad"] = True
                if n == 0:
                    entrada["motivo_exclusion"] = (
                        f"duplicado del Report {reporte}: copia de referencia "
                        f"(otras {len(entradas) - 1} captura(s))"
                    )
                else:
                    entrada["motivo_exclusion"] = (
                        f"duplicado del Report {reporte}: misma operación, hash distinto"
                    )

    # doc_ids: los duplicados llevan sufijo -02, -03… (patrón del esquema)
    sufijos: dict[str, int] = {}
    for entrada in documentos:
        try:
            anio = int((entrada["fecha_documento"] or "")[:4])
        except ValueError:
            anio = slug_a_anio(Path(entrada["ruta_relativa"]).name)
        clave = f"{entrada['num_operacion']}-{anio}"
        if entrada["num_operacion"] is None or anio is None:
            raise SystemExit(
                f"ERROR: {entrada['ruta_relativa']} sin operación/año para derivar doc_id"
            )
        sufijos[clave] = sufijos.get(clave, 0) + 1
        entrada["doc_id"] = doc_id_para(
            entrada["num_operacion"], anio, sufijo=sufijos[clave]
        )
        # PforR: intruso para agregados de condicionalidad (D4)
        if entrada["tipo_documento"] == "pad_pforr" and not entrada["excluido_condicionalidad"]:
            entrada["excluido_condicionalidad"] = True
            entrada["motivo_exclusion"] = (
                "Program-for-Results: evalúa Program Action Results, no prior actions"
            )

    documentos.sort(key=lambda e: (e["doc_id"], e["ruta_relativa"]))
    manifiesto = {
        "version": 2,
        "serie": serie,
        "pais": "CO",
        "organismo": "BM",
        "notas": [
            "fecha_documento = fecha del reporte interno, no la de descarga",
            "excluido_condicionalidad=true se conserva como evidencia pero NO "
            "entra en agregados de condicionalidad (duplicados y PforR, decisión D4)",
        ],
        "resumen": {
            "total_archivos": len(documentos),
            "dpf_dpl": sum(
                1 for e in documentos
                if e["tipo_documento"] in ("pad_dpf", "pad_dpl")
                and not e["excluido_condicionalidad"]
            ),
            "duplicados": sum(1 for e in documentos if e["es_duplicado"]),
            "pforr": sum(1 for e in documentos if e["tipo_documento"] == "pad_pforr"),
            "excluidos_condicionalidad": sum(
                1 for e in documentos if e["excluido_condicionalidad"]
            ),
        },
        "documentos": documentos,
    }
    return manifiesto


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--raw-dir", default="data/raw", type=Path)
    parser.add_argument("--serie", default="world_bank")
    parser.add_argument("--out", default="data/manifest/corpus.json", type=Path)
    args = parser.parse_args(argv)

    manifiesto = construir_manifiesto(args.raw_dir, args.serie)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(manifiesto, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    r = manifiesto["resumen"]
    print(f"Manifiesto: {args.out}")
    print(
        f"  archivos={r['total_archivos']}  dpf_dpl={r['dpf_dpl']}  "
        f"duplicados={r['duplicados']}  pforr={r['pforr']}  "
        f"excluidos_condicionalidad={r['excluidos_condicionalidad']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
