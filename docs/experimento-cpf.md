# Experimento CPF — muestra de 5 (runbook)

**Objetivo:** rastrear TODOS los mecanismos de acción de las tres ramas del
poder colombiano (leyes, actos legislativos, decretos en sus tipos,
resoluciones, circulares, CONPES, sentencias/autos, y reformas nombradas sin
número) en 5 documentos aleatorios de la familia Country Partnership Framework
(CAS/CPS/CPF), con evidencias verificables, hasta el Excel de revisión.

**Muestra (semilla 10, 5 de los 6 documentos distintos; gemelos de idioma no
cuentan doble):** CAS 1997 (repnb 17107) · CAS 2002 (25129) · CPS FY12-16
(60620, versión ES) · CPF FY16-21 (101552) · CPF FY24-27 (187535, versión ES).
Descartado por sorteo: CPS 2008 (42847). **Ya cosechados con TXT nativo** (2,4
MB) en `data/raw/country_partnership_framework/`, manifiesto en
`data/manifest/corpus_cpf.json` (doc_ids `BM-CO-R<repnb>-<año>`).

**Hallazgo de la línea base determinista (regex, solo citas CON número):**
CAS 1997: Ley 100 ×5, Ley 160 · CAS 2002: Leyes 546, 80, 550, 619, 45, 35, 23,
448, Decreto 1154 · **CPS 2011: 1 sola ley numerada pero ~23 menciones de
"reforma" SIN número (reforma fiscal, reforma del/de…)** — el género
pre-emergente puro · CPF 2016: Leyes 1450 (PND), 1753, 1508, 1523 (DRM),
Decreto 1285, CONPES 3700 · CPF 2024: Ley 1448 (víctimas), Decreto 1288,
CONPES 3837. Ver `linea_base.json`.

---

## Paso cero — origen del índice (documentado en el flow del experimento)

Lo PRIMERO que se hizo con la muestra de 5 documentos fue un **tamizaje sin
cebo**: cinco subagentes en paralelo (uno por documento) leyeron cada texto
completo y cosecharon **1.380 formas verbatim** — cómo nombra el organismo las
acciones políticas de los tres poderes en Colombia, en su idioma original, sin
traducir ni normalizar, sin taxonomía previa. El consolidado
(`../SALIDAS/descubrimiento_consolidado.md`) fija la evolución del vocabulario
1997→2024 y las formas del corpus; el método quedó destilado en la skill
`fase0-formas-instrumentos-doc`.

**Este índice de formas — la constitución del perfil de conceptos — nació de
ese tamizaje, no de una taxonomía a priori.** Decisiones del investigador al
cerrar el perfil (2026-12-06): FUERA `instrumento_banco` (los vehículos del
propio BM se leen aparte — el Banco los reporta él mismo en Excel/DPAD; otra
lectura, y abre camino a confusiones) y FUERA `instrumento_internacional` (el
objeto de estudio es la interferencia en la política **doméstica**). El
experimento — en esta y otras series documentales — corre sobre ese índice
cerrado.

## Qué buscamos — dos capas (decisión del investigador: extracción amplia)

**Principio:** la extracción usa SOLO **9 categorías amplias** (decisión
confiable para el modelo; el espacio de clasificación chico reduce el error).
El mapa fino de 23 mecanismos es la **capa de desambiguación POST-extracción**
(contra Senado/basedoc, Diario Oficial, SisCONPES, Relatoría) — nunca en caliente.

**Censo del vocabulario real del género (muestra, determinista):** la serie CPF
habla en **reformas (357) y políticas (258+)**, no en instrumentos numerados
(~30 menciones de ~20 instrumentos únicos: Law 80/1993, Law 546/1999, Ley 1523,
Decreto 1285, CONPES 3700/3837…). "statutory" solo aparece como *statutory
auditors/restrictions* — nunca como ley estatutaria. La Corte Constitucional
aparece como actor político ("reversed by the Constitutional Court"). El
vocabulario completo: `censo_vocabulario.json` + `linea_base.json`.

