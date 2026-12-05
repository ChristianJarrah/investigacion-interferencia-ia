# Informe de revisión y arquitectura
## Proyecto renombrado: «Rastreo de la interferencia del BM en Colombia y LATAM»

**Fecha:** 5 de diciembre de 2026 · **Fork de revisión** (Hermes, calidad sobre rapidez)
**Repo auditado:** `/workspace/investigacion-interferencia-ia` (clon de `ChristianJarrah/investigacion-interferencia-ia`, 2 commits, `e49292e` HEAD)
**Método:** lectura completa del código y docs; `grep`/`difflib` sobre los 16 txt del corpus; verificación web de la documentación vigente de DeepSeek, langextract y OpenNotebook (diciembre 2026). **No se ejecutó ninguna llamada a la API** (sin key en el sandbox, según reglas) ni extracción masiva alguna.

---

## Pieza 1 — Diagnóstico del repositorio actual

### 1.1 Qué hay hoy (arquitectura)

Pipeline de una sola fase: `data/raw/world_bank/*.txt` → chunking fijo de 20.000 chars → `langextract` con prompt SEIP + 4 few-shots → DeepSeek (OpenAI-compatible) → JSON por documento + CSV consolidado. Dos scripts, un archivo de prompts, sin tests, sin CI, sin manifiesto de corpus. El corpus son 16 txt (5.595.996 chars ≈ 1,4M tokens) de PAD del BM 2019–2025, con OCR aceptable en el cuerpo (párrafos legibles) pero con artefactos de página (`\f`, encabezados repetidos "FOR OFFICIAL USE ONLY").

Verificaciones de corpus ya conocidas y **re-confirmadas aquí**:

- **Duplicado:** «2022 Green and Resilient…» y «2022 2 Green and Resilient…» son la misma operación (ambos Report 176312-CO); similitud medida con `difflib.SequenceMatcher` sobre texto crudo: **96,4%** (el 98,8% del reporte previo corresponde a texto normalizado). La duplicación existe en el propio repositorio de documentos del BM; cada pasada del extractor la cuenta dos veces.
- **Intruso:** PROMISE (Report PAD4613, operación P176006) es un **Program-for-Results**: evalúa *Program Action Results*, no *prior actions* de condicionalidad previa. Mezclado con los 14 DPF/DPL distorsiona cualquier agregado de condicionalidad.
- Corpus real útil: **14 operaciones DPF/DPL** + 1 PforR marcable + 1 duplicado excluible.

### 1.2 Bugs y defectos verificados (con archivo:línea)

| # | Severidad | Dónde | Defecto |
|---|---|---|---|
| B1 | **Crítico** | `scripts/extractor.py:220-226` | `df.to_csv(FINAL_CSV_PATH, mode='a', …)` — el CSV se escribe **en append**: re-ejecutar el pipeline duplica todos los registros. Ya verificado por el superior; aquí se confirma en el código. El consolidador sí sobrescribe (`extraccion_simplificada.py:50-54`), pero ejecutar `extractor.py` dos veces contamina el CSV de trabajo. |
| B2 | **Crítico** | `scripts/extractor.py:129` | `model_id="deepseek-v4-flash"` — modelo **retirado el 2026-09-10**; hoy el nombre se enruta temporalmente a V4.1-Flash y DeepSeek advirtió que los nombres legacy serán retirados (api-docs.deepseek.com/updates/). El pipeline funciona hoy por compatibilidad, no por diseño. |
| B3 | **Crítico** | `config/prompts.py:21-25` + `CLAUDE.md` | El criterio de exclusión («NO extraer menciones vagas») **descarta justo lo que el proyecto nuevo necesita**: las reformas nombradas sin número (la pre-emergencia). 78 menciones de «tax reform», 4 de «pension reform», 4 de «health reform» verificadas en el corpus quedan hoy fuera del dataset. |
| B4 | Alto | `scripts/extractor.py:147-158` | No hay **whitelist de categorías**: `mecanismo_politico` se toma tal cual lo devuelve el modelo. Es la causa técnica de los 205 registros con `mecanismo_politico='evidencia_textual'` (17,4%): el modelo mezcló campos con el patrón «Prior Action → as evidenced by…» y el código no validó. Un filtro de 4 líneas lo habría atrapado. |
| B5 | Alto | `scripts/extractor.py:117` | Chunking por corte fijo de 20.000 chars **sin overlap ni respeto a límites de párrafo**: menciones partidas en la frontera de bloque se pierden o se citan truncadas. Con contexto de 1M tokens de los modelos actuales (ver Pieza 2), el 20k es una reliquia. |
| B6 | Alto | `scripts/extractor.py:175-180` | El registro final solo lleva 4 campos (`archivo_origen`, `mecanismo_politico`, `nombre_referenciado`, `evidencia_textual`). **Sin fecha del documento, sin tipo de operación, sin chunk, sin offsets**: la pregunta central del proyecto (desde cuándo nombra el BM X) es imposible de responder desde el CSV actual sin re-derivar todo del nombre de archivo. |
| B7 | Medio | `scripts/extractor.py:63` | `MAX_RETRIES = 2` con `for attempt in range(MAX_RETRIES)` son **2 intentos totales (1 reintento)**, no 2 reintentos como sugiere el nombre. |
| B8 | Medio | `scripts/extractor.py:95-100` | «Rescate» de JSON parseando **el mensaje de error** con regex no-greedy (`\[.*?\]`): frágil; si langextract cambia el formato de excepción, se pierde silenciosamente. |
| B9 | Medio | `scripts/extractor.py:123-125` | `ModelConfig` + `load_builtins_once()` se reconstruyen **dentro de `procesar_archivo`** (por cada documento) en vez de una vez. |
| B10 | Medio | `config/prompts.py:84-93` | El few-shot del Decreto enseña `Decree 895-2022`, un formato que **no es el del corpus** (el corpus dice «Decree No. 895 of 2022», verificado). El few-shot induce una cita no canónica que luego dificulta la desambiguación. |
| B11 | Medio | `config/prompts.py:62,93,122,167` | Los few-shots enseñan a **glosar** `nombre_referenciado` («Law 863 (Tax Policy Reform, 2003)»): el modelo añade editorialmente paréntesis → cada variante es una entidad distinta para cualquier agrupamiento posterior. La cita debe ser verbatim; la canonización es trabajo del código, no del modelo. |
| B12 | Medio | `scripts/extractor.py:31-37` + `160-172` | Dos «rescates» heurísticos (`safe_string` para dicts; evidencia recuperada de `nombre_referenciado` si mide >60 chars) parchean síntomas del prompt en vez de arreglar el prompt. |
| B13 | Bajo | `scripts/extractor.py:132` | `base_url: https://api.deepseek.com/v1` — la doc oficial de hoy lista `https://api.deepseek.com` como base URL (el `/v1` es compatibilidad legacy OpenAI SDK; funciona, pero no es lo documentado). |
| B14 | Bajo | `scripts/extractor.py:213-215` | No salta documentos ya procesados: no hay idempotencia por archivo ni reanudación — cada re-run reprocesa y (por B1) duplica. |
| B15 | Bajo | `config/prompts.py:2` | `import langextract as lx` en el módulo de config: los prompts no se pueden importar sin la librería instalada (acoplamiento config→dependencia; molesta para tests del prompt). |

