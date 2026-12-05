# Taxonomía de instrumentos de gestión pública colombianos
### Rama ejecutiva · legislativa · judicial — con su formato de cita en documentos del Banco Mundial

> Auxiliar de la Pieza 3 de `INFORME_REVISION.md`. Todo ejemplo marcado **[corpus]** fue verificado con `grep` en `data/raw/world_bank/*.txt` (dic-2026). Los demás formatos son las convenciones estándar de cita colombiana y se marcan como tales.

---

## 0. Convención general

Los documentos del BM (PAD de operaciones DPF/DPL, en inglés) citan las normas colombianas en inglés con tres patrones dominantes:

| Patrón en el texto del BM | Forma colombiana |
|---|---|
| `Law 2294 of 2023` | Ley 2294 de 2023 |
| `Decree No. 895 of 2022` / `Decree 895-2022` | Decreto 895 de 2022 |
| `CONPES document No. 4075` / `CONPES 4023` | Documento CONPES 4075 de 2022 |
| `Constitutional Court ruling C-461 of 2008` | Sentencia C-461 de 2008 (Corte Constitucional) |
| `the pension reform bill before Congress` | Proyecto de Ley de reforma pensional (radicado) |
| `the 1991 Constitution` | Constitución Política de 1991 |

Dato verificado: los tres formatos más frecuentes del corpus actual son `Law 2294 of 2023` (53 veces), `CONPES 4023` (12) y `Law 2022 of 2020` (11). **[corpus]**

Cuidado con la ambigüedad: el corpus llama *Supreme Court* a una sentencia de la Corte Constitucional — *"Supreme Court (C-461 2008) that specifically states that a National Development Plan cannot be..."* (2019 Second Fiscal Sustainability DPF, línea 2560) **[corpus]**. El normalizador no debe fiarse del nombre del órgano que da el texto del BM; debe fiarse del identificador de la sentencia (C-/T-/SU-) y resolverlo contra un diccionario de cortes.

---

## 1. Rama ejecutiva

### 1.1 Decretos (Presidente de la República)

| Subtipo | Base constitucional | Naturaleza | Identificador típico | Cita en docs BM |
|---|---|---|---|---|
| **Decreto reglamentario** | art. 189.11 CN | Desarrolla/ejecuta una ley sin crear derecho nuevo | Decreto 895 de 2022 | `Decree No. 895 of 2022, published in the Official Gazette on May 31, 2022` **[corpus, Green and Resilient 2022]** |
| **Decreto-ley** | art. 150.10 CN (habilitación expresa del Congreso, en números extraordinarios) | Tiene fuerza de ley | Decreto-ley 111 de 1996 (Estatuto Orgánico de Presupuesto) | `Decree-Law 111 of 1996`, a veces citado solo como `Decree 111 of 1996` |
| **Decreto legislativo** (estado de excepción) | arts. 212–215 CN (guerra exterior / conmoción interior / emergencia económica, social y ecológica) | Legislación de emergencia; revisión **previa y automática** de la Corte Constitucional | Decreto Legislativo 417 de 2020 (emergencia por COVID-19) | `economic emergency decree, which authorizes the Department...` **[corpus, formato vago]**; `emergency decrees 517 and ...`; `Decree 417 of 2020` |

Nota de corpus: los decretos de emergencia aparecen con frecuencia **sin número**, como `economic emergency decree` + nota al pie **[corpus]** — para el rastreo hay que resolverlos contra la Gaceta; el patrón textual es `state of emergency` (≥10 apariciones **[corpus]**).

### 1.2 Resoluciones (ministros, superintendencias, comisiones de regulación)

- Naturaleza: actos administrativos generales; reglamentan técnica y operativamente (tarifas, procedimientos).
- Identificador: `Resolución 1234 de 2020 del Ministerio de Ambiente` / `CREG Resolution 070 de 2018`.
- Cita en docs BM: `Ministry of Environment Resolution...`, `CREG resolution` — en el corpus actual aparecen poco; se dejan en el esquema porque la reglamentación de tarifas de energía/agua es terreno clásico de condicionalidad del BM.

