# Reporte de reescritura — pipeline v2
## «Rastreo de la interferencia del BM en Colombia y LATAM»

**Fecha:** 5 de diciembre de 2026 · **Rama:** `v2` (local, desde `master`; NADA de push)
**Repo:** `/workspace/investigacion-interferencia-ia` · identidad git fijada como ChristianJarrah (config LOCAL del repo)
**Blueprint:** `INFORME_REVISION.md` (5 piezas) + `taxonomia_instrumentos.md` §4 + `esquema_entidades.json`
**Decisiones aplicadas:** D1-D7 según lo vinculado.

---

## 1. Qué se hizo (resumen ejecutivo)

Reescritura total del pipeline en la rama local `v2` (6 commits, conventional):
el código v1 (extractor.py, extraccion_simplificada.py, config/prompts.py,
portfolio/) se eliminó con `git rm`; se conserva **data/raw** (evidencia, ahora
con el Loan Agreement de 1949 como prueba de cosecha+OCR) y el historial git.
El pipeline v2 completo — manifiesto datado, cosechador genérico del archivo
del BM (1949-2026), OCR local, extractor langextract+deepseek-flash con
pre-emergencia, canonicalizador determinista, validadores, consolidador
idempotente, prompts v2 — está construido, **83 tests deterministas corriendo
en verde en el sandbox** y el **smoke test de cosecha+OCR ejecutado de verdad**
sobre el primer préstamo del BM a Colombia (Loan 0018, 1949).

```
e49292e  (master) v1
50ef43c  feat!: pipeline v2 — manifiesto datado, cosecha del archivo BM (1949+) y OCR local
a446523  feat!: extractor v2 con pre-emergencia — langextract+deepseek-flash (D1)
fa828c4  feat!: canonicalizador, validadores y consolidador idempotente
88fdb1e  test: suite determinista (83 tests) sin API ni red
267f92b  docs: README v2 (Fedora, D6, F2/F3 documentadas) y requirements v2
```

31 archivos cambiados: +6.683 / −629 respecto a master. La eliminación de v1
(quedó dentro del primer commit `feat!` porque el índice ya llevaba el
`git rm`) es visible en el diff de `50ef43c`: −234 (extractor.py), −65
(extraccion_simplificada.py), −94 (portfolio/README.md), −config/prompts.py.

## 2. Árbol nuevo del repo

```
investigacion-interferencia-ia/
├── README.md                    ← v2: arquitectura, Fedora, D6, F2/F3 documentadas
├── CLAUDE.md                    ← ⚠ sigue en v1 (escritura bloqueada en el sandbox; ver §6)
├── docs/CLAUDE_v2.md.propuesta  ← contenido CLAUDE.md v2 listo para aplicar (cp)
├── requirements.txt             ← langextract>=1.7.2, pandas, pypdfium2, pytest
├── .env.example · .gitignore
├── config/
│   └── prompts_v2.py            ← prompt + 6 few-shots (5 patrones F1); sin langextract (B15)
├── schema/
│   └── esquema_entidades.json   ← modelo de datos v2 (patrón SENT corregido, ver §5)
├── scripts/
│   ├── manifiesto.py           ← corpus.json datado; duplicado+PforR marcados (D4)
│   ├── cosechar.py             ← WDS API v3 genérica, 1949-2026, reanuda (D3)
│   ├── ocr.py                  ← tesseract local, pdftoppm/pypdfium2, origen='ocr'
│   ├── extractor_v2.py         ← F1: langextract, deepseek-flash, thinking off,
│   │                             json_object, chunks por párrafo ~180k + overlap,
│   │                             asyncio ~8, JSON overwrite (nunca mode='a')
│   ├── canonicalizador.py      ← regex §4 → id_canonico; CO-REF-{tema}; anti-embudo
│   ├── validadores.py          ← whitelist enums (B4), verbatim con tolerancia, dedup
│   └── consolidador.py         ← CSV maestro SOBRESCRIBIENDO, utf-8-sig (B1)
├── tests/                       ← 83 tests deterministas (sin API ni red)
│   ├── conftest.py · test_canonicalizador.py · test_validadores.py
│   ├── test_manifiesto.py · test_chunking.py
│   ├── test_extractor_mock.py (cliente falso inyectado) · test_consolidador.py
├── tools/                       ← smoke_test_deepseek.py + smoke_test.sh (HOST, con key)
└── data/
    ├── manifest/corpus.json     ← manifiesto versionado (17 docs)
    └── raw/world_bank/          ← 16 PAD 2019-2025 + 1 Loan Agreement 1949 (OCR)
```

## 3. Resultado REAL de pytest (copiado del sandbox)

```
$ python -m pytest tests/ -q
........................................................................ [ 86%]
...........                                                              [100%]
83 passed in 0.22s
```

**83 passed, 0 failed** (Python 3.13.16, pytest 9.2.0). Sin API, sin red, sin
key. Cubre: casos exigidos del canonicalizador (Law 2294 of 2023 →
CO-LEY-2294-2023; Decree No. 895 of 2022 y Decree 895-2022 → CO-DEC-895-2022;
CONPES document No. 4075 → CO-CONPES-4075; Supreme Court (C-461 2008) →
CO-SENT-C-461-2008 por identificador, no por órgano; the 1991 Constitution →
CO-CONST-1991; the pension reform → clúster CO-REF-pensiones), verbatim con
offsets reales sobre txt del corpus, dedup, duplicado 176312-CO + PROMISE
detectados sobre el corpus real, chunking por párrafo + overlap sobre los 16
PAD, extractor con cliente falso (mapeo, idempotencia overwrite, rechazo sin
key), consolidador idempotente.

