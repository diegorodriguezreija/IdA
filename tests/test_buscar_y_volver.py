"""D24 (encargo 88): volver a lo visto, buscar siempre, no acostarse con otra necesidad y las tres formas de buscar.

Los mapas usan clases inventadas: nada de lo probado depende del nombre de una clase de un mundo."""

import dataclasses
import json
from typing import Any, Dict, Iterable, List, Optional, Tuple

import pytest

from ida.core.latido import Organismo
from ida.core.memoria.localizacion import Localizacion
from ida.core.memoria.pistas import SECCION, Pistas
from ida.cuerpos.cuadricula import Cuadricula
from ida.cuerpos.cuadricula.mapa import MAX_RODEO, ir_a_lo_visto
from ida.mundos.pradera import MundoPradera
from ida.nucleo import estrategia as est
from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.estrategia import Catalogo
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Necesidad, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.s1.interpretar.apetencia import Aliestesia
from ida.s2 import estrategias_s2
from ida.s2.comun import CANSANCIO, EXPLORACION
from ida.s2.reaccionar.estrategias import BuscarFrontera, BuscarPista, BuscarRecto, Explorar, RecordarComida, Refugiarse
from ida.sistemas import crear_sistemas
from ida.sistemas.estrategia import Estrategia

Pos = Tuple[int, int]
INTERRUPTORES = ("volver_a_lo_visto", "buscar_siempre", "no_acostarse_con_necesidad", "formas_de_buscar")
NECESIDADES = (Necesidad("hambre", ("comida",), 100.0, "nutritivo"), Necesidad("sed", ("agua",), 100.0, "nutritivo"),
               Necesidad("cansancio", ("energia",), 100.0))
MANUAL = {"hechos": [
    {"tipo": "proposicion", "sujeto": "bebible", "relacion": "NUTRITIVO", "veredicto": "afirma", "necesidad": "sed"},
    {"tipo": "proposicion", "sujeto": "comestible", "relacion": "NUTRITIVO", "veredicto": "afirma", "necesidad": "hambre"}]}


class _Tipo(Componente):
    def __init__(self, tipo: str) -> None:
        super().__init__(tipo)
        self.tipo = tipo


def _memoria(casillas: Optional[Dict[Pos, str]] = None, transitables: Iterable[str] = ("suelo",)) -> Memoria:
    mem = Memoria()
    mem.aplicar_manual(MANUAL)
    mem.registrar_seccion("cuadricula", "cuadricula", Cuadricula().seccion_memoria(Perfil())[1])   # type: ignore[index]
    mem.registrar_seccion("satisface", "Apetencia", Aliestesia())
    mapa: Any = mem.seccion("cuadricula")
    mapa.casillas.update(casillas or {})
    mapa.paso_libre.update(dict.fromkeys(transitables, 1))
    return mem


def _ctx(mem: Memoria, aqui: Pos = (0, 0), abiertos: Iterable[Pos] = ((1, 0), (-1, 0), (0, 1), (0, -1)), sed: float = 0.8,
         hambre: float = 0.0, cansancio: float = 0.0, peligro: float = 0.0, cosas: Iterable[str] = (), latido: int = 5,
         semilla: int = 1, **interruptores: bool) -> Contexto:
    perfil = dataclasses.replace(Perfil(necesidades=NECESIDADES), **interruptores)   # type: ignore[arg-type]
    onda = Onda(latido, 100, 1e9)
    ctx = Contexto(onda, Soma(energia=0.0 if cansancio else 100.0), mem, Arquetipo(), Azar(semilla), perfil,
                   {Verbo.MOVER, Verbo.ESPERAR, Verbo.COMER, Verbo.DORMIR}, cuerpo=Cuadricula())
    onda.percibir("Propiocepcion", Pieza("yo", "Propiocepcion", carga={"ubicacion": f"celda_{aqui[0]}_{aqui[1]}"}))
    for dx, dy in abiertos:
        p = (aqui[0] + dx, aqui[1] + dy)
        onda.percibir("Exterocepcion", Pieza(f"celda_{p[0]}_{p[1]}", "Exterocepcion", carga={
            "clase": "suelo", "rasgos": {"lugar": 1.0, "novedad": 0.5}, "datos": {"pos": p}}))
    for i, clase in enumerate(cosas):
        onda.percibir("Objeto", Pieza(f"o{i}", "Objeto", 0.5, carga={"clase": clase, "rasgos": {"proximidad": 0.5}}))
    for nombre, deficit in (("comida", hambre), ("agua", sed), ("energia", cansancio)):
        onda.percibir("Interocepcion", Pieza(nombre, "Interocepcion", carga={"valor": 100.0 * (1.0 - deficit)}))
    imp = _Tipo("Impulso")
    imp.sistema = "S1"
    for nombre, u in (("sed", sed), ("hambre", hambre)):
        imp.registrar(ctx, imp.pieza(ctx, nombre, u, carga={"intensidad": u, "objetivo": 0.0, "rasgo": "nutritivo"}))
    if peligro > 0.0:
        onda.percibir("Supervivencia", Pieza("alarma", "Supervivencia", peligro, carga={"peligro": peligro}))
    return ctx


