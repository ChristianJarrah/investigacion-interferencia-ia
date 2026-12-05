# INVENTARIO DE SERIES DOCUMENTALES PROPIAS DEL BANCO MUNDIAL — ITERACIÓN 2

Proyecto: **Rastreo de la interferencia del BM en Colombia y LATAM**.
Base: iteración 1 (aprobada), en `/workspace/series_bm/INVENTARIO_SERIES_ITER1.md` (36 fichas, método API v3 + vocabulario oficial). Este documento NO repite las 36 fichas: las actualiza con las 7 prioridades dirigidas por el agente superior y añade el entregable central nuevo (matriz serie × etapa). Corte de verificación: 5 de diciembre de 2026. Todos los conteos citados fueron leídos del organismo (API v3 del D&R, API DSpace del OKR, API del WDI, archivo DPAD descargado); ninguno es estimado.

---

## 0. Changelog respecto a la iteración 1

1. **Censo OKR realizado** (prioridad 1): 404 items catalogados para Colombia; método documentado (§1). Correcciones de falsos supuestos: **el MPO NO vive en OKR** (0 hits; vive en D&R bajo el docty "Brief"), y **ni el CLR ni el PLR de Colombia están en OKR** (0 hits con filtro de país).
2. **Genealogía CPF completa** (prioridad 2): los 11 ejemplares colombianos enumerados con repnb y fecha (§2) — línea continua 1997-2024 (CAS→CPS→CPF), con un hueco notable: el ciclo FY16-21 quedó sin PLR divulgado y su CLR tampoco está divulgado.
3. **Series bajo docty genéricos** (prioridad 3): el API v3 NO expone el campo "Series Name" (tabla de campos leída al completo: solo `src_cit` e `issn` como campos bibliográficos); se sustituyó por método qterm+facetas y por el metadato `dc.relation.ispartofseries` del OKR (§3). Nueva serie confirmada: **En Breve** (27 ejemplares Colombia, 2002-2008) → el inventario pasa de 36 a **37 fichas**. Flagships escondidos bajo "Report": *Building an Equitable Society in Colombia* (repnb 165522, 2021), *Regional Disparities and the Road to Integration* (repnb 207126, 2025), *Poverty and Shared Prosperity in Colombia* (repnb 137861, 2019, papel de fondo de las Policy Notes).
4. **Categoría (iv) judicial ampliada** (prioridad 4): el TXT del Law and Justice Study (repnb 69542) contiene recomendaciones textuales **sobre el proyecto de ley 207/05 en trámite**, sancionado 7 meses después como **Ley 1116 de 2006** (régimen de insolvencia) (§4). Reconstruida la familia completa del *Judicial Conflict Resolution Improvement Project* (grant japonés TF025605 1998 → PID 2001 → PAD 2001 → Loan L7081 2001 → ICRR 2007 → PPAR tricountry 2010).
5. **Cierres con veredicto** (prioridad 5, §5): (a) CLR no divulgado en D&R ni OKR — ruta ATI; (b) CPIA no es variable de rastreo para Colombia (WDI nulo 2015-2025) — solo disciplina de fondo; (c) "Equity report" = *Building an Equitable Society in Colombia* (165522), no el PEA 195145 (que es su sucesor); (d) "Colombia Economic Monitor" **no fue serie** (D&R 0 / OKR 0 / web 0); (e) DPAD FY25 descargado y contado: 325 filas de prior actions Colombia 2004-2025 (36 operaciones).
6. **Matriz serie × etapa del ciclo** (prioridad 6, §6): 37 series + Program Document como referencia, cruzadas contra las etapas del pipeline (preocupación → nombrada → radicado → trámite → sancionada → reglamentada; ramas fallida/inexequible), con prioridad de incorporación al corpus v2 (1-5) y rango de fechas verificado de ejemplares a descargar.
7. **Scope control respetado**: no se codificó el contenido del DPAD (solo conteos), no se amplió el censo LATAM, no se tocó el workstream del pipeline, y Development Committee queda cerrado como ficha documentada de segundo orden (decisión del superior).

