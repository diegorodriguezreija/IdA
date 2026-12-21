"""Fase 3, paso 1 (F2-15; ``datos/evaluacion/fase3_paso1/DISENO.md``, C.1 y las decisiones del 21/12/2026): la
necesidad dirige la búsqueda (cara ii: ``Explorar`` por necesidad en los mundos que dejan esperar, la frontera de
``SeguirEnMovimiento`` en los que no) y la neofobia baja con la privación (cara i: ``Alimentarse`` se acerca a lo nuevo
a la vista)."""

from typing import Any, Dict, List, Optional, Tuple

import pytest

from ida.nucleo import estrategia as est
from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Cuerpo, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.s1.reaccionar.estrategias import Alimentarse, SeguirEnMovimiento
from ida.s2.comun import EXPLORACION
from ida.s2.reaccionar.estrategias.explorar import Explorar


class _Tipo(Componente):
    def __init__(self, tipo: str) -> None:
        super().__init__(tipo)
        self.tipo = tipo


class _Frontera(Cuerpo):
    """Un cuerpo que ofrece la frontera de lo visto en el lugar ``destino``."""

    def __init__(self, destino: Optional[str]) -> None:
        self.destino = destino

    def ir_a_la_frontera(self, ctx: Any) -> Optional[str]:
        return self.destino


def _ctx(u: float = 0.8, verbos: Tuple[Verbo, ...] = (Verbo.MOVER, Verbo.ESPERAR), peligro: float = 0.0,
         lugares: Tuple[Tuple[str, float], ...] = (("a", 0.9), ("b", 0.2)), cosas: Tuple[Dict[str, Any], ...] = (),
         rasgo: Optional[str] = "nutritivo", frontera: Optional[str] = None, semilla: int = 1) -> Contexto:
    onda = Onda(5, 100, 1e9)
    ctx = Contexto(onda, Soma(alimentacion=20.0), Memoria(), Arquetipo(), Azar(semilla), Perfil(), set(verbos),
                   cuerpo=_Frontera(frontera) if frontera is not None else None)
    for nombre, novedad in lugares:
        onda.percibir("Exterocepcion", Pieza(nombre, "Exterocepcion",
                                             carga={"clase": "suelo", "rasgos": {"lugar": 1.0, "novedad": novedad}}))
    for i, rasgos in enumerate(cosas):
        onda.percibir("Objeto", Pieza(f"o{i}", "Objeto", 0.5, carga={"clase": f"cosa{i}", "rasgos": dict(rasgos)}))
    imp = _Tipo("Impulso")
    imp.sistema = "S1"
    imp.registrar(ctx, imp.pieza(ctx, "sed", u, carga={"intensidad": u, "objetivo": 0.0, "rasgo": rasgo}))
    if peligro > 0.0:
        onda.percibir("Supervivencia", Pieza("alarma", "Supervivencia", peligro, carga={"peligro": peligro}))
    return ctx


def _estrategia(d: est.Definicion, impulso: str = "sed", u: float = 0.8) -> Pieza:
    return est.nueva("S2", d, impulso, u, 0.0, 5)


# --- cara (ii), parte a: Explorar por necesidad en un mundo que deja esperar ---------------------------------------
def test_explorar_busca_por_necesidad_sin_calma_y_no_se_agota() -> None:
    d = Explorar()
    ctx = _ctx(u=1.0)                                    # sin calma: el soma tiene hambre 0,71
    assert not Explorar._calma(ctx)
    assert d.sirve("sed", "nutritivo") and d.elegible(ctx, "sed", 1.0)
    assert not d.agotable_para("sed") and d.agotable_para(EXPLORACION)
    propuestas = d.actuar(ctx, _estrategia(d, u=1.0))
    assert len(propuestas) == 1
    p = propuestas[0]
    assert p.verbo == Verbo.MOVER and p.objetivo == "a" and p.motivo == "buscar por necesidad"
    assert p.arousal == pytest.approx(0.2 + 0.3 * (0.25 + 0.75 * 1.0))
    notas: List[Dict[str, Any]] = ctx.onda.notas["caras"]   # type: ignore[assignment]
    assert notas == [{"cara": "ii_a", "impulso": "sed", "peligro": 0.0, "recordado": False}]


