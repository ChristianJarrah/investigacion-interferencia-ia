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

## Secuencia (en el orden decidido por el investigador)

### 0. Ya ejecutado (sandbox)
Cosecha de los 5 + sidecars con la convención del cosechador + manifiesto
datado + línea base. Fixes del pipeline aplicados en el commit: fallback
`R<repnb>` para series sin P-number (estrategias de país) y manifiesto por
serie (cosechar CPF ya no pisa el corpus world_bank).

### 1. [HOST] OpenNotebook primero — descubrimiento cualitativo
```bash
# instancia corriendo (docker compose) con credencial DeepSeek + embeddings en Manage→Models
cd /opt/ai_workspace/proyectos/10-rastreo-interferencia-bm/repo
python scripts/opennotebook_importar.py --base http://localhost:5055
```
Crea el notebook "Rastreo BM - Muestra CPF (2026-12-05)", importa los 5 como
fuentes con **fecha ISO en el título** (fechado = rastreable), y lanza la
pregunta: *«Lista TODAS las leyes… con cita textual… incluye reformas sin
número»*. Respuesta guardada en `../SALIDAS/opennotebook_muestra_cpf.md`.
Si tu instancia exige contraseña: `export OPEN_NOTEBOOK_TOKEN=...` (y revisa
la sección de autenticación del api-reference si hace falta ajustar cabeceras).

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

### 3. [HOST] Re-verificación LLM estructurada
```bash
DEEPSEEK_API_KEY=TU_CLAVE python scripts/reverificar_llm.py
```
Por cada mención: ¿la cita es fiel al contexto? ¿etapa/rol/tipo correctos?
Veredicto JSON por mención → `data/processed/reverificacion_llm.json`.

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
  B, veredicto contra la fuente: `{cita_fiel, clasificacion_correcta,
  tipo_correcto, comentario}`. Evalúa las dos herramientas por separado y
  ANOTA las correspondencias evidentes (mismo mecanismo, mismo párrafo) sin
  fusionar — eso da la tasa de acuerdo entre herramientas como métrica extra.
- **Capa del investigador**: el Excel lleva la columna
  `evaluacion investigador` vacía — cada cita termina con DOS evaluaciones:
  la del LLM y la tuya.

Esto deja medir: tasa de error por herramienta (A vs B), tasa de acuerdo entre
herramientas (cobertura relativa de cada una) y la fiabilidad del propio loop
evaluador.

## La pregunta del emparejador — DECISIÓN PENDIENTE (2A/2B)

- **2A (recomendada)**: evaluar SIN emparejador primero; el emparejador queda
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
