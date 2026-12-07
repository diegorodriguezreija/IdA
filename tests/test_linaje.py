"""Tests del paso del linaje (``docs/PASO_LINAJE.md``):
- L3: la clase sobre la que se actúa (``sobre_que``), NUTRITIVO con cualquier verbo cuando baja la necesidad que sacia, y
  la última acción de una vida que termina con el mundo se aprende.
"""

from types import SimpleNamespace
from typing import Any, Dict

import pytest

from ida.core.actuar.actuador import sobre_que
from ida.cuerpos.cuadricula import Cuadricula
from ida.nucleo.memoria import Memoria
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Relacion, Verbo


def _poner(onda: Onda, pid: str, tipo: str, carga: Dict[str, Any]) -> None:
    onda.percibir(tipo, Pieza(id=pid, tipo=tipo, carga=carga))


def _ctx_casillas() -> Any:
    """Yo en (0, 0); lava en (1, 0) con su lugar; un lugar vacío en (0, 1); una llave en (0, −1); el lugar de (0, 0)."""
    onda = Onda(1, 50, 100.0)
    _poner(onda, "yo", "Propiocepcion", {"ubicacion": "celda_0_0"})
    _poner(onda, "lava_1_0", "Exterocepcion", {"clase": "lava", "rasgos": {"proximidad": 1.0}, "datos": {"pos": (1, 0)}})
    _poner(onda, "celda_1_0", "Exterocepcion", {"clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0}, "datos": {"pos": (1, 0)}})
    _poner(onda, "celda_0_1", "Exterocepcion", {"clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0}, "datos": {"pos": (0, 1)}})
    _poner(onda, "llave_0_-1", "Exterocepcion", {"clase": "llave", "rasgos": {"proximidad": 1.0}, "datos": {"pos": (0, -1)}})
    _poner(onda, "celda_0_0", "Exterocepcion", {"clase": "suelo", "rasgos": {"lugar": 1.0}, "datos": {"pos": (0, 0)}})
    return SimpleNamespace(onda=onda, espacio=Cuadricula(), ubicacion=lambda: "celda_0_0")


def test_sobre_que_da_la_cosa_de_la_casilla_de_destino() -> None:
    ctx = _ctx_casillas()
    assert sobre_que(ctx, "celda_1_0") == "lava"        # entrar en la casilla de la lava: se actúa sobre la lava
    assert sobre_que(ctx, "celda_0_1") is None          # un lugar sin nada encima no es una cosa
    assert sobre_que(ctx, "llave_0_-1") == "llave"      # el objeto de la acción
    assert sobre_que(ctx, "celda_0_0") is None          # nunca la casilla donde ya se estaba
    assert sobre_que(ctx, "nada") is None


def test_nutritivo_se_confirma_con_cualquier_verbo_si_baja_la_necesidad() -> None:
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"alimentacion": 60.0}, None, None, True, 1, sacia=True, sobre="meta")
    p = mem.proposicion("meta", Relacion.NUTRITIVO)
    assert p is not None and p.confirmaciones == 1 and p.confianza == pytest.approx(0.405)
    assert mem.proposicion("suelo", Relacion.NUTRITIVO) is None


def test_sin_bajada_de_la_necesidad_o_sin_cosa_no_se_confirma() -> None:
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"alimentacion": -1.0}, None, None, True, 1, sacia=False, sobre="meta")
    mem.aprender(Verbo.MOVER, "suelo", {"alimentacion": 60.0}, None, None, True, 2, sacia=True, sobre=None)
    assert mem.proposicion("meta", Relacion.NUTRITIVO) is None and mem.proposicion("suelo", Relacion.NUTRITIVO) is None


def test_comer_sigue_como_antes() -> None:
    a, b = Memoria(), Memoria()
    a.aprender(Verbo.COMER, "baya", {"alimentacion": 20.0}, None, None, True, 1)
    b.aprender(Verbo.COMER, "baya", {"alimentacion": 20.0}, None, None, True, 1, sacia=True, sobre="baya")
    assert a.proposicion("baya", Relacion.NUTRITIVO) == b.proposicion("baya", Relacion.NUTRITIVO)
    assert b.saber[("baya", Relacion.NUTRITIVO)].confirmaciones == 1


def test_la_ultima_accion_de_una_vida_que_llega_a_la_meta_se_aprende() -> None:
    """L3: la vida termina con el mundo (``terminado()``) y su última acción, la que llega a la meta, se aprende."""
    pytest.importorskip("minigrid")
    from ida.core.latido import Organismo
    from ida.mundos.minigrid import MundoMiniGrid
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.sistemas import crear_sistemas

    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0")
    m.reiniciar(31)
    memoria = Memoria(m.perfil.memoria)
    memoria.aplicar_manual(m.manual())
    org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniGrid"), memoria, Azar(31), con_experiencia=True)
    org.ops_por_ms = 40.0
    org.vivir(200)
    assert m.diagnostico()["causa_fin"] == "meta"
    p = memoria.proposicion("meta", Relacion.NUTRITIVO)
    assert p is not None and p.confirmaciones >= 1
    m.cerrar()
