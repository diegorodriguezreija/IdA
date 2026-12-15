"""Fase 2, paso 0b (§6.4): los diagnósticos del aprovechamiento de herramientas/evaluar_crafter.py, con un mundo y una
Onda de juguete (solo leen; no hace falta Crafter)."""

import os
import sys
from types import SimpleNamespace
from typing import Any, Dict, List, Optional

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import evaluar_crafter as ec  # noqa: E402

from ida.nucleo.mundo import Necesidad  # noqa: E402
from ida.nucleo.vocabulario import Verbo  # noqa: E402


class Mundo:
    def __init__(self) -> None:
        self.t = 0
        self.jugador = SimpleNamespace(pos=(10, 10))
        self.mapa: Dict[Any, str] = {}
        self._logros: List[str] = []
        self.env = SimpleNamespace(_world=self)
        self.area = (64, 64)

    def __getitem__(self, xy: Any) -> Any:
        return (self.mapa.get(tuple(xy), "grass"), None)

    def logros(self) -> List[str]:
        return list(self._logros)


def _org() -> Any:
    nec = (Necesidad("hambre", ("comida",), 95.0, "nutritivo"), Necesidad("sed", ("agua",), 95.0, "nutritivo"))
    return SimpleNamespace(perfil=SimpleNamespace(necesidades=nec))


def _onda(comida: float, agua: float, verbo: Optional[Verbo] = None, clase: str = "", motivo: str = "",
          delta: Optional[Dict[str, float]] = None, mensaje: str = "") -> Any:
    intero = {"comida": SimpleNamespace(carga={"valor": comida}), "agua": SimpleNamespace(carga={"valor": agua})}
    acc = {} if verbo is None else {"Accion": {"Accion": SimpleNamespace(carga={
        "verbo": verbo, "clase": clase, "motivo": motivo, "delta": delta or {}, "obtenido": None, "mensaje": mensaje})}}
    return SimpleNamespace(ev=lambda tipo: intero if tipo == "Interocepcion" else {}, reactiva=SimpleNamespace(ef=acc))


def _latir(d: Any, m: Mundo, onda: Any, pasos: int = 1, mover: bool = False) -> None:
    m.t += pasos
    if mover:
        m.jugador.pos = (m.jugador.pos[0] + 1, m.jugador.pos[1])
    d.latir(None, onda)


def test_recorrido_y_sed_alta():
    m = Mundo()
    d = ec.DiagnosticosCrafter(_org(), m)
    _latir(d, m, _onda(100, 100))                    # sin déficit: no empieza búsqueda
    _latir(d, m, _onda(100, 80), mover=True)         # sed > 0: empieza
    _latir(d, m, _onda(100, 40), mover=True)         # sed alta (déficit ≥ 0,5)
    _latir(d, m, _onda(100, 40), pasos=2)
    _latir(d, m, _onda(100, 52))                     # bebe: acaba la búsqueda (3 latidos después de empezar)
    _latir(d, m, _onda(100, 63))                     # sigue bebiendo: no empieza otra
    _latir(d, m, _onda(100, 63), mover=True)         # se va con sed: empieza otra, abierta al morir
    r = d.cerrar()
    assert r["recorrido"]["sed"]["pasos"] == [4] and r["recorrido"]["sed"]["casillas"] == [1]
    assert r["recorrido"]["sed"]["abierta_al_final"] is True
    assert r["recorrido"]["hambre"]["busquedas"] == 0
    assert r["necesidad_alta"]["sed"]["latidos_pct"] == round(100 * 2 / 7, 2)
    assert r["necesidad_alta"]["sed"]["pasos_pct"] == round(100 * 3 / 8, 2)


def test_idas_recordadas_que_acaban_en_consumo():
    m = Mundo()
    d = ec.DiagnosticosCrafter(_org(), m)
    _latir(d, m, _onda(100, 70, Verbo.MOVER, "lugar", "volver a agua (mapa, 5 pasos)"))
    _latir(d, m, _onda(100, 70, Verbo.MOVER, "lugar", "volver a agua (mapa, 4 pasos)"))
    _latir(d, m, _onda(100, 70, Verbo.MOVER, "lugar", "explorar"))
    _latir(d, m, _onda(100, 81, Verbo.COMER, "agua", "beber", delta={"alimentacion": 11.0}))
    _latir(d, m, _onda(90, 81, Verbo.MOVER, "lugar", "orientación: recordar vaca"))
    for _ in range(ec.VENTANA_CONSUMO + 1):
        _latir(d, m, _onda(90, 81, Verbo.ESPERAR, "", "esperar"))
    r = d.cerrar()["idas_recordadas"]
    assert r["agua"]["idas"] == 1 and r["agua"]["con_consumo"] == 1 and r["agua"]["pasos"] == [2]
    assert r["vaca"]["idas"] == 1 and r["vaca"]["con_consumo"] == 0 and r["vaca"]["por_tipo"] == {"orientacion": 1}


def test_vueltas_a_una_mesa_construida():
    m = Mundo()
    d = ec.DiagnosticosCrafter(_org(), m)
    m.mapa[(11, 10)] = "table"
    _latir(d, m, _onda(100, 100))                    # sin logro de construirla: no cuenta
    m._logros = ["place_table"]
    _latir(d, m, _onda(100, 100))                    # junto desde el principio: no es una vuelta
    m.jugador.pos = (30, 30)
    _latir(d, m, _onda(100, 100))                    # fuera de la vista
    m.jugador.pos = (12, 11)
    _latir(d, m, _onda(100, 100, Verbo.USAR, "", "fabricar", mensaje="logro: make_wood_pickaxe"))   # vuelve y la usa
    m.jugador.pos = (14, 10)
    _latir(d, m, _onda(100, 100))                    # se aparta sin perderla de vista
    m.jugador.pos = (12, 10)
    _latir(d, m, _onda(100, 100))                    # junto otra vez, sin haberla perdido de vista: no es vuelta
    r = d.cerrar()["vueltas_construidos"]
    assert r["mesa"] == {"vueltas": 1, "con_uso": 1}
    assert r["horno"] == {"vueltas": 0, "con_uso": 0}


def test_agregado():
    eps = [{"logros": ["place_table"], "diagnosticos": {
        "recorrido": {"hambre": {"busquedas": 1, "pasos": [10], "casillas": [5], "abierta_al_final": False},
                      "sed": {"busquedas": 2, "pasos": [4, 6], "casillas": [1, 3], "abierta_al_final": True}},
        "necesidad_alta": {"hambre": {"latidos_pct": 10.0, "pasos_pct": 12.0}, "sed": {"latidos_pct": 0.0, "pasos_pct": 0.0}},
        "idas_recordadas": {"agua": {"idas": 2, "con_consumo": 1, "pasos": [1, 3], "por_tipo": {"mapa": 2}}},
        "vueltas_construidos": {"mesa": {"vueltas": 2, "con_uso": 1}, "horno": {"vueltas": 0, "con_uso": 0}}}}]
    a = ec.agregar_diagnosticos(eps)
    assert a["recorrido"]["sed"] == {"busquedas": 2, "pasos_media": 5.0, "pasos_mediana": 5.0, "casillas_media": 2.0,
                                     "casillas_mediana": 2.0, "abiertas_al_final": 1}
    assert a["idas_recordadas"]["agua"]["pasos_media"] == 2.0
    assert a["vueltas_construidos"]["mesa"] == {"vueltas": 2, "con_uso": 1, "episodios_con_construido": 1}
    assert ec.agregar_diagnosticos([]) == {}
