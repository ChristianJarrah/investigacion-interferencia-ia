#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extractor v2 (F1) — menciones de instrumentos con etapa, rol y offsets.

Reescritura total de scripts/extractor.py. Correcciones de diseño según
INFORME_REVISION.md (§2.6, Pieza 5 F1) y decisiones de Christian (D1):

  - Modelo: ``deepseek-flash`` vía provider OpenAI-compatible de langextract
    (≥1.7.2), base_url https://api.deepseek.com (sin /v1 legacy, bug B13),
    thinking DESACTIVADO (extra_body) y ``response_format json_object``.
    La salida estructurada estricta (json_schema) queda condicionada al
    smoke test T2 del host (INFORME §2.2): la base es json_object +
    validación determinista en Python.
  - Chunking: límites de PÁRRAFO (~150-200k chars, no 20k fijos, bug B5) con
    UN PÁRRAFO DE OVERLAP entre cortes consecutivos.
  - Salida: Mencion[] conforme a schema/esquema_entidades.json; JSON por
    documento, SOBRESCRIBIENDO (idempotente, bug B14). El CSV solo lo escribe
    scripts/consolidador.py. NUNCA mode='a' (bug B1, el mortal).
  - D1 (Christian): se extraen TAMBIÉN las menciones sin número — la
    pre-emergencia (etapas 0-1) es el corazón del proyecto, no ruido.
  - Concurrencia moderada: asyncio, ~8 documentos en vuelo.
  - Config del modelo UNA VEZ, no por documento (bug B9).
  - Sin «rescates» heurísticos desde mensajes de error (bugs B8, B12): lo que
    el validador rechaza queda registrado en el informe de validación del JSON.

La llamada a langextract está aislada en ``llamar_extract`` para que los
tests la sustituyan por un cliente falso (tests/test_extractor_mock.py) — en
el sandbox NO hay API key y este script NO llama a la API: corre Christian en
el host con DEEPSEEK_API_KEY exportada (tools/smoke_test_deepseek.py primero).

Uso (Fedora, host con key):
    source .venv/bin/activate
    python scripts/extractor_v2.py                       # todo el corpus del manifiesto
    python scripts/extractor_v2.py --doc-id BM-CO-P180033-2022
    python scripts/extractor_v2.py --solo-nuevos        # reanuda (salta los ya extraídos)
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from config import prompts_v2  # noqa: E402  (sin acoplamiento a langextract)

from canonicalizador import canonizar  # noqa: E402
from validadores import validar_menciones  # noqa: E402

# ─────────────────────────────────────────────────────────────────────────────
# Configuración del modelo (UNA vez; bug B9)
# ─────────────────────────────────────────────────────────────────────────────

MODELO_ID = "deepseek-flash"
BASE_URL = "https://api.deepseek.com"
CONCURRENCIA_DOCUMENTOS = 8
CHUNK_MAX_CHARS = 180_000  # ~45k tokens: 3-4 llamadas por PAD, no 25 (§2.6)
CONTEXT_WINDOW_CHARS = 500_000  # margen para que langextract NO re-divida el chunk


@dataclass
class ConfigExtraccion:
    """Todo lo que necesita una llamada de extracción (inyectable en tests)."""

    prompt: str = prompts_v2.PROMPT_EXTRACCION_V2
    ejemplos: list = field(default_factory=list)  # ExampleData de langextract
    modelo_id: str = MODELO_ID
    base_url: str = BASE_URL
    api_key: str = ""
    chunk_max_chars: int = CHUNK_MAX_CHARS
    context_window_chars: int = CONTEXT_WINDOW_CHARS
    modelo: object | None = None  # instancia langextract; se construye lazy


# ─────────────────────────────────────────────────────────────────────────────
# Chunking por límites de párrafo con overlap (bug B5)
# ─────────────────────────────────────────────────────────────────────────────

RE_PARRAFO = re.compile(r"\n[ \t]*\n+")


@dataclass
class Chunk:
    offset_inicio: int
    texto: str


