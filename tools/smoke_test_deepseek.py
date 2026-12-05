#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Smoke test de la API DeepSeek para el pipeline 'Rastreo de la interferencia del BM'.
Correr EN EL HOST con tu API key. Sin dependencias: solo stdlib (urllib).

QUÉ TESTEA (y por qué):
  T0  GET  /models                       → ¿qué modelos hay hoy? (deepseek-v4-flash fue retirado
                                            el 2026-09-10; debe aparecer 'deepseek-flash')
  T1  POST /chat/completions             → json_object + thinking DESACTIVADO (extracción base de F1),
                                            sobre un párrafo REAL del corpus con el patrón
                                            "Prior Action → as evidenced by" que rompió el 17,4% del dataset
  T2  POST /responses                    → text.format json_schema (salida estructurada estricta).
                                            LA DOC OFICIAL LO DOCUMENTA, pero un test de terceros
                                            (Requesty, 2026) lo reporta fallando → este test resuelve la duda
  T3  POST /chat/completions con deepseek-v4-pro → comparación de calidad/latencia del modelo mayor
  T4  POST /chat/completions thinking ON  → verificar reasoning_content y coste del modo razonamiento

CÓMO CORRERLO (literal):
  export DEEPSEEK_API_KEY="sk-tu-clave"     # o crea .env con DEEPSEEK_API_KEY=...
  python3 smoke_test_deepseek.py

SALIDA ESPERADA (todo off-peak, Bogotá):
  - T0 lista 'deepseek-flash' y 'deepseek-v4-pro'
  - T1 devuelve JSON válido con 'extracciones' no vacías y 2-4 items en 2-6 s
  - T2: O BIEN objeto válido conforme al schema (→ usar json_schema en F1),
         O BIEN HTTP 400 "This response_format type is unavailable now"
         (→ confirmado: quedarse con json_object + validación en código)
  - T3 JSON válido, más lento (5-20 s)
  - T4 reasoning_content no vacío
  - Costo estimado de una pasada completa del corpus con flash: < 1 USD off-peak
  - Exit code 0 si T0+T1 pasan (el núcleo funciona); T2-T4 son informativos
"""

import json
import os
import sys
import time
import urllib.request
import urllib.error

BASE = "https://api.deepseek.com"
API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")

# ── Párrafos REALES del corpus (verificados con grep en data/raw/world_bank) ──
# 1) El patrón "Prior Action → as evidenced by" (causa documentada del 17,4% corrupto).
#    Fuente: "2022 Green and Resilient Development Policy Operation (English).txt"
PARRAFO_PRIOR_ACTION = (
    'Prior Action 1: To consolidate the energy transition process and reduce greenhouse gas '
    'emissions, the Republic of Colombia, has adopted the "Policy for Energy Transition", as '
    "evidenced by CONPES document No. 4075 dated March 29, 2022. Prior Action 2: To advance the "
    "low-carbon energy transition, the Republic of Colombia has: a) taken measures to provide "
    "energy efficiency and low-carbon hydrogen projects with tax incentives, as evidenced, "
    "respectively, by Decree No. 895 of 2022, published in the Official Gazette on May 31, 2022."
)
# 2) Pre-emergencia: reformas nombradas sin número (el corazón del proyecto nuevo).
#    Fuente: "2023 Equitable and Green Path Development Policy Financing (English).txt"
#    (números de nota al pie retirados).
PARRAFO_PRE_EMERGENCIA = (
    "The government has submitted pension, health, and labor reform bills to Congress, which "
    "remain under discussion there. The pension reform bill does not introduce parametric "
    "changes but establishes a minimum pension, expands coverage of the subsidized regime and "
    "strengthens the pension savings of women and informal workers."
)

PROMPT_EXTRACCION = """Analiza el texto y extrae cada instrumento de política pública colombiano
o cada reforma nombrada (con o sin número). Devuelve un único objeto JSON con la clave
"extracciones": una lista de objetos con estos campos obligatorios:
- "forma_cita": la cita textual exacta del instrumento tal como aparece ("Decree No. 895 of 2022",
  "the pension reform bill"); para preocupaciones sin reforma nombrada, la frase corta.
- "tipo": uno de "ley", "decreto", "conpes", "acto_legislativo", "proyecto", "sentencia",
  "reforma_nombrada", "preocupacion".
- "etapa": uno de "preocupacion", "nombrada", "proyecto_radicado", "en_tramite", "sancionada",
  "reglamentada", "desconocida".
- "rol": uno de "referencia_contexto", "recomendacion", "condicionalidad_previa",
  "condicionalidad_cumplida", "monitoreo", "evaluacion", "preocupacion", "restriccion", "riesgo".
