"""Fase 2, paso 0c: con el mapa cambiante, el paso elegido persiste en un empate y la navegación no oscila.

El caso del diagnóstico del paso 0b (§2b): el individuo en (5, 5), mirando al norte, con la comida en diagonal. Los dos
lugares que acercan, el este y el norte, valen lo mismo (0,487). El orden de la percepción es relativo al cuerpo: el
primero es el que no tiene delante. Con el mapa cambiante, el motor solo gira (G4a). Sin persistencia, el empate cambia
de lado tras cada giro y el individuo gira sin avanzar; con ella, gira una vez y avanza.
"""

from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Tuple

import pytest

from ida.cuerpos.cuadricula import Cuadricula
from ida.cuerpos.cuadricula.memoria import MapaCuadricula
from ida.cuerpos.cuadricula.motor import a_la_derecha, a_la_izquierda
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo
from ida.s1.comun import _destino_comida
from ida.sistemas.piezas import lugares

GIRO = {"izquierda": "left", "derecha": "right", "avanzar": "forward", "comer": "forward", "coger": "pickup",
        "soltar": "drop", "usar": "toggle"}
TODAS = ["left", "right", "forward", "pickup", "drop", "toggle", "done"]
AQUI = (5, 5)
ESTE, NORTE = (6, 5), (5, 4)


def _mem(mapa: MapaCuadricula) -> Any:
    return SimpleNamespace(tiene_seccion=lambda n: n == "cuadricula", seccion=lambda n: mapa,
                           seccion_propia=lambda n, d: mapa)


def _ctx(cuerpo: Cuadricula, mapa: MapaCuadricula, rumbo: Tuple[int, int], previa: Optional[Dict[str, Any]],
         valores: Optional[Dict[Tuple[int, int], float]] = None) -> Any:
    anterior = {"Accion": {"Accion": Pieza(id="Accion", tipo="Accion", carga=previa)}} if previa else None
    onda = Onda(2, 50, 100.0, ef_anterior=anterior)
    onda.percibir("Propiocepcion", Pieza(id="yo", tipo="Propiocepcion", carga={
        "ubicacion": f"celda_{AQUI[0]}_{AQUI[1]}", "cuerpo": {"orientacion": rumbo}}))
    valores = valores or {ESTE: 0.487, NORTE: 0.487}
    delante = (AQUI[0] + rumbo[0], AQUI[1] + rumbo[1])
    for p in sorted(valores, key=lambda p: p == delante):   # el orden de la percepción: primero el que no está delante
        onda.percibir("Exterocepcion", Pieza(id=f"celda_{p[0]}_{p[1]}", tipo="Exterocepcion", carga={
            "clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0, "nutritivo": valores[p]},
            "datos": {"pos": p}}))
    return SimpleNamespace(onda=onda, memoria=_mem(mapa), espacio=cuerpo, cuerpo=cuerpo)


def _acercarse(dinamico: bool, latidos: int = 8) -> List[List[str]]:
    """Las primitivas de cada latido de «acercarse a la comida», hasta que avanza."""
    cuerpo = Cuadricula(max_sinergia=3, locomocion="giro", primitivas=GIRO)
    mapa = MapaCuadricula()
    mapa.dinamico = dinamico
    rumbo, previa, hechas = (0, -1), None, []
    for _ in range(latidos):
        ctx = _ctx(cuerpo, mapa, rumbo, previa)
        destino = _destino_comida(ctx)
        assert destino is not None
        motor = cuerpo.motor()
        assert motor is not None
        primitivas = motor.primitivas(SimpleNamespace(carga={"verbo": Verbo.MOVER, "objetivo": destino.id}), ctx, TODAS)
        hechas.append(primitivas)
        if "forward" in primitivas:
            break
        for p in primitivas:
            rumbo = a_la_derecha(rumbo) if p == "right" else a_la_izquierda(rumbo)
        previa = {"verbo": Verbo.MOVER, "objetivo": destino.id, "primitivas": primitivas, "exito": True}
    return hechas


def test_con_el_mapa_cambiante_el_empate_persiste_y_avanza() -> None:
    assert _acercarse(dinamico=True) == [["right"], ["forward"]]   # gira una vez (lazo cerrado) y avanza


def test_ablacion_el_empate_cambia_de_lado_y_solo_gira(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Cuadricula, "PERSISTIR_PASO", False)
    hechas = _acercarse(dinamico=True)
    assert len(hechas) == 8 and all(len(p) == 1 and p[0] in ("left", "right") for p in hechas)
    assert all(a != b for a, b in zip(hechas, hechas[1:], strict=False))   # el vaivén de 0b: derecha, izquierda, derecha…


def test_sin_mapa_cambiante_no_cambia_nada() -> None:
    assert _acercarse(dinamico=False) == [["right", "forward"]]    # gira y avanza en una Actuación, como siempre
    cuerpo = Cuadricula(max_sinergia=3, locomocion="giro", primitivas=GIRO)
    previa = {"verbo": Verbo.MOVER, "objetivo": "celda_6_5", "primitivas": ["right"], "exito": True}
    assert cuerpo.paso_que_persiste(_ctx(cuerpo, MapaCuadricula(), (1, 0), previa)) is None


def test_no_avanza_tras_girar_en_la_misma_actuacion() -> None:
    """La prudencia del modo cambiante se conserva: ningún latido junta un giro y el avance."""
    for primitivas in _acercarse(dinamico=True):
        assert not ("forward" in primitivas and len(primitivas) > 1)


