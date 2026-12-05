# Rastreo de la interferencia del BM en Colombia y LATAM

Pipeline v2 para responder la pregunta genealógica del proyecto:

> **¿Desde cuándo y con qué intensidad nombra el Banco Mundial lo que
> después se volvió ley colombiana?**

No es «¿qué leyes cita el BM?» sino la traza temporal de la pre-emergencia:
la misma entidad en su forma telegráfica (2019: «pension reform» como
preocupación), su forma radicada (2023) y su forma materializada y revertida
(2025: «court reversals of parts of the 2022 tax reform»).

Reescritura total del repo (v1 = SEIP). El diseño de la v2 está en
`/workspace/revision_seip/INFORME_REVISION.md` (5 piezas) y el modelo de
datos en `schema/esquema_entidades.json`.

---

## Estado honesto del dataset

- **Las cifras del README v1 (1.179 registros, «+38 docs históricos
  2002-2017») NO son reproducibles**: `data/processed/` estaba gitignored y
  ni el CSV ni los 38 documentos existen en el repositorio (verificado con
  `git ls-files`). Se declaran no reproducibles y **se regeneran** con este
  pipeline (decisión D6). Ninguna cifra de este README debe citarse sin
  haber corrido la v2.
- **El corpus actual**: 16 PAD de DPF/DPL de Colombia 2019-2025 (5,6M chars,
  txt con artefactos de OCR) + 1 Loan Agreement de 1949 (prueba de la ruta
  cosecha+OCR hacia atrás, decisión D3). Marcas del manifiesto (D4):
  - `2022 Green and Resilient…` y `2022 2 Green and Resilient…` son la misma
    operación (Report 176312-CO, dos capturas con hashes distintos) →
    marcadas `es_duplicado`, excluidas de agregados de condicionalidad,
    **conservadas como evidencia**.
  - PROMISE (PAD4613, PforR) evalúa Program Action Results, no prior actions
    → `tipo_documento=pad_pforr`, excluida de agregados de condicionalidad.
- Corpus útil para condicionalidad: **13 DPF/DPL únicos**.

---

## Arquitectura v2 (F1 completa; F2/F3 documentadas, no implementadas)

```
data/raw/<serie>/            corpus fuente (evidencia, versionado)
        │
        ▼
scripts/manifiesto.py        → data/manifest/corpus.json
        │                     sha256, fecha del Report interno (no la de
        │                     descarga), doc_id BM-CO-<op>-<año>, duplicado
        │                     e intruso PforR marcados (D4)
        ▼
scripts/cosechar.py          archivo del BM (WDS API v3) → PDF+TXT+sidecar
        │                     genérica: país/docty/año son parámetros (D3),
        │                     soporta 1949-2026, reanuda, pausa de cortesía
        ▼
scripts/ocr.py               PDF escaneado → txt con tesseract LOCAL
        │                     (rasteriza con pdftoppm a 300 dpi; el txt de la
        │                     API para docs viejos viene vacío)
        ▼
scripts/extractor_v2.py      F1: langextract ≥1.7.2 (provider OpenAI-compat)
        │                     modelo deepseek-flash, thinking DESACTIVADO,
        │                     response_format json_object, chunks por
        │                     límites de párrafo (~180k chars) con UN
        │                     párrafo de overlap, asyncio ~8 docs en vuelo,
        │                     JSON por documento SOBRESCRIBIENDO
        ▼                     (nunca append)
scripts/canonicalizador.py   regex de taxonomia §4 → id_canonico
        │                     (CO-LEY-2294-2023, CO-SENT-C-461-2008…),
        │                     clústeres CO-REF-{tema} para lo pre-emergente
        │                     (D1), anti-embudo PND↔ley y C- por identificador
        ▼
scripts/validadores.py       whitelist de enums (esquema), verificación
        │                     verbatim de la cita contra la fuente entre
        │                     offsets (tolerancia a espacios), dedup por
        │                     (doc_id, offset) e (doc_id, instrumento)
        ▼
scripts/consolidador.py      → data/processed/menciones_maestro.csv
                              utf-8-sig, SOBRESCRIBIENDO (idempotente) +
                              instrumentos.csv (primera/última vez)
```