def _suelo(ancho: int, alto: int = 0) -> Dict[Pos, str]:
    return {(x, y): "suelo" for x in range(-ancho, ancho + 1) for y in range(-alto, alto + 1)}


# --- los interruptores ------------------------------------------------------------------------------------------------
def test_apagados_por_defecto_y_en_todos_los_mundos_medidos() -> None:
    for perfil in (Perfil(), MundoPradera.perfil):
        assert not any(getattr(perfil, i) for i in INTERRUPTORES)
    assert [type(d) for d in estrategias_s2(Perfil())] == [Explorar, Refugiarse, RecordarComida]
    assert Localizacion().seccion_memoria(Perfil()) is None


def test_las_formas_se_montan_con_su_interruptor_y_explorar_deja_las_necesidades() -> None:
    defs = {d.nombre: d for d in estrategias_s2(Perfil(formas_de_buscar=True))}
    assert set(defs) == {"explorar", "refugiarse", "recordar_comida", "buscar_frontera", "buscar_recto", "buscar_pista"}
    assert not defs["explorar"].sirve("sed", "nutritivo") and defs["explorar"].sirve(EXPLORACION, None)
    assert all(defs[f"buscar_{m}"].sirve("sed", "nutritivo") and not defs[f"buscar_{m}"].sirve("cansancio", None)
               for m in ("frontera", "recto", "pista"))
    assert Explorar().sirve("sed", "nutritivo")             # otra instancia no cambia


def test_pedir_las_formas_sin_montarlas_es_un_error() -> None:
    mundo = MundoPradera()
    mundo.perfil = dataclasses.replace(mundo.perfil, formas_de_buscar=True)
    with pytest.raises(ValueError, match="crear_sistemas"):
        Organismo(mundo, crear_sistemas(), Arquetipo(), Memoria(), Azar(1))


# --- 1. volver a lo visto ----------------------------------------------------------------------------------------------
def test_vuelve_a_lo_mas_cercano_que_sacia_esa_necesidad() -> None:
    casillas = {**_suelo(60), (-3, 0): "comestible", (50, 0): "bebible"}
    del casillas[(-60, 0)]
    mem = _memoria(casillas)
    con_sed = _ctx(mem, sed=0.8, hambre=0.5, volver_a_lo_visto=True)
    assert RecordarComida._plan(con_sed, "sed")[0].id == "celda_1_0"        # type: ignore[index]   # a 50 pasos: más que MAX_RUTA_MAPA
    assert RecordarComida._plan(con_sed, "hambre")[0].id == "celda_-1_0"    # type: ignore[index]
    propuesta = RecordarComida().actuar(con_sed, est.nueva("S2", RecordarComida(), "sed", 0.8, 0.0, 5))
    assert propuesta is not None and propuesta.verbo == Verbo.MOVER and propuesta.objetivo == "celda_1_0"
    assert RecordarComida._plan(_ctx(mem, sed=0.8), "sed") is None          # apagado: no la tenía en «donde»


@pytest.mark.parametrize("cambio", [{"sed": 0.34}, {"peligro": 0.4}, {"cosas": ("bebible",)}])
def test_no_vuelve_sin_necesidad_con_peligro_o_con_ello_a_la_vista(cambio: Dict[str, Any]) -> None:
    mem = _memoria({**_suelo(5), (5, 0): "bebible"})
    assert RecordarComida._plan(_ctx(mem, volver_a_lo_visto=True), "sed") is not None
    assert RecordarComida._plan(_ctx(mem, volver_a_lo_visto=True, **cambio), "sed") is None


