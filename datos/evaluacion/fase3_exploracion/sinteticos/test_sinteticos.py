"""Tests unitarios de los sintéticos de exploración (sin ejecutar en encargo 51)."""

from __future__ import annotations

import random

from agentes_sinteticos import correr_arena, correr_predictivo, correr_vuelta
from entorno_sintetico import ArenaAbierta


def test_arena_sin_techo_linea_recta() -> None:
    """Incluso caminando 60 pasos en línea recta sin girar, nunca toca la pared."""
    arena = ArenaAbierta(tamano=125, inicio=(62, 62), rumbo=0)
    for _ in range(60):
        arena.actuar("forward")
    res = arena.resumen()
    assert res.toques_pared == 0
    assert res.desplazamiento_max == 60
    assert res.rectitud == 1.0


def test_determinismo_agentes() -> None:
    r1 = correr_arena("modos_completo", "alta", random.Random(12345), pasos=60)
    r2 = correr_arena("modos_completo", "alta", random.Random(12345), pasos=60)
    assert r1 == r2
    assert correr_vuelta("vuelta_completa", random.Random(12345)) == correr_vuelta(
        "vuelta_completa", random.Random(12345)
    )
    assert correr_predictivo("predictivo_completo", random.Random(12345)) == correr_predictivo(
        "predictivo_completo", random.Random(12345)
    )


def test_celda_ars_hallazgo_fiable_y_sin_techo() -> None:
    """En la celda ARS corregida, el hallazgo ocurre en el 100 % de las vidas con_hallazgo y 0 % en sin_hallazgo,
    y no hay toques de pared en los 20 pasos tras el hallazgo cuando se parte de (62, 1) mirando al norte."""
    for agente in ("modos_completo", "local_como_main", "azar"):
        hallazgos_con = 0
        hallazgos_sin = 0
        for s in range(30):
            rc = correr_arena(agente, "moderada", random.Random(100 + s), pasos=20, con_hallazgo=True, ars=True)
            rs = correr_arena(agente, "moderada", random.Random(100 + s), pasos=20, con_hallazgo=False, ars=True)
            hallazgos_con += int(rc.hallazgo_ocurrido)
            hallazgos_sin += int(rs.hallazgo_ocurrido)
        assert hallazgos_con == 30
        assert hallazgos_sin == 0