@pytest.mark.parametrize("cambio", [
    {"u": 0.3},                                               # sin urgencia (u ≤ 0,3)
    {"rasgo": None},                                          # un impulso que no es de una necesidad con rasgo
    {"verbos": (Verbo.MOVER,)},                               # un mundo que no deja esperar: es la parte b
    {"peligro": 0.3},                                         # el peligro tiene prioridad
    {"cosas": ({"nutritivo": 0.5, "proximidad": 0.4},)},      # algo con valor a la vista
    {"lugares": (("a", 0.0),)},                               # ningún lugar nuevo al que ir
])
def test_explorar_no_busca_por_necesidad_fuera_de_sus_condiciones(cambio: Dict[str, Any]) -> None:
    ctx = _ctx(**cambio)
    assert not Explorar().elegible(ctx, "sed", float(cambio.get("u", 0.8)))


def test_lo_que_sacia_otra_necesidad_no_detiene_la_busqueda() -> None:
    """Con dos necesidades que comparten rasgo (comer y beber), lo que solo sacia el hambre no es valor para la sed: con
    sed y bayas a la vista se sigue buscando; si lo que se ve sacia la sed, no."""
    for sacia_sed, elegible in ((0.0, True), (0.8, False)):
        ctx = _ctx(cosas=({"nutritivo": 0.8, "proximidad": 0.4},))
        ctx.onda.percibir("Apetencia", Pieza("o0", "Apetencia", carga={"satisface": {"hambre": 0.9, "sed": sacia_sed}}))
        assert Explorar().elegible(ctx, "sed", 0.8) is elegible


def test_explorar_con_lo_no_probado_a_la_vista_deja_actuar_a_la_cara_i() -> None:
    """Lo no probado es valor posible: con algo nuevo a la vista, (ii) no busca (si no, ganaría siempre a (i))."""
    ctx = _ctx(cosas=({"proximidad": 0.4},), verbos=(Verbo.MOVER, Verbo.ESPERAR, Verbo.COMER))
    assert not Explorar().elegible(ctx, "sed", 0.8)
    ctx = _ctx(cosas=({"proximidad": 0.4},))                  # sin COMER no se puede probar: no cuenta
    assert Explorar().elegible(ctx, "sed", 0.8)


def test_explorar_propone_con_probabilidad_u() -> None:
    d = Explorar()
    veces = sum(bool(d.actuar(_ctx(u=0.5, semilla=s), _estrategia(d, u=0.5))) for s in range(400))
    assert 160 <= veces <= 240


def test_explorar_sin_el_interruptor_es_la_de_antes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Explorar, "BUSCAR_POR_NECESIDAD", False)
    d = Explorar()
    ctx = _ctx(u=1.0)
    assert not d.sirve("sed", "nutritivo") and not d.elegible(ctx, "sed", 1.0)
    assert d.agotable_para("sed") and d.agotable_para(EXPLORACION)


# --- cara (ii), parte b: SeguirEnMovimiento hacia la frontera en un mundo que no deja esperar ------------------------
def test_seguir_en_movimiento_va_a_la_frontera_con_necesidad() -> None:
    ctx = _ctx(u=1.0, verbos=(Verbo.MOVER,), frontera="b")
    p = SeguirEnMovimiento().actuar(ctx, _estrategia(SeguirEnMovimiento(), u=1.0))
    assert p is not None and p.objetivo == "b" and p.arousal == pytest.approx(0.3)
    notas: List[Dict[str, Any]] = ctx.onda.notas["caras"]   # type: ignore[assignment]
    assert notas == [{"cara": "ii_b", "impulso": "sed", "peligro": 0.0, "recordado": False}]


@pytest.mark.parametrize("cambio", [{"u": 0.3}, {"rasgo": None}, {"peligro": 0.3},
                                    {"cosas": ({"nutritivo": 0.5, "proximidad": 0.4},)}, {"frontera": "z"}])