**F2 (inventario por ley, no implementada — diseño aprobado):** orquestador
que empaqueta cada instrumento materializado con todas sus menciones F1 y
lanza subagentes en lotes (asyncio, escala por TODOS los instrumentos, no
hardcodea las 4-6 reformas estructurales — decisión D7), con auditoría del
agente superior contra fuentes y `estado_verificacion` por evento.

**F3 (rastreo retroactivo en OpenNotebook, no implementada — decisión D5):**
se hará **vía API REST** de Open Notebook (lfnovo) montado en Docker en el
host, con **deepseek-flash como LLM** y un proveedor de embeddings aparte
(Ollama local `nomic-embed-text` recomendado). Importación: `POST
/api/sources` con título portador de fecha ISO («2023-05-25 · Equitable and
Green Path DPF»), menciones F1/F2 como `POST /api/notes`; consultas de rastreo
vía `/api/search/ask` sobre fuentes fechadas. Documentación: docs del repo
oficial (api-reference.md). Sin embeddings propios → proveedor externo
obligatorio.

---

## Cómo correrlo (Fedora)

```bash
# 1. entorno
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. dependencias del sistema para OCR (una vez)
sudo dnf install tesseract poppler-utils

# 3. manifiesto del corpus (determinista, sin red)
python scripts/manifiesto.py

# 4. tests deterministas (sin API, sin red) — deben ir en verde
python -m pytest tests/ -q

# 5. smoke test de la API de DeepSeek (30 s, EN EL HOST con tu key)
export DEEPSEEK_API_KEY="sk-…"
python tools/smoke_test_deepseek.py      # T0-T4; decide json_object vs json_schema

# 6. extracción F1 (EN EL HOST con key; <$1 por pasada completa off-peak)
python scripts/extractor_v2.py           # todo el manifiesto
python scripts/extractor_v2.py --solo-nuevos   # reanuda tras una interrupción

# 7. CSV maestro (idempotente)
python scripts/consolidador.py

# cosecha (opcional, expande el corpus hacia atrás — D3)
python scripts/cosechar.py --pais Colombia --docty "Loan Agreement" --desde 1949
python scripts/ocr.py data/raw/world_bank/<pdf-descargado>.pdf
```

Corre el pipeline de mañana bogotana (08:00-12:00) o fines de semana:
off-peak de DeepSeek es todo lo que no sea 20:00-23:00 y 01:00-05:00 de
Bogotá entre semana.

---

## Reglas del repo

- **Regla de oro (heredada de v1):** no cambiar la taxonomía de instrumentos
  sin actualizar los few-shots de `config/prompts_v2.py`. Los tests validan
  que cada few-shot siga siendo verbatim-consistente.
- **Idempotencia:** todo artefacto se sobrescribe; nada se escribe en
  append. Re-ejecutar el pipeline nunca duplica registros.
- **El modelo copia; el código canoniza:** la cita es verbatim y la
  canonización (regex) es determinista. Nada de «rescates» heurísticos de
  salida del modelo: lo que el validador rechaza queda registrado en el
  informe de validación del JSON.
- **Sin key en repositorios:** el extractor se niega a correr sin
  `DEEPSEEK_API_KEY`; los tests de pytest son 100 % deterministas (el
  extractor se prueba con un cliente falso inyectado).
- **data/raw es evidencia:** no se edita a mano; se cosecha (cosechar.py) y
  el manifiesto la documenta.

## Estructura

```
config/prompts_v2.py       prompt y few-shots F1 (importable sin langextract)
schema/esquema_entidades.json   modelo de datos (JSON Schema 2020-12)
scripts/                   manifiesto · cosechar · ocr · extractor_v2 ·
                           canonicalizador · validadores · consolidador
tests/                     pytest determinista (83 tests, sin API ni red)
tools/                     smoke_test_deepseek.py + smoke_test.sh (host)
data/raw/world_bank/       corpus fuente (evidencia, versionado)
data/manifest/corpus.json  manifiesto datado del corpus (versionado)
data/processed/             artefactos del pipeline (gitignored)
```
