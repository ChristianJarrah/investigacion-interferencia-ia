# -*- coding: utf-8 -*-
"""Tests del extractor v2 CON CLIENTE FALSO (sin API, sin key, sin red).

El único punto de contacto con la API es ``llamar_extract``; aquí se sustituye
por un cliente falso que devuelve extracciones con offsets REALES calculados
sobre el chunk. Se prueba de verdad todo lo demás: mapeo a Mencion, offsets
absolutos, canonización, validación verbatim, dedup por overlap, escritura
idempotente (overwrite, jamás append) y consistencia de los few-shots.
"""

import dataclasses
import json
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import RAIZ

from config import prompts_v2  # config/prompts_v2.py — SIN langextract
from extractor_v2 import (
    ConfigExtraccion,
    canonizar_mencion,
    dividir_en_chunks,
    extraccion_a_mencion,
    guardar_menciones,
    procesar_documento,
)


# ── El módulo de prompts NO acopla a langextract (bug B15) ───────────────────

def test_prompts_importables_sin_langextract():
    """Un intérprete nuevo, con langextract bloqueado, debe poder importar
    config/prompts_v2 (regresión del bug B15)."""
    codigo = (
        "import sys; sys.modules['langextract'] = None\n"
        "sys.path.insert(0, r'%s')\n"
        "from config import prompts_v2\n"
        "print('OK', len(prompts_v2.FEW_SHOTS_V2))\n" % RAIZ
    )
    resultado = subprocess.run(
        [sys.executable, "-c", codigo], capture_output=True, text=True
    )
    assert resultado.returncode == 0, resultado.stderr
    assert resultado.stdout.startswith("OK")


def test_few_shots_consistentes():
    """Cada cita de los few-shots existe verbatim en su propio texto: un
    few-shot inconsistente enseña al modelo a alucinar."""
    assert prompts_v2.validar_consistencia_few_shots() == []


def test_few_shots_cubren_los_cinco_patrones_requeridos():
    """(i) Prior Action→as evidenced by, (ii) sin número, (iii) sentencia,
    (iv) CONPES prior action, (v) negativo de preocupación pura."""
    todo = " || ".join(s["texto"] for s in prompts_v2.FEW_SHOTS_V2)
    assert "as evidenced by" in todo
    assert "reform bills" in todo
    assert "C-461" in todo
    assert "CONPES 4023" in todo
    assert "unsustainable" in todo


# ── Cliente falso: extracciones con offsets reales sobre el chunk ─────────────

@dataclasses.dataclass
class CharIntervalFalso:
    start_pos: int
    end_pos: int


@dataclasses.dataclass
class ExtraccionFalsa:
    extraction_class: str
    extraction_text: str
    char_interval: object
    attributes: dict


class ClienteFalso:
    """Sustituye llamar_extract: «encuentra» las frases objetivo en cada chunk
    y las devuelve como extracciones con offsets verdaderos (lo que hace el
    modelo cuando alinea bien) o desplazados (cuando el validador debe
    corregir)."""

    def __init__(self, objetivos: list[dict], desplazar: int = 0):
        self.objetivos = objetivos
        self.desplazar = desplazar
        self.chunks_vistos: list[str] = []

    def __call__(self, texto_chunk: str, config: ConfigExtraccion) -> list:
        self.chunks_vistos.append(texto_chunk)
        extracciones = []
        for objetivo in self.objetivos:
            ini = texto_chunk.find(objetivo["cita"])
            if ini < 0:
                continue
            extracciones.append(
                ExtraccionFalsa(
                    extraction_class="Mencion",
                    extraction_text=objetivo["cita"],
                    char_interval=CharIntervalFalso(
                        ini + self.desplazar, ini + self.desplazar + len(objetivo["cita"])
                    ),
                    attributes=objetivo["atributos"],
                )
            )
        return extracciones


DOC_DE_PRUEBA = {
    "doc_id": "BM-CO-P180566-2023",
    "titulo": "Equitable and Green Path DPF",
    "fecha_documento": "2023-05-16",
    "tipo_documento": "pad_dpf",
    "num_operacion": "P180566",
    "num_reporte": "PGD424",
    "excluido_condicionalidad": False,
}