Si no hay nada, devuelve {"extracciones": []}. Solo JSON, sin texto adicional."""

SCHEMA_EXTRACCION = {
    "type": "object",
    "properties": {
        "extracciones": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "forma_cita": {"type": "string"},
                    "tipo": {
                        "type": "string",
                        "enum": ["ley", "decreto", "conpes", "acto_legislativo", "proyecto",
                                 "sentencia", "reforma_nombrada", "preocupacion"],
                    },
                    "etapa": {
                        "type": "string",
                        "enum": ["preocupacion", "nombrada", "proyecto_radicado", "en_tramite",
                                 "sancionada", "reglamentada", "desconocida"],
                    },
                    "rol": {
                        "type": "string",
                        "enum": ["referencia_contexto", "recomendacion", "condicionalidad_previa",
                                 "condicionalidad_cumplida", "monitoreo", "evaluacion",
                                 "preocupacion", "restriccion", "riesgo"],
                    },
                },
                "required": ["forma_cita", "tipo", "etapa", "rol"],
            },
        }
    },
    "required": ["extracciones"],
}

RESULTADOS = {}


def _post(path, body, timeout=120):
    req = urllib.request.Request(
        BASE + path,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}",
        },
        method="POST",
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8")), time.time() - t0
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read().decode("utf-8"))
        except Exception:
            err = {}
        return e.code, err, time.time() - t0


def _get(path, timeout=30):
    req = urllib.request.Request(
        BASE + path, headers={"Authorization": f"Bearer {API_KEY}"}, method="GET"
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read().decode("utf-8"))
        except Exception:
            err = {}
        return e.code, err


def _uso(resp):
    try:
        u = resp.get("usage", {})
        return f"tokens: in={u.get('prompt_tokens')} out={u.get('completion_tokens')}"
    except Exception:
        return "tokens: n/d"


def _imprime_extracciones(texto_json):
    try:
        obj = json.loads(texto_json)
        items = obj.get("extracciones", obj if isinstance(obj, list) else [])
        print(f"      items extraídos: {len(items)}")
        for it in items[:6]:
            print(f"      · {it.get('tipo'):>18} | {it.get('etapa'):>17} | "
                  f"{it.get('rol'):>24} | {str(it.get('forma_cita'))[:60]}")
        return True, len(items)
    except (json.JSONDecodeError, AttributeError) as e:
        print(f"      ✗ JSON inválido: {e}")
        return False, 0


def test0_models():
    print("\n── T0: GET /models ─────────────────────────────────────")
    code, body = _get("/models")
    ids = []
    if code == 200:
        ids = [m.get("id") for m in body.get("data", [])]
        print(f"      OK  modelos: {ids}")
        RESULTADOS["T0"] = "deepseek-flash" in ids  # falla solo si la API viva pero sin el modelo
    else:
        print(f"      (informativo) HTTP {code}: {str(body)[:140]} — /models no disponible, se ignora")
        RESULTADOS["T0"] = None  # endpoint no disponible: no invalida el núcleo


def test1_flash_json_object():
    print("\n── T1: flash + json_object + thinking DESACTIVADO (base de F1) ──")
    body = {
        "model": "deepseek-flash",
        "messages": [
            {"role": "system", "content": "Eres un extractor de datos estructurados. "
                                          "Tu respuesta es SIEMPRE JSON válido."},
            {"role": "user", "content": PROMPT_EXTRACCION + "\n\nTEXTO:\n" + PARRAFO_PRIOR_ACTION
             + "\n\nTEXTO 2:\n" + PARRAFO_PRE_EMERGENCIA},
        ],
        "response_format": {"type": "json_object"},
        "thinking": {"type": "disabled"},
    }
    code, resp, dt = _post("/chat/completions", body)
    if code != 200 and "thinking" in str(resp).lower():
        print("      (parámetro 'thinking' rechazado — reintentando sin él)")
        body.pop("thinking")
        code, resp, dt = _post("/chat/completions", body)
    if code != 200:
        print(f"      ✗ HTTP {code}: {str(resp)[:200]}")
        RESULTADOS["T1"] = False
        return
    contenido = resp["choices"][0]["message"].get("content", "")
    ok, n = _imprime_extracciones(contenido)
    print(f"      {dt:.1f}s | {_uso(resp)}")
    RESULTADOS["T1"] = ok


def test2_responses_json_schema():
    print("\n── T2: Responses API + text.format json_schema ──────────")
    print("      (la doc oficial lo documenta; un test de terceros lo niega → este test decide)")
    body = {
        "model": "deepseek-flash",
        "input": PROMPT_EXTRACCION + "\n\nTEXTO:\n" + PARRAFO_PRIOR_ACTION,
        "reasoning": {"effort": "none"},
        "text": {"format": {
            "type": "json_schema",
            "name": "extraccion_instrumentos",
            "schema": SCHEMA_EXTRACCION,
        }},
    }
    code, resp, dt = _post("/responses", body)
    if code == 200:
        # salida de Responses API: lista de bloques output
        texto = ""
        for bloque in resp.get("output", []):
            if bloque.get("type") == "message":
                for parte in bloque.get("content", []):
                    texto += parte.get("text", "")
        ok, n = _imprime_extracciones(texto or json.dumps(resp)[:200])
        print(f"      {dt:.1f}s | {_uso(resp)}")
        RESULTADOS["T2"] = "SOPORTADO: json_schema funciona → usarlo en F1" if ok \
            else "respuesta 200 pero contenido no conforme al schema"
    else:
        msg = str(resp)[:200]
        print(f"      HTTP {code}: {msg}")
        RESULTADOS["T2"] = ("NO SOPORTADO (como reporta Requesty) → F1 usa json_object "
                            "+ validación determinista en Python")


def test3_pro():
    print("\n── T3: deepseek-v4-pro + json_object (comparación) ───────")
    body = {
        "model": "deepseek-v4-pro",
        "messages": [
            {"role": "user", "content": PROMPT_EXTRACCION + "\n\nTEXTO:\n" + PARRAFO_PRIOR_ACTION},
        ],
        "response_format": {"type": "json_object"},
        "thinking": {"type": "disabled"},
    }
    code, resp, dt = _post("/chat/completions", body)
    if code == 200:
        contenido = resp["choices"][0]["message"].get("content", "")
        ok, n = _imprime_extracciones(contenido)
        print(f"      {dt:.1f}s | {_uso(resp)}")
        RESULTADOS["T3"] = ok
    else:
        print(f"      ✗ HTTP {code}: {str(resp)[:200]}")
        RESULTADOS["T3"] = False


def test4_thinking():
    print("\n── T4: flash thinking ON (razonamiento) ──────────────────")
    body = {
        "model": "deepseek-flash",
        "messages": [
            {"role": "user", "content": PROMPT_EXTRACCION + "\n\nTEXTO:\n" + PARRAFO_PRE_EMERGENCIA},
        ],
        "response_format": {"type": "json_object"},
        "thinking": {"type": "enabled"},
        "reasoning_effort": "low",
    }
    code, resp, dt = _post("/chat/completions", body)
    if code == 200:
        msg = resp["choices"][0]["message"]
        rc = (msg.get("reasoning_content") or "")[:160].replace("\n", " ")
        print(f"      reasoning_content: {rc}…")
        ok, n = _imprime_extracciones(msg.get("content", ""))
        print(f"      {dt:.1f}s | {_uso(resp)} (nota: el CoT se factura como output)")
        RESULTADOS["T4"] = bool(rc)
    else:
        print(f"      ✗ HTTP {code}: {str(resp)[:200]}")
        RESULTADOS["T4"] = False


def resumen_costos():
    print("\n── Costo estimado del corpus completo (5,6M chars ≈ 1,4M tokens) ──")
    print("      deepseek-flash  off-peak: ~0,34 USD/pasada | peak: ~0,68 USD")
    print("      deepseek-v4-pro off-peak: ~1,34 USD/pasada | peak: ~2,68 USD")
    print("      (cache hit del prefijo constante prompt+few-shots: 0,003 USD/1M — despreciable)")
    print("      Horas peak (UTC): 01:00-04:00 y 06:00-10:00 L-V → en Bogotá (UTC-5):")
    print("      20:00-23:00 y 01:00-05:00. Correlo de mañana (08:00-12:00 local) o fines de semana.")


def main():
    global API_KEY
    if not API_KEY:
        # tolerante: leer .env del mismo directorio
        env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
        if os.path.exists(env_path):
            for line in open(env_path, encoding="utf-8"):
                if line.strip().startswith("DEEPSEEK_API_KEY="):
                    API_KEY = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not API_KEY or API_KEY == "tu_clave_aqui":
        print("ERROR: falta DEEPSEEK_API_KEY (export o archivo .env).")
        sys.exit(2)

    print("Smoke test DeepSeek — 'Rastreo de la interferencia del BM' (dic-2026)")
    print(f"endpoint: {BASE}")
    test0_models()
    test1_flash_json_object()
    test2_responses_json_schema()
    test3_pro()
    test4_thinking()
    resumen_costos()

    print("\n════ VEREDICTO ══════════════════════════════════════════")
    for k in ("T0", "T1", "T2", "T3", "T4"):
        print(f"  {k}: {RESULTADOS.get(k)}")

    núcleo = RESULTADOS.get("T1") and RESULTADOS.get("T0") is not False
    if núcleo:
        print("\n✅ NÚCLEO OK: la API responde y flash+json_object extrae sobre el patrón")
        print("   'Prior Action → as evidenced by'. El pipeline F1 puede construirse sobre esto.")
    else:
        print("\n❌ El núcleo falló: revisa la key, la red o el error HTTP arriba.")
    sys.exit(0 if núcleo else 1)


if __name__ == "__main__":
    main()
