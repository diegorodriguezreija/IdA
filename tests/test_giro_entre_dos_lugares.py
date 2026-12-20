"""F2-19: el giro entre dos lugares (``datos/evaluacion/fase2_giro/DISENO.md``).

Una pieza recordada que está de espaldas compite como lugar: su casilla, a distancia 0 de ella. La misma pieza de frente
compite como cosa, a distancia 1. Si la primera vale más que la segunda y otro destino queda entre las dos, el individuo se
gira hacia ella, la ve, prefiere el otro, se gira hacia el otro, deja de verla y vuelve a empezar.

El caso es el que el encargo 37 siguió valor a valor (semilla 31, vida 1, ensayo 20, latidos 1480 a 1482): las mismas
casillas, las mismas cajas y las edades que dan sus activaciones."""

import os
import sys
from types import SimpleNamespace
from typing import Any, Dict, List, Tuple

import pytest

from ida.cuerpos.cuadricula import Cuadricula
from ida.nucleo.memoria.episodios import VALIOSO, Episodio, Episodios
from ida.nucleo.mundo import Necesidad
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import EstadoSaber, Relacion, Verbo
from ida.s1.reaccionar.estrategias.alimentarse import COMER, Alimentarse
from ida.s1.sentir.valoracion import Valoracion

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "herramientas"))

Pos = Tuple[int, int]
N, ALCANCE, AHORA = Relacion.NUTRITIVO, 16.0, 1480
GIRO = {"izquierda": "left", "derecha": "right", "avanzar": "forward", "comer": "forward"}
NORTE, SUR = (0, -1), (0, 1)
AQUI, CERCA, OTRO = (-1, -2), (-1, -3), (-1, -1)      # la caja cercana, al norte; el otro lugar, al sur
# posición de cada caja recordada -> latidos desde que se recogió (dan 0,635 a la cercana y 0,721 a la de (-3, -1))
EDADES: Dict[Pos, int] = {(-3, -1): 40, (4, 0): 42, (-2, -2): 83, (-4, 0): 123, CERCA: 137, (0, -4): 150}
NUEVA = (2, -2)                                       # una caja sin recuerdo: vale 0,6 y solo cuenta si se ve
A_LA_VISTA: Dict[Pos, List[Pos]] = {NORTE: [(-2, -2), CERCA, NUEVA, (0, -4)], SUR: [(-2, -2), NUEVA, (-3, -1), (-4, 0)]}


def _caja(p: Pos) -> str:
    return f"caja_{p[0]}_{p[1]}"


def _celda(p: Pos) -> str:
    return f"celda_{p[0]}_{p[1]}"


