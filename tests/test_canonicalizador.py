# -*- coding: utf-8 -*-
"""Tests del canonicalizador — la tabla de regex de taxonomia_instrumentos.md §4.

Casos exigidos por la tarea (formas REALES del corpus del BM):
  Law 2294 of 2023, Decree No. 895 of 2022, Decree 895-2022,
  CONPES document No. 4075 dated March 29 2022, Supreme Court (C-461 2008),
  the 1991 Constitution, the pension reform → CO-REF-pensiones.
"""

import json
import re
from pathlib import Path

import pytest

from canonicalizador import (
    UMBRAL_AUTO,
    UMBRAL_COLA_HUMANA,
    Canon,
    canonizar,
    clasificar_fusion,
)


def destino(span: str) -> str | None:
    canon = canonizar(span)
    if canon is None:
        return None
    return canon.instrumento_id or canon.cluster_ref_id


# ── Identificadores con número ────────────────────────────────────────────────

@pytest.mark.parametrize(
    "span,esperado",
    [
        ("Law 2294 of 2023", "CO-LEY-2294-2023"),
        ("Decree No. 895 of 2022", "CO-DEC-895-2022"),
        ("Decree 895-2022", "CO-DEC-895-2022"),  # formato raro (bug B10)
        ("CONPES document No. 4075 dated March 29, 2022", "CO-CONPES-4075"),
        ("CONPES 4023", "CO-CONPES-4023"),
        ("Supreme Court (C-461 2008)", "CO-SENT-C-461-2008"),
        ("Constitutional Court ruling C-461 of 2008", "CO-SENT-C-461-2008"),
        ("the 1991 Constitution", "CO-CONST-1991"),
        ("Decree-Law 111 of 1996", "CO-DEC-LEY-111-1996"),
        ("Legislative Act 01 of 2016", "CO-AL-1-2016"),
        ("Law 1955 of 2019", "CO-LEY-1955-2019"),
    ],
)
def test_ids_canonicos(span, esperado):
    assert destino(span) == esperado


def test_ley_2294_tiene_rama_legislativa_y_tipo():
    canon = canonizar("Law 2294 of 2023")
    assert canon.rama == "legislativa"
    assert canon.tipo == "ley"
    assert canon.numero == 2294 and canon.anio == 2023


def test_sentencia_se_resuelve_por_identificador_no_por_organo():
    """Anti-embudo: el corpus llama 'Supreme Court' a la Corte Constitucional;
    el canonizador debe fiarse del C-, no del nombre del órgano (taxonomia §0)."""
    canon = canonizar("Supreme Court (C-461 2008)")
    assert canon.rama == "judicial"
    assert canon.corte == "corte_constitucional"
    assert "identificador" in canon.motivo


def test_pnd_ley_anti_embudo():
    """PND ↔ Ley del PND son el mismo instrumento: la ley manda y el PND queda
    como alias (el corpus usa ambas formas para la Ley 2294 de 2023)."""
    canon = canonizar("Law 2294 of 2023, National Development Plan")
    assert canon.instrumento_id == "CO-LEY-2294-2023"
    assert "Plan Nacional de Desarrollo" in canon.alias
    assert canon.tipo == "plan_nacional_desarrollo"


def test_pnd_sin_numero_va_al_cluster():
    canon = canonizar("the National Development Plan")
    assert canon.instrumento_id is None
    assert canon.cluster_ref_id == "CO-REF-plan-nacional-desarrollo"


# ── Clústeres pre-emergentes (decisión D1: menciones sin número) ─────────────

@pytest.mark.parametrize(
    "span,esperado",
    [
        ("the pension reform", "CO-REF-pensiones"),
        ("the pension reform bill", "CO-REF-pensiones"),
        ("the health reform", "CO-REF-salud"),
        ("the tax reform", "CO-REF-tributaria"),
        ("labor reforms", "CO-REF-laboral"),
        ("the labour reform bill", "CO-REF-laboral"),
    ],
)
def test_clusters_pre_emergentes(span, esperado):
    canon = canonizar(span)
    assert canon.es_cluster_pre_emergente
    assert canon.instrumento_id is None
    assert canon.cluster_ref_id == esperado


def test_cluster_pensiones_conforma_patron_esquema():
    """El patrón se lee DIRECTO de schema/esquema_entidades.json (fuente única
    de verdad) — y el esquema debe admitir sus propios ejemplos, incluida la
    sentencia con prefijo de sala (CO-SENT-C-461-2008)."""
    esquema = json.loads(
        (Path(__file__).resolve().parent.parent / "schema" / "esquema_entidades.json")
        .read_text(encoding="utf-8")
    )
    patron = re.compile(
        esquema["$defs"]["Instrumento"]["properties"]["instrumento_id"]["pattern"]
    )
    for span in (
        "the pension reform",      # → CO-REF-pensiones
        "Law 2294 of 2023",        # → CO-LEY-2294-2023
        "C-461 2008",              # → CO-SENT-C-461-2008
        "Decree-Law 111 of 1996",  # → CO-DEC-LEY-111-1996
    ):
        canon = canonizar(span)
        identificador = canon.instrumento_id or canon.cluster_ref_id
        assert patron.match(identificador), f"{identificador} viola el patrón del esquema"


# ── Exclusiones deliberadas (taxonomia_instrumentos.md §4) ───────────────────

@pytest.mark.parametrize(
    "span",
    ["a law", "a new decree", "a CONPES study", "reform agenda", "structural reforms"],
)
def test_genericos_excluidos(span):
    assert canonizar(span) is None


def test_vacio_y_basura():
    assert canonizar("") is None
    assert canonizar("   ") is None
    assert canonizar("intervención del BM") is None


# ── Prioridad de reglas (sentencia > ley > decreto > CONPES) ─────────────────

def test_prioridad_sentencia_sobre_ley():
    """Un span con sentencia y ley: gana la sentencia (regla de prioridad §4)."""
    canon = canonizar("the law was struck down in C-461 of 2008")
    assert canon.instrumento_id == "CO-SENT-C-461-2008"


def test_ley_no_se_traga_decreto():
    canon = canonizar("Decree 895 of 2022")
    assert canon.instrumento_id == "CO-DEC-895-2022"
    canon = canonizar("Law 1523 of 2012")
    assert canon.instrumento_id == "CO-LEY-1523-2012"


# ── Umbrales de fusión (regla_fusion del esquema) ────────────────────────────

def test_umbrales_fusion():
    assert clasificar_fusion(0.95, "tema_compartido") == "auto"
    assert clasificar_fusion(0.90, "tema_compartido") == "auto"
    assert clasificar_fusion(0.85, "tema_compartido") == "cola_humana"
    assert clasificar_fusion(0.60, "co_ocurrencia_descriptores") == "cola_humana"
    assert clasificar_fusion(0.59, "tema_compartido") == "no_fusion"
    assert clasificar_fusion(0.10, "tema_compartido") == "no_fusion"
    # la excepción: referencia textual explícita SIEMPRE auto
    assert clasificar_fusion(0.10, "referencia_textual_explicita") == "auto"
    assert UMBRAL_AUTO == 0.90 and UMBRAL_COLA_HUMANA == 0.60


def test_metodo_invalido_lanza():
    with pytest.raises(ValueError):
        clasificar_fusion(0.9, "inventado")