### 1.3 Circulares (superintendencias, ministerios)

- Naturaleza: instrucciones administrativas, **no son normas** pero sí instrumentos de gestión con efecto disciplinador del mercado.
- Identificador: `Circular Externa 100 de 2020 (Superintendencia Financiera)`.
- Cita en docs BM: `Superintendency circular...`. Prioridad de extracción: baja, pero útil para rastrear la fase "reglamentación fina" de una ley materializada.

### 1.4 Documentos CONPES (Consejo Nacional de Política Económica y Social)

- Naturaleza: **no son normas**; son documentos de política económica y social aprobados por el Consejo (lo preside el Presidente; secretariado técnico del DNP). Actúan como condicionalidad blanda típica: el BM los exige como evidencia de "política acordada" antes de exigir leyes.
- Identificador: `Documento CONPES 4075 de 2022 (Política para la Transición Energética)`.
- Cita en docs BM: `CONPES document No. 4075 dated March 29, 2022` **[corpus, Green and Resilient 2022, Prior Action 1]**; `Documento CONPES 4011 Política Nacional de Emprendimiento` **[corpus, usado en los few-shot actuales]**.
- Rango típico de números: 3000–4100+ (los >3970 son 2019–2025). Series: CONPES general, CONPES-CCE (competitividad), CONPES ambientales.

### 1.5 Otros actos ejecutivos con peso de política

- **Presupuesto**: decreto de liquidación del presupuesto anual; `the annual budget decree`.
- **Actos de estructuración de proyectos** (ANI, UPME) y **decisiones de comisiones intersectoriales**: aparecen como "evidencia" de prior actions de infraestructura.
- **Plan Nacional de Desarrollo**: formalmente es **ley** (Ley 2294 de 2023 **[corpus]**; Ley 1955 de 2019 **[corpus]**), pero el BM lo cita de ambas maneras: `the National Development Plan` y `Law 2294 of 2023, Natio[nal Development Plan]` **[corpus, Equitable and Green Path 2025]**. El normalizador debe unificar alias PND↔ley.

---

## 2. Rama legislativa

### 2.1 Proyectos de ley (el trámite, antes de la ley)

Ciclo: **radicación** (Cámara o Senado; número de radicación `PL 123-2023C/S`) → debate en comisión → plenaria (cada cámara) → conciliación → **sanción presidencial** → promulgación en el Diario Oficial. El número definitivo de la ley solo existe en la sanción.

| Momento | Cita en docs BM | Identificador |
|---|---|---|
| Anuncio/programa (sin radicar) | `the government plans to submit a pension reform bill` | — |
| Radicado, en debate | `The government has submitted pension, health, and labor reform bills to Congress, which remain under discussion there` **[corpus, Equitable and Green Path 2023]** | número de radicación; el BM casi nunca lo da → hay que resolverlo contra la Gaceta del Congreso |
| Trámite especial (fast-track) | `fast-track response` **[corpus, 7 apariciones]** — vía del art. transitorio 6 del Acto Legislativo 01 de 2016 (paz) | `fast-track procedure` |

### 2.2 Leyes

| Tipo | Base | Particularidad de trámite | Ejemplo |
|---|---|---|---|
| **Ley ordinaria** | art. 150.1 CN | mayoría simple | `Law 1955 of 2019` (PND) **[corpus]**; `Law 2169 of 2021` (carbono-neutralidad) **[corpus]** |
| **Ley estatutaria** | art. 152 CN | derechos fundamentales, participación, administración de justicia, estados de excepción; **control previo automático** de la Corte Constitucional; dos períodos de sesiones | `statutory law` — en el corpus actual no aparece con número; p.ej. Ley 270 de 1996 (estatutaria de justicia) |
| **Ley orgánica** | art. 151 CN | estructura del Estado, presupuesto, orden territorial; iniciativa tramitada en una sola legislatura | la "ley orgánica de presupuesto" es el Decreto-ley 111 de 1996 (habilitación histórica); `organic budget law` |
| **Ley anual de presupuesto** | art. 313 CN / Estatuto Orgánico de Presupuesto (D-L 111/1996) | inicia en la Cámara; no es modificable libremente | `the annual budget law` / `Presupuesto General de la Nación` |
| **Ley de aprobación de tratados** | art. 150.16 CN | ratifica préstamos y tratados — **relevante**: el propio préstamo del BM pasa por aquí | `the loan agreement approved by Congress` |

