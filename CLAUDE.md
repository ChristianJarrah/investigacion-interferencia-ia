# SEIP — Sistema de Extracción de Interferencia Política

## 📌 Qué es

Pipeline NLP que analiza documentos del Banco Mundial (Project Appraisal Documents, DPF/DPL) sobre Colombia y extrae menciones a mecanismos político-legislativos concretos: **Leyes, Decretos, CONPES y Reformas**.

Usa el modelo `DeepSeek-V4-Flash` vía API OpenAI-compatible a través de la librería `langextract` para hacer extracción estructurada con few-shot prompting.

## 🧠 Taxonomía

| Categoría  | Descripción                                   | Ejemplos                    |
|------------|-----------------------------------------------|-----------------------------|
| Ley        | Leyes o proyectos de ley con número           | Law 863, Ley 100 de 1993    |
| Decreto    | Decretos ejecutivos con número                | Decree 895-2022, Decreto 119 |
| CONPES     | Documentos de política nacional colombiana    | CONPES 4011, CONPES 3950    |
| Reforma    | Reformas estructurales nombradas              | 1991 Constitution, 2016 tax reform |

## 🗂️ Estructura

```
investigacion-interferencia-ia/
├── config/
│   └── prompts.py              # Prompt SEIP + 4 ejemplos few-shot
├── scripts/
│   ├── extractor.py            # Pipeline principal (chunking + LLM + CSV)
│   └── extraccion_simplificada.py  # Consolidación JSON→CSV sin API
├── data/
│   ├── raw/world_bank/         # 16 documentos fuente .txt (2019–2025)
│   └── processed/              # NO versionado (gitignored)
│       ├── extractions/        # JSON individual por documento
│       └── datasets/           # analisis_final.csv consolidado
├── portfolio/
│   └── README.md               # Documentación de arquitectura
├── CLAUDE.md                   # Este archivo
├── requirements.txt            # Dependencias Python
├── .env.example                # Variables de entorno necesarias
└── .gitignore
```

## ⚙️ Ejecución

```powershell
# 1. Entorno virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. API key
$env:DEEPSEEK_API_KEY="tu_clave"

# 3. Pipeline completo (extracción con LLM)
python scripts\extractor.py

# 4. Solo consolidar JSONs existentes (sin API)
python scripts\extraccion_simplificada.py
```

## 🔑 Dependencias clave

- **Python**: 3.12+
- **langextract**: >=0.4.6 (instalado 1.5.0 en último test) — motor de extracción estructurada
- **pandas**: >=2.0.0 — consolidación CSV
- **DeepSeek API**: modelo `deepseek-v4-flash`, endpoint `https://api.deepseek.com/v1`

## 📊 Estado actual del dataset

- **Documentos en raw/**: 16 (2019–2025)
- **Extracciones totales**: 1,179 registros
- **Clasificación correcta**: 82.6% (974 registros)
- **Registros corruptos**: 17.4% (205 registros) — `mecanismo_politico = "evidencia_textual"`
  - Causa conocida: el patrón "Prior Action → as evidenced by Decree" confunde al LLM
  - Los pocos-shot actuales no cubren este patrón textual
  - Ver análisis completo en el commit inicial

## 🚫 Lo que NO se debe hacer

- No modificar `data/processed/` a mano — son artefactos del pipeline
- No commitear `.env` ni la API key
- No cambiar la taxonomía sin actualizar los ejemplos few-shot
- No usar `response_format: json_schema` con DeepSeek — no lo soporta