---

## 1. Censo OKR (segundo repositorio oficial)

**Método (documentado para reproducibilidad).** OKR es una instancia DSpace 7; su API REST vive en `https://openknowledge.worldbank.org/server/api`. Consulta de censo con filtro estructural de país (no texto libre):
- Censo: `GET /discover/search/objects?f.country=Colombia,equals&size=1` → `_embedded.searchResult.page.totalElements`
- Distribución por tipo: `GET /discover/facets/doctype?f.country=Colombia,equals&size=100`
- Consultas dentro del país: `GET /discover/search/objects?f.country=Colombia,equals&query="<frase>"`
- Los items llevan el metadato `dc.relation.ispartofseries` (leíble por item, aunque no exista faceta de series: las facetas disponibles son language, author, dateIssued, entityType, topic, doctype, subject, region, country, focus, focus_sdg).

**Resultado del censo: 404 items con país=Colombia** (todos entityType Publication). Distribución por doctype OKR:

| doctype OKR | items |
|---|---|
| Publications & Research | 285 |
| Economic & Sector Work | 87 |
| Policy Research Working Paper | 27 |
| Journal Article | 21 |
| Report | 7 |
| Brief | 3 |
| Country Focus | 3 |
| Conference Proceedings / Country Opinion Survey / Country Climate and Development Report / Poverty Assessment / Systematic Country Diagnostic / Working Papers | 1 c/u |

