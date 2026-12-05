# -*- coding: utf-8 -*-
"""Fixtures: importar módulos de scripts/ y config/ sin instalar nada.

Los tests son 100 % deterministas: SIN API, SIN red, SIN langextract en el
camino crítico (el extractor se prueba con un cliente falso inyectado).
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
for ruta in (RAIZ, RAIZ / "scripts"):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))

CORPUS_RAW = RAIZ / "data" / "raw" / "world_bank"
CORPUS_JSON = RAIZ / "data" / "manifest" / "corpus.json"

import pytest  # noqa: E402


@pytest.fixture(scope="session")
def ruta_corpus_txt() -> Path:
    """Un txt REAL del corpus para tests de verbatim con offsets verdaderos."""
    ruta = (
        CORPUS_RAW
        / "2023 Equitable and Green Path Development Policy Financing (English).txt"
    )
    if not ruta.exists():  # tolerancia si el corpus crece
        ruta = sorted(CORPUS_RAW.glob("*.txt"))[0]
    return ruta
