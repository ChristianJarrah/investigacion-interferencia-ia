# -*- coding: utf-8 -*-
"""Tests de validadores — verbatim con offsets REALES sobre un txt del corpus,
whitelist de enums (regresión del bug B4) y dedup.
"""

import re

from validadores import (
    CITA_MAX_CARACTERES,
    ETAPAS,
    ROLES,
    deduplicar,
    validar_enums,
    validar_menciones,
    verificar_cita_verbatim,
)


def _frase_real(texto: str) -> tuple[str, int, int]:
    """Una cita real del corpus (verificada con grep) con offsets verdaderos."""
    cita = "pension, health, and labor reform bills"
    ini = texto.find(cita)
    assert ini >= 0, "la frase de prueba debe existir en el corpus"
    return cita, ini, ini + len(cita)


# ── Verificación verbatim contra la fuente ───────────────────────────────────

def test_verbatim_exacto_con_offsets_reales(ruta_corpus_txt):
    texto = ruta_corpus_txt.read_text(encoding="utf-8", errors="replace")
    cita, ini, fin = _frase_real(texto)
    ok, detalle = verificar_cita_verbatim(texto, cita, ini, fin)
    assert ok and "exacto" in detalle


def test_verbatim_con_cita_inventada_falla(ruta_corpus_txt):
    texto = ruta_corpus_txt.read_text(encoding="utf-8", errors="replace")
    ok, _ = verificar_cita_verbatim(
        texto, "la reforma pensional del año 2030 que nunca existió", 0, 200
    )
    assert not ok


def test_verbatim_tolerancia_a_espacios():
    """OCR sucio: la fuente tiene \f y saltos dobles que la cita no lleva."""
    texto = "Página anterior\f\n\n  the pension \n reform bill \n sigue aquí"
    ok, detalle = verificar_cita_verbatim(
        texto, "the pension reform bill", 0, len(texto)
    )
    assert ok, detalle


def test_verbatim_cita_presente_fuera_de_ventana_se_recupera(ruta_corpus_txt):
    """Offsets del modelo desplazados: la cita existe, se acepta y corrige."""
    texto = ruta_corpus_txt.read_text(encoding="utf-8", errors="replace")
    cita, ini_real, fin_real = _frase_real(texto)
    ok, detalle = verificar_cita_verbatim(texto, cita, 0, 50)
    assert ok and "desplazados" in detalle


def test_offsets_invalidos_rechazados(ruta_corpus_txt):
    texto = ruta_corpus_txt.read_text(encoding="utf-8", errors="replace")
    ok, _ = verificar_cita_verbatim(texto, "the pension reform bill", -5, 3)
    assert not ok


# ── Whitelist de enums (regresión del bug B4) ─────────────────────────────────

def test_enum_invalido_evidencia_textual_se_rechaza():
    """El valor que causó el 17,4 % corrupto del dataset v1 no está en la
    whitelist y DEBE rechazarse."""
    mencion = {
        "etapa_mencionada": "sancionada",
        "rol_mencion": "evidencia_textual",  # ← el valor falso del v1
        "cita_verbatim": "Law 2294 of 2023",
    }
    errores = validar_enums(mencion)
    assert any("evidencia_textual" in e for e in errores)


def test_enum_etapa_invalida_se_rechaza():
    errores = validar_enums(
        {"etapa_mencionada": "etapa_inventada", "rol_mencion": "riesgo",
         "cita_verbatim": "x"}
    )
    assert any("etapa_inventada" in e for e in errores)


def test_enums_validos_pasan():
    for etapa in ETAPAS:
        for rol in ROLES:
            assert validar_enums(
                {"etapa_mencionada": etapa, "rol_mencion": rol,
                 "cita_verbatim": "Law 2294 of 2023"}
            ) == []


def test_cita_vacia_y_cita_demasiado_larga():
    assert validar_enums({"etapa_mencionada": "nombrada", "rol_mencion": "riesgo",
                          "cita_verbatim": ""})
    assert validar_enums(
        {"etapa_mencionada": "nombrada", "rol_mencion": "riesgo",
         "cita_verbatim": "x" * (CITA_MAX_CARACTERES + 1)}
    )


# ── Dedup por (doc_id, offset) y (doc_id, instrumento_id) ─────────────────────