def test_cede_en_cuanto_deja_de_ser_un_mejor_paso() -> None:
    cuerpo = Cuadricula(max_sinergia=3, locomocion="giro", primitivas=GIRO)
    mapa = MapaCuadricula()
    mapa.dinamico = True
    previa = {"verbo": Verbo.MOVER, "objetivo": "celda_6_5", "primitivas": ["right"], "exito": True}
    empate = _ctx(cuerpo, mapa, (1, 0), previa)
    assert [p.id for p in lugares(empate)][0] == "celda_6_5"
    destino = _destino_comida(empate)
    assert destino is not None and destino.id == "celda_6_5"
    mejor_otro = _ctx(cuerpo, mapa, (1, 0), previa, {ESTE: 0.40, NORTE: 0.487})
    destino = _destino_comida(mejor_otro)
    assert destino is not None and destino.id == "celda_5_4"


def test_solo_con_locomocion_por_giro_y_casilla_contigua() -> None:
    mapa = MapaCuadricula()
    mapa.dinamico = True
    directa = Cuadricula()
    previa = {"verbo": Verbo.MOVER, "objetivo": "celda_6_5", "primitivas": ["move_right"], "exito": True}
    assert directa.paso_que_persiste(_ctx(directa, mapa, (1, 0), previa)) is None
    giro = Cuadricula(max_sinergia=3, locomocion="giro", primitivas=GIRO)
    lejos = {"verbo": Verbo.MOVER, "objetivo": "celda_7_5", "primitivas": ["forward"], "exito": True}
    assert giro.paso_que_persiste(_ctx(giro, mapa, (1, 0), lejos)) is None
    otro_verbo = {"verbo": Verbo.COGER, "objetivo": "celda_6_5", "primitivas": ["pickup"], "exito": True}
    assert giro.paso_que_persiste(_ctx(giro, mapa, (1, 0), otro_verbo)) is None
    assert giro.paso_que_persiste(_ctx(giro, mapa, (1, 0), previa)) == "celda_6_5"


# --- Iteración 2: la misma persistencia en el destino de la frontera (``ir_a_la_frontera``) -------------------------

def _sala(ys: range = range(-2, 3)) -> MapaCuadricula:
    """Casillas vacías vistas en x de −2 a 2 y en ``ys``; lo de fuera, sin ver (frontera en los bordes)."""
    mapa = MapaCuadricula()
    for x in range(-2, 3):
        for y in ys:
            mapa.casillas[(x, y)] = "vacio"
    mapa.paso_libre["vacio"] = 1
    mapa.pisadas.add("vacio")
    return mapa


def _ctx_frontera(mapa: MapaCuadricula, cuerpo: Cuadricula, previa: Optional[Dict[str, Any]]) -> Any:
    anterior = {"Accion": {"Accion": Pieza(id="Accion", tipo="Accion", carga=previa)}} if previa else None
    onda = Onda(2, 50, 100.0, ef_anterior=anterior)
    onda.percibir("Propiocepcion", Pieza(id="yo", tipo="Propiocepcion", carga={
        "ubicacion": "celda_0_0", "cuerpo": {"orientacion": (1, 0)}}))
    for p in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        onda.percibir("Exterocepcion", Pieza(id=f"celda_{p[0]}_{p[1]}", tipo="Exterocepcion", carga={
            "clase": "vacio", "rasgos": {"lugar": 1.0, "proximidad": 1.0}, "datos": {"pos": p}}))
    memoria = SimpleNamespace(tiene_seccion=lambda n: n == "cuadricula", seccion=lambda n: mapa,
                              peligrosa=lambda clase: False)
    return SimpleNamespace(onda=onda, memoria=memoria, con_experiencia=True, ubicacion=lambda: "celda_0_0",
                           espacio=cuerpo, cuerpo=cuerpo)


def test_frontera_la_casilla_que_persiste_gana_si_es_primer_paso_de_una_ruta_minima() -> None:
    from ida.cuerpos.cuadricula.mapa import ir_a_la_frontera
    ctx = _ctx_frontera(_sala(), Cuadricula(), None)
    assert ir_a_la_frontera(ctx) == ((1, 0), 2)                    # sin persistencia: el orden de VECINAS
    assert ir_a_la_frontera(ctx, (0, 1)) == ((0, 1), 2)            # empata en longitud: se mantiene
    assert ir_a_la_frontera(ctx, (5, 5)) == ((1, 0), 2)            # no contigua: no cuenta


def test_frontera_cede_si_deja_de_ser_un_mejor_paso() -> None:
    from ida.cuerpos.cuadricula.mapa import ir_a_la_frontera
    ctx = _ctx_frontera(_sala(range(-2, 4)), Cuadricula(), None)   # por el sur, la frontera queda a 3 pasos
    assert ir_a_la_frontera(ctx, (0, 1)) == ((1, 0), 2)


def test_frontera_solo_en_el_modo_cambiante_y_con_ablacion(monkeypatch: pytest.MonkeyPatch) -> None:
    previa = {"verbo": Verbo.MOVER, "objetivo": "celda_0_1", "primitivas": ["right"], "exito": True}
    giro = Cuadricula(max_sinergia=3, locomocion="giro", primitivas=GIRO)
    cambiante = _sala()
    cambiante.dinamico = True
    assert giro.ir_a_la_frontera(_ctx_frontera(cambiante, giro, previa)) == "celda_0_1"
    assert giro.ir_a_la_frontera(_ctx_frontera(_sala(), giro, previa)) == "celda_1_0"          # mapa quieto
    directa = Cuadricula()
    assert directa.ir_a_la_frontera(_ctx_frontera(cambiante, directa, previa)) == "celda_1_0"  # sin giro
    monkeypatch.setattr(Cuadricula, "PERSISTIR_PASO", False)
    assert giro.ir_a_la_frontera(_ctx_frontera(cambiante, giro, previa)) == "celda_1_0"        # ablación