### 1.3 Discrepancias documentación ↔ código (reclamaciones auditadas)

| Claim en docs | Veredicto | Evidencia |
|---|---|---|
| «3 filtros de calidad en cascada: (1) categoría válida, (2) evidencia obligatoria, (3) deduplicación por nombre normalizado» — `portfolio/README.md:27` | **Falso en 2 de 3** | `grep -i "dedup\|normaliz\|unique"` sobre `scripts/` y `config/`: sin resultados — no existe deduplicación. Tampoco existe whitelist de categorías (B4). Solo el filtro de evidencia está implementado (`extractor.py:160-172`). |
| «No usar `response_format: json_schema` con DeepSeek — no lo soporta» — `CLAUDE.md:80` | **Desactualizado** | La doc oficial de la Responses API de DeepSeek documenta `text.format = {"type":"json_schema","name":…,"schema":…}` (api-docs.deepseek.com/api/create-response/). La Chat Completions sí sigue sin json_schema (solo `text\|json_object`). Ver §2.2 y el smoke test T2. |
| «modelo DeepSeek-V4-Flash» — `CLAUDE.md:7`, `portfolio/README.md:17` | **Desactualizado** | Retirado 2026-09-10; el nombre vigente es `deepseek-flash` (V4.1-Flash-1017). `CLAUDE.md:63` repite el endpoint legacy con `/v1`. |
| «langextract >=0.4.6 (instalado 1.5.0)» — `CLAUDE.md:61`, `requirements.txt:9` | **Desactualizado** | Versión vigente: **1.7.2** (2026-11-07). Entre 1.5 y 1.7 cambiaron cosas que tocan decisiones de este repo (ver §2.5). |
| «1.179 registros, 82,6% bien clasificados», «+ 38 docs históricos (2002-2017) en extracciones» — `CLAUDE.md:67-73`, `portfolio/README.md:86-88` | **Inverificable desde el repo** | `git ls-files` confirma que `data/processed/` está gitignored: ni el CSV ni los 38 docs históricos existen en el repositorio. Las cifras son plausibles e internamente consistentes (974+205=1.179; 419+394+134+27=974) pero **no reproducibles**. Pregunta para Christian: ¿existe respaldo local? |
| «Fuzzy alignment desactivado porque extraemos el párrafo completo» — `portfolio/README.md:26` | **Válido pero con costo** | Cierto que `enable_fuzzy_alignment=False` evita el cuello de botella O(n²) (`extractor.py:76-79`), pero al precio de perder la trazabilidad posicional completa. langextract v1.7.0 mejoró justamente la alineación de menciones repetidas (github.com/google/langextract/releases). |
| «Chunking 20.000 chars (~5.000 tokens) conservador para evitar JSON malformado» — `portfolio/README.md:18,25` | **Argumento caducó** | Con 1M de contexto y 384K de output en los modelos vigentes, el límite ya no es la ventana sino la atención del modelo sobre texto largo. Ver §2.6. |
| Instrucciones de ejecución PowerShell — `CLAUDE.md:42-56`, `portfolio/README.md:69-78` | **Fricción para el usuario** | Christian está hoy en Fedora: los comandos deben ser `source .venv/bin/activate` y `python scripts/extractor.py`. |

### 1.4 Qué conservar, qué tirar, qué reescribir

