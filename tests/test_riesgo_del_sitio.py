"""D27 (encargo 99): el riesgo de cada clase de suelo, que cuenta ``Supervivencia`` y usan ``Huir`` y ``Refugiarse``; y S3, que
no elige dormir mientras un susto quita el sueño (D26, arreglo del encargo 96).

Las clases son inventadas: nada de lo probado depende del nombre de una clase de un mundo."""

import dataclasses
import json
from typing import Any, Dict, Iterable, List, Optional, Tuple

import pytest

from ida.core.latido import Organismo
from ida.cuerpos.cuadricula import Cuadricula
from ida.mundos.pradera import MundoPradera
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.memoria.riesgo import SECCION, Riesgo, riesgo_de
from ida.nucleo.memoria.susto import SECCION as SECCION_SUSTO
from ida.nucleo.memoria.susto import Susto
from ida.nucleo.mundo import Necesidad, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.s1.comun import SEGURIDAD, hacia_menos_riesgo
from ida.s1.interpretar.supervivencia import Supervivencia
from ida.s1.reaccionar.estrategias.huir import Huir
from ida.s2.comun import CANSANCIO
from ida.s2.reaccionar.estrategias import Refugiarse
from ida.s3.actuar.hipotesis import Hipotesis
from ida.sistemas import crear_sistemas

Pos = Tuple[int, int]
NECESIDADES = (Necesidad("sed", ("agua",), 100.0, "nutritivo"), Necesidad("cansancio", ("energia",), 60.0))
MANUAL = {"hechos": [{"tipo": "proposicion", "sujeto": x, "relacion": "PELIGROSO", "veredicto": "afirma"} for x in ("fiera", "sima")]}
VECINAS: Tuple[Pos, ...] = ((1, 0), (-1, 0), (0, 1), (0, -1))
AHORA = 100
# «malo» y «raso» se han visto lo mismo; lo peligroso estaba casi siempre en «malo»
CUENTA = {"malo": [100.0, 5000.0], "raso": [0.0, 5000.0]}


def _riesgo(cuenta: Optional[Dict[str, List[float]]] = None) -> Riesgo:
    r = Riesgo()
    r.cuenta = {c: list(x) for c, x in (cuenta or {}).items()}
    return r


def _franja(ancho: int, inicio_raso: int, clase: str = "raso") -> Dict[Pos, str]:
    """Una franja de tres filas: «malo» hasta ``inicio_raso`` y, desde ahí, ``clase``."""
    return {(x, y): clase if x >= inicio_raso else "malo" for x in range(-4, ancho) for y in (-1, 0, 1)}


def _ctx(casillas: Optional[Dict[Pos, str]] = None, cuenta: Optional[Dict[str, List[float]]] = None, aqui: Pos = (0, 0),
         transitables: Iterable[str] = ("malo", "raso", "sima"), peligros: Optional[Dict[Pos, float]] = None, alarma: float = 0.0,
         cansancio: float = 0.0, cosas: Iterable[Tuple[str, Optional[Pos]]] = (), susto: Optional[Susto] = None, sed: float = 0.0,
         encendido: bool = True, dormido: bool = False, hogar: Optional[str] = None) -> Contexto:
    casillas = _franja(12, 6) if casillas is None else casillas
    mem = Memoria()
    mem.aplicar_manual(MANUAL)
    mem.registrar_seccion("cuadricula", "cuadricula", Cuadricula().seccion_memoria(Perfil())[1])   # type: ignore[index]
    mapa: Any = mem.seccion("cuadricula")
    mapa.casillas.update(casillas)
    mapa.paso_libre.update(dict.fromkeys(transitables, 1))
    if encendido:
        mem.registrar_seccion(SECCION, "Supervivencia", _riesgo(CUENTA if cuenta is None else cuenta))
    if susto is not None:
        mem.registrar_seccion(SECCION_SUSTO, "Supervivencia", susto)
    if hogar is not None:
        for _ in range(5):
            mem.recordar_lugar(hogar, 1.0)
        assert mem.hogar() == hogar
    perfil = Perfil(necesidades=NECESIDADES, hogar=hogar is not None, riesgo_del_sitio=encendido, dormir_a_salvo=susto is not None,
                    no_acostarse_con_necesidad=True)
    onda = Onda(AHORA, 100, 1e9)
    soma = Soma(energia=60.0 * (1.0 - cansancio), dormido=dormido)
    ctx = Contexto(onda, soma, mem, Arquetipo(), Azar(1), perfil, {Verbo.MOVER, Verbo.DORMIR}, cuerpo=Cuadricula())
    onda.percibir("Propiocepcion", Pieza("yo", "Propiocepcion", carga={"ubicacion": f"celda_{aqui[0]}_{aqui[1]}"}))
    onda.percibir("Interocepcion", Pieza("energia", "Interocepcion", carga={"valor": soma.energia}))
    onda.percibir("Interocepcion", Pieza("agua", "Interocepcion", carga={"valor": 100.0 * (1.0 - sed)}))
    for dx, dy in VECINAS:
        p = (aqui[0] + dx, aqui[1] + dy)
        carga = {"clase": casillas.get(p, "malo"), "rasgos": {"lugar": 1.0, "proximidad": 0.9, "peligro": (peligros or {}).get((dx, dy), 0.0)},
                 "datos": {"pos": p}}
        for tipo in ("Exterocepcion", "Objeto"):
            onda.percibir(tipo, Pieza(f"celda_{p[0]}_{p[1]}", tipo, carga=dict(carga)))
    for k, (clase, pos) in enumerate(cosas):
        onda.percibir("Exterocepcion", Pieza(f"{clase}_{k}", "Exterocepcion", carga={
            "clase": clase, "rasgos": {"proximidad": 0.5}, "datos": {"pos": pos} if pos is not None else {}}))
    if alarma:
        onda.percibir("Supervivencia", Pieza("alarma", "Supervivencia", carga={"peligro": alarma, "clase_amenaza": "fiera", "amenaza": None}))
    return ctx


