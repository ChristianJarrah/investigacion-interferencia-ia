# PLAN DE COSECHA — CORPUS COLOMBIA (FONDO 1948/1949-2026)

Versión 1.0 (2026-12-05). Gemelo legible de `plan_de_cosecha.json` (fuente de verdad machine-readable).
Consumidor: cosechador genérico del repo (API v3 → TXT/PDF). Reglas de formato y citación al final.

| Ola | Serie | Vía | Rango | # esperado | Destino | Vol. est. (MB) | Tokens aprox | Formato |
|---|---|---|---|---|---|---|---|---|
| 1 | Program Document | docty_exact D&R | 2002-2025 (mas antiguo verificado: SECAL 'So | 53 | data/raw/program_document/ | 18.6 | 4,600,000 | TXT nativo (txturl); PDF como respaldo |
| 1 | Country Partnership Framework (familia CAS/CPS/CPF) | docty_exact D&R + enumeracion repnb | 1997-2024 | 11 | data/raw/country_partnership_framework/ | 13 | 3,200,000 | TXT nativo; algunos volumenes solo PDF |
| 1 | Systematic Country Diagnostic | docty_exact D&R + enumeracion | 2015-2026 (aviso 'Streamlined Country Diagno | 4 | data/raw/systematic_country_diagnostic/ | 6 | 1,500,000 | TXT nativo |
| 1 | Policy Notes (familia completa) | 3 vias: (1) docty_exact Policy Note D&R; (2) qterm 'Notas Se | 2007-2026 | 8 + 20 + 11 OKR | data/raw/policy_notes/ | 11 | 2,700,000 | TXT nativo donde exista; OKR items = PDF (descarga p |
| 1 | DPAD (Development Policy Actions Database) | dataset ya descargado (referencia) | FY05-FY25 | 36 operaciones / 325 filas | data/raw/dpad/ | 3.3 | 0 | XLSX |
| 1 | Country Economic Memorandum | docty_exact D&R + enumeracion | 1987-2025 (serie reactivada: 'Crecer para pr | 5 | data/raw/country_economic_memorandum/ | 4 | 1,000,000 | TXT nativo |
| 1 | Public Expenditure Review | docty_exact D&R | 2005 | 1 | data/raw/public_expenditure_review/ | 0.8 | 200,000 | TXT nativo |
| 1 | Law and Justice Study | docty_exact D&R | 2006 | 2 | data/raw/law_and_justice_study/ | 0.5 | 60,000 | TXT nativo (verificado) |
| 1 | Letter of Development Policy | docty_exact D&R | 2014-2020 (Loans 8455/8806/8961/9165-CO) | 9 | data/raw/letter_of_development_policy/ | 0.3 | 75,000 | TXT nativo |
| 1 | Loan Agreement | docty_exact D&R, ESTRATEGIA DE LOTES POR DECADA | 1949-2026 (Loan 0018, Agricultural Machinery | 240 | data/raw/loan_agreement/ | 36 | 9,000,000 | TXT nativo CON VERIFICACION DE TAMANO: el LA 0018 de |
| 1 | Implementation Status and Results Report | docty_exact D&R, lotes anuales | 2010-2026 (viva: ISRs de nov-2026) | 498 | data/raw/implementation_status_results_report/ | 11 | 2,700,000 | TXT nativo (calibrado: 22KB/doc) |
| 2 | Pre-2003 Economic or Sector Report | docty_exact D&R, lotes por decada | 1948-2010 (mas antiguo: 'The Colombian econo | 132 | data/raw/pre2003_esr/ | 26 | 6,500,000 | TXT nativo; fondo 1948-1960 verificar tamano y caer  |
| 2 | Project Appraisal Document | docty_exact D&R | 1997-2026 | 80 | data/raw/project_apraisal_document/ | 40 | 10,000,000 | TXT nativo |
| 2 | Program Information Document | docty_exact D&R | 2004-2026 | 81 | data/raw/program_information_document/ | 12 | 3,000,000 | TXT nativo |
| 2 | Implementation Completion and Results Report + ICR Review | docty_exact D&R (dos consultas) | 1994-2026 | 118 + 110 | data/raw/icr/ | 57 | 14,000,000 | TXT nativo |
| 2 | Project Performance Assessment Report (IEG) | docty_exact D&R | 1974-2020 | 53 | data/raw/ppar/ | 26 | 6,500,000 | TXT nativo |
| 2 | Ciclo CAS/CPS: CAS Progress Report + CAS PIN + CASCR Review | docty_exact D&R (tres consultas) | 1999-2014 | 4 + 1 + 2 | data/raw/cas_ciclo/ | 3.5 | 900,000 | TXT nativo |
| 2 | CPF Completion and Learning Review: Validation y Review (IEG) | docty_exact D&R (dos consultas) | 2016-2023 | 2 | data/raw/clr_ieg/ | 0.6 | 150,000 | TXT nativo |
| 2 | Country Climate and Development Report | docty_exact D&R | 2023 | 2 | data/raw/ccdr/ | 4 | 1,000,000 | TXT nativo |
| 2 | Poverty Assessment / PEA + flagships de equidad | docty_exact D&R + OKR handles | 2002-2025 | 4 D&R + 165522 (3 regs) + 207126 + 137861 + 2 OKR | data/raw/poverty_equity/ | 9 | 2,200,000 | TXT nativo + OKR PDF |
| 2 | Macro Poverty Outlook (serie Brief + ediciones thedocs) | enumeracion repnb D&R + thedocs pre-2022 | 2022-2026 en D&R; 2020-2021 solo thedocs (ve | 14 Briefs + 2-4 ediciones thedocs | data/raw/mpo/ | 3 | 800,000 | PDF (sin TXT en D&R: verificado) -> pdftotext; las n |
| 2 | Doing Business (archivo OKR) | OKR por item (handles) | 2010-2019 | 12 items OKR | data/raw/doing_business/ | 4 | 1,000,000 | PDF OKR -> pdftotext |
| 2 | Staff Appraisal Report | docty_exact D&R, lotes por decada | 1949-1996 (mas antiguo: Agricultural Machine | 137 | data/raw/staff_apraisal_report/ | 11 | 2,700,000 | TXT nativo; fondo pre-1995 verificar tamano, PDF+OCR |
| 3 | Development Policy Review (DPR) | docty_exact D&R | 2010 | 2 | data/raw/dpr/ | 2 | 500,000 | TXT nativo |
| 3 | Financial Sector Assessment Program (FSAP) | docty_exact D&R | 2016-2022 | 3 | data/raw/fsap/ | 3 | 750,000 | TXT nativo |
| 3 | CFAA + CPAR (diagnosticos fiduciarios) | docty_exact D&R (dos consultas) | 2005 | 2 + 1 | data/raw/fiduciarios/ | 1.5 | 400,000 | TXT nativo |
| 3 | En Breve | enumeracion repnb (14 repnbs, 27 registros ES/EN) | 2002-2008 | 27 | data/raw/en_breve/ | 1.4 | 350,000 | PDF (SIN TXT en D&R: verificado en los 27) -> pdftot |
| 3 | Project Information Document | docty_exact D&R | 1997-2026 | 163 | data/raw/project_information_document/ | 13 | 3,300,000 | TXT nativo |
| 3 | Project Paper | docty_exact D&R | 2007-2026 | 138 | data/raw/project_paper/ | 21 | 5,200,000 | TXT nativo |
| 3 | Familia Program-for-Results | lndinstr_exact D&R (familia por instrumento) | 2017-2026 | 115 | data/raw/pforr/ | 12 | 3,000,000 | TXT nativo |
| 3 | President's Report + Memorandum & Recommendation of the President | docty_exact D&R (dos consultas, lotes por decada) | 1949-2001 | 12 + 134 | data/raw/presidents_report/ | 15 | 3,700,000 | TXT nativo (verificado AP12 1949 y P7337 1999); fond |
| 3 | Policy Research Working Paper | docty_exact D&R | 1988-2026 (WPS33 -> WPS11486) | 159 | data/raw/prwp/ | 48 | 12,000,000 | TXT nativo |
| 3 | Working Paper (Numbered Series) | docty_exact D&R | 1967-2018 | 104 | data/raw/wp_numbered/ | 31 | 7,700,000 | TXT nativo |
| 3 | IEG Evaluation | docty_exact D&R | 1972-1991 | 10 | data/raw/ieg_evaluation/ | 5 | 1,250,000 | TXT nativo |
| 3 | OKR ESW (87 items Colombia) | OKR por item (filtro estructural) | 2007-2025 (segun items enumerados) | 87 | data/raw/okr_esw/ | 70 | 17,000,000 | PDF OKR -> pdftotext |
| 3 | Country Opinion Survey (opcional) | OKR por item | s/d | 1 | data/raw/country_opinion_survey/ | 2 | 500,000 | PDF OKR |

## Enumeraciones verificadas (insumo directo del cosechador)

**MPO Colombia (14 Briefs D&R, 2022-2026):** 2022-04-21 → repnb 170636; 2022-04-22 → repnb 170636; 2022-09-30 → repnb 176874; 2022-09-30 → repnb 176915; 2023-04-01 → repnb 181300; 2023-04-01 → repnb 181300; 2024-04-03 → repnb 188898; 2024-04-03 → repnb 188898; 2024-10-01 → repnb 194012; 2024-10-01 → repnb 194012; 2026-04-16 → repnb 213353; 2026-04-16 → repnb 213353; 2026-10-01 → repnb 216014; 2026-10-01 → repnb 216014

**En Breve Colombia (27 registros, 14 repnbs, 2002-2008):** 2002-07-01 → 26714 (Magdalena Medio ES/EN); 2002-09-01 → 26720 (Trabajo infantil BO/CO ES/EN); 2003-02-01 → 26905 (Reforma red protección social ES/EN); 2003-05-01 → 26911 (Servicios a áreas de bajos ingresos ES/EN); 2003-12-01 → 53804 (Préstamos de ajuste programático (protección de pobres) ES/EN); 2004-03-01 → 29647 (Reforma educativa Antioquia ES/EN); 2004-06-01 → 30730 (Agua y saneamiento municipios ES/EN); 2004-10-01 → 30734 (Política agraria en transición ES/EN); 2005-03-01 → 33197 (Líderes indígenas Andes ES/EN); 2005-09-01 → 34212 (Exclusión financiera urbana ES/EN); 2006-05-01 → 37047 (Investigación agrícola ALC ES/EN); 2007-01-01 → 39512 (Estudiantes de bajos ingresos ES/EN); 2007-12-01 → 53808 (Convocatoria sector agrícola ES/EN); 2008-03-01 → 44687 (Educación terciaria BR/CO/MX EN)

**Notas Sectoriales de Política 2022 (20 registros ago-sep 2022):** repnbs 175053, 175057, 175059, 175060, 175061, 175062, 175063, 175064, 175065, 175268, 175269, 175270, 175445, 175652, 175655, 175948, 175949, 176333

**OKR Policy Notes (11 handles):** 2018-12-11 → 10986/31992; 2019-06-14 → 10986/32009; 2020-09 → 10986/34452; 2017-02 → 10986/29761; 2017-11-01 → 10986/30311; 2017-11-01 → 10986/30312; 2016 → 10986/24986; 2014-09-29 → 10986/21037; 2015-12 → 10986/23766; 2010 → 10986/27819; 2007-01 → 10986/19636

**OKR Doing Business Colombia (12 handles):** 2010 → 10986/13425; 2012 → 10986/27193; 2013-10-29 → 10986/18557; 2014-10-01 → 10986/21273; 2015-10-01 → 10986/23069; 2016-10-25 → 10986/25505; 2017-11-01 → 10986/28672; 2017-12 → 10986/30303; 2018-10-31 → 10986/30718; 2019-10-24 → 10986/32991; 2011-10 → 10986/20852; 2011-03-14 → 10986/12736

## Reglas de formato
1. TXT nativo por defecto (campo `txturl`).
2. Si TXT <1 KB (verificado: LA 0018 de 1949 = 43 chars vacíos) o txturl nulo → PDF.
3. PDF 1996+ nacido digital → `pdftotext`. PDF escaneado pre-~1995 → OCR (tesseract), marcar `ocr=true`.
4. Briefs (MPO, En Breve) y items OKR: sin TXT → PDF + pdftotext.
5. MPO: añadir ediciones pre-2022 y faltantes de thedocs (verificado: mpo-col.pdf abr-2021; compilaciones mpo-sm20-lac / mpo-sm21-lac; faltan en D&R: oct-2023 y abr/oct-2025).

## Ya local (NO re-descargar)
- `ljp_69542.txt` (repnb 69542, Law and Justice Study EN)
- `DPAD_FY25.xlsx` (+ `dpad_colombia_conteos.json`)

## Excluidos de cosecha (con motivo)

- **World Development Report**: global, no taggeado a pais (447 globales, 0 Colombia)
- **PRSP + JSA**: LATAM-IDAI (Bolivia 2, Honduras 5); fuera del corpus Colombia por decision de scope
- **CPIA**: sin puntajes divulgados por pais para IBRD (WDI nulo 2015-2025); disciplina de fondo, no corpus
- **Development Committee papers**: cerrado por decision del superior: ficha documentada de segundo orden (devcomm.org)
- **CLR y PLR del ciclo FY16-21**: NO divulgados (0 en D&R y OKR): gestion ATI del usuario, fuera de cosecha automatica

## Control de verdad
Program Document + Development Policy Lending + Colombia = 44 (reproducido por el agente superior contra la API v3).
Volumen total estimado: ~430 MB / ~100M tokens en ~2.580 documentos (862 ola 1 + 761 ola 2 + 957 ola 3, contados serie a serie). Estimaciones calibradas con muestras reales: PD 350 KB, ISR 22 KB, SAR 1949 40 KB, LA moderno 56 KB, LJP 240 KB.
