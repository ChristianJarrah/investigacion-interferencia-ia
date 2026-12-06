#!/usr/bin/env python3
"""Lectura y verificación de encoding de los TXT del archivo del BM.

REGLA DEL INVESTIGADOR (2026-12-06): el encoding se VERIFICA ANTES de pasar
cualquier archivo por un LLM — nunca leer a ciegas con errors="replace"
(basura silenciosa al modelo). Los TXT del Banco NO son siempre UTF-8:
1997/2002 son cp1252/latin-1 y 2011 es UTF-8 roto del propio OCR del Banco.

Orden de detección: utf-8 estricto → cp1252 (solo si no tiene bytes sin
mapear ni secuencias utf-8 válidas) → latin-1. El mojibake (Ã© etc. en la
lectura cp1252) revela que el archivo ES utf-8 roto: se lee utf-8 con
errors="replace" DECLARADO (pérdida mínima de un archivo ya corrupto).
También cuenta los U+FFFD YA incrustados (corrupción previa del propio
Banco, no de nuestra lectura).
"""
from pathlib import Path

# bytes sin mapeo en cp1252 (0x81, 0x8D, 0x8F, 0x90, 0x9D)
CP1252_SIN_MAPEO = {0x81, 0x8D, 0x8F, 0x90, 0x9D}
_MOJIBAKE = ("Ã©", "Ã³", "Ã­", "Ã±", "Ã", "Ãº")


def detectar_encoding(ruta: Path) -> dict:
    b = Path(ruta).read_bytes()
    info = {
        "bytes": len(b), "encoding": None, "nota": "",
        "ufffd_incrustados": 0, "byte_conflicto": None, "mojibake": False,
    }
    # 1. utf-8 estricto
    try:
        t = b.decode("utf-8")
        info["encoding"] = "utf-8"
        info["ufffd_incrustados"] = t.count("\ufffd")
        if info["ufffd_incrustados"]:
            info["nota"] = ("utf-8 válido pero con U+FFFD incrustados por el OCR "
                            "del propio Banco: corrupción previa, no de lectura")
        return info
    except UnicodeDecodeError as e:
        info["byte_conflicto"] = f"0x{b[e.start]:02x}@{e.start}"
    # 2. cp1252 — solo si no tiene bytes sin mapear
    if not (set(b) & CP1252_SIN_MAPEO):
        t = b.decode("cp1252")
        info["mojibake"] = any(p in t for p in _MOJIBAKE)
        if info["mojibake"]:
            # hay secuencias utf-8 válidas en el archivo → es utf-8 roto
            info["encoding"] = "utf-8-replace"
            n = b.decode("utf-8", errors="replace").count("\ufffd")
            info["ufffd_incrustados"] = n
            info["nota"] = (f"utf-8 ROTO del OCR del Banco: leer utf-8 con "
                            f"errors='replace' DECLARADO ({n} bytes perdidos, ya "
                            "corruptos de origen)")
        else:
            info["encoding"] = "cp1252"
            info["nota"] = "cp1252 (Windows): caracteres como §/¢/° mapean bien"
        return info
    # 3. latin-1 (nunca falla)
    info["encoding"] = "latin-1"
    info["nota"] = "latin-1: contiene bytes sin mapeo en cp1252"
    return info


def leer_texto(ruta: Path) -> tuple[str, dict]:
    """Lee el archivo con el encoding DETECTADO. Devuelve (texto, info)."""
    info = detectar_encoding(ruta)
    b = Path(ruta).read_bytes()
    if info["encoding"] == "utf-8-replace":
        texto = b.decode("utf-8", errors="replace")
    else:
        texto = b.decode(info["encoding"])
    return texto, info