| Categoría amplia (extracción) | Cómo aparece en el corpus | Censo | id |
|---|---|---|---|
| reforma nombrada (sin número) | tax/pension/health reform; reforma tributaria | 477 | `CO-REF-{tema}` |
| **ley nombrada sin número** (nueva, del tamizaje) | Ley de Víctimas; Housing Law; Banking Law | 15 | etapa N (→ id al concretarse) |
| política, plan o programa nombrado | PND ×69; Plan Pazcífico; privatization; fiscal adjustment; catastro multipropósito; APP | 291 | (alias→ley si trae número) |
| ley numerada | Law 80 of 1993; Ley 1523 | ~22 | `CO-LEY-` |
| decreto numerado | Decree 1285; Decreto 1288 | 3 | `CO-DEC-` |
| documento CONPES | CONPES 3700/3950; CONPES (sin número) | 15 | `CO-CONPES-` |
| proyecto de ley en trámite | bills; Senate Bill 207/05 | 4 | `CO-PROY-` |
| decisión judicial | Constitutional Court; rulings | 6 | por prefijo C-/T-/SU- |
| resolución o circular | Resolutions 51/52/53; circular | 3 | `CO-RES-`/`CO-CIRC-` |
| preocupación genérica | structural reforms (agenda) | — | etapa P |

**Excluidas por decisión del investigador (2026-12-06):** instrumentos del
propio Banco (DPL/TA/RAS/prior actions/Acuerdos de Eficiencia — se leen aparte
vía DPAD) y tratados internacionales (TLC/OCDE/RCDE) — el objeto es la acción
del Estado colombiano. El prompt perfilado y el cotejador marcan ambos como
`fuera de ámbito`, medibles como ruido.

Fuente única: `config/categorias_amplias.json` (hoja *CategoriasAmplias* del
Excel). El mapa fino de 23 sigue vivo — abajo — como capa de desambiguación.

### Mapa fino (POST-extracción, no se usa para clasificar en caliente)

