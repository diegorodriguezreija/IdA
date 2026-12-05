"""``evaluar_minigrid.py --desde``: los episodios son independientes, así que medir desde el episodio K da lo mismo que
los episodios K… de una medición desde el 1."""

import os
import sys

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

pytest.importorskip("minigrid")

from herramientas.evaluar_minigrid import evaluar_entorno  # noqa: E402

CAMPOS = ("episodio", "semilla", "exito", "causa_fin", "pasos", "latidos", "pos_final")


def _firmas(res):
    return [tuple(f[c] for c in CAMPOS) for f in res["por_episodio"]]


def test_desde_da_los_mismos_episodios_que_la_medicion_entera():
    entera = evaluar_entorno("MiniGrid-Empty-5x5-v0", 3, 31, plazo_logico=40.0, constantes=False, quiet=True)
    resto = evaluar_entorno("MiniGrid-Empty-5x5-v0", 2, 31, plazo_logico=40.0, constantes=False, quiet=True, desde=2)
    assert [f["episodio"] for f in resto["por_episodio"]] == [2, 3]
    assert _firmas(resto) == _firmas(entera)[1:]


def test_desde_con_el_azar():
    entera = evaluar_entorno("MiniGrid-Empty-5x5-v0", 3, 31, azar=True, quiet=True)
    resto = evaluar_entorno("MiniGrid-Empty-5x5-v0", 1, 31, azar=True, quiet=True, desde=3)
    assert _firmas(resto) == _firmas(entera)[2:]
