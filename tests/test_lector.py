"""Fase 2, paso 2: el lector del índice por relación (``datos/evaluacion/fase2_paso2/DISENO.md``, H.13) con la opción B
de la iteración 3 (H.14): la memoria sesga la competición entre candidatos (orden, v + (1 − v)·a) y no el valor con el que
se decide si responder (umbral, v).

- la sección da lo recordado, con la activación decaída (``Activo.recordadas``);
- con un solo candidato, la decisión es la de ``main``; con varios, lo recordado gana a igual valor;
- las piezas del lector pasan los umbrales con v;
- sin nada a la vista, lo recordado no crea un destino; con ``RecordarComida`` decidido a ir, solo ordena su propuesta;
- rama por necesidad: lo recordado que satisface el impulso compite con lo visible (F1-4: la comida con hambre);
- integración: en una vida del laboratorio, con las piezas tal como las entrega el mundo, el gradiente lleva lo
  recordado; con ``MemoriaTrabajo.ACTIVA`` apagado, nunca.
"""

import math
import os
import sys
from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Tuple

import pytest

from ida.cuerpos.cuadricula import Cuadricula
from ida.nucleo.memoria.activo import Activo
from ida.nucleo.mundo import Necesidad
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import EstadoSaber, Relacion, Verbo
from ida.s1.comun import _destino_comida
from ida.s1.interpretar.apetencia import Aliestesia
from ida.s1.reaccionar.estrategias.alimentarse import ACERCARSE, BUSCAR, Alimentarse
from ida.s1.sentir.valoracion import Valoracion
from ida.s2.reaccionar.estrategias.recordar_comida import RecordarComida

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
    assert s.recordadas(N, set(), 1) == {"vaca_1": ("vaca", 0.75, (1, 2))}   # vaca_2 no se ha vuelto a ver
    clase, a, pos = s.recordadas(N, set(), 151)["vaca_1"]                     # decae con la edad (τ = 150)
    assert (clase, pos) == ("vaca", (1, 2)) and a == pytest.approx(0.75 * math.exp(-1.0))
    assert s.recordadas(N, {"vaca_1"}, 1) == {}                                # se ve: no es recuerdo
    assert s.recordadas(Relacion.UTIL, set(), 1) == {}
    s.ver("vaca_2", None)                                                      # sin posición, no se puede ir
    assert set(s.recordadas(N, set(), 2)) == {"vaca_1"}
    s.registrar("vaca_1", "vaca", N, 3)                                        # refresco: quita la marca
    assert s.recordadas(N, set(), 3) == {}


# --------------------------------------------------------------------------------------------- el contexto
def _aliestesia() -> Aliestesia:
    a = Aliestesia()
    for _ in range(6):
        a.aprender_satisface("vaca", {"hambre": True, "sed": False})
        a.aprender_satisface("caja", {"hambre": True, "sed": False})
        a.aprender_satisface("agua", {"hambre": False, "sed": True})
    return a


CREIDAS = frozenset({"vaca", "caja", "agua"})
_PROP = SimpleNamespace(estado=lambda t: EstadoSaber.DEMOSTRADA, confianza_en=lambda t: 0.9)