def objetivos_reales(ruta_txt: Path) -> list[dict]:
    """Objetivo con dos frases REALES del corpus 2023 (identificadas por el
    INFORME): la pre-emergencia de pensiones y la ley materializada."""
    texto = ruta_txt.read_text(encoding="utf-8", errors="replace")
    objetivos = []
    cita_pre = "pension, health, and labor reform bills"
    if cita_pre in texto:
        objetivos.append(
            {
                "cita": cita_pre,
                "atributos": {
                    "forma_cita_original": "the pension reform bill",
                    "etapa_mencionada": "proyecto_radicado",
                    "rol_mencion": "monitoreo",
                },
            }
        )
    for ley in ("Law 2294 of 2023", "Law 1955 of 2019"):
        if ley in texto:
            objetivos.append(
                {
                    "cita": ley,
                    "atributos": {
                        "forma_cita_original": ley,
                        "etapa_mencionada": "sancionada",
                        "rol_mencion": "condicionalidad_cumplida",
                    },
                }
            )
    assert objetivos, "el corpus debe tener al menos una frase objetivo"
    return objetivos


@pytest.fixture()
def ruta_txt_2023() -> Path:
    ruta = (
        RAIZ / "data" / "raw" / "world_bank"
        / "2023 Equitable and Green Path Development Policy Financing (English).txt"
    )
    return ruta


# ── Mapeo y canonización ─────────────────────────────────────────────────────

def test_extraccion_a_mencion_offsets_absolutos():
    ext = ExtraccionFalsa(
        extraction_class="Mencion",
        extraction_text="the pension reform bill",
        char_interval=CharIntervalFalso(10, 32),
        attributes={
            "forma_cita_original": "the pension reform bill",
            "etapa_mencionada": "proyecto_radicado",
            "rol_mencion": "monitoreo",
        },
    )
    mencion = extraccion_a_mencion(ext, "BM-CO-P180566-2023", offset_chunk=1_000, indice=1)
    assert mencion["offset_inicio"] == 1_010
    assert mencion["offset_fin"] == 1_032
    assert mencion["doc_id"] == "BM-CO-P180566-2023"
    assert mencion["mencion_id"].startswith("M-bm-co-p180566-2023-")


def test_mencion_id_conforme_al_esquema():
    ext = ExtraccionFalsa("Mencion", "x", CharIntervalFalso(0, 1), {})
    mencion = extraccion_a_mencion(ext, "BM-CO-P180566-2023", 0, 7)
    import re

    assert re.match(r"^M-[a-z0-9-]+$", mencion["mencion_id"])


def test_canonizar_mencion_adjunta_ids():
    mencion = {
        "forma_cita_original": "Law 2294 of 2023",
        "cita_verbatim": "Law 2294 of 2023",
        "etapa_mencionada": "sancionada",
    }
    canonizar_mencion(mencion)
    assert mencion["instrumento_id"] == "CO-LEY-2294-2023"
    assert mencion["rama"] == "legislativa"


def test_canonizar_mencion_pre_emergente():
    mencion = {
        "forma_cita_original": "the pension reform bill",
        "cita_verbatim": "pension, health, and labor reform bills",
        "etapa_mencionada": "proyecto_radicado",
    }
    canonizar_mencion(mencion)
    assert mencion["instrumento_id"] is None
    assert mencion["cluster_ref_id"] == "CO-REF-pensiones"
    assert mencion["es_preocupacion"] is True


# ── Pipeline completo con el cliente falso sobre corpus real ──────────────────

def test_procesar_documento_pipeline_completo(ruta_txt_2023):
    texto = ruta_txt_2023.read_text(encoding="utf-8", errors="replace")
    cliente = ClienteFalso(objetivos_reales(ruta_txt_2023))
    resultado = procesar_documento(texto, DOC_DE_PRUEBA, ConfigExtraccion(), cliente)

    assert resultado["doc_id"] == DOC_DE_PRUEBA["doc_id"]
    assert resultado["num_chunks"] == len(cliente.chunks_vistos) >= 1
    assert len(resultado["menciones"]) >= 1

    for mencion in resultado["menciones"]:
        # los offsets son absolutos y verificables contra la fuente
        assert mencion["verificada_offset"] is True
        ventana = texto[mencion["offset_inicio"]:mencion["offset_fin"]]
        assert ventana == mencion["cita_verbatim"]
        # canonización adjunta
        assert mencion["instrumento_id"] or mencion["cluster_ref_id"]

    # la pre-emergencia de pensiones está presente (decisión D1)
    clusters = {m["cluster_ref_id"] for m in resultado["menciones"]}
    assert "CO-REF-pensiones" in clusters