def test_la_ruta_rodea_y_el_tope_es_200() -> None:
    muro = {**_suelo(3, 3), **{(1, y): "muro" for y in range(-3, 3)}, (3, 0): "bebible"}
    ruta = ir_a_lo_visto(_ctx(_memoria(muro)), {"bebible"})
    assert ruta is not None and ruta[0] == (0, 1) and ruta[1] == 9          # sube a (1, 3), cruza y baja
    for lejos, hay in ((200, True), (201, False)):
        fila = {**{(x, 0): "suelo" for x in range(lejos)}, (lejos, 0): "bebible"}
        assert (ir_a_lo_visto(_ctx(_memoria(fila)), {"bebible"}) is not None) is hay


def test_sin_ruta_conocida_va_al_lugar_que_mas_acerca_y_solo_si_acerca() -> None:
    mem = _memoria({(0, 0): "suelo", (6, 0): "bebible"})                    # nada visto en medio
    assert RecordarComida._plan(_ctx(mem, volver_a_lo_visto=True), "sed")[0].id == "celda_1_0"   # type: ignore[index]
    assert RecordarComida._plan(_ctx(mem, abiertos=((-1, 0),), volver_a_lo_visto=True), "sed") is None


# --- 2. buscar siempre -------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("definicion", [Explorar, BuscarFrontera])
def test_buscar_siempre_quita_el_sorteo(definicion: Any) -> None:
    def veces(**i: bool) -> int:
        d = definicion()
        return sum(bool(d.actuar(_ctx(_memoria(), sed=0.4, semilla=s, **i), est.nueva("S2", d, "sed", 0.4, 0.0, 5)))
                   for s in range(200))
    assert veces(buscar_siempre=True) == 200
    assert 50 <= veces() <= 110


# --- 3. no acostarse con otra necesidad --------------------------------------------------------------------------------
@pytest.mark.parametrize("sed,se_acuesta", [(0.9, False), (0.7, True), (0.5, True)])
def test_no_se_acuesta_con_una_necesidad_de_mas_deficit(sed: float, se_acuesta: bool) -> None:
    ctx = _ctx(_memoria(), sed=sed, cansancio=0.7, no_acostarse_con_necesidad=True)
    assert Refugiarse().elegible(ctx, CANSANCIO, 0.7) is se_acuesta
    assert Refugiarse().elegible(_ctx(_memoria(), sed=sed, cansancio=0.7), CANSANCIO, 0.7)   # apagado: siempre


def test_una_necesidad_sin_rasgo_no_impide_acostarse() -> None:
    ctx = _ctx(_memoria(), sed=0.0, cansancio=0.7, no_acostarse_con_necesidad=True)
    ctx.perfil = dataclasses.replace(ctx.perfil, necesidades=(*NECESIDADES[1:], Necesidad("herida", ("comida",), 100.0)))
    ctx.onda.ev("Interocepcion")["comida"].carga["valor"] = 5.0
    assert Refugiarse().elegible(ctx, CANSANCIO, 0.7)


# --- 4. formas de buscar: recto ----------------------------------------------------------------------------------------
def _andar(libre: Any, pasos: int, estado: Optional[Dict[str, Any]] = None, aqui: Pos = (0, 0),
           semilla: int = 1) -> List[Tuple[Pos, Pos]]:
    """(rumbo, posición) de cada paso de ``seguir_rumbo`` en un terreno donde ``libre(p)`` dice si se puede pisar."""
    salida, mem = [], _memoria()
    for n in range(pasos):
        abiertos = [d for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if libre((aqui[0] + d[0], aqui[1] + d[1]))]
        ctx = _ctx(mem, aqui, abiertos, latido=n, semilla=semilla)
        estado = ctx.espacio.seguir_rumbo(ctx, estado, BuscarRecto._permitidos(ctx))
        assert estado is not None
        x, y = str(estado["lugar"]).split("_")[1:]
        aqui = (int(x), int(y))
        salida.append((estado["rumbo"], aqui))
    return salida


def _empieza(rumbo: Pos) -> Dict[str, Any]:
    return {"rumbo": rumbo, "lado": None, "rodeo": 0, "rodeando": False, "en": None, "usados": [rumbo]}


def test_recto_mantiene_el_rumbo() -> None:
    camino = _andar(lambda p: True, 30)
    assert len({r for r, _ in camino}) == 1
    assert abs(camino[-1][1][0]) + abs(camino[-1][1][1]) == 30


