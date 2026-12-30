"""D26 (encargo 93): el recuerdo del susto y dormir a salvo, y el cansancio que sale solo del descanso.

Las clases son inventadas: nada de lo probado depende del nombre de una clase de un mundo."""

import dataclasses
from typing import Any, Dict, Iterable, List, Optional, Tuple

import pytest

from ida.core.latido import Organismo
from ida.cuerpos.cuadricula import Cuadricula
from ida.mundos.pradera import MundoPradera
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.memoria.susto import SECCION, Susto, susto_de
from ida.nucleo.mundo import Necesidad, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.s1.interpretar.supervivencia import Supervivencia
from ida.s2.comun import CANSANCIO, SEGURIDAD
from ida.s2.reaccionar.estrategias import Refugiarse
from ida.sistemas import crear_sistemas

Pos = Tuple[int, int]
NECESIDADES = (Necesidad("sed", ("agua",), 100.0, "nutritivo"), Necesidad("cansancio", ("energia",), 60.0))
MANUAL = {"hechos": [{"tipo": "proposicion", "sujeto": "fiera", "relacion": "PELIGROSO", "veredicto": "afirma"}]}
VECINAS: Tuple[Pos, ...] = ((1, 0), (-1, 0), (0, 1), (0, -1))
AHORA = 100


