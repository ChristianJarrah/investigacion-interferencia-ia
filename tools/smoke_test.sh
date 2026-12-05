#!/usr/bin/env bash
# Smoke test de la API DeepSeek — correr EN EL HOST (Fedora), con tu key.
# No instala nada: el script Python usa solo stdlib.
#
# PASOS LITERALES:
#   1) Abre una terminal y ve a la carpeta donde tengas estos archivos:
#        cd ~/ruta/a/revision_seip
#   2) Crea el archivo .env junto a este script con tu clave (una sola vez):
#        echo 'DEEPSEEK_API_KEY=sk-tu-clave-real' > .env
#        chmod 600 .env
#      (alternativa sin archivo:  export DEEPSEEK_API_KEY='sk-tu-clave-real')
#   3) Ejecuta:
#        bash smoke_test.sh
#   4) Lee el veredicto final: exit 0 = núcleo OK (T0 modelos + T1 extracción).
#      T2 decide si la Responses API soporta json_schema (ver INFORME_REVISION.md §2.2).
#
# SALIDA ESPERADA (correr off-peak):
#   - T0 lista 'deepseek-flash' y 'deepseek-v4-pro'
#   - T1: JSON válido con 2-5 extracciones sobre el párrafo Prior Action REAL del corpus, 2-6 s
#   - T2: o bien schema válido (→ usar json_schema en F1), o bien HTTP 400
#         'This response_format type is unavailable now' (→ json_object + validación en código)
#   - T3: JSON válido, más lento (5-20 s)
#   - T4: reasoning_content no vacío
#   - Costo de una pasada completa del corpus: < 1 USD off-peak

set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# El script Python ya lee .env desde su propio directorio; aquí solo avisamos si falta todo.
if [[ -z "${DEEPSEEK_API_KEY:-}" && ! -f "$DIR/.env" ]]; then
  echo "AVISO: no hay DEEPSEEK_API_KEY exporteada ni archivo .env en $DIR"
  echo "       (paso 2 de arriba). El script Python lo intentará igual y fallará con mensaje claro."
fi

python3 "$DIR/smoke_test_deepseek.py"
