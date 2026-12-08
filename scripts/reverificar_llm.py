#!/usr/bin/env python3
"""Experimento CPF — cotejador evaluador (pata 3, decision 1A del investigador).

Evalua INDEPENDIENTEMENTE las citas de cada herramienta contra la fuente:
- langextract (pasada B): data/processed/extracciones/<doc>.json
- OpenNotebook (pasada A): ../SALIDAS/opennotebook_muestra_cpf.md
  (la respuesta RAG se convierte en items con UNA llamada estructurada)

Decision 1A: SIN emparejador. Por cada cita: veredicto unico SI/NO/NO_SABE
(sin mas texto) contra su contexto real. Modalidad POR DOCUMENTO (spec del
investigador 2026-12-06): --solo-doc <doc_id> evalua solo ese documento y
escribe cotejo_<doc_id>.json.
Las correspondencias EVIDENTES se ANOTAN sin fusionar (mismo documento +
offsets cercanos, o mismo id canonico) — eso da la tasa de acuerdo entre
herramientas. Salida: data/processed/cotejo.json (veredictos + tasas por
herramienta + correspondencias anotadas).

Uso (HOST, con key — nunca se pide por chat):
    DEEPSEEK_API_KEY=*** python scripts/reverificar_llm.py \
        --opennotebook ../SALIDAS/opennotebook_muestra_cpf.md
"""
import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

API = "https://api.deepseek.com/chat/completions"
MODELO = "deepseek-flash"   # V4.1-Flash (thinking desactivado por defecto)

PROMPT_AUDITORIA = """Eres un auditor de extraccion. Se te da UNA cita extraida
de un documento del Banco Mundial junto con su contexto textual real. Evalua
DOS ejes, cada uno con veredicto EXACTAMENTE de tres opciones, SIN mas texto:

EJE 1 - clasificacion del hallazgo: "SI" si la cita aparece literalmente en el
documento (tolerando espacios) Y el tipo asignado es correcto (las diez
categorias + el meta-valor no_clasificable como abstencion legitima);
"NO" si la cita es infiel, el tipo es incorrecto, o es un instrumento del
propio Banco (DPL, TA, prior action) o tratado internacional (fuera de
ambito); "NO_SABE" si no se puede inferir.

EJE 2 - posicion de la institucion (rol del Banco): "SI" si el rol asignado
es el correcto segun el contexto; "NO" si es incorrecto (incluido cuando el
texto no deja determinar posicion y se asigno una de todos modos en vez de
no_clasificable); "NO_SABE" si no se puede inferir.

Responde SOLO JSON: {"veredicto_tipo": "SI"|"NO"|"NO_SABE",
"veredicto_rol": "SI"|"NO"|"NO_SABE"}

CONTEXTO DEL DOCUMENTO (doc {doc_id}, fecha {fecha}):
---
{contexto}
---
CITA EVALUADA: tipo={tipo} nombre={nombre} rol={rol}
CITA: {cita}
"""

PROMPT_ITEMS = """Convierte la siguiente respuesta de OpenNotebook en una lista
JSON de menciones extraidas. Cada item: {"documento": titulo o fecha del
documento fuente si la respuesta lo indica (o null), "mecanismo": el tipo de
mecanismo nombrado, "cita": la cita textual EXACTA como aparece en la respuesta
(sin acortar, sin corregir), "rol": preocupacion/recomendacion/condicionalidad
si la respuesta lo indica (o null), "etapa": null}. Si un mecanismo aparece sin
cita textual, usa "cita": null. Responde SOLO JSON: {"items": [...]}

RESPUESTA DE OPENNOTEBOOK:
---
{respuesta}
"""


def llamar(texto: str) -> dict:
    body = json.dumps({
        "model": MODELO,
        "messages": [{"role": "user", "content": texto}],
        "response_format": {"type": "json_object"},
        "temperature": 0.0,
    }).encode()
    req = urllib.request.Request(API, data=body, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", f"Bearer {os.environ['DEEPSEEK_API_KEY']}")
    with urllib.request.urlopen(req, timeout=180) as resp:
        out = json.loads(resp.read().decode())
    return json.loads(out["choices"][0]["message"]["content"])


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s)