# --- 1. Las cuentas ------------------------------------------------------------------------------------------------------------
def test_riesgo_y_prueba_se_leen_por_separado() -> None:
    r = _riesgo({"malo": [30.0, 100.0], "raso": [0.0, 200.0], "otro": [10.0, 100.0]})   # 40 encuentros en 400 casillas
    assert r.riesgo("malo") == pytest.approx((30 + 10) / (10 + 10))
    assert r.riesgo("raso") == pytest.approx((0 + 10) / (20 + 10))
    assert r.riesgo("otro") == pytest.approx(1.0)
    assert (r.prueba("malo"), r.prueba("raso")) == (pytest.approx(10 / 20), pytest.approx(20 / 30))


def test_sin_prueba_el_riesgo_es_el_normal() -> None:
    r = _riesgo()
    assert (r.riesgo("nada"), r.prueba("nada"), r.del_sitio([])) == (1.0, 0.0, 1.0)
    assert _riesgo({"raso": [0.0, 10.0], "malo": [1.0, 10.0]}).riesgo("raso") == pytest.approx(10 / 10.5)   # poca: cerca de 1


def test_el_riesgo_de_un_sitio_es_la_media_de_sus_casillas() -> None:
    r = _riesgo(CUENTA)
    assert r.del_sitio(["malo", "malo", "raso"]) == pytest.approx((2 * r.riesgo("malo") + r.riesgo("raso")) / 3)


def test_mejor_es_la_mitad_o_menos_y_de_lo_normal_si_el_sitio_es_muy_malo() -> None:
    # riesgo: malo 260/110 = 2,36; medio 80/110 = 0,73; raso 10/110 = 0,09
    r = _riesgo({"malo": [250.0, 1000.0], "medio": [70.0, 1000.0], "raso": [0.0, 1000.0], "otro": [80.0, 1000.0]})
    assert r.riesgo("medio") < 0.5 * r.riesgo("malo")
    assert r.mejores_que(["malo"]) == {"raso"}
    assert r.mejores_que(["medio"]) == {"raso"}
    assert r.mejores_que(["raso"]) == set()


# --- 2. Quién las escribe --------------------------------------------------------------------------------------------------------
def test_cuenta_lo_visto_a_tres_y_lo_que_ocupa_lo_peligroso() -> None:
    casillas = {(x, 0): "malo" if x < 2 else "raso" for x in range(-9, 10)}
    ctx = _ctx(casillas, cuenta={}, cosas=[("fiera", (2, 0)), ("fiera", (8, 0)), ("piedra", (0, 0)), ("fiera", None)])
    Supervivencia().aprender(ctx)
    r = riesgo_de(ctx.memoria)
    assert r is not None and r.cuenta == {"malo": [0.0, 5.0], "raso": [1.0, 2.0]}