def _mencion(**kwargs):
    base = {
        "doc_id": "BM-CO-P180566-2023",
        "instrumento_id": "CO-REF-pensiones",
        "cluster_ref_id": None,
        "cita_verbatim": "pension, health, and labor reform bills",
        "etapa_mencionada": "proyecto_radicado",
        "rol_mencion": "monitoreo",
    }
    base.update(kwargs)
    return base


def test_dedup_mismos_offsets():
    a = _mencion(offset_inicio=100, offset_fin=140)
    b = _mencion(offset_inicio=100, offset_fin=140)
    conservadas, descartadas = deduplicar([a, b])
    assert len(conservadas) == 1 and len(descartadas) == 1


def test_dedup_mismo_instrumento_offsets_solapados():
    """El overlap del chunking produce la misma mención con offsets
    ligeramente distintos: el solape los une."""
    a = _mencion(offset_inicio=100, offset_fin=140)
    b = _mencion(offset_inicio=120, offset_fin=160)
    conservadas, descartadas = deduplicar([a, b])
    assert len(conservadas) == 1 and len(descartadas) == 1


def test_dedup_mismo_instrumento_offsets_distintos_se_conservan():
    """La misma ley citada en dos secciones distintas del PAD: dos menciones
    legítimas, NO se deduplica."""
    a = _mencion(offset_inicio=100, offset_fin=140)
    b = _mencion(offset_inicio=9000, offset_fin=9040)
    conservadas, _ = deduplicar([a, b])
    assert len(conservadas) == 2


def test_dedup_instrumentos_distintos_mismo_offset_es_un_evento():
    """Dos extracciones con los MISMOS offsets son un mismo evento de
    extracción (un span que el modelo etiquetó dos veces): se conserva la
    primera. Instrumentos distintos en spans distintos NO se fusionan
    (offsets distintos → 2 conservadas)."""
    a = _mencion(offset_inicio=100, offset_fin=140)
    b = _mencion(offset_inicio=100, offset_fin=140, instrumento_id="CO-REF-salud")
    conservadas, _ = deduplicar([a, b])
    assert len(conservadas) == 1
    c = _mencion(offset_inicio=500, offset_fin=540, instrumento_id="CO-REF-salud")
    conservadas, _ = deduplicar([a, c])
    assert len(conservadas) == 2


# ── Pipeline completo sobre el corpus real ────────────────────────────────────

def test_validar_menciones_pipeline_con_cita_real(ruta_corpus_txt):
    texto = ruta_corpus_txt.read_text(encoding="utf-8", errors="replace")
    cita, ini, fin = _frase_real(texto)
    mencion = {
        "mencion_id": "M-bm-co-p180566-2023-0001",
        "doc_id": "BM-CO-P180566-2023",
        "cita_verbatim": cita,
        "offset_inicio": ini,
        "offset_fin": fin,
        "etapa_mencionada": "proyecto_radicado",
        "rol_mencion": "monitoreo",
        "forma_cita_original": "the pension reform bill",
    }
    validas, informe = validar_menciones(texto, [mencion], mencion["doc_id"])
    assert len(validas) == 1
    assert validas[0]["verificada_offset"] is True
    assert informe["rechazadas_enum"] == 0
    assert informe["rechazadas_cita"] == 0


def test_validar_menciones_rechaza_y_registra(ruta_corpus_txt):
    texto = ruta_corpus_txt.read_text(encoding="utf-8", errors="replace")
    mala_enum = {
        "mencion_id": "M-x-1", "doc_id": "BM-CO-P180566-2023",
        "cita_verbatim": "Law 2294 of 2023", "offset_inicio": 0,
        "offset_fin": 17, "etapa_mencionada": "sancionada",
        "rol_mencion": "evidencia_textual",
    }
    mala_cita = {
        "mencion_id": "M-x-2", "doc_id": "BM-CO-P180566-2023",
        "cita_verbatim": "una cita que no está en ningún lado del documento",
        "offset_inicio": 0, "offset_fin": 10, "etapa_mencionada": "nombrada",
        "rol_mencion": "riesgo",
    }
    validas, informe = validar_menciones(
        texto, [mala_enum, mala_cita], "BM-CO-P180566-2023"
    )
    assert len(validas) == 0
    assert informe["rechazadas_enum"] == 1  # registrada, no «rescatada» (B12)
    assert informe["rechazadas_cita"] == 1
