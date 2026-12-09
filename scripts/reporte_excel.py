#!/usr/bin/env python3
"""Experimento CPF — reporte FINAL de revision del investigador (diseno refinado 2026-12-06).

Cascada de evaluaciones (decision del investigador): dos ejes por fila,
cada uno evaluado por el LLM auditor y por el investigador, todos en la
misma escala de tres opciones SIN comentarios:

  Hoja REPORTE (una fila por cita, por herramienta):
    ID | Documento | Herramienta | Ley o instrumento nombrado |
    Instrumento normalizado | Cita textual (25 palabras antes + 25 despues,
    palabra de seleccion entre *asteriscos*) | Gate determinista |
    Clasificacion del hallazgo | Verif. LLM clasif. | VERIF. INVESTIGADOR clasif. |
    Posicion de la institucion | Verif. LLM posicion | VERIF. INVESTIGADOR posicion

  La variable Etapa fue RETIRADA por el investigador ("se infiere de otra
  parte"); no se muestra ni se evalua.

Uso:
    python scripts/reporte_excel.py --solo-doc BM-CO-R25129-2002
    # tras tu revision (CSV: mencion_id,clasificacion,posicion):
    python scripts/reporte_excel.py --solo-doc <doc> --validaciones ../SALIDAS/validaciones_<doc>.csv
"""
import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

BOGOTA = timezone(timedelta(hours=-5))


def doc_hora() -> str:
    return datetime.now(BOGOTA).strftime("%Y-%m-%d %H:%M")


def hoja(wb, nombre, filas, anchos, titulo):
    ws = wb.create_sheet(nombre)
    ws.append([f"{titulo} — generado {doc_hora()} (hora Bogota)"])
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


def _verdicto(v: dict, eje: str) -> str:
    val = v.get(f"veredicto_{eje}")
    return (str(val) or "pendiente").upper() if val else "pendiente"