def dividir_en_chunks(
    texto: str, max_chars: int = CHUNK_MAX_CHARS, overlap: int = 1
) -> list[Chunk]:
    """Divide el texto en cortes que respetan límites de párrafo.

    - Un corte nunca parte un párrafo por la mitad: si el siguiente párrafo
      no cabe, se cierra el corte y el párrafo abre el siguiente.
    - ``overlap`` = número de PÁRRAFOS del final que se repiten al inicio del
      corte siguiente (default 1): las menciones fronterizas se capturan en
      ambos cortes y el dedup del validador deja una sola.
    - Un párrafo gigante (> max_chars) se parte por líneas; si una línea
      también lo excede, se corta duro (última referencia).
    """
    if len(texto) <= max_chars:
        return [Chunk(0, texto)]

    # (inicio, fin) de cada párrafo, con sus separadores intactos
    parrafos: list[tuple[int, int]] = []
    pos = 0
    for bloque in RE_PARRAFO.split(texto):
        if not bloque:
            continue
        ini = texto.find(bloque, pos)
        parrafos.append((ini, ini + len(bloque)))
        pos = ini + len(bloque)

    chunks: list[Chunk] = []
    actual: list[tuple[int, int]] = []
    largo_actual = 0

    def cerrar():
        nonlocal actual, largo_actual
        if not actual:
            return
        inicio = actual[0][0]
        fin = actual[-1][1]
        chunks.append(Chunk(inicio, texto[inicio:fin]))
        # El siguiente corte arranca con los últimos `overlap` párrafos
        cola = actual[-overlap:] if overlap > 0 else []
        actual = list(cola)
        largo_actual = sum(f - i for i, f in cola)

    for ini, fin in parrafos:
        largo = fin - ini
        if largo > max_chars:
            # Párrafo gigante: se parte por líneas dentro de su propio corte
            cerrar()
            lineas = texto[ini:fin].splitlines(keepends=True)
            trozo_ini = ini
            trozo_largo = 0
            for linea in lineas:
                if trozo_largo + len(linea) > max_chars and trozo_largo > 0:
                    chunks.append(Chunk(trozo_ini, texto[trozo_ini:trozo_ini + trozo_largo]))
                    trozo_ini += trozo_largo
                    trozo_largo = 0
                trozo_largo += len(linea)
            chunks.append(Chunk(trozo_ini, texto[trozo_ini:trozo_ini + trozo_largo]))
            actual = []
            largo_actual = 0
            continue
        # El largo del corte incluye los separadores entre párrafos (los \n\n
        # que RE_PARRAFO consume), para no pasarse de max_chars de verdad.
        if actual:
            gap = ini - actual[-1][1]
            largo_total = largo_actual + gap + largo
        else:
            gap = 0
            largo_total = largo
        if largo_total > max_chars and actual:
            cerrar()
            gap = ini - actual[-1][1]
            # cuenta también el párrafo que provocó el cierre en el corte nuevo
            largo_actual = sum(f - i for i, f in actual) + gap + largo
        else:
            largo_actual = largo_total
        actual.append((ini, fin))
    if actual:
        chunks.append(Chunk(actual[0][0], texto[actual[0][0]:actual[-1][1]]))

    return _fusionar_gaps(chunks, max_chars, texto)


def _fusionar_gaps(chunks: list[Chunk], max_chars: int, texto: str) -> list[Chunk]:
    """Fusiona cortes contiguos y pequeños (los que deja el corte duro de
    párrafos gigantes), reconstruyendo el separador original entre ambos.

    No fusiona cortes con overlap (gap negativo: el siguiente empieza DENTRO
    del anterior) ni fusiones que excedan max_chars.
    """
    fusionados: list[Chunk] = []
    for ch in chunks:
        if not ch.texto.strip():
            continue
        if fusionados:
            previo = fusionados[-1]
            gap = ch.offset_inicio - (previo.offset_inicio + len(previo.texto))
            if 0 <= gap and len(previo.texto) + gap + len(ch.texto) <= max_chars:
                fusionados[-1] = Chunk(
                    previo.offset_inicio,
                    texto[previo.offset_inicio : ch.offset_inicio + len(ch.texto)],
                )
                continue
        fusionados.append(ch)
    return fusionados