### 2.3 Actos legislativos y reforma constitucional

| Vía | Base | Identificador | Cita en docs BM |
|---|---|---|---|
| **Acto legislativo** (reforma por el Congreso) | arts. 374–377 CN; dos vueltas en períodos separados | Acto Legislativo 01 de 2016 (fast-track); Acto Legislativo 03 de 2025 (pensiones) | `legislative act`, `constitutional amendment` |
| **Referendo** | art. 378 CN | Referendo por la paz (2016); el referendo de 2003 (fallo de reforma política) | `referendum` **[corpus: "the 2003 referendum, which included important expenditure containment reforms" (few-shot actual, prompts.py:49-51)]** |
| **Asamblea constituyente** | arts. 376-377 CN | la de 1991 | `the 1991 Constitution` **[corpus]** |

Dato verificado: en el corpus actual las reformas constitucionales aparecen como `Reforma` con nombre (`1991 Constitution`), y los intentos fallidos se nombran textualmente: el referendo de 2003 como *"the failure of key measures, in particular the 2003 referendum"* **[corpus, prompts.py:49-51]** — evidencia del fenómeno "iniciativa fallida que reaparece".

---

## 3. Rama judicial

### 3.1 Tipos de decisión

| Corte | Identificador | Qué decide | Cita en docs BM |
|---|---|---|---|
| **Corte Constitucional** | `C-XXX/AAAA` (control abstracto de leyes y decretos legislativos), `T-XXX/AAAA` (tutela), `SU-XXX/AAAA` (unificación de tutela) | constitucionalidad de leyes, actos legislativos, decretos de emergencia | `Constitutional Court ruling C-461 of 2008` **[corpus, citada como "Supreme Court" — error del texto]**; `Constitutional Court declared the gover[nment's...]` **[corpus]**; `court reversals of parts of the 2022 tax reform` **[corpus, Equitable and Green Path 2025]** |
| **Corte Suprema de Justicia** | sentencias de casación laboral/civil/penal; unificación de jurisprudencia laboral | casación | `Supreme Court (C-461 2008)` **[corpus — mala atribución]** |
| **Consejo de Estado** | sentencias de unificación (contractual, tributaria) | nulidad de actos administrativos | `Council of State` (estándar; sin apariciones con número en el corpus actual) |
| **Autos** | `Auto 092 de 2008` (seguimiento T-025) | órdenes interlocutorias y de seguimiento | `follow-up order` |

### 3.2 ¿Qué sentido tiene que el BM "espere" una acción judicial?

Es la pregunta conceptual de la rama judicial, y el corpus da la respuesta empírica. Cinco mecanismos, todos rastreables:

1. **Riesgo jurídico de la condicionalidad** (el más frecuente). Una *prior action* vale si sobrevive al control constitucional. El BM monitorea y nombra sentencias que tumbaron normas previas: *"court reversals of parts of the 2022 tax reform"* **[corpus, 2025]** — la ley materializada retrocede de etapa (sancionada → inexequible parcial) y el BM lo registra como riesgo para la operación vigente.
2. **Restricción hermenéutica previa**. Antes de redactar la condicionalidad, el BM cita la doctrina constitucional que acota lo que el ejecutivo puede hacer: *"Supreme Court (C-461 2008) that specifically states that a National Development Plan cannot be..."* **[corpus, 2019:2560]** — la sentencia define el espacio legal de la norma que el BM quiere condicionar.
3. **Revisión obligatoria de los decretos de emergencia**. Los decretos legislativos (art. 215 CN) pasan **automáticamente** por la Corte; el BM "espera" que la Corte los convalide porque de eso depende la prior action: *"All three decrees were [reviewed by the] Constitutional Court"* **[corpus]**.
4. **Credibilidad institucional como condición de fondo**. Diagnósticos de *rule of law*, independencia judicial y reforma a la administración de justicia (Ley 270 de 1996) entran en los PAD como problema público que justifica el préstamo: el BM espera del Estado un sistema judicial que ejecute contratos y garantice inversión.
5. **Jurisprudencia como señuelo de reforma futura**. Cuando la jurisprudencia (p.ej. unificación del Consejo de Estado sobre contratación, o T-025 sobre desplazados) crea un costo fiscal insostenible, el BM la usa como evidencia de que "se necesita una ley": la sentencia es el pre-curso de la reforma.