**Conservar (con reforma):**
- `extraccion_simplificada.py` — el patrón JSON→CSV **sobrescribiendo** es el correcto (idempotente); en la v2 es el único escritor del CSV.
- La idea del dual output (JSON por documento + CSV consolidado) — correcta.
- `config/prompts.py` como módulo separado de prompts — correcto; se reescriben prompt y ejemplos (ver §5 F1).
- El criterio de CLAUDE.md:79 («no cambiar la taxonomía sin actualizar los few-shot») — regla de oro, se mantiene.
- El corpus raw en el repo — es la evidencia empírica y hace el proyecto reproducible (con el duplicado y el PforR **marcados** en un manifiesto, no borrados).

**Tirar:**
- La escritura CSV en `extractor.py` (B1) y el «rescate» desde mensajes de error (B8).
- El esquema de 4 campos sin metadatos de documento (B6).
- El criterio de exclusión de menciones vagas (B3) — es exactamente lo contrario del nuevo objetivo.
- Las instrucciones PowerShell como única vía documentada.

**Reescribir:**
- `extractor.py` → extractor v2 con: manifiesto de corpus datado, schema de salida por mención con etapa/rol/offsets (ver esquema_entidades.json), filtros deterministas (whitelist + verificación de cita literal), chunking por límites naturales, escritura idempotente, modelo `deepseek-flash` con thinking desactivado.

### 1.5 Supuesto de partida asumido
Los documentos llegarán **limpios en txt o markdown** (la limpieza del corpus es otra fase). Todo el diseño v2 asume texto sin `\f`, sin encabezados repetidos y con fechas extraídas a un manifiesto; mientras llegue OCR sucio, el paso de chunking debe respetar más los límites de párrafo y el de verificación de cita literal necesita tolerancia a espacios.

---

## Pieza 2 — DeepSeek hoy (dic-2026) y la decisión de modelo

### 2.1 Estado de la API

Fuentes: <https://api-docs.deepseek.com/updates/>, <https://api-docs.deepseek.com/quick_start/pricing/>, <https://api-docs.deepseek.com/guides/thinking_mode> (consultadas hoy).

- **Modelos vigentes:** `deepseek-flash` (versión DeepSeek-V4.1-Flash-1017; liberado 2026-09-10, actualizado 2026-10-17; multimodal nativo, visión) y `deepseek-v4-pro` (DeepSeek-V4-Pro-0813, GA 2026-08-13; se mantiene en API «más allá del 14-09-2026»).
- **Retiros relevantes:** `deepseek-chat` y `deepseek-reasoner` retirados permanentemente el **2026-07-24**; `deepseek-v4-flash` retirado el **2026-09-10** y su nombre «temporalmente enrutado» a V4.1-Flash. El repo usa justo ese nombre retirado (B2).
- **Ventana:** 1M tokens de contexto y 384K de salida en ambos modelos. **El corpus completo (1,4M tokens) cabe casi entero en una llamada**; un documento cualquiera (≤504K chars ≈ 126K tokens) cabe de sobra.
- **Modos de razonamiento:** thinking viene **activado por defecto** (esfuerzo `high`). Para extracción hay que desactivarlo explícitamente: Chat Completions `extra_body={"thinking":{"type":"disabled"}}`; Responses API `{"reasoning":{"effort":"none"}}`; esfuerzos `low/high/max` vía `reasoning_effort`. En thinking mode, `temperature`/`presence_penalty`/`frequency_penalty` se ignoran.
- **Concurrencia:** 2.500 (flash) y 500 (pro) — la extracción masiva paralela no tiene barrera práctica.
- **Extras nuevos** (no usados por el diseño, pero anotados): File Parsing & OCR API (0,225 USD/1.000 páginas — útil para la fase de limpieza del corpus), Search & Fetch API, Chat Prefix Completion (beta; relevante para cache de prefijos).

### 2.2 Salida estructurada: qué soporta HOY (verificación de ambas afirmaciones)

| Vía | json_schema estricto | Fuente |
|---|---|---|
| Chat Completions `response_format` | **No** — solo `text` y `json_object`. `json_schema` devuelve «This response_format type is unavailable now» | Doc oficial: api-docs.deepseek.com/api/create-chat-completion/ |
| **Responses API** (`POST /responses`) `text.format` | **Sí, documentado**: `{"type":"json_schema","name":…,"schema":…}` | Doc oficial: api-docs.deepseek.com/api/create-response/ |
| Tool calls con `strict: true` (Chat Completions) | Sí (garantiza el schema de la función) | Doc oficial de Chat Completions |
| Vía Anthropic Messages | Sí (4/4 modelos pasan) según test de terceros | requesty.ai/blog/structured-outputs-across-llm-providers-the-compatibility-mess |

**Tensión no resuelta sin key:** el test de Requesty (244 modelos, 2026) reporta DeepSeek fallando json_schema incluso vía Responses (0/4), mientras la doc oficial lo lista como soportado (la compatibilidad nativa con Responses llegó el 2026-08-21; el test puede ser anterior). **El smoke test T2 (archivo `smoke_test_deepseek.py`) resuelve exactamente esta duda en 30 segundos con la key de Christian.** Mientras tanto, el diseño de F1 toma como línea base `json_object` + validación determinista en Python (que es lo que ya funciona) y deja el json_schema como mejora condicionada al resultado de T2.

### 2.3 Precios (por 1M tokens, verificados hoy) y costo de una pasada

