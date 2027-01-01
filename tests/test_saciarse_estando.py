"""D28 (encargo 101): hay clases que sacian por estar encima. La memoria lo sabe por el manual o lo aprende quieta, y
``Alimentarse`` va a ponerse encima y espera; y el prado solar entrega sus casillas vecinas con su clase real.

Las clases del núcleo son inventadas: nada de lo probado depende del nombre de una clase de un mundo."""

import dataclasses
from typing import Any, Dict, Iterable, Optional, Tuple

import pytest

from ida.core.latido import Organismo
from ida.cuerpos.cuadricula import Cuadricula
from ida.mundos.pradera import MundoPradera
from ida.mundos.prado_solar import MundoPradoSolar
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Necesidad, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Relacion, Verbo
from ida.s1.reaccionar.estrategias.alimentarse import ESTAR, PONERSE, Alimentarse
from ida.sistemas import crear_sistemas

Pos = Tuple[int, int]
NECESIDADES = (Necesidad("calor", ("temperatura",), 100.0, "nutritivo"), Necesidad("cansancio", ("descanso",), 60.0))


def _hecho(clase: str, **mas: Any) -> Dict[str, Any]:
    return {"tipo": "proposicion", "sujeto": clase, "relacion": "NUTRITIVO", "veredicto": "afirma", "necesidad": "calor", **mas}


MANUAL = {"hechos": [_hecho("losa", modo="estando"), _hecho("baya")]}


def _ctx(casillas: Optional[Dict[Pos, str]] = None, encendido: bool = True, deficit: float = 0.5, cansancio: float = 0.0,
         peligro: float = 0.0, cosas: Iterable[Tuple[str, Pos]] = (), manual: Any = MANUAL, memoria: Optional[Memoria] = None,
         verbos: Iterable[Verbo] = (Verbo.MOVER, Verbo.COMER, Verbo.ESPERAR)) -> Contexto:
    """El cuerpo en (0, 0) de una rejilla de «tierra» salvo lo que diga ``casillas``; «muro» no se pisa."""
    suelo = {(x, y): "tierra" for x in range(-4, 5) for y in range(-4, 5)} | dict(casillas or {})
    mem = Memoria() if memoria is None else memoria
    mem.aplicar_manual(manual)
    mem.registrar_seccion("cuadricula", "cuadricula", Cuadricula().seccion_memoria(Perfil())[1])   # type: ignore[index]
    mapa: Any = mem.seccion("cuadricula")
    mapa.casillas.update(suelo)
    mapa.paso_libre.update({"tierra": 1, "losa": 1})
    mapa.paso_bloqueado["muro"] = 1
    onda = Onda(50, 100, 1e9)
    ctx = Contexto(onda, Soma(alimentacion=100.0 * (1.0 - deficit)), mem, Arquetipo(), Azar(1),
                   Perfil(necesidades=NECESIDADES, saciarse_estando=encendido), set(verbos), cuerpo=Cuadricula())
    onda.percibir("Propiocepcion", Pieza("yo", "Propiocepcion", carga={"ubicacion": "celda_0_0"}))
    for nombre, u in (("calor", deficit), ("cansancio", cansancio)):
        onda.registrar("Impulso", Pieza(nombre, "Impulso", arousal=u, carga={
            "intensidad": u, "objetivo": 0.0, "rasgo": "nutritivo" if nombre == "calor" else None}))
    onda.percibir("Supervivencia", Pieza("alarma", "Supervivencia", arousal=peligro, carga={"peligro": peligro, "amenaza": None}))
    vistas = [(c, p) for p, c in suelo.items() if c not in ("tierra", "muro") and p != (0, 0)] + list(cosas)
    for clase, p in vistas:
        d = abs(p[0]) + abs(p[1])
        carga = {"clase": clase, "rasgos": {"nutritivo": 0.6, "proximidad": 1.0 if d == 1 else 1.0 - d / 9.0}, "datos": {"pos": p}}
        for tipo in ("Exterocepcion", "Objeto"):
            onda.percibir(tipo, Pieza(f"{clase}_{p[0]}_{p[1]}", tipo, carga=dict(carga)))
    for p in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if suelo[p] != "muro":
            onda.percibir("Exterocepcion", Pieza(f"celda_{p[0]}_{p[1]}", "Exterocepcion", carga={
                "clase": suelo[p], "rasgos": {"lugar": 1.0, "proximidad": 1.0}, "datos": {"pos": p}}))
    return ctx


