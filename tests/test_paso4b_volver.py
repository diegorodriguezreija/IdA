"""Paso 4b, C2 (volver a lo visto): la ruta de la memoria de lugares pasa también por las casillas vistas de clases
transitables (las da la sección del cuerpo, ``Seccion.vecinos_de_lugar``) y llega al destino si es contiguo. Sin una
sección que las dé, la ruta es la de siempre: solo lo recorrido."""

from ida.cuerpos.cuadricula.memoria import MapaCuadricula
from ida.nucleo.memoria import Memoria


def _mapa_visto() -> MapaCuadricula:
    """Un pasillo visto de (0, 0) a (3, 0), con la meta en (4, 0); solo se ha recorrido de (0, 0) a (1, 0)."""
    mapa = MapaCuadricula()
    for x in range(4):
        mapa.casillas[(x, 0)] = "vacio"
        mapa.casillas[(x, 1)] = "pared"
    mapa.casillas[(4, 0)] = "meta"
    mapa.paso_libre["vacio"] = 1
    mapa.paso_bloqueado["pared"] = 1
    return mapa


def _memoria(con_seccion: bool) -> Memoria:
    mem = Memoria()
    if con_seccion:
        mem.registrar_seccion("cuadricula", "cuadricula", _mapa_visto())
    mem.registrar_transicion("celda_0_0", "celda_1_0", 1)
    mem.registrar_transicion("celda_1_0", "celda_0_0", 2)
    return mem


def test_sin_seccion_solo_lo_recorrido() -> None:
    mem = _memoria(con_seccion=False)
    assert mem.ruta("celda_0_0", "celda_1_0") == "celda_1_0"
    assert mem.ruta("celda_0_0", "celda_4_0") is None
    assert mem.camino("celda_0_0", "celda_4_0") is None


def test_con_la_cuadricula_llega_a_lo_visto() -> None:
    mem = _memoria(con_seccion=True)
    assert mem.ruta("celda_0_0", "celda_4_0") == "celda_1_0"
    assert mem.camino("celda_0_0", "celda_4_0") == [f"celda_{x}_0" for x in range(5)]
    assert mem.ruta("celda_0_0", "celda_9_9") is None      # lo no visto no tiene ruta


def test_vecinos_de_lugar_de_la_cuadricula() -> None:
    mapa = _mapa_visto()
    assert mapa.vecinos_de_lugar("celda_3_0", "celda_4_0") == ["celda_4_0", "celda_2_0"]   # la meta, por ser el destino
    assert mapa.vecinos_de_lugar("celda_3_0", "celda_0_0") == ["celda_2_0"]               # la meta no se prueba de paso
    assert mapa.vecinos_de_lugar("carpeta", "celda_0_0") == []
