"""Paso 4, B1 (memoria de lo visto): el organismo anota dónde ha visto una cosa aunque no la tenga al alcance, en la
ubicación que le da su cuerpo (``Cuerpo.ubicacion_de``). Un cuerpo sin ese método se comporta como antes."""

from types import SimpleNamespace

import pytest

from ida.cuerpos.cuadricula import Cuadricula
from ida.nucleo.mundo import SIN_ESPACIO


def _pieza(pos: object) -> SimpleNamespace:
    return SimpleNamespace(carga={"clase": "meta", "datos": {"pos": pos}})


def test_un_cuerpo_sin_espacio_no_sabe_donde_esta_lo_visto() -> None:
    assert SIN_ESPACIO.ubicacion_de(_pieza((2, 3)), "celda_0_0") is None


def test_la_cuadricula_da_la_ubicacion_de_lo_visto() -> None:
    c = Cuadricula()
    assert c.ubicacion_de(_pieza((2, -3)), "celda_0_0") == "celda_2_-3"
    assert c.ubicacion_de(_pieza([4, 5]), "zona_a_1_1") == "zona_a_4_5"


@pytest.mark.parametrize("pieza,ubicacion", [(_pieza(None), "celda_0_0"), (_pieza((1, 2, 3)), "celda_0_0"),
                                             (_pieza((1, 2)), "carpeta"), (SimpleNamespace(carga={}), "celda_0_0")])
def test_la_cuadricula_sin_posicion_no_sabe(pieza: SimpleNamespace, ubicacion: str) -> None:
    assert Cuadricula().ubicacion_de(pieza, ubicacion) is None


def test_minigrid_anota_la_meta_vista_de_lejos() -> None:
    """Empty-5x5: al nacer, la meta se ve a 4 casillas (proximidad < 0,9). Tras el primer latido, la memoria de lugares sabe
    que está en su casilla del marco propio (origen donde nació): dos al este y dos al sur."""
    pytest.importorskip("minigrid")
    from ida.core.latido import Organismo
    from ida.mundos.minigrid import MundoMiniGrid
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0")
    try:
        m.reiniciar(31)
        assert m._posicion_real() == (1, 1) and m._base.grid.get(3, 3).type == "goal"
        memoria = Memoria(m.perfil.memoria)
        memoria.aplicar_manual(m.manual())
        org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniGrid"), memoria, Azar(31), con_experiencia=True)
        org.ops_por_ms = 40.0
        org.vivir(1)
        assert memoria.donde_esta("meta") == "celda_2_2"
    finally:
        m.cerrar()