**Consecuencia para el esquema**: una `Mencion` judicial casi nunca es condicionalidad directa; su `rol_mencion` dominante es `restriccion` (define lo posible) o `riesgo` (amenaza la norma condicionada), y su valor genealógico es enlazar sentencia ↔ ley ↔ reforma.

---

## 4. Tabla maestra de normalización (para el canonicalizador determinista)

| Clase | Regex (insensible a mayúsculas, sobre texto limpio) | id_canonico resultante |
|---|---|---|
| Ley | `\b(?:law|ley)\s*(?:no\.?\s*)?(\d{1,4})\s*(?:of|de|/|-)\s*((?:19|20)\d{2})\b` | `CO-LEY-{n}-{año}` |
| Ley (solo número+contexto) | `\b(?:law|ley)\s*(?:no\.?\s*)?(\d{1,4})\b` (sin año → año se infiere por resolución posterior) | `CO-LEY-{n}-?` |
| Decreto (cualquier subtipo) | `\b(?:decree(?:-law\| legislative)?\|decreto(?:-ley\| legislativo)?)\s*(?:no\.?\s*)?(\d{1,4})\s*(?:of\|de\|/\|-)\s*((?:19\|20)\d{2})\b` | `CO-DEC-{n}-{año}` (subtipo se resuelve aparte) |
| Decreto formato raro | `\bDecree\s*(\d{1,4})-(\d{4})\b` (p.ej. `Decree 895-2022`) | `CO-DEC-{n}-{año}` |
| CONPES | `\bCONPES\s*(?:document(?:\s*No\.?)?\s*)?(\d{3,4})\b` | `CO-CONPES-{n}` |
| Acto legislativo | `\b(?:legislative act\|acto legislativo)\s*(?:no\.?\s*)?(\d{1,2})\s*(?:of\|de)\s*((?:19\|20)\d{2})\b` | `CO-AL-{n}-{año}` |
| Sentencia CC | `\b([CST]U?)-(\d{2,3}[A-Z]?)\s*(?:of\|de\|,)?\s*((?:19\|20)\d{2})\b` (p.ej. `C-461 2008`, `T-025 of 2004`) | `CO-SENT-C-461-2008` |
| Proyecto radicado | `\b(?:bill\|proyecto de ley)\s*(?:no\.?\s*)?(\d{1,3})[-/]?((?:19\|20)\d{2})?\s*[CS]?\b` | `CO-PROY-{n}-{año}?` |
| Reforma nombrada (sin número) | `\b(?:the\s+)?(pension\|health\|tax\|labor\|labour\|judicial\|political\|education)\s+reform(?:s\| bill)?\b` | `CO-REF-{slug}` (clúster, no ítem canónico) |
| Constitución | `\b(?:1991\s+)?[Cc]onstitution\b` (Colombia) | `CO-CONST-1991` |

Prioridad de las reglas: sentencia > acto legislativo > ley > decreto > CONPES > proyecto > reforma-nombrada (evita que `Law 1523 of 2012` se trague `Decree 1523` o viceversa; las reglas se aplican sobre el span citado, no sobre el párrafo completo).

Exclusiones deliberadas (se extraen como `preocupacion`, no como instrumento): "a law", "a new decree", "a CONPES study", "reform agenda", "structural reforms" genéricas sin campo de política identificable.
