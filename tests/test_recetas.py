"""Encargo 85, parte B: el Repertorio de la cuadrícula ofrece como actos opacos (``hacer:<nombre>``) las primitivas del
mundo que el cuerpo no conoce, y ``atacar:<clase>`` donde moverse hacia un agente no lo golpea (``Escala.mover_golpea``).

La pureza de los nombres de receta (símbolos cerrados) está en ``tests/test_repertorio_general.py``.
"""
import dataclasses
from types import SimpleNamespace
from typing import Any, Dict, List, Set, Tuple

import pytest

from ida.core.latido import Organismo
from ida.cuerpos.cuadricula import MotorCuadricula
from ida.mundos.minihack.cuerpo import MotorMiniHack
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Escala, Perfil
from ida.nucleo.vocabulario import Verbo
from ida.s1.reaccionar.valor_presente import ValorPresente, defiende, empuje_defensa
from ida.sistemas import crear_sistemas

BASICAS = ["move_left", "move_right", "move_up", "move_down", "do", "sleep", "noop"]


# --- 1. Recetas: lo que el cuerpo no conoce, en cualquier locomoción ----------------------------------------------------
def test_recetas_solo_lo_que_el_cuerpo_no_conoce():
    m = MotorCuadricula()
    assert m.recetas() == []
    m.disponibles = BASICAS + ["xyz", "abc"]
    assert m.recetas() == ["abc", "xyz"]
    h = MotorMiniHack()
    h.disponibles = BASICAS + ["apply", "open_up", "kick_left"]
    assert h.recetas() == []
    giro = {"izquierda": "left", "derecha": "right", "avanzar": "forward", Verbo.USAR.value: "toggle"}
    g = MotorCuadricula(locomocion="giro", primitivas=giro)
    g.disponibles = ["left", "right", "forward", "toggle"]
    assert g.recetas() == []
    g.disponibles = ["left", "right", "forward", "toggle", "silbar"]   # la condición no es la locomoción
    assert g.recetas() == ["silbar"]


def test_minigrid_y_su_laboratorio_no_tienen_recetas():
    """El cuerpo de giro de MiniGrid conoce sus siete primitivas: ``done`` es su espera (``ESPERA``)."""
    from ida.mundos.minigrid.adaptador import ACCIONES, ESPERA, PRIMITIVAS_CUERPO
    assert PRIMITIVAS_CUERPO[Verbo.ESPERAR.value] == ESPERA
    for primitivas in (dict(PRIMITIVAS_CUERPO), dict(PRIMITIVAS_CUERPO, **{Verbo.COMER.value: "toggle"})):   # el laboratorio
        motor = MotorCuadricula(3, "giro", primitivas)
        motor.disponibles = list(ACCIONES)
        assert motor.recetas() == []


def test_minigrid_no_declara_esperar_como_verbo():
    pytest.importorskip("minigrid")
    from ida.mundos.minigrid.adaptador import MundoMiniGrid
    for contrato in (1, 2):
        assert Verbo.ESPERAR not in MundoMiniGrid(entorno="MiniGrid-KeyCorridorS3R2-v0", contrato=contrato).verbos()


# --- 2. La defensa innata va al acto que golpea -------------------------------------------------------------------------
def test_defiende_con_el_acto_que_golpea():
    tocar, atacar = ({"clave": f"{k}:x", "hacia": ["x", True]} for k in ("tocar", "atacar"))
    assert defiende(tocar, {"x": 0.1}) and not defiende(atacar, {"x": 0.1})
    assert defiende(atacar, {"x": 0.1}, "atacar") and not defiende(tocar, {"x": 0.1}, "atacar")


@pytest.mark.parametrize("mover_golpea", [True, False])
def test_valor_presente_lee_mover_golpea(mover_golpea: bool):
    """El empuje de la defensa va a ``tocar:`` donde moverse golpea y a ``atacar:`` donde no; lo dice el mundo
    (``Escala.mover_golpea``), aunque se ofrezcan los dos actos."""
    peligro = SimpleNamespace(dano={"zombi": 0.3})
    ctx = SimpleNamespace(memoria=SimpleNamespace(tiene_seccion=lambda n: True, seccion=lambda n: peligro),
                          arquetipo=Arquetipo(), verbos={Verbo.MOVER, Verbo.ATACAR},
                          perfil=Perfil(escala=Escala(mover_golpea=mover_golpea)))
    sec = SimpleNamespace(q=lambda clave, presentes: 0.0)
    actos = [{"clave": f"{k}:zombi", "clase": "zombi", "hacia": ["zombi", True]} for k in ("tocar", "atacar")]
    v = ValorPresente().valorar(ctx, sec, actos, ["sesgo"], [])   # type: ignore[arg-type]
    golpea, otro = ("tocar:zombi", "atacar:zombi") if mover_golpea else ("atacar:zombi", "tocar:zombi")
    assert v[golpea] - v[otro] == pytest.approx(empuje_defensa())


def test_crafter_declara_que_moverse_no_golpea():
    pytest.importorskip("crafter")
    from ida.mundos.crafter import MundoCrafter
    assert MundoCrafter.perfil.escala.mover_golpea is False and Escala().mover_golpea is True


