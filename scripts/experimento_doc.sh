#!/usr/bin/env bash
# Experimento POR DOCUMENTO (spec del investigador 2026-12-06): una orden corre
# las cuatro patas para UN documento y deja su propio Excel en SALIDAS/.
#
# Uso (HOST, con tu key exportada — nunca se pide por chat):
#     ./scripts/experimento_doc.sh BM-CO-R17107-1997
#
# NOTA: si prefieres que TODO lo corra el agente desde el sandbox (opcion 1A
# del acuerdo), este driver queda como ruta de respaldo en tu host.
set -euo pipefail
DOC="${1:?uso: ./scripts/experimento_doc.sh <doc_id>}"
cd "$(dirname "$0")/.."

# --- python: venv del proyecto si existe; si no, sistema (patas 1,3,4 son stdlib) ---
if [ -x ../.venv/bin/python ]; then PY=../.venv/bin/python
else PY=python3; echo "(aviso: sin ../.venv — patas 1,3,4 corren con python del sistema)"; fi

# --- preflight 1: la key ---
if [ -z "${DEEPSEEK_API_KEY:-}" ]; then
    echo "FALTA: export DEEPSEEK_API_KEY=...  (nunca se pide por chat)"; exit 1
fi

# --- preflight 2: tu instancia de OpenNotebook viva ---
ON_BASE="${OPEN_NOTEBOOK_BASE:-http://localhost:5055}"
if ! curl -s -m 3 -o /dev/null "$ON_BASE/api/notebooks"; then
    echo "FALTA: OpenNotebook no responde en $ON_BASE — levanta la instancia primero"; exit 1
fi

# --- preflight 3: encoding del documento (regla del investigador: ANTES de cualquier LLM) ---
echo "-- preflight: verificando encoding del documento --"
$PY scripts/verificar_encoding.py || { echo "FALTA: revisa el encoding antes de pasar el archivo por LLMs"; exit 1; }

# --- preflight 4: langextract disponible (solo la pata 2 lo necesita) ---
if ! $PY -c "import langextract" 2>/dev/null; then
    echo "FALTA: langextract — crea el venv e instala: python3 -m venv ../.venv && ../.venv/bin/pip install langextract"; exit 1
fi

echo "== [1/4] OpenNotebook (RAG perfilado) para $DOC =="
$PY scripts/opennotebook_importar.py --base "$ON_BASE" --modo perfilado --solo-doc "$DOC"

echo "== [2/4] langextract sobre el documento integro =="
$PY scripts/extractor_v2.py --corpus data/manifest/corpus_cpf.json --doc-id "$DOC"

echo "== [3/4] cotejador (veredicto SI/NO/NO_SABE) =="
$PY scripts/reverificar_llm.py --solo-doc "$DOC"

echo "== [4/4] Excel de revision por documento =="
$PY scripts/reporte_excel.py --solo-doc "$DOC"

echo "LISTO: SALIDAS/reporte_${DOC}.xlsx — revisa la columna VERIFICACION INVESTIGADOR (SI/NO/NO_SABE)"