**Qué vive (solo o principalmente) en OKR — con conteo leído:**
- **Doing Business Colombia: 14 items** (no existen como docty en D&R), incl. *Doing Business in Colombia 2010* — cuyo metadato de serie es literalmente **"Doing Business Subnational"** — y los *Economy Profile* anuales (p. ej. DB2020: https://openknowledge.worldbank.org/server/api/core/bitstreams/8f048c90-3d06-58a2-9231-26ddcc8d7e54/content).
- **Colombia Policy Notes: 14 items** por frase exacta (la publicación completa de 2018 vive en OKR: https://openknowledge.worldbank.org/entities/publication/2753553e-e93e-54ae-98cb-ca894c50d0c8; en D&R la versión 2018 aparece dispersa, p. ej. un vol. 2 como "Correspondence", 2018-12-11).
- *Building an Equitable Society in Colombia*: 1 item OKR (+ 3 registros D&R, repnb 165522).
- *Colombia - Poverty and Equity Assessment*: 1 item OKR (+ D&R repnb 195145).
- Working papers del IEG/ECD sobre Colombia: 2 items (serie "ECD Working Paper Series").

**Correcciones de falsos ceros/supuestos (leídas):** `"Macro Poverty Outlook" Colombia` en OKR = **0** (las notas MPO viven en D&R como "Brief"; ver ficha 34 iter 1); `"Completion and Learning Review"` con país=Colombia = **0**; `"Performance and Learning Review"` con país=Colombia = **0**; `"Economic Monitor"` con país=Colombia = **0**.

**Conclusión del censo:** OKR es el espejo de las publicaciones insignia (los 87 items ESW y los flagships), no el archivo operativo; el D&R sigue siendo el corpus primario. Falsos ceros corregidos con el censo: Doing Business (0 en D&R → 14 en OKR) y los Policy Notes como publicación integrada. Para el corpus v2: los 14 DB y los 14 policy-notes de OKR se descargan de OKR; todo lo demás se prioriza del D&R.

---

## 2. Genealogía completa de la familia CPF (Colombia, 1997-2024)

Los **11 ejemplares** (docty "Country Partnership Framework", que el D&R usa también para las antiguas CAS/CPS), leídos del API v3 con orden ascendente (`docty_exact=Country Partnership Framework&count_exact=Colombia&rows=15&srt=docdt&order=asc`):

| # | Fecha | repnb | Idioma | Título | Era |
|---|---|---|---|---|---|
| 1 | 1997-10-15 | 17107 | EN | Colombia - Country Assistance Strategy | CAS (Samper/Pastrana) |
| 2 | 2002-12-24 | 25129 | EN | Colombia - Country assistance strategy | CAS (Uribe I) |
| 3 | 2008-03-04 | 42847 | EN | Colombia - Country partnership strategy | CPS (Uribe II) |
| 4 | 2008-03-04 | 42847 | ES | Alianza estratégica con la República de Colombia | CPS (traducción oficial) |
| 5 | 2011-06-12 | 60620 | EN | Colombia - Country Partnership Strategy (CPS) FY2012-2016 (Vol. 1) | CPS (Santos I) |
| 6 | 2011-06-21 | 60620 | ES | CPS FY2012-2016 (Vol. 1, español) | CPS |
| 7 | 2013-01-01 | 60620 | ES | CPS FY2012-2016 (Vol. 2) | CPS |
| 8 | 2016-02-23 | 101552 | EN | Colombia - Country partnership framework for the period FY16-21 | CPF (Santos II→Duque) |
| 9 | 2024-01-01 | 187535 | ES | Marco de Alianza País - Resumen Ejecutivo | CPF FY24-27 (Petro) |
| 10 | 2024-01-01 | 187535 | EN | Colombia - Country Partnership Framework for the Period FY24-27 | CPF |
| 11 | 2024-02-01 | 187535 | ES | Marco de Alianza con el País AF24-27 (documento principal) | CPF |

Lectura de la línea: **27 años de fijación de agenda continua, un documento-marco por ciclo de gobierno** (1997, 2002, 2008, 2011, 2016, 2024). La traducción oficial al español aparece desde la CPS 2008 — el género se dirige explícitamente a la política doméstica. Nota crítica: del ciclo FY16-21 no hay PLR divulgado (0 en D&R y OKR) y su *Completion and Learning Review* tampoco está divulgado — solo existe su **Validación IEG** (repnb 187460, 2023-10-25) y el *IEG review* del ciclo anterior (repnb 104312, 2016-03-28). Los informes de progreso intermedios que sí constan: CAS Progress Reports 1999 (repnb 19805), 2005 (32999), 2010 (52878) y 2014 (83966).

---

## 3. Series escondidas bajo docty genéricos (campo "Series Name")

**Limitación verificada:** la tabla de parámetros del API v3 (leída completa en https://documents.worldbank.org/en/publication/documents-reports/api) **no ofrece** el campo Series Name como parámetro: los únicos campos bibliográficos son `src_cit` (source citation) e `issn`. La identidad de serie es visible en la ficha HTML de cada documento ("Series Name", p. ej. la nota MPO abril 2026: https://documents.worldbank.org/en/publication/documents-reports/documentdetail/099719508052623642 muestra *Series Name: "Macro Poverty Outlook (MPO)"*), pero no es sondeable masivamente vía API. Método sustituto aplicado: sondas `qterm` con frases de serie + facetas por docty + metadato `dc.relation.ispartofseries` del OKR.

**Hallazgos (Colombia, conteos leídos):**

| Serie real (identity) | docty que la esconde | Colombia | Rango verificado | Evidencia |
|---|---|---|---|---|
| Macro Poverty Outlook (MPO) | **Brief** | 15 docs (nota+datasheet por edición) | 2022-04-21 → 2026-10-01, semestral | repnb 170636 (abr-2022), 194012 (oct-2024), 213353 (abr-2026), 216014 (oct-2026); NO está en OKR (0) |
| **En Breve** (serie insignia de notas ALC del BM) | **Brief** | **27 docs** | 2002-07-01 (repnb 26714, Magdalena Medio) → 2008-03-01 (repnb 44687) | **nueva ficha 37 del inventario** |
| *Building an Equitable Society in Colombia* (flagship "Equity report" del CPF FY24-27) | **Report** | 3 registros (2 vols + resumen) | 2021-10-26, repnb 165522 | +1 item OKR |
| *Colombia - Regional Disparities and the Road to Integration* (flagship citado en la página país) | **Report** | 1 | 2025-12-08, repnb 207126 | — |
| *Poverty and Shared Prosperity in Colombia* (papel de fondo de las Policy Notes 2018) | **Report** | 1 | 2019-06-14, repnb 137861 | — |
| Doing Business Subnational (perfiles y estudios subnacionales) | — (no está en D&R) | **14 items en OKR** | 2010→2020 | serie declarada en metadato OKR |
| Health equity and financial protection datasheet | Brief | 1 | 2012-08-01, repnb 71971 | — |

**Recomendación para el pipeline:** el extractor de menciones debe leer el campo "Series Name" de la ficha HTML (o el `dc.relation.ispartofseries` de OKR) para no perder MPO/En Breve, que un filtro por docty dejaría como "Briefs genéricos".

---

## 4. Categoría (iv) judicial/legislativa — el bloque engordado

### 4.1 Law and Justice Study, repnb 69542 — evidencia textual de influencia directa sobre un proyecto de ley

*Colombia - Creditor Rights and Insolvency Proceedings* (Finance, Private Sector and Infrastructure, LATIN AMERICA; autor Adolfo Rouillon, LEGPS, World Bank; "Final Version - May 12, 2006"). TXT leído íntegro (240.346 caracteres, descargado de http://documents.worldbank.org/curated/en/706491468242661382/text/). Citas textuales:

1. "The paper concludes with **prioritized recommendations for a plan of legal and institutional reform** intended to improve the credit environment, creditor protection and enable the establishment of a more balanced insolvency system."
2. "**Applying the recommendations to Senate Bill 207/05 (Insolvency Regime)** makes it possible to identify the strengths of the Bill, as well as refinements that might be considered so as to reduce the legal uncertainty, which limits the growth of banking credit in Colombia."
3. "**The procedural legislation must be reformed** so that executory proceedings lead to genuine enforcement, mainly by the limitation of defenses and appeals, simplification of the procedure for the seizure and auction of assets, and provision of sanctions against malicious litigants."
4. "**Enforcement mechanisms with minimum judicial intervention should be created.**" y "Insolvency legislation should be significantly reformed…"

**La huella en la ley:** el proyecto de ley 207/05 que el estudio del BM revisa y califica fue sancionado siete meses después como **Ley 1116 de 2006** (27-dic-2006, "Por la cual se establece el Régimen de Insolvencia Empresarial"; deroga el Título II de la Ley 222 de 1995 e incorpora la Ley Modelo de la CNUDMI de insolvencia transfronteriza; texto oficial: http://www.secretariasenado.gov.co/senado//basedoc/ley_1116_2006.html). La cadena temporal es un hecho archivístico (estudio: mayo 2006 → ley: diciembre 2006); la **atribución causal** requiere la fase de codificación (análisis de contenido del trámite legislativo), no se afirma aquí.

### 4.2 La operación de reforma judicial colombiana (familia documental completa, verificada)

El BM financió el *Judicial Conflict Resolution Improvement Project* — su archivo completo en el D&R:
- Grant TF025605 (japonés) "Judicial Reform Project" — Conformed, 1998-11-03;
- Project Information Document — PID10603, 2001-08-06;
- Project Appraisal Document — repnb 23184, 2001-11-08;
- Loan Agreement L7081-CO + Project Agreement, 2001-12-04;
- Implementation Completion Report Review (IEG) — ICRR12726, 2007-09-25;
- **Project Performance Assessment Report tricountry** — repnb 55277, 2010-06-30: "*Ecuador - Judicial Reform Project, Guatemala - Judicial Reform Project, and Colombia - Judicial Conflict Resolution Improvement Project*" (países leídos del registro: Ecuador, Guatemala, Colombia).

Más: la publicación del BM *Judicial reform: a process of change through pilot courts* (repnb 20176, 1999-05-31; países: Ucrania, Colombia, Argentina, Perú). Y en la faceta qterm "insolvency"+Colombia (45 docs): Law and Justice Study 2, Program Document 3, FSAP 2, ROSC de gobernanza corporativa 2 — la condicionalidad de insolvencia es transversal al género.

### 4.3 Descartes con conteo leído

- "Casas de Justicia": qterm en D&R = **0** documentos (la colaboración del BM con las Casas de Justicia no deja serie documental propia rastreable por ese nombre).
- Staff Appraisal Report + qterm "justice" Colombia = **1** (1960, Bogotá Power Project — falso positivo, no judicial).
- IEG Evaluation (docty) Colombia = **10, todas ≤1991**: no existe evaluación de país moderna del IEG para Colombia bajo ese rótulo; la evaluación de ciclo corre por CASCR Review (2) y CLR Validation (1).

**Balance de la categoría (iv):** para Colombia queda documentado (a) el canal ejecutivo (Policy Notes 2007/2018/2026, PER), (b) el canal judicial/legislativo (LJP sobre el 207/05 + la operación judicial 1998-2010 con veredicto IEG), y (c) el canal legislativo por la vía de los prior actions "as evidenced by Ley/Decreto" (género Program Document, ya inventariado por el superior; el DPAD permite enumerarlos — §5e).

---

## 5. Cierres rápidos con veredicto

**(a) CLR del ciclo FY16-21(→23).** Veredicto: **no divulgado**. Evidencia: docty "Completion and Learning Review" = 0 Colombia (14 globales); qterm "Completion and Learning Review"+Colombia solo devuelve el IEG review (repnb 104312, 2016) y la Validación IEG (repnb 187460, 2023-10-25, que *valida* un CLR que no está publicado); OKR con país=Colombia = 0. **Ruta:** solicitud bajo la Política de Acceso a la Información del BM (https://www.worldbank.org/en/access-to-information; los documentos no divulgados constan como "Not Disclosed (Metadata only)" y pueden solicitarse por esa vía). También falta el PLR del mismo ciclo (0 en D&R y OKR).

**(b) CPIA para Colombia (IBRD).** Veredicto: **no es variable de rastreo para Colombia; solo disciplina de fondo.** Evidencia: API del WDI `https://api.worldbank.org/v2/country/COL/indicator/IQ.CPA.MACR.XQ` → valores **None para 2015-2025** (leído; ídem IQ.CPA.BREG.XQ); el control Bolivia solo muestra valor en 2015 (el dataset por país está hoy disperso en WDI). El CPIA condiciona asignaciones IDA y "informa las estrategias de país" (Riegner 2016, JIEL: https://academic.oup.com/jiel/article/19/1/1/2357944), pero para un prestatario IBRD no hay puntajes divulgados por país que rastrear. No se incorpora al corpus v2; se mantiene como ficha de contexto (iter 1, ficha 33).

**(c) "Equity report".** Veredicto: **identificado — es *Building an Equitable Society in Colombia*** (repnb 165522, 2021-10-26, 2 vols + resumen ejecutivo; +1 item OKR), el flagship que el CPF FY24-27 cita junto a las Policy Notes como mecanismo que "allanó el camino al pipeline de préstamos". El *Poverty and Equity Assessment: Trajectories* (repnb 195145, dic-2024) es su sucesor formal bajo el docty Poverty Assessment. Ambos entran al corpus v2.

**(d) "Colombia Economic Monitor" (~2005-2015).** Veredicto: **no fue serie del BM para Colombia.** Evidencia acumulada: D&R sin docty propio ("Economic Update" 0 globales; "Economic Updates and Modeling" 173 globales pero 0 Colombia — se usa en Asia/MENA); qterm sin rótulo propio; **OKR con país=Colombia + "Economic Monitor" = 0**; la página país del BM lista hoy como productos clave el Poverty Assessment, el *Regional Disparities* y el CEM (https://www.worldbank.org/ext/en/country/colombia) — sin monitor. El monitoreo macro-poobreza de Colombia corre por MPO (2022→, semestral) y el monitoreo económico por CEM (1987-2025). Se descarta definitivamente del inventario.

**(e) DPAD FY25 — estructura y conteo (sin codificar contenido).** Archivo: https://thedocs.worldbank.org/en/doc/0da9a60f674a6d1ccfac1f5b75df539c-0290012026/original/DPAD-database-FY25-external.xlsx (3.26 MB, descargado a `/workspace/series_bm/DPAD_FY25.xlsx`). Estructura: 8 hojas — "Note", **"DPF database"** (36 columnas: FY, Proj ID, Country, Board Date, # Prior Actns, IBRD/IDA…), **"Prior Actions database FY25"** y **"Prior Actions up to FY24"** (una fila por acción con texto completo, sector y temas), más taxonomías. **Conteo Colombia (leído):**

| FY | prior actions (filas) | | FY | prior actions |
|---|---|---|---|---|
| 2004 | 36 | | 2014 | 7 |
| 2005 | 30 | | 2015 | 15 |
| 2006 | 9 | | 2016 | 17 |
| 2007 | 18 | | 2017 | 10 |
| 2008 | 5 | | 2018 | 9 |
| 2009 | 6 | | 2019 | 10 |
| 2010 | 24 | | 2020 | 16 |
| 2011 | 0 | | 2021 | 21 |
| 2012 | 7 | | 2022 | 32 |
| 2013 | 20 | | 2023 | 18 |
| — | — | | 2024 | 0* |
| | | | 2025 | 15 |

**TOTAL: 325 filas** (310 hasta FY23 + 15 FY25). *Notas de integridad (leídas, no suavizadas):* (i) la hoja "DPF database" registra **36 operaciones Colombia (FY05-FY25)** cuya columna "# Prior Actns" suma **280** — la diferencia con las 325 filas se explica porque la hoja de acciones re-lista acciones por revisión retroactiva (columna "Retro": R1-R6; filas únicas por proyecto+texto ≈ 315); (ii) FY2011 y FY2024 no tienen filas en las hojas de acciones pese a que la operación FY24 ("Colombia Green and Resilient DPO 2", P181080) reporta 8 prior actions en la hoja de operaciones — discrepancia propia del DPAD que hay que tratar en la fase de codificación. Operaciones recientes leídas: *Equitable and Green Path DPF II* (P180927, FY25, 8 prior), *Fourth Disaster Risk Management DPL with Cat DDO* (P181256, FY25, 7 prior).

---

## 6. ENTREGABLE CENTRAL — MATRIZ SERIE × ETAPA DEL CICLO DE INTERFERENCIA

Convención de etapas (pipeline): **P**=preocupación · **N**=nombrada · **R**=proyecto radicado · **T**=en trámite · **S**=sancionada · **G**=reglamentada · **F**=fallida · **X**=inexequibilidad (riesgo/experiencia). "Prioridad corpus v2": 1=incorporar de inmediato, 5=marginal/no incorporar. Rangos verificados en D&R salvo indicación OKR.

| Serie (ficha iter1/E; 37 + ref.) | Cat. | Etapas que porta | Prio. | Rango fechas Colombia | # ejemplares |
|---|---|---|---|---|---|
| **Program Document** (referencia; corpus del superior) | i, ii | N, S, G, F (matriz de prior actions "as evidenced by Ley/Decreto/CONPES"; benchmarks de tramos futuros) | **1** | 2002-2025 (+9 hermanos pre-2004: 5 PSAL, SAL, SECAL, SIL, PforR) | 53 en D&R |
| Country Partnership Framework (1) | ii | N (y S/F del ciclo previo en su balance) | **1** | 1997-2024 (§2) | 11 |
| Systematic Country Diagnostic (2) | ii | P, N | **1** | 2015-2026 (aviso FY27 en curso, repnb 216407) | 4 |
| Policy Note (6) | iv, ii | N (agenda del gobierno entrante) | **1** | 2007-2026 (§2 de la iter 1; 2026: repnb 211622) | 8 (+14 OKR) |
| DPAD (E-32) | i | S, G (registro codificado de prior actions; herramienta del rastreo, no texto a extraer) | **1** | FY05-FY25 (36 ops, §5e) | 325 filas |
| Country Economic Memorandum (3) | ii, iv | P, N | 2 | 1987-2025 | 5 |
| Public Expenditure Review (4) | iv | P, N (presupuesto) | 2 | 2005 | 1 |
| Law and Justice Study (11) | iv | **N, R, T** (revisa y recomienda sobre el proyecto 207/05 en trámite; X como riesgo analizado) | 2 (**1 dentro de la cat. iv**) | 2006 | 2 |
| Letter of Development Policy (14) | i, iv | N (programa del gobierno en el género del Banco) | 2 | 2014-2020 | 9 |
| Loan Agreement + Guarantee/Financing/Credit + Side Letter (13) | i | S, G (términos legales; covenants) | 2 | 1949-2026 | 240+110+5+1+10 |
| Implementation Status and Results Report (22) | iii | T, G, F (vigilancia semestral del cumplimiento) | 2 | 2010-2026 (viva: ISR de nov-2026) | 498 |
| Pre-2003 Economic or Sector Report (12) | ii | P, N | 3 | 1948-2010 (repnb L31→42698) | 132 |
| Project Appraisal Document (17) | i | N | 3 | 1997-2026 | 80 |
| Program Information Document (18) | i, ii | N (antesala pública de la DPO) | 3 | 2004-2026 | 81 |
| Implementation Completion and Results Report + ICR Review (23) | iii | S, G, F (verificación de cierre) | 3 | 1994-2026 | 118+110 |
| Project Performance Assessment Report (24) | iii | S, G, F (incluye el veredicto judicial tricountry) | 3 | 1974-2020 | 53 |
| Ciclo CAS/CPS: CAS Progress Report + CAS PIN + CASCR Review (26) | ii, iii | N + S/F | 3 | 1999-2014 | 7 |
| CLR Validation + CLR Review (27) | iii | S, F (veredicto del ciclo) | 3 | 2016-2023 (CLR mismo: no divulgado, §5a) | 2 |
| Country Climate and Development Report (7) | ii | P, N | 3 | 2023 | 2 |
| Poverty Assessment / PEA (8) | ii | P, N | 3 | 2002-2024 | 4 |
| Macro Poverty Outlook (E-34; docty Brief) | iii | P, N ("the new government inherits a demanding agenda" — telegrafía semestral) | 3 | 2022-2026, semestral | 15 |
| Doing Business (E-35; discontinuada) | iii, iv | N→S/G (reformas "anidadas" por ranking) | 3 (histórico) | 2004-2021 | 14 en OKR |
| Staff Appraisal Report (16) | i, ii | N | 3 | 1949-1996 | 137 |
| Development Policy Review (DPR) (5) | ii, iii | N | 4 | 2010 | 2 |
| FSAP (9) | iii, ii | P, N (sector financiero) | 4 | 2016-2022 | 3 |
| CFAA/CPAR (10) | iii, ii | P, N (fiduciario) | 4 | 2005 | 3 |
| En Breve (ficha nueva 37) | ii | P, N | 4 | 2002-2008 | 27 |
| Project Information Document (19) | ii | N (pipeline de inversión) | 4 | 1997-2026 | 163 |
| Project Paper (20) | i | N, T (reestructuraciones) | 4 | 2007-2026 | 138 |
| Familia Program-for-Results (21) | i | G (verificación de resultados) | 4 | 2017-2026 | 115 |
| President's Report + M&R of the President (15) | i | N | 4 | 1949-2001 | 12+134 |
| Policy Research Working Paper (28) | ii | P, N | 4 | 1988-2026 (WPS33→WPS11486) | 159 |
| Working Paper (Numbered Series) (29) | ii | P | 5 | 1967-2018 | 104 |
| IEG Evaluation (25) | iii | S, F | 5 | 1972-1991 | 10 |
| PRSP + JSA (31; LATAM) | i, ii | N (plan nacional avalado por el staff) | 5-CO / 3-LATAM | Bolivia 2, Honduras 5 | 344 globales |
| Country Opinion Survey (hallada en censo OKR) | iii | P (percepción del BM; no interferencia directa) | 5 | 1 item OKR Colombia | 1 |
| World Development Report (30) | ii | P (marco global de segundo orden) | 5 | global | 447 |
| CPIA (E-33) | iii | — (no incorporable: sin puntajes divulgados CO, §5b) | 5 | dataset anual | — |
| Development Committee papers (36) | ii | P (doctrina a ministros; cerrado por decisión del superior) | 5 | devcomm.org | — |

**Uso de la matriz para el pipeline:** el corpus v2 mínimo para cubrir todas las etapas es: PD + CPF + SCD + Policy Notes (N/S/G); Law and Justice Study (R/T — único género que habla de un proyecto *en trámite*); ISR + ICR/PPAR (T/G/F); MPO (P/N semestral vivo); Loan Agreement (S/G legal) + DPAD como índice de verificación. Los flagships bajo "Report" (165522, 207126, 137861) se añaden como corpus de apoyo de N. Descarga TXT recomendada por repnb; rangos en la tabla.

---

## 7. Evidencia y reproducibilidad

Workspace `/workspace/series_bm/` (novedades iter 2): `INVENTARIO_SERIES_ITER2.md` (este archivo), `okr_censo.json` y `okr_censo_pais.json` (censo OKR), `dpad_colombia_conteos.json` + `DPAD_FY25.xlsx` (conteo por año), `ljp_69542.txt` (TXT íntegro del Law and Justice Study, 240K chars), `api/*.json` (lotes f-h: genealogía, rangos, sondas judiciales, CLR/equity, MPO asc, DPAD metadata), `urls_*.txt` (todas las consultas re-ejecutables), `manifiesto_f.json`.
Patrones de verificación: API v3 `https://search.worldbank.org/api/v3/wds?format=json&...&count_exact=Colombia`; OKR `https://openknowledge.worldbank.org/server/api/discover/search/objects?f.country=Colombia,equals`; WDI `https://api.worldbank.org/v2/country/COL/indicator/IQ.CPA.MACR.XQ`.
Control de verdad mantenido: PD+DPL+CO=44; Loan Agreement=240; ISR=498 (reproducidos por el superior).

---

## 8. Preguntas abiertas (residual, para dirigir la iteración 3)

1. **Solicitud ATI del CLR FY16-21(→23) y del PLR del ciclo** (ruta documentada en §5a): es una gestión de usuario (formulario ATI), no automatizable; su texto validaría la matriz de etapas para el ciclo más reciente.
2. **Codificación del DPAD** (fase posterior del pipeline, fuera de esta iteración): deduplicar por columna Retro, cerrar el hueco FY24 (8 prior actions declaradas, 0 filas) y cruzar los 325 textos contra los 53 Program Documents.
3. **Descarga operativa del corpus v2** según la matriz: rangos y prioridades ya fijados (§6); falta el script de descarga TXT por repnb con captura del campo "Series Name" de la ficha HTML.
4. **Diff sistemático D&R↔OKR** de los 87 items ESW del OKR para Colombia (¿cuáles no tienen gemelo en D&R?) — el censo dio los totales, no el cruce ítem a ítem.
5. **MPO Colombia pre-2022**: la serie global arranca ~2018 pero la primera nota titulada Colombia en D&R es abril 2022; verificar en la página MPO del BM si existieron notas 2018-2021 solo como PDF (thedocs).
6. **Enumeración completa de En Breve Colombia** (27) y su par ALC — candidata a corpus de telegrafía ligera 2002-2010.
7. **IEG moderno de país para Colombia**: confirmar contra el buscador del propio IEG (ieg.worldbankgroup.org) que no hay Country Program Evaluation colombiana posterior a 1972 antes de cerrar el hueco como definitivo.
8. **LATAM comparativo** (extensión futura ya validada por el superior): PRSP/HIPC Bolivia-Honduras-Nicaragua y los conteos ya entregados (CPF/SCD/CEM/PER/Policy Note/CCDR/IEG por país).

*Iteración 2 de 3. Preparado para revisión del agente superior; todo conteo y cita es re-ejecutable con los patrones de §7.*
