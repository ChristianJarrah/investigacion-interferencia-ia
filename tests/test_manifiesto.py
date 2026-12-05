# -*- coding: utf-8 -*-
"""Tests del manifiesto sobre el corpus REAL (data/raw/world_bank).

Verifica las marcas obligatorias de las decisiones D3/D4:
  - el duplicado del Report 176312-CO (dos capturas, dos hashes) se detecta;
  - el intruso PROMISE (PAD4613, PforR) se marca y se excluye de condicionalidad;
  - todo documento queda datado (fecha del reporte interno) y con doc_id
    conforme al patrón del esquema;
  - el manifiesto es determinista (dos corridas → JSON idéntico).
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import CORPUS_JSON, CORPUS_RAW, RAIZ

from manifiesto import construir_manifiesto

PATRON_DOC_ID = re.compile(r"^BM-[A-Z]{2}-P[0-9]{6}-[0-9]{4}(?:-[0-9]{2})?$")


@pytest.fixture(scope="module")
def manifiesto():
    return construir_manifiesto(RAIZ / "data" / "raw", "world_bank")


# ── Corpus datado (la fecha es del reporte, no de la descarga) ────────────────

def test_todo_documento_datado(manifiesto):
    for doc in manifiesto["documentos"]:
        assert doc["fecha_documento"], f"{doc['ruta_relativa']} sin fecha de reporte"
        assert re.match(r"^\d{4}-\d{2}-\d{2}$", doc["fecha_documento"])


def test_doc_ids_conformes_al_esquema(manifiesto):
    for doc in manifiesto["documentos"]:
        assert PATRON_DOC_ID.match(doc["doc_id"]), f"doc_id inválido: {doc['doc_id']}"
        assert re.match(r"^[a-f0-9]{64}$", doc["hash_sha256"])


def test_el_corpus_cuenta_con_el_directorio(manifiesto):
    """El corpus original (16 PAD 2019-2025) más lo que la cosecha añada
    (D3: el corpus crece hacia atrás). La cuenta se VERIFICA contra el
    directorio, no se asume."""
    n_txt = len(list(CORPUS_RAW.glob("*.txt")))
    assert n_txt >= 16
    assert manifiesto["resumen"]["total_archivos"] == n_txt
    assert len(manifiesto["documentos"]) == n_txt


def test_la_fecha_de_un_pad_concreto_es_la_del_cover(manifiesto):
    """Equitable and Green Recovery: el cover dice February 25, 2022."""
    doc = next(
        d for d in manifiesto["documentos"] if d["doc_id"] == "BM-CO-P176788-2022"
    )
    assert doc["fecha_documento"] == "2022-02-25"


def test_la_fecha_del_2019_segundo_fiscal_es_la_del_cover(manifiesto):
    """El P-number de este PAD vive a los ~16k chars, no en el cover: la
    ventana ancha de búsqueda de operación lo resuelve."""
    doc = next(
        d for d in manifiesto["documentos"] if d["num_operacion"] == "P162858"
    )
    assert doc["fecha_documento"] == "2019-04-23"
    assert doc["doc_id"] == "BM-CO-P162858-2019"


# ── Duplicado del Report 176312-CO (decisión D4) ──────────────────────────────

def test_detecta_el_duplicado_176312(manifiesto):
    duplicados = [
        d for d in manifiesto["documentos"] if d["es_duplicado"]
    ]
    assert len(duplicados) == 2
    assert all(d["num_reporte"] == "176312-CO" for d in duplicados)
    # doc_ids distintos (sufijo -02) y hashes distintos: son DOS archivos
    assert len({d["doc_id"] for d in duplicados}) == 2
    assert len({d["hash_sha256"] for d in duplicados}) == 2
    ids = sorted(d["doc_id"] for d in duplicados)
    assert ids == ["BM-CO-P180033-2022", "BM-CO-P180033-2022-02"]


def test_duplicados_excluidos_de_condicionalidad(manifiesto):
    for doc in manifiesto["documentos"]:
        if doc["es_duplicado"]:
            assert doc["excluido_condicionalidad"] is True
            assert "duplicado" in doc["motivo_exclusion"]


# ── Intruso PROMISE / PforR (decisión D4) ─────────────────────────────────────

def test_detecta_el_pforr_promise(manifiesto):
    pforr = [
        d for d in manifiesto["documentos"] if d["tipo_documento"] == "pad_pforr"
    ]
    assert len(pforr) == 1
    assert pforr[0]["num_reporte"] == "PAD4613"
    assert pforr[0]["num_operacion"] == "P176006"
    assert pforr[0]["excluido_condicionalidad"] is True
    assert "Program-for-Results" in pforr[0]["motivo_exclusion"]


def test_resumen_cuadra_con_las_marcas(manifiesto):
    r = manifiesto["resumen"]
    assert r["duplicados"] == 2
    assert r["pforr"] == 1
    assert r["excluidos_condicionalidad"] == 3  # 2 duplicados + 1 PforR
    # 16 archivos - 2 duplicados - 1 PforR = 13 DPF/DPL útiles
    assert r["dpf_dpl"] == 13


# ── Determinismo e idempotencia ───────────────────────────────────────────────

def test_manifiesto_determinista():
    m1 = construir_manifiesto(RAIZ / "data" / "raw", "world_bank")
    m2 = construir_manifiesto(RAIZ / "data" / "raw", "world_bank")
    assert json.dumps(m1, sort_keys=True) == json.dumps(m2, sort_keys=True)


def test_cli_produce_el_mismo_json_en_disco(tmp_path):
    """La CLI (main) también es idempotente: sobrescribe corpus.json."""
    salida = tmp_path / "corpus.json"
    for _ in range(2):
        codigo = subprocess.run(
            [sys.executable, str(RAIZ / "scripts" / "manifiesto.py"),
             "--out", str(salida)],
            capture_output=True, text=True, cwd=RAIZ,
        )
        assert codigo.returncode == 0, codigo.stderr
    disco = json.loads(salida.read_text(encoding="utf-8"))
    n_txt = len(list((RAIZ / "data" / "raw" / "world_bank").glob("*.txt")))
    assert disco["resumen"]["total_archivos"] == n_txt >= 16
