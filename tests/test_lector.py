"""Fase 2, paso 2: el lector del índice por relación (``datos/evaluacion/fase2_paso2/DISENO.md``, H.13). Lo activo de
NUTRITIVO cuya pieza no se ve, y se ha vuelto a ver desde su último efecto (la marca reaferente), atrae con la posición
en que se vio:

- la sección da lo recordado (``Activo.recordadas``);
- rama sin necesidades: entra en el gradiente de ``Valoracion`` (con hambre y el rasgo «nutritivo» sin ambigüedad);
- rama por necesidad: ``Alimentarse`` va hacia lo recordado que satisface el impulso (F1-4: la comida con hambre, el agua
  con sed);
- integración: en una vida del laboratorio, con las piezas tal como las entrega el mundo, el gradiente lleva lo
  recordado; con ``MemoriaTrabajo.ACTIVA`` apagado, nunca.
"""

import os
import sys
from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Tuple

import pytest

from ida.cuerpos.cuadricula import Cuadricula
from ida.nucleo.memoria.activo import Activo
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Relacion, Verbo
from ida.s1.interpretar.apetencia import Aliestesia
from ida.s1.reaccionar.estrategias.alimentarse import ACERCARSE, Alimentarse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

N = Relacion.NUTRITIVO
AQUI = (5, 5)
GIRO = {"izquierda": "left", "derecha": "right", "avanzar": "forward", "comer": "forward"}


# --------------------------------------------------------------------------------------------- la sección
def test_la_seccion_da_lo_recordado_que_no_se_ve() -> None:
    s = Activo(4)
    s.registrar("vaca_1", "vaca", N, 1)
    s.registrar("vaca_2", "vaca", N, 2)
    s.ver("vaca_1", (1, 2))
    assert s.recordadas(N, set()) == {"vaca_1": ("vaca", 0.75, (1, 2))}   # vaca_2 no se ha vuelto a ver
    assert s.recordadas(N, {"vaca_1"}) == {}                                # se ve: no es recuerdo
    assert s.recordadas(Relacion.UTIL, set()) == {}
    s.ver("vaca_2", None)                                                   # sin posición, no se puede ir
    assert set(s.recordadas(N, set())) == {"vaca_1"}
    s.registrar("vaca_1", "vaca", N, 3)                                     # refresco: quita la marca
    assert s.recordadas(N, set()) == {}


# --------------------------------------------------------------------------------------------- rama por necesidad
def _aliestesia() -> Aliestesia:
    a = Aliestesia()
    for _ in range(6):
        a.aprender_satisface("vaca", {"hambre": True, "sed": False})
        a.aprender_satisface("agua", {"hambre": False, "sed": True})
    return a


