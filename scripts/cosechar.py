#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cosecha genérica del archivo público del Banco Mundial (WDS API v3).

Soporta 1949-2026 (decisión D3 de Christian: «tan atrás como el archivo del BM
permita» — los Loan Agreements escaneados de Colombia empiezan el 1949-08-19)
y está pensada para crecer: país, tipo de documento y rango de años son
parámetros, no constantes.

Qué hace:
  1. Sonda la API: https://search.worldbank.org/api/v3/wds?format=json
     &docty_exact=...&count_exact=<país>&rows=N&os=...&srt=docdt&order=asc
     (paginación por os/rows; total en la respuesta).
  2. Por cada ejemplar: descarga el PDF y el TXT de
     documents.worldbank.org/curated/en/<guid>/{pdf,text}/... (alias:
     documents1.worldbank.org — mismo backend) a
     data/raw/<serie>/<año>-<slug>.{pdf,txt}.
  3. Reanuda: los archivos ya existentes se saltan (no se re-descargan).
  4. Pausa de cortesía configurable entre descargas (--pausa, default 1.5 s).
  5. Escribe un sidecar <año>-<slug>.meta.json por documento con los
     metadatos de la API (fecha del documento, tipo, operación, reporte,
     título, URLs) — el manifiesto lo lee; los OCR viejos no siempre
     conservan el cover.
  6. Al terminar, reconstruye data/manifest/corpus.json.

Los PDFs escaneados sin txt disponible quedan igual descargados: el txt lo
produce scripts/ocr.py (ruta completa cosecha→OCR). Los ejemplares cuyo txt
ya existe NO se re-OCRean automáticamente: OCR es caro y se ejecuta a demanda.

Uso (Fedora):
    source .venv/bin/activate
    # smoke: los 2 Loan Agreements más viejos de Colombia (1949)
    python scripts/cosechar.py --pais Colombia --docty "Loan Agreement" --limit 2
    # todos los Loan Agreements de Colombia, 1949-2026
    python scripts/cosechar.py --pais Colombia --docty "Loan Agreement" --desde 1949 --hasta 2026
    # los PAD de DPF (lo que el corpus actual tiene como txt)
    python scripts/cosechar.py --pais Colombia --docty "Program Document" --desde 2019
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_BASE = "https://search.worldbank.org/api/v3/wds"
FILAS_POR_PAGINA = 100
TIMEOUT_S = 120
REINTENTOS = 3
REINTENTO_ESPERA_S = 5.0


def _slug(texto: str, max_largo: int = 90) -> str:
    """Título → slug ascii corto, seguro para nombre de archivo."""
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    texto = re.sub(r"[^A-Za-z0-9]+", "-", texto).strip("-").lower()
    return texto[:max_largo].strip("-")


def _get_json(url: str) -> dict:
    """GET con reintentos y backoff. Devuelve dict o lanza RuntimeError."""
    ultimo_error = None
    for intento in range(1, REINTENTOS + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "rastreo-interferencia-bm/2.0"})
            with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError, OSError) as exc:
            ultimo_error = exc
            if intento < REINTENTOS:
                espera = REINTENTO_ESPERA_S * intento
                print(f"  reintento {intento}/{REINTENTOS} tras error: {exc} (espera {espera}s)", file=sys.stderr)
                time.sleep(espera)
    raise RuntimeError(f"GET fallido tras {REINTENTOS} intentos: {url} — {ultimo_error}")


