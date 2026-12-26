"""Encargo 79: la herramienta de diagnóstico de la exploración (``herramientas/exploracion.py``)."""

import pytest

from herramientas import exploracion as ex


def test_camino_va_a_la_meta_mas_cercana_en_orden_fijo() -> None:
    libres = {(x, 0) for x in range(5)} | {(0, y) for y in range(5)}
    r = ex.camino((0, 0), {(3, 0), (0, 4)}, libres, set())
    assert r == ((3, 0), (1, 0))
    assert ex.camino((0, 0), {(3, 0)}, libres, {(1, 0)}) is None


def test_tramos_cuenta_actos_y_pasos() -> None:
    actos = ["recorrer", "recorrer", "ir:x", "recorrer", None]
    antes = [0, 1, 2, 4, 5]
    despues = [1, 2, 4, 5, 6]
    assert ex.tramos(actos, antes, despues, "recorrer") == [(2, 2), (1, 1)]


def test_softmax_p() -> None:
    p = ex.softmax_p({"a": [0.0, 0.0, 0.0], "b": [0.0, 0.0, 0.0]}, "a")
    assert abs(p - 0.5) < 1e-12


def test_variante_se_retira_al_salir() -> None:
    from ida.core.actuar.tribunal_v2 import TribunalV2
    from ida.cuerpos.cuadricula.core.sentir.repertorio import Repertorio
    from ida.s2.reaccionar.valor_llevado import ValorLlevado

    antes = (Repertorio.reactiva, ValorLlevado.novedad, TribunalV2.reactiva)
    with ex.variante("IC"):
        assert (Repertorio.reactiva, ValorLlevado.novedad, TribunalV2.reactiva) != antes
    assert (Repertorio.reactiva, ValorLlevado.novedad, TribunalV2.reactiva) == antes
    with pytest.raises(ValueError):
        with ex.variante("X"):
            pass


def test_r_es_la_ida_congelada_y_c_sigue_compromisos() -> None:
    pytest.importorskip("minigrid")
    from herramientas.arnes.medicion import ejecutar_linaje

    r = ex.medir_linaje("MiniGrid-FourRooms-v0", "R", 7, 1, 2)
    ref = ejecutar_linaje("MiniGrid-FourRooms-v0", 7, 1, 2, (1, 2), (), 40.0, metrica="pasos")
    assert sum(f["pasos"] for f in r["vidas"]) / 2 == ref["media_deciden"]
    c = ex.medir_linaje("MiniGrid-FourRooms-v0", "C", 7, 1, 2)
    assert sum(f["forzados"] for f in c["vidas"]) > 0
    assert sum(f["compromisos"] for f in c["vidas"]) > 0
    i = ex.medir_linaje("MiniGrid-FourRooms-v0", "I", 7, 1, 2)
    assert i["latidos_cortados"] == 0
