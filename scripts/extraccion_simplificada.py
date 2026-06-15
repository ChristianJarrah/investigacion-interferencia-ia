import os
import glob
import json
import pandas as pd

# Reutilización exacta de la configuración de rutas del código original
BASE_DIR        = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
EXTRACTIONS_DIR = os.path.join(BASE_DIR, 'data', 'processed', 'extractions')
DATASETS_DIR    = os.path.join(BASE_DIR, 'data', 'processed', 'datasets')
FINAL_CSV_PATH  = os.path.join(DATASETS_DIR, 'analisis_final.csv')

def consolidar_jsons_a_csv():
    """
    Busca todos los archivos JSON en la ruta de extracciones y los 
    unifica en un único archivo CSV consolidado.
    """
    print(f"Buscando archivos JSON en: {EXTRACTIONS_DIR}")
    
    # 1. Obtener la lista de todos los archivos .json generados previamente
    json_files = glob.glob(os.path.join(EXTRACTIONS_DIR, '*.json'))
    
    if not json_files:
        print(f"No se encontraron archivos JSON en {EXTRACTIONS_DIR}. Verifica la ruta.")
        return

    hallazgos_totales = []

    # 2. Iterar sobre cada archivo y cargar su contenido
    for file_path in json_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # El código original guarda listas de diccionarios, 
                # así que extendemos nuestra lista maestra
                if isinstance(data, list):
                    hallazgos_totales.extend(data)
                else:
                    hallazgos_totales.append(data)
            print(f"Cargado: {os.path.basename(file_path)}")
        except Exception as e:
            print(f"Error leyendo {file_path}: {e}")

    # 3. Construir el DataFrame y exportar a CSV
    if hallazgos_totales:
        os.makedirs(DATASETS_DIR, exist_ok=True)
        
        df = pd.DataFrame(hallazgos_totales)
        
        # Guardar el CSV (sobrescribe el anterior para asegurar limpieza de datos)
        df.to_csv(
            FINAL_CSV_PATH, 
            index=False, 
            encoding='utf-8-sig' # 'utf-8-sig' ayuda a que Excel reconozca tildes de inmediato
        )
        
        print("\n" + "="*30)
        print("CONSOLIDACIÓN EXITOSA")
        print(f"Registros procesados: {len(hallazgos_totales)}")
        print(f"Archivo generado en:  {FINAL_CSV_PATH}")
        print("="*30)
    else:
        print("No se encontraron registros válidos para exportar.")

if __name__ == "__main__":
    consolidar_jsons_a_csv()