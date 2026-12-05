# INVENTARIO FINAL — SERIES DOCUMENTALES PROPIAS DEL BANCO MUNDIAL PARA EL RASTREO DE SU INTERFERENCIA (COLOMBIA, 1948-2026)

Proyecto: **Rastreo de la interferencia del BM en Colombia y LATAM** (economía política, perspectiva foucaultiana).
Documento definitivo (consolida las iteraciones 1-3, aprobadas y verificadas por el agente superior). Corte: 5 de diciembre de 2026.
**Alcance decidido por el usuario:** el corpus va tan atrás como el archivo permita — Colombia desde el fondo (primeros documentos: 1948-1949), no el recorte reciente. Todas las series del inventario llevan su rango verificado y su ola de cosecha.
Convenciones: categorías de interferencia **(i)** condicionalidad dura, **(ii)** fijación de agenda / telegrafiado, **(iii)** vigilancia y evaluación, **(iv)** influencia directa sobre ramas del poder. Prioridades: 1 = máxima. **Todos los conteos citados fueron leídos del organismo** (API v3 del D&R, API DSpace del OKR, API del WDI, DPAD descargado); nada es estimado salvo marca explícita.

---

## 1. Método completo y verificabilidad

1. **Vocabulario controlado.** Lista oficial de *Document Type* extraída del formulario avanzado del D&R: https://documents.worldbank.org/en/publication/documents-reports/docadvancesearch (5 familias + instrumentos de préstamo + líneas de producto). El sondeo cubrió el vocabulario completo (~95 rótulos × Colombia + globales + LATAM), no solo la lista hipotética inicial.
2. **API v3 del D&R** (documentada en https://documents.worldbank.org/en/publication/documents-reports/api): `https://search.worldbank.org/api/v3/wds?format=json&<param>&rows=0` → `{"total": N}`. Parámetros verificados en producción: `docty_exact`, `lndinstr_exact`, `prdln_exact`, `count_exact`, `repnb_exact`, `display_title_exact`, `qterm`, `fct`, `rows`, `os`, `srt`, `order`, `fl`. Patrón de conteo país: `...docty_exact=<X>&count_exact=Colombia&rows=0`. Lista legible equivalente: `https://documents.worldbank.org/en/publication/documents-reports/documentlist?countcode=CO&docty_exact=<X>&srt=docdt&order=desc`.
3. **Control de verdad (reproducido por el agente superior):** Program Document + Development Policy Lending + Colombia = **44**; Loan Agreement = 240; ISR = 498; familia CPF = 11.
4. **OKR (DSpace 7):** `https://openknowledge.worldbank.org/server/api/discover/search/objects?f.country=Colombia,equals` → censo estructural (404 items). Facetas: doctype, entityType, country, author, dateIssued, topic, subject, region. Los items llevan `dc.relation.ispartofseries` (identidad de serie), aunque no hay faceta de series.
5. **WDI:** `https://api.worldbank.org/v2/country/COL/indicator/IQ.CPA.MACR.XQ` (veredicto CPIA).
6. **DPAD FY25** (dataset oficial de prior actions): descargado y contado (§6-e).
7. **Calibración de formato/volumen con muestras reales:** PD 2016 = 350 KB TXT; ISR 2026 = 22 KB; SAR 1949 (repnb L74) = 40 KB TXT real; LA moderno = 56 KB TXT; **LA 0018 de 1949: txturl existe pero el TXT está vacío (43 chars de saltos de página)** → regla de cosecha: verificar tamaño y caer a PDF+OCR; LJP (ESW típico) = 240 KB.
8. **Limitación documentada:** el API v3 no expone el campo "Series Name" (solo `src_cit`/`issn`); las series escondidas bajo docty genéricos (MPO, En Breve) se detectaron por `qterm` + facetas y por el metadato OKR; el cosechador debe leer el campo Series Name de la ficha HTML.

---

## 2. Mapa del archivo: familias documentales de la interferencia (Colombia)

**Familia DPL (300 documentos):** PID 75, **Program Document 44**, ISR 37, Loan Agreement 33, ICR Review 24, ICR 21, Minutes 10, Side Letter 10, **Letter of Development Policy 9**, Brief 8, Board Summary 7, Announcement 6.
**Genealogía de instrumentos:** IPF 3241, SIL 666, **DPL 300**, PforR 115, TA 61, APL 46, **SECAL 39, PSAL 34, SAL 18**. Los 53 Program Document = 44 DPL + 5 PSAL + 1 SAL + 1 SECAL + 1 SIL + 1 PforR; el más antiguo verificado: SECAL *Social Sector Adjustment Loan* (repnb 24489, 2002-06-18). La familia SAL/SECAL/PSAL pre-2004 incluye President's Report (5 en SECAL), Loan Agreements y PIDs.
**Agregados de producto:** ESW Colombia = 74 (D&R) y 87 (OKR); Country Engagement Products = 44.

---

## 3. LAS 37 FICHAS (completas)

### Bloque A — Estrategia y diagnóstico: fijación de agenda (categoría ii, con alas iii/iv)

**1. Country Partnership Framework (CPF) — con las antiguas CAS/CPS reclasificadas bajo este rótulo.** El marco de "alianza" con el país, hoy construido sobre el SCD; define las áreas focales que el BM apoyará (y por exclusión las que no). Categorías (ii)+(iii). Cadencia: por ciclo de gobierno. **Colombia: 11 ejemplares, 1997-2024** (genealogía fechada en §4; repnbs 17107, 25129, 42847, 60620, 101552, 187535); LATAM: AR 24, MX 9, BR 8, BO 7, CL 5, PE 4. Verificación: `docty_exact=Country%20Partnership%20Framework&count_exact=Colombia&rows=0`. Literatura: IEG, *World Bank Group Country Engagement: An Early-Stage Assessment of the SCD and CPF Process* (https://ieg.worldbankgroup.org/sites/default/files/Data/Evaluation/files/scd-cpf.pdf); el CPF FY24-27 (repnb 187535) admite el mecanismo: "Flagship ASAs such as the Equity report and the Policy Notes have helped maintain the policy dialogue... **and paving the way for the lending pipeline**" (https://documents1.worldbank.org/curated/en/099020224140520812/txt/BOSIB12dc675790751b288136b0bd72bf99.txt). **Prioridad 1 — ola 1.**

**2. Systematic Country Diagnostic (SCD).** Desde 2014, el diagnóstico donde el BM nombra "las restricciones más críticas" del país — el acto de fijación de agenda previo a toda operación. Categoría (ii). **Colombia: 4** — SCD 2015 (repnb 97878), *SCD Update: Together for a Better Future* (repnb 171460, 2022, ES/EN) y *SCD Information Notice* del "Streamlined Country Diagnostic FY27" (repnb 216407, 2026-10-23, en curso). LATAM: BR 7, PE 3, BO 3, AR 2, CL 2, MX 1. Literatura: IEG 2017 (URL arriba): el SCD "usa datos y métodos analíticos para ayudar a los clientes a identificar las restricciones más críticas"; diseño oficial: https://documents1.worldbank.org/curated/en/732401468327402395/pdf/816970WP0REPLA00Box379842B00PUBLIC0.pdf. **Prioridad 1 — ola 1.**

**3. Country Economic Memorandum (CEM).** El memorando económico: "vista integrada de las prioridades de desarrollo y marco para diseñar estrategias" (sourcebook oficial: https://openknowledge.worldbank.org/server/api/core/bitstreams/e1cd7e9b-c663-5bbb-bb0c-11e5e065941c/content). Categorías (ii)+(iv). **Colombia: 5** — 1987 (repnb 6626), 1989 (7629), 2005 (*The foundations for competitiveness*, repnb 32035), **2024 y 2025 (*Crecer para prosperar*, repnb 196970, serie reactivada)**. LATAM: BR 11, AR 6, PE 4, MX 2, BO 3, CL 1. Literatura: IEG Marruecos — "el BM usó la preparación y diseminación del CEM como plataforma para el diálogo sobre reformas críticas... el CEM dijo verdades incómodas sobre el sistema de justicia, las instituciones de mercado y el capital humano... sustantivamente informó el Nuevo Modelo de Desarrollo" (https://ieg.worldbankgroup.org/evaluations/world-bank-groups-engagement-morocco-2011-21/overview); Laos 2022: tabla de recomendaciones con ministerio responsable y plazo (https://thedocs.worldbank.org/en/doc/8a7600f2559437be138bf15ea6b5263b-0360012022/related/LaosCEMSummaryENG.pdf). **Prioridad 2 — ola 1.**

**4. Public Expenditure Review (PER).** Revisión del gasto público: el BM como revisor externo del presupuesto. Categorías (iv)+(ii). **Colombia: 1** (repnb 25163, 2005-04-18). LATAM: MX 11, PE 11, BR 10, AR 3, CL 1, BO 1. Literatura: el BM los llama "los principales instrumentos que guían e influencian los diálogos de política... para señalar áreas prioritarias de reforma y fijar la agenda de la siguiente fase de planificación presupuestaria" (https://www.worldbank.org/en/programs/boost-portal/publications); PREMnote: "provee un valioso insumo a la estrategia de asistencia al país... avanza hacia operaciones de apoyo presupuestario (préstamos de reforma del gasto público)" (https://documents1.worldbank.org/curated/en/152401468164968937/txt/21255-BRI-REPLACEMENT-premnote20-PUBLIC.txt). **Prioridad 2 — ola 1.**

**5. Development Policy Review (DPR) [docty "Development Policy Review (DPR)"].** Revisión global del BM sobre la política de desarrollo del país. Categorías (ii)+(iii). **Colombia: 2**, ambas 2010 (*Sustainable Colombia*, repnb 70198); LATAM: CL 6, resto 0. **Prioridad 4 — ola 3.**

**6. Policy Note — familia completa de notas de política (incluidas las Notas Sectoriales 2022).** Notas del BM para gobiernos entrantes: "presenta a la recién electa administración colombiana un conjunto de notas de política... representa la vista independiente del Banco" (edición 2007). Categorías (iv)+(ii). **Colombia: 8 con docty Policy Note + 20 Notas Sectoriales de Política (ago-sep 2022, repnbs 175053-176333, bajo Report/Brief) + 11 items OKR (2007-2020)**: *Colombia 2006-2010: A Window of Opportunity* (2007, OKR 10986/19636), *Towards Sustainable Peace* (2014, OKR 10986/21037), *Colombia Policy Notes* (2018, OKR 10986/31992), notas sectoriales 2017 (mercados de capitales, fondos mutuos), *Colombia Turning the Tide* (2020, OKR 10986/34452), *Notas Sectoriales de Política* 2026 (repnb 211622). LATAM: BR 39, PE 8, MX 4, AR 4, CL 5, BO 2. Literatura: el CPF FY24-27 las llama mecanismo que "allanó el camino al pipeline de préstamos"; el ICR del *Second Fiscal Sustainability, Competitiveness and Migration DPF* (ICR00005263): "una serie de policy notes... sirvió de insumo al PND 2018-2022" (https://documents1.worldbank.org/curated/en/144261645546833981/txt/Colombia-Fiscal-Sustainability-Competitiveness-and-Migration-Project.txt). **Prioridad 1 — ola 1.**

**7. Country Climate and Development Report (CCDR).** Diagnóstico insignia clima-desarrollo desde 2022. Categoría (ii). **Colombia: 2** (*Informe sobre Clima y Desarrollo del País*, repnb 184140, 2023-07-21, ES/EN; +1 item OKR). LATAM: AR 13, PE 11, BR 4, MX 1. **Prioridad 3 — ola 2.**

**8. Poverty Assessment / Poverty and Equity Assessment (+ flagships de equidad).** Diagnóstico de pobreza que fija la métrica distributiva. Categoría (ii). **Colombia: 4** (*Poverty Report*, repnb 24524, 2002; *Poverty and Equity Assessment: Trajectories*, repnb 195145, 2024-12, ES/EN; + OKR 10986/42557). Flagships hermanos bajo docty "Report": **Building an Equitable Society in Colombia** (repnb 165522, 2021-10-26, 3 registros + OKR 10986/36535 — el "Equity report" que cita el CPF FY24-27), **Colombia - Regional Disparities and the Road to Integration** (repnb 207126, 2025-12-08), **Poverty and Shared Prosperity in Colombia** (repnb 137861, 2019, papel de fondo de las Policy Notes). **Prioridad 3 — ola 2.**

**9. Financial Sector Assessment Program (FSAP).** Evaluación (con el FMI) del sector financiero. Categorías (iii)+(ii). **Colombia: 3** (2016, repnb 104335; 2022, repnbs 170349/170674). **Prioridad 4 — ola 3.**

**10. Diagnósticos fiduciarios: CFAA y CPAR.** Evaluaciones de gestión financiera y compras públicas; alimentaron condicionalidad de ajuste. Categorías (iii)+(ii). **CFAA Colombia: 2 (repnb 31915); CPAR: 1 (repnb 33260)**, ambos 2005. Literatura: catálogo de instrumentos PFM (https://assets.publishing.service.gov.uk/media/57a08965e5274a27b2000071/hdq1215.pdf). **Prioridad 4 — ola 3.**

**11. Law and Justice Study.** Estudios del BM sobre ley y justicia — recomendaciones directas de codificación. Categoría **(iv)**. **Colombia: 2**: *Creditor Rights and Insolvency Proceedings* (repnb 69542, 2006-05, ES/EN; TXT EN ya local: `ljp_69542.txt`). Evidencia textual y huella en la ley: §5. Serie hermana: Legal and Judicial Sector Assessment (16 globales, 0 Colombia). **Prioridad 2 (1 dentro de la categoría iv) — ola 1.**

**12. Corpus ESW histórico: Pre-2003 Economic or Sector Report y otros ESW.** Categoría (ii) histórica. **Colombia: 132** (1948-2010; más antiguo: *The Colombian economy*, repnb L31, 1948-03-25; ej.: *Violence in Colombia*, repnb 18652, 1999; *Social Safety net assessment*, repnb 22255, 2002; *Informality in Colombia*, repnb 42698). Menores: Country Environmental Analysis 1, General Economy/Macro/Growth Study 4, PSD/Privatization 1, Social Analysis 2. **Prioridad 3 — ola 2.**

### Bloque B — Condicionalidad dura: condiciones atadas a dinero (categoría i)

**13. Loan Agreement (con familia: Guarantee Agreement 110, Financing Agreement 5, Credit Agreement 1, Side Letter 10).** El contrato legal: "los prior actions son los términos legales, como se definen en el acuerdo de préstamo" (página oficial DPF: https://projects.worldbank.org/en/what-we-do/products-and-services/financing-instruments/development-policy-financing). **Colombia: 240**, 1949-2026 (Loan 0018 *Agricultural Machinery*, 1949; L7259-CO del PSAL 2004; recientes 9777/9880/9896-CO). Verificación: `docty_exact=Loan%20Agreement&count_exact=Colombia`. **Prioridad 2 — ola 1 (lotes por década).**

**14. Letter of Development Policy (LDP).** La carta-programa del gobierno publicada por el BM — enunciación estatal capturada por el género del Banco. Categorías (i)+(iv). **Colombia: 9**, 2014-2020 (Loans 8455, 8806, 8961 con GCFF, 9165-CO). **Prioridad 2 — ola 1.**

**15. President's Report + Memorandum & Recommendation of the President.** Documentos con que la Presidencia propone la operación al Directorio (con sus condiciones). **Colombia: 12 + 134** (President's Report 1972-2001: P7337 *Financial Sector Adjustment* 1999, P7437 *Policy Based Guarantee* 2001, P7483 *Structural Fiscal Adjustment* 2001; M&R 1949-1997, repnbs AP12→P7135). **Prioridad 4 — ola 3 (fondo).**

**16. Staff Appraisal Report (SAR).** Predecesor del PAD (~1949-1999). Categorías (i)+(ii) histórica. **Colombia: 137** (1949-07-22, repnb L74, TXT nativo verificado de 40 KB → 1996, repnb 14901). **Prioridad 3 — ola 2 (fondo).**

**17. Project Appraisal Document (PAD).** Valoración de operaciones de inversión — que también porta condiciones de política. **Colombia: 80** (1997-2026). Literatura: OPCS, *Policy Conditions in World Bank Investment Lending: A Stocktaking* (repnb 36924: https://documents1.worldbank.org/curated/en/410831468333266132/pdf/36924.pdf). **Prioridad 3 — ola 2.**

**18. Program Information Document (PID).** La antesala pública de las DPO. Categorías (i)+(ii). **Colombia: 81** (2004-2026; ej. PID del *Second Programmatic Labor Reform and Social Sector Adjustment Loan*, 2004). BIC lo lista en la ruta del activista: https://globalforestcoalition.org/wp-content/uploads/2010/12/Bank-Information-Center-World-Bank-Toolkit-for-Activists1.pdf. **Prioridad 3 — ola 2.**

**19. Project Information Document.** El PID paralelo de inversión (pipeline). **Colombia: 163** (1997-2026). **Prioridad 4 — ola 3.**

**20. Project Paper.** Reestructuraciones y renegociación de condiciones. **Colombia: 138** (2007-2026). **Prioridad 4 — ola 3.**

**21. Familia Program-for-Results.** Instrumento post-2012, desembolso contra resultados verificados. **Colombia: 115 documentos** (2017-2026): ISR 27, Auditing 14, ESSA 14, Project Paper 11, Agreement 10, Program Appraisal Document 2, PforR Technical Assessment 2. **Prioridad 4 — ola 3.**

### Bloque C — Vigilancia y evaluación (categoría iii)

**22. Implementation Status and Results Report (ISR).** La máquina de vigilancia semestral del cumplimiento estatal, incluidas las DPL (37 de los ISR colombianos vigilan operaciones DPL). **Colombia: 498** (2010-2026; viva: ISR08919/09026/09146, oct-nov 2026). Calibrado: 22 KB/doc. **Prioridad 2 — ola 1 (descarga completa por lotes anuales; primer sub-lote: ISRs de DPL).**

**23. Implementation Completion and Results Report + ICR Review (IEG).** Evaluación de cierre: verifica si las condiciones se cumplieron. **Colombia: 118 + 110** (1994-2026; ej. ICR00500 *Green and Resilient DPO Series 1 and 2*, 2026). **Prioridad 3 — ola 2.**

**24. Project Performance Assessment Report (PPAR, IEG).** Evaluación independiente a fondo — incluye el veredicto de la condicionalidad misma. **Colombia: 53** (1974-2020): PPAR tricountry de reforma judicial (repnb 55277), *Programmatic Productive and Sustainable Cities DPLs* (repnb 144224, 2020, outcome satisfactory: https://ieg.worldbankgroup.org/reports/colombia-programmatic-productive-and-sustainable-cities-development-policy-loans), *DRM DPL con Cat DDO* (repnb 114745, 2017: https://ieg.worldbankgroup.org/sites/default/files/Data/reports/ppar-colombiadisaster-07182017.pdf). **Prioridad 3 — ola 2.**

**25. IEG Evaluation.** Evaluaciones del IEG taggeadas Colombia. **Colombia: 10, todas ≤1991** (*Bank operations in Colombia: an evaluation*, repnb Z18, 1972; power sector 1990; educación 1980/1989). No existe evaluación de país moderna (veredicto §6-c). **Prioridad 5 — ola 3.**

**26. Ciclo CAS/CPS: CAS Progress Report + CAS Public Information Note + CAS Completion Report Review.** Progreso y cierre (con revisión IEG) de las estrategias de país. **Colombia: 4 + 1 + 2** (CASPR repnbs 19805/1999, 32999/2005, 52878/2010, 83966/2014; CASCR Review repnbs 43224/2008 y 63380/2011). **Prioridad 3 — ola 2.**

**27. CPF Completion and Learning Review: Validation y Review (IEG).** Validación independiente del cierre del ciclo CPF. **Colombia: 2** (repnb 104312, 2016; repnb 187460, 2023-10-25, valida el ciclo FY17-23 cuyo CLR no está divulgado — §6-a). **Prioridad 3 — ola 2.**

### Bloque D — Investigación y corpus LATAM (categorías ii/iii)

**28. Policy Research Working Paper (PRWP).** Serie insignia de investigación del BM (WPS-xxxx): produce la "evidencia" que citan SCD/PD. **Colombia: 159** (1988-2026; WPS33 → WPS11486). **Prioridad 4 — ola 3.**

**29. Working Paper (Numbered Series).** Working papers numerados regionales/sectoriales. **Colombia: 104** (1967-2018). **Prioridad 5 — ola 3.**

**30. World Development Report (WDR).** Telegrafía global de segundo orden. **447 globales, 0 taggeados Colombia.** **Prioridad 5 — no se cosecha (global).**

**31. Poverty Reduction Strategy Paper (PRSP) + Joint Staff Assessment (JSA).** Estrategia nacional de pobreza bajo marco BM-FMI con aval conjunto del staff ("evalúa si el PRSP constituye una base sólida para asistencia concesional... y alivio HIPC": https://documents1.worldbank.org/curated/en/130281468762592482/pdf/306440DC200100010.pdf). **Colombia 0; global 344; LATAM-IDAI: Bolivia 2, Honduras 5** (+Nicaragua, Guyana; HIPC Completion Point Bolivia 2). El JSA no existe como docty (0 globales). ODI, reporte de los 4 HIPC de ALC: http://cdn-odi-production.s3-website-eu-west-1.amazonaws.com/media/documents/5482.pdf. **Prioridad 5-CO / 3-LATAM — extensión futura.**

**32. En Breve.** Serie insignia de notas de política ALC del BM (bilingüe ES/EN), escondida bajo docty Brief. Categorías (ii). **Colombia: 27 registros (14 repnbs), 2002-07-01 → 2008-03-01** (enumeración completa: repnbs 26714 Magdalena Medio; 26720 trabajo infantil BO/CO; 26905 protección social; 26911 servicios a bajos ingresos; 53804 préstamos de ajuste programático; 29647 Antioquia educación; 30730 agua/saneamiento; 30734 política agraria; 33197 líderes indígenas; 34212 exclusión financiera; 37047 investigación agrícola; 39512 estudiantes de bajos ingresos; 53808 convocatoria agrícola; 44687 educación terciaria BR/CO/MX). **Sin TXT en D&R (verificado): PDF + pdftotext.** **Prioridad 4 — ola 3.**

### Bloque E — Series propias verificadas fuera del sistema de docty del D&R

**33. Development Policy Actions Database (DPAD).** Dataset oficial de TODAS las prior actions de DPO desde FY2005 (OPCS, actualización anual): https://thedocs.worldbank.org/en/doc/0da9a60f674a6d1ccfac1f5b75df539c-0290012026/original/DPAD-database-FY25-external.xlsx — **ya local** (`DPAD_FY25.xlsx`). Estructura: 8 hojas; "DPF database" (36 operaciones Colombia FY05-FY25, suma "# Prior Actns" = 280); "Prior Actions up to FY24" + "Prior Actions database FY25" (una fila por acción con texto completo). **Conteo Colombia por FY (leído): 2004:36, 2005:30, 2006:9, 2007:18, 2008:5, 2009:6, 2010:24, 2011:0, 2012:7, 2013:20, 2014:7, 2015:15, 2016:17, 2017:10, 2018:9, 2019:10, 2020:16, 2021:21, 2022:32, 2023:18, 2024:0*, 2025:15 — TOTAL 325 filas** (≈315 únicas por proyecto+texto; *la op FY24 reporta 8 prior actions en la hoja de operaciones sin filas en la hoja de acciones; FY2011 sin filas; las columnas "Retro" re-listan acciones por revisión retroactiva). Operaciones recientes: *Equitable and Green Path DPF II* (P180927, FY25), *Fourth DRM DPL con Cat DDO* (P181256, FY25). **Prioridad 1 como herramienta (ola 1, ya local).**

**34. Country Policy and Institutional Assessment (CPIA).** Puntuación anual de "calidad" de políticas e instituciones (~135 prestatarios); condiciona la asignación IDA (68% al clúster de gobernanza). **No es serie del D&R** (docty 0; qterm Colombia 0) y **no es variable de rastreo para Colombia**: WDI `IQ.CPA.MACR.XQ` = valores None 2015-2025 (verificado; control Bolivia solo 2015) — prestatario IBRD sin puntajes divulgados por país. Opera como disciplina de fondo: "informa las estrategias de asistencia al país" y "una herramienta muy efectiva para provocar debate" (Riegner, JIEL 19(1), 2016: https://academic.oup.com/jiel/article/19/1/1/2357944); IEG, *CPIA: An Evaluation* (https://ieg.worldbankgroup.org/sites/default/files/Data/reports/cpia_eval.pdf); Böll (IBRD no divulgados: https://us.boell.org/en/2010/08/16/country-policy-and-institutional-assessment-cpia-and-allocation-ida-resources); AfDB (fórmula "16 veces más sensible" a las variables de política: https://www.afdb.org/sites/default/files/documents/publications/commodities_brief_-_is_there_a_case_for_reforming_the_country_policy_and_institutional_assessment_cpia_as_an_aid_allocation_tool.pdf). **Prioridad 5 — no se cosecha.**

**35. Macro Poverty Outlook (MPO).** Monitoreo macro-pobreza semestral (149 países; 29 ALC: https://www.worldbank.org/en/publication/macro-poverty-outlook). Categoría (iii): telegrafía semestral ("the new government inherits a demanding agenda"). **En el D&R está archivado bajo docty Brief** (Series Name "Macro Poverty Outlook (MPO)"): **14 Briefs Colombia, abr-2022 → oct-2026** (repnbs 170636, 176874/176915, 181300, 188898, 194012, 213353, 216014; notas + datasheets). **Pre-2022 verificado: las notas Colombia 2020-2021 existen solo como PDF en thedocs** (mpo-col.pdf abr-2021: https://thedocs.worldbank.org/en/doc/5fbaa6d75898ebeec22970f3f36a8a90-0350082021/original/mpo-col.pdf; compilaciones mpo-sm20-lac/mPo-sm21-lac). Faltan en D&R: oct-2023 y abr/oct-2025 (recuperar de compilaciones mpo-*-lac.pdf). **Prioridad 3 — ola 2.**

**36. Doing Business (serie discontinuada, 2003-2021).** El ranking anual de clima de negocios — la vigilancia que induce reformas; **discontinuada el 16-sep-2021** tras irregularidades 2018/2020 (https://www.worldbank.org/en/news/statement/2021/09/16/world-bank-group-to-discontinue-doing-business-report; CRS: https://www.congress.gov/crs_external_products/IF/PDF/IF11959/IF11959.2.pdf). Categorías (iii)→(iv). Colombia: el propio BM presumió el mecanismo — *Doing Business 2013*: "la mayoría de las reformas relacionadas con DB han estado anidadas en programas más amplios de competitividad, **como en Colombia**, Kenia y Liberia" (https://www.gov.br/casacivil/pt-br/assuntos/governanca/regulacao/documentos/biblioteca-internacional/2013/relatorio-doing-business-2013.pdf); ranking 79 (2006) → 45 (2012) → 67/190 (DB2020). Archivo: **12 items OKR** (D&R 0): *Doing Business in Colombia 2010* (subnational, 10986/13425) + economy profiles 2012-2019 + Enterprise Surveys. IEG: "poder sustancial para motivar reformas" (https://ieg.worldbankgroup.org/evaluations/development-effectiveness-use-doing-business-indicators); estudio *J. Comp. Econ.*: sin efecto en PIB, "box-ticking" (https://www.sciencedirect.com/science/article/pii/S014759672300032X). **Prioridad 3 (histórico) — ola 2.**

**37. Development Committee papers — CERRADO por decisión del superior.** Foro ministerial conjunto BM-FMI (25 ministros de hacienda/desarrollo), semestral; telegrafía de doctrina a los ministros (incl. los de ALC). Publicado en https://www.devcommittee.org/en/devcommittee/documents (2.204 declaraciones listadas); no es docty del D&R; historia: https://documents1.worldbank.org/curated/en/794401468779989373/pdf/The-Development-Committee-its-origins-and-achievements-1974-1990.pdf; ahí se endosaron las *Good Practice Principles* de condicionalidad (2005) — ver OPCS *Conditionality in DPL* 2007 (repnb 41581). Ficha documentada de segundo orden; no entra al corpus.

---

## 4. Genealogía CPF completa (Colombia, 1997-2024)

| # | Fecha | repnb | Idioma | Título | Era |
|---|---|---|---|---|---|
| 1 | 1997-10-15 | 17107 | EN | Colombia - Country Assistance Strategy | CAS |
| 2 | 2002-12-24 | 25129 | EN | Colombia - Country assistance strategy | CAS |
| 3 | 2008-03-04 | 42847 | EN | Colombia - Country partnership strategy | CPS |
| 4 | 2008-03-04 | 42847 | ES | Alianza estratégica con la República de Colombia | CPS |
| 5 | 2011-06-12 | 60620 | EN | CPS FY2012-2016 (Vol. 1) | CPS |
| 6 | 2011-06-21 | 60620 | ES | CPS FY2012-2016 (Vol. 1) | CPS |
| 7 | 2013-01-01 | 60620 | ES | CPS FY2012-2016 (Vol. 2) | CPS |
| 8 | 2016-02-23 | 101552 | EN | CPF FY16-21 | CPF |
| 9 | 2024-01-01 | 187535 | ES | Marco de Alianza País - Resumen Ejecutivo | CPF FY24-27 |
| 10 | 2024-01-01 | 187535 | EN | CPF FY24-27 | CPF |
| 11 | 2024-02-01 | 187535 | ES | Marco de Alianza con el País AF24-27 (principal) | CPF |

**27 años de fijación de agenda continua, un marco por ciclo de gobierno (1997, 2002, 2008, 2011, 2016, 2024); traducción oficial al español desde 2008.** Hueco documentado: del ciclo FY16-21 no hay PLR ni CLR divulgados — solo la Validación IEG (repnb 187460, 2023).

---

## 5. Categoría (iv) judicial/legislativa — evidencia textual

**El Law and Justice Study repnb 69542** (*Colombia - Creditor Rights and Insolvency Proceedings*, "Final Version - May 12, 2006", autor Adolfo Rouillon, LEGPS; TXT íntegro local: `ljp_69542.txt`, 240.346 caracteres) recomienda, con prioridades, un plan de reforma legal e institucional **sobre el proyecto de ley en trámite**:

- "The paper concludes with **prioritized recommendations for a plan of legal and institutional reform**..."
- "**Applying the recommendations to Senate Bill 207/05 (Insolvency Regime)** makes it possible to identify the strengths of the Bill, as well as refinements that might be considered so as to reduce the legal uncertainty, which limits the growth of banking credit in Colombia."
- "**The procedural legislation must be reformed** so that executory proceedings lead to genuine enforcement, mainly by the limitation of defenses and appeals, simplification of the procedure for the seizure and auction of assets, and provision of sanctions against malicious litigants."
- "**Enforcement mechanisms with minimum judicial intervention should be created.**"

**Huella:** el proyecto 207/05 fue sancionado siete meses después como **Ley 1116 de 2006** (27-dic-2006, Régimen de Insolvencia Empresarial; deroga el Título II de la Ley 222 de 1995; incorpora la Ley Modelo CNUDMI; texto oficial: http://www.secretariasenado.gov.co/senado//basedoc/ley_1116_2006.html). La cadena temporal es un hecho archivístico; la atribución causal pertenece a la fase de codificación del trámite legislativo.

**La operación de reforma judicial colombiana (familia completa, verificada):** Grant japonés TF025605 "Judicial Reform Project" (1998-11-03) → PID (PID10603, 2001-08-06) → PAD (repnb 23184, 2001-11-08) → Loan Agreement L7081-CO + Project Agreement (2001-12-04) → ICR Review (ICRR12726, 2007-09-25) → **PPAR tricountry** (repnb 55277, 2010-06-30: "Ecuador - Judicial Reform Project, Guatemala - Judicial Reform Project, and Colombia - Judicial Conflict Resolution Improvement Project"). Más la publicación *Judicial reform: a process of change through pilot courts* (repnb 20176, 1999; Ucrania/Colombia/Argentina/Perú).

**Descartes con conteo leído:** "Casas de Justicia" = 0 documentos; SAR+justice = 1 (Bogotá Power 1960, falso positivo); IEG Evaluation Colombia = 10, todas ≤1991.

---

## 6. Cierres con veredicto (iter 2 y 3)

- **(a) CLR/PLR del ciclo FY16-21(→23):** NO divulgados (docty "Completion and Learning Review" = 0 Colombia; qterm solo devuelve la Validación 187460 y el Review 104312; OKR país=Colombia = 0). Ruta: solicitud ATI (https://www.worldbank.org/en/access-to-information). Fuera de cosecha automática.
- **(b) MPO Colombia pre-2022:** SÍ existieron, solo como PDF en thedocs — verificadas la nota abr-2021 (mpo-col.pdf) y las compilaciones LAC Spring 2020/2021 (que contienen la sección Colombia); D&R solo archiva Briefs desde abr-2022. El plan añade las ediciones thedocs + las faltantes (oct-2023, abr/oct-2025) vía compilaciones mpo-*-lac.pdf.
- **(c) IEG Colombia:** no existe Country Program Evaluation moderna posterior a 1972 — verificado contra el buscador del propio IEG (site:ieg.worldbankgroup.org: PPARs, working papers de evaluación de impacto [Familias en Acción], diagnóstico SINERGIA, caso GEI; ninguna CPE) + D&R (IEG Evaluation Colombia = 10, todas ≤1991) + la definición de CPE del programa de trabajo IEG (https://ieg.worldbankgroup.org/sites/default/files/Data/reports/iegworkprogramfy24-26.pdf). La evaluación de ciclo corre por CASCR Review y CLR Validation.
- **(d) Diff D&R↔OKR de flagships:** *Building an Equitable Society* (OKR 10986/36535 = D&R repnb 165522 en 3 registros/volúmenes: misma obra); *PEA* (OKR 10986/42557 = D&R 195145 + antecesor 24524); *Policy Notes* (OKR 11 items 2007-2020 **complementarios**, no duplicados, de los 8 docty Policy Note D&R y las 20 Notas Sectoriales 2022); *Doing Business* (OKR 12, D&R 0). **Cruce de los 87 ESW OKR:** 4/87 con gemelo por título exacto (`display_title_exact`) — los títulos D&R añaden subtítulos/volúmenes; conclusión: cosechar la copia OKR (versión final open-access) por handle y mantener D&R para documentos operativos. Listas completas en `okr_flagships.json` y `esw_diff.json`.
- **(e) DPAD FY25:** estructura confirmada y conteo entregado (§ ficha 33) sin codificar contenido.
- **(iter-2) "Equity report"** = *Building an Equitable Society in Colombia* (repnb 165522, 2021); el PEA 195145 (2024) es su sucesor formal. **"Colombia Economic Monitor" NO fue serie** (D&R 0 docty / OKR 0 / web 0: la página país lista Poverty Assessment, Regional Disparities y CEM como productos clave — https://www.worldbank.org/ext/en/country/colombia). **CPIA no es variable de rastreo para Colombia** (WDI nulo 2015-2025).

---

## 7. Matriz serie × etapa del ciclo de interferencia

Etapas: **P**=preocupación · **N**=nombrada · **R**=proyecto radicado · **T**=en trámite · **S**=sancionada · **G**=reglamentada · **F**=fallida · **X**=inexequibilidad. Prio = prioridad de incorporación al corpus; ola = lote del plan de cosecha.

| Serie | Cat. | Etapas | Prio/Ola | Rango Colombia | # |
|---|---|---|---|---|---|
| Program Document (referencia) | i,ii | N,S,G,F | 1 / 1 | 2002-2025 | 53 |
| Country Partnership Framework | ii | N (S/F del ciclo previo) | 1 / 1 | 1997-2024 | 11 |
| Systematic Country Diagnostic | ii | P,N | 1 / 1 | 2015-2026 | 4 |
| Policy Notes (familia) | iv,ii | N | 1 / 1 | 2007-2026 | 8+20+11 |
| DPAD (herramienta) | i | S,G (registro) | 1 / 1 (ya local) | FY05-FY25 | 325 filas |
| Country Economic Memorandum | ii,iv | P,N | 2 / 1 | 1987-2025 | 5 |
| Public Expenditure Review | iv | P,N (presupuesto) | 2 / 1 | 2005 | 1 |
| Law and Justice Study | iv | **N,R,T** (X como riesgo) | 2 / 1 | 2006 | 2 |
| Letter of Development Policy | i,iv | N | 2 / 1 | 2014-2020 | 9 |
| Loan Agreement (familia) | i | S,G | 2 / 1 | 1949-2026 | 240+116 |
| ISR | iii | T,G,F | 2 / 1 | 2010-2026 | 498 |
| Pre-2003 ESR | ii | P,N | 3 / 2 | 1948-2010 | 132 |
| Project Appraisal Document | i | N | 3 / 2 | 1997-2026 | 80 |
| Program Information Document | i,ii | N | 3 / 2 | 2004-2026 | 81 |
| ICR + ICR Review | iii | S,G,F | 3 / 2 | 1994-2026 | 228 |
| PPAR | iii | S,G,F (incluye judicial) | 3 / 2 | 1974-2020 | 53 |
| Ciclo CAS/CPS | ii,iii | N + S/F | 3 / 2 | 1999-2014 | 7 |
| CLR Validation/Review | iii | S,F | 3 / 2 | 2016-2023 | 2 |
| CCDR | ii | P,N | 3 / 2 | 2023 | 2 |
| PEA + flagships de equidad | ii | P,N | 3 / 2 | 2002-2025 | ~11 |
| MPO | iii | P,N (semestral vivo) | 3 / 2 | 2020-2026 | 14+thedocs |
| Doing Business (OKR) | iii,iv | N→S/G | 3 / 2 | 2010-2019 | 12 |
| Staff Appraisal Report | i,ii | N | 3 / 2 | 1949-1996 | 137 |
| DPR / FSAP / fiduciarios | ii,iii | N / P,N | 4 / 3 | 2005-2022 | 2+3+3 |
| En Breve | ii | P,N | 4 / 3 | 2002-2008 | 27 |
| ProjectID / Project Paper / PforR | ii,i | N / N,T / G | 4 / 3 | 1997-2026 | 163+138+115 |
| President's Report + M&R | i | N | 4 / 3 | 1949-2001 | 146 |
| PRWP / WP Numbered | ii | P,N / P | 4-5 / 3 | 1967-2026 | 263 |
| IEG Evaluation | iii | S,F | 5 / 3 | 1972-1991 | 10 |
| OKR ESW (87) | ii | P,N | 3* / 3 | 2007-2025 | 87 |
| WDR / PRSP / CPIA / DC papers | ii/iii | P global / N / — / P doctrina | 5 / no cosecha | global-LATAM | — |

*Los OKR ESW entran en ola 3 por costo de descarga, con prioridad de contenido 3.

---

## 8. Descartes con evidencia (tabla definitiva)

| Candidato | Veredicto | Evidencia leída |
|---|---|---|
| Colombia Economic Monitor | **No fue serie** | D&R: docty "Economic Update" 0 globales; "Economic Updates and Modeling" 173 globales, 0 Colombia (Asia/MENA: Laos 38, Malasia 29); OKR país=Colombia frase "Economic Monitor" = 0; página país sin monitor. |
| PSIA | Enfoque, no serie | "PSIA is a systematic analytic approach, **not a separate product**" (User's Guide: https://documents1.worldbank.org/curated/en/278581468779694160/pdf/304050ENGLISH01ers0Guide01may020031.pdf); docty 0; incrustada en PAD/PD/Report/WP (faceta qterm-PSIA Colombia: PAD 23, ICR 22, PRWP 19, PD 19); evaluación IEG: https://openknowledge.worldbank.org/entities/publication/5b20887f-2627-5688-9fba-23e85f50eb4b |
| CAS/CPS como doctys | No existen | 0 globales; reclasificadas bajo CPF (§4). |
| PLR y CLR FY16-21 | No divulgados | 0 en D&R y 0 en OKR (país=Colombia); ruta ATI. |
| Country Program Evaluation | Docty inexistente; sin CPE moderna de Colombia | 0 globales; IEG Evaluation Colombia = 10 (todas ≤1991); buscador IEG sin CPE (§6-c). |
| CPIA como serie/variable de rastreo | No (disciplina de fondo) | docty 0; WDI COL nulo 2015-2025 (§ ficha 34). |
| Doing Business como serie viva | Discontinuada 2021; archivo OKR | § ficha 36. |
| Joint Staff Assessment | No es docty | 0 globales; anexo a PRSP. |
| "Casas de Justicia" | Sin serie documental | qterm = 0. |
| Series globales sin presencia colombiana | Reales, marginales | Interim Strategy Note 85, Human Capital Review 62, DeMPA 67, ICA 129, CGA 49, IGR 37, Legal & Judicial Sector Assessment 16, Public Investment Review 15, Country Engagement Note 24, Country Growth and Jobs 21, Transitional Support Strategy 21, CPPR 20, Risk & Vulnerability 24, Tranche Release 78, Country Re-engagement 8, CPSD 163, Technical Annex 277, Evaluation Memorandum 695, Monthly Operational Summary 757. |

---

## 9. Protocolo de citación (fijado para todo el proyecto)

1. **Documento del corpus:** `repnb + Título (fecha) + URL documentdetail + ruta local`. La URL documentdetail se toma del campo `url` del registro API v3 (`fl=display_title,docdt,repnb,txturl,url`); la ruta local es `data/raw/<serie>/<repnb>.txt` (o `.pdf` si no hay TXT).
2. **Ejemplo:** `[PD-107992] Colombia - First Programmatic Territorial Development Policy Financing (2016-11-02) — https://documents.worldbank.org/en/publication/documents-reports/documentdetail/<id-del-registro> — data/raw/program_document/107992.txt`.
3. **Items OKR:** handle `https://openknowledge.worldbank.org/handle/<handle>` + serie declarada (`dc.relation.ispartofseries`) + ruta local.
4. **Conteos:** citar la URL API exacta re-ejecutable (patrones §1); el conteo se re-verifica en vivo al cosechar.
5. **TXT del D&R = OCR sin corregir del propio archivo:** citar como tal; marcar `ocr=true` cuando el PDF escaneado haya requerido OCR propio (regla: TXT <1 KB → PDF; pre-~1995 probable escaneo — verificado con LA 0018 de 1949 vacío y SAR L74 de 1949 con TXT real de 40 KB).
6. **Leyes/normas colombianas** citadas contra fuente oficial (p. ej. Secretaría del Senado) y **sin** atribución causal al BM salvo evidencia textual (§5).

---

## 10. Plan de cosecha

La especificación operativa vive en **`plan_de_cosecha.json`** (machine-readable, consumido por el cosechador del repo) y su gemelo **`plan_de_cosecha.md`**: 36 entradas cosechables (11/12/13 por ola) + 5 excluidas; ~2.580 documentos, ~430 MB, ~100M tokens, fondo 1948/1949-2026; enumeraciones verificadas embebidas (CPF 11, SCD 4, CEM 5, En Breve 14 repnbs/27 registros, MPO 14 Briefs, Notas Sectoriales 20, OKR handles); política de formato y "ya local" marcados (ljp_69542.txt, DPAD_FY25.xlsx).

---

## 11. Evidencia y reproducibilidad (workspace /workspace/series_bm/)

`INVENTARIO_SERIES_ITER1.md`, `INVENTARIO_SERIES_ITER2.md`, `INVENTARIO_FINAL.md` (este), `plan_de_cosecha.json`/`.md`, `sondeo_faseA.json` (105 conteos), `faseC.json` (ejemplares/fechas/LATAM), `enum_y_formato.json` (enumeraciones + sondas de formato), `okr_censo.json`/`okr_censo_pais.json` (censo OKR), `okr_flagships.json` (flagships + ESW 87), `esw_diff.json` (cruce ESW), `dpad_colombia_conteos.json` + `DPAD_FY25.xlsx`, `ljp_69542.txt`, `calib_*.txt` (muestras de calibración), `api/*.json` (todas las respuestas crudas), `urls_*.txt` (consultas re-ejecutables).

---

## 12. Preguntas abiertas (residuales, fuera de este inventario)

1. **ATI del CLR y del PLR del ciclo FY16-21(→23)** — gestión del usuario; su texto cerraría la matriz de etapas del ciclo más reciente.
2. **Codificación del DPAD** (fase posterior del pipeline): dedup por Retro (325 filas vs 280 declaradas), hueco FY24 (8 declaradas, 0 filas), cruce texto-a-texto contra los 53 Program Document.
3. **Cosecha operativa** según `plan_de_cosecha.json`: el cosechador debe capturar el campo Series Name de la ficha HTML (MPO y En Breve viven como Briefs) y re-verificar conteos en vivo.
4. **MPO:** recuperar ediciones faltantes (oct-2023, abr/oct-2025) y pre-2022 de las compilaciones thedocs (mpo-*-lac.pdf).
5. **Cruce ESW por repnb** (4/87 por título exacto): requiere normalización de títulos o el número de reporte en metadatos OKR.
6. **LATAM comparativo** (Bolivia-Honduras-Nicaragua: PRSP/HIPC; conteos por país ya entregados) cuando el superior active esa extensión.
7. Si el IEG publicara una CPE colombiana, actualizar la ficha 25 (confirmación negativa entregada el 2026-12-05).

*Fin del inventario (iteración 3 de 3). Todo conteo y cita es re-ejecutable con los patrones de §1 y los archivos de §11.*