def _propone(ctx: Contexto) -> Tuple[Optional[str], Any]:
    """(fase, propuesta) de ``Alimentarse`` para «calor», o (None, None) si no es elegible."""
    e, u = Alimentarse(), float(ctx.onda.ef("Impulso")["calor"].carga["intensidad"])
    if not e.elegible(ctx, "calor", u):
        return None, None
    p = Pieza("S1:alimentarse:calor", "Estrategia", carga={"impulso": "calor"})
    p.carga["paso"] = e.paso(ctx, p)
    return p.carga["paso"], e.actuar(ctx, p)


# --- lo que sabe la memoria --------------------------------------------------------------------------------------------
def test_el_manual_dice_que_clase_sacia_estando() -> None:
    mem = Memoria()
    mem.aplicar_manual(MANUAL)
    assert mem.sacian_estando("calor") == {"losa"} and mem.sacian_estando("otra") == set()


def test_negada_por_el_manual_no_sacia_estando() -> None:
    mem = Memoria()
    mem.aplicar_manual({"hechos": [_hecho("losa", modo="estando", veredicto="niega")]})
    assert mem.sacian_estando("calor") == set()


def _quieta(mem: Memoria, clase: Optional[str], subieron: Tuple[str, ...], t: int, activas: Tuple[str, ...] = ("calor",)) -> None:
    mem.aprender(Verbo.ESPERAR, "", {}, None, None, True, t, subieron=subieron, activas=activas, quieta_en=clase)


def test_lo_aprende_quieta_tras_tres_alivios() -> None:
    mem = Memoria()
    for t in range(1, 4):
        assert mem.sacian_estando("calor") == set()
        _quieta(mem, "losa", ("calor",), t)
    assert mem.sacian_estando("calor") == {"losa"}
    p = mem.proposicion("losa", Relacion.NUTRITIVO)
    assert p is not None and p.confianza_en(3) >= 0.5


@pytest.mark.parametrize("clase, subieron, activas", [
    (None, ("calor",), ("calor",)),          # no estaba quieta, o el interruptor está apagado
    ("losa", (), ("calor",)),                # no alivió
    ("losa", ("calor",), ()),                # no había déficit
    ("losa", ("salud",), ("calor",)),        # subió otra cosa
])
def test_sin_alivio_no_aprende_nada(clase: Optional[str], subieron: Tuple[str, ...], activas: Tuple[str, ...]) -> None:
    mem = Memoria()
    for t in range(1, 6):
        _quieta(mem, clase, subieron, t, activas)
    assert mem.estando == {} and mem.proposicion("losa", Relacion.NUTRITIVO) is None


def test_que_ya_no_alivie_no_resta_confianza() -> None:
    mem = Memoria()
    for t in range(1, 6):
        _quieta(mem, "losa", ("calor",), t)
    p = mem.proposicion("losa", Relacion.NUTRITIVO)
    assert p is not None
    antes = (p.confianza, p.refutaciones, p.inhibicion)
    for t in range(6, 30):
        _quieta(mem, "losa", (), t)
        mem.aprender(Verbo.MOVER, "losa", {"temperatura": -1.0}, None, None, True, t, sobre="losa", activas=("calor",))
    assert (p.confianza, p.refutaciones, p.inhibicion) == antes


def test_el_linaje_hereda_la_mitad_de_las_veces_y_sin_nada_el_legado_no_cambia() -> None:
    mem, hija = Memoria(), Memoria()
    assert "estando" not in mem.legado(0)
    for t in range(1, 9):
        _quieta(mem, "losa", ("calor",), t)
    hija.heredar(mem.legado(8))
    assert hija.estando == {("losa", "calor"): 4} and hija.sacian_estando("calor") == {"losa"}


# --- lo que hace Alimentarse ---------------------------------------------------------------------------------------------
def test_encima_se_queda_esperando() -> None:
    fase, p = _propone(_ctx({(0, 0): "losa", (1, 0): "losa"}))
    assert fase == ESTAR and p.verbo == Verbo.ESPERAR


def test_al_lado_se_pone_encima_y_no_la_come() -> None:
    fase, p = _propone(_ctx({(1, 0): "losa"}))
    assert fase == PONERSE and p.verbo == Verbo.MOVER and p.objetivo == "celda_1_0"


def test_rodea_lo_que_no_se_pisa() -> None:
    """La losa está detrás de un muro: el primer paso es de lado, no contra el muro ni lejos."""
    ctx = _ctx({(2, 0): "losa", (1, 0): "muro", (1, 1): "muro", (1, 2): "muro"})
    assert _propone(ctx)[1].objetivo == "celda_0_-1"


def test_con_algo_que_comer_a_la_vista_manda_lo_de_siempre() -> None:
    fase, p = _propone(_ctx({(2, 0): "losa"}, cosas=[("baya", (0, 1))]))
    assert fase == "comer" and p.clase == "baya"