| Rama | Mecanismo (ES) | Mecanismo (EN) | Cita típica (ES) | Forma en docs BM (EN) | id canónico |
|---|---|---|---|---|---|
| Ejecutiva | Decreto reglamentario | Regulatory decree | Decreto 895 de 2022 | Decree No. 895 of 2022, published in the Official Gazette… | `CO-DEC-` |
| Ejecutiva | Decreto-ley | Decree-Law | Decreto-ley 111 de 1996 | Decree-Law 870 of 2017 | `CO-DEC-LEY-` |
| Ejecutiva | Decreto legislativo (excepción) | Emergency decree | Decreto Legislativo 417 de 2020 | emergency decrees 517 and 528; state of emergency | `CO-DEC-LEG-` |
| Ejecutiva | Resolución ministerial/reguladora | Ministry resolution | Resolución 1234 de 2020 (MinAmbiente) | Ministry of Environment Resolution…; CREG resolution | `CO-RES-` |
| Ejecutiva | Circular administrativa | Superintendency circular | Circular Externa 100 de 2020 | Superintendency circular | `CO-CIRC-` |
| Ejecutiva | Documento CONPES | CONPES document | Documento CONPES 4075 de 2022 | CONPES document No. 4075 dated March 29, 2022 | `CO-CONPES-` |
| Ejecutiva | Decreto de liquidación presupuestal | Annual budget decree | Decreto de liquidación anual | the annual budget decree | `CO-DEC-` |
| Ejecutiva | Plan Nacional de Desarrollo (= LEY) | National Development Plan | PND = Ley 2294 de 2023 | the National Development Plan; Law 2294 of 2023 | `CO-LEY-` (anti-embudo: alias) |
| Legislativa | Proyecto de ley radicado | Bill before Congress | proyecto 207/05; PL 123-2023C | Senate Bill 207/05; a pension reform bill | `CO-PROY-` |
| Legislativa | Ley ordinaria | Law | Ley 100 de 1993; Ley 2169 de 2021 | Law 100 of 1993; Law 2169 of 2021 | `CO-LEY-` |
| Legislativa | Ley estatutaria | Statutory law | Ley 270 de 1996 | statutory law | `CO-LEY-` (nota) |
| Legislativa | Ley orgánica / marco | Organic / framework law | Ley 152 de 1994 | organic budget law; framework law | `CO-LEY-` |
| Legislativa | Ley anual de presupuesto | Annual budget law | Ley de apropiaciones | the annual budget law | `CO-LEY-` |
| Legislativa | Ley de aprobación de tratados/préstamos | Loan approval law | Ley que aprueba el préstamo | the loan agreement approved by Congress | `CO-LEY-` |
| Legislativa | Acto legislativo | Legislative act / amendment | Acto Legislativo 01 de 2016 | legislative act; constitutional amendment | `CO-AL-` |
| Legislativa | Referendo | Referendum | referendo por reforma política | referendum | (manual) |
| Legislativa | Constitución Política | Political Constitution | Constitución de 1991 | the 1991 Political Constitution | `CO-CONST-1991` |
| Judicial | Sentencia de constitucionalidad | Constitutional Court ruling | Sentencia C-461 de 2008 | Constitutional Court ruling C-461 of 2008; [corpus dice "Supreme Court" (C-461 2008)] | `CO-SENT-C-` |
| Judicial | Sentencia de tutela / unificación | Tutela ruling | Sentencia T-025 de 2004; SU-XXX | Constitutional Court ruling T-… | `CO-SENT-T-` |
| Judicial | Auto de seguimiento | Follow-up order | Auto 092 de 2008 | follow-up order | `CO-AUTO-` |
| Judicial | Casación / unificación (CSJ/CE) | Cassation ruling | unificación del Consejo de Estado | Council of State | (texto sin id — nunca se inventa la corte) |
| Pre-emergente | Reforma nombrada SIN número | Named reform (unnumbered) | reforma pensional; reforma tributaria | pension reform; tax reform; health reform | `CO-REF-{tema}` |
| Pre-emergente | Preocupación genérica | Generic concern | una ley de…; reforma estructural | structural reforms; reform agenda | etapa P (sin instrumento) |

Reglas del mapa que el experimento respeta: la corte se resuelve por el
**prefijo** del identificador (C-/T-/SU-), nunca por el nombre que da el
corpus; el PND es **ley** (alias, no instrumento aparte); los CONPES se
verifican contra SisCONPES (el OCR deforma números); las genéricas se extraen
como preocupación, no como instrumento.

---

## Secuencia (en el orden decidido por el investigador)

### 0. Ya ejecutado (sandbox)
Cosecha de los 5 + sidecars con la convención del cosechador + manifiesto
datado + línea base. Fixes del pipeline aplicados en el commit: fallback
`R<repnb>` para series sin P-number (estrategias de país) y manifiesto por
serie (cosechar CPF ya no pisa el corpus world_bank).

### 1. [HOST] OpenNotebook — Fase 0 (descubrimiento, SIN cebas) → Fase 1 (perfilada)
```bash
# FASE 0 — descubre el vocabulario real del género, sin nuestro mapa a ciegas:
python scripts/opennotebook_importar.py --modo descubrimiento
# (guarda SALIDAS/descubrimiento_mecanismos.md: formas superficiales tal cual)

# …revisas el descubrimiento, cerramos el perfil de conceptos, y entonces:
python scripts/opennotebook_importar.py --modo perfilado
```
La Fase 0 pregunta **sin cebar** (sin nuestra taxonomía): lista los
instrumentos de intervención política que los documentos nombran, con sus
formas superficiales EXACTAS en el idioma original, sin traducir ni
normalizar. Con tu revisión de ese descubrimiento cerramos el
**perfilamiento de conceptos** y recién entonces corre la Fase 1 (la pregunta
perfilada con las 9 categorías amplias). Respuestas en `SALIDAS/`.

