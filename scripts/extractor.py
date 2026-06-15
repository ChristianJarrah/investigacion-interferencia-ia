import os
import glob
import json
import re
import pandas as pd
from typing import List
import langextract as lx
from langextract import prompt_validation as pv

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config.prompts import SEIP_PROMPT, SEIP_EXAMPLES

# Configuración de rutas
BASE_DIR        = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
RAW_DIR         = os.path.join(BASE_DIR, 'data', 'raw', 'world_bank')
EXTRACTIONS_DIR = os.path.join(BASE_DIR, 'data', 'processed', 'extractions')
DATASETS_DIR    = os.path.join(BASE_DIR, 'data', 'processed', 'datasets')
FINAL_CSV_PATH  = os.path.join(DATASETS_DIR, 'analisis_final.csv')

MAX_RETRIES = 2     # reintentos por bloque en caso de error
CHUNK_SIZE  = 20000 # ~5k tokens — tamaño conservador para evitar JSON malformado

# DeepSeek soporta response_format: json_object (garantiza JSON válido)
# pero NO soporta json_schema con strict (eso es exclusivo de OpenAI).
RESPONSE_FORMAT_JSON = {"type": "json_object"}


def safe_string(value) -> str:
    """Convierte cualquier valor a string de forma segura.
    Maneja el caso en que el modelo devuelva un dict en vez de un string."""
    if isinstance(value, dict):
        for key in ('nombre', 'name', 'text', 'valor', 'value'):
            if key in value:
                return str(value[key])
        return str(value)
    return str(value) if value is not None else ''


def _rescatar_json_crudo(raw_text: str) -> list:
    """Parser de rescate: busca el primer array JSON válido dentro de texto crudo.
    Maneja el caso 'Extra data' donde el modelo devuelve JSON concatenado o con texto extra."""
    # Buscar todos los bloques JSON entre llaves o corchetes
    for pattern in (r'\[.*?\]', r'\{.*?\}'):
        for match in re.finditer(pattern, raw_text, re.DOTALL):
            candidate = match.group(0)
            try:
                parsed = json.loads(candidate)
                if isinstance(parsed, list):
                    return parsed
                if isinstance(parsed, dict) and 'extractions' in parsed:
                    return parsed['extractions']
            except json.JSONDecodeError:
                continue
    return []


def extraer_bloque(chunk: str, config, idx: int) -> list:
    """Llama a langextract con reintentos automáticos para errores de parseo JSON.
    Si todos los intentos fallan, intenta rescatar JSON crudo de la respuesta del modelo."""
    last_error = None

    for attempt in range(MAX_RETRIES):
        try:
            result = lx.extract(
                text_or_documents=chunk,
                prompt_description=SEIP_PROMPT,
                examples=SEIP_EXAMPLES,
                config=config,
                fence_output=False,           # El API garantiza JSON — sin fences
                use_schema_constraints=False,  # Schema explícito en provider_kwargs
                max_char_buffer=CHUNK_SIZE,    # Evita re-chunking interno
                show_progress=False,           # Sin barra de progreso interna
                prompt_validation_level=pv.PromptValidationLevel.OFF,
                resolver_params={
                    "enable_fuzzy_alignment": False,  # ⚠️ CRÍTICO: evita O(n²) hang
                    # en chunks grandes — no necesitamos alinear offsets porque
                    # extraemos el párrafo completo directamente en evidencia_textual
                },
            )
            return result.extractions  # éxito

        except Exception as e:
            last_error = e
            err_str = str(e)
            is_json_error = ('parse JSON' in err_str or 'Extra data' in err_str
                             or 'Expecting value' in err_str or 'JSONDecodeError' in err_str)

            if is_json_error and attempt < MAX_RETRIES - 1:
                print(f"      ↻ Error de parseo JSON — reintentando bloque {idx+1} (intento {attempt+2}/{MAX_RETRIES})...")
                continue  # reintenta
            break  # error no recuperable o se agotaron los intentos

    # Último recurso: intentar recuperar JSON crudo del mensaje de error
    err_str = str(last_error)
    rescued = _rescatar_json_crudo(err_str)
    if rescued:
        print(f"      ⚠️  Bloque {idx+1}: JSON rescatado del error ({len(rescued)} items).")
        # Convertir dicts crudos a objetos Extraction-like si es necesario
        return rescued

    print(f"   X Error en bloque {idx+1}: {str(last_error)}")
    return []


