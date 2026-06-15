# Sistema de Extracción de Interferencia Política (SEIP)

## 📌 Contexto Sociológico y Objetivo

Este proyecto de procesamiento de lenguaje natural (NLP) tiene como objetivo mapear y categorizar la influencia de organismos multilaterales internacionales (como el Banco Mundial y el FMI) sobre las políticas domésticas de las naciones en desarrollo.

El sistema utiliza inferencia avanzada mediante modelos de lenguaje (LLMs) para trascender la mera búsqueda de palabras clave (*keyword matching*) y lograr **identificar las relaciones de poder**, las intencionalidades subyacentes y las condicionalidades dictadas en los textos institucionales. Este repositorio sirve como base empírica para el desarrollo de papers metodológicos sobre la aplicación de IA en sociología económica y economía política.

---

## 🛠 Arquitectura Técnica (Data Pipeline)

| Componente | Detalle |
|---|---|
| **Lenguaje** | Python 3.12+ |
| **Motor de extracción** | `langextract` v0.4.6+ |
| **Modelo de inferencia** | `DeepSeek-V4-Flash` vía API OpenAI-compatible |
| **Tamaño de chunk** | 20,000 caracteres (~5,000 tokens) por bloque de inferencia |
| **Few-shot examples** | 4 ejemplos reales extraídos de documentos del Banco Mundial |
| **Formato de salida API** | `response_format: json_object` — JSON garantizado |

### Decisiones de diseño relevantes

- **DeepSeek-Flash sobre DeepSeek-Pro**: en tareas de extracción estructurada con ejemplos explícitos, el modelo ligero produce resultados equivalentes al 90% del costo. El rendimiento en este tipo de tarea está determinado por la calidad del prompt y los ejemplos, no por el tamaño del modelo.
- **Chunking manual + `max_char_buffer`**: se usa segmentación propia de 20,000 chars y se instruye a `langextract` de no re-segmentar internamente (`max_char_buffer=CHUNK_SIZE`), evitando que el modelo vea ventanas de solo ~600 chars.
- **Fuzzy alignment desactivado**: la validación posicional de langextract (O(n²) sobre el texto) se deshabilita con `enable_fuzzy_alignment=False`. Es innecesaria porque se extrae el párrafo completo directamente en `evidencia_textual`.
- **3 filtros de calidad en cascada**: (1) categoría válida, (2) evidencia obligatoria con fallback inteligente, (3) deduplicación por nombre normalizado dentro del mismo documento.

---

## 📁 Estructura de Directorios

```
investigacion-interferencia-ia/
├── config/
│   └── prompts.py              # Prompt SEIP + 4 ejemplos few-shot reales
├── scripts/
│   └── extractor.py            # Pipeline principal de extracción
├── data/
│   ├── raw/world_bank/         # Documentos fuente (.txt)
│   └── processed/
│       ├── extractions/        # JSON individual por documento (Dual Output A)
│       └── datasets/           # analisis_final.csv consolidado (Dual Output B)
└── portfolio/
    └── README.md
```

El proyecto implementa un **Dual Output**: cada documento genera un artefacto JSON independiente (listo para NoSQL) y simultáneamente alimenta el CSV maestro consolidado (optimizado para pandas, R, STATA).

---

## 🧠 Taxonomía de Extracción

El agente identifica y clasifica **mecanismos político-legislativos concretos** (con número o nombre identificador) referenciados, recomendados, condicionados o evaluados por el organismo multilateral:

| Categoría | Descripción | Ejemplos |
|---|---|---|
| **Ley** | Leyes o proyectos de ley con número | `Law 789 de 2002`, `Ley 100 de 1993` |
| **Decreto** | Decretos ejecutivos con número | `Decreto 895-2022`, `Decree 3615 of 2005` |
| **CONPES** | Documentos de política nacional colombiana | `CONPES 3294`, `CONPES 4011` |
| **Reforma** | Reformas estructurales nombradas | `1991 Constitution`, `Acto Legislativo de Pensiones` |

> **Criterio de exclusión**: menciones vagas sin identificador concreto (ej. "una ley de reforma", "un estudio CONPES") son descartadas por el modelo, guiado por el prompt y los ejemplos few-shot.

---

## ⚙️ Ejecución

```powershell
# Activar entorno virtual
.\.venv\Scripts\Activate.ps1

# Configurar API key
$env:DEEPSEEK_API_KEY="tu_clave"

# Ejecutar pipeline completo
python scripts\extractor.py
```

**Requisitos**: los documentos `.txt` deben estar en `data/raw/world_bank/`. El script procesa todos los archivos encontrados y genera salidas duales automáticamente.

---

## 📊 Estado del Dataset

- **Documentos fuente**: 16 Project Appraisal Documents (2019-2025) + 38 docs históricos (2002-2017) en extracciones
- **Hallazgos extraídos**: 1,179 registros (974 con clasificación correcta, 82.6%)
- **Taxonomía**: 419 Decretos (35.5%), 394 Leyes (33.4%), 134 CONPES (11.4%), 27 Reformas (2.3%)
- **Calidad**: 17.4% de registros requieren re-clasificación (patrón "Prior Action" no cubierto por los ejemplos few-shot actuales)
- **Período cubierto**: 2002–2025, énfasis en documentos DPF/DPL del Banco Mundial para Colombia

---

*Este proyecto funciona como portafolio profesional de análisis de datos avanzados con LLMs aplicados a ciencias sociales.*