def test_dormido_no_cuenta_y_sin_mapa_tampoco() -> None:
    for ctx in (_ctx(cuenta={}, dormido=True), _ctx({}, cuenta={}, cosas=[("fiera", (1, 0))])):
        Supervivencia().aprender(ctx)
        assert ctx.memoria.seccion(SECCION).cuenta == {}   # type: ignore[attr-defined]


@pytest.mark.parametrize("susto, riesgo", [(False, False), (True, False), (False, True), (True, True)])
def test_un_solo_dueño_y_cada_interruptor_monta_su_seccion(susto: bool, riesgo: bool) -> None:
    nombres = [n for n, _ in Supervivencia().secciones_memoria(Perfil(dormir_a_salvo=susto, riesgo_del_sitio=riesgo))]
    assert nombres == ["susto"] * susto + [SECCION] * riesgo
    org = _organismo(dormir_a_salvo=susto, riesgo_del_sitio=riesgo)
    assert (org.memoria.tiene_seccion("susto"), org.memoria.tiene_seccion(SECCION)) == (susto, riesgo)
    if riesgo:
        assert org.memoria.dueño(SECCION) == "Supervivencia"
        with pytest.raises(PermissionError):
            org.memoria.seccion_propia(SECCION, "Refugiarse")


def test_el_linaje_hereda_la_mitad_y_nunca_posiciones() -> None:
    padre = _ctx().memoria
    legado = json.loads(json.dumps(padre.legado(AHORA)))
    assert legado[SECCION] == CUENTA
    hijo = _ctx(cuenta={"raso": [1.0, 10.0]}).memoria
    hijo.heredar(legado)
    assert hijo.seccion(SECCION).cuenta == {"malo": [50.0, 2500.0], "raso": [1.0, 2510.0]}   # type: ignore[attr-defined]
    assert SECCION not in _ctx(encendido=False).memoria.legado(AHORA)


# --- 3. El camino al suelo con menos riesgo --------------------------------------------------------------------------------------
def _destino(ctx: Contexto) -> Optional[str]:
    lugar = hacia_menos_riesgo(ctx)
    return lugar.id if lugar is not None else None


def test_va_hacia_el_suelo_con_menos_riesgo_visto_cerca() -> None:
    assert _destino(_ctx()) == "celda_1_0"
    assert _destino(_ctx(encendido=False)) is None


@pytest.mark.parametrize("lejos, va", [(40, True), (41, False)])
def test_solo_si_esta_a_cuarenta_pasos_o_menos(lejos: int, va: bool) -> None:
    assert (_destino(_ctx(_franja(lejos + 3, lejos))) is not None) is va


def test_si_ya_esta_en_uno_no_se_mueve() -> None:
    assert _destino(_ctx(aqui=(6, 0))) is None


def test_no_va_a_un_suelo_que_no_se_pisa_ni_a_uno_peligroso() -> None:
    assert _destino(_ctx(transitables=("malo",))) is None
    sima = {"malo": [100.0, 5000.0], "sima": [0.0, 5000.0]}
    assert _destino(_ctx(_franja(12, 6, "sima"), cuenta=sima)) is None


def test_con_poca_prueba_no_va() -> None:
    assert _destino(_ctx(cuenta={"malo": [3.0, 50.0], "raso": [0.0, 50.0]})) is None


# --- 4. Huir ---------------------------------------------------------------------------------------------------------------------
def _huye(ctx: Contexto) -> Optional[str]:
    h = Huir()
    assert h.elegible(ctx, SEGURIDAD, 0.9)
    p = h.actuar(ctx, Pieza("e", "Estrategia", carga={"impulso": SEGURIDAD}))
    return p.objetivo if p is not None else None


@pytest.mark.parametrize("peligro, encendido, hacia_raso", [(0.0, True, True), (0.1, True, True), (0.11, True, False), (0.1, False, False)])
def test_entre_salidas_casi_iguales_huye_hacia_el_suelo_con_menos_riesgo(peligro: float, encendido: bool, hacia_raso: bool) -> None:
    ctx = _ctx(peligros={(1, 0): peligro, (0, 1): 0.5, (0, -1): 0.5}, alarma=0.9, encendido=encendido)
    if peligro > 0.0:   # sin él, la salida más segura es la otra
        assert _huye(ctx) == ("celda_1_0" if hacia_raso else "celda_-1_0")
    else:
        assert _huye(ctx) == "celda_1_0"


