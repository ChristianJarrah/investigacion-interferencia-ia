#!/usr/bin/env python3
"""Experimento CPF — reporte FINAL de revision del investigador (spec 2026-12-06).

Dos corridas sobre los mismos 5 documentos (OpenNotebook perfilado +
langextract sobre el documento integro) -> un Excel de revision con:

  Hoja REPORTE (una fila por cita, por herramienta):
    Documento | Herramienta | Ley o instrumento nombrado (forma citada) |
    Instrumento normalizado (id canonico) | Cita textual | Etapa | Rol BM |
    Gate determinista | Evaluacion LLM auditor | Comentario auditor |
    VERIFICACION INVESTIGADOR (SI/NO — vacia, para tu mano)

  Hoja TASAS (por herramienta, segun el auditor LLM) y, cuando el
  investigador devuelve sus validaciones (--validaciones CSV), la hoja
  TASAS INVESTIGADOR: exito/error/omision por herramienta + acuerdo del
  propio evaluador LLM contra tu verediccion (mide si el loop sirve).

Uso:
    python scripts/reporte_excel.py --out ../SALIDAS/reporte_muestra_cpf.xlsx
    # tras tu revision (exporta el Excel a CSV con mencion_id y verificacion):
    python scripts/reporte_excel.py --validaciones ../SALIDAS/validaciones.csv
"""
import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

BOGOTA = timezone(timedelta(hours=-5))


def doc_hora() -> str:
    return datetime.now(BOGOTA).strftime("%Y-%m-%d %H:%M")


