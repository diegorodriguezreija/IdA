"""Fase 2, paso 2, iteración de diseño 2 (``datos/evaluacion/fase2_paso2/DISENO.md``, H.4 y H.11): la ganancia neta del
forrajeo en ``Alimentarse`` (``GANANCIA_NETA``). Se come lo que está al alcance solo si su valor neto, con el descuento del
gradiente de ``Valoracion`` (nutritivo·(1 − d/alcance)), no es menor que el del mejor destino de comida."""

from types import SimpleNamespace
from typing import Any, Dict, Optional, Tuple

import pytest

from ida.cuerpos.cuadricula import Cuadricula
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse

AQUI = (5, 5)
ALCANCE = 16.0
GIRO = {"izquierda": "left", "derecha": "right", "avanzar": "forward", "comer": "forward"}
NETO_CERCA = 0.6 * (1.0 - 1.0 / ALCANCE)   # lo de al alcance (distancia 1), con el valor de una clase creída


def _ctx(lugares: Dict[Tuple[int, int], Tuple[float, float]], con_espacio: bool = True) -> Any:
    """El individuo en ``AQUI``; una W creída (0,6) al norte, al alcance; ``lugares``: pos -> (nutritivo, peligro)."""
    onda = Onda(2, 50, 100.0)
    onda.percibir("Propiocepcion", Pieza(id="yo", tipo="Propiocepcion", carga={
        "ubicacion": f"celda_{AQUI[0]}_{AQUI[1]}", "cuerpo": {"orientacion": (0, -1)}}))
    for p, (nut, pel) in lugares.items():
        onda.percibir("Exterocepcion", Pieza(id=f"celda_{p[0]}_{p[1]}", tipo="Exterocepcion", carga={
            "clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0, "nutritivo": nut, "peligro": pel},
            "datos": {"pos": p}}))
    onda.percibir("Exterocepcion", _cerca(datos=True))
    cuerpo = Cuadricula(max_sinergia=3, locomocion="giro", primitivas=GIRO)
    espacio = cuerpo if con_espacio else SimpleNamespace(con_espacio=False)
    perfil = SimpleNamespace(escala=SimpleNamespace(alcance_gradiente=ALCANCE))
    mem = SimpleNamespace(tiene_seccion=lambda n: False)
    return SimpleNamespace(onda=onda, memoria=mem, espacio=espacio, cuerpo=cuerpo, perfil=perfil)


def _cerca(nut: float = 0.6, peligro: float = 0.0, datos: bool = False) -> Pieza:
    """La W al alcance. Como la entregan ``objetos`` (``ida/sistemas/piezas.py``), sin ``datos``: su posición solo está en
    la pieza de la exterocepción (``datos=True``), que ``_ctx`` percibe. Así falló la primera implementación, que leía
    la posición de la pieza de ``objetos`` y nunca comparaba (hito de la iteración 2, 17/12/2026)."""
    carga = {"clase": "caja", "rasgos": {"proximidad": 1.0, "nutritivo": nut, "peligro": peligro}}
    if datos:
        carga["datos"] = {"pos": (5, 4)}
    return Pieza(id="caja_5_4", tipo="Exterocepcion", carga=carga)


def _vale_mas_lejos(lugares: Dict[Tuple[int, int], Tuple[float, float]], cerca: Optional[Pieza] = None,
                    con_espacio: bool = True) -> bool:
    return Alimentarse()._vale_mas_lejos(_ctx(lugares, con_espacio), cerca if cerca is not None else _cerca())


def test_con_un_solo_valor_por_clase_se_come_lo_cercano() -> None:
    # el mejor lugar acerca a otra W creída a distancia 1: vale lo mismo que lo de al alcance (empate exacto)
    assert NETO_CERCA == 0.6 * (1.0 - 1 / ALCANCE)
    assert not _vale_mas_lejos({(6, 5): (0.6 * (1.0 - 1 / ALCANCE), 0.0)})
    assert not _vale_mas_lejos({(6, 5): (0.6 * (1.0 - 2 / ALCANCE), 0.0)})
    assert not _vale_mas_lejos({})                                    # sin destino


def test_lo_que_vale_mas_lejos_gana_a_lo_cercano() -> None:
    # una W recordada (v + (1 − v)·1 = 1) a distancia 2 del lugar: 1·(1 − 2/16) = 0,875 > 0,5625
    assert _vale_mas_lejos({(6, 5): (1.0 * (1.0 - 2 / ALCANCE), 0.0)})
    # lo cercano solo por hábito (nutritivo 0) frente a algo creído a la vista
    assert _vale_mas_lejos({(6, 5): (0.6 * (1.0 - 3 / ALCANCE), 0.0)}, _cerca(nut=0.0))


def test_el_peligro_cuenta_con_la_clave_de_cada_lado() -> None:
    # el destino con peligro pierde con su clave (nutritivo − 1,5·peligro)
    assert not _vale_mas_lejos({(6, 5): (0.875, 0.3)})
    # lo cercano con peligro pierde frente a un destino seguro que vale lo mismo
    assert _vale_mas_lejos({(6, 5): (NETO_CERCA, 0.0)}, _cerca(peligro=0.1))


def test_sin_espacio_o_apagada_como_antes(monkeypatch: pytest.MonkeyPatch) -> None:
    mejor = {(6, 5): (0.875, 0.0)}
    assert not _vale_mas_lejos(mejor, con_espacio=False)
    monkeypatch.setattr(Alimentarse, "GANANCIA_NETA", False)
    assert not _vale_mas_lejos(mejor)