### 2. [HOST] langextract — extracción estructurada con evidencias
```bash
cd /opt/ai_workspace/proyectos/10-rastreo-interferencia-bm
python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt   # solo la primera vez
cd repo
DEEPSEEK_API_KEY=TU_CLAVE python scripts/extractor_v2.py --corpus data/manifest/corpus_cpf.json
```
Cada mención sale con **cita verbatim + offsets + etapa + rol** y pasa el gate
determinista incorporado (whitelist de enums, verbatim contra la fuente,
dedup). Salida: `data/processed/extracciones/BM-CO-R*.json`. Reanudable con
`--solo-nuevos`.

### 3. [HOST] Cotejador evaluador (decisión 1A: sin emparejador)
```bash
DEEPSEEK_API_KEY=TU_CLAVE python scripts/reverificar_llm.py \
    --opennotebook ../SALIDAS/opennotebook_muestra_cpf.md
```
Evalúa **independientemente** cada cita de langextract y cada cita de
OpenNotebook contra la fuente (`cita_fiel`, `clasificacion_correcta`,
`tipo_correcto`, comentario). ANOTA correspondencias evidentes sin fusionar
(mismo documento + offsets cercanos, o mismo id canónico). Produce
`data/processed/cotejo.json` con **tasas por herramienta** y la tasa de
acuerdo — eso alimenta las hojas *TasasHerramientas* y *re-verif LLM* del
Excel, y deja medir qué herramienta es mejor para qué tipo de figura.

### 4. Excel para el investigador
```bash
python scripts/reporte_excel.py --out ../SALIDAS/reporte_muestra_cpf.xlsx
```
Hojas: **Menciones** (una fila por mención con cita, etapa, rol, gates) ·
**Instrumentos** (id canónico, primera/última mención, etapas) · **LineaBase**
(regex) · **Documentos**. Christian revisa los enunciados ahí.

### 5. Ajuste hasta convergencia
Lo que el Excel o el auditor marquen `revisar` → se corrige en
`config/prompts_v2.py` (few-shots) o en los validadores, y se re-corre 2-4.
Iterar hasta que las tres capas (determinista, LLM, investigador) converjan.

### 6. Subagente DeepSeek — pase de certeza independiente
Cuando fijes la delegación (ver abajo), se despacha el subagente que corre
literalmente sobre deepseek v4.1 flash: lee los 5 documentos, extrae por sí
mismo las leyes nombradas y **cruza** su lista contra (a) la extracción
langextract y (b) la respuesta de OpenNotebook — reportando divergencias. Es
la auditoría cruzada de modelos del diseño (F2).

---

## Doble evaluación por cita (diseño acordado con el investigador)

Tres pasadas INDEPENDIENTES sobre los mismos 5 documentos (ninguna alimenta a la
otra; todas leen la fuente completa):

- **Pasada A — OpenNotebook**: descubrimiento cualitativo con la pregunta de
  mecanismos de las tres ramas (arriba).
- **Pasada B — langextract**: extracción estructurada sobre el documento
  íntegro (cita verbatim + offsets + etapa + rol + gates deterministas).
- **Cotejador — agente evaluador (deepseek-flash)**: por CADA cita de A y de
  B, veredicto contra la fuente: **SÍ (válida) / NO (no válida) / NO_SABE (no
  se puede inferir)** — únicamente el veredicto, sin más texto (spec del
  investigador, 2026-12-06). Evalúa las dos herramientas por separado y
  ANOTA las correspondencias evidentes (mismo mecanismo, mismo párrafo) sin
  fusionar — eso da la tasa de acuerdo entre herramientas como métrica extra.