def _celda_cita(m: dict):
    """Cita con contexto: la palabra de seleccion va en NEGRITA (rich text) —
    no en *asteriscos*, que colisionan con los asteriscos literales del OCR."""
    s = str(m.get("cita_contexto") or m.get("cita_verbatim") or "")[:900]
    marca = m.get("contexto_marca")
    if marca and 0 <= marca[0] < marca[1] <= len(s):
        return CellRichText(
            s[:marca[0]],
            TextBlock(InlineFont(rFont="Calibri", b=True), s[marca[0]:marca[1]]),
            s[marca[1]:],
        )
    return s


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/manifest/corpus_cpf.json", type=Path)
    ap.add_argument("--extracciones", default="data/processed/extracciones", type=Path)
    ap.add_argument("--cotejo", default=None, type=Path)
    ap.add_argument("--categorias", default="config/categorias_amplias.json", type=Path)
    ap.add_argument("--mecanismos", default="config/mecanismos_buscados.json", type=Path)
    ap.add_argument("--linea-base", default="docs/experimento-cpf/linea_base.json", type=Path)
    ap.add_argument("--validaciones", default=None, type=Path,
                    help="CSV del investigador: mencion_id,clasificacion,posicion (SI/NO/NO_SABE cada una)")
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

    cotejo, tasas, correspondencias = {}, [], []
    ruta_cotejo = args.cotejo
    if args.solo_doc and ruta_cotejo is None:
        ruta_cotejo = Path(f"data/processed/cotejo_{args.solo_doc}.json")
    elif ruta_cotejo is None:
        ruta_cotejo = Path("data/processed/cotejo.json")
    if ruta_cotejo.exists():
        data = json.loads(ruta_cotejo.read_text(encoding="utf-8"))
        cotejo, tasas, correspondencias = data, data.get("tasas", []), data.get("correspondencias", [])
    ver_lex = {v.get("mencion_id"): v for v in cotejo.get("veredictos", []) if v.get("herramienta") != "opennotebook"}
    items_on = [v for v in cotejo.get("veredictos", []) if v.get("herramienta") == "opennotebook"]

    filas = []
    # ---- filas del extractor (langextract / subagente) ----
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
                "Rama del poder": m.get("rama_poder"),
                "Verif. LLM — rama": _verdicto(v, "rama"),
                "VERIFICACION INVESTIGADOR — rama (SI/NO/NO_SABE)": "",
                "Ley o instrumento nombrado (forma citada)": str(m.get("forma_cita_original"))[:70],
                "Familia del instrumento": m.get("tipo_instrumento"),
                "Verif. LLM — familia": _verdicto(v, "tipo"),
                "VERIFICACION INVESTIGADOR — familia (opcional)": "",
                "Instrumento normalizado": m.get("instrumento_id") or m.get("cluster_ref_id") or "(sin id)",
                "Cita textual (32 palabras antes + 32 despues, palabra de seleccion en negrita)":
                    _celda_cita(m),
                "Gate determinista": "ok" if m.get("verificada_offset") else "revisar",
                "Rol BM": m.get("rol_mencion"),
                "Verif. LLM — posicion": _verdicto(v, "rol"),
                "VERIFICACION INVESTIGADOR — posicion (SI/NO/NO_SABE)": "",
            })
    # ---- filas de OpenNotebook (RAG perfilado) ----
    for v in items_on:
        doc_id = v.get("doc_id_localizado")
        d = docs.get(doc_id, {})
        filas.append({
            "ID": v.get("mencion_id"),
            "Documento": f"{d.get('titulo', '(no localizado)')} ({d.get('fecha_documento', 's/f')})",
            "Herramienta": "opennotebook",
            "Rama del poder": v.get("rama_poder"),
            "Verif. LLM — rama": _verdicto(v, "rama"),
            "VERIFICACION INVESTIGADOR — rama (SI/NO/NO_SABE)": "",
            "Ley o instrumento nombrado (forma citada)": str(v.get("mecanismo_declarado"))[:70],
            "Familia del instrumento": v.get("mecanismo_declarado"),
            "Verif. LLM — familia": _verdicto(v, "tipo"),
            "VERIFICACION INVESTIGADOR — familia (opcional)": "",
            "Instrumento normalizado": v.get("instrumento_id") or v.get("cluster_ref_id") or "(sin id)",
            "Cita textual (32 palabras antes + 32 despues, palabra de seleccion en negrita)": str(v.get("cita_verbatim"))[:900],
            "Gate determinista": "localizada" if v.get("contexto_recuperado") else "no localizada en fuente",
            "Rol BM": v.get("rol_mencion"),
            "Verif. LLM — posicion": _verdicto(v, "rol"),
            "VERIFICACION INVESTIGADOR — posicion (SI/NO/NO_SABE)": "",
        })

    # ---- tasas del investigador (cuando devuelve validaciones por eje) ----
    tasas_inv = []
    if args.validaciones and args.validaciones.exists():
        valid = {}
        with open(args.validaciones, encoding="utf-8-sig") as fh:
            for row in csv.DictReader(fh):
                mid = (row.get("mencion_id") or "").strip()
                if not mid:
                    continue

                def _tri(x):
                    x = (x or "").strip().upper()
                    if "NO_SABE" in x or "NO SABE" in x or x in ("NS", "?"):
                        return "NO_SABE"
                    if "SI" in x:
                        return "SI"
                    if "NO" in x:
                        return "NO"
                    return None

                valid[mid] = {
                    "rama": _tri(row.get("rama")),
                    "tipo": _tri(row.get("clasificacion") or row.get("familia")),
                    "rol": _tri(row.get("posicion") or row.get("rol")),
                }

        for eje in ("rama", "tipo", "rol"):
            conteo = defaultdict(lambda: {"si": 0, "no": 0, "no_sabe": 0})
            for v in cotejo.get("veredictos", []):
                mid = v.get("mencion_id")
                if mid in valid and valid[mid][eje]:
                    conteo[v.get("herramienta")][valid[mid][eje]] += 1
            for h, c_ in conteo.items():
                pron = c_["si"] + c_["no"]
                if pron:
                    tasas_inv.append({
                        "eje": {"rama": "rama", "tipo": "familia", "rol": "posicion"}[eje],
                        "herramienta": h, "pronunciadas": pron,
                        "exito (SI)": c_["si"], "error (NO)": c_["no"],
                        "pct_exito": f"{100*c_['si']//pron}%",
                        "abstencion NO_SABE": c_["no_sabe"],
                    })
            # acuerdo del evaluador LLM contra el investigador, por eje
            acierto, total, abst = 0, 0, 0
            for v in cotejo.get("veredictos", []):
                mid = v.get("mencion_id")
                if mid in valid and valid[mid][eje]:
                    suyo = valid[mid][eje]
                    verd = str(v.get(f"veredicto_{eje}") or "").upper()
                    if suyo == "NO_SABE" or verd == "NO_SABE":
                        abst += 1
                        continue
                    total += 1
                    if verd.startswith("SI") == (suyo == "SI"):
                        acierto += 1
            if total:
                tasas_inv.append({
                    "eje": f"ACUERDO DEL EVALUADOR LLM — {'rama' if eje == 'rama' else ('clasificacion' if eje == 'tipo' else 'posicion')}",
                    "herramienta": "loop", "pronunciadas": total,
                    "exito (SI)": acierto, "error (NO)": total - acierto,
                    "pct_exito": f"{100*acierto//total}%",
                    "abstencion NO_SABE": abst,
                })

    cat_rows, mec_rows, base_rows = [], [], []
    if args.categorias.exists():
        for c in json.loads(args.categorias.read_text(encoding="utf-8"))["categorias"]:
            cat_rows.append({"categoria amplia": c["id"], "(ES)": c["es"], "(EN)": c["en"],
                             "formas del corpus": c["formas_corpus"], "censo": c.get("censo_muestra"),
                             "nota": c["nota"]})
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
    ws_rep = hoja(wb, "Reporte", filas, [17, 36, 13, 15, 14, 26, 30, 20, 14, 24, 18, 95, 13, 22, 14, 26],
         f"CASCADA DE EVALUACION — {'documento ' + args.solo_doc if args.solo_doc else 'los 5 CPF/CAS/CPS'}; "
         "dos ejes (clasificacion y posicion), cada uno con veredicto LLM y TU veredicto: SI / NO / NO_SABE, sin comentarios")

    # ---- formato de trabajo del investigador (pedido 2026-12-08) ----
    if filas:
        ultimo = 3 + len(filas)
        # input verificado: SOLO SI / NO / NO_SABE en las dos columnas del investigador (J y M)
        dv = DataValidation(type="list", formula1='"SI,NO,NO_SABE"', allow_blank=True,
                           showDropDown=False,  # ojo: en openpyxl, False MUESTRA la flecha
                           errorTitle="Verificacion invalida",
                           error="Solo se admite SI, NO o NO_SABE (sin comentarios).",
                           promptTitle="Tu veredicto",
                           prompt="Elige SI, NO o NO_SABE.")
        ws_rep.add_data_validation(dv)
        dv.add(f"F4:F{ultimo}")   # rama
        dv.add(f"J4:J{ultimo}")   # familia (opcional)
        dv.add(f"P4:P{ultimo}")   # posicion
        # colores de fila segun TU veredicto (familia es opcional: vacia no impide el verde)
        rango = f"A4:P{ultimo}"
        ws_rep.conditional_formatting.add(rango, FormulaRule(
            formula=['OR($F4="NO",$J4="NO",$P4="NO")'], stopIfTrue=True,
            fill=PatternFill("solid", fgColor="FFC7CE")))
        ws_rep.conditional_formatting.add(rango, FormulaRule(
            formula=['AND($F4="SI",$P4="SI",OR($J4="SI",$J4=""))'], stopIfTrue=True,
            fill=PatternFill("solid", fgColor="C6EFCE")))
        ws_rep.conditional_formatting.add(rango, FormulaRule(
            formula=['OR($F4="NO_SABE",$J4="NO_SABE",$P4="NO_SABE")'], stopIfTrue=True,
            fill=PatternFill("solid", fgColor="FFEB9C")))
        # filtro para revisar por rama/herramienta/gate
        ws_rep.auto_filter.ref = f"A3:P{ultimo}"
    hoja(wb, "TasasHerramientas", tasas, [14, 11, 9, 9, 12, 11, 9, 9, 12, 11, 44],
         "Cotejo 1A (sin emparejador): tasas POR EJE segun el auditor LLM — clasificaciones y posiciones correctas por herramienta")
    if tasas_inv:
        hoja(wb, "TasasInvestigador", tasas_inv, [38, 13, 13, 12, 12, 18],
             "Tasas contra TU verediccion como estandar de oro — por eje: exito, error, abstencion y acuerdo del evaluador LLM")
    hoja(wb, "CategoriasAmplias", cat_rows, [24, 34, 30, 46, 8, 60],
         "QUE BUSCAMOS: 10 categorias + el meta-valor no_clasificable (abstencion honesta; su tasa revela categorias faltantes)")
    hoja(wb, "MecanismosBuscados", mec_rows, [14, 36, 30, 30, 40, 20],
         "Capa fina POST-extraccion (23 mecanismos): desambiguacion contra fuentes oficiales, nunca en caliente")
    hoja(wb, "LineaBase", base_rows, [34, 26, 8],
         "Linea base determinista (regex, solo formas numeradas)")
    hoja(wb, "Documentos", doc_rows, [22, 12, 50, 10, 48],
         "Muestra: 5 de 6 documentos distintos (semilla 10; descartado repnb 42847)")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(args.out)
    print(f"Excel FINAL: {args.out}")
    print(f"  filas Reporte: {len(filas)}")
    for t in tasas:
        print(f"  tasas LLM {t.get('herramienta')}: evaluadas={t.get('evaluadas')} | "
              f"clasif SI={t.get('tipo_si')} NO={t.get('tipo_no')} NS={t.get('tipo_no_sabe')} ({t.get('pct_tipo_si')}) | "
              f"posicion SI={t.get('rol_si')} NO={t.get('rol_no')} NS={t.get('rol_no_sabe')} ({t.get('pct_rol_si')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