def _ctx(mira: Pos, latido: int = AHORA, edades: Dict[Pos, int] = EDADES, vistas: Dict[Pos, List[Pos]] = A_LA_VISTA) -> Any:
    """El individuo en ``AQUI`` mirando a ``mira``, con las piezas que le entrega el laboratorio y lo que valora
    ``Valoracion``. La casilla de una caja contigua es un lugar solo si la caja no se ve (es «por ver»)."""
    onda = Onda(2, 50, 100.0)
    onda.percibir("Propiocepcion", Pieza(id="yo", tipo="Propiocepcion", carga={
        "ubicacion": _celda(AQUI), "cuerpo": {"orientacion": mira}}))
    for p in vistas[mira]:
        prox = 1.0 if abs(p[0] - AQUI[0]) + abs(p[1] - AQUI[1]) <= 1 and p == (AQUI[0] + mira[0], AQUI[1] + mira[1]) else 0.5
        onda.percibir("Exterocepcion", Pieza(id=_caja(p), tipo="Exterocepcion", carga={
            "clase": "caja", "rasgos": {"proximidad": prox}, "datos": {"pos": p}}))
    for p in (CERCA, OTRO, (0, -2)):
        if p not in vistas[mira]:
            onda.percibir("Exterocepcion", Pieza(id=_celda(p), tipo="Exterocepcion", carga={
                "clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0}, "datos": {"pos": p}}))
    episodios = Episodios()
    for p, edad in sorted(edades.items(), key=lambda x: -x[1]):
        episodios.registrar(Episodio(_caja(p), "caja", Verbo.COMER, N, p, AHORA - edad, VALIOSO))
        episodios.vistas[_caja(p)] = p
    prop = SimpleNamespace(estado=lambda t: EstadoSaber.DEMOSTRADA, confianza_en=lambda t: 0.9)
    memoria = SimpleNamespace(
        tiene_seccion=lambda n: n == "episodios", seccion=lambda n: episodios, activa=True, saber={}, registros={},
        proposicion=lambda c, r: prop if c == "caja" and r == N else None, valor_accion=lambda *a, **k: 0.0,
        peligrosa=lambda c, t=None: False, demostrada=lambda c, r, t: False)
    cuerpo = Cuadricula(max_sinergia=3, locomocion="giro", primitivas=GIRO)
    ctx = SimpleNamespace(
        onda=onda, memoria=memoria, espacio=cuerpo, cuerpo=cuerpo, latido=latido, con_experiencia=False, extra={},
        perfil=SimpleNamespace(escala=SimpleNamespace(alcance_gradiente=ALCANCE), rasgos_declarados=(),
                               necesidades=[Necesidad("hambre", ("alimentacion",), 95, "nutritivo")]),
        verbos=[Verbo.MOVER, Verbo.COMER], soma=SimpleNamespace(hambre=lambda: 0.8, alimentacion=20.0))
    valoracion = Valoracion()
    valoracion.modificar = lambda c, p, carga=None, **k: p.carga.update(carga or {})   # type: ignore[method-assign]
    valoracion.reactiva(ctx)
    for p in vistas[mira]:
        e = onda.ev("Exterocepcion")[_caja(p)]
        onda.percibir("Objeto", Pieza(id=e.id, tipo="Objeto", carga={"clase": "caja", "rasgos": dict(e.carga["rasgos"])}))
    return ctx


def _decide(ctx: Any) -> Tuple[Any, str]:
    a = Alimentarse()
    e = Pieza(id="e", tipo="Estrategia", carga={"impulso": "hambre"})
    e.carga["paso"] = a.paso(ctx, e)
    propuesta = a.actuar(ctx, e)
    assert propuesta is not None
    return propuesta.verbo, propuesta.objetivo


def _valor_de_frente(ctx: Any) -> float:
    """Lo que vale la caja cercana como cosa (``Alimentarse._vale_mas_lejos``)."""
    return Valoracion.orden_cosa(ctx, ctx.onda.ev("Exterocepcion")[_caja(CERCA)]) * (1.0 - 1.0 / ALCANCE)


def _valor_de_lugar(ctx: Any, p: Pos) -> float:
    return Valoracion.orden_lugar(ctx, ctx.onda.ev("Exterocepcion")[_celda(p)])


def test_el_caso_es_el_del_encargo_37() -> None:
    norte, sur = _ctx(NORTE), _ctx(SUR)
    assert _valor_de_frente(norte) == pytest.approx(0.595, abs=0.001)
    assert _valor_de_lugar(norte, OTRO) == pytest.approx(0.631, abs=0.001) == _valor_de_lugar(sur, OTRO)


# otra caja, detrás de la cercana, que de espaldas se alcanza «a través» de ella; y las edades para que ordenen así
DETRAS = (-1, -5)
EDADES_DETRAS: Dict[Pos, int] = {DETRAS: 25, (-3, -1): 30, CERCA: 150}
VISTAS_DETRAS: Dict[Pos, List[Pos]] = {NORTE: [CERCA], SUR: [(-3, -1)]}


@pytest.mark.parametrize("edades, vistas", [(EDADES, A_LA_VISTA), (EDADES_DETRAS, VISTAS_DETRAS)],
                         ids=["la propia pieza", "otra pieza detrás de ella"])
def test_no_gira_entre_dos_lugares(edades: Dict[Pos, int], vistas: Dict[Pos, List[Pos]]) -> None:
    """Parado en la misma casilla, girarse no cambia adónde quiere ir."""
    mira, objetivos = SUR, []
    for i in range(6):
        verbo, objetivo = _decide(_ctx(mira, AHORA + i, edades, vistas))
        objetivos.append(objetivo)
        if verbo == Verbo.COMER or objetivo == _celda(OTRO) and mira == SUR:
            break                                      # come, o ya mira al otro lugar y avanza: sale de la casilla
        mira = NORTE if objetivo == _celda(CERCA) else SUR
    assert len(objetivos) <= 2, f"gira sin avanzar: {objetivos}"


def test_una_pieza_vale_lo_mismo_como_lugar_que_como_cosa() -> None:
    assert _valor_de_lugar(_ctx(SUR), CERCA) == pytest.approx(_valor_de_frente(_ctx(NORTE)))


def test_lo_recordado_de_espaldas_se_sigue_comiendo_si_es_lo_mejor() -> None:
    """Sin otro destino mejor, se gira hacia la caja recordada y, de frente, la come."""
    edades = {**EDADES, CERCA: 30, (-3, -1): 150}
    assert _decide(_ctx(SUR, edades=edades)) == (Verbo.MOVER, _celda(CERCA))
    assert _decide(_ctx(NORTE, edades=edades)) == (Verbo.COMER, _caja(CERCA))
    a = Alimentarse()
    assert a.paso(_ctx(NORTE, edades=edades), Pieza(id="e", tipo="Estrategia", carga={"impulso": "hambre"})) == COMER


# --------------------------------------------------------------------------------------------- una vida con piezas reales
def test_en_el_laboratorio_no_gira() -> None:
    """Integración con las piezas que entrega el mundo: la vida 1 de la semilla 31 del hito del paso 2, que en ``main``
    (``6b837031``) agota la ventana del ensayo 9 girando. Con recuerdos que compiten, ``Alimentarse`` no alterna entre dos
    lugares sin avanzar, ninguna respuesta agota la ventana y una pieza recordada y contigua vale como lugar lo que de
    frente. Las rachas cortas por otras causas (DISENO, §3, «Límite conocido») no son de este test."""
    pytest.importorskip("scipy")
    pytest.importorskip("minigrid")
    import laboratorio as lab
    import laboratorio_rd as lrd
    from ida.nucleo.azar import Azar
    espec = lrd.leer_espec("minigrid")
    m = lrd.crear_mundo(espec, "minigrid")
    objetivos: List[Any] = []
    racha = [0, 0]                       # la actual y la mayor: latidos que alternan sin avanzar
    de_espaldas = [0]

    def al_latir(o: Any, onda: Any) -> None:
        accion = onda.ef("Accion").get("Accion")
        c = accion.carga if accion is not None else {}
        fuentes = dict(Valoracion._fuentes(o._ctx) or [])
        gira = (c.get("verbo") == Verbo.MOVER and "forward" not in (c.get("primitivas") or ())
                and bool(fuentes) and lrd.ganadora(onda)[0] == "alimentarse")
        objetivos.append(c.get("objetivo") if gira else None)
        alterna = len(objetivos) > 2 and None not in objetivos[-3:] and objetivos[-1] == objetivos[-3] != objetivos[-2]
        racha[0] = racha[0] + 1 if alterna else 0
        racha[1] = max(racha)
        lugares = [p for p in onda.ev("Exterocepcion").values() if p.rasgo("lugar") >= 0.5 and p.carga["datos"]["pos"] in fuentes]
        for p in lugares:
            de_espaldas[0] += 1
            propio = fuentes[p.carga["datos"]["pos"]] * (1.0 - 1.0 / o._ctx.perfil.escala.alcance_gradiente)
            assert Valoracion.orden_lugar(o._ctx, p) == pytest.approx(propio)

    try:
        fila, _, _ = lab.vida_ida(m, Azar(31).derivar(1), espec, plazo=40, al_latir=al_latir, linaje="MiniGrid")
        censuradas = [e["ensayo"] for e in lrd.protocolo_de(m, "minigrid").ensayos if e.get("censurada")]
    finally:
        m.cerrar()
    assert fila["latidos_cortados"] == 0
    assert de_espaldas[0] > 0
    assert censuradas == []
    assert racha[1] < 2                  # A, B, A, B son dos latidos que alternan