# ─────────────────────────────────────────────────────────────────────────────
# Modelo DeepSeek sobre langextract (provider OpenAI-compatible)
# ─────────────────────────────────────────────────────────────────────────────

def construir_ejemplos():
    """FEW_SHOTS_V2 (dicts puros) → ExampleData de langextract con offsets.

    La cita de cada few-shot se localiza verbatim en su propio texto: los
    offsets del ejemplo enseñan al modelo a devolver char_interval reales
    (prompts_v2.validar_consistencia_few_shots() garantiza que la cita existe).
    """
    from langextract.core.data import ExampleData, Extraction, CharInterval

    ejemplos = []
    for shot in prompts_v2.FEW_SHOTS_V2:
        extracciones = []
        for ext in shot["extracciones"]:
            ini = shot["texto"].find(ext["cita"])
            if ini < 0:
                raise ValueError(
                    f"few-shot inconsistente: {ext['cita']!r} no está verbatim en su texto"
                )
            extracciones.append(
                Extraction(
                    extraction_class=prompts_v2.CLASE_EXTRACCION,
                    extraction_text=ext["cita"],
                    char_interval=CharInterval(start_pos=ini, end_pos=ini + len(ext["cita"])),
                    attributes=ext["atributos"],
                )
            )
        ejemplos.append(ExampleData(text=shot["texto"], extractions=extracciones))
    return ejemplos


def construir_modelo(config: ConfigExtraccion):
    """Instancia deepseek-flash vía langextract, thinking DESACTIVADO.

    langextract ≥1.7.2 no reenvía ``extra_body`` en sus kwargs permitidos, así
    que heredamos de OpenAILanguageModel e inyectamos ``extra_body={'thinking':
    {'type':'disabled'}}`` en la construcción de parámetros (INFORME §2.1:
    thinking viene ACTIVADO por defecto y hay que desactivarlo explícitamente).

    ``format_type=JSON`` produce ``response_format={'type':'json_object'}``
    en cada llamada — la base de F1 (json_schema queda condicionado al smoke
    test T2 del host).
    """
    from langextract.core.data import FormatType
    from langextract.providers.openai import OpenAILanguageModel

    class ModeloDeepSeek(OpenAILanguageModel):
        def _build_chat_completions_params(self, prompt, config_llamada):
            params = super()._build_chat_completions_params(prompt, config_llamada)
            params["extra_body"] = {"thinking": {"type": "disabled"}}
            return params

    return ModeloDeepSeek(
        model_id=config.modelo_id,
        api_key=config.api_key,
        base_url=config.base_url,
        format_type=FormatType.JSON,
    )


def llamar_extract(texto: str, config: ConfigExtraccion) -> list:
    """UNA llamada de extracción sobre un chunk. Aislada para tests con mock.

    Devuelve la lista de extracciones de langextract (objetos Extraction con
    extraction_class/extraction_text/char_interval/attributes). Los tests
    sustituyen esta función por una que devuelve respuestas falsas — el resto
    del pipeline (mapeo, canonización, validación, dedup, escritura) es lo que
    se prueba de verdad.
    """
    import langextract as lx

    if getattr(config, "modelo", None) is None:
        config.modelo = construir_modelo(config)

    anotado = lx.extract(
        text_or_documents=texto,
        prompt_description=config.prompt,
        examples=config.ejemplos,
        model=config.modelo,
        use_schema_constraints=False,  # DeepSeek: json_object + validación Python
        max_workers=4,
        context_window_chars=config.context_window_chars,
    )
    return list(anotado.extractions)


# ─────────────────────────────────────────────────────────────────────────────
# Mapeo Extraction → Mencion (esquema_entidades.json)
# ─────────────────────────────────────────────────────────────────────────────