def _ctx(impulso: str, recordadas: Dict[str, Tuple[str, Tuple[int, int]]], visibles: Optional[List[str]] = None,
         con_satisface: bool = True) -> Any:
    """El individuo en ``AQUI`` con los cuatro lugares vecinos a la vista; ``recordadas``: id -> (clase, posición en que
    se vio). ``visibles``: ids que se ven ahora."""
    onda = Onda(2, 50, 100.0)
    onda.percibir("Propiocepcion", Pieza(id="yo", tipo="Propiocepcion", carga={
        "ubicacion": f"celda_{AQUI[0]}_{AQUI[1]}", "cuerpo": {"orientacion": (0, -1)}}))
    for p in ((4, 5), (6, 5), (5, 4), (5, 6)):
        onda.percibir("Exterocepcion", Pieza(id=f"celda_{p[0]}_{p[1]}", tipo="Exterocepcion", carga={
            "clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0}, "datos": {"pos": p}}))
    for id in visibles or []:
        onda.percibir("Exterocepcion", Pieza(id=id, tipo="Exterocepcion", carga={"clase": "piedra", "rasgos": {}}))
    onda.proponer("Impulso", Pieza(id=impulso, tipo="Impulso", carga={"intensidad": 0.8}))
    activo = Activo(4)
    for id, (clase, pos) in recordadas.items():
        activo.registrar(id, clase, N, 1)
        activo.ver(id, pos)
    secciones: Dict[str, Any] = {"activo": activo}
    if con_satisface:
        secciones["satisface"] = _aliestesia()
    mem = SimpleNamespace(tiene_seccion=lambda n: n in secciones, seccion=lambda n: secciones[n],
                          proposicion=lambda c, r: None)
    cuerpo = Cuadricula(max_sinergia=3, locomocion="giro", primitivas=GIRO)
    perfil = SimpleNamespace(escala=SimpleNamespace(alcance_gradiente=16.0), necesidades=[])
    return SimpleNamespace(onda=onda, memoria=mem, espacio=cuerpo, cuerpo=cuerpo, perfil=perfil, latido=10, con_experiencia=False,
                           verbos=[Verbo.MOVER, Verbo.COMER], extra={})


RECUERDOS = {"vaca_1": ("vaca", (5, 1)), "agua_1": ("agua", (9, 5))}


def test_por_necesidad_va_a_lo_recordado_que_satisface_el_impulso() -> None:
    con_hambre = Alimentarse._recordada(_ctx("hambre", RECUERDOS), "hambre")
    assert con_hambre is not None and con_hambre[0].id == "celda_5_4" and con_hambre[2] == "vaca"
    con_sed = Alimentarse._recordada(_ctx("sed", RECUERDOS), "sed")
    assert con_sed is not None and con_sed[0].id == "celda_6_5" and con_sed[2] == "agua"   # F1-4: nunca la vaca con sed


def test_por_necesidad_propone_acercarse_a_lo_recordado() -> None:
    a = Alimentarse()
    ctx = _ctx("hambre", RECUERDOS)
    assert a._paso_por_necesidad(ctx, "hambre") == ACERCARSE
    assert a._elegible_por_necesidad(ctx, "hambre")
    estrategia = Pieza(id="e", tipo="Estrategia", carga={"impulso": "hambre", "paso": ACERCARSE})
    prop = a._actuar_por_necesidad(ctx, estrategia)
    assert prop is not None and prop.verbo == Verbo.MOVER and prop.objetivo == "celda_5_4"


def test_por_necesidad_sin_recuerdo_valido_no_atrae() -> None:
    assert Alimentarse._recordada(_ctx("hambre", RECUERDOS, visibles=["vaca_1"]), "hambre") is None   # se ve
    assert Alimentarse._recordada(_ctx("hambre", RECUERDOS, con_satisface=False), "hambre") is None
    assert Alimentarse._recordada(_ctx("sed", {"vaca_1": ("vaca", (5, 1))}), "sed") is None
    assert not Alimentarse()._elegible_por_necesidad(_ctx("sed", {"vaca_1": ("vaca", (5, 1))}), "sed")


# --------------------------------------------------------------------------------------------- rama sin necesidades
def _vida_lab(al_latir: Any) -> Dict[str, Any]:
    pytest.importorskip("scipy")
    pytest.importorskip("minigrid")
    import laboratorio as lab
    import laboratorio_rd as lrd
    from ida.nucleo.azar import Azar
    espec = lrd.leer_espec("minigrid")
    m = lrd.crear_mundo(espec, "minigrid")
    try:
        fila, _, _ = lab.vida_ida(m, Azar(31).derivar(1), espec, plazo=40, al_latir=al_latir, linaje="MiniGrid")
    finally:
        m.cerrar()
    return fila


def _gradiente_de_lo_visible(o: Any, onda: Any, cuenta: List[int]) -> None:
    """Cuenta los lugares cuyo ``nutritivo`` supera el gradiente que dan solo las cosas vistas (lo que añade el lector)."""
    from ida.s1.sentir.valoracion import DESEABLE
    esp = o._ctx.espacio
    yo = onda.ev("Propiocepcion").get("yo")
    aqui = esp.posicion(yo.carga.get("ubicacion"))
    alcance = o._ctx.perfil.escala.alcance_gradiente
    piezas = list(onda.ev("Exterocepcion").values())
    vistas = [(tuple(p.carga["datos"]["pos"]), p.rasgo("nutritivo")) for p in piezas
              if p.rasgo("lugar") < 0.5 and "pos" in p.carga.get("datos", {}) and p.rasgo("nutritivo") > DESEABLE]
    for p in piezas:
        if p.rasgo("lugar") < 0.5 or "pos" not in p.carga.get("datos", {}):
            continue
        c, valor = tuple(p.carga["datos"]["pos"]), 0.0
        for q, v in vistas:
            d, d_aqui = esp.distancia(c, q), esp.distancia(aqui, q)
            if d is not None and d_aqui is not None and d < d_aqui:
                valor = max(valor, v * (1.0 - d / alcance))
        cuenta[0] += 1
        cuenta[1] += int(p.rasgo("nutritivo") > valor + 1e-9)


def test_en_el_laboratorio_el_gradiente_lleva_lo_recordado(monkeypatch: pytest.MonkeyPatch) -> None:
    """Integración con las piezas del mundo real (la lección de ``_al_alcance``): en el laboratorio (rama sin
    necesidades) algún lugar huele a una W recordada que no se ve; con la memoria apagada, ninguno."""
    from ida.core.memoria.memoria_trabajo import MemoriaTrabajo
    encendida = [0, 0]
    fila = _vida_lab(lambda o, onda: _gradiente_de_lo_visible(o, onda, encendida))
    assert fila["latidos_cortados"] == 0
    assert encendida[0] > 0 and encendida[1] > 0
    monkeypatch.setattr(MemoriaTrabajo, "ACTIVA", False)
    apagada = [0, 0]
    _vida_lab(lambda o, onda: _gradiente_de_lo_visible(o, onda, apagada))
    assert apagada[0] > 0 and apagada[1] == 0


def test_el_gradiente_no_lleva_lo_recordado_si_nutritivo_es_ambiguo() -> None:
    """Como en Crafter: con hambre y sed declaradas con «nutritivo», un lugar no diría si huele a comida o a agua."""
    from ida.nucleo.mundo import Necesidad
    from ida.s1.sentir.valoracion import Valoracion
    una = SimpleNamespace(perfil=SimpleNamespace(necesidades=[Necesidad("hambre", ("comida",), 95, "nutritivo")]))
    dos = SimpleNamespace(perfil=SimpleNamespace(necesidades=[Necesidad("hambre", ("comida",), 95, "nutritivo"),
                                                              Necesidad("sed", ("agua",), 95, "nutritivo")]))
    assert Valoracion._nutritivo_sin_ambiguedad(una)
    assert not Valoracion._nutritivo_sin_ambiguedad(dos)
