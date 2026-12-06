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
# Modo DESCUBRIMIENTO (fase 0, SIN cebar con nuestra taxonomia): cosecha el
# vocabulario real del genero. Modo PERFILADO (fase 1, con perfil cerrado):
# pregunta anclada a las categorias amplias censadas.
PREGUNTA_DESCUBRIMIENTO = (
    "Review ALL sources in this notebook. List EVERY distinct instrument of "
    "political intervention or state action that the documents name - "
    "anything the Colombian state does, is expected to do, or that the Bank "
    "supports, recommends or discusses: laws, decrees, policies, plans, "
    "reforms, court decisions, agreements, strategies, bills, budgets - AND "
    "anything else you find, even if it does not fit a known category. For "
    "each: (a) the EXACT surface form(s) used by the documents, in the "
    "original language, VERBATIM, without translating, grouping or "
    "normalizing; (b) one verbatim citation with its document title and "
    "date; (c) in which documents it appears. We want the raw vocabulary of "
    "this genre, not a classification."
)

PREGUNTA_MECANISMOS = (
    "Lista TODOS los mecanismos de accion del Estado colombiano nombrados en "
    "las fuentes de este notebook, en orden cronologico por fecha del "
    "documento, usando estas categorias AMPLIAS (no distingas subtipos): "
    "ley numerada (Law N / Ley N) · ley nombrada SIN numero (p. ej. Housing "
    "Law, Ley de Victimas, ley general de salud) · decreto numerado · "
    "documento CONPES · proyecto de ley en tramite (bills) · decision "
    "judicial · resolucion o circular · reforma nombrada SIN numero (p. ej. "
    "tax/pension/health reform) · politica, plan o programa nombrado (p. ej. "
    "National Development Plan, Plan Pacifico, privatization, fiscal "
    "adjustment, catastro multiproposito) · preocupacion generica. Para cada "
    "uno: (a) fecha y titulo del documento donde aparece, (b) la cita textual "
    "exacta tal como esta escrita (sin traducir ni normalizar), (c) si el "
    "Banco Mundial lo menciona como preocupacion, recomendacion o "
    "condicionalidad. Los subtipos finos NO importan: una ley es una ley. "
    "EXCLUYE explicitamente: instrumentos del propio Banco Mundial (DPL, TA, "
    "prior actions) y tratados internacionales (TLC, OCDE) - el objeto son "
    "las acciones del Estado colombiano."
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
    ap.add_argument("--solo-doc", default=None, help="Importar SOLO este doc_id (modalidad por documento)")
    ap.add_argument("--modo", choices=["descubrimiento", "perfilado"], default="descubrimiento",
                    help="fase 0 (vocabulario del genero, sin cebas) o fase 1 (perfil cerrado)")
    args = ap.parse_args()
    if args.solo_doc:
        args.notebook = f"Rastreo BM - {args.solo_doc}"
    token = __import__("os").environ.get("OPEN_NOTEBOOK_TOKEN")

    muestra = json.loads(CONFIG.read_text(encoding="utf-8"))
    docs_muestra = [d for d in muestra["documentos"] if not args.solo_doc or d["doc_id"] == args.solo_doc]
    if args.solo_doc and not docs_muestra:
        raise SystemExit(f"ERROR: doc_id {args.solo_doc!r} no esta en la muestra")

    # 1. Notebook del experimento
    nb = _post(args.base, "/api/notebooks", {"title": args.notebook, "description": muestra["metodo_muestreo"]}, token)
    nb_id = nb.get("id") or nb.get("notebook_id")
    print(f"notebook: {nb_id}")

    # 2. Importar los 5 documentos como fuentes de texto (fecha ISO en el titulo)
    repo_root = CONFIG.parents[1]
    fuentes = []
    from texto import leer_texto
    for doc in docs_muestra:
        texto, _enc = leer_texto(repo_root / doc["ruta"])  # encoding verificado, no a ciegas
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
    pregunta = PREGUNTA_DESCUBRIMIENTO if args.modo == "descubrimiento" else PREGUNTA_MECANISMOS
    sufijo = f"_{args.solo_doc}" if args.solo_doc else ""
    archivo = f"descubrimiento{sufijo}.md" if args.modo == "descubrimiento" else f"opennotebook{sufijo}.md"
    print(f"modo: {args.modo}")
    resp = _post(args.base, "/api/search/ask/simple", {"query": pregunta}, token, timeout=600)
    salida = Path(__file__).resolve().parents[2] / "SALIDAS" / archivo
    cuerpo = resp if isinstance(resp, str) else json.dumps(resp, ensure_ascii=False, indent=2)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(f"# OpenNotebook - mecanismos de accion nombrados en la muestra CPF\n\n_query:_ {PREGUNTA_MECANISMOS}\n\n{cuerpo}\n", encoding="utf-8")
    print(f"respuesta guardada: {salida}")
    print(json.dumps(resp, ensure_ascii=False)[:1500] if not isinstance(resp, str) else resp[:1500])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