## 4. Smoke test de cosecha + OCR (EJECUTADO, no simulado)

**Qué descargué:** el Loan Agreement más viejo de Colombia en el archivo del
BM — **Loan 0018, «Colombia - Agricultural Machinery Project»** (el primer
préstamo del BM al país), fechado **1949-08-19**, vía
`scripts/cosechar.py --pais Colombia --docty "Loan Agreement" --limit 2`
(WDS API v3: 240 ejemplares para Colombia, el más antiguo de agosto de 1949 —
el archivo permite D3 desde el año cero del BM).

- PDF: 3,1 MB, 42 páginas, **escaneado** (el txt de la API venía vacío: 45
  bytes de saltos — exactamente el caso que obliga a la ruta OCR).
- OCR: `scripts/ocr.py` → pdftoppm a 300 dpi + tesseract, **42/42 páginas
  con texto** (0 vacías), 69.368 caracteres, 12.093 palabras, ~81 s.

**Calidad del OCR (verificada contra los términos internos del propio
documento): 5/5 legibles** — «Loan Agreement», «LOAN NUMBER 18 CO»,
«DATED AUGUST 19, 1949», «Caja de Credito Agrario» (el deudor),
«Colombia». El cover completo se lee con un solo error tipográfico menor
(«RECONSTRUCTICN» por RECONSTRUCTION); el cuerpo es legible. La fecha
interna alimenta el manifiesto (fecha del documento, no de descarga):
`BM-CO-P006682-1949`, fecha 1949-08-19.

**Hallazgo nuevo del smoke test:** el archivo del BM lista como «Colombia» un
Loan Agreement de **Chile** (Loan 0668, mismo projectid P006682 del
maquinaria agrícola) — error de metadatos del propio archivo del BM
(análogo al «Supreme Court (C-461 2008)» del corpus). Lo descargué para
verificarlo, **no lo mantuve en el repo** (dejé solo el de Colombia);
`cosechar.py` respeta lo que dice la API, así que cosechas futuras lo
traerán de nuevo: decisión pendiente para Christian (¿filtro por país del
título o confiar en count_exact?).

## 5. Desviaciones y correcciones sobre el diseño (documentadas)

1. **Patrón `instrumento_id` del esquema corregido en el repo:** el patrón
   original no admitía su propio ejemplo `CO-SENT-C-461-2008` (las
   sentencias llevan prefijo de sala C-/T-/SU-). Corregido en
   `schema/esquema_entidades.json` (el original de revision_seip queda como
   artefacto de auditoría). Un test valida patrón+ejemplos juntos.
2. **Prioridad decreto-ley antes que ley:** «Decree-Law 111 of 1996» contiene
   «Law 111 of 1996» y la regla genérica de ley se lo tragaba → regla
   específica evaluada primero (lo específico manda sobre lo general,
   consistente con el espíritu de la tabla §4).
3. **Dedup por (doc_id, offset):** dos extracciones con offsets idénticos se
   tratan como UN evento de extracción (aunque el modelo etiquete dos
   instrumentos distintos): el span es el mismo. El mismo instrumento en
   offsets NO solapados se conserva (menciones legítimas distintas).
4. **`language_model_type` de langextract está deprecado** (se elimina en
   v2.0.0): el extractor usa `lx.extract(model=<instancia>)` con una
   subclase de `OpenAILanguageModel` que inyecta
   `extra_body={'thinking': {'type':'disabled'}}` — langextract no reenvía
   extra_body por kwargs, y sin esto DeepSeek razona por defecto.

## 6. Qué falta (pendientes para Christian)

- **Visto bueno para publicar:** la rama `v2` es local; NADA se ha pusheado.
  Tras su revisión: merge/PR a master, push y renombrado del repo al nombre
  nuevo del proyecto.
- **Aplicar CLAUDE.md v2:** el sandbox bloquea la escritura de `CLAUDE.md`
  (archivo protegido de instrucciones del agente). El contenido nuevo está
  completo en `docs/CLAUDE_v2.md.propuesta`:
  `cp docs/CLAUDE_v2.md.propuesta CLAUDE.md && git add CLAUDE.md`.
  Hasta entonces, el CLAUDE.md del repo sigue mostrando el contenido v1
  (PowerShell, modelo retirado) — no confiar en él.
- **Smoke test de la API con tu key (30 s, en el host):**
  `export DEEPSEEK_API_KEY=… && python tools/smoke_test_deepseek.py`.
  Resuelve json_object vs json_schema (T2) y confirma `deepseek-flash` (T0)
  antes de la primera pasada grande. En el sandbox no se llamó a la API
  (regla cumplida).
- **Corrida real de F1 sobre el corpus (host, <$1 off-peak):**
  `python scripts/extractor_v2.py && python scripts/consolidador.py` →
  regenera el dataset v2 con etapa/rol/fechas y sustituye las cifras v1 no
  reproducibles (D6).
- **Decisión sobre el Loan Agreement «chileno»** mal etiquetado por el
  archivo del BM (ver §4).
- **Cosecha completa hacia atrás (opcional, ~238 ejemplares más de Loan
  Agreements + otros docty):** `python scripts/cosechar.py --pais Colombia
  --docty "Loan Agreement" --desde 1949` y OCR bajo demanda.
- **F2 (subagentes por instrumento) y F3 (OpenNotebook vía API):** diseñadas
  y documentadas (README), no implementadas — decisión D5/D7.
