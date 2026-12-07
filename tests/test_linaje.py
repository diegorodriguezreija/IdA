"""Tests del paso del linaje (``docs/PASO_LINAJE.md``):
- L3: la clase sobre la que se actúa (``sobre_que``), NUTRITIVO con cualquier verbo cuando baja la necesidad que sacia, y
  la última acción de una vida que termina con el mundo se aprende;
- L1: el daño sin causa se atribuye por contigüidad a la cosa sobre la que se actuó (con bloqueo por Amenaza,
  interocepción e inhibición latente), y el trauma lo deja demostrado aunque el manual diga lo contrario.
"""

from types import SimpleNamespace
from typing import Any, Dict

import pytest

from ida.core.actuar.actuador import sobre_que
from ida.core.latido import Organismo
from ida.cuerpos.cuadricula import Cuadricula
from ida.nucleo.memoria import Memoria
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import EstadoSaber, Relacion, Verbo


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


# --- L1 ---------------------------------------------------------------------------------------------------------------

def _contiguidad(c: Dict[str, Any], notas: Dict[str, Any], memoria: Memoria, agotada: str = "desgaste") -> Any:
    yo = SimpleNamespace(memoria=memoria, _necesidad_agotada=lambda onda: agotada)
    return Organismo._contiguidad(yo, c, SimpleNamespace(notas=notas), "sospecha")   # type: ignore[arg-type]


def test_el_dano_sin_causa_se_atribuye_a_la_cosa_sobre_la_que_se_actuo() -> None:
    c = {"verbo": Verbo.MOVER, "clase": "suelo", "delta": {"vitalidad": -100.0}, "sobre": "lava"}
    assert _contiguidad(c, {}, Memoria()) == "lava"
    assert _contiguidad({**c, "delta": {"vitalidad": 0.0}}, {}, Memoria()) is None       # sin daño
    assert _contiguidad({**c, "sobre": None}, {}, Memoria()) is None                     # un lugar sin cosa, o donde ya estaba


def test_la_contiguidad_cede_ante_amenaza_la_interocepcion_y_lo_familiar() -> None:
    c = {"verbo": Verbo.COGER, "clase": "arbol", "delta": {"vitalidad": -2.0}, "sobre": "arbol"}
    assert _contiguidad(c, {"sospecha": {"zombi": 1.0}}, Memoria()) is None              # Amenaza lo explica: bloqueo
    assert _contiguidad(c, {}, Memoria(), agotada="hambre") is None                      # una necesidad agotada lo explica
    mem = Memoria()
    mem.aprender(Verbo.COGER, "arbol", {}, None, None, True, 1)                          # ya se cogió sin daño
    assert _contiguidad(c, {}, mem) is None                                              # inhibición latente
    assert _contiguidad(c, {}, Memoria()) == "arbol"


def test_el_trauma_de_la_contiguidad_demuestra_la_causa_y_no_culpa_al_suelo() -> None:
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"vitalidad": -100.0}, "lava", None, True, 1, mortal=True, sobre="lava")
    assert mem.demostrada("lava", Relacion.PELIGROSO, 100)
    assert mem.recordar(Verbo.MOVER, "suelo") == (0.0, 1)                                 # el daño no va al suelo


def test_el_trauma_queda_demostrado_aunque_el_manual_lo_niegue() -> None:
    mem = Memoria()
    mem.aplicar_manual({"hechos": [{"tipo": "proposicion", "sujeto": "lava", "relacion": "PELIGROSO", "veredicto": "niega"}]})
    assert mem.saber[("lava", Relacion.PELIGROSO)].confianza == pytest.approx(0.25)
    mem.aprender(Verbo.MOVER, "suelo", {"vitalidad": -100.0}, "lava", None, True, 1, mortal=True, sobre="lava")
    p = mem.saber[("lava", Relacion.PELIGROSO)]
    assert p.estado(100) == EstadoSaber.DEMOSTRADA and p.confianza >= 0.7
    sin = Memoria()
    sin.aprender(Verbo.MOVER, "suelo", {"vitalidad": -100.0}, "lava", None, True, 1, mortal=True, sobre="lava")
    assert sin.saber[("lava", Relacion.PELIGROSO)].confianza == pytest.approx(0.7)      # sin manual, como antes
