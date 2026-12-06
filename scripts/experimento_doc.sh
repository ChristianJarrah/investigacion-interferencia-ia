#!/usr/bin/env bash
# Experimento POR DOCUMENTO (spec del investigador 2026-12-06): una orden corre
# las cuatro patas para UN documento y deja su propio Excel en SALIDAS/.
#
# Uso (HOST, desde la raiz del repo, con tu key exportada):
#     source .venv/bin/activate
#     export DEEPSEEK_API_KEY="..."        # nunca se pide por chat
#     ./scripts/experimento_doc.sh BM-CO-R17107-1997
#
# Orden cronologico de la muestra (corre uno a la vez, con tu orden):
#     BM-CO-R17107-1997  (CAS 1997, EN)   <- primer documento
#     BM-CO-R25129-2002  (CAS 2002, EN)
#     BM-CO-R60620-2011  (CPS 2011, ES)
#     BM-CO-R101552-2016 (CPF 2016, EN)
#     BM-CO-R187535-2024 (CPF 2024, ES)
set -euo pipefail
DOC="${1:?uso: ./scripts/experimento_doc.sh <doc_id>}"

echo "== [1/4] OpenNotebook (RAG perfilado) para $DOC =="
python scripts/opennotebook_importar.py --modo perfilado --solo-doc "$DOC"

echo "== [2/4] langextract sobre el documento integro =="
python scripts/extractor_v2.py --corpus data/manifest/corpus_cpf.json --doc-id "$DOC"

echo "== [3/4] cotejador (veredicto SI/NO/NO_SABE) =="
python scripts/reverificar_llm.py --solo-doc "$DOC"

echo "== [4/4] Excel de revision por documento =="
python scripts/reporte_excel.py --solo-doc "$DOC"

echo "LISTO: SALIDAS/reporte_${DOC}.xlsx — revisa la columna VERIFICACION INVESTIGADOR (SI/NO/NO_SABE)"
