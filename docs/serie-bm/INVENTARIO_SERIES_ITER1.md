# INVENTARIO DE SERIES DOCUMENTALES PROPIAS DEL BANCO MUNDIAL — ITERACIÓN 1

Proyecto: **Rastreo de la interferencia del BM en Colombia y LATAM** (economía política, perspectiva foucaultiana).
Encargo: inventariar, más allá de la serie *Program Document* (ya inventariada por el agente superior: 44 ejemplares DPL Colombia 2002–2025), TODAS las series documentales propias del BM que dan cuenta de su interferencia en países en desarrollo, en cuatro categorías analíticas:
- **(i) condicionalidad dura** — condiciones atadas a dinero;
- **(ii) fijación de agenda / telegrafiado** — diagnósticos que nombran qué reformas "necesita" el país antes de que existan como proyectos;
- **(iii) vigilancia y evaluación** — seguimientos y scores que presionan (incluidos los que condicionan asignaciones futuras);
- **(iv) influencia directa sobre ramas del poder** — recomendaciones al ejecutivo/legislación/judicial.

Corte de verificación: diciembre de 2026. **Todos los conteos citados fueron leídos del repositorio del BM en esta fecha** (vía API oficial y listas públicas del D&R); ninguno es estimado.

---

## 1. Método y verificabilidad

1. **Vocabulario controlado del archivo.** Se extrajo la lista oficial de *Document Type* del formulario de búsqueda avanzada del repositorio Documents & Reports (D&R): https://documents.worldbank.org/en/publication/documents-reports/docadvancesearch (5 familias: Board Documents, Country Focus, Economic & Sector Work, Project Documents, Publications & Research, más Lending Instruments y Product Lines). Esto evita adivinar nombres de series: se sondeó el vocabulario oficial completo, no solo la lista hipotética del encargo.
2. **API oficial del repositorio.** La página https://documents.worldbank.org/en/publication/documents-reports/api documenta el endpoint REST `https://search.worldbank.org/api/v3/wds?format=json&...`, que acepta `docty_exact`, `lndinstr_exact`, `prdln_exact`, `count_exact`, `qterm`, `fct` (facetas), `rows`, `os`, `srt`, `order` y `fl`. Desde el sandbox responde HTTP 200 con `{"total": N}`. Patrón de sondeo: `https://search.worldbank.org/api/v3/wds?format=json&docty_exact=<Nombre>&count_exact=Colombia&rows=0`.
3. **Control de verdad.** El sondeo API reproduce exactamente el dato verificado por el agente superior: `docty_exact=Program Document + lndinstr_exact=Development Policy Lending + Colombia → total 44`. También reproduce los conteos leídos en las listas legibles del D&R (p. ej. Project Appraisal Document = 80, CEM = 5, PER = 1 para Colombia). Listado legible equivalente: `https://documents.worldbank.org/en/publication/documents-reports/documentlist?countcode=CO&docty_exact=<Nombre+con>+signos&srt=docdt&order=desc`.
4. **Alcance del sondeo:** ~95 tipos de documento × Colombia + conteos globales de los ceros + 8 series clave × 6 países LATAM (Brasil, México, Argentina, Perú, Chile, Bolivia) + facetas por instrumento + ejemplares con número de reporte (`repnb`) y fechas (más antigua/más reciente). Literatura: búsquedas académicas y grises sobre cómo rastrea la literatura la condicionalidad y la fijación de agenda.
5. **Evidencia reproducible** (workspace `/workspace/series_bm/`): `sondeo_faseA.json` (105 conteos Colombia), `faseC.json` (ejemplares, fechas, LATAM, globales), `api/*.json` (177 respuestas crudas del API), `urls_*.txt` (consultas exactas re-ejecutables), `sondeo.tsv`. Convención de prioridades: **1 = máxima prioridad para el rastreo; 5 = marginal**.

Hallazgo de método: el D&R **no tiene** docty "Country Assistance Strategy" ni "Country Partnership Strategy" (0 globales): las estrategias históricas de país (CAS 1997, 2002; CPS 2008, 2011) están **reclasificadas bajo el docty "Country Partnership Framework"**. Análogamente, el docty de la "Development Policy Review" se archiva con su acrónimo: "Development Policy Review (DPR)".

---

## 2. El mapa que emerge: familias documentales de la interferencia (Colombia)

**La familia documental del Development Policy Lending (300 documentos taggeados Colombia)**, desglose por tipo (faceta leída del API): Project/Program Information Document 75, **Program Document 44**, Implementation Status and Results Report 37, **Loan Agreement 33**, Implementation Completion Report Review 24, Implementation Completion and Results Report 21, Minutes 10, Side Letter 10, **Letter of Development Policy 9**, Brief 8, Board Summary 7, Announcement 6. Es decir: la condicionalidad dura de Colombia no vive solo en el Program Document; tiene capas legal (Loan Agreement), epistolar (Letter of Development Policy), anticipatoria (PID) y de vigilancia (ISR/ICR).

