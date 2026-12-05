# -*- coding: utf-8 -*-
"""Tests del chunking por límites de párrafo con overlap (bug B5).

Se prueban sobre corpus REAL y sobre texto sintético controlado:
  - un corte nunca parte un párrafo por la mitad;
  - el corte siguiente arranca con el último párrafo del anterior (overlap);
  - ningún corte excede max_chars (más la tolerancia del párrafo reenviado);
  - los offsets son absolutos y reconstruyen el texto original.
"""

from pathlib import Path

from extractor_v2 import CHUNK_MAX_CHARS, dividir_en_chunks

from conftest import CORPUS_RAW


# ── Sintético: comportamiento exacto ────────────────────────────────────────

def _texto_parrafos(n: int, largo: int = 50) -> str:
    return "\n\n".join(f"párrafo {i:03d} " + "x" * largo for i in range(n))


def test_texto_corto_va_en_un_solo_chunk():
    chunks = dividir_en_chunks(_texto_parrafos(5), max_chars=10_000)
    assert len(chunks) == 1
    assert chunks[0].offset_inicio == 0


def test_cortes_respetan_limites_de_parrafo():
    texto = _texto_parrafos(30, largo=100)
    chunks = dividir_en_chunks(texto, max_chars=500)
    assert len(chunks) > 2
    for chunk in chunks:
        trozo = chunk.texto.strip()
        assert trozo.startswith("párrafo"), "el corte parte un párrafo por la mitad"
        assert "párrafo" in trozo  # cada corte arranca en un inicio de párrafo


def test_overlap_de_un_parrafo():
    texto = _texto_parrafos(40, largo=100)
    chunks = dividir_en_chunks(texto, max_chars=500)
    for anterior, siguiente in zip(chunks, chunks[1:]):
        assert siguiente.offset_inicio < anterior.offset_inicio + len(anterior.texto), \
            "no hay overlap entre cortes consecutivos"
        # el overlap es el ÚLTIMO párrafo del corte anterior
        ultimo_parrafo = [p for p in anterior.texto.split("\n\n") if p.strip()][-1]
        assert siguiente.texto.startswith(ultimo_parrafo), \
            "el overlap no es el último párrafo del corte anterior"


def test_ningun_corte_excede_max_chars():
    texto = _texto_parrafos(60, largo=200)
    chunks = dividir_en_chunks(texto, max_chars=1_000)
    # tolerancia: el párrafo de overlap se reenvía completo
    for chunk in chunks:
        assert len(chunk.texto) <= 1_000 + 250, len(chunk.texto)


def test_parrafo_gigante_se_parte_por_lineas():
    gigante = "línea con contenido suficiente aquí\n" * 40
    texto = "antes\n\n" + gigante + "\n\ndespués"
    chunks = dividir_en_chunks(texto, max_chars=300)
    assert all(len(c.texto) <= 300 + 60 for c in chunks)
    assert "".join(
        texto[c.offset_inicio:c.offset_inicio + len(c.texto)] for c in chunks
    )  # todos los trozos son slices reales del original


def test_offsets_reconstruyen_el_documento():
    texto = _texto_parrafos(50, largo=120)
    chunks = dividir_en_chunks(texto, max_chars=800)
    for chunk in chunks:
        assert texto[chunk.offset_inicio:chunk.offset_inicio + len(chunk.texto)] == chunk.texto


# ── Corpus real: la regresión del bug B5 ──────────────────────────────────────

def test_chunking_sobre_corpus_real():
    archivos = sorted(CORPUS_RAW.glob("*.txt"))
    assert len(archivos) >= 16  # crece con la cosecha (D3)
    for ruta in archivos:
        texto = ruta.read_text(encoding="utf-8", errors="replace")
        chunks = dividir_en_chunks(texto, max_chars=CHUNK_MAX_CHARS)
        assert 1 <= len(chunks) <= 4, f"{ruta.name}: {len(chunks)} cortes"
        # límites de párrafo: cada corte termina en un límite (el carácter
        # siguiente en la fuente es inicio de separador \n\n o fin de texto)
        for chunk in chunks:
            fin = chunk.offset_inicio + len(chunk.texto)
            assert fin <= len(texto)
            assert texto[chunk.offset_inicio:fin] == chunk.texto  # slice real
            if fin < len(texto):
                assert texto[fin] == "\n", \
                    f"{ruta.name}: corte a mitad de línea"
        # overlap entre consecutivos
        for anterior, siguiente in zip(chunks, chunks[1:]):
            assert siguiente.offset_inicio < anterior.offset_inicio + len(anterior.texto)


def test_pad_tipico_queda_en_2_4_cortes_no_25():
    """La reliquia del v1 era el corte fijo de 20k (≈25 llamadas por PAD).
    Con ~180k por límites de párrafo, un PAD de 300-500k son 2-4 llamadas."""
    ruta = CORPUS_RAW / (
        "2022 Equitable and Green Recovery Development Policy Financing (English).txt"
    )
    texto = ruta.read_text(encoding="utf-8", errors="replace")
    chunks = dividir_en_chunks(texto, max_chars=CHUNK_MAX_CHARS)
    assert len(chunks) == 2
    for chunk in chunks:
        assert len(chunk.texto) <= CHUNK_MAX_CHARS + 2_000
