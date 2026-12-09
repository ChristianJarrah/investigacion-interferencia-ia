#!/usr/bin/env python3
"""Importa la extracción del SUBAGENTE al formato del pipeline (gates + canon).

El subagente hace el trabajo del modelo (lo que en la pata B hace
langextract+deepseek siguiendo config/prompts_v2.py); ESTE script hace los
gates DETERMINISTAS del pipeline: cita verbatim contra la fuente (offsets),
enums contra el esquema de prompts_v2, dedup por (doc, offset). Solo lo que
pasa los gates llega a extracciones/. El archivo resultante lleva
"herramienta": "subagente" para etiquetado honesto en el Excel.

Uso:
    python scripts/importar_subagente.py --doc BM-CO-R17107-1997 \\
        --raw ../SALIDAS/extraccion_subagente_BM-CO-R17107-1997.raw.json
"""
import argparse
import json
import re
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from canonicalizador import canonizar  # noqa: E402

BOGOTA = timezone(timedelta(hours=-5))

ETAPAS = {
    "preocupacion", "nombrada", "proyecto_radicado", "en_tramite",
    "aprobada_congreso", "sancionada", "publicada", "reglamentada",
    "en_control_constitucional", "inexequible_parcial", "inexequible_total",
    "archivada", "retirada", "derogada", "sustituida",
}
ROLES = {
    "referencia_contexto", "preocupacion", "recomendacion",
    "condicionalidad_previa", "condicionalidad_cumplida", "monitoreo",
    "evaluacion", "restriccion", "riesgo", "oposicion",
    "no_clasificable",  # abstencion honesta del extractor (regla del investigador)
}
RAMAS = {  # primera clasificacion (decision del investigador 2026-12-08)
    "ejecutivo", "legislativo", "judicial", "otro_organo_estatal",
    "no_clasificable",
}


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/manifest/corpus_cpf.json", type=Path)
    ap.add_argument("--raw-dir", default="data/raw", type=Path)
    ap.add_argument("--categorias", default="config/categorias_amplias.json", type=Path)
    ap.add_argument("--doc", required=True)
    ap.add_argument("--raw", required=True, type=Path, help="JSON crudo del subagente")
    ap.add_argument("--out", default=None, type=Path)
    args = ap.parse_args()

    corpus = json.loads(args.corpus.read_text(encoding="utf-8"))
    doc = next((d for d in corpus["documentos"] if d["doc_id"] == args.doc), None)
    if not doc:
        raise SystemExit(f"ERROR: doc {args.doc!r} no está en el corpus")
    from texto import leer_texto
    ruta_doc = args.raw_dir / doc["ruta_relativa"]
    texto, info_enc = leer_texto(ruta_doc)  # encoding VERIFICADO, no a ciegas
    if info_enc["encoding"] != "utf-8" or info_enc["ufffd_incrustados"]:
        print(f"(encoding: {info_enc['encoding']} — {info_enc['nota']})")
    norm_texto = _norm(texto)
    cats = {c["id"] for c in json.loads(args.categorias.read_text(encoding="utf-8"))["categorias"]}

    raw = json.loads(args.raw.read_text(encoding="utf-8"))
    menciones_raw = raw.get("menciones", raw if isinstance(raw, list) else [])

    # palabras con offsets (para el contexto de 25+25 del reporte)
    import bisect
    palabras = [(m.start(), m.end()) for m in re.finditer(r"\S+", norm_texto)]
    inicios = [w[0] for w in palabras]

    def contexto_ampliado(pos: int, cita: str, forma: str, n: int = 32):
        """Contexto de n palabras antes y despues (32, decision del investigador
        2026-12-08) + rango de la palabra de seleccion (marca robusta: sin
        distincion de mayusculas y sin articulo inicial; si no aparece, se
        marca el inicio de la cita como ancla)."""
        try:
            i0 = bisect.bisect_right(inicios, pos) - 1
            i1 = bisect.bisect_left(inicios, pos + len(cita))
            a, b = max(0, i0 - n), min(len(palabras), i1 + n)
            ctx = " ".join(norm_texto[palabras[k][0]:palabras[k][1]] for k in range(a, b))
            marca = None
            if forma:
                for cand in (forma, re.sub(r"^(?:the|el|la|los|las)\s+", "", forma, flags=re.I)):
                    m = re.search(re.escape(cand), ctx, flags=re.I)
                    if m:
                        marca = [m.start(), m.end()]
                        break
            if marca is None and cita:
                i = ctx.find(cita[:40])
                if i >= 0:
                    marca = [i, i + min(len(cita), 40)]
            return ctx, marca
        except Exception:
            return None, None

    aceptadas, rechazadas, vistos = [], [], set()
    for i, m in enumerate(menciones_raw, start=1):
        forma = _norm(m.get("forma_cita_original"))
        cita = _norm(m.get("cita_verbatim"))
        rama = _norm(m.get("rama_poder")).lower()
        tipo = _norm(m.get("tipo_instrumento")).lower()
        etapa = _norm(m.get("etapa_mencionada")).lower()
        rol = _norm(m.get("rol_mencion")).lower()

        # gate 0: rama (primera clasificacion)
        if rama not in RAMAS:
            rechazadas.append({"i": i, "motivo": "rama fuera del enum", "valor": rama})
            continue

        # gate 1: enums contra el esquema (prompts_v2 + categorias amplias)
        if tipo not in cats:
            rechazadas.append({"i": i, "motivo": "tipo fuera de las 10 categorias", "valor": tipo})
            continue
        if etapa and etapa not in ETAPAS:
            # etapa: variable RETIRADA del diseno por el investigador (2026-12-06,
            # "se infiere de otra parte") — opcional: si viene, se valida; si no, sigue.
            rechazadas.append({"i": i, "motivo": "etapa fuera del enum (si viene)", "valor": etapa})
            continue
        if rol not in ROLES:
            rechazadas.append({"i": i, "motivo": "rol fuera del enum", "valor": rol})
            continue

        # gate 2: cita verbatim localizable en la fuente (probes decrecientes)
        pos = None
        for probe in (cita, cita[:200], cita[:120], cita[:60]):
            p = norm_texto.find(probe)
            if p >= 0:
                pos = p
                break
        if pos is None:
            rechazadas.append({"i": i, "motivo": "cita no encontrada en la fuente",
                               "forma": forma[:60]})
            continue

        # gate 3: dedup por offset (misma cita en el mismo lugar = una fila)
        if pos in vistos:
            continue
        vistos.add(pos)

        _ctx, _marca = contexto_ampliado(pos, cita, forma)
        try:
            c = canonizar(forma or cita)
        except Exception:
            c = None
        aceptadas.append({
            "mencion_id": f"SA-{args.doc}-{len(aceptadas) + 1:04d}",
            "rama_poder": rama,
            "tipo_instrumento": tipo,
            "forma_cita_original": forma,
            "cita_verbatim": cita,
            "cita_contexto": _ctx,
            "contexto_marca": _marca,
            "offsets": [pos, pos + len(cita)],
            "etapa_mencionada": m.get("etapa_mencionada"),
            "rol_mencion": rol,
            "instrumento_id": getattr(c, "instrumento_id", None),
            "cluster_ref_id": getattr(c, "cluster_ref_id", None),
            "verificada_offset": True,
        })

    out = args.out or Path(f"data/processed/extracciones/{args.doc}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({
        "documento": args.doc,
        "herramienta": "subagente",
        "modelo": raw.get("modelo", "subagente"),
        "fecha_importacion": datetime.now(BOGOTA).isoformat(timespec="seconds"),
        "menciones": aceptadas,
        "gates": {
            "aceptadas": len(aceptadas),
            "rechazadas": len(rechazadas),
            "detalle_rechazo": rechazadas[:80],
        },
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"importadas {len(aceptadas)} menciones ({len(rechazadas)} rechazadas por gates) -> {out}")
    for r in rechazadas[:12]:
        print(f"  rechazo #{r['i']}: {r['motivo']} ({r.get('valor') or r.get('forma', '')[:40]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
