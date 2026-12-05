#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PDF → texto con OCR LOCAL (tesseract). Sin servicios externos, sin API.

Decisión de diseño (INFORME_REVISION.md Pieza 2, contexto D3): el corpus puede
extenderse hacia atrás hasta donde llegue el archivo del BM (1949+). Los
documentos viejos (Loan Agreements de los años 1950-60, p. ej.) llegan como
PDF ESCANEADO: sin capa de texto. Para ellos:

  1. Rasterizar cada página (pdftoppm de poppler a 300 dpi; fallback:
     pypdfium2 si poppler no está).
  2. OCR por página con tesseract (eng, psm 3).
  3. Guardar el txt junto al PDF y escribir un sidecar ``.meta.json`` con
     ``origen='ocr'`` (el manifiesto lo lee para marcar estado_limpieza).

Si el PDF SÍ trae capa de texto (documentos digitales), se extrae con
pypdfium2 directamente y se marca ``origen='texto_embebido'`` — gastar OCR en
un PDF digital es un desperdicio y degrada el texto.

Uso (Fedora):
    source .venv/bin/activate
    python scripts/ocr.py data/raw/world_bank/1949-colombia-...-loan-agreement.pdf
    python scripts/ocr.py <pdf> --idioma eng --dpi 300

Requisitos del sistema (Fedora): tesseract, poppler-utils (dnf install).
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# Umbral: por debajo de esto consideramos que el PDF no tiene capa de texto
MIN_CARACTERES_TEXTO_EMBEBIDO = 1500


def paginas_pdf(ruta_pdf: Path) -> int:
    """Número de páginas del PDF (pdfinfo de poppler, fallback pypdfium2)."""
    if shutil.which("pdfinfo"):
        out = subprocess.run(
            ["pdfinfo", str(ruta_pdf)], capture_output=True, text=True, check=False
        )
        m = re.search(r"^Pages:\s+(\d+)", out.stdout, re.MULTILINE)
        if m:
            return int(m.group(1))
    try:
        import pypdfium2 as pdfium  # type: ignore

        doc = pdfium.PdfDocument(str(ruta_pdf))
        n = len(doc)
        doc.close()
        return n
    except Exception:
        return -1


def extraer_texto_embebido(ruta_pdf: Path) -> str:
    """Capa de texto del PDF vía pypdfium2 (rápido, sin subprocess)."""
    import pypdfium2 as pdfium  # type: ignore

    doc = pdfium.PdfDocument(str(ruta_pdf))
    try:
        partes = []
        for pagina in doc:
            textpage = pagina.get_textpage()
            partes.append(textpage.get_text_range())
            textpage.close()
            pagina.close()
        return "\f".join(partes)
    finally:
        doc.close()


def rasterizar_con_poppler(ruta_pdf: Path, dir_out: Path, dpi: int) -> list[Path]:
    """Rasteriza a PNG por página con pdftoppm; devuelve rutas en orden."""
    patron = dir_out / "pagina"
    subprocess.run(
        ["pdftoppm", "-r", str(dpi), "-png", str(ruta_pdf), str(patron)],
        check=True,
        capture_output=True,
    )
    return sorted(dir_out.glob("pagina-*.png"))


def rasterizar_con_pdfium(ruta_pdf: Path, dir_out: Path, dpi: int) -> list[Path]:
    """Fallback de rasterizado con pypdfium2 (requiere Pillow)."""
    import pypdfium2 as pdfium  # type: ignore

    escala = dpi / 72.0
    doc = pdfium.PdfDocument(str(ruta_pdf))
    rutas = []
    try:
        for i, pagina in enumerate(doc, start=1):
            bitmap = pagina.render(scale=escala)
            imagen = bitmap.to_pil()
            ruta = dir_out / f"pagina-{i:04d}.png"
            imagen.save(ruta)
            rutas.append(ruta)
        return rutas
    finally:
        doc.close()


def ocr_tesseract(
    rutas_imagenes: list[Path], idioma: str = "eng"
) -> tuple[str, dict]:
    """OCR con tesseract por página; devuelve texto y estadísticas."""
    tesseract = shutil.which("tesseract")
    if not tesseract:
        raise SystemExit(
            "ERROR: tesseract no está instalado. Fedora: sudo dnf install tesseract"
        )
    partes = []
    caracteres_vacios = 0
    for ruta in rutas_imagenes:
        out = subprocess.run(
            [tesseract, str(ruta), "stdout", "-l", idioma, "--psm", "3"],
            capture_output=True,
            text=True,
            check=False,
        )
        texto = out.stdout
        if not texto.strip():
            caracteres_vacios += 1
        partes.append(texto)
    texto = "\f".join(partes).strip()
    stats = {
        "paginas": len(rutas_imagenes),
        "paginas_sin_texto": caracteres_vacios,
        "caracteres": len(texto),
        "palabras": len(texto.split()),
    }
    return texto, stats


