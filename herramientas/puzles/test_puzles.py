"""Pruebas pequeñas de los puzles (encargo 102): ``python -m pytest -q herramientas/puzles``. Usan semillas distintas de
las de medida (102000 a 102199)."""

from __future__ import annotations

import random

import gymnasium
import pytest

from herramientas.puzles import IDS
from herramientas.puzles.entornos import LIMITES
from herramientas.puzles.medir import resolver_semilla
from herramientas.puzles.resolvedor import Modelo
from ida.mundos.minigrid import MundoMiniGrid

SEMILLAS = range(5)


@pytest.mark.parametrize("entorno", IDS)
def test_solucion_mision_y_estructura(entorno: str) -> None:
    """El plan del resolvedor cumple la misión en ``MundoMiniGrid`` con el contrato 2, y hace falta lo que el puzle dice."""
    mundo = MundoMiniGrid(entorno=entorno, contrato=2)
    for semilla in SEMILLAS:
        fila = resolver_semilla(mundo, entorno, semilla)
        assert fila["repetido"] and fila["mision_reconocida"] and fila["necesarias"] and fila["sobran"], fila
        assert fila["pasos"] <= LIMITES[entorno]
        if "MetaALaVista" in entorno:
            assert fila["a_la_vista"]
        if "EscuelaCaja" in entorno:
            assert not fila["a_la_vista"]
    mundo.cerrar()


@pytest.mark.parametrize("entorno", IDS)
def test_modelo_igual_que_minigrid(entorno: str) -> None:
    """En un paseo al azar, el modelo del resolvedor predice el estado que deja MiniGrid en cada paso."""
    env = gymnasium.make(entorno, disable_env_checker=True, max_pasos=5000).unwrapped
    for semilla in SEMILLAS:
        env.reset(seed=semilla)
        rng = random.Random(semilla)
        for _ in range(400):
            modelo = Modelo(env)
            accion = rng.choice((0, 1, 2, 2, 3, 4, 5))
            delante = env.grid.get(*env.front_pos)
            if accion == 5 and delante is not None and delante.type == "door" and delante.is_open:
                continue       # cerrar una puerta abierta: fuera del modelo a propósito
            previsto = {a: (e, meta) for a, e, meta in modelo.sucesores(modelo.inicial)}.get(accion, (modelo.inicial, False))
            _, _, terminado, _, _ = env.step(accion)
            assert (Modelo(env).inicial, terminado) == previsto
            if terminado:
                break


def test_misma_semilla_mismo_mapa_y_dos_espejos() -> None:
    for entorno in IDS:
        env = gymnasium.make(f"herramientas.puzles:{entorno}", disable_env_checker=True).unwrapped
        mapas = []
        for semilla in (1, 1, 2, 3, 4, 5, 6, 7, 8):
            env.reset(seed=semilla)
            mapas.append((env.pprint_grid(), env.espejo))
        assert mapas[0] == mapas[1] and len(set(mapas)) > 2
        assert {e for _, e in mapas} == {True, False}
