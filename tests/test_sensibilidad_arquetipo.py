"""``herramientas/sensibilidad_arquetipo.py``: (a) primera divergencia entre arquetipos con la misma semilla y (b) el
contrafactual con copias del organismo, que no deben cambiar la vida del original."""

import os
import sys

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from herramientas import sensibilidad_arquetipo as sa  # noqa: E402


def test_primera_divergencia():
    a = [("mover", "x"), ("coger", "y"), ("mover", "z")]
    assert sa.primera_divergencia(a, list(a)) is None
    assert sa.primera_divergencia(a, [("mover", "x"), ("usar", "y"), ("mover", "z")]) == 2
    assert sa.primera_divergencia(a, a[:2]) == 3          # la vida más corta acaba antes: diverge en el latido siguiente


def test_minigrid_siempre_y_contrafactual_sin_efectos_secundarios():
    pytest.importorskip("minigrid")

    def vida(p, c):
        return sa._minigrid("MiniGrid-Empty-5x5-v0", 31, 2, False, p, 40.0, c)

    res = sa.medir(vida)
    assert set(res["siempre"]) == {"Osado", "Prudente", "Reactivo"}
    for s in res["siempre"].values():
        assert s["episodios_comparados"] == 2
        assert len(s["primera_divergencia_por_episodio"]) == 2
    c = res["contrafactual"]
    assert c["comprobacion_b"] is True                     # las copias no cambian la vida del Equilibrado
    assert c["latidos"] == sum(e["latidos"] for e in res["episodios_referencia"])
    for v in c["por_arquetipo"].values():
        assert 0 <= v["distintos"] <= c["latidos"]


def test_la_copia_con_el_mismo_arquetipo_no_difiere():
    """Una copia con los rasgos del propio Equilibrado elige siempre lo mismo que él (mismo estado y mismo azar)."""
    pytest.importorskip("minigrid")
    copias = sa.Copias({"Igual": sa.PERFILES["Equilibrado"]})
    sa._minigrid("MiniGrid-Empty-5x5-v0", 31, 1, False, sa.PERFILES["Equilibrado"], 40.0, copias)
    assert copias.latidos > 0 and copias.distintos["Igual"] == 0