**Genealogía de instrumentos (conteos de documentos taggeados Colombia):** Investment Project Financing 3241, Specific Investment Loan 666, **Development Policy Lending 300**, Program-for-Results 115, Technical Assistance Loan 61, Adaptable Program Loan 46, **Sector Adjustment Loan 39**, **Programmatic Structural Adjustment Loan 34**, **Structural Adjustment Loan 18**. El Programa Document de Colombia (53 en total) se desglosa: 44 DPL + 5 Programmatic SAL + 1 SAL + 1 SECAL + 1 SIL + 1 PforR — **la serie ya inventariada por el superior cubre toda la genealogía del ajuste (SAL→SECAL→PSAL→DPL)**. La familia SAL/SECAL/PSAL pre-2004 incluye President's Report (5 en SECAL), Loan Agreement, PID e ICR: el archivo de la condicionalidad clásica está completo.

**Agregados de producto:** "Economic and Sector Work" (prdln) Colombia = 74; "Country Engagement Products" Colombia = 44.

---

## 3. Fichas de series confirmadas (36 fichas ≈ 48 rótulos/series elementales)

### Bloque A — Estrategia y diagnóstico: fijación de agenda (categoría ii, con alas en iii/iv)

**1. Country Partnership Framework (CPF) — y predecesoras CAS/CPS reclasificadas.**
Qué es: el marco de "alianza" con el país, hoy elaborado sobre la base del SCD; define las áreas focales que el BM apoyará (y por exclusión, las que no). Categorías: (ii) + (iii) (marco de desempeño que condiciona el pipeline). Cadencia: por ciclo de gobierno (FY24-27 alineado al PND). Cobertura verificada: **Colombia 11 ejemplares, 1997–2024** (CAS 1997 y 2002, CPS 2008 — repnb 42847 "Alianza estratégica con la República de Colombia" — y CPS FY2012-2016, y el CPF FY24-27, repnb **187535**, con versión en español "Marco de Alianza con el País"); LATAM: AR 24, MX 9, BR 8, BO 7, CL 5, PE 4. Literatura: el IEG evaluó el proceso SCD/CPF y halló que "los SCD han añadido valor considerable" al compromiso con los países (https://ieg.worldbankgroup.org/sites/default/files/Data/Evaluation/files/scd-cpf.pdf); el propio CPF FY24-27 colombiano admite el mecanismo telegráfico: "Flagship ASAs such as the Equity report and the Policy Notes have helped maintain the policy dialogue and informed decision-making at sector level advocating for important structural reforms **and paving the way for the lending pipeline**" (https://documents1.worldbank.org/curated/en/099020224140520812/txt/BOSIB12dc675790751b288136b0bd72bf99.txt). Verificación: API `docty_exact=Country%20Partnership%20Framework&count_exact=Colombia`. **Prioridad 1**: es el documento que convierte el diagnóstico en compromisos; 27 años de serie continua para Colombia.

**2. Systematic Country Diagnostic (SCD).**
Qué es: desde 2014, el diagnóstico oficial donde el BM nombra "las restricciones más críticas" y "oportunidades" del país — el acto de fijación de agenda por excelencia, previo a toda operación. Categoría: (ii). Cadencia: por ciclo (~4-6 años) con *Updates* e *Information Notices*. Cobertura: **Colombia 4** — SCD 2015 (uno de los primeros del mundo), *SCD Update: Together for a Better Future* (repnb **171460**, may-jun 2022, ES/EN), y *SCD Information Notice* para un "Streamlined Country Diagnostic FY27" (repnb **216407**, 23-oct-2026, en curso). LATAM: BR 7, PE 3, BO 3, AR 2, CL 2, MX 1. Literatura: IEG, *World Bank Group Country Engagement: An Early-Stage Assessment of the SCD and CPF Process* (URL arriba): el SCD "usa datos y métodos analíticos para ayudar a los clientes a identificar las restricciones más críticas para reducir la pobreza"; el diseño oficial en https://documents1.worldbank.org/curated/en/732401468327402395/pdf/816970WP0REPLA00Box379842B00PUBLIC0.pdf. **Prioridad 1**: define el campo de lo decible antes del dinero.

**3. Country Economic Memorandum (CEM).**
Qué es: el memorando económico del BM — "vista integrada de las prioridades de desarrollo del país y marco para diseñar estrategias" (sourcebook oficial: https://openknowledge.worldbank.org/server/api/core/bitstreams/e1cd7e9b-c663-5bbb-bb0c-11e5e065941c/content). Categorías: (ii) + (iv). Cadencia: irregular/por demanda. Cobertura: **Colombia 5** — 1987 (repnb 6626), 1989 (7629), 2005 (*The foundations for competitiveness*, repnb 32035; el propio texto nota "desde el último CEM (1989)"), y **reactivada en 2024-2025**: *Crecer para prosperar* (repnb **196970**, abril 2024 y enero 2025, ES/EN). LATAM: BR 11, AR 6, PE 4, MX 2, BO 3, CL 1. Literatura: el IEG documentó con *process tracing* que en Marruecos "el BM usó la preparación y diseminación del CEM como plataforma para el diálogo sobre reformas críticas", que "el CEM dijo verdades incómodas sobre el sistema de justicia, las instituciones de mercado y el capital humano" y que "sustantivamente informó el Nuevo Modelo de Desarrollo" (https://ieg.worldbankgroup.org/evaluations/world-bank-groups-engagement-morocco-2011-21/overview); en Laos, el CEM 2022 entrega una tabla de recomendaciones con ministerio responsable y plazo (https://thedocs.worldbank.org/en/doc/8a7600f2559437be138bf15ea6b5263b-0360012022/related/LaosCEMSummaryENG.pdf). **Prioridad 2**: volumen colombiano bajo, pero es la serie insignia del telegrafiado y acaba de revivir bajo el gobierno actual.

**4. Public Expenditure Review (PER).**
Qué es: revisión del gasto público — el BM como revisor "externo" del presupuesto del país. Categorías: (iv) directa sobre el ejecutivo/presupuesto + (ii). Cobertura: **Colombia 1** (repnb 25163, 18-abr-2005: "menor deuda pública; menor tamaño del sector..."). LATAM: MX 11, PE 11, BR 10, AR 3, CL 1, BO 1. Literatura: el BM describe los PER como "los principales instrumentos que guían e influencian los diálogos de política" y que sirven para "señalar las áreas prioritarias de reforma y fijar la agenda para la siguiente fase de planificación presupuestaria" (https://www.worldbank.org/en/programs/boost-portal/publications); un PREMnote del propio BM conecta PER→condicionalidad: "provee un valioso insumo a la estrategia de asistencia al país... y avanza hacia operaciones de apoyo presupuestario (como los préstamos propuestos de reforma del gasto público)" (https://documents1.worldbank.org/curated/en/152401468164968937/txt/21255-BRI-REPLACEMENT-premnote20-PUBLIC.txt); también https://www.pefa.org/sites/pefa/files/PEFA%202022%20Stocktaking%20-%20A07.pdf. **Prioridad 2** (categoría iv más pura; el corpus colombiano es viejo y pequeño — verificar en OKR si hay PER sectoriales recientes).

**5. Development Policy Review (DPR) [docty "Development Policy Review (DPR)"].**
Qué es: la revisión global del BM sobre la política de desarrollo del país. Categoría: (ii)+(iii). Cobertura: **Colombia 2**, ambas del 2010 (*Sustainable Colombia: a comprehensive Colombian footprint review*, repnb 70198); LATAM: CL 6, resto 0 — serie poco usada en la región. Literatura: sourcebook oficial (CEM y DPR "proveen una vista integrada... marco para diseñar estrategias", URL en ficha 3). **Prioridad 4**: para Colombia es un corpus mínimo, pero es el género donde el BM califica la política "integralmente".

**6. Policy Note.**
Qué es: notas de política del BM para gobiernos entrantes — el BM le dice a la nueva administración qué hacer, "representa la vista independiente del Banco" (texto de la edición 2007). Categorías: (iv) + (ii). Cobertura: **Colombia 8**: *Colombia 2006-2010: a window of opportunity* (ene-2007, para el segundo gobierno Uribe: "presenta a la recién electa administración colombiana un conjunto de notas de política"), notas de 2017 (seguro agrícola de catástrofe, repnb 125790), 2018 (*Colombia Policy Notes* para Duque: "It is critical for the new administration to boost the reform momentum", OKR https://openknowledge.worldbank.org/entities/publication/2753553e-e93e-54ae-98cb-ca894c50d0c8 y https://documents1.worldbank.org/curated/en/451371544569098125/pdf/Colombia-Policy-Notes.pdf), 2024 (movilidad/género Bogotá, repnb 188920) y **jun-2026: *Colombia - Notas Sectoriales de Política* (repnb 211622)** para la nueva administración. LATAM: BR 39, PE 8, MX 4, AR 4, CL 5, BO 2. Literatura: el CPF FY24-27 las llama mecanismo que "allanó el camino al pipeline de préstamos" (URL en ficha 1); el ICR del *Second Fiscal Sustainability, Competitiveness and Migration DPF* documenta que "una serie de policy notes... sirvió de insumo al PND 2018-2022" (repnb ICR00005263: https://documents1.worldbank.org/curated/en/144261645546833981/txt/Colombia-Fiscal-Sustainability-Competitiveness-and-Migration-Project.txt). **Prioridad 1**: interferencia directa en transiciones de gobierno, verificada en 4 ciclos colombianos.

**7. Country Climate and Development Report (CCDR).**
Qué es: desde 2022, el diagnóstico insignia clima-desarrollo que telegrafía la agenda climática (transición energética, precio al carbono, finanzas verdes). Categoría: (ii). Cobertura: **Colombia 2** (*Informe sobre Clima y Desarrollo del País*, 21-jul-2023, repnb **184140**, ES/EN). LATAM: AR 13, PE 11, BR 4, MX 1 (CL/BO 0). Verificación: API `docty_exact=Country%20Climate%20and%20Development%20Report`. **Prioridad 3**: serie joven y ya alineada con la mayor condicionalidad climática del DPL colombiano actual.

**8. Poverty Assessment (hoy "Poverty and Equity Assessment").**
Qué es: diagnóstico de pobreza y equidad que fija la métrica y las prioridades distributivas. Categoría: (ii). Cobertura: **Colombia 4** (*Colombia Poverty Report*, repnb 24524, 2002; *Poverty and Equity Assessment: Trajectories - Prosperity and Poverty Reduction*, repnb **195145**, dic-2024, ES/EN). **Prioridad 3**.

**9. Financial Sector Assessment Program (FSAP).**
Qué es: evaluación (con el FMI) del sector financiero; base del diálogo de reformas financieras. Categorías: (iii)+(ii). Cobertura: **Colombia 3** (2016: régimen de resolución, repnb 104335; 2022: *Financial Sector Assessment* repnb 170349 y *The Role of the State in the Provision of Financial Services* repnb 170674). **Prioridad 4**.

**10. Diagnósticos fiduciarios: Country Financial Accountability Assessment (CFAA) y Country Procurement Assessment (CPAR).**
Qué es: evaluaciones de gestión financiera y compras públicas del país; alimentaron condicionalidad de ajuste sectorial. Categorías: (iii)+(ii). Cobertura: **CFAA Colombia 2; CPAR (docty "Country Procurement Assessment (CPAR)") Colombia 1**. Literatura: catálogo de instrumentos PFM que lista PER, CFAA y DeMPA como instrumentos diagnósticos del BM (https://assets.publishing.service.gov.uk/media/57a08965e5274a27b2000071/hdq1215.pdf). **Prioridad 4** (históricos; DeMPA: 67 globales, 0 Colombia).

**11. Law and Justice Study.**
Qué es: estudios del BM sobre ley y justicia del país — recomendaciones directas sobre codificación comercial, derechos de acreedores, insolvencia. Categoría: **(iv) sobre el sistema de justicia/legislación**. Cobertura: **Colombia 2**: *Creditor rights and insolvency proceedings* (repnb **69542**, may-2006, ES/EN) — el BM dictando el contenido de la reforma de insolvencia. Serie hermana: Legal and Judicial Sector Assessment (16 globales, 0 Colombia). **Prioridad 4** por volumen, **1 en valor analítico** para la categoría (iv): es la evidencia más nítida de influencia sobre la rama judicial/legislativa.

**12. Corpus ESW histórico: Pre-2003 Economic or Sector Report + otros ESW.**
Qué es: el archivo del trabajo económico-sectorial pre-2003 (más rezagos de clasificación). Categoría: (ii) histórica. Cobertura: **Colombia 132**, p. ej. *Violence in Colombia: building sustainable peace and social capital* (repnb 18652, 1999), *Social Safety net assessment* (repnb 22255, 2002), *Informality in Colombia* (repnb 42698). Menores: Country Environmental Analysis (1), General Economy/Macro/Growth Study (4), PSD/Privatization (1), Social Analysis (2). **Prioridad 3**: fuente del telegrafiado de los años del ajuste.

### Bloque B — Condicionalidad dura: condiciones atadas a dinero (categoría i)

**13. Loan Agreement (y familia de acuerdos: Guarantee 110, Financing 5, Credit 1, Side Letter 10).**
Qué es: el contrato legal — los prior actions "son los términos legales, como se definen en el acuerdo de préstamo" (BM, página oficial DPF: https://projects.worldbank.org/en/what-we-do/products-and-services/financing-instruments/development-policy-financing). Categoría: (i). Cobertura: **Colombia 240**, de 1949 a 2025-26 (ej. Loan Agreement L7259-CO del PSAL 2004; recientes 9777-CO, 9880-CO, 9896-CO). **Prioridad 2**: es donde la condicionalidad se vuelve exigible; corpus masivo y descargable.

**14. Letter of Development Policy (LDP).**
Qué es: la carta del gobierno al BM describiendo "su" programa de reformas que el préstamo apoyará — publicada por el BM como "Official Documents". Categorías: (i)+(iv) (enunciación estatal capturada por el género del Banco: el Foucault operativo de esta investigación). Cobertura: **Colombia 9**, 2014-2020 (Loans 8455-CO, 8806-CO, 8961-CO "and GCFF TF0B0606 (Closing Package)", 9165-CO). **Prioridad 2**.

**15. President's Report + Memorandum & Recommendation of the President.**
Qué es: los documentos con que la Presidencia propone la operación al Directorio (con las condiciones). Categoría: (i). Cobertura: **President's Report Colombia 12** (1972→2001: P7337 *Financial Sector Adjustment Program* 1999; P7437 *Policy Based Guarantee Operation* 2001; P7483 *Structural Fiscal Adjustment Loan* 2001); **M&R of the President Colombia 134** (histórico). En la familia SECAL, los President's Report son 5 de 39 documentos. **Prioridad 4** (histórico; pre-2002).

**16. Staff Appraisal Report (SAR).**
Qué es: predecesor del PAD (~1949-1999): el staff "valora" el proyecto y el marco de política del país. Categorías: (i)+(ii) histórica. Cobertura: **Colombia 137**, de *Agricultural Machinery Project* (1949) a *Bogota Urban Transport* (1996). **Prioridad 3** para la genealogía del género de valoración.

**17. Project Appraisal Document (PAD).**
Qué es: valoración de operaciones de inversión — que también porta condiciones de política. Categoría: (i). Cobertura: **Colombia 80**. Literatura: el BM reconoce condiciones de política en inversión (OPCS, *Policy Conditions in World Bank Investment Lending: A Stocktaking*, repnb 36924: https://documents1.worldbank.org/curated/en/410831468333266132/pdf/36924.pdf). **Prioridad 3**.

**18. Program Information Document (PID).**
Qué es: la antesala pública de las DPO (resumen del programa, condiciones previstas, publicada antes de aprobación). Categorías: (i)+(ii). Cobertura: **Colombia 81** (75 del DPL; ej. PID del *Second Programmatic Labor Reform and Social Structural Adjustment Loan*, jun-2004). BIC lo lista en la ruta del activista (https://globalforestcoalition.org/wp-content/uploads/2010/12/Bank-Information-Center-World-Bank-Toolkit-for-Activists1.pdf). **Prioridad 3**.

**19. Project Information Document.**
Qué es: el PID paralelo para inversión (pipeline). Cobertura: **Colombia 163**. **Prioridad 4**.

**20. Project Paper.**
Qué es: reestructuraciones, financiamientos adicionales y cambios de condiciones de operaciones activas. Categoría: (i) (renegociación). Cobertura: **Colombia 138**. **Prioridad 4**.

**21. Familia Program-for-Results (115 documentos Colombia).**
Qué es: instrumento post-2012 que desembolsa contra resultados verificados; su familia documental propia: ISR 27, Auditing Document 14, ESSA 14, Project Paper 11, Agreement 10, PforR Technical Assessment 2, Program Appraisal Document 2. Categoría: (i). **Prioridad 4**.

### Bloque C — Vigilancia y evaluación: seguimientos que presionan (categoría iii)

**22. Implementation Status and Results Report (ISR).**
Qué es: reporte periódico (semestral) de estado de cada operación — la máquina de vigilancia del cumplimiento, incluidas las DPL (37 de los ISR colombianos son de operaciones DPL). Cobertura: **Colombia 498**, serie viva (ISR08919, ISR09026, ISR09146: oct-nov 2026; ej. *Support to the Bogota Metro Line 1 - Series 2*). **Prioridad 2**: cadencia y volumen máximos del archivo de vigilancia.

**23. Implementation Completion and Results Report (ICR) + ICR Review.**
Qué es: evaluación de cierre de operaciones — verifica si las condiciones/políticas se cumplieron y qué quedó "anclado". Cobertura: **ICR Colombia 118** (ej. ICR00500 *Green and Resilient Development Policy Operation Series 1 and 2*, jun-2026) **+ ICR Review (IEG) 110**. **Prioridad 3**.

**24. Project Performance Assessment Report (PPAR, IEG).**
Qué es: la evaluación independiente a fondo de operaciones cerradas — incluyendo series de DPL. Categoría: (iii) con dientes críticos. Cobertura: **Colombia 53**, ej. *Programmatic Productive and Sustainable Cities Development Policy Loans* (repnb 144224, 2020) y *disaster risk management development policy loan* (repnb 114745, 2017). **Prioridad 3**: el IEG juzga la condicionalidad misma.

**25. IEG Evaluation.**
Qué es: evaluaciones del Independent Evaluation Group taggeadas Colombia. Cobertura: **Colombia 10** — todas antiguas (*Bank operations in Colombia: an evaluation*, repnb Z18, 1972; power sector 1990; educación 1980/1989). Nota: no hay CPE moderno de Colombia bajo este rótulo; la evaluación de país moderna corre por CASCR Review/CLR Validation (fichas 26-27). **Prioridad 5** para Colombia (histórica).

**26. Ciclo CAS/CPS: CAS Progress Report + CAS Public Information Note + CAS Completion Report Review (IEG).**
Qué es: los informes de progreso y cierre (con revisión IEG) de las antiguas estrategias de país. Cobertura: **Colombia 7** (CAS Progress Report 4 — 1999/2005/2010/2014; CASCR Review 2: CAS FY03-07 repnb 43224 y CPS FY2008-11 repnb 63380; CAS PIN 1). **Prioridad 3**: cierra el ciclo de rendición de cuentas de la fijación de agenda.

**27. CPF Completion and Learning Review: Validation (IEG) y Review (IEG).**
Qué es: la validación/revisión independiente del informe de cierre del ciclo CPF. Cobertura: **Colombia 2**: *Completion and learning review FY2012-16: IEG review* (repnb 104312, 2016) y *Completion and Learning Review Validation for the CPF* (repnb **187460**, oct-2023, valida el ciclo FY17-23). El CLR colombiano mismo no aparece divulgado bajo "Completion and Learning Review" (14 globales, 0 Colombia) — ver preguntas abiertas. **Prioridad 3**.

### Bloque D — Investigación y corpus LATAM (categorías ii/iii)

**28. Policy Research Working Paper (PRWP).**
Qué es: la serie de investigación insignia del BM (WPS-xxxx). Categoría: (ii): produce la "evidencia" que luego citan Program Documents y SCD. Cobertura: **Colombia 159**, serie viva (WPS11486, oct-2026, sobre salud universal, trilingüe). **Prioridad 4**.

**29. Working Paper (Numbered Series).**
Qué es: working papers numerados regionales/sectoriales. Cobertura: **Colombia 104** (ej. *Welfare Dynamics in Colombia*, repnb 129584). **Prioridad 5**.

**30. World Development Report (WDR).**
Qué es: el informe anual insignia — telegrafía global de segundo orden que fija el marco ideológico de las operaciones país. Cobertura: **447 globales, 0 taggeados Colombia** (es global por diseño). **Prioridad 5** para rastreo país; alto valor para el marco foucaultiano general.

**31. Poverty Reduction Strategy Paper (PRSP) + Joint Staff Assessment (JSA).**
Qué es: la estrategia nacional de pobreza redactada bajo el marco BM-FMI (HIPC/PRSC) con el aval conjunto del staff (JSA: "evalúa si el PRSP constituye una base sólida para asistencia concesional... y para alivio de deuda HIPC" — https://documents1.worldbank.org/curated/en/130281468762592482/pdf/306440DC200100010.pdf). Cobertura: **Colombia 0** (país IBRD); **global 344**; LATAM-IDAI: **Bolivia 2, Honduras 5** (+Nicaragua, Guyana; HIPC: Completion Point Document Bolivia 2, globales 44). El JSA no existe como docty (0 globales; los JSA van anexos a otros rótulos). Literatura: ODI, reporte PRSP de los 4 HIPC de ALC (http://cdn-odi-production.s3-website-eu-west-1.amazonaws.com/media/documents/5482.pdf). **Prioridad 5** para Colombia; **3** para el contraste LATAM (Bolivia como caso tipo).

### Bloque E — Series propias verificadas en canales oficiales del BM (fuera del sistema docty del D&R)

**32. Development Policy Actions Database (DPAD).**
Qué es: el dataset oficial de TODAS las prior actions de TODAS las DPO desde FY2005, clasificadas por sector/tema, mantenido por OPCS y actualizado anualmente (versión FY25: https://thedocs.worldbank.org/en/doc/0da9a60f674a6d1ccfac1f5b75df539c-0290012026/original/DPAD-database-FY25-external.xlsx; página oficial: https://projects.worldbank.org/en/what-we-do/products-and-services/financing-instruments/development-policy-financing). Es EL instrumento con que la literatura rastrea la condicionalidad dura. Categoría: (i). **Prioridad 1** como herramienta de rastreo (no es serie documental del D&R: es la base que permite codificar los 44 Program Documents y cruzarlos con los Loan Agreements).

**33. Country Policy and Institutional Assessment (CPIA).**
Qué es: puntuación anual del BM sobre la "calidad" de las políticas e instituciones del prestatario (~135 países); determina la asignación IDA (peso 68% al clúster de gobernanza) y funciona como vigilancia reputacional para todos. Categorías: (iii) — score que condiciona asignaciones futuras. Verificación: NO existe como docty del D&R (0 globales; 0 hits qterm Colombia) — se publica como dataset + informes anuales; los puntajes por país se divulgan solo para prestatarios IDA (Colombia es IBRD: puntaje no divulgado por país). Literatura: Riegner, *JIEL* 19(1) 2016 ("determina la distribución de fondos... US$22 mil millones anuales"; "una herramienta muy efectiva para provocar debate"; https://academic.oup.com/jiel/article/19/1/1/2357944); IEG, *The World Bank's CPIA: An Evaluation* (https://ieg.worldbankgroup.org/sites/default/files/Data/reports/cpia_eval.pdf); Böll (IBRD no divulgados: https://us.boell.org/en/2010/08/16/country-policy-and-institutional-assessment-cpia-and-allocation-ida-resources); AfDB (la fórmula es "16 veces más sensible" a las variables de política que al ingreso: https://www.afdb.org/sites/default/files/documents/publications/commodities_brief_-_is_there_a_case_for_reforming_the_country_policy_and_institutional_assessment_cpia_as_an_aid_allocation_tool.pdf). **Prioridad 3** (para Colombia solo opera como disciplina de fondo y como insumo del CPF).

**34. Macro Poverty Outlook (MPO).**
Qué es: monitoreo macro-pobreza por país, semestral (Reuniones de Primavera/Anuales), 149 países, 29 de ALC (https://www.worldbank.org/en/publication/macro-poverty-outlook). Categoría: (iii). Verificación: las notas Colombia existen y están en el D&R pero archivadas bajo el rótulo genérico **"Brief"**: *Macro Poverty Outlook for Colombia: April 2026* (repnb 213353; ficha D&R https://documents.worldbank.org/en/publication/documents-reports/documentdetail/099719508052623642) y *Annual Meetings 2026* (repnb 216014; PDF https://thedocs.worldbank.org/en/doc/e408a7e21ba62d843bdd90dc37e61b57-0500032021/related/mpo-col.pdf) — la identidad de serie vive en el campo *Series Name*, no en el docty. Cadencia verificada: abril y octubre. **Prioridad 3**.

**35. Doing Business (serie discontinuada, 2003-2021).**
Qué es: el ranking anual de clima de negocios — la forma más agresiva de vigilancia que induce reformas; **discontinuada el 16-sep-2021** tras irregularidades de datos 2018/2020 (declaración oficial: https://www.worldbank.org/en/news/statement/2021/09/16/world-bank-group-to-discontinue-doing-business-report; presión de la alta dirección según CRS: https://www.congress.gov/crs_external_products/IF/PDF/IF11959/IF11959.2.pdf). Categorías: (iii)→(iv) (el score presionó legislación/regulación). Colombia: el propio BM documentó el mecanismo — *Doing Business 2013* (Box 2.2): "la mayoría de las reformas relacionadas con DB han estado anidadas en programas más amplios de competitividad, **como en Colombia**, Kenia y Liberia"; ranking Colombia 79 (2006) → 45 (2012) → 67/190 (DB2020; perfil OKR: https://openknowledge.worldbank.org/server/api/core/bitstreams/8f048c90-3d06-58a2-9231-26ddcc8d7e54/content); informes subnacionales con ranking de ciudades colombianas. IEG: los indicadores tuvieron "poder sustancial para motivar y comprometer a los países clientes en reforma del ambiente de negocios" (https://ieg.worldbankgroup.org/evaluations/development-effectiveness-use-doing-business-indicators); la ITUC: "llevó a la adopción de medidas dañinas para debilitar regulaciones" (https://www.loc.gov/item/global-legal-monitor/2021-09-30/international-out-of-business-the-rise-and-fall-of-the-world-banks-doing-business-report/); estudio en *Journal of Comparative Economics*: mejores puntajes no elevaron el PIB ("box-ticking": https://www.sciencedirect.com/science/article/pii/S014759672300032X). **Prioridad 3** como archivo histórico de la vigilancia que produce ley.

**36. Development Committee Papers (canal ministerial).**
Qué es: los documentos del Comité Ministerial Conjunto BM-FMI (25 miembros, "usualmente Ministros de Hacienda o Desarrollo"), semestral — el BM telegrafía la agenda global directamente a los ministros que firman los programas. Categoría: (ii) de alto nivel. Verificación: publicados en https://www.devcommittee.org/en/devcommittee/documents (2.204 declaraciones listadas); no constan como docty del D&R (docty "Policy Paper": 45 globales, 0 Colombia); historia oficial en https://documents1.worldbank.org/curated/en/794401468779989373/pdf/The-Development-Committee-its-origins-and-achievements-1974-1990.pdf y archivo en https://archivesholdings.worldbank.org/records-of-development-committee. Relevancia para condicionalidad: ahí se endosaron las *Good Practice Principles* (2005) que re-regularon la condicionalidad de las DPO (ver OPCS 2007, repnb 41581: https://documents1.worldbank.org/curated/en/601381468314049804/txt/41581.txt). **Prioridad 4** (de segundo orden para el rastreo país-a-país).

---

## 4. Candidatos descartados o no verificables como serie propia del BM (verificados sin piedad)

| Candidato | Veredicto | Evidencia leída |
|---|---|---|
| **"Colombia Economic Monitor" / Economic Update(s)** | No existe como serie en el D&R | docty "Economic Update" = 0 globales; "Economic Updates and Modeling" = 173 globales pero **0 en Colombia/Brasil/México** (se usa en Asia/MENA: Laos 38, Malasia 29, Irak 9); qterm "Economic Monitor"+Colombia no arroja rótulo propio. El monitoreo económico colombiano corre hoy por CEM (2024/25) y MPO semestral. |
| **Poverty and Social Impact Analysis (PSIA)** | No es serie: es un "enfoque", según el propio BM | El *User's Guide* oficial: "PSIA involves the analysis of the distributional impact... **PSIA is a systematic analytic approach, not a separate product**" (https://documents1.worldbank.org/curated/en/278581468779694160/pdf/304050ENGLISH01ers0Guide01may020031.pdf); docty = 0. Sus productos viven incrustados (faceta qterm-PSIA Colombia: PAD 23, ICR 22, PRWP 19, Program Document 19) o como Report/Working Paper; evaluación IEG en https://openknowledge.worldbank.org/entities/publication/5b20887f-2627-5688-9fba-23e85f50eb4b; caso ALC: reforma tributaria de Nicaragua en https://openknowledge.worldbank.org/entities/publication/fcb8fce5-0104-5b5d-8c15-a01c6b616a4a. |
| **Country Assistance Strategy / Country Partnership Strategy** como series | No existen como docty | 0 globales en ambos rótulos; D&R reclasificó CAS/CPS bajo "Country Partnership Framework" (ficha 1). |
| **Performance and Learning Review (PLR)** | Serie real, sin presencia colombiana divulgada | 50 globales, **0 Colombia** (BR 1); el PLR del ciclo colombiano FY17-23 no está en el D&R. |
| **Country Program Evaluation (IEG)** | Docty inexistente | 0 globales; las evaluaciones de país del IEG usan "IEG Evaluation", "CAS Completion Report Review" y "CPF CLR Validation"; para Colombia la última evaluación de país es de 1972 (repnb Z18). |
| **CPIA** como serie documental | No es serie del D&R | docty 0; qterm+CPIA+Colombia = 0; se publica como dataset/informe anual (ficha 33). |
| **Doing Business** | Serie discontinuada, no del D&R | docty 0; archivo en OKR/web (ficha 35). |
| **Joint Staff Assessment** | No existe como docty | 0 globales; anexo a PRSP bajo otros rótulos (ficha 31). |
| **Macro Poverty Outlook** como docty | Archivado como "Brief" | Notas Colombia verificadas bajo repnb 213353/216014 (ficha 34). |
| Series globales sin presencia colombiana (0 en Colombia) | Reales, marginales para el caso | Interim Strategy Note 85, Human Capital Review 62, DeMPA 67, ICA 129, CGA 49, IGR 37, Legal & Judicial Sector Assessment 16, Public Investment Review 15, Country Engagement Note 24, Country Growth and Jobs Report 21, Transitional Support Strategy 21, CPPR 20, Risk & Vulnerability 24, Tranche Release Document 78 (BR 4), Country Re-engagement Note 8, Technical Annex 277, Evaluation Memorandum 695, Monthly Operational Summary 757, Decision/Completion Point 43/44, CPSD 163. |

Nota: **Program Document queda fuera de este inventario por diseño** (ya inventariado: 44 DPL Colombia 2002-2025; verificación API idéntica). Los sondeos confirmaron además que su conteo total Colombia es 53 (44 DPL + 9 de instrumentos hermanos: 5 PSAL, 1 SAL, 1 SECAL, 1 SIL, 1 PforR).

---

## 5. Preguntas abiertas / brechas (para dirigir la iteración 2)

1. **Segundo repositorio (OKR):** ¿qué vive solo en openknowledge.worldbank.org? (Policy Notes 2014/2018 completas, MPO, perfiles DB, informes IEG). Censar OKR para Colombia evitaría falsos "0" del D&R.
2. **Enumeración del ciclo CPF colombiano:** listar los 11 ejemplares con repnb (CAS 1997/2002 → CPS 2008/2011 → CPF 2015?/2019? → FY24-27, repnb 187535) y fechar la genealogía completa de la fijación de agenda 1997-2024.
3. **El CLR colombiano (FY17-23) no divulgado:** existe su Validación IEG (repnb 187460) pero el CLR mismo no aparece bajo "Completion and Learning Review" (0 Colombia). Verificar estado de divulgación; si aplica, solicitud por Access to Information.
4. **Cruce DPAD↔Program Document:** descargar DPAD FY25 y codificar las prior actions de Colombia 2005-2025 por sector/tema, contra los 44 PD (con sus TXT descargables del D&R). Es el paso natural del análisis del género "as evidenced by".
5. **CPIA-Colombia:** confirmar qué se publica hoy por país (IBRD no divulgado) y qué evidencia queda en datacatalog/WDI; evaluar el valor del CPIA como variable del rastreo para un país IBRD.
6. **"Colombia Economic Monitor" histórico (2005-2015):** parece haber vivido en la web del BM y no en el D&R; recuperar vía Wayback/OKR antes de declararlo extinto.
7. **Categoría (iv) judicial/legislativa:** profundizar en Law and Justice Study (repnb 69542) y buscar PPAR/proyectos de justicia de Colombia (qterm justice/judicial) y su huella en reformas procesales (p. ej. Ley 222/insolvencia).
8. **Campo "Series Name" del D&R:** sondear sus valores bibliográficos (ahí vive la identidad de series como MPO) para atrapar series que el docty esconde.
9. **Corpus LATAM-IDAI:** PRSP/JSA/HIPC de Bolivia (2), Honduras (5), Nicaragua; el instrumento Poverty Reduction Support Credit (0 Colombia) y su documentación tipo PRSC — extensión comparativa del marco.
10. **"Equity report":** el CPF FY24-27 lo cita como flagship ASA junto a las Policy Notes; identificar su serie exacta (¿"Poverty and Equity Assessment" repnb 195145?).
11. **Development Committee:** decidir si entra al inventario definitivo (devcommittee.org) y rastrear los papers que endosaron las doctrinas de condicionalidad (2005, 2010, 2017).
12. **Protocolo de citación del corpus final:** fijar repnb + URL documentdetail + TXT para cada documento rastreado, y decidir el formato de base (JSON/CSV) que alimente el análisis textual de la matriz de prior actions.

---

## 6. Anexo: evidencia y reproducibilidad

- Patrón API (todas las cifras de este informe): `https://search.worldbank.org/api/v3/wds?format=json&docty_exact=<Nombre%20con%20%20codificado>&count_exact=Colombia&rows=0` → `{"total": N}`. Documentación: https://documents.worldbank.org/en/publication/documents-reports/api.
- Lista legible: `https://documents.worldbank.org/en/publication/documents-reports/documentlist?countcode=CO&docty_exact=<Nombre+con>+signos&srt=docdt&order=desc` (lee "Showing 1 - N of M results").
- Workspace `/workspace/series_bm/`: `sondeo_faseA.json` (105 conteos), `faseC.json` (ejemplares+fechas+LATAM+globales), `sondeo.tsv`, `urls_b.txt`/`urls_c.txt`/`urls_d.txt`/`urls_e.txt` (consultas re-ejecutables), `api/*.json` (respuestas crudas), `ejemplares.json`.
- Control de calidad: conteo PD+DPL+Colombia leído por API = 44 (idéntico al del agente superior); PAD=80, CEM=5, PER=1 cotejados contra la lista legible del D&R.
- Literatura gris clave usada: Eurodad *Flawed Conditions* (2019) (https://www.eurodad.org/reports); Bretton Woods Project (https://www.brettonwoodsproject.org/2021/03/what-is-world-bank-development-policy-financing/); BIC *Tools for Activists* (URL arriba); Reality of Aid briefer DPF (https://realityofaid.org/wp-content/uploads/2021/10/ROA_BRIEFER_DPF_OCT2021_FINAL.pdf); OPCS *DPL Retrospective* 2006 (repnb 367720) y *Conditionality in DPL* 2007 (repnb 41581); IEG *Poverty Reduction Support Credits* 2010 (https://documents1.worldbank.org/curated/fr/910921468324528604/pdf/550260REPLACEM1LIC10same0box0number.pdf); IEG *Public Sector Reform: What Works and Why?* 2008 (citado en https://openknowledge.worldbank.org/server/api/core/bitstreams/394fc493-9a27-582c-a040-858ec46720cf/content).

*Iteración 1 de 3. Preparado para revisión del agente superior; los conteos citados pueden re-verificarse con los patrones del anexo.*