def test_seguir_en_movimiento_sin_necesidad_o_con_peligro_es_el_de_antes(cambio: Dict[str, Any]) -> None:
    """Fuera de sus condiciones, el destino y las extracciones del azar son las de antes (el vecino más nuevo)."""
    base = {"u": 1.0, "verbos": (Verbo.MOVER,), "frontera": "b", **cambio}
    ctx = _ctx(**base)
    p = SeguirEnMovimiento().actuar(ctx, _estrategia(SeguirEnMovimiento(), u=float(base["u"])))
    assert p is not None and p.objetivo == "a" and "caras" not in ctx.onda.notas
    assert ctx.azar._rng.random() == Azar(1)._rng.random()   # ninguna extracción del azar


def test_seguir_en_movimiento_sin_el_interruptor_es_el_de_antes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(SeguirEnMovimiento, "BUSCAR_POR_NECESIDAD", False)
    ctx = _ctx(u=1.0, verbos=(Verbo.MOVER,), frontera="b")
    p = SeguirEnMovimiento().actuar(ctx, _estrategia(SeguirEnMovimiento(), u=1.0))
    assert p is not None and p.objetivo == "a"


# --- cara (i): Alimentarse se acerca a lo nuevo a la vista --------------------------------------------------------
def _ctx_i(cosas: Tuple[Dict[str, Any], ...]) -> Contexto:
    return _ctx(cosas=cosas, verbos=(Verbo.MOVER, Verbo.ESPERAR, Verbo.COMER))


def test_alimentarse_ve_lo_nuevo_fuera_del_alcance() -> None:
    a = Alimentarse()
    ctx = _ctx_i(({"proximidad": 0.3}, {"proximidad": 0.6}))
    assert [o.id for o in a._nuevas_a_la_vista(ctx, lambda o: False)] == ["o1", "o0"]     # la más cercana primero
    assert a._nuevas_a_la_vista(_ctx_i(({"proximidad": 0.95},)), lambda o: False) == []  # al alcance: primer contacto
    assert a._nuevas_a_la_vista(_ctx_i(({"proximidad": 0.5, "agente": 1.0},)), lambda o: False) == []
    assert a._nuevas_a_la_vista(_ctx_i(({"proximidad": 0.5, "peligro": 0.5},)), lambda o: False) == []
    conocida = _ctx_i(({"proximidad": 0.5}, {"proximidad": 0.4, "nutritivo": 0.8}))
    assert a._nuevas_a_la_vista(conocida, lambda o: o.rasgo("nutritivo") >= 0.3) == []     # neofobia


def test_alimentarse_sin_el_interruptor_no_ve_lo_nuevo_lejos(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Alimentarse, "ACERCARSE_A_LO_NUEVO", False)
    assert Alimentarse()._nuevas_a_la_vista(_ctx_i(({"proximidad": 0.3},)), lambda o: False) == []


def test_alimentarse_sin_posiciones_no_se_acerca_ni_gasta_azar() -> None:
    ctx = _ctx_i(({"proximidad": 0.3},))
    assert Alimentarse()._acercarse_a_lo_nuevo(ctx, lambda o: False, 1.0) is None
    assert ctx.azar._rng.random() == Azar(1)._rng.random()


# --- integración con piezas reales: el laboratorio de MiniGrid ----------------------------------------------------
def _vida_lab(fases: List[Dict[str, Any]], config: Dict[str, Any], pasos: int) -> Dict[str, int]:
    from ida.core.latido import Organismo
    from ida.mundos.minigrid.laboratorio import MundoLaboratorio
    from ida.mundos.minigrid.laboratorio.entornos import ID_EXTINCION
    from ida.nucleo.linaje import Arquetipo as Arq
    from ida.sistemas import crear_sistemas

    m = MundoLaboratorio(ID_EXTINCION, dict(config, fases=fases), comer="toggle")
    caras: Dict[str, int] = {}
    try:
        m.reiniciar(31)
        org = Organismo(m, crear_sistemas(), Arq(linaje="MiniGrid"), Memoria(m.perfil.memoria), Azar(31))
        org.ops_por_ms = 40.0

        def al_latir(o: Any, onda: Any) -> None:
            for c in onda.notas.get("caras", []):
                caras[c["cara"]] = caras.get(c["cara"], 0) + 1
                assert c["peligro"] < 0.3 and not c.get("recordado")

        org.vivir(20 * pasos, al_latir=al_latir)
        assert int(org.contadores["guillotinas"]) == 0
    finally:
        m.cerrar()
    return caras