def procesar_archivo(file_path: str, api_key: str):
    filename = os.path.basename(file_path)
    print(f"\n -> Analizando Documento: {filename}")

    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        text = f.read()

    if not text.strip():
        print(f"   ! Archivo vacío: {filename}")
        return []

    text_chunks = [text[i:i + CHUNK_SIZE] for i in range(0, len(text), CHUNK_SIZE)]

    all_file_results = []
    tokens_est = CHUNK_SIZE // 4  # estimación: ~4 chars por token
    print(f"   [+] Documento dividido en {len(text_chunks)} bloques de ~{tokens_est:,} tokens.")

    from langextract.factory import ModelConfig
    import langextract.providers
    langextract.providers.load_builtins_once()

    config = ModelConfig(
        provider="openai",
        model_id="deepseek-v4-flash",
        provider_kwargs={
            "api_key": api_key,
            "base_url": "https://api.deepseek.com/v1",
            "response_format": RESPONSE_FORMAT_JSON,  # Garantiza JSON válido
        }
    )

    for idx, chunk in enumerate(text_chunks):
        # Skip chunks vacíos o demasiado pequeños (< 200 chars de contenido real)
        if len(chunk.strip()) < 200:
            print(f"   ⏩ Bloque {idx+1}/{len(text_chunks)} saltado (muy pequeño: {len(chunk.strip())} chars).")
            continue

        print(f"   ⏳ Inferencia bloque {idx+1}/{len(text_chunks)} ({len(chunk):,} chars)...")

        extractions = extraer_bloque(chunk, config, idx)

        for ex in extractions:
            # Soporta tanto objetos Extraction de langextract como dicts crudos (rescatados)
            if isinstance(ex, dict):
                attrs     = ex
                mecanismo = safe_string(attrs.get('mecanismo_politico', 'N/A'))
                nombre    = safe_string(attrs.get('nombre_referenciado', 'N/A'))
                evidencia = attrs.get('evidencia_textual', '')
            else:
                attrs     = ex.attributes or {}
                mecanismo = safe_string(attrs.get('mecanismo_politico', ex.extraction_class or 'N/A'))
                nombre    = safe_string(attrs.get('nombre_referenciado', ex.extraction_text or 'N/A'))
                evidencia = attrs.get('evidencia_textual', '')

            # Filtro de rigor: solo hallazgos con evidencia literal.
            # Fallback inteligente: si el modelo puso la evidencia en el campo
            # equivocado (nombre_referenciado muy largo), lo recuperamos.
            evidencia = str(evidencia).strip() if evidencia else ''
            if not evidencia or evidencia == 'N/A':
                # Intento de rescate: ¿nombre_referenciado contiene la evidencia?
                if len(nombre) > 60:
                    evidencia = nombre  # el modelo mezcló los campos
                    nombre = safe_string(attrs.get('extraction_text', mecanismo))
                    print(f"      ↻ Evidencia rescatada del campo nombre_referenciado.")
                else:
                    print(f"      ⚠️  Omitido sin evidencia: {nombre[:80]}")
                    continue

            print(f"      ✅ {mecanismo}: {nombre}")
            all_file_results.append({
                "archivo_origen"     : filename,
                "mecanismo_politico" : mecanismo,
                "nombre_referenciado": nombre,
                "evidencia_textual"  : evidencia,
            })

    # Output 1: JSON individual por documento
    if all_file_results:
        os.makedirs(EXTRACTIONS_DIR, exist_ok=True)
        json_filename = os.path.splitext(filename)[0] + '.json'
        json_path     = os.path.join(EXTRACTIONS_DIR, json_filename)
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(all_file_results, f, ensure_ascii=False, indent=4)
        print(f"   💾 JSON guardado: {json_filename}")

    return all_file_results


def main():
    print("=========================================================")
    print("  SEIP: Sistema de Extracción de Interferencia Política  ")
    print("=========================================================")

    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        print("ERROR: No se encontró DEEPSEEK_API_KEY en las variables de entorno.")
        print("Ejecuta:  $env:DEEPSEEK_API_KEY='tu_clave_secreta'")
        return

    files = glob.glob(os.path.join(RAW_DIR, '*.txt'))
    if not files:
        print(f"No hay archivos .txt en {RAW_DIR}")
        return

    todos_los_hallazgos = []
    os.makedirs(DATASETS_DIR, exist_ok=True)

    for file in files:
        resultados_doc = procesar_archivo(file, api_key)
        todos_los_hallazgos.extend(resultados_doc)

        # Output 2: CSV consolidado dinámico
        if resultados_doc:
            df = pd.DataFrame(resultados_doc)
            df.to_csv(
                FINAL_CSV_PATH,
                mode='a',
                index=False,
                encoding='utf-8',
                header=not os.path.exists(FINAL_CSV_PATH)
            )

    print("\n=== PROCESO TERMINADO ===")
    print(f"Hallazgos totales: {len(todos_los_hallazgos)}")
    print(f"CSV final en:      {FINAL_CSV_PATH}")


if __name__ == "__main__":
    main()