# --- 5. Refugiarse ---------------------------------------------------------------------------------------------------------------
def _hace(ctx: Contexto) -> Optional[Tuple[Verbo, str]]:
    r = Refugiarse()
    if not r.elegible(ctx, CANSANCIO, 1.0):
        return None
    e = Pieza("e", "Estrategia", carga={"impulso": CANSANCIO})
    e.carga["paso"] = r.paso(ctx, e)
    p = r.actuar(ctx, e)
    return (p.verbo, p.objetivo) if p is not None else None


DUERME, VA = (Verbo.DORMIR, "celda_0_0"), (Verbo.MOVER, "celda_1_0")


@pytest.mark.parametrize("cansancio, encendido, hace", [(0.7, True, VA), (0.84, True, VA), (0.85, True, DUERME), (0.7, False, DUERME), (0.5, True, None)])
def test_antes_de_acostarse_va_a_un_suelo_con_menos_riesgo(cansancio: float, encendido: bool, hace: Any) -> None:
    assert _hace(_ctx(cansancio=cansancio, encendido=encendido)) == hace


def test_en_un_buen_suelo_o_sin_ninguno_cerca_se_acuesta() -> None:
    assert _hace(_ctx(cansancio=0.7, aqui=(6, 0))) == (Verbo.DORMIR, "celda_6_0")
    assert _hace(_ctx(_franja(5, 99), cansancio=0.7)) == DUERME


def test_no_pasa_por_un_lugar_peligroso() -> None:
    assert _hace(_ctx(cansancio=0.7, peligros={(1, 0): 0.5})) == DUERME


def test_respeta_d24_y_d26() -> None:
    assert _hace(_ctx(cansancio=0.7, sed=0.8)) is None                                    # D24: aprieta más otra necesidad
    assert _hace(_ctx(cansancio=0.45, susto=Susto())) == VA                               # D26: a salvo, antes
    assert _hace(_ctx(cansancio=0.7, susto=Susto(AHORA - 5, (1, 0)))) == (Verbo.MOVER, "celda_-1_0")   # D26: primero, apartarse


def test_con_hogar_solo_duerme_en_el() -> None:
    assert _hace(_ctx(cansancio=0.7, hogar="celda_0_0")) == DUERME


# --- 6. S3 no duerme tras un susto -------------------------------------------------------------------------------------------------
class _Nada:
    def valorar(self, ctx: Any, sec: Any, actos: List[Dict[str, Any]], rasgos: Any, cx: Any) -> Dict[str, float]:
        return {a["clave"]: 9.0 if a["clave"] == "dormir" else 0.0 for a in actos}


@pytest.mark.parametrize("susto, vitalidad, elige", [
    (Susto(AHORA - 5, (9, 9)), 100.0, "esperar"), (Susto(AHORA - 20, (9, 9)), 100.0, "dormir"), (Susto(AHORA - 5, (9, 9)), 25.0, "dormir"),
    (Susto(), 100.0, "dormir"), (None, 100.0, "dormir")])
def test_s3_no_elige_dormir_mientras_un_susto_quita_el_sueño(susto: Optional[Susto], vitalidad: float, elige: str) -> None:
    ctx = _ctx(susto=susto)
    ctx.soma.vitalidad = vitalidad
    actos = [{"clave": "esperar", "verbo": Verbo.ESPERAR}, {"clave": "dormir", "verbo": Verbo.DORMIR}]
    rep = Pieza("repertorio", "Repertorio", carga={"actos": actos, "rasgos": ["sesgo"]})
    assert Hipotesis([_Nada()])._elegir(ctx, None, rep)["clave"] == elige   # type: ignore[list-item, arg-type]
    assert len(rep.carga["actos"]) == 2


# --- 7. Interruptor y una vida ------------------------------------------------------------------------------------------------------
def _organismo(**interruptores: bool) -> Organismo:
    mundo = MundoPradera(manual=True)
    mundo.perfil = dataclasses.replace(mundo.perfil, **interruptores)   # type: ignore[arg-type]
    mundo.reiniciar(3)
    mem = Memoria(mundo.perfil.memoria)
    mem.aplicar_manual(mundo.manual())
    return Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), mem, Azar(3))


def test_apagado_por_defecto() -> None:
    assert not Perfil().riesgo_del_sitio and not MundoPradera.perfil.riesgo_del_sitio


def test_en_una_vida_aprende_de_lo_que_ve() -> None:
    org = _organismo(riesgo_del_sitio=True)
    for _ in range(60):
        org.latir()
    r = riesgo_de(org.memoria)
    assert r is not None and sum(x[1] for x in r.cuenta.values()) > 0
    assert SECCION in org.memoria.legado(org.ciclo)