def test_dedup_por_overlap_del_chunking(ruta_txt_2023):
    """Una frase en el párrafo de overlap se extrae en DOS cortes: el dedup
    del validador deja UNA mención."""
    texto = ruta_txt_2023.read_text(encoding="utf-8", errors="replace")
    objetivos = objetivos_reales(ruta_txt_2023)
    cliente = ClienteFalso(objetivos)

    config = ConfigExtraccion(chunk_max_chars=40_000)  # fuerza varios cortes
    resultado = procesar_documento(texto, DOC_DE_PRUEBA, config, cliente)

    assert len(cliente.chunks_vistos) > 1, "se esperaban varios cortes"
    ids_por_offset = [
        (m["offset_inicio"], m["offset_fin"]) for m in resultado["menciones"]
    ]
    assert len(ids_por_offset) == len(set(ids_por_offset)), "offsets duplicados"
    # ninguna mención repite el mismo destino con offsets solapados
    por_destino: dict[str, list[tuple[int, int]]] = {}
    for m in resultado["menciones"]:
        destino = m["instrumento_id"] or m["cluster_ref_id"]
        por_destino.setdefault(destino, []).append((m["offset_inicio"], m["offset_fin"]))
    for destino, rangos in por_destino.items():
        rangos.sort()
        for (i1, f1), (i2, f2) in zip(rangos, rangos[1:]):
            assert i2 >= f1, f"{destino}: menciones solapadas tras el dedup"


def test_offsets_del_modelo_desplazados_se_corrigen(ruta_txt_2023):
    """El cliente falso devuelve offsets corridos +3 (como el modelo con OCR):
    el validador los corrige con la posición real de la cita."""
    texto = ruta_txt_2023.read_text(encoding="utf-8", errors="replace")
    cliente = ClienteFalso(objetivos_reales(ruta_txt_2023), desplazar=3)
    resultado = procesar_documento(texto, DOC_DE_PRUEBA, ConfigExtraccion(), cliente)
    assert resultado["menciones"]
    for mencion in resultado["menciones"]:
        assert texto[mencion["offset_inicio"]:mencion["offset_fin"]] == mencion["cita_verbatim"]
    assert resultado["informe_validacion"]["offsets_corregidos"] >= 1


# ── Escritura idempotente: overwrite, JAMÁS append (bug B1) ───────────────────

def test_guardar_menciones_es_overwrite_no_append(ruta_txt_2023, tmp_path):
    texto = ruta_txt_2023.read_text(encoding="utf-8", errors="replace")
    cliente = ClienteFalso(objetivos_reales(ruta_txt_2023))
    config = ConfigExtraccion()

    r1 = procesar_documento(texto, DOC_DE_PRUEBA, config, cliente)
    ruta_1 = guardar_menciones(r1, tmp_path)
    contenido_1 = ruta_1.read_text(encoding="utf-8")

    r2 = procesar_documento(texto, DOC_DE_PRUEBA, config, cliente)
    ruta_2 = guardar_menciones(r2, tmp_path)

    assert ruta_1 == ruta_2
    assert list(tmp_path.glob("*.json")) == [ruta_2]  # un solo archivo
    contenido_2 = ruta_2.read_text(encoding="utf-8")
    assert contenido_1 == contenido_2  # re-ejecutar NO duplica ni altera
    n_menciones = len(json.loads(contenido_2)["menciones"])
    assert n_menciones == len(r1["menciones"])


def test_main_sin_api_key_falla_claramente():
    """Sin DEEPSEEK_API_KEY el CLI se niega (regla: sin key en el sandbox)."""
    codigo = subprocess.run(
        [sys.executable, "scripts/extractor_v2.py"],
        capture_output=True, text=True, cwd=RAIZ,
        env={"PATH": "/usr/bin:/bin"},
    )
    assert codigo.returncode == 2
    assert "DEEPSEEK_API_KEY" in codigo.stderr