def _descargar(url: str, destino: Path) -> tuple[bool, str]:
    """Descarga un binario/texto a destino. Devuelve (descargado, detalle)."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "rastreo-interferencia-bm/2.0"})
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
            datos = resp.read()
    except urllib.error.HTTPError as exc:
        return False, f"HTTP {exc.code}"
    except (urllib.error.URLError, OSError) as exc:
        return False, f"red: {exc}"
    destino.parent.mkdir(parents=True, exist_ok=True)
    with open(destino, "wb") as fh:
        fh.write(datos)
    return True, f"{len(datos)} bytes"


def sonda_api(
    pais: str,
    docty: str,
    desde: int | None = None,
    hasta: int | None = None,
    limit: int | None = None,
) -> tuple[list[dict], int]:
    """Lista de ejemplares (ya ordenada por fecha ASC) y total del archivo.

    Cada ejemplar lleva: id, guid, fecha, tipo, título, operación, reporte,
    pdfurl, txturl, url. Paginada hasta --limit (o el total).
    """
    parametros = {
        "format": "json",
        "docty_exact": docty,
        "count_exact": pais,
        "rows": FILAS_POR_PAGINA,
        "srt": "docdt",
        "order": "asc",
    }
    base = f"{API_BASE}?{urllib.parse.urlencode(parametros)}"

    total: int | None = None
    ejemplares: list[dict] = []
    os_ = 0
    while True:
        url = f"{base}&os={os_}"
        data = _get_json(url)
        if total is None:
            total = int(data.get("total") or 0)
            print(f"Archivo del BM: {total} ejemplares «{docty}» de {pais}")
        documentos = data.get("documents", {})
        lote = 0
        for clave, doc in documentos.items():
            if clave == "facets":
                continue
            fecha_cruda = (doc.get("docdt") or "")[:10]
            anio = int(fecha_cruda[:4]) if fecha_cruda[:4].isdigit() else None
            if desde is not None and (anio is None or anio < desde):
                continue
            if hasta is not None and (anio is None or anio > hasta):
                continue
            docna = doc.get("docna")
            titulo = docna["0"]["docna"] if isinstance(docna, dict) else (
                docna or doc.get("display_title") or f"wds-{doc.get('id')}"
            )
            ejemplares.append(
                {
                    "id": doc.get("id"),
                    "guid": doc.get("guid"),
                    "fecha_documento": fecha_cruda or None,
                    "tipo_api": doc.get("docty"),
                    "titulo": titulo,
                    "num_operacion": doc.get("projectid"),
                    "num_reporte": doc.get("docno"),
                    "pdfurl": doc.get("pdfurl"),
                    "txturl": doc.get("txturl"),
                    "url_origen": doc.get("url"),
                    "pais": pais,
                }
            )
            lote += 1
            if limit is not None and len(ejemplares) >= limit:
                return ejemplares, total
        if lote == 0 or os_ + FILAS_POR_PAGINA >= (total or 0):
            break
        os_ += FILAS_POR_PAGINA
        time.sleep(1.0)  # pausa de cortesía también entre páginas de la API
    return ejemplares, total or 0


def cosechar(
    ejemplares: list[dict],
    serie: str,
    raw_dir: Path,
    pausa_s: float = 1.5,
) -> dict:
    """Descarga PDF+TXT+meta de cada ejemplar. Reanuda (salta existentes).

    Devuelve un resumen con descargas nuevas, saltadas y fallos.
    """
    resumen = {"descargados": 0, "saltados": 0, "fallidos": [], "sin_txt": 0}
    for ej in ejemplares:
        anio = (ej.get("fecha_documento") or "")[:4] or "sfa"
        slug = _slug(ej["titulo"] or f"wds-{ej['id']}")
        stem = f"{anio}-{slug}"
        dir_serie = raw_dir / serie
        dir_serie.mkdir(parents=True, exist_ok=True)
        ruta_pdf = dir_serie / f"{stem}.pdf"
        ruta_txt = dir_serie / f"{stem}.txt"
        ruta_meta = dir_serie / f"{stem}.meta.json"

        if ruta_pdf.exists() and ruta_txt.exists():
            resumen["saltados"] += 1
        else:
            if not ruta_pdf.exists():
                if not ej.get("pdfurl"):
                    resumen["fallidos"].append({"titulo": ej["titulo"], "error": "sin pdfurl"})
                    continue
                ok, detalle = _descargar(ej["pdfurl"], ruta_pdf)
                if not ok:
                    resumen["fallidos"].append({"titulo": ej["titulo"], "error": detalle})
                    continue
                resumen["descargados"] += 1
                time.sleep(pausa_s)
            # TXT: en los escaneados viejos suele no existir → OCR después
            if not ruta_txt.exists():
                if ej.get("txturl"):
                    ok, detalle = _descargar(ej["txturl"], ruta_txt)
                    time.sleep(pausa_s)
                    if not ok:
                        resumen["sin_txt"] += 1
                        print(f"  sin txt ({detalle}); PDF queda para OCR: {ruta_pdf.name}")
                else:
                    resumen["sin_txt"] += 1
                    print(f"  sin txt en la API; PDF queda para OCR: {ruta_pdf.name}")

        # El sidecar se refresca SIEMPRE (metadatos de la API, barato): la
        # reanudación no re-descarga archivos, pero sí deja el manifiesto
        # con metadatos completos.
        meta = {
            "id_wds": ej["id"],
            "guid": ej["guid"],
            "titulo": ej["titulo"],
            "fecha_documento": ej.get("fecha_documento"),
            "tipo_documento": clasificar_tipo_api(ej.get("tipo_api")),
            "tipo_documento_api": ej.get("tipo_api"),
            "num_operacion": ej.get("num_operacion"),
            "num_reporte": ej.get("num_reporte"),
            "url_origen": ej.get("url_origen"),
            "pdf_url": ej.get("pdfurl"),
            "txt_url": ej.get("txturl"),
        }
        with open(ruta_meta, "w", encoding="utf-8") as fh:
            json.dump(meta, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    return resumen


def clasificar_tipo_api(tipo_api: str | None) -> str:
    """docty de la API → tipo_documento del manifiesto (esquema)."""
    if not tipo_api:
        return "otro"
    t = tipo_api.lower()
    if "program-for-results" in t:
        return "pad_pforr"
    if "loan agreement" in t or "grant agreement" in t:
        return "otro"  # acuerdo de préstamo: no es PAD
    if "program document" in t:
        return "program_document"
    if "appraisal" in t:
        return "pad_ipf"
    return "otro"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pais", default="Colombia", help="País (count_exact), default Colombia")
    parser.add_argument(
        "--docty", default="Loan Agreement",
        help="Tipo de documento del archivo (docty_exact), default 'Loan Agreement'",
    )
    parser.add_argument("--desde", type=int, default=None, help="Año inicial (default: el más viejo)")
    parser.add_argument("--hasta", type=int, default=None, help="Año final (default: el más nuevo)")
    parser.add_argument("--limit", type=int, default=None, help="Máximo de ejemplares (smoke: 2)")
    parser.add_argument("--serie", default="world_bank", help="Subdirectorio en data/raw")
    parser.add_argument("--raw-dir", default="data/raw", type=Path)
    parser.add_argument("--pausa", type=float, default=1.5, help="Pausa de cortesía entre descargas (s)")
    parser.add_argument(
        "--sin-manifiesto", action="store_true",
        help="No reconstruir data/manifest/corpus.json al terminar",
    )
    args = parser.parse_args(argv)

    ejemplares, total = sonda_api(
        args.pais, args.docty, desde=args.desde, hasta=args.hasta, limit=args.limit
    )
    if not ejemplares:
        print("Nada que cosechar con esos filtros.")
        return 1
    print(f"Cosechando {len(ejemplares)} ejemplares (de {total} en el archivo)…")

    resumen = cosechar(ejemplares, args.serie, args.raw_dir, pausa_s=args.pausa)
    print(
        f"  descargados={resumen['descargados']}  saltados(existentes)={resumen['saltados']}  "
        f"sin_txt(para OCR)={resumen['sin_txt']}  fallidos={len(resumen['fallidos'])}"
    )
    for fallo in resumen["fallidos"]:
        print(f"    ✗ {fallo['titulo'][:70]}: {fallo['error']}")

    if not args.sin_manifiesto:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import manifiesto

        m = manifiesto.construir_manifiesto(args.raw_dir, args.serie)
        # Cada serie tiene su manifiesto: cosechar CPF no puede pisar el
        # corpus de world_bank (bug detectado en el experimento de muestra).
        salida = Path(
            "data/manifest/corpus.json"
            if args.serie == "world_bank"
            else f"data/manifest/corpus_{args.serie}.json"
        )
        salida.parent.mkdir(parents=True, exist_ok=True)
        with open(salida, "w", encoding="utf-8") as fh:
            json.dump(m, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        r = m["resumen"]
        print(
            f"Manifiesto actualizado ({salida}): archivos={r['total_archivos']} "
            f"dpf_dpl={r['dpf_dpl']} duplicados={r['duplicados']} pforr={r['pforr']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