def extraccion_a_mencion(ext, doc_id: str, offset_chunk: int, indice: int) -> dict:
    """langextract.Extraction → dict Mencion con offsets ABSOLUTOS."""
    cita = (ext.extraction_text or "").strip()
    atributos = dict(ext.attributes or {})
    inicio = fin = None
    if ext.char_interval is not None:
        inicio = offset_chunk + (ext.char_interval.start_pos or 0)
        fin = offset_chunk + (ext.char_interval.end_pos or 0)
    else:  # el validador corrige con la posición real de la cita
        inicio, fin = 0, 0
    confianza = atributos.get("confianza_extraccion")
    try:
        confianza = float(confianza) if confianza is not None else None
    except (TypeError, ValueError):
        confianza = None
    return {
        "mencion_id": f"M-{doc_id.lower()}-{indice:04d}",
        "doc_id": doc_id,
        "instrumento_id": None,
        "cluster_ref_id": None,
        "cita_verbatim": cita,
        "offset_inicio": inicio if inicio is not None else 0,
        "offset_fin": fin if fin is not None else 0,
        "etapa_mencionada": atributos.get("etapa_mencionada"),
        "rol_mencion": atributos.get("rol_mencion"),
        "forma_cita_original": atributos.get("forma_cita_original") or cita,
        "confianza_extraccion": confianza,
        "verificada_offset": False,
    }


def canonizar_mencion(mencion: dict) -> dict:
    """Adjunta el id canónico / clúster resuelto por el canonicalizador."""
    canon = canonizar(mencion.get("forma_cita_original") or mencion["cita_verbatim"])
    if canon is None:
        mencion["instrumento_id"] = None
        mencion["cluster_ref_id"] = None
        mencion["es_preocupacion"] = (
            mencion.get("etapa_mencionada") in ("preocupacion", "nombrada")
        )
        return mencion
    mencion["instrumento_id"] = canon.instrumento_id
    mencion["cluster_ref_id"] = canon.cluster_ref_id
    mencion["rama"] = canon.rama
    mencion["tipo_instrumento"] = canon.tipo
    mencion["es_preocupacion"] = canon.es_cluster_pre_emergente
    return mencion


# ─────────────────────────────────────────────────────────────────────────────
# Pipeline por documento (idempotente, JSON overwrite)
# ─────────────────────────────────────────────────────────────────────────────

def procesar_documento(
    texto: str,
    doc: dict,
    config: ConfigExtraccion,
    cliente_extract=llamar_extract,
) -> dict:
    """Chunk → extract → map → canonizar → validar → dedup. Devuelve el JSON.

    ``cliente_extract`` se inyecta: en producción es ``llamar_extract`` (API
    real); en tests es un cliente falso que devuelve respuestas JSON fijas.
    La escritura del JSON (overwrite) la hace ``guardar_menciones``.
    """
    chunks = dividir_en_chunks(texto, max_chars=config.chunk_max_chars)
    menciones: list[dict] = []
    errores_chunks = 0

    for chunk in chunks:
        try:
            extracciones = cliente_extract(chunk.texto, config)
        except Exception as exc:  # sin «rescate» (B8): se registra y sigue
            errores_chunks += 1
            print(f"  chunk {chunk.offset_inicio}: ERROR de extracción: {exc}", file=sys.stderr)
            continue
        for ext in extracciones:
            if getattr(ext, "extraction_class", None) != prompts_v2.CLASE_EXTRACCION:
                continue
            menciones.append(
                extraccion_a_mencion(ext, doc["doc_id"], chunk.offset_inicio, len(menciones) + 1)
            )

    # Canonización determinista (el modelo copia; el código canoniza)
    menciones = [canonizar_mencion(m) for m in menciones]

    # Validación determinista: enums + verbatim + dedup (nada de «rescates»)
    validas, informe = validar_menciones(texto, menciones, doc["doc_id"])

    resultado = {
        "doc_id": doc["doc_id"],
        "titulo": doc.get("titulo"),
        "fecha_documento": doc.get("fecha_documento"),
        "tipo_documento": doc.get("tipo_documento"),
        "excluido_condicionalidad": doc.get("excluido_condicionalidad", False),
        "num_chunks": len(chunks),
        "errores_chunks": errores_chunks,
        "informe_validacion": informe,
        "menciones": validas,
    }
    return resultado