def test_integracion_las_caras_actuan_en_el_laboratorio() -> None:
    """Cara (ii)b en una sala vacía con hambre alta (la celda B, más corta) y cara (i) con el comedero a la vista y
    hambre (la celda N): actúan, sin peligro ni destino recordado y sin latidos cortados."""
    pytest.importorskip("minigrid")
    b = _vida_lab([{"fase": "B", "pausa": 40, "nivel": 8.0}],
                  {"tamano": 15, "comedero": [7, 0], "agente": [7, 7], "rumbo": 3, "ventana": 1, "intervalo": 1,
                   "gasto": 0.0, "racion": 0.32}, 40)
    assert b.get("ii_b", 0) > 0 and "ii_a" not in b
    n = _vida_lab([{"fase": "N", "ensayos": 1, "alimenta": True, "nivel": 8.0}],
                  {"tamano": 9, "comedero": [4, 0], "agente": [4, 6], "rumbo": 3, "ventana": 40, "intervalo": 1,
                   "gasto": 0.0, "racion": 0.32}, 41)
    assert n.get("i", 0) > 0


# --- paso 1b (``datos/evaluacion/fase3_paso1/DISENO.md``, «Paso 1b»): B.1 y B.4 ------------------------------------
def test_b1_la_cara_i_no_ve_lo_nuevo_con_peligro_presente(monkeypatch: pytest.MonkeyPatch) -> None:
    a = Alimentarse()
    cosas = ({"proximidad": 0.3},)
    con_peligro = _ctx(cosas=cosas, verbos=(Verbo.MOVER, Verbo.ESPERAR, Verbo.COMER), peligro=0.3)
    assert a._nuevas_a_la_vista(con_peligro, lambda o: False) == []
    assert a._acercarse_a_lo_nuevo(con_peligro, lambda o: False, 1.0) is None
    poco = _ctx(cosas=cosas, verbos=(Verbo.MOVER, Verbo.ESPERAR, Verbo.COMER), peligro=0.29)
    assert [o.id for o in a._nuevas_a_la_vista(poco, lambda o: False)] == ["o0"]
    monkeypatch.setattr(Alimentarse, "LO_NUEVO_RESPETA_PELIGRO", False)   # la cara (i) del paso 1
    assert [o.id for o in a._nuevas_a_la_vista(con_peligro, lambda o: False)] == ["o0"]


def _cosa(i: int, clase: str, saliencia: float) -> Pieza:
    return Pieza(f"c{i}", "Exterocepcion", saliencia, carga={"clase": clase, "rasgos": {}})


def test_b4_la_atencion_toma_uno_de_cada_clase_antes_de_repetir() -> None:
    from ida.s1.interpretar.objeto import atendidas
    from ida.sistemas.piezas import MAX_OBJETOS

    rio = [_cosa(i, "rio", 0.3 - 0.01 * i) for i in range(10)]
    arbusto = _cosa(99, "arbusto", 0.1)
    cosas = rio + [arbusto]                                   # en orden de saliencia, como ``_cosas``
    assert arbusto not in atendidas(cosas, False)             # la atención de siempre: 7 casillas de río
    nuevas = atendidas(cosas, True)
    assert len(nuevas) == MAX_OBJETOS                         # uno de cada clase primero, el resto por saliencia
    assert nuevas == rio[:MAX_OBJETOS - 1] + [arbusto]        # en el orden de saliencia de siempre
    pocas = cosas[:MAX_OBJETOS]                               # con 7 o menos, idéntico
    assert atendidas(pocas, True) == atendidas(pocas, False) == pocas
    distintas = [_cosa(i, f"k{i}", 1.0 - 0.1 * i) for i in range(9)]   # las 7 más salientes ya distintas: idéntico
    assert atendidas(distintas, True) == atendidas(distintas, False)


