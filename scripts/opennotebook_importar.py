#!/usr/bin/env python3
"""Experimento CPF — patas 1 (OpenNotebook): importar la muestra y preguntar.

Corre en el HOST donde viva la instancia de OpenNotebook (lfnovo), no en el
sandbox. Endpoints verificados contra docs/7-DEVELOPMENT/api-reference.md del
repo oficial (base :5055).

Uso:
    source .venv/bin/activate
    python scripts/opennotebook_importar.py --base http://localhost:5055

Si tu instancia tiene contrasena, expotala antes (ver autenticacion en el
api-reference; ajusta cabeceras si tu version la exige):
    export OPEN_NOTEBOOK_TOKEN=...
"""
import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "config" / "muestra_cpf.json"
PREGUNTA_MECANISMOS = (
    "Lista TODOS los mecanismos de accion del Estado colombiano nombrados en "
    "las fuentes de este notebook, en orden cronologico por fecha del "
    "documento. Cubre las TRES ramas del poder: "
    "(1) LEGISLATIVA: leyes con numero (p. ej. Law 100 de 1993), actos "
    "legislativos, proyectos de ley radicados; "
    "(2) EJECUTIVA: decretos (decretos-ley, decretos reglamentarios, decretos "
    "legislativos de estado de excepcion), resoluciones, circulares, "
    "documentos CONPES; "
    "(3) JUDICIAL: sentencias (C-XXX, T-XXX), autos. "
    "Para cada uno: (a) fecha y titulo del documento donde aparece, (b) la "
    "cita textual exacta, (c) si el Banco Mundial lo menciona como "
    "preocupacion, recomendacion o condicionalidad. Incluye TAMBIEN las "
    "reformas nombradas SIN numero (p. ej. 'reforma pensional', 'reforma del "
    "sistema de salud', 'reforma tributaria') y cualquier instrumento "
    "nombrado de forma incompleta o parcial."
)


def _post(base, path, payload, token=None, multipart=False, timeout=300):
    url = f"{base}{path}"
    data = json.dumps(payload).encode() if not multipart else payload
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def _get(base, path, token=None):
    req = urllib.request.Request(f"{base}{path}")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", default="http://localhost:5055")
    ap.add_argument("--notebook", default="Rastreo BM - Muestra CPF (2026-12-05)")
    args = ap.parse_args()
    token = __import__("os").environ.get("OPEN_NOTEBOOK_TOKEN")

    muestra = json.loads(CONFIG.read_text(encoding="utf-8"))

    # 1. Notebook del experimento
    nb = _post(args.base, "/api/notebooks", {"title": args.notebook, "description": muestra["metodo_muestreo"]}, token)
    nb_id = nb.get("id") or nb.get("notebook_id")
    print(f"notebook: {nb_id}")

    # 2. Importar los 5 documentos como fuentes de texto (fecha ISO en el titulo)
    repo_root = CONFIG.parents[1]
    fuentes = []
    for doc in muestra["documentos"]:
        texto = (repo_root / doc["ruta"]).read_text(encoding="utf-8", errors="ignore")
        titulo = f"[{doc['fecha_documento']}] {doc['titulo']} (repnb {doc['repnb']})"
        s = _post(args.base, "/api/sources", {
            "notebook_id": nb_id, "type": "text", "content": texto[:900_000],
            "title": titulo, "embed": True,
        }, token)
        sid = s.get("id")
        print(f"  fuente {sid}: {titulo[:70]}")
        fuentes.append(sid)

    # 3. Esperar a que procesen (embeddings)
    for sid in fuentes:
        for _ in range(60):
            st = _get(args.base, f"/api/sources/{sid}/status", token)
            if isinstance(st, dict) and str(st.get("state", st.get("status", ""))).lower() in ("ready", "completed", "done"):
                break
            time.sleep(5)
        print(f"  {sid} listo")

    # 4. La pregunta del experimento: que mecanismos de accion nombra la serie
    resp = _post(args.base, "/api/search/ask/simple", {"query": PREGUNTA_MECANISMOS}, token, timeout=600)
    salida = Path(__file__).resolve().parents[2] / "SALIDAS" / "opennotebook_muestra_cpf.md"
    cuerpo = resp if isinstance(resp, str) else json.dumps(resp, ensure_ascii=False, indent=2)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(f"# OpenNotebook - mecanismos de accion nombrados en la muestra CPF\n\n_query:_ {PREGUNTA_MECANISMOS}\n\n{cuerpo}\n", encoding="utf-8")
    print(f"respuesta guardada: {salida}")
    print(json.dumps(resp, ensure_ascii=False)[:1500] if not isinstance(resp, str) else resp[:1500])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
