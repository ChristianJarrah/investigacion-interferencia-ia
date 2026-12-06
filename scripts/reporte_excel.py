#!/usr/bin/env python3
"""Experimento CPF — pata 5: reporte Excel para revision del investigador.

Hojas: Menciones (con gate determinista, re-verificacion LLM y columna vacia
para la evaluacion del investigador), MecanismosBuscados (el mapa ES/EN de lo
que buscamos por rama), Instrumentos, LineaBase, TasasHerramientas (cotejo)
y Documentos.

Uso:
    python scripts/reporte_excel.py --out ../SALIDAS/reporte_muestra_cpf.xlsx
"""
import argparse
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
    ap.add_argument("--reverificacion", default="data/processed/reverificacion_llm.json", type=Path)
    ap.add_argument("--mecanismos", default="config/mecanismos_buscados.json", type=Path)
    ap.add_argument("--categorias", default="config/categorias_amplias.json", type=Path)
    ap.add_argument("--linea-base", default="docs/experimento-cpf/linea_base.json", type=Path)
    ap.add_argument("--out", default="../SALIDAS/reporte_muestra_cpf.xlsx", type=Path)
    args = ap.parse_args()

    corpus = json.loads(args.corpus.read_text(encoding="utf-8"))

    # veredictos del cotejador (o del reverificador simple como fallback)
    rever, tasas = {}, []
    for ruta in (args.cotejo, args.reverificacion):
        if ruta.exists():
            data = json.loads(ruta.read_text(encoding="utf-8"))
            if isinstance(data, list):
                for v in data:
                    rever[v.get("mencion_id")] = v
            else:  # formato cotejo (dict con veredictos + tasas)
                for v in data.get("veredictos", []):
                    if v.get("herramienta") == "langextract":
                        rever[v.get("mencion_id")] = v
                tasas = data.get("tasas", [])
            break

    filas, por_instrumento = [], defaultdict(list)
    for doc in corpus["documentos"]:
        ruta_ext = args.extracciones / f"{doc['doc_id']}.json"
        if not ruta_ext.exists():
            continue
        ext = json.loads(ruta_ext.read_text(encoding="utf-8"))
        for m in ext.get("menciones", []):
            vid = m.get("mencion_id")
            v = rever.get(vid, {})
            f = {
                "mencion_id": vid,
                "documento": doc.get("titulo"),
                "fecha_doc": doc.get("fecha_documento"),
                "repnb": doc.get("num_reporte"),
                "instrumento_id": m.get("instrumento_id") or m.get("cluster_ref_id") or "(sin id)",
                "forma citada": str(m.get("forma_cita_original"))[:60],
                "cita verbatim": str(m.get("cita_verbatim"))[:500],
                "etapa": m.get("etapa_mencionada"),
                "rol BM": m.get("rol_mencion"),
                "confianza": m.get("confianza_extraccion"),
                "offsets": f"{m.get('offset_inicio')}-{m.get('offset_fin')}",
                "gate determinista": "ok" if m.get("verificada_offset") else "revisar",
                "re-verif LLM": ("ok" if v.get("cita_fiel") and v.get("clasificacion_correcta") else "revisar") if v else "pendiente",
                "comentario auditor": v.get("comentario", ""),
                "evaluacion investigador": "",
            }
            filas.append(f)
            por_instrumento[f["instrumento_id"]].append(f)

    inst_rows = []
    for inst, ms in sorted(por_instrumento.items()):
        fechas = sorted(str(m["fecha_doc"]) for m in ms)
        inst_rows.append({
            "instrumento_id": inst, "menciones": len(ms),
            "primera mencion": fechas[0], "ultima mencion": fechas[-1],
            "documentos": "; ".join(sorted({str(m["repnb"]) for m in ms})),
            "etapas observadas": "; ".join(sorted({str(m["etapa"]) for m in ms if m["etapa"]})),
            "roles BM": "; ".join(sorted({str(m["rol BM"]) for m in ms if m["rol BM"]})),
        })

    cat_rows = []
    if args.categorias.exists():
        for c in json.loads(args.categorias.read_text(encoding="utf-8"))["categorias"]:
            cat_rows.append({
                "categoria amplia": c["id"], "(ES)": c["es"], "(EN)": c["en"],
                "formas del corpus": c["formas_corpus"], "censo muestra": c.get("censo_muestra"),
                "nota": c["nota"],
            })

    mec_rows = []
    if args.mecanismos.exists():
        for m in json.loads(args.mecanismos.read_text(encoding="utf-8"))["mecanismos"]:
            mec_rows.append({
                "rama": m["rama"], "mecanismo (ES)": m["instrumento_es"],
                "cita tipica ES": m["cita_es"], "mecanismo (EN)": m["instrumento_en"],
                "cita en docs BM (EN)": m["cita_en"], "id canonico": m["id"], "nota": m["nota"],
            })

    base_rows = []
    if args.linea_base.exists():
        base = json.loads(args.linea_base.read_text(encoding="utf-8"))
        for doc, hits in base.items():
            for inst, n in sorted(hits.items(), key=lambda kv: -kv[1]):
                base_rows.append({"documento": doc, "instrumento (regex)": inst, "veces": n})

    doc_rows = [{
        "doc_id": d["doc_id"], "fecha": d.get("fecha_documento"),
        "titulo": d.get("titulo"), "repnb": d.get("num_reporte"),
        "ruta": d.get("ruta_relativa"),
    } for d in corpus["documentos"]]

    wb = Workbook()
    wb.remove(wb.active)
    hoja(wb, "CategoriasAmplias", cat_rows, [22, 34, 30, 44, 14, 60],
         "EXTRACCION: 9 categorias amplias censadas (el mapa fino es capa POST-extraccion)")
    hoja(wb, "MecanismosBuscados", mec_rows, [14, 40, 34, 30, 44, 22, 46],
         "DESAMBIGUACION POST-extraccion: mapa fino de 23 mecanismos (ES/EN)")
    hoja(wb, "Menciones", filas, [16, 34, 12, 9, 22, 28, 60, 10, 13, 9, 12, 13, 12, 24, 20],
         "Experimento CPF muestra 5 — mecanismos de accion de las 3 ramas (langextract + gates)")
    hoja(wb, "Instrumentos", inst_rows, [22, 11, 15, 15, 18, 22, 22],
         "Instrumentos unicos nombrados (id canonico o cluster CO-REF)")
    hoja(wb, "LineaBase", base_rows, [34, 26, 8],
         "Linea base determinista (regex, solo menciones CON numero)")
    hoja(wb, "TasasHerramientas", tasas, [14, 12, 10, 12, 10, 12, 30],
         "Cotejo 1A: tasas por herramienta (sin emparejador)")
    hoja(wb, "Documentos", doc_rows, [22, 12, 50, 10, 48],
         "Muestra: 5 de 6 documentos distintos (semilla 10; descartado repnb 42847)")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(args.out)
    print(f"Excel: {args.out} — {len(filas)} menciones, {len(inst_rows)} instrumentos, {len(mec_rows)} mecanismos en el mapa")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