def _vida_pradera(sem_vida: int, pasos: int, b1: bool, b4: bool, monkeypatch: pytest.MonkeyPatch) -> Dict[str, int]:
    """Una vida de la pradera sin manual con las caras del paso 1 y B.1 y B.4 como se pidan: cuántas veces la cara (i)
    propuso con peligro presente y en cuántos latidos un arbusto percibido no llegó a la atención."""
    from ida.core.latido import Organismo
    from ida.mundos.pradera import MundoPradera
    from ida.s1.interpretar.objeto import Objeto
    from ida.sistemas import crear_sistemas

    monkeypatch.setattr(Alimentarse, "LO_NUEVO_RESPETA_PELIGRO", b1)
    monkeypatch.setattr(Objeto, "UNO_POR_CLASE", b4)
    m = MundoPradera(lobos=3, reposicion=60, longitud=pasos)
    m.reiniciar(sem_vida)
    org = Organismo(m, crear_sistemas(), Arquetipo(), Memoria(m.perfil.memoria), Azar(sem_vida))
    org.ops_por_ms = 40.0
    cuenta = {"i_con_peligro": 0, "arbusto_sin_atender": 0, "arbusto_percibido": 0, "arbusto_sin_atender_mas_de_7": 0,
              "arbusto_sin_atender_sin_agotar": 0}

    def al_latir(o: Any, onda: Any) -> None:
        for c in onda.notas.get("caras", []):
            if c["cara"] == "i" and c["peligro"] >= 0.3:
                cuenta["i_con_peligro"] += 1
        brutos = [str(p.carga.get("clase")) for p in onda.ev("Exterocepcion").values() if p.rasgo("lugar") < 0.5]
        atendidos = {str(p.carga.get("clase")) for p in onda.ev("Objeto").values()}
        if any(c.startswith("arbusto") for c in brutos):
            cuenta["arbusto_percibido"] += 1
            if not any(c.startswith("arbusto") for c in atendidos):
                cuenta["arbusto_sin_atender"] += 1
                cuenta["arbusto_sin_atender_mas_de_7"] += len(brutos) > 7
                cuenta["arbusto_sin_atender_sin_agotar"] += len(brutos) > 7 and not onda.amplitud_agotada

    org.vivir(20 * pasos, al_latir=al_latir)
    assert int(org.contadores["guillotinas"]) == 0
    return cuenta


def test_integracion_b1_sin_propuestas_de_la_cara_i_con_peligro(monkeypatch: pytest.MonkeyPatch) -> None:
    """La vida 32035 sin manual: con la cara (i) del paso 1, propone acercarse a lo nuevo con un lobo presente (D.4 del
    encargo 44); con B.1, nunca."""
    assert _vida_pradera(32035, 3000, False, False, monkeypatch)["i_con_peligro"] > 0
    assert _vida_pradera(32035, 3000, True, False, monkeypatch)["i_con_peligro"] == 0


def test_integracion_b4_el_arbusto_percibido_llega_a_la_atencion(monkeypatch: pytest.MonkeyPatch) -> None:
    """La vida 31091 sin manual (A.2 del paso 1b): sin B.4, junto al río el arbusto percibido no llega a la atención; con
    B.4 (en la pradera hay menos de 7 clases de cosas), con más de 7 cosas percibidas llega siempre que el latido no
    agote su amplitud (si la agota, la Onda conserva las de más arousal, como siempre). Con 7 o menos, B.4 no cambia nada."""
    antes = _vida_pradera(31091, 3000, True, False, monkeypatch)
    assert antes["arbusto_sin_atender_sin_agotar"] > 0
    despues = _vida_pradera(31091, 3000, True, True, monkeypatch)
    assert despues["arbusto_percibido"] > 0 and despues["arbusto_sin_atender_sin_agotar"] == 0
    assert despues["arbusto_sin_atender"] < antes["arbusto_sin_atender"]
