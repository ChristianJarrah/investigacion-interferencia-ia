# CLAUDE.md — guia del agente para este repositorio

Proyecto: **Rastreo de la interferencia del BM en Colombia y LATAM** (v2,
reescritura total del SEIP v1). Christian Jarrah es el dueño; merge a master,
renombrado del repo y toda publicacion requieren su visto bueno. Rama de
trabajo: `v2` (PR #1 abierto hacia master).

## Regla de oro

**No cambiar la taxonomia de instrumentos sin actualizar los few-shots de
`config/prompts_v2.py`.** La taxonomia vive en
`docs/revision/taxonomia_instrumentos.md` (3 ramas + tabla regex §4) y los
enums en `schema/esquema_entidades.json`. Los tests
(`tests/test_extractor_mock.py::test_few_shots_consistentes`) validan la
consistencia verbatim de los few-shots: si la regla se rompe, pytest se pone
en rojo.

## Decisiones vinculantes de Christian

| # | Decision |
|---|---|
| D1 | El extractor extrae TAMBIEN menciones sin numero (pre-emergencia, etapas 0-1) con etapa y rol del BM. Se revierte el criterio de exclusion de v1. |
| D2 | Reescritura total: codigo viejo eliminado; se conserva data/raw (evidencia) y el historial git. |
| D3 | Corpus Colombia tan atras como el archivo del BM permita: la cosecha soporta 1949-2026 y crece. |
| D4 | PROMISE (PforR) y el duplicado (Report 176312-CO, dos hashes) se MARCAN en el manifiesto; excluidos de agregados de condicionalidad, no borrados. |
| D5 | F3 (OpenNotebook) via API REST con deepseek-flash como LLM; solo documentalo, NO implementes. |
| D6 | Las cifras del dataset v1 (1.179 registros, 38 docs 2002-2017) NO son reproducibles (data/processed estaba gitignored): se regeneran. |
| D7 | F2 corre sobre TODOS los instrumentos materializados; el orquestador escala por lotes, no hardcodea 4-6 reformas. |

## Modelo de datos

`schema/esquema_entidades.json` (JSON Schema 2020-12) es la fuente unica de
verdad: Documento (datado), Mencion (cita verbatim + offsets + etapa + rol),
Instrumento (id_canonico + ciclo de vida), AliasCita (primera aparicion),
VinculoPreEmergencia (metodo + gap_meses), EventoLegislativo (F2). Los
validadores leen los enums directamente del esquema: no los dupliques a mano.

Correccion v2 sobre el esquema original: el patron de `instrumento_id` no
admitia su propio ejemplo `CO-SENT-C-461-2008` (los ids de sentencia llevan
prefijo de sala C-/T-/SU-); se corrigio el patron en esta copia del repo.

## Comandos (Fedora — NUNCA PowerShell)

```bash
source .venv/bin/activate
python scripts/manifiesto.py            # manifiesto determinista del corpus
python -m pytest tests/ -q             # 83 tests deterministas, sin API ni red
python scripts/canonicalizador.py "Law 2294 of 2023"   # diagnostico puntual
DEEPSEEK_API_KEY=… python scripts/extractor_v2.py      # F1 (host, con key)
python scripts/consolidador.py         # CSV maestro idempotente
```

Sistema: `sudo dnf install tesseract poppler-utils` (OCR local).

## Bugs de v1 corregidos en v2 (no reintroducir)

- **B1** CSV en `mode='a'` duplicaba registros en cada re-ejecucion → el
  consolidador SOBRESCRIBIE; el extractor escribe JSON por documento
  (overwrite). NUNCA reintroduzcas un append.
- **B2** Modelo `deepseek-v4-flash` retirado → `deepseek-flash` con
  thinking DESACTIVADO via extra_body y base_url `https://api.deepseek.com`
  (sin `/v1` legacy).
- **B3** El prompt viejo descartaba menciones vagas — justo la
  pre-emergencia que el proyecto necesita (revertido, D1).
- **B4** Sin whitelist de enums → `rol_mencion='evidencia_textual'` en el
  17,4 % del dataset v1. Los validadores rechazan y registran todo valor
  fuera de enum.
- **B5** Chunking fijo de 20k sin overlap → limites de parrafo ~180k con un
  parrafo de overlap y dedup.
- **B6** Salida de 4 campos sin metadatos → Mencion completa con doc_id,
  fecha, etapa, rol, offsets.
- **B8/B12** «Rescates» heuristicos de JSON/parseo → eliminados: lo que
  falla se registra en el informe de validacion.
- **B13** base_url con `/v1` legacy → corregido.
- **B14** Sin idempotencia/reanudacion → overwrite + `--solo-nuevos`.
- **B15** Prompts acoplados a langextract → `config/prompts_v2.py` se
  importa sin la libreria (test verificado en interprete nuevo).

## Sin API key en este entorno

No llamar a la API de DeepSeek desde el sandbox. El smoke test real
(`tools/smoke_test_deepseek.py`, 5 pruebas T0-T4) lo corre Christian en el
host con su key; resuelve la pregunta json_object vs json_schema (T2) antes
de la primera pasada grande. Los tests de pytest usan un cliente falso
inyectado en `llamar_extract`.

## Publicacion

Rama `v2` publicada con autorizacion del dueño (PR #1). El merge a master y
el renombre del repo («Rastreo de la interferencia del BM en Colombia y
LATAM») requieren su visto bueno final. Este CLAUDE.md v2 reemplazo al v1
(no confiable: PowerShell, modelo retirado, cifras no reproducibles) con
autorizacion explicita del 2026-12-05; `docs/CLAUDE_v2.md.propuesta` se
retiro al aplicarse.