| | flash (off-peak/peak) | v4-pro (off-peak/peak) |
|---|---|---|
| Input cache hit | $0,003 / $0,006 | $0,022 / $0,044 |
| Input cache miss | $0,15 / $0,30 | $0,66 / $1,32 |
| Output | $0,60 / $1,20 | $1,98 / $3,96 |

Horas peak: 01:00–04:00 y 06:00–10:00 UTC L-V → **en Bogotá: 20:00–23:00 y 01:00–05:00**. Todo lo demás es off-peak, incluidos los fines de semana. Recomendación operativa: correr el pipeline en la mañana bogotana (08:00–12:00 local) o fines de semana.

**Costo de una pasada completa del corpus (5.595.996 chars ≈ 1,4M tokens, calculado):**
- `deepseek-flash` off-peak: **≈ $0,34 USD** (input $0,21 + output estimado $0,13); peak: ≈ $0,68.
- `deepseek-v4-pro` off-peak: ≈ $1,34; peak: ≈ $2,68.
- El prefijo constante (prompt + few-shots, ~8K tokens por llamada) pega en **cache hit a $0,003/1M** — el costo por-chunk extra es despreciable.
- Conclusión de costo: el presupuesto dejó de ser una restricción de diseño. El argumento original «chunking conservador por costo» (`portfolio/README.md:18`) ya no aplica.

### 2.4 Recomendación de modelo (una línea de costo-beneficio)

> **`deepseek-flash` con thinking desactivado para toda la extracción masiva (F1 y subagentes F2): <$1 USD por pasada completa del corpus, 2.500 de concurrencia y 1M de contexto; `deepseek-v4-pro` solo como segunda opinión puntual en la auditoría F2 donde el razonamiento difícil lo justifique (~5× el precio por una ganancia que en extracción con few-shots no aparece — la calidad la pone el prompt, como ya intuía `portfolio/README.md:24`).**

El modelo viejo `deepseek-v4-flash` del repo no debe volver a escribirse: el nombre está retirado y «temporalmente» enrutado; en cualquier momento DeepSeek lo apaga y el pipeline muere sin aviso.

### 2.5 langextract: ¿sigue siendo la herramienta correcta?