def guardar_menciones(resultado: dict, out_dir: Path) -> Path:
    """Escribe el JSON del documento SOBRESCRIBIENDO. Jamás append (bug B1)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    ruta = out_dir / f"{resultado['doc_id']}.json"
    with open(ruta, "w", encoding="utf-8") as fh:
        json.dump(resultado, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return ruta


async def correr(
    corpus_path: Path,
    raw_dir: Path,
    out_dir: Path,
    config: ConfigExtraccion,
    doc_id_filtro: str | None = None,
    solo_nuevos: bool = False,
    limite: int | None = None,
    cliente_extract=llamar_extract,
) -> int:
    """Orquesta documentos con asyncio (~8 en vuelo). Devuelve procesados."""
    with open(corpus_path, "r", encoding="utf-8") as fh:
        corpus = json.load(fh)

    documentos = corpus.get("documentos", [])
    if doc_id_filtro:
        documentos = [d for d in documentos if d["doc_id"] == doc_id_filtro]
    if solo_nuevos:
        documentos = [d for d in documentos if not (out_dir / f"{d['doc_id']}.json").exists()]
    if limite:
        documentos = documentos[:limite]

    semaforo = asyncio.Semaphore(CONCURRENCIA_DOCUMENTOS)
    contador = {"ok": 0, "error": 0}

    async def tarea(doc: dict) -> None:
        async with semaforo:
            ruta_txt = raw_dir / doc["ruta_relativa"]
            try:
                from texto import leer_texto
                texto, _enc = leer_texto(ruta_txt)  # encoding VERIFICADO, nunca a ciegas
            except OSError as exc:
                print(f"✗ {doc['doc_id']}: no se pudo leer {ruta_txt}: {exc}", file=sys.stderr)
                contador["error"] += 1
                return
            try:
                resultado = await asyncio.to_thread(
                    procesar_documento, texto, doc, config, cliente_extract
                )
                ruta = await asyncio.to_thread(guardar_menciones, resultado, out_dir)
            except Exception as exc:
                print(f"✗ {doc['doc_id']}: {exc}", file=sys.stderr)
                contador["error"] += 1
                return
            informe = resultado["informe_validacion"]
            print(
                f"✓ {doc['doc_id']}: {len(resultado['menciones'])} menciones "
                f"({informe['rechazadas_enum']} enum, {informe['rechazadas_cita']} cita, "
                f"{informe['duplicadas']} dup) → {ruta.name}"
            )
            contador["ok"] += 1

    await asyncio.gather(*(tarea(d) for d in documentos))
    print(f"\nDocumentos procesados: {contador['ok']}  errores: {contador['error']}")
    return contador["ok"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--corpus", default="data/manifest/corpus.json", type=Path)
    parser.add_argument("--raw-dir", default="data/raw", type=Path)
    parser.add_argument("--out-dir", default="data/processed/extracciones", type=Path)
    parser.add_argument("--doc-id", default=None, help="Procesar un solo doc_id")
    parser.add_argument("--limit", type=int, default=None, help="Máximo de documentos")
    parser.add_argument("--solo-nuevos", action="store_true", help="Reanudar: saltar los ya extraídos")
    parser.add_argument("--chunk-max-chars", type=int, default=CHUNK_MAX_CHARS)
    args = parser.parse_args(argv)

    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key:
        print(
            "ERROR: falta DEEPSEEK_API_KEY. Este pipeline NO corre sin key:\n"
            "  1. Corre antes tools/smoke_test_deepseek.py en el host (30 s).\n"
            "  2. export DEEPSEEK_API_KEY=...\n"
            "  3. python scripts/extractor_v2.py\n"
            "El sandbox no lleva key por diseño; los tests deterministas "
            "(tests/test_extractor_mock.py) validan el pipeline con cliente falso.",
            file=sys.stderr,
        )
        return 2

    config = ConfigExtraccion(api_key=api_key, chunk_max_chars=args.chunk_max_chars)
    config.ejemplos = construir_ejemplos()

    n = asyncio.run(
        correr(
            args.corpus,
            args.raw_dir,
            args.out_dir,
            config,
            doc_id_filtro=args.doc_id,
            solo_nuevos=args.solo_nuevos,
            limite=args.limit,
        )
    )
    print(
        "\nSiguiente paso: python scripts/consolidador.py "
        "--extracciones data/processed/extracciones --corpus data/manifest/corpus.json"
    )
    return 0 if n > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
