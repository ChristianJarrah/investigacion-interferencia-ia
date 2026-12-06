#!/usr/bin/env python3
"""PREFLIGHT de encoding (regla del investigador 2026-12-06).

Verifica el encoding de cada documento del corpus ANTES de pasarlo por
cualquier LLM y escribe el reporte a data/manifest/encoding_report.json.
Nadie lee un TXT sin pasar por aquí. La fuente JAMÁS se modifica.

Uso:
    python scripts/verificar_encoding.py [--corpus data/manifest/corpus_cpf.json]
"""
import argparse
import json
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from texto import detectar_encoding, leer_texto  # noqa: E402

BOGOTA = timezone(timedelta(hours=-5))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/manifest/corpus_cpf.json", type=Path)
    ap.add_argument("--raw-dir", default="data/raw", type=Path)
    ap.add_argument("--out", default="data/manifest/encoding_report.json", type=Path)
    args = ap.parse_args()

    corpus = json.loads(args.corpus.read_text(encoding="utf-8"))
    filas = []
    for d in corpus["documentos"]:
        ruta = args.raw_dir / d["ruta_relativa"]
        info = detectar_encoding(ruta)
        listo = info["encoding"] in ("utf-8", "cp1252", "latin-1") and not (
            info["encoding"] == "utf-8" and info["ufffd_incrustados"]
        )
        filas.append({
            "doc_id": d["doc_id"], "archivo": d["ruta_relativa"],
            **info,
            "veredicto": "LISTO" if listo else "REVISAR (pérdida declarada)",
        })
        marca = "✓" if listo else "⚠"
        print(f"{marca} {d['doc_id']:24} {info['encoding']:14} "
              f"U+FFFD:{info['ufffd_incrustados']:3}  {info['nota'][:60]}")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({
        "regla": "encoding verificado ANTES de cualquier pase LLM (investigador, 2026-12-06)",
        "generado": datetime.now(BOGOTA).isoformat(timespec="seconds"),
        "corpus": str(args.corpus),
        "documentos": filas,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"reporte: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