def _ctx(cansancio: float = 0.7, susto: Optional[Tuple[int, Optional[Pos]]] = None, aqui: Pos = (0, 0), abiertos: Iterable[Pos] = VECINAS,
         malos: Iterable[Pos] = (), cosas: Iterable[Tuple[str, Optional[Pos]]] = (), peligro: float = 0.0, sed: float = 0.0,
         vitalidad: float = 100.0, encendido: bool = True, latido: int = AHORA, espacio: bool = True, dormido: bool = False) -> Contexto:
    """``susto``: (latido, posición) del último, ya anotado."""
    mem = Memoria()
    mem.aplicar_manual(MANUAL)
    if encendido:
        mem.registrar_seccion(SECCION, "Supervivencia", Susto(*(susto or (None, None))))
    perfil = Perfil(necesidades=NECESIDADES, hogar=False, dormir_a_salvo=encendido, no_acostarse_con_necesidad=True)
    onda = Onda(latido, 100, 1e9)
    soma = Soma(energia=60.0 * (1.0 - cansancio), vitalidad=vitalidad, dormido=dormido)
    ctx = Contexto(onda, soma, mem, Arquetipo(), Azar(1), perfil, {Verbo.MOVER, Verbo.DORMIR}, cuerpo=Cuadricula() if espacio else None)
    onda.percibir("Propiocepcion", Pieza("yo", "Propiocepcion", carga={"ubicacion": f"celda_{aqui[0]}_{aqui[1]}"}))
    onda.percibir("Interocepcion", Pieza("energia", "Interocepcion", carga={"valor": soma.energia}))
    onda.percibir("Interocepcion", Pieza("agua", "Interocepcion", carga={"valor": 100.0 * (1.0 - sed)}))
    for dx, dy in abiertos:
        p = (aqui[0] + dx, aqui[1] + dy)
        onda.percibir("Exterocepcion", Pieza(f"celda_{p[0]}_{p[1]}", "Exterocepcion", carga={
            "clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 0.9, "peligro": 0.8 if (dx, dy) in malos else 0.0}, "datos": {"pos": p}}))
    for k, (clase, pos) in enumerate(cosas):
        onda.percibir("Exterocepcion", Pieza(f"{clase}_{k}", "Exterocepcion", carga={
            "clase": clase, "rasgos": {"proximidad": 0.5}, "datos": {"pos": pos} if pos is not None else {}}))
    if peligro:
        onda.percibir("Supervivencia", Pieza("alarma", "Supervivencia", carga={"peligro": peligro}))
    return ctx


def _hace(ctx: Contexto, impulso: str = CANSANCIO) -> Optional[Tuple[Verbo, str]]:
    """(verbo, objetivo) que propone ``Refugiarse``, o None si no es elegible."""
    r = Refugiarse()
    if not r.elegible(ctx, impulso, 1.0):
        return None
    e = Pieza("e", "Estrategia", carga={"impulso": impulso})
    e.carga["paso"] = r.paso(ctx, e)
    p = r.actuar(ctx, e)
    return (p.verbo, p.objetivo) if p is not None else None


DUERME = (Verbo.DORMIR, "celda_0_0")


# --- 1. El recuerdo del susto ------------------------------------------------------------------------------------------------
def _anotado(ctx: Contexto) -> Tuple[Optional[int], Any]:
    Supervivencia().aprender(ctx)
    s = susto_de(ctx.memoria)
    assert s is not None
    return s.latido, s.lugar


def test_anota_cuando_y_donde_vio_lo_que_cree_peligroso() -> None:
    assert _anotado(_ctx(cosas=[("fiera", (3, 0))])) == (AHORA, (3, 0))


def test_no_anota_lo_que_no_cree_peligroso_y_conserva_el_anterior() -> None:
    assert _anotado(_ctx(cosas=[("piedra", (1, 0))])) == (None, None)
    assert _anotado(_ctx(susto=(40, (5, 5)), cosas=[("piedra", (1, 0))])) == (40, (5, 5))


def test_con_varias_anota_la_mas_cercana() -> None:
    for cosas in ([("fiera", (3, 0)), ("fiera", (0, 2))], [("fiera", (0, 2)), ("fiera", (3, 0))]):
        assert _anotado(_ctx(cosas=cosas)) == (AHORA, (0, 2))


def test_sin_posicion_anota_el_sitio_propio_y_sin_espacio_solo_cuando() -> None:
    assert _anotado(_ctx(aqui=(4, 1), cosas=[("fiera", None)])) == (AHORA, (4, 1))
    assert _anotado(_ctx(espacio=False, cosas=[("fiera", None)])) == (AHORA, None)


def test_dormido_no_anota() -> None:
    assert _anotado(_ctx(dormido=True, cosas=[("fiera", (3, 0))])) == (None, None)


def test_la_seccion_solo_existe_con_el_interruptor_y_solo_la_escribe_su_dueño() -> None:
    assert Supervivencia().seccion_memoria(Perfil()) is None
    nombre, seccion = Supervivencia().seccion_memoria(Perfil(dormir_a_salvo=True))   # type: ignore[misc]
    assert nombre == SECCION and isinstance(seccion, Susto)
    ctx = _ctx()
    with pytest.raises(PermissionError):
        ctx.memoria.seccion_propia(SECCION, "Refugiarse")
    apagado = _ctx(encendido=False, cosas=[("fiera", (3, 0))])
    Supervivencia().aprender(apagado)
    assert susto_de(apagado.memoria) is None


def test_el_susto_no_se_hereda() -> None:
    ctx = _ctx(susto=(90, (1, 1)))
    legado = ctx.memoria.legado(AHORA)
    assert "susto" not in repr(legado)
    hijo = _ctx()
    hijo.memoria.heredar(legado)
    assert _anotado(hijo) == (None, None)


# --- 2. Dormir antes, a salvo ------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("cansancio, encendido, duerme", [(0.35, True, False), (0.45, True, True), (0.45, False, False), (0.65, False, True)])
def test_a_salvo_se_acuesta_antes(cansancio: float, encendido: bool, duerme: bool) -> None:
    assert _hace(_ctx(cansancio, encendido=encendido)) == (DUERME if duerme else None)


@pytest.mark.parametrize("susto", [(AHORA - 19, (50, 0)), (AHORA - 500, (7, 0))])
def test_con_un_susto_reciente_o_cercano_no_se_acuesta_antes(susto: Tuple[int, Pos]) -> None:
    assert _hace(_ctx(0.45, susto=susto)) is None


def test_susto_viejo_y_lejano_es_estar_a_salvo() -> None:
    assert _hace(_ctx(0.45, susto=(AHORA - 20, (8, 0)))) == DUERME


def test_con_peligro_no_se_acuesta() -> None:
    assert _hace(_ctx(0.45, peligro=0.3)) is None


def test_se_mantiene_la_regla_de_d24() -> None:
    assert _hace(_ctx(0.45, sed=0.5)) is None
    assert _hace(_ctx(0.45, sed=0.4)) == DUERME


# --- 3. Apartarse ------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("susto", [(AHORA - 5, (2, 0)), (AHORA - 5, (50, 0)), (AHORA - 500, (2, 0))])
def test_con_sueño_y_susto_se_aleja_de_aquel_sitio(susto: Tuple[int, Pos]) -> None:
    hecho = _hace(_ctx(0.7, susto=susto))
    assert hecho is not None and hecho[0] == Verbo.MOVER and hecho[1] != "celda_1_0"


def test_no_se_aparta_hacia_un_lugar_peligroso() -> None:
    assert _hace(_ctx(0.7, susto=(AHORA - 5, (2, 0)), abiertos=((1, 0), (-1, 0)), malos=((-1, 0),))) is None


def test_si_nada_aleja_no_se_acerca_y_duerme_cuando_el_susto_ya_no_es_reciente() -> None:
    assert _hace(_ctx(0.7, susto=(AHORA - 5, (2, 0)), abiertos=((1, 0),))) is None
    assert _hace(_ctx(0.7, susto=(AHORA - 50, (2, 0)), abiertos=((1, 0),))) == DUERME


def test_lejos_y_sin_susto_reciente_duerme() -> None:
    assert _hace(_ctx(0.7, susto=(AHORA - 20, (8, 0)))) == DUERME


def test_solo_se_aparta_por_cansancio() -> None:
    assert _hace(_ctx(0.7, susto=(AHORA - 5, (2, 0))), SEGURIDAD) is None


def test_sin_espacio_un_susto_reciente_retrasa_el_sueño_y_no_hay_de_donde_apartarse() -> None:
    assert _hace(_ctx(0.7, susto=(AHORA - 5, None), espacio=False)) is None
    assert _hace(_ctx(0.7, susto=(AHORA - 20, None), espacio=False)) == DUERME


# --- 4. El sueño no la vence tras un susto -----------------------------------------------------------------------------------
@pytest.mark.parametrize("latido, vitalidad, encendido, duerme", [
    (AHORA - 19, 100.0, True, False), (AHORA - 19, 25.1, True, False), (AHORA - 19, 25.0, True, True), (AHORA - 20, 100.0, True, True),
    (AHORA - 19, 100.0, False, True)])
def test_el_sueño_ineludible_espera_tras_un_susto(latido: int, vitalidad: float, encendido: bool, duerme: bool) -> None:
    ctx = _ctx(1.0, susto=(latido, (50, 0)), vitalidad=vitalidad, encendido=encendido)
    assert ctx.soma.sueño_ineludible and ctx.sueño_ineludible is duerme


def test_con_poca_vitalidad_y_sin_salida_se_acuesta_aunque_el_susto_sea_reciente() -> None:
    assert _hace(_ctx(0.7, susto=(AHORA - 5, (2, 0)), abiertos=(), vitalidad=100.0)) is None
    assert _hace(_ctx(0.7, susto=(AHORA - 5, (2, 0)), abiertos=(), vitalidad=25.0)) == DUERME


def _organismo(**interruptores: bool) -> Organismo:
    mundo = MundoPradera(manual=True)
    mundo.perfil = dataclasses.replace(mundo.perfil, **interruptores)   # type: ignore[arg-type]
    mundo.reiniciar(3)
    mem = Memoria(mundo.perfil.memoria)
    mem.aplicar_manual(mundo.manual())
    return Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), mem, Azar(3))


@pytest.mark.parametrize("hace, propone", [(5, False), (50, True)])
def test_el_core_no_propone_el_sueño_ineludible_tras_un_susto(hace: int, propone: bool) -> None:
    org = _organismo(dormir_a_salvo=True)
    mundo: Any = org.mundo
    for lobo in mundo.env.lobos:
        lobo.pos = (0, 0)          # lejos: sin sustos nuevos
    mundo.env.energia = 0
    org.ciclo = 100
    susto = susto_de(org.memoria)
    assert susto is not None
    susto.anotar_susto(101 - hace, (500, 500))
    onda = org.latir()
    motivos = [str(p.carga.get("motivo")) for p in onda.reactiva.acc.get("Accion", {}).values()]
    assert any(m.startswith("agotamiento") for m in motivos) is propone


def test_en_una_vida_el_dueño_anota_lo_que_ve() -> None:
    org = _organismo(dormir_a_salvo=True)
    mundo: Any = org.mundo
    x, y = mundo.env.pos
    lobo = mundo.env.lobos[0]
    lobo.pos = (x + 2, y)
    mundo.env._lobos_por_pos = {x.pos: x for x in mundo.env.lobos}
    org.latir()
    susto = susto_de(org.memoria)
    assert susto is not None and (susto.latido, susto.lugar) == (1, (2, 0))
    assert org.memoria.dueño(SECCION) == "Supervivencia"


# --- 5. El cansancio sale solo del descanso ----------------------------------------------------------------------------------
@pytest.mark.parametrize("energia, descanso, solo, cansancio, ineludible", [
    (0.0, 60.0, False, 1.0, True), (0.0, 60.0, True, 0.0, False), (90.0, 5.0, False, 55 / 60, True), (90.0, 5.0, True, 55 / 60, True),
    (30.0, 45.0, False, 0.5, False), (30.0, 45.0, True, 0.25, False)])
def test_cansancio_de_descanso(energia: float, descanso: float, solo: bool, cansancio: float, ineludible: bool) -> None:
    soma = Soma(energia=energia, descanso=descanso, cansancio_de_descanso=solo)
    assert soma.cansancio() == pytest.approx(cansancio) and soma.sueño_ineludible is ineludible


def test_el_perfil_enciende_el_cansancio_de_descanso() -> None:
    assert _organismo(cansancio_de_descanso=True).soma.cansancio_de_descanso
    assert not _organismo().soma.cansancio_de_descanso


def test_apagados_por_defecto() -> None:
    apagados: List[bool] = [getattr(Perfil(), x) for x in ("dormir_a_salvo", "cansancio_de_descanso")]
    assert apagados == [False, False]
    perfiles: Dict[str, Perfil] = {"pradera": MundoPradera.perfil}
    assert not any(p.dormir_a_salvo or p.cansancio_de_descanso for p in perfiles.values())