def test_recto_rodea_un_obstaculo_y_sigue_con_su_rumbo() -> None:
    camino = _andar(lambda p: not (p[0] == 3 and -1 <= p[1] <= 1), 12, _empieza((1, 0)))
    assert {r for r, _ in camino} == {(1, 0)}
    assert camino[-1][1][0] > 3


@pytest.mark.parametrize("semilla", range(8))
def test_recto_se_queda_con_el_rumbo_nuevo_tras_un_bloqueo(semilla: int) -> None:
    """El error del prototipo: al cambiar de rumbo por un bloqueo, el nuevo se perdía y se elegía otro en cada paso."""
    camino = _andar(lambda p: p[0] < 3, 25, _empieza((1, 0)), semilla=semilla)          # un muro sin fin al este
    cambio = next(i for i, (r, _) in enumerate(camino) if r != (1, 0))
    assert cambio <= 2 + MAX_RODEO
    nuevos = [r for r, _ in camino[cambio:]]
    assert len(set(nuevos)) == 1 and nuevos[0] != (1, 0) and len(nuevos) > 10


def test_recto_guarda_el_rumbo_en_su_fase_y_no_repite_los_ultimos_al_volver_a_empezar() -> None:
    d, mem = BuscarRecto(), _memoria()
    vistos = []
    for _ in range(3):
        ctx = _ctx(mem)
        p = est.nueva("S2", d, "sed", 0.8, 0.0, 5)
        p.carga["paso"] = d.paso(ctx, p)
        rumbo = p.carga["paso"]["rumbo"]
        p.carga["paso"] = d.paso(ctx, p)
        assert p.carga["paso"]["rumbo"] == rumbo
        vistos.append(rumbo)
    assert len(set(vistos)) == 3


def test_recto_necesita_posiciones() -> None:
    ctx = _ctx(_memoria())
    assert BuscarRecto().elegible(ctx, "sed", 0.8)
    ctx.cuerpo = None
    assert not BuscarRecto().elegible(ctx, "sed", 0.8) and BuscarFrontera().elegible(ctx, "sed", 0.8)


# --- 4. formas de buscar: pista ----------------------------------------------------------------------------------------
def _pistas_de(casillas: Dict[Pos, str]) -> Tuple[Memoria, Pistas]:
    mem = _memoria(casillas, ("suelo", "ribera"))
    pistas = Pistas()
    mem.registrar_seccion(SECCION, "Localizacion", pistas)
    for x in range(-9, 10, 3):
        Localizacion().aprender(_ctx(mem, (x, 0), latido=5))
    return mem, pistas


def _con_ribera() -> Dict[Pos, str]:
    """Agua en la columna 8, ribera en las dos de al lado y suelo en lo demás."""
    return {(x, y): "bebible" if x == 8 else "ribera" if x in (6, 7) else "suelo" for x in range(-12, 9) for y in range(-6, 7)}


def test_aprende_que_terreno_esta_cerca_de_lo_que_sacia_y_va_hacia_el() -> None:
    mem, pistas = _pistas_de(_con_ribera())
    assert pistas.buenas("sed") == {"ribera"} and pistas.buenas("hambre") == set()
    otro = _memoria({**_suelo(6), (-6, 0): "ribera"}, ("suelo", "ribera"))              # otra vida, otro mapa
    nuevas = Pistas()
    assert nuevas.heredar(json.loads(json.dumps(mem.legado(5)))) > 0
    otro.registrar_seccion(SECCION, "Localizacion", nuevas)
    d, ctx = BuscarPista(), _ctx(otro)
    assert d.elegible(ctx, "sed", 0.8) and not d.elegible(ctx, "hambre", 0.8)
    assert d._lugar(ctx, "sed", None).id == "celda_-1_0"                                 # type: ignore[union-attr]


def test_la_pista_agotada_que_no_linda_con_lo_no_visto_no_atrae() -> None:
    mem = _memoria({**_suelo(9, 3), (4, 0): "ribera"}, ("suelo", "ribera"))
    pistas = Pistas()
    pistas.heredar({SECCION: {"sed": {"ribera": [20, 20], "suelo": [5, 200]}}})
    mem.registrar_seccion(SECCION, "Localizacion", pistas)
    assert not BuscarPista().elegible(_ctx(mem), "sed", 0.8)


