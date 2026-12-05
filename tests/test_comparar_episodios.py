"""``herramientas/comparar_episodios.py``: compara episodio a episodio dos JSON de ``evaluar_crafter.py`` por su firma
(pasos y logros), y descarta el último episodio de la medida si se cortó por el tope de pasos."""

import json
import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERRAMIENTA = os.path.join(RAIZ, "herramientas", "comparar_episodios.py")


def _json(ruta, pasos, episodios):
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump({"commit": "abcdef0123", "pasos": pasos,
                   "por_episodio": [{"pasos": p, "logros": logros} for p, logros in episodios]}, f)
    return str(ruta)


def _salida(*args):
    return subprocess.run([sys.executable, HERRAMIENTA, *args], capture_output=True, text=True, check=True).stdout


def test_identicos_y_primer_distinto(tmp_path):
    ref = _json(tmp_path / "ref.json", 100, [(10, ["a"]), (20, ["b", "a"]), (30, [])])
    igual = _json(tmp_path / "igual.json", 100, [(10, ["a"]), (20, ["a", "b"]), (30, [])])
    distinto = _json(tmp_path / "distinto.json", 100, [(10, ["a"]), (21, ["a", "b"]), (30, [])])
    assert "idénticos: 3 de 3" in _salida(ref, igual) and "distinto (índice base 0): ninguno" in _salida(ref, igual)
    salida = _salida(ref, distinto, "--episodio", "1")
    assert "idénticos: 2 de 3" in salida and "distinto (índice base 0): 1" in salida
    assert "episodio 1 en medida: 21 pasos, 2 logros" in salida


def test_descarta_el_ultimo_episodio_cortado(tmp_path):
    ref = _json(tmp_path / "ref.json", 100, [(10, ["a"]), (20, ["b"]), (30, [])])
    corta = _json(tmp_path / "corta.json", 25, [(10, ["a"]), (20, ["b"]), (5, [])])
    assert "idénticos: 2 de 2" in _salida(ref, corta)
