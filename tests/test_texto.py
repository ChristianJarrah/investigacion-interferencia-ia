# -*- coding: utf-8 -*-
"""texto.py: detección de encoding ANTES de cualquier pase LLM (regla del investigador)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from texto import detectar_encoding, leer_texto  # noqa: E402


def _tmp(tmp_path, contenido: bytes) -> Path:
    f = tmp_path / "doc.txt"
    f.write_bytes(contenido)
    return f


def test_utf8_limpio(tmp_path):
    f = _tmp(tmp_path, "Colombia CAS 1997 reform".encode("utf-8"))
    info = detectar_encoding(f)
    assert info["encoding"] == "utf-8" and not info["ufffd_incrustados"]


def test_cp1252_con_seccion(tmp_path):
    f = _tmp(tmp_path, "Art\xedculo 7 \xa7 budget reform".encode("cp1252"))
    info = detectar_encoding(f)
    assert info["encoding"] == "cp1252", info
    texto, _ = leer_texto(f)
    assert "§" in texto and "í" in texto


def test_utf8_roto_declarado(tmp_path):
    # 'é' válido + un byte suelto inválido después: utf-8 roto del OCR
    f = _tmp(tmp_path, "reforma \xe9 x\xa2".encode("utf-8") + b"\x81")
    info = detectar_encoding(f)
    # 0x81 no mapea en cp1252 → latin-1 (nunca falla) o, sin ese byte, utf-8-replace
    assert info["encoding"] in ("latin-1", "utf-8-replace"), info


def test_latin1_puro(tmp_path):
    f = _tmp(tmp_path, "Costo \xa2 25 decreto \xa7 5".encode("latin-1"))
    info = detectar_encoding(f)
    assert info["encoding"] == "cp1252", info  # sin bytes sin mapeo → cp1252 (mismos chars altos)
    texto, _ = leer_texto(f)
    assert "¢" in texto and "§" in texto