# --- 3. Crafter: diez recetas, atacar a un zombi contiguo y fabricar una mesa ---------------------------------------------
def nacer(mundo: Any, semilla: int = 1) -> Organismo:
    mundo.perfil = dataclasses.replace(mundo.perfil, nucleo="v2")
    mundo.reiniciar(semilla)
    org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), Memoria(mundo.perfil.memoria), Azar(semilla))
    org.ops_por_ms = 40.0
    return org


def claves(org: Organismo) -> Set[str]:
    return {a["clave"] for a in org.latir().ev("Repertorio")["repertorio"].carga["actos"]}


def test_pradera_no_cambia():
    from ida.mundos.pradera import MundoPradera
    org = nacer(MundoPradera(manual=False))
    assert not any(c.startswith(("hacer:", "atacar:")) for _ in range(50) for c in claves(org))


def _crafter() -> Tuple[Any, Organismo, Tuple[int, int]]:
    pytest.importorskip("crafter")
    from ida.mundos.crafter import MundoCrafter
    m = MundoCrafter(vista="oficial")
    org = nacer(m)
    x, y = (int(a + b) for a, b in zip(m.jugador.pos, m.jugador.facing, strict=True))
    return m, org, (x, y)


def test_crafter_ofrece_las_diez_recetas_y_fabrica_una_mesa():
    m, org, delante = _crafter()
    recetas = {c for c in claves(org) if c.startswith("hacer:")}
    assert recetas == {f"hacer:{r}" for r in ("place_stone", "place_table", "place_furnace", "place_plant",
                                              "make_wood_pickaxe", "make_stone_pickaxe", "make_iron_pickaxe",
                                              "make_wood_sword", "make_stone_sword", "make_iron_sword")}
    m.jugador.inventory["wood"] = 9
    m.env._world[delante] = "grass"
    org.tribunal.reactiva = lambda ctx: org.tribunal._decidir(ctx, Verbo.USAR, "place_table", "", "", {"receta": "place_table"}, {}, 0.0)
    org.latir()
    assert "place_table" in m.logros()


def test_crafter_ofrece_atacar_a_un_zombi_contiguo():
    m, org, delante = _crafter()
    from crafter import objects
    mundo = m.env._world
    if mundo[delante][1] is not None:
        mundo.remove(mundo[delante][1])
    mundo[delante] = "grass"
    mundo.add(objects.Zombie(mundo, delante, m.jugador))
    assert {"tocar:zombi", "atacar:zombi"} <= claves(org)


# --- 4. Identidad en MiniGrid con la espera declarada --------------------------------------------------------------------
def _vida_minigrid(monkeypatch: Any, entorno: str, nucleo: str, como_la_base: bool, semilla: int,
                   latidos: int = 150) -> Tuple[List[Any], Dict[str, Any]]:
    """Una vida corta: los actos elegidos, los ofrecidos en cada latido y el legado. ``como_la_base``: sin la espera
    declarada y sin recetas, como antes del encargo 85 (sin la espera y con recetas, ``done`` sería una receta)."""
    from ida.mundos.minigrid import adaptador
    primitivas = dict(adaptador.PRIMITIVAS_CUERPO)
    with monkeypatch.context() as mp:
        if como_la_base:
            primitivas.pop(Verbo.ESPERAR.value)
            mp.setattr(MotorCuadricula, "recetas", lambda self: [])
        mp.setattr(adaptador, "PRIMITIVAS_CUERPO", primitivas)
        m = adaptador.MundoMiniGrid(entorno=entorno, contrato=2)
        m.perfil = dataclasses.replace(m.perfil, nucleo=nucleo)
        m.reiniciar(semilla)
        org = Organismo(m, crear_sistemas(m.perfil), Arquetipo(), Memoria(m.perfil.memoria), Azar(semilla))
        org.ops_por_ms = 40.0
        trayectoria: List[Any] = []

        def anotar(o: Any, onda: Any) -> None:
            d = onda.reactiva.ef.get("Accion", {}).get("Accion")
            rep = onda.ev("Repertorio").get("repertorio")
            ofrecidos = sorted(a["clave"] for a in rep.carga["actos"]) if rep is not None else None
            assert not any(c.startswith(("hacer:", "atacar:")) for c in ofrecidos or [])
            trayectoria.append((d.carga["verbo"], d.carga["objetivo"], dict(d.carga.get("origen") or {})) if d is not None
                               else None)
            trayectoria.append(ofrecidos)

        org.vivir(latidos, al_latir=anotar)
        return trayectoria, org.memoria.legado(org.ciclo)


@pytest.mark.parametrize("nucleo", ["v2", "actual"])
@pytest.mark.parametrize("entorno", ["MiniGrid-KeyCorridorS3R2-v0", "MiniGrid-UnlockPickup-v0"])
def test_minigrid_identico_con_la_espera_declarada(monkeypatch: Any, entorno: str, nucleo: str):
    """Con ``done`` como la espera del cuerpo y las recetas, MiniGrid no cambia: ni los actos ofrecidos, ni los elegidos,
    ni el legado. La comparación con la rama base, en ``docs/encargos/identidad_85.py``."""
    pytest.importorskip("minigrid")
    for semilla in (3, 4):
        antes = _vida_minigrid(monkeypatch, entorno, nucleo, True, semilla)
        assert antes[0] and _vida_minigrid(monkeypatch, entorno, nucleo, False, semilla) == antes
