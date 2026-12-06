#!/usr/bin/env python3
"""Experimento CPF — pata 3: re-verificacion LLM estructurada de las evidencias.

Corre en el HOST con la key del usuario (deepseek-flash). Por cada mencion
extraida por extractor_v2.py, envia la cita + su contexto textual al modelo y
pide un veredicto estructurado: la cita es fiel, la etapa y el rol son
correctos. Salida: data/processed/reverificacion_llm.json.

Uso:
    DEEPSEEK_API_KEY=... python scripts/reverificar_llm.py \
        --corpus data/manifest/corpus_cpf.json
"""
import argparse
import json
import os
import re
import urllib.request
from pathlib import Path

API = "https://api.deepseek.com/chat/completions"
MODELO = "deepseek-flash"   # V4.1-Flash (thinking desactivado por defecto)

PROMPT = """Eres un auditor de extraccion. Se te da UNA mencion extraida de un
documento del Banco Mundial junto con su contexto textual real. Verifica:
1. cita_fiel: la cita aparece literalmente (tolerando espacios) en el contexto.
2. clasificacion_correcta: la etapa y el rol asignados son coherentes con el
   contexto (etapas: P preocupacion / N nombrada sin numero / R proyecto
   radicado / T en tramite / S sancionada / G reglamentada / F fallida /
   X inexequible; roles: referencia / recomendacion / condicionalidad).
3. tipo_correcto: el tipo de mecanismo es el correcto para la cita (enum
   completo de la taxonomia: ley, acto legislativo, proyecto de ley, decreto,
   decreto-ley, decreto reglamentario, decreto legislativo, resolucion,
   circular, conpes, sentencia, auto, reforma-sin-numero).
Responde SOLO JSON: {"cita_fiel": bool, "clasificacion_correcta": bool,
"tipo_correcto": bool, "comentario": "max 20 palabras"}

CONTEXTO DEL DOCUMENTO (doc {doc_id}, fecha {fecha}):
---
{contexto}
---
MENCION EXTRAIDA: tipo={tipo} nombre={nombre} etapa={etapa} rol={rol}
CITA: {cita}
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
    with urllib.request.urlopen(req, timeout=120) as resp:
        out = json.loads(resp.read().decode())
    return json.loads(out["choices"][0]["message"]["content"])


def contexto_alrededor(texto: str, cita: str, ancho: int = 700) -> str | None:
    norm = re.sub(r"\s+", " ", texto)
    cita_n = re.sub(r"\s+", " ", cita).strip()
    i = norm.find(cita_n[:80])
    if i < 0:
        i = norm.find(cita_n[:40])
    if i < 0:
        return None
    return norm[max(0, i - ancho // 2): i + ancho // 2 + len(cita_n)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/manifest/corpus_cpf.json", type=Path)
    ap.add_argument("--extracciones", default="data/processed/extracciones", type=Path)
    ap.add_argument("--raw-dir", default="data/raw", type=Path)
    ap.add_argument("--out", default="data/processed/reverificacion_llm.json", type=Path)
    args = ap.parse_args()
    if not os.environ.get("DEEPSEEK_API_KEY"):
        raise SystemExit("ERROR: falta DEEPSEEK_API_KEY (nunca se pide por chat; exportala en tu host)")

    corpus = json.loads(args.corpus.read_text(encoding="utf-8"))
    veredictos = []
    for doc in corpus["documentos"]:
        ruta_ext = args.extracciones / f"{doc['doc_id']}.json"
        if not ruta_ext.exists():
            print(f"sin extraccion: {doc['doc_id']} (corre antes extractor_v2.py)")
            continue
        ext = json.loads(ruta_ext.read_text(encoding="utf-8"))
        texto = (args.raw_dir / doc["ruta_relativa"]).read_text(encoding="utf-8", errors="ignore")
        menciones = ext.get("menciones") or ext.get("extracciones") or []
        for m in menciones:
            ctx = contexto_alrededor(texto, m.get("cita_verbatim") or m.get("evidencia_textual") or "")
            v = llamar(PROMPT.format(
                doc_id=doc["doc_id"], fecha=doc.get("fecha_documento"),
                contexto=ctx or "(contexto no recuperado)",
                tipo=m.get("tipo_instrumento") or m.get("tipo") or "",
                nombre=str(m.get("forma_cita_original") or m.get("nombre_referenciado") or "")[:120],
                etapa=m.get("etapa") or "", rol=m.get("rol") or "",
                cita=str(m.get("cita_verbatim") or m.get("evidencia_textual") or "")[:600]))
            v.update({"doc_id": doc["doc_id"], "mencion_id": m.get("mencion_id"), "contexto_recuperado": ctx is not None})
            veredictos.append(v)
            print(f"  {m.get('mencion_id')}: fiel={v.get('cita_fiel')} clasif={v.get('clasificacion_correcta')} tipo={v.get('tipo_correcto')}")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(veredictos, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(1 for v in veredictos if v.get("cita_fiel") and v.get("clasificacion_correcta") and v.get("tipo_correcto"))
    print(f"\nRE-VERIFICACION: {ok}/{len(veredictos)} menciones totalmente consistentes -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