def test_el_legado_de_las_pistas_no_lleva_posiciones_y_no_se_cuenta_dos_veces() -> None:
    mem, pistas = _pistas_de(_con_ribera())
    legado = mem.legado(5)[SECCION]
    assert set(legado) == {"sed", "hambre"} and all(set(t) <= {"suelo", "ribera", "bebible"} for t in legado.values())
    assert all(isinstance(k, int) for t in legado.values() for x in t.values() for k in x)
    antes = json.dumps(legado)
    Localizacion().aprender(_ctx(mem, (0, 0), latido=10))
    assert json.dumps(mem.legado(10)[SECCION]) == antes
    assert mem.dueño(SECCION) == "Localizacion"


def test_dormido_no_cuenta_pistas() -> None:
    mem = _memoria(_con_ribera(), ("suelo", "ribera"))
    mem.registrar_seccion(SECCION, "Localizacion", Pistas())
    ctx = _ctx(mem, (6, 0))
    ctx.soma.dormido = True
    Localizacion().aprender(ctx)
    assert SECCION not in mem.legado(5)


# --- 4. formas de buscar: el mérito ------------------------------------------------------------------------------------
@pytest.mark.parametrize("estado,cosas,merito", [
    (est.SIN_OBJETO, ("bebible",), 1.0),          # termina viendo lo que sacia
    (est.AGOTADA, (), 0.0),                       # se agota
    (est.SIN_OBJETO, (), None),                   # la interrumpe un peligro o un recuerdo
    (est.SIN_OBJETO, ("comestible",), None),      # ve lo que sacia otra necesidad
    (est.SIN_OBJETO, ("raro",), None),            # la para algo sin probar (decisión del autor, 29/12/2026)
    (est.SUSTITUIDA, (), None),
])
def test_lo_que_ensena_una_busqueda(estado: str, cosas: Tuple[str, ...], merito: Optional[float]) -> None:
    d = BuscarFrontera()
    comp = Estrategia(Catalogo([d]))
    comp.sistema = "S2"
    ctx = _ctx(_memoria(), cosas=cosas)
    p = ctx.onda.activar(est.nueva("S2", d, "sed", 0.8, 0.0, 1), comp)
    p.carga["merito"] = 0.4                       # el feedback acumulado no cuenta en una búsqueda
    assert d.merito(ctx, p, estado) == merito
    comp._cerrar(ctx, p, estado)
    esperado = {} if merito is None else {("sed", "buscar_frontera"): pytest.approx(0.5 + 0.5 * 0.8 * (merito - 0.5))}
    assert comp.valor == esperado


def test_se_agotan_con_el_mecanismo_de_siempre_y_ceden_a_otra() -> None:
    assert all(d.agotable_para("sed") for d in (BuscarFrontera(), BuscarRecto(), BuscarPista()))
    comp = Estrategia(Catalogo([BuscarFrontera(), BuscarRecto()]))
    comp.sistema = "S2"
    mem, activas, nombres = _memoria(), {}, []
    for n in range(1, 80):
        ctx = _ctx(mem, latido=n, formas_de_buscar=True)
        ctx.onda.estrategias = activas
        comp.reactiva(ctx)
        activas = ctx.onda.estrategias
        nombres.append(next(p.carga["nombre"] for p in activas.values() if p.carga["impulso"] == "sed"))
    assert set(nombres) == {"buscar_frontera", "buscar_recto"}
    assert comp.valor[("sed", nombres[0])] < 0.5


# --- entero --------------------------------------------------------------------------------------------------------------
def test_una_vida_con_todo_encendido_hereda_solo_clases_y_es_reproducible() -> None:
    def vivir() -> Tuple[int, Dict[str, Any], int]:
        mundo = MundoPradera(longitud=400)
        mundo.perfil = dataclasses.replace(mundo.perfil, **dict.fromkeys(INTERRUPTORES, True))
        mundo.reiniciar(31)
        mem = Memoria()
        mem.aplicar_manual(mundo.manual())
        org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), mem, Azar(31))
        org.ops_por_ms = 40.0
        org.vivir(1000)
        return mundo.t, mem.legado(org.ciclo), org.contadores["guillotinas"]
    pasos, legado, cortados = vivir()
    assert (pasos, legado, cortados) == vivir()
    assert cortados == 0 and pasos > 0 and SECCION in legado
