# -*- coding: utf-8 -*-
"""Tests del consolidador — CSV maestro SOBRESCRIBIENDO (regresión del bug B1:
el v1 escribía mode='a' y cada re-ejecución duplicaba los registros).
"""

import csv
import json
from pathlib import Path

from consolidador import consolidar

DOC_ID = "BM-CO-P180566-2023"


def _escribir_doc(tmp_path: Path, mencion_extra: dict | None = None) -> None:
    doc = {
        "doc_id": DOC_ID,
        "titulo": "Equitable and Green Path DPF",
        "fecha_documento": "2023-05-16",
        "tipo_documento": "pad_dpf",
        "num_operacion": "P180566",
        "num_reporte": "PGD424",
        "excluido_condicionalidad": False,
        "num_chunks": 2,
        "informe_validacion": {"recibidas": 2, "validas": 2},
        "menciones": [
            {
                "mencion_id": f"M-bm-co-p180566-2023-{i:04d}",
                "doc_id": DOC_ID,
                "instrumento_id": instrumento,
                "cluster_ref_id": None,
                "tipo_instrumento": tipo,
                "rama": rama,
                "forma_cita_original": forma,
                "etapa_mencionada": etapa,
                "rol_mencion": rol,
                "cita_verbatim": forma,
                "offset_inicio": 100 * i,
                "offset_fin": 100 * i + len(forma),
                "confianza_extraccion": 0.9,
                "verificada_offset": True,
                "es_preocupacion": pre_emergente,
            }
            for i, (instrumento, forma, etapa, rol, tipo, rama, pre_emergente) in enumerate(
                [
                    ("CO-LEY-2294-2023", "Law 2294 of 2023", "sancionada",
                     "condicionalidad_cumplida", "ley", "legislativa", False),
                    ("CO-REF-pensiones", "the pension reform bill",
                     "proyecto_radicado", "monitoreo", "ley", "legislativa", True),
                ],
                start=1,
            )
        ],
    }
    if mencion_extra:
        doc["menciones"].append(mencion_extra)
    (tmp_path / "extracciones").mkdir(parents=True, exist_ok=True)
    with open(tmp_path / "extracciones" / f"{DOC_ID}.json", "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)


def _corpus(tmp_path: Path) -> Path:
    corpus = {
        "documentos": [
            {
                "doc_id": DOC_ID,
                "num_operacion": "P180566",
                "num_reporte": "PGD424",
            }
        ]
    }
    ruta = tmp_path / "corpus.json"
    ruta.write_text(json.dumps(corpus), encoding="utf-8")
    return ruta


def test_csv_se_sobrescribe_no_se_acumula(tmp_path):
    _escribir_doc(tmp_path)
    out = tmp_path / "menciones_maestro.csv"
    corpus = _corpus(tmp_path)

    stats_1 = consolidar(tmp_path / "extracciones", corpus, out)
    contenido_1 = out.read_bytes()
    stats_2 = consolidar(tmp_path / "extracciones", corpus, out)
    contenido_2 = out.read_bytes()

    assert contenido_1 == contenido_2  # idempotente: re-ejecutar no duplica
    assert stats_1 == stats_2
    assert stats_1["menciones"] == 2


def test_csv_utf8_sig_y_columnas_completas(tmp_path):
    _escribir_doc(tmp_path)
    out = tmp_path / "menciones_maestro.csv"
    consolidar(tmp_path / "extracciones", _corpus(tmp_path), out)

    crudo = out.read_bytes()
    assert crudo.startswith(b"\xef\xbb\xbf")  # BOM de utf-8-sig

    with open(out, encoding="utf-8-sig", newline="") as fh:
        lector = csv.DictReader(fh)
        filas = list(lector)
    assert len(filas) == 2
    for columna in (
        "mencion_id", "doc_id", "fecha_documento", "etapa_mencionada", "rol_mencion",
        "cita_verbatim", "offset_inicio", "offset_fin", "instrumento_id",
        "cluster_ref_id", "forma_cita_original", "verificada_offset",
    ):
        assert columna in lector.fieldnames, f"falta la columna {columna}"
    assert filas[0]["fecha_documento"] == "2023-05-16"
    assert filas[0]["instrumento_id"] == "CO-LEY-2294-2023"


def test_tabla_de_instrumentos_primera_vez(tmp_path):
    """instrumentos.csv: primera y última fecha en que el BM nombra cada
    instrumento — la tabla del rastreo retroactivo."""
    _escribir_doc(tmp_path)
    out_instr = tmp_path / "instrumentos.csv"
    consolidar(
        tmp_path / "extracciones", _corpus(tmp_path),
        tmp_path / "menciones.csv", out_instrumentos=out_instr,
    )
    with open(out_instr, encoding="utf-8-sig", newline="") as fh:
        filas = {f["instrumento_id"]: f for f in csv.DictReader(fh)}
    assert set(filas) == {"CO-LEY-2294-2023", "CO-REF-pensiones"}
    assert filas["CO-LEY-2294-2023"]["primera_fecha_documento"] == "2023-05-16"
    assert filas["CO-REF-pensiones"]["es_preocupacion"] in ("True", "true")


def test_directorio_vacio_no_explota(tmp_path):
    (tmp_path / "extracciones").mkdir()
    out = tmp_path / "menciones.csv"
    stats = consolidar(tmp_path / "extracciones", _corpus(tmp_path), out)
    assert stats["menciones"] == 0
    assert out.exists()


def test_conteo_es_hardon_assert(tmp_path):
    """Regresión de los totales declarados: las cifras del informe de
    validación deben cuadrar con las filas del CSV."""
    extra = {
        "mencion_id": "M-bm-co-p180566-2023-9999",
        "doc_id": DOC_ID,
        "instrumento_id": None,
        "cluster_ref_id": "CO-REF-salud",
        "forma_cita_original": "the health reform",
        "etapa_mencionada": "nombrada",
        "rol_mencion": "recomendacion",
        "cita_verbatim": "the health reform",
        "offset_inicio": 9999,
        "offset_fin": 10017,
        "verificada_offset": True,
        "es_preocupacion": True,
    }
    _escribir_doc(tmp_path, mencion_extra=extra)
    out = tmp_path / "menciones.csv"
    stats = consolidar(tmp_path / "extracciones", _corpus(tmp_path), out)
    with open(out, encoding="utf-8-sig", newline="") as fh:
        n_filas = sum(1 for _ in csv.DictReader(fh))
    assert stats["menciones"] == n_filas == 3  # contado, no asumido
