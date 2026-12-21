"""Tests pequeños para los agentes de techo (fase 3, paso 2).

NO ejecutar en el encargo 45 (la máquina está midiendo el encargo 44).
"""

from __future__ import annotations

from datos.evaluacion.fase3_paso2.techos.ajedrez_techo import ejecutar_partida_ajedrez
from datos.evaluacion.fase3_paso2.techos.crafter_techos import (
    AgenteLogrosCrafter,
    AgenteNocheCrafter,
    ejecutar_episodio_crafter,
)
from datos.evaluacion.fase3_paso2.techos.minigrid_techo import ejecutar_episodio_minigrid


def test_crafter_techos_interfaz_y_determinismo() -> None:
    r1 = ejecutar_episodio_crafter(AgenteLogrosCrafter, semilla=31, longitud=60)
    r2 = ejecutar_episodio_crafter(AgenteLogrosCrafter, semilla=31, longitud=60)
    assert r1 == r2
    assert int(r1["pasos"]) > 0

    n1 = ejecutar_episodio_crafter(AgenteNocheCrafter, semilla=31, longitud=60)
    n2 = ejecutar_episodio_crafter(AgenteNocheCrafter, semilla=31, longitud=60)
    assert n1 == n2
    assert int(n1["pasos"]) > 0


def test_ajedrez_techo_interfaz_y_determinismo() -> None:
    p1 = ejecutar_partida_ajedrez(semilla=31, dificultad=1, apertura=2, max_jugadas=20)
    p2 = ejecutar_partida_ajedrez(semilla=31, dificultad=1, apertura=2, max_jugadas=20)
    assert p1 == p2
    assert int(p1["jugadas"]) > 0


def test_minigrid_techo_interfaz_y_determinismo() -> None:
    e1 = ejecutar_episodio_minigrid("MiniGrid-UnlockPickup-v0", semilla=31)
    e2 = ejecutar_episodio_minigrid("MiniGrid-UnlockPickup-v0", semilla=31)
    assert e1 == e2
    assert int(e1["pasos"]) > 0