**Sí, y más que antes.** Estado verificado (<https://pypi.org/project/langextract/>, <https://github.com/google/langextract/releases>):

- Versión vigente **1.7.2** (2026-11-07); Python ≥3.10; desarrollo activo (Google).
- **v1.6.0 (jul-2026)** añadió justamente lo que este repo necesita: *OpenAI structured outputs*, soporte de **`output_schema` personalizado** (enums en atributos — la whitelist que falta en el código actual podría ser enforcement del proveedor), Ollama para modelos locales, Batch API (Vertex), retry/backoff, y URL fetching desactivado por defecto.
- **v1.7.0 (sep-2026)** mejoró la **alineación de menciones repetidas** — el mismo problema que motivó `enable_fuzzy_alignment=False` (`extractor.py:76`). Con texto limpio (fase de limpieza hecha) conviene re-evaluar: la alineación devuelta es la trazabilidad posicional que el dataset actual tira a la basura.
- El plugin system de proveedores permite apuntar a cualquier endpoint OpenAI-compatible (DeepSeek ya funciona vía provider `openai` con `base_url`).

**Alternativas consideradas y descartadas como motor principal:** (a) OpenAI SDK pelado con tool calls estrictos — más simple pero pierde offsets/grounding y el multi-pasos de langextract; (b) Gemini native con schema estricto (el diseño original de langextract) — el mejor decoding restringido del mercado, pero añade dependencia de Google; (c) instructor/Pydantic — tipado lindo, cero grounding; (d) Ollama local — gratis y privado, calidad insuficiente para few-shot fino, aunque langextract ya lo soporta como plan C sin costo. **Decisión recomendada:** langextract ≥1.7.2 con provider OpenAI-compatible hacia DeepSeek; el smoke test decide si la salida es `json_object` (base) o `json_schema`/tool-call estricto (mejora).

### 2.6 Cambios concretos al pipeline de extracción

1. **Modelo/config:** `deepseek-flash`, `base_url https://api.deepseek.com`, thinking disabled, `response_format json_object` (base) — o json_schema vía Responses si T2 lo confirma.
2. **Chunking:** dejar el corte fijo de 20k. Con 1M de contexto: (a) si el texto está limpio, documento entero o cortes de ~150–200K chars en **límites de párrafo** (un PAD típico de 500K chars son 3–4 llamadas, no 25); (b) con **un párrafo de overlap** entre cortes para no perder menciones fronterizas (B5). El multi-paso de langextract (recogida → consolidación) opera igual dentro del corte.
3. **Alineación:** re-evaluar `enable_fuzzy_alignment` con v1.7.0+ sobre texto limpio; si se mantiene off, guardar igual los offsets de extracción exacta (`extraction_text` verbatim ⇒ substring check determinista).
4. **Filtros (en código, no en el modelo):** (i) whitelist de tipos del `esquema_entidades.json` — rechazar y registrar cualquier valor fuera de enum; (ii) verificación literal de la cita contra el texto fuente entre offsets — reemplaza los «rescates» heurísticos (B12); (iii) dedup por `(doc_id, offset)` y por `(doc_id, instrumento_id)`.
5. **Esquema de salida:** por **mención**, no por hallazgo suelto: `doc_id, instrumento_id?, clúster_ref?, forma_cita, etapa, rol, cita_verbatim (frase corta), offset_inicio/fin, confianza`. El párrafo entero como «evidencia» se elimina del output del modelo (se repite por cada instrumento en el párrafo, multiplicando tokens ×5–10): el párrafo se recupera determinísticamente de la fuente con los offsets.
6. **Idempotencia:** JSON por documento (overwrite, como hoy `extractor.py:187-188`) como única fuente de verdad; CSV solo desde el consolidador. Nunca `mode='a'`.
7. **Caching:** el prefijo prompt+few-shots es constante → cache hit casi total entre llamadas; ordenar las llamadas del mismo documento seguidas maximiza hits.

### 2.7 Smoke test (listo para correr en el host)

Archivos: **`smoke_test_deepseek.py`** (solo stdlib — no instala nada) y **`smoke_test.sh`** (wrapper). Instrucciones literales dentro de ambos. Corre 5 pruebas: T0 `/models` (que exista `deepseek-flash`), T1 extracción `json_object` thinking-off **sobre el párrafo Prior Action real del corpus** (el patrón que rompió el 17,4%), T2 `json_schema` vía Responses (resuelve la tensión §2.2), T3 comparación con `deepseek-v4-pro`, T4 thinking-on con `reasoning_content`. Salida esperada: exit 0 con T0+T1 en verde; T2 informativo en cualquiera de los dos sentidos; tabla de costos al final. **Sin key en este sandbox no se ejecutó; todo lo afirmado sobre la API en esta Pieza proviene de la documentación oficial citada.**

---

## Pieza 3 — Taxonomía de las tres ramas

Documento completo: **`taxonomia_instrumentos.md`** (junto a este informe). Resumen ejecutivo:

- **Ejecutiva:** decretos reglamentarios (art. 189.11), decretos-ley (art. 150.10), decretos legislativos de emergencia (arts. 212–215, con revisión automática de la Corte), resoluciones ministeriales/de regulación (CREG, CRA), circulares de superintendencias y **CONPES** (no son norma: son política acordada — la condicionalidad blanda típica del BM; el corpus los cita como `CONPES document No. 4075 dated March 29, 2022` como Prior Action 1).
- **Legislativa:** proyectos (radicación → comisión → plenaria → conciliación → sanción; el BM casi nunca cita el número de radicación — hay que resolverlo contra la Gaceta), leyes ordinarias (`Law 1955 of 2019`), estatutarias (control previo de la Corte), orgánicas, la ley anual de presupuesto, actos legislativos y reformas por referendo/constituyente (`the 1991 Constitution`, `the 2003 referendum`).
- **Judicial:** sentencias C-/T-/SU- de la Corte Constitucional, casación de la Corte Suprema, unificación del Consejo de Estado, autos de seguimiento. **Y la respuesta a «qué sentido tiene que el BM espere una acción judicial»** — cinco mecanismos, todos con evidencia del corpus: (1) riesgo jurídico de la condicionalidad (`court reversals of parts of the 2022 tax reform`, corpus 2025); (2) restricción hermenéutica previa (`Supreme Court (C-461 2008) that specifically states that a National Development Plan cannot be…`, corpus 2019 — nota: mal atribuida a la Corte Suprema, era la Constitucional); (3) convalidación obligatoria de decretos de emergencia; (4) credibilidad institucional como condición de fondo del préstamo; (5) jurisprudencia como señuelo de reforma futura (T-025 y el costo fiscal). Además incluye la **tabla maestra de regex de normalización** (Law/Decree/CONPES/Acto Legislativo/C-XXX → `id_canonico`).

---

## Pieza 4 — Desambiguación pre-emergencia (el corazón conceptual)

### 4.1 La pregunta genealógica

No es «¿qué leyes nombra el BM?» sino **«¿desde cuándo y con qué intensidad nombra el BM lo que después se volvió ley?»**. La traza empírica ya existe en el corpus: en 2023 el PAD de Equitable and Green Path registra la transición pre-emergente exacta — *«The government has submitted pension, health, and labor reform bills to Congress, which remain under discussion there»* — y el de 2025 registra el desenlace judicial — *«court reversals of parts of the 2022 tax reform»*. El sistema debe capturar la **misma entidad** en su forma telegráfica (2019: «pension reform» como preocupación), su forma radicada (2023) y su forma materializada y luego revertida (2025).

### 4.2 Ciclo de vida del instrumento (etapas)

```
0. preocupacion        "pension spending is unsustainable"        (sin nombre propio)
1. nombrada             "the pension reform"                        (nombre, sin número)
2. proyecto_radicado    "the pension reform bill before Congress"   (en trámite, número de radicación externo)
3. en_tramite           debate: comisión → plenaria → conciliación
4. sancionada           "Law 2381 of 2024"                          (identificador normativo nace AQUÍ)
5. reglamentada         "Decree 1234 of 2025" + control constitucional paralelo
   ── ramas de fallo ──
   archivada / retirada → (puede reaparecer: precursora de otra)
   inexequible_total / inexequible_parcial → (la Corte retrocede la etapa)
```

El número de ley **solo existe desde la etapa 4**: todo el valor genealógico está en enlazar 0–3 con 4–5, y la traza temporal se construye con la **fecha del documento del BM que nombra**, no con la fecha de la norma.

### 4.3 Tipología de mención por etapa + rol del BM (gradiente de interferencia)

| Etapa del instrumento | Cita típica en el corpus | Rol dominante del BM |
|---|---|---|
| preocupacion | "tax reform" ×78 en el corpus, sin número | `preocupacion` / `recomendacion` |
| nombrada | "the health reform", "the pension reform bill" | `recomendacion` |
| proyecto_radicado / en_tramite | "submitted … bills to Congress, which remain under discussion" | `monitoreo` (+ riesgo de demora) |
| sancionada | "Law 2294 of 2023" ×53 | `condicionalidad_previa` / `condicionalidad_cumplida` / `referencia_contexto` |
| reglamentada | "Decree No. 895 of 2022, published in the Official Gazette…" como evidencia de prior action | `condicionalidad_cumplida` |
| fallida / inexequible | "the 2003 referendum, which included important expenditure containment reforms" (fracaso), "court reversals of parts of the 2022 tax reform" | `riesgo` / `evaluacion` |

El **rol es la variable sociológica**: referencia → recomendación → condicionalidad previa es el gradiente de la relación de poder; la secuencia de roles sobre la misma entidad a lo largo de los años es la medición de la interferencia.

### 4.4 Modelo de datos

Definido completo y validable en **`esquema_entidades.json`** (JSON Schema 2020-12). Entidades:

1. **Documento** — datado: `doc_id` derivado de la operación (ej. `BM-CO-P180033-2022`), `fecha_documento` (del "Report Date" del PAD, no de la descarga), tipo (pad_dpf/pad_pforr…), `num_operacion`, `num_reporte`, `hash_sha256`. *Sin esto, nada del rastreo temporal funciona.*
2. **Mencion** — la unidad de extracción de F1: `cita_verbatim` corta (≤600 chars) + `offset_inicio/fin` (verificables literalmente contra la fuente) + `etapa_mencionada` + `rol_mencion` + `forma_cita_original` + `confianza` + `instrumento_id?` o `clúster_ref?`.
3. **Instrumento** — entidad canónica: `id_canonico` (ej. `CO-LEY-2294-2023`, `CO-REF-pensiones`), `rama`, `tipo` (15 valores del enum de taxonomía), `tema[]`, `etapa_actual`, **`estado_fechas[]`** (historial de etapas con fecha y fuente), `precursores[]`/`sucesores[]`, `instrumento_reglamentador_de`, `es_clúster_pre_emergente`.
4. **AliasCita** — cada forma distinta de nombrarlo («Law 2294 of 2023», «the National Development Plan», «Ley 2294») con `primera_aparicion` {doc_id, fecha, mencion_id}: **el registro de primera vez es el corazón del rastreo retroactivo**.
5. **VinculoPreEmergencia** — el enlace conceptual: mención telegráfica ↔ instrumento materializado, con `metodo` (tema_compartido / co_ocurrencia_descriptores / referencia_textual_explicita / revisión_humana), `confianza` y **`gap_meses`** (la medida de anticipación del BM).
6. **EventoLegislativo** — hito de la línea de tiempo de F2 con `estado_verificacion` del auditor.

### 4.5 Reglas de desambiguación (canonicalizador determinista + cola humana)

- **Con identificador:** resolución 100% determinista con las regex de `taxonomia_instrumentos.md` §4 (`Law 2294 of 2023` → `CO-LEY-2294-2023`; los formatos raros `Decree 895-2022` también caen). Esto mata el problema B10/B11: el modelo nunca más «interpreta»; copia; el código canoniza.
- **Sin identificador (pre-emergente):** se crea/apunta a un clúster `CO-REF-{tema}`. El clúster se cierra cuando una ley materializada del mismo tema nace (enlace con método y confianza).
- **Umbrales de fusión:** ≥0,90 automático; 0,60–0,89 cola de revisión humana; <0,60 sin fusión. Excepción: `referencia_textual_explicita` (el propio BM dice «building on the failed 2018 attempt») se acepta a cualquier confianza porque la fuente se auto-atestigua.
- **Anti-embudo:** PND ↔ Ley del PND son alias del mismo instrumento (el corpus usa ambos); `Supreme Court (C-461 2008)` se resuelve por el identificador C-, no por el nombre del órgano (el corpus se equivoca de corte y el normalizador no debe heredar el error).

### 4.6 Iniciativas fallidas que reaparecen

Caso arquetípico ya en el corpus: el referendo de 2003 fracasa → sus medidas «reaparecen» en leyes posteriores (los few-shots actuales ya citan el fracaso, `prompts.py:49-51`). Modelo: la entidad fallida conserva su `id_canonico` y su etapa terminal (`archivada`/`inexequible`); cuando una iniciativa posterior del mismo tema se materializa, se crea un **`VinculoPreEmergencia` con método `tema_compartido` + descriptores compartidos** y la nueva ley lista a la vieja en `precursores[]`. La línea de tiempo F2 debe explicitar «surgió de una iniciativa fallida anterior» como campo de texto libre + enlace.

---

## Pieza 5 — Pipeline de 3 fases (diseño)

### F1 — Extracción inicial sobre corpus datado y clasificado

**Entrada:** corpus limpio (txt/md) + **manifiesto** (`corpus.json`: doc_id, sha256, fecha del documento, tipo de operación, país). El manifiesto lo produce la fase de limpieza; si no existe, un script previo lo deriva de los nombres de archivo y del "Report Date" interno de cada PAD, y marca el duplicado (mismo Report 176312-CO → un doc_id con dos hashes) y el PforR (`tipo_documento: pad_pforr`) para que no contamine agregados de condicionalidad.

**Motor:** langextract ≥1.7.2, provider OpenAI-compatible, `deepseek-flash`, thinking off, `json_object` (o json_schema si smoke T2 pasa). Prompt v2 con few-shots que cubren explícitamente: (i) el patrón **Prior Action → as evidenced by** (la brecha documentada del 17,4%); (ii) la **mención sin número** con etapa y rol (la reversión del criterio B3); (iii) una **sentencia** (C-461); (iv) un CONPES como prior action; (v) ejemplo negativo: preocupación pura sin reforma nombrada → `tipo: preocupacion`, no instrumento.

**Salida:** `Mencion[]` conforme a `esquema_entidades.json`, JSON por documento (idempotente). Validación determinista post-modelo: whitelist de enums, substring-check de la cita contra la fuente, dedup. El consolidador genera el CSV/parquet maestro **sobrescribiendo**.

**Costo/velocidad:** <$1 USD y <15 min por pasada completa del corpus con concurrencia moderada (el código actual es secuencial; con 2.500 de concurrencia disponible, asyncio o hilos por documento).

### F2 — Inventario riguroso por ley: subagentes + auditoría

**Qué:** por cada instrumento materializado de interés (empezando por las reformas estructurales: pensiones, salud, tributaria, laboral, energía), construir la **línea de tiempo legislativa**: cuándo se propuso por primera vez (¡en el corpus del BM o en fuentes externas!), cuánto duró el debate, si surgió de una iniciativa fallida anterior, fechas de radicación/sanción/reglamentación/control constitucional.

**Cómo (orquestación con subagentes, motor DeepSeek):**
1. **Empaquetado:** el orquestador arma un paquete por instrumento: id canónico + todas las menciones F1 (con fechas y citas) + preguntas guía. N paralelo limitado por costo/credibilidad (p.ej. 4–8 simultáneos).
2. **Subagente por instrumento** (fork de exploración Hermes con `delegate_task`): produce `EventoLegislativo[]` — cada evento con fecha, tipo, descripción y **fuente citada** (mencion_id interna o URL externa oficial: Gaceta del Congreso, secretaría del Senado, DNP, relatoría de la Corte Constitucional, Banrep). Regla dura: evento sin fuente verificable se marca `no_verificable`, no se inventa fecha.
3. **Auditor (agente superior, fork del principal):** valida cada timeline contra fuentes: (a) contra el corpus interno (re-grep determinista de las citas — barato y local); (b) contra las fuentes externas citadas, con las herramientas de web del host. Emite veredicto por evento: `verificado` / `corregido_por_auditor` (con la corrección y su fuente) / `no_verificable`. Un timeline se acepta solo con 0 contradicciones graves y ≥90% de eventos verificados; si falla, vuelve al subagente con la retroalimentación (máx. 2 iteraciones). Este es exactamente el patrón de «subagente produce, superior audita contra fuentes» que Hermes ya usa; los prompts operacionales se dejan como anexo del repo cuando se implemente.
4. **Cierre:** cada timeline aceptado alimenta `estado_fechas[]` y `EventoLegislativo[]` del instrumento y queda como nota para F3.

**Costo:** flash para los subagentes; el auditor puede correr en flash (la auditoría es verificación puntual) o v4-pro si Christian prefiere segunda opinión de mayor calidad en casos disputados (~$1,3/pasada de contexto completo — irrelevante por instrumento).

### F3 — OpenNotebook para el rastreo retroactivo

**Herramienta:** [Open Notebook](https://github.com/lfnovo/open-notebook) (lfnovo; MIT; ~42k★; Python/FastAPI + Next.js + SurrealDB; Docker; soporta **DeepSeek como LLM** y Ollama local; UI en español; REST API completa; **no ofrece embeddings** → se necesita un proveedor de embeddings aparte). Documentación de API: `docs/7-DEVELOPMENT/api-reference.md` del repo.

**Montaje (en el host, con Docker):**
```bash
mkdir open-notebook && cd open-notebook
curl -o docker-compose.yml https://raw.githubusercontent.com/lfnovo/open-notebook/main/docker-compose.yml
docker compose up -d          # levanta surrealdb + open_notebook (UI/API en :5055)
```
Luego en la UI: **Manage → Models** → añadir credencial DeepSeek (LLM) y un proveedor de embeddings — recomendación: **Ollama local** (`nomic-embed-text`: gratis, privado, sin tercera dependencia) o Voyage/Cohere si prefiere API. Auto-assign defaults.

**Importación del corpus (script de ~30 líneas contra la REST API):**
- `POST /api/notebooks` → notebook «Rastreo de la interferencia del BM» (o un notebook por reforma: «Reforma pensional», «Reforma tributaria»…).
- Por cada documento: `POST /api/sources` (tipo `text`/upload) con **título portador de la fecha ISO**: `2023-05-25 · Equitable and Green Path DPF (P177868)` — la fecha del manifiesto F1 viaja en el título porque es la clave del rastreo cronológico. Con `async_processing=true` y poll de `GET /api/sources/{id}/status` hasta `completed`.
- Importar las menciones/instrumentos de F1/F2 como **notes** (`POST /api/notes`) para que el grafo de pre-cursores→ley quede consultable dentro del notebook.

**Clasificación por fecha y temas por reforma:** un notebook por reforma (o un notebook + títulos fechados); las menciones F1 por tema alimentan cada notebook; el propio corpus queda como fuentes compartidas entre notebooks (mismo source, referencia por notebook).

**Consultas de rastreo retroactivo (la pregunta que cierra el diseño):** *«¿desde qué fecha —antes de la radicación de 2023— nombra el BM la reforma pensional, con qué cita y con qué rol?»* Se resuelve con `/api/search/ask` o chat sesiones cuyo contexto sean las fuentes fechadas de un tema, con prompt plantilla: *«Lista TODAS las menciones de la reforma pensional en orden cronológico inverso, con la fecha del documento, la cita textual y si es preocupación, recomendación o condicionalidad. Detente en la primera mención.»* Como el trámite empieza bastante atrás de la ley sancionada, la respuesta ordena menciones de documentos **anteriores al trámite** — exactamente el telegrafiado pre-emergente (corpus 2019–2021 → preocupación; 2023 → radicada; 2025 → reversión judicial). Las citas de OpenNotebook anclan cada afirmación a la fuente y pasaje, y su **REST API + integración MCP** permiten que Hermes consulte el notebook después en conversación.

**Límite honesto:** no monté OpenNotebook en el sandbox (requiere Docker y claves de modelo); F3 se diseñó sobre la documentación y el API reference oficial citados — **supuesto explícito** a validar en la primera instalación del host.

### Secuencia de implementación recomendada

1. Smoke test en el host (30 s) → fija la decisión json_object vs json_schema.
2. F1 v2: manifiesto + extractor nuevo + validadores → re-pasada del corpus (<$1) → dataset v2 con etapa/rol/fechas.
3. Canonicalizador + clústeres pre-emergentes → primera tabla de «primera mención por alias».
4. F2 para las 4–6 reformas estructurales primero (no para las 90 leyes).
5. F3 en paralelo (independiente de F2): montar OpenNotebook, importar corpus, probar las consultas de rastreo.

---

## Decisiones que Christian debe tomar

1. **Alcance de la extracción v2:** ¿se revierte el criterio de exclusión y se extraen también menciones sin número (etapas 0–1)? Mi recomendación es sí — es el corazón conceptual — pero cambia el dataset (más registros, mayor exigencia de validación).
2. **Renombrado y compatibilidad:** ¿v2 en el mismo repo renombrado o directorio `v2/` al lado del código actual? ¿Se congela `analisis_final.csv` v1 como evidencia o se regenera todo con el esquema nuevo (breaking change en las columnas)?
3. **Corpus objetivo:** ¿se queda en Colombia DPF/DPL 2019–2025 o arranca ya la expansión LATAM/otros instrumentos (PforR, IPF, FMI, BID)? El manifiesto del corpus (`tipo_documento`, `organismo`, `pais`) está diseñado para crecer, pero conviene fijar el tamaño de la v1.
4. **PROMISE y el duplicado:** ¿se excluyen del dataset de condicionalidad (mi recomendación: marcarlos en el manifiesto, no borrarlos) o se mantienen con peso?
5. **Embeddings de F3:** ¿Ollama local (gratis, privado) o API de embeddings (Voyage/Cohere/OpenAI)? DeepSeek no ofrece embeddings — hay que elegir.
6. **El dataset histórico:** los «38 docs 2002–2017» y los 1.179 registros no existen en el repo (gitignored). ¿Hay respaldo local? Si sí, entra al manifiesto y las cifras del portfolio vuelven a ser verificables; si no, hay que re-etiquetar esas cifras como «no reproducibles» en el README.
7. **Nivel de automatización F2:** ¿cuántos instrumentos entran a la auditoría con subagentes (las 4–6 reformas estructurales primero, o el inventario completo)? Define el costo total del proyecto más que cualquier decisión de modelo.

## Supuestos y límites explícitos

- **API:** precios, modelos y soportes citados son los publicados a hoy (dic-2026) en api-docs.deepseek.com; DeepSeek retira modelos con poco aviso (v4-flash duró ~5 meses) → pin de fecha en requirements y smoke test antes de cada pasada grande.
- **json_schema vía Responses:** documentado oficialmente pero contradicho por un test de terceros (§2.2); sin key no es decidible — el smoke test T2 es la verificación pendiente.
- **Costos:** estimados con 4 chars/token y output ≈15% del input; orden de magnitud correcto, no contabilidad.
- **OpenNotebook (F3):** diseñado desde documentación oficial, no verificado en vivo en este sandbox.
- **langextract 1.7.0 y la alineación:** la mejora de menciones repetidas está citada del changelog; su efecto real sobre este corpus se valida en la primera pasada v2.
- **Fechas de documentos:** la calidad del rastreo retroactivo depende de que el manifiesto lleve la fecha del reporte (no de la descarga); si la fase de limpieza no la extrae, F1 necesita un paso previo de detección de "Report Date".

## Archivos entregados

| Archivo | Contenido |
|---|---|
| `INFORME_REVISION.md` | Este documento (5 piezas) |
| `taxonomia_instrumentos.md` | Pieza 3 completa: tres ramas, formatos de cita BM↔CO, evidencia de corpus, regex de normalización |
| `esquema_entidades.json` | Pieza 4 completa: modelo de datos validable (JSON Schema 2020-12, `$defs`) |
| `smoke_test_deepseek.py` | Pieza 2: smoke test stdlib de 5 pruebas sobre la API vigente |
| `smoke_test.sh` | Wrapper con los pasos literales para Fedora |