def pdf_a_texto(
    ruta_pdf: Path,
    idioma: str = "eng",
    dpi: int = 300,
    forzar_ocr: bool = False,
) -> tuple[Path, dict]:
    """Pipeline completo: PDF → txt + sidecar meta. Devuelve (ruta_txt, meta).

    - PDF digital → texto embebido extraído, origen='texto_embebido'.
    - PDF escaneado → rasterizado + OCR por página, origen='ocr'.
    El txt se escribe SOBRESCRIBIENDO (idempotente). El sidecar meta se
    funde con el que deje cosechar.py (no se pierden metadatos de la API).
    """
    ruta_pdf = Path(ruta_pdf)
    if not ruta_pdf.exists():
        raise SystemExit(f"ERROR: no existe {ruta_pdf}")

    n_paginas = paginas_pdf(ruta_pdf)
    texto_embebido = ""
    es_escaneado = True
    if not forzar_ocr:
        try:
            texto_embebido = extraer_texto_embebido(ruta_pdf)
            if len(texto_embebido.strip()) >= MIN_CARACTERES_TEXTO_EMBEBIDO:
                es_escaneado = False
        except Exception as exc:  # PDF corrupto o sin texto legible
            print(f"AVISO: extracción de texto embebido falló ({exc}); se usa OCR", file=sys.stderr)

    if es_escaneado:
        with tempfile.TemporaryDirectory(prefix="ocr_bm_") as tmp:
            dir_tmp = Path(tmp)
            try:
                imagenes = rasterizar_con_poppler(ruta_pdf, dir_tmp, dpi)
            except (subprocess.CalledProcessError, FileNotFoundError):
                print("AVISO: pdftoppm no disponible; rasterizando con pypdfium2", file=sys.stderr)
                imagenes = rasterizar_con_pdfium(ruta_pdf, dir_tmp, dpi)
            if not imagenes:
                raise SystemExit(f"ERROR: no se pudo rasterizar {ruta_pdf}")
            texto, stats = ocr_tesseract(imagenes, idioma=idioma)
        origen = "ocr"
    else:
        texto = texto_embebido
        stats = {
            "paginas": n_paginas,
            "paginas_sin_texto": 0,
            "caracteres": len(texto),
            "palabras": len(texto.split()),
        }
        origen = "texto_embebido"

    ruta_txt = ruta_pdf.with_suffix(".txt")
    with open(ruta_txt, "w", encoding="utf-8") as fh:
        fh.write(texto)
        if not texto.endswith("\n"):
            fh.write("\n")

    sidecar = ruta_pdf.with_suffix(".meta.json")
    meta: dict = {}
    if sidecar.exists():
        try:
            with open(sidecar, "r", encoding="utf-8") as fh:
                meta = json.load(fh)
        except (json.JSONDecodeError, OSError):
            meta = {}
    meta.update(
        {
            "origen": origen,
            "ocr": {
                "motor": "tesseract" if origen == "ocr" else None,
                "idioma": idioma,
                "dpi": dpi if origen == "ocr" else None,
                **stats,
            },
            "archivo_pdf": ruta_pdf.name,
        }
    )
    with open(sidecar, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    return ruta_txt, meta


def evaluar_calidad_ocr(texto: str, terminos_esperados: list[str]) -> dict:
    """Chequeo simple de calidad: ¿se leen los términos esperados?

    Para los Loan Agreements viejos: ['Loan Agreement', el número de préstamo].
    Sirve para reportar honestamente la calidad del OCR del corpus histórico.
    """
    encontrados = {t: (t.lower() in texto.lower()) for t in terminos_esperados}
    return {
        "terminos": encontrados,
        "legibles": sum(encontrados.values()),
        "total": len(terminos_esperados),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pdf", type=Path, help="PDF de origen (BM)")
    parser.add_argument("--idioma", default="eng", help="Idioma de tesseract (default eng)")
    parser.add_argument("--dpi", type=int, default=300, help="DPI de rasterizado (default 300)")
    parser.add_argument("--forzar-ocr", action="store_true", help="OCR aunque haya capa de texto")
    parser.add_argument(
        "--esperado", nargs="*", default=["Loan Agreement"],
        help="Términos esperados para el chequeo de calidad (p. ej. 'Loan Agreement' 'Loan 0018')",
    )
    args = parser.parse_args(argv)

    ruta_txt, meta = pdf_a_texto(
        args.pdf, idioma=args.idioma, dpi=args.dpi, forzar_ocr=args.forzar_ocr
    )
    with open(ruta_txt, "r", encoding="utf-8") as fh:
        texto = fh.read()

    calidad = evaluar_calidad_ocr(texto, args.esperado)
    print(f"PDF:      {args.pdf}")
    print(f"TXT:      {ruta_txt}")
    print(f"origen:   {meta['origen']}")
    print(f"stats:    {json.dumps(meta['ocr'], ensure_ascii=False)}")
    print(f"calidad:  {json.dumps(calidad, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