def contexto_alrededor(texto: str, cita: str, ancho: int = 700) -> str | None:
    norm = _norm(texto)
    cita_n = _norm(cita).strip()
    for probe in (cita_n[:120], cita_n[:80], cita_n[:40]):
        i = norm.find(probe)
        if i >= 0:
            return norm[max(0, i - ancho // 2): i + ancho // 2 + len(probe)]
    return None


def localizar(textos: dict, cita: str) -> tuple[str | None, int | None]:
    """En qué documento y offset cae la cita (determinista)."""
    if not cita:
        return None, None
    for doc_id, texto in textos.items():
        n = _norm(texto)
        for probe in (_norm(cita)[:120], _norm(cita)[:80], _norm(cita)[:40]):
            i = n.find(probe)
            if i >= 0:
                return doc_id, i
    return None, None


def evaluar(textos: dict, doc_id, fecha, tipo, nombre, etapa, rol, cita):
    doc_id_efectivo = doc_id
    ctx = None
    if doc_id_efectivo and doc_id_efectivo in textos:
        ctx = contexto_alrededor(textos[doc_id_efectivo], cita)
    if ctx is None and cita:
        doc_id_efectivo, offset = localizar(textos, cita)
        if doc_id_efectivo:
            ctx = contexto_alrededor(textos[doc_id_efectivo], cita)
    v = llamar(PROMPT_AUDITORIA.format(
        doc_id=doc_id_efectivo or "(no localizado)", fecha=fecha or "(s/d)",
        contexto=ctx or "(contexto no recuperado)",
        tipo=tipo or "", nombre=str(nombre or "")[:120],
        rol=rol or "", cita=str(cita or "")[:600]))
    v.update({"doc_id_localizado": doc_id_efectivo, "contexto_recuperado": ctx is not None})
    return v


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/manifest/corpus_cpf.json", type=Path)
    ap.add_argument("--extracciones", default="data/processed/extracciones", type=Path)
    ap.add_argument("--opennotebook", default=None, type=Path)
    ap.add_argument("--raw-dir", default="data/raw", type=Path)
    ap.add_argument("--out", default=None, type=Path)
    ap.add_argument("--solo-doc", default=None, help="Evaluar un solo doc_id (modalidad por documento)")
    args = ap.parse_args()
    if args.solo_doc:
        args.out = args.out or Path(f"data/processed/cotejo_{args.solo_doc}.json")
        args.opennotebook = args.opennotebook or Path(f"../SALIDAS/opennotebook_{args.solo_doc}.md")
    else:
        args.out = args.out or Path("data/processed/cotejo.json")
        args.opennotebook = args.opennotebook or Path("../SALIDAS/opennotebook_muestra_cpf.md")
    if not os.environ.get("DEEPSEEK_API_KEY"):
        raise SystemExit("ERROR: falta DEEPSEEK_API_KEY (exportala en tu host; nunca se pide por chat)")

    corpus = json.loads(args.corpus.read_text(encoding="utf-8"))
    if args.solo_doc:
        corpus["documentos"] = [d for d in corpus["documentos"] if d["doc_id"] == args.solo_doc]
        if not corpus["documentos"]:
            raise SystemExit(f"ERROR: doc_id {args.solo_doc!r} no esta en el corpus")
    from texto import leer_texto
    textos = {}
    for d in corpus["documentos"]:
        ruta = args.raw_dir / d["ruta_relativa"]
        textos[d["doc_id"]], _enc = leer_texto(ruta)  # encoding verificado

    # canonizador (usado por ambas pasadas y por las correspondencias)
    try:
        from canonicalizador import canonizar
    except Exception:
        canonizar = None

    veredictos, ubicaciones = [], {}

    # ---- Pasada B: langextract ----
    menciones_lex = []
    for doc in corpus["documentos"]:
        ruta_ext = args.extracciones / f"{doc['doc_id']}.json"
        if not ruta_ext.exists():
            print(f"sin extraccion langextract: {doc['doc_id']}")
            continue
        ext = json.loads(ruta_ext.read_text(encoding="utf-8"))
        for m in ext.get("menciones", []):
            menciones_lex.append((doc, m))
            v = evaluar(textos, doc["doc_id"], doc.get("fecha_documento"),
                        m.get("tipo_instrumento") or "mecanismo",
                        m.get("forma_cita_original"), m.get("etapa_mencionada"),
                        m.get("rol_mencion"), m.get("cita_verbatim"))
            v.update({"herramienta": "langextract", "mencion_id": m.get("mencion_id"),
                      "instrumento_id": m.get("instrumento_id"), "cluster_ref_id": m.get("cluster_ref_id")})
            veredictos.append(v)
            print(f"  [langextract] {m.get('mencion_id')}: tipo={v.get('veredicto_tipo')} rol={v.get('veredicto_rol')}")
            _, off = localizar({doc["doc_id"]: textos[doc["doc_id"]]}, m.get("cita_verbatim") or "")
            ubicaciones[m.get("mencion_id")] = (doc["doc_id"], off)

    # ---- Pasada A: OpenNotebook ----
    items_on = []
    if args.opennotebook.exists():
        respuesta = args.opennotebook.read_text(encoding="utf-8", errors="ignore")
        # quita el encabezado del archivo (query + separadores) para no confundir
        cuerpo = re.sub(r"^# .*\n\n_query:_ .*\n\n", "", respuesta, count=1, flags=re.S)
        try:
            items_on = llamar(PROMPT_ITEMS.format(respuesta=cuerpo[:100_000])).get("items", [])
        except Exception as e:
            print(f"no se pudieron parsear los items de OpenNotebook: {e}")
    else:
        print(f"sin respuesta de OpenNotebook ({args.opennotebook}) — se evalua solo langextract")

    for i, it in enumerate(items_on, start=1):
        mid = f"ON-{i:04d}"
        doc_id_loc, offset = localizar(textos, it.get("cita") or "")
        ubicaciones[mid] = (doc_id_loc, offset)
        v = evaluar(textos, doc_id_loc, None, it.get("mecanismo"), it.get("cita"),
                    it.get("etapa"), it.get("rol"), it.get("cita"))
        v.update({"herramienta": "opennotebook", "mencion_id": mid,
                  "forma_cita_original": (it.get("cita") or "")[:60],
                  "cita_verbatim": it.get("cita"), "etapa_mencionada": it.get("etapa"),
                  "rol_mencion": it.get("rol"), "mecanismo_declarado": it.get("mecanismo")})
        if canonizar:
            try:
                c = canonizar(it.get("cita") or "")
                v["instrumento_id"] = getattr(c, "instrumento_id", None)
                v["cluster_ref_id"] = getattr(c, "cluster_ref_id", None)
            except Exception:
                v["instrumento_id"] = None
                v["cluster_ref_id"] = None
        else:
            v["instrumento_id"] = None
            v["cluster_ref_id"] = None
        veredictos.append(v)
        print(f"  [opennotebook] {mid}: tipo={v.get('veredicto_tipo')} rol={v.get('veredicto_rol')}")

    # ---- Correspondencias ANOTADAS (deterministas, sin fusionar) ----
    correspondencias = []
    def _id_de(cita):
        if not canonizar:
            return None
        try:
            c = canonizar(cita or "")
            return getattr(c, "instrumento_id", None)
        except Exception:
            return None

    for (doc, m) in menciones_lex:
        for i, it in enumerate(items_on, start=1):
            mid = f"ON-{i:04d}"
            doc_on, off_on = ubicaciones.get(mid, (None, None))
            doc_lex, off_lex = ubicaciones.get(m.get("mencion_id"), (None, None))
            tipo = None
            if doc_on and doc_on == doc_lex and off_on is not None and off_lex is not None and abs(off_on - off_lex) <= 400:
                tipo = "offset-proximo"
            elif canonizar and _id_de(m.get("forma_cita_original")) and _id_de(m.get("forma_cita_original")) == _id_de(it.get("cita")):
                tipo = "id-canonico"
            if tipo:
                correspondencias.append({"langextract": m.get("mencion_id"), "opennotebook": mid, "tipo": tipo})

    # ---- Tasas por herramienta (decision 1A: sin emparejador) ----
    tasas = []
    for herramienta in ("langextract", "opennotebook"):
        vs = [v for v in veredictos if v.get("herramienta") == herramienta]
        if not vs:
            continue
        n = len(vs)
        si = sum(1 for v in vs if str(v.get("veredicto") or "").upper().startswith("SI"))
        no = sum(1 for v in vs if str(v.get("veredicto") or "").upper() == "NO")
        t_si = sum(1 for v in vs if str(v.get("veredicto_tipo") or "").upper().startswith("SI"))
        t_no = sum(1 for v in vs if str(v.get("veredicto_tipo") or "").upper() == "NO")
        r_si = sum(1 for v in vs if str(v.get("veredicto_rol") or "").upper().startswith("SI"))
        r_no = sum(1 for v in vs if str(v.get("veredicto_rol") or "").upper() == "NO")
        tasas.append({
            "herramienta": herramienta, "evaluadas": n,
            "tipo_si": t_si, "tipo_no": t_no, "tipo_no_sabe": n - t_si - t_no,
            "pct_tipo_si": f"{100 * t_si // n}%" if n else "n/d",
            "rol_si": r_si, "rol_no": r_no, "rol_no_sabe": n - r_si - r_no,
            "pct_rol_si": f"{100 * r_si // n}%" if n else "n/d",
            "nota": "cascada por eje (clasificacion + posicion), veredictos SI/NO/NO_SABE sin comentarios",
        })

    n_lex = sum(1 for v in veredictos if v.get("herramienta") == "langextract")
    n_on = len(items_on)
    acuerdo = {
        "correspondencias_anotadas": len(correspondencias),
        "citas_langextract": n_lex,
        "items_opennotebook": n_on,
        "cobertura_opennotebook_sobre_langextract": f"{100*len(correspondencias)//n_lex}%" if n_lex else "n/d",
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({
        "decision": "1A — evaluacion independiente sin emparejador",
        "modelo": MODELO,
        "veredictos": veredictos,
        "correspondencias": correspondencias,
        "tasas": tasas,
        "acuerdo": acuerdo,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nCOTEO (decision 1A):")
    for t in tasas:
        print(f"  {t['herramienta']}: evaluadas={t['evaluadas']} tipo SI/NO/NS={t['tipo_si']}/{t['tipo_no']}/{t['tipo_no_sabe']} ({t['pct_tipo_si']}) | rol SI/NO/NS={t['rol_si']}/{t['rol_no']}/{t['rol_no_sabe']} ({t['pct_rol_si']})")
    print(f"  correspondencias anotadas (sin fusionar): {len(correspondencias)}")
    print(f"  -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
