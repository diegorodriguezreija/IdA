"""Éxito en MemoryS7 sin mecanismo de memoria (``docs/historico/PASO_EXITO_MOVER.md``):
- la plantilla M10 reconoce la misión de MemoryS7 con un objetivo MOVER «igual», sin campo ``emparejar`` (ni en el manual
  ni en la meta del episodio);
- una misión MOVER se cumple al avanzar a la casilla que el entorno da por buena (``success_pos``); la otra casilla del
  final del pasillo (``failure_pos``) termina el episodio como fallo («otra»).
"""

from typing import Any, Tuple

import pytest

pytest.importorskip("minigrid")

from ida.mundos.minigrid.adaptador import MundoMiniGrid, cargar_manual, objetivo_de_mision  # noqa: E402

MISION = "go to the matching object at the end of the hallway"
RUMBOS = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}      # dirección de MiniGrid hacia cada vecina


def test_m10_reconoce_la_mision_sin_emparejar() -> None:
    manual = cargar_manual()
    m10 = next(h for h in manual["hechos"] if h.get("id") == "M10")
    assert "emparejar" not in m10 and (m10["verbo"], m10["objetivo"]) == ("MOVER", "igual")
    reconocida = objetivo_de_mision(MISION, manual)
    assert reconocida is not None and reconocida[1] == "M10" and reconocida[0][:2] == ("MOVER", "igual")
    m = MundoMiniGrid(entorno="MiniGrid-MemoryS7-v0")
    try:
        m.reiniciar(31)
        assert m.plantilla == "M10"
        metas = [h for h in m.manual()["hechos"] if h.get("tipo") == "meta"]
        assert [(h["verbo"], h["objetivo"]) for h in metas] == [("MOVER", "igual")]
        assert all("emparejar" not in h for h in metas)
    finally:
        m.cerrar()


def _llegar(destino: str) -> Tuple[Any, ...]:
    """Pone al agente junto a la casilla ``destino`` (``success_pos`` o ``failure_pos``), mirándola, y avanza."""
    m = MundoMiniGrid(entorno="MiniGrid-MemoryS7-v0")
    try:
        m.reiniciar(31)
        base = m._base
        objetivo = tuple(getattr(base, destino))
        for (dx, dy), rumbo in RUMBOS.items():
            desde = (objetivo[0] - dx, objetivo[1] - dy)
            celda = base.grid.get(*desde)
            if celda is None or celda.can_overlap():
                base.agent_pos, base.agent_dir = desde, rumbo
                break
        else:
            raise AssertionError("sin casilla libre junto al destino")
        m.ejecutar_primitivas(["forward"])
        return m.terminado(), m.causa_fin, m.puntuacion()["exito"], m.saciado
    finally:
        m.cerrar()


def test_llegar_a_la_casilla_buena_es_exito() -> None:
    assert _llegar("success_pos") == (True, "objetivo", True, True)


def test_llegar_a_la_otra_casilla_es_fallo() -> None:
    assert _llegar("failure_pos") == (True, "otra", False, False)
