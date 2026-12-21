"""Agente de techo para ajedrez: previsión perfecta a 1 jugada sobre los rasgos del adaptador.

Respeta la regla 10: NO importa ``chess`` fuera de ``ida/mundos/ajedrez/``.
Solo usa ``MundoAjedrez`` y los rasgos ``nutritivo`` y ``peligro`` que entrega ``observar()``.
"""

from __future__ import annotations

import random
from typing import Any, Dict, List, Tuple

from ida.mundos.ajedrez import MundoAjedrez
from ida.nucleo.mundo import Observacion
from ida.nucleo.vocabulario import Verbo


class AgentePrevisionAjedrez:
    """Elige en cada turno la jugada legal con mayor valor neto inmediato (``nutritivo - peligro``)."""

    def __init__(self, semilla: int = 0) -> None:
        self.rng = random.Random(semilla)

    def decidir(self, obs: Observacion) -> str:
        candidatas: List[Tuple[float, str]] = []
        for e in obs.entidades:
            if e.rasgos.get("lugar", 0.0) < 0.5:
                continue
            nutr = float(e.rasgos.get("nutritivo", 0.0))
            pelig = float(e.rasgos.get("peligro", 0.0))
            candidatas.append((nutr - pelig, e.id))
        if not candidatas:
            return ""
        mejor = max(v for v, _ in candidatas)
        mejores = [cid for v, cid in candidatas if abs(v - mejor) <= 1e-9]
        return self.rng.choice(mejores)


def ejecutar_partida_ajedrez(
    semilla: int,
    dificultad: int = 2,
    apertura: int = 4,
    max_jugadas: int = 150,
) -> Dict[str, Any]:
    """Ejecuta una partida completa del techo contra ``RivalLocal(dificultad)``."""
    mundo = MundoAjedrez(dificultad=dificultad, apertura=apertura, semilla=semilla)
    mundo.reiniciar(semilla)
    agente = AgentePrevisionAjedrez(semilla=semilla)
    jugadas = 0
    while not mundo.terminado() and jugadas < max_jugadas:
        obs = mundo.observar()
        jugada = agente.decidir(obs)
        if not jugada:
            break
        mundo.ejecutar(Verbo.MOVER, jugada, {})
        jugadas += 1
    p = mundo.puntuacion()
    return {
        "semilla": semilla,
        "dificultad": dificultad,
        "apertura": apertura,
        "resultado": p["resultado"],
        "jugadas": int(p["jugadas"]),
        "material": list(p["material"]),
    }