def test_apagado_la_come_como_siempre() -> None:
    fase, p = _propone(_ctx({(1, 0): "losa"}, encendido=False))
    assert fase == "comer" and p.verbo == Verbo.COMER and p.clase == "losa"


@pytest.mark.parametrize("cambio", [{"peligro": 0.5}, {"cansancio": 0.9}, {"deficit": 0.0}, {"verbos": (Verbo.MOVER, Verbo.COMER)}])
def test_la_interrumpen_un_peligro_otra_necesidad_la_saciedad_o_no_poder_esperar(cambio: Dict[str, Any]) -> None:
    assert _propone(_ctx({(0, 0): "losa"}, **cambio))[0] != ESTAR


def test_ni_con_peligro_ni_con_otra_necesidad_propone_comerla() -> None:
    for cambio in ({"peligro": 0.5}, {"cansancio": 0.9}):
        p = _propone(_ctx({(1, 0): "losa"}, **cambio))[1]   # type: ignore[arg-type]
        assert p is None or p.verbo != Verbo.COMER


def test_si_el_suelo_cambia_busca_otro() -> None:
    fase, p = _propone(_ctx({(0, 0): "tierra", (-1, 0): "losa"}))
    assert fase == PONERSE and p.objetivo == "celda_-1_0"


def test_una_clase_peligrosa_no_cuenta() -> None:
    manual = {"hechos": [*MANUAL["hechos"], {"tipo": "proposicion", "sujeto": "losa", "relacion": "PELIGROSO", "veredicto": "afirma"}]}
    assert _propone(_ctx({(0, 0): "losa"}, manual=manual))[0] != ESTAR


def test_solo_rinde_mientras_esta_encima() -> None:
    e = Alimentarse()
    estar = Pieza("x", "Estrategia", carga={"impulso": "calor", "paso": ESTAR})
    assert e.rinde(_ctx({(0, 0): "losa"}), estar) is True
    assert e.rinde(_ctx(), estar) is False
    assert e.rinde(_ctx({(0, 0): "losa"}), Pieza("x", "Estrategia", carga={"impulso": "calor", "paso": PONERSE})) is False


# --- el prado solar ------------------------------------------------------------------------------------------------------
def test_el_prado_entrega_las_vecinas_con_su_clase_y_la_bateria_no_es_energia() -> None:
    m = MundoPradoSolar()
    m.reiniciar(31)
    vistas = set()
    for k in range(120):
        obs = m.observar()
        casillas = (obs.cuerpo or {})["casillas"]
        for e in obs.entidades:
            if e.rasgos.get("lugar"):
                assert e.clase == casillas[tuple(e.datos["pos"])] and "clase_casilla" not in e.datos
                vistas.add(e.clase)
        assert obs.vitales is not None and obs.vitales["alimentacion"] == obs.vitales["bateria"] and obs.vitales["energia"] == 100.0
        ef = m.ejecutar_primitivas([["move_right", "move_down", "noop"][k % 3]])
        assert "energia" not in ef.delta
    assert vistas == {"sol", "sombra"}


def _vida(mundo: Any, latidos: int, **perfil: Any) -> Tuple[Organismo, list]:
    mundo.perfil = dataclasses.replace(mundo.perfil, **perfil)
    mundo.reiniciar(5)
    mem = Memoria()
    mem.aplicar_manual(mundo.manual())
    org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), mem, Azar(5))
    org.ops_por_ms = 40.0
    actos: list = []

    def ver(_: Any, onda: Any) -> None:
        a = onda.reactiva.ef["Accion"]["Accion"].carga
        actos.append((a["verbo"], a["objetivo"], a["motivo"], a["clase"]))
    org.vivir(latidos, ver)
    return org, actos


@pytest.mark.parametrize("manual", [True, False])
def test_en_el_prado_se_queda_al_sol_y_no_aprende_la_sombra(manual: bool) -> None:
    org, actos = _vida(MundoPradoSolar(manual=manual), 300, saciarse_estando=True)
    assert sum(a[2] == "quedarse en sol" for a in actos) > 30
    assert not [a for a in actos if a[0] == Verbo.COMER and a[3] == "sol" and a[2].startswith("comer")]
    assert set(org.memoria.estando) == {("sol", "bateria")}


def test_donde_nada_sacia_estando_no_cambia_la_conducta() -> None:
    a, b = (_vida(MundoPradera(), 250, saciarse_estando=x) for x in (False, True))
    assert a[1] == b[1] and b[0].memoria.estando == {}