def _ctx(impulso: str = "hambre", recordadas: Optional[Dict[str, Tuple[str, Tuple[int, int]]]] = None,
         visibles: Optional[Dict[str, Tuple[str, Tuple[int, int], float]]] = None, activas: Tuple[str, ...] = (),
         con_satisface: bool = True, atendidas: bool = True, hambre: float = 0.71, plan_rc: bool = False) -> Any:
    """El individuo en ``AQUI`` mirando al norte, con los cuatro lugares vecinos a la vista.

    - ``recordadas``: id -> (clase, posición en que se vio): entradas marcadas cuya pieza no se ve.
    - ``visibles``: id -> (clase, posición, proximidad): lo que se ve; ``activas``, cuáles de ellas tienen entrada.
    - ``atendidas``: si lo visible pasa a la atención (piezas ``Objeto``).
    - ``plan_rc``: ``RecordarComida`` sabe que la caja es nutritiva y dónde se vio (en (5, 0), por el norte).
    Lo valora ``Valoracion`` (las cosas, con v; los lugares, el gradiente)."""
    onda = Onda(2, 50, 100.0)
    onda.percibir("Propiocepcion", Pieza(id="yo", tipo="Propiocepcion", carga={
        "ubicacion": f"celda_{AQUI[0]}_{AQUI[1]}", "cuerpo": {"orientacion": (0, -1)}}))
    for p in ((4, 5), (6, 5), (5, 4), (5, 6)):
        onda.percibir("Exterocepcion", Pieza(id=f"celda_{p[0]}_{p[1]}", tipo="Exterocepcion", carga={
            "clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0}, "datos": {"pos": p}}))
    for id, (clase, pos, prox) in (visibles or {}).items():
        onda.percibir("Exterocepcion", Pieza(id=id, tipo="Exterocepcion", carga={
            "clase": clase, "rasgos": {"proximidad": prox}, "datos": {"pos": pos}}))
    onda.proponer("Impulso", Pieza(id=impulso, tipo="Impulso", carga={"intensidad": 0.8}))
    activo = Activo(4)
    for id, (clase, pos) in (recordadas or {}).items():
        activo.registrar(id, clase, N, 1)
        activo.ver(id, pos)
    for id in activas:
        activo.registrar(id, (visibles or {})[id][0], N, 1)
    secciones: Dict[str, Any] = {"activo": activo}
    if con_satisface:
        secciones["satisface"] = _aliestesia()
    saber = {("caja", N): _PROP} if plan_rc else {}
    mem = SimpleNamespace(
        tiene_seccion=lambda n: n in secciones, seccion=lambda n: secciones[n], activa=True, saber=saber, registros={},
        proposicion=lambda c, r: _PROP if c in CREIDAS and r == N else None,
        valor_accion=lambda verbo, clase, t, necesidad=None: 0.6 if clase in CREIDAS else 0.0,
        peligrosa=lambda c, t=None: False, demostrada=lambda c, r, t: False,
        donde_esta=lambda c: "celda_5_0", ruta=lambda a, b: "celda_5_4", olvidar_donde=lambda c, autor: None)
    cuerpo = Cuadricula(max_sinergia=3, locomocion="giro", primitivas=GIRO)
    perfil = SimpleNamespace(escala=SimpleNamespace(alcance_gradiente=16.0), rasgos_declarados=(),
                             necesidades=[Necesidad("hambre", ("comida",), 95, "nutritivo")],
                             mecanismos=SimpleNamespace(evocacion=False, plan=False), volver_a_lo_visto=False)
    ctx = SimpleNamespace(onda=onda, memoria=mem, espacio=cuerpo, cuerpo=cuerpo, perfil=perfil, latido=10,
                          con_experiencia=plan_rc, verbos=[Verbo.MOVER, Verbo.COMER], extra={},
                          soma=SimpleNamespace(hambre=lambda: hambre), ubicacion=lambda: f"celda_{AQUI[0]}_{AQUI[1]}")
    valoracion = Valoracion()
    valoracion.modificar = lambda c, p, carga=None, **k: p.carga.update(carga or {})   # type: ignore[method-assign]
    valoracion.reactiva(ctx)
    if atendidas:
        for id in visibles or {}:
            e = onda.ev("Exterocepcion")[id]
            onda.percibir("Objeto", Pieza(id=id, tipo="Objeto", carga={"clase": e.carga["clase"], "rasgos": dict(e.carga["rasgos"])}))
            onda.percibir("Apetencia", Pieza(id=id, tipo="Apetencia", carga={
                "satisface": dict(_aliestesia().satisfaccion(e.carga["clase"]) or {}), "deseo": 0.0}))
    return ctx


def _nutritivo(ctx: Any) -> Dict[str, float]:
    return {i: p.rasgo("nutritivo") for i, p in ctx.onda.ev("Exterocepcion").items()}


def _lugares(ctx: Any) -> List[Any]:
    return [p for p in ctx.onda.ev("Exterocepcion").values() if p.rasgo("lugar") >= 0.5]


def _acercarse(ctx: Any, impulso: str = "hambre") -> Any:
    estrategia = Pieza(id="e", tipo="Estrategia", carga={"impulso": impulso, "paso": ACERCARSE})
    return Alimentarse()._actuar_por_necesidad(ctx, estrategia)


DOS = {"caja_2_5": ("caja", (2, 5), 0.5), "caja_8_5": ("caja", (8, 5), 0.5)}   # a la misma distancia, oeste y este


# --------------------------------------------------------------------------------------------- orden frente a umbral
def test_con_un_solo_candidato_la_decision_es_la_de_main() -> None:
    una = {"caja_5_2": ("caja", (5, 2), 0.5)}
    sin, con = _ctx(visibles=una), _ctx(visibles=una, activas=("caja_5_2",))
    assert _nutritivo(con) == _nutritivo(sin) and _nutritivo(con)["caja_5_2"] == 0.6   # el umbral, con v
    assert Valoracion._fuentes(con) is None                                          # sin competición
    assert Valoracion.orden_lugares(con, _lugares(con)) == {p.id: p.rasgo("nutritivo") for p in _lugares(con)}
    assert _destino_comida(con).id == _destino_comida(sin).id == "celda_5_4"
    a, b = _acercarse(sin), _acercarse(con)
    assert (a.verbo, a.objetivo, a.arousal) == (b.verbo, b.objetivo, b.arousal) == (Verbo.MOVER, "celda_5_4", a.arousal)


def test_con_varios_lo_recordado_gana_a_igual_valor() -> None:
    sin, con = _ctx(visibles=DOS), _ctx(visibles=DOS, activas=("caja_8_5",))
    assert _nutritivo(con) == _nutritivo(sin)                                      # el umbral no cambia
    assert _nutritivo(con)["celda_4_5"] == _nutritivo(con)["celda_6_5"]
    assert _destino_comida(sin).id == "celda_4_5"                                  # empate: el primero
    assert _destino_comida(con).id == "celda_6_5"                                  # lo recordado gana
    cajas = {o.id: o for o in con.onda.ev("Exterocepcion").values() if o.clase == "caja"}
    assert Valoracion.orden_cosa(con, cajas["caja_8_5"]) > Valoracion.orden_cosa(con, cajas["caja_2_5"]) == 0.6
    assert _acercarse(sin).objetivo == "celda_4_5" and _acercarse(con).objetivo == "celda_6_5"
    # lo visible frente a una entrada que no se ve (el lector), a la misma distancia
    lector = _ctx(visibles={"caja_2_5": DOS["caja_2_5"]}, recordadas={"caja_9": ("caja", (8, 5))})
    assert _nutritivo(lector)["celda_6_5"] == _nutritivo(lector)["celda_4_5"] == pytest.approx(0.6 * (1 - 2 / 16))
    assert _destino_comida(lector).id == "celda_6_5"
    prop = _acercarse(lector)
    assert prop.objetivo == "celda_6_5" and "recordada" in prop.motivo
    s = max((_aliestesia().satisfaccion("caja") or {})["hambre"], 0.6)   # la fuerza, sin la memoria (umbral), como lo visible
    assert prop.arousal == pytest.approx(0.25 + 0.6 * (0.25 + 0.75 * 0.8) * s)


def test_las_piezas_del_lector_pasan_los_umbrales_con_v() -> None:
    # una entrada de una clase que no se cree nutritiva (v = 0) no entra en el gradiente aunque su activación sea alta
    ctx = _ctx(visibles={"caja_2_5": DOS["caja_2_5"]}, recordadas={"piedra_1": ("piedra", (8, 5))})
    assert _nutritivo(ctx)["celda_6_5"] == 0.0 and Valoracion._fuentes(ctx) is None
    assert _destino_comida(ctx).id == "celda_4_5"
    # con sed, la vaca recordada no compite (F1-4): el umbral de «satisface»
    sed = _ctx("sed", visibles={"agua_2_5": ("agua", (2, 5), 0.5)}, recordadas={"vaca_1": ("vaca", (8, 5))})
    assert Alimentarse._recordada(sed, "sed") is None and _acercarse(sed, "sed").objetivo == "celda_4_5"
    assert Alimentarse._recordada(_ctx(recordadas={"vaca_1": ("vaca", (8, 5))}, con_satisface=False), "hambre") is None


def test_sin_nada_a_la_vista_lo_recordado_no_crea_destino() -> None:
    for recuerdos in ({"caja_9": ("caja", (8, 5))}, {"caja_9": ("caja", (8, 5)), "caja_7": ("caja", (5, 1))}):
        ctx = _ctx(recordadas=recuerdos)
        assert all(_nutritivo(ctx)[p.id] == 0.0 for p in _lugares(ctx))
        assert _destino_comida(ctx) is None
        a = Alimentarse()
        assert not a._elegible_por_necesidad(ctx, "hambre") and a._paso_por_necesidad(ctx, "hambre") == BUSCAR
        assert RecordarComida()._plan(ctx, "hambre") is None                       # sin su plan, nadie va


def test_recordar_comida_decide_ir_y_lo_recordado_solo_ordena() -> None:
    rc = RecordarComida()
    propia = rc._plan(_ctx(plan_rc=True), "hambre")
    assert propia is not None and propia[0].id == "celda_5_4"                         # main: hacia donde vio la caja
    # una entrada más cerca (4 frente a 5): dos candidatos, gana la entrada; la fuerza no cambia
    con = rc._plan(_ctx(plan_rc=True, recordadas={"caja_9": ("caja", (9, 5))}), "hambre")
    assert con is not None and con[0].id == "celda_6_5" and con[1:] == propia[1:]
    # RecordarComida no decide ir (sin hambre bastante): la entrada no crea destino
    assert rc._plan(_ctx(plan_rc=True, recordadas={"caja_9": ("caja", (9, 5))}, hambre=0.2), "hambre") is None
    # algo deseable en la percepción, no atendido: lo recordado entra por el gradiente, no por RecordarComida
    vista = rc._plan(_ctx(plan_rc=True, recordadas={"caja_9": ("caja", (9, 5))},
                          visibles={"caja_2_5": DOS["caja_2_5"]}, atendidas=False), "hambre")
    assert vista is not None and vista[0].id == "celda_5_4"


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
    necesidades) algún lugar huele a una W recordada que no se ve; con la memoria apagada (la de trabajo y, desde el
    paso 3, la episódica), ninguno."""
    from ida.core.memoria.memoria_episodica import MemoriaEpisodica
    from ida.core.memoria.memoria_trabajo import MemoriaTrabajo
    encendida = [0, 0]
    fila = _vida_lab(lambda o, onda: _gradiente_de_lo_visible(o, onda, encendida))
    assert fila["latidos_cortados"] == 0
    assert encendida[0] > 0 and encendida[1] > 0
    monkeypatch.setattr(MemoriaTrabajo, "ACTIVA", False)
    monkeypatch.setattr(MemoriaEpisodica, "ACTIVA", False)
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