- **Capa del investigador**: el Excel lleva la columna
  `VERIFICACION INVESTIGADOR (SI/NO/NO_SABE)` vacía — cada cita termina con
  DOS evaluaciones en la MISMA escala de tres opciones: la del LLM y la tuya.

Esto deja medir: tasa de error por herramienta (A vs B), tasa de acuerdo entre
herramientas (cobertura relativa de cada una) y la fiabilidad del propio loop
evaluador.

## El reporte final (diseño acordado — hoja «Reporte», una fila por cita)

Las dos corridas (OpenNotebook perfilado + langextract sobre el documento
íntegro) convergen en un solo Excel de revisión:

| # | Columna | Qué lleva |
|---|---|---|
| 1 | ID | mencion_id (para devolver tu validación) |
| 2 | Documento | título + fecha del CPF/CAS/CPS |
| 3 | Herramienta | `langextract` / `opennotebook` — de cuál corrida viene |
| 4 | Ley o instrumento nombrado | la forma citada, verbatim, como está escrita |
| 5 | Instrumento normalizado | id canónico (`CO-LEY-…`) o clúster `CO-REF-{tema}` |
| 6 | Cita textual | el párrafo verbatim con la mención |
| 7 | Etapa | P/N/R/T/S/G/F/X |
| 8 | Rol BM | preocupación / recomendación / condicionalidad |
| 9 | Gate determinista | offsets verificados contra la fuente |
| 10 | **Evaluación LLM auditor** | **SÍ / NO / NO_SABE — únicamente el veredicto, sin más texto** |
| 11 | **VERIFICACIÓN INVESTIGADOR** | **vacía — SÍ / NO / NO_SABE, tu mano** |

**Tasas (en dos momentos):** (a) *TasasHerramientas* — según el auditor LLM,
por corrida; (b) cuando devuelves tus **SÍ / NO / NO_SABE** (CSV con
`mencion_id, verificacion`), el script con `--validaciones` produce
*TasasInvestigador*: **éxito / error / omisión estimada por herramienta**
(omisión ≈ citas con tu SÍ en la otra corrida que esta no encontró), tu
**abstención reportada aparte** (tu NO_SABE no cuenta como error: se excluye
del estándar de oro) y el **acuerdo del evaluador LLM contra tu veredicción**
con las abstenciones de ambos lados excluidas — la medida de si el loop de
evaluación sirve. Tres capas evaluadas: OpenNotebook, langextract y el LLM
auditor, todas con la misma escala de tres opciones.



## La pregunta del emparejador — RESUELTA: 2A (elección del investigador)

- **2A (elegida)**: evaluar SIN emparejador primero; el emparejador queda
  como capa de REPORTING después del experimento — mayormente determinística
  (mismo `instrumento_id` canónico + documento + proximidad de offsets), con
  capa semántica solo para reformas sin número y umbrales de fusión ya
  definidos (≥0,90 automática / 0,60-0,89 cola humana / referencia textual
  explícita siempre).
- **2B**: emparejar antes de evaluar (menos filas, pero las tasas por
  herramienta quedan contaminadas por los errores del emparejador).

---

## Pin de delegación (HOST, para que los subagentes corran sobre DeepSeek)

Edita `~/.hermes/config.yaml` (el del gateway) y añade:

```yaml
delegation:
  provider: opencode-go          # el proveedor de tu suscripción donde vive deepseek
  model: deepseek-v4.1-flash     # el nombre EXACTO como aparece en tu suscripción
```

Luego reinicia el gateway desde una terminal del host (el comando de ciclo
`hermes gateway restart -y`; interrumpe turnos vivos, hazlo en calma).
Nota: el pin es global: TODOS los subagentes pasarán a deepseek v4.1 flash
(incluidos los que hoy corren en mi motor); cuando quieras un auditor de otro
modelo para F2, se voltea el config y se reinicia de nuevo.