def hoja(wb, nombre, filas, anchos, titulo):
    ws = wb.create_sheet(nombre)
    ws.append([f"{titulo} — generado {doc_hora()} (hora Bogotá)"])
    ws["A1"].font = Font(bold=True, size=12)
    ws.append([])
    if not filas:
        ws.append(["(sin datos)"])
        return ws
    ws.append(list(filas[0].keys()))
    for c in range(1, len(filas[0]) + 1):
        cell = ws.cell(row=3, column=c)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E79")
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for f in filas:
        ws.append(list(f.values()))
    for i, a in enumerate(anchos, start=1):
        ws.column_dimensions[get_column_letter(i)].width = a
    ws.freeze_panes = "A4"
    return ws


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/manifest/corpus_cpf.json", type=Path)
    ap.add_argument("--extracciones", default="data/processed/extracciones", type=Path)
    ap.add_argument("--cotejo", default="data/processed/cotejo.json", type=Path)
    ap.add_argument("--categorias", default="config/categorias_amplias.json", type=Path)
    ap.add_argument("--mecanismos", default="config/mecanismos_buscados.json", type=Path)
    ap.add_argument("--linea-base", default="docs/experimento-cpf/linea_base.json", type=Path)
    ap.add_argument("--validaciones", default=None, type=Path, help="CSV del investigador: mencion_id,verificacion (SI / NO / NO_SABE)")
    ap.add_argument("--solo-doc", default=None, help="Reporte de un solo doc_id (modalidad por documento)")
    ap.add_argument("--out", default=None, type=Path)
    args = ap.parse_args()
    if args.solo_doc:
        args.out = args.out or Path(f"../SALIDAS/reporte_{args.solo_doc}.xlsx")
    else:
        args.out = args.out or Path("../SALIDAS/reporte_muestra_cpf.xlsx")

    corpus = json.loads(args.corpus.read_text(encoding="utf-8"))
    if args.solo_doc:
        corpus["documentos"] = [d for d in corpus["documentos"] if d["doc_id"] == args.solo_doc]
        if not corpus["documentos"]:
            raise SystemExit(f"ERROR: doc_id {args.solo_doc!r} no esta en el corpus")
    docs = {d["doc_id"]: d for d in corpus["documentos"]}

    cotejo = {}
    tasas = []
    correspondencias = []
    ruta_cotejo = args.cotejo
    if args.solo_doc and ruta_cotejo is None:
        ruta_cotejo = Path(f"data/processed/cotejo_{args.solo_doc}.json")
    elif ruta_cotejo is None:
        ruta_cotejo = Path("data/processed/cotejo.json")
    if ruta_cotejo.exists():
        data = json.loads(ruta_cotejo.read_text(encoding="utf-8"))
        cotejo = data
        tasas = data.get("tasas", [])
        correspondencias = data.get("correspondencias", [])
    ver_lex = {v.get("mencion_id"): v for v in cotejo.get("veredictos", []) if v.get("herramienta") != "opennotebook"}
    items_on = [v for v in cotejo.get("veredictos", []) if v.get("herramienta") == "opennotebook"]

    filas = []
    # ---- filas de langextract (documento integro) ----
    for doc in corpus["documentos"]:
        ruta_ext = args.extracciones / f"{doc['doc_id']}.json"
        if not ruta_ext.exists():
            continue
        ext = json.loads(ruta_ext.read_text(encoding="utf-8"))
        herramienta = ext.get("herramienta", "langextract")
        for m in ext.get("menciones", []):
            v = ver_lex.get(m.get("mencion_id"), {})
            filas.append({
                "ID": m.get("mencion_id"),
                "Documento": f"{doc.get('titulo')} ({doc.get('fecha_documento')})",
                "Herramienta": herramienta,
                "Ley o instrumento nombrado (forma citada)": str(m.get("forma_cita_original"))[:70],
                "Instrumento normalizado": m.get("instrumento_id") or m.get("cluster_ref_id") or "(sin id)",
                "Cita textual": str(m.get("cita_verbatim"))[:600],
                "Etapa": m.get("etapa_mencionada"),
                "Rol BM": m.get("rol_mencion"),
                "Gate determinista": "ok" if m.get("verificada_offset") else "revisar",
                "Evaluacion LLM auditor": (str(v.get("veredicto") or "pendiente")).upper() if v else "pendiente",
                "VERIFICACION INVESTIGADOR (SI/NO/NO_SABE)": "",
            })
        # ---- filas de OpenNotebook (RAG perfilado) ----
    for v in items_on:
        doc_id = v.get("doc_id_localizado")
        d = docs.get(doc_id, {})
        filas.append({
            "ID": v.get("mencion_id"),
            "Documento": f"{d.get('titulo', '(no localizado)')} ({d.get('fecha_documento', 's/f')})",
            "Herramienta": "opennotebook",
            "Ley o instrumento nombrado (forma citada)": str(v.get("mecanismo_declarado"))[:70],
            "Instrumento normalizado": v.get("instrumento_id") or v.get("cluster_ref_id") or "(sin id)",
            "Cita textual": str(v.get("cita_verbatim"))[:600],
            "Etapa": v.get("etapa_mencionada"),
            "Rol BM": v.get("rol_mencion"),
            "Gate determinista": "localizada" if v.get("contexto_recuperado") else "no localizada en fuente",
            "Evaluacion LLM auditor": (str(v.get("veredicto") or "pendiente")).upper() if v else "pendiente",
            "VERIFICACION INVESTIGADOR (SI/NO/NO_SABE)": "",
        })

    # ---- tasas del investigador (cuando devuelve validaciones) ----
    tasas_inv = []
    if args.validaciones and args.validaciones.exists():
        valid = {}
        with open(args.validaciones, encoding="utf-8-sig") as fh:
            for row in csv.DictReader(fh):
                mid = (row.get("mencion_id") or row.get("mencion_id ") or "").strip()
                verif = (row.get("verificacion") or row.get("VERIFICACION INVESTIGADOR (SI/NO/NO_SABE)") or "").strip().upper()
                if not mid:
                    continue
                if "NO_SABE" in verif or "NO SABE" in verif or verif in ("NS", "?"):
                    valid[mid] = "NO_SABE"
                elif "SI" in verif:
                    valid[mid] = "SI"
                elif "NO" in verif:
                    valid[mid] = "NO"
        pares = {(c.get("langextract"), c.get("opennotebook")) for c in correspondencias}
        conteo = defaultdict(lambda: {"si": 0, "no": 0, "no_sabe": 0})
        for v in cotejo.get("veredictos", []):
            mid = v.get("mencion_id")
            if mid in valid:
                h = v.get("herramienta")
                conteo[h][valid[mid]] += 1
        # omision aproximada por cruce: citas validadas por el investigador
        # en una herramienta sin par anotado en la otra
        for h, otro in (("langextract", "opennotebook"), ("opennotebook", "langextract")):
            con_par = {c[h] for c in correspondencias}
            omisos = sum(1 for v in cotejo.get("veredictos", [])
                         if v.get("herramienta") == h and v.get("mencion_id") in valid
                         and valid[v.get("mencion_id")] == "SI" and v.get("mencion_id") not in con_par)
            c_ = conteo[h]
            pron = c_["si"] + c_["no"]
            if pron:
                tasas_inv.append({
                    "herramienta": h, "validadas (pronunciadas)": pron,
                    "exito (SI)": c_["si"], "error (NO)": c_["no"],
                    "pct_exito": f"{100*c_['si']//pron}%",
                    "abstencion NO_SABE": c_["no_sabe"],
                    "omision estimada (valida en la otra, sin par aqui)": omisos,
                })
        # acuerdo del evaluador LLM contra el investigador (mide si el loop sirve)
        acierto, total, abst_llm, abst_inv = 0, 0, 0, 0
        for v in cotejo.get("veredictos", []):
            mid = v.get("mencion_id")
            if mid in valid:
                verd = str(v.get("veredicto") or "").upper()
                suyo = valid[mid]  # "SI" | "NO" | "NO_SABE"
                if suyo == "NO_SABE":
                    abst_inv += 1
                    continue
                if verd == "NO_SABE":
                    abst_llm += 1
                    continue
                total += 1
                if verd.startswith("SI") == (suyo == "SI"):
                    acierto += 1
        if total:
            tasas_inv.append({
                "herramienta": "EVALUADOR LLM (loop)", "validadas": total,
                "exito (SI)": acierto, "error (NO)": total - acierto,
                "pct_exito": f"{100*acierto//total}%",
                "abstencion NO_SABE": f"LLM {abst_llm} / investigador {abst_inv}",
                "omision estimada (valida en la otra, sin par aqui)": "acuerdo contra tu verediccion (abstenciones excluidas)",
            })

    cat_rows, mec_rows, base_rows = [], [], []
    if args.categorias.exists():
        for c in json.loads(args.categorias.read_text(encoding="utf-8"))["categorias"]:
            cat_rows.append({"categoria amplia": c["id"], "(ES)": c["es"], "(EN)": c["en"],
                             "formas del corpus": c["formas_corpus"], "censo": c.get("censo_muestra"),
                             "etapa tipica": c.get("etapa"), "nota": c["nota"]})
    if args.mecanismos.exists():
        for m in json.loads(args.mecanismos.read_text(encoding="utf-8"))["mecanismos"]:
            mec_rows.append({"rama": m["rama"], "mecanismo (ES)": m["instrumento_es"], "cita ES": m["cita_es"],
                             "(EN)": m["instrumento_en"], "cita BM (EN)": m["cita_en"], "id": m["id"]})
    if args.linea_base.exists():
        for doc, hits in json.loads(args.linea_base.read_text(encoding="utf-8")).items():
            for inst, n in sorted(hits.items(), key=lambda kv: -kv[1]):
                base_rows.append({"documento": doc, "instrumento (regex)": inst, "veces": n})

    doc_rows = [{"doc_id": d["doc_id"], "fecha": d.get("fecha_documento"), "titulo": d.get("titulo"),
                 "repnb": d.get("num_reporte"), "ruta": d.get("ruta_relativa")}
                for d in corpus["documentos"]]

    wb = Workbook()
    wb.remove(wb.active)
    hoja(wb, "Reporte", filas, [16, 40, 13, 34, 20, 70, 10, 13, 15, 16, 24],
         f"REVISION DEL INVESTIGADOR — {'documento ' + args.solo_doc if args.solo_doc else 'los 5 CPF/CAS/CPS'}; la ultima columna es TU verificacion: SI / NO / NO_SABE")
    hoja(wb, "TasasHerramientas", tasas, [14, 12, 10, 12, 10, 12, 40],
         "Cotejo 1A (sin emparejador): tasas por herramienta segun el auditor LLM")
    if tasas_inv:
        hoja(wb, "TasasInvestigador", tasas_inv, [26, 12, 12, 12, 12, 40],
             "Tasas contra TU verediccion como estandar de oro — exito, error, omision estimada y acuerdo del evaluador LLM")
    hoja(wb, "CategoriasAmplias", cat_rows, [24, 34, 30, 46, 8, 10, 60],
         "QUE BUSCAMOS (10 categorias finales, v2): indice constituido por el tamizaje Fase 0; banco e internacional EXCLUIDOS por decision del investigador")
    hoja(wb, "MecanismosBuscados", mec_rows, [14, 36, 30, 30, 40, 20],
         "Capa fina POST-extraccion (23 mecanismos): desambiguacion contra fuentes oficiales, nunca en caliente")
    hoja(wb, "LineaBase", base_rows, [34, 26, 8],
         "Linea base determinista (regex, solo formas numeradas)")
    hoja(wb, "Documentos", doc_rows, [22, 12, 50, 10, 48],
         "Muestra: 5 de 6 documentos distintos (semilla 10; descartado repnb 42847)")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(args.out)
    print(f"Excel FINAL: {args.out}")
    print(f"  filas Reporte: {len(filas)} (langextract + opennotebook)")
    for t in tasas:
        print(f"  tasas LLM {t.get('herramienta')}: {t.get('evaluadas')} evaluadas, SI={t.get('si')} NO={t.get('no')} NO_SABE={t.get('no_sabe')} ({t.get('pct_si')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
