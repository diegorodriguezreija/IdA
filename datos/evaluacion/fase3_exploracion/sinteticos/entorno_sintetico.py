"""Simuladores ligeros y sin techo para las tres firmas de exploración (fase 3).

No invocan a IdA ni modifican ``ida/``. Cada entorno es determinista dado su ``random.Random``.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple

Pos = Tuple[int, int]
DIRS: Tuple[Pos, ...] = ((1, 0), (0, 1), (-1, 0), (0, -1))


def manhattan(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


@dataclass
class ResultadoArena:
    """Medidas de una vida en la arena abierta sin techo (Celda M o Celda ARS)."""

    desplazamiento_max: int
    desplazamiento_final: int
    pasos_avance: int
    giros: int
    casillas_distintas: int
    toques_pared: int
    hallazgo_ocurrido: bool = False
    hallazgo_en: int | None = None

    @property
    def rectitud(self) -> float:
        return self.desplazamiento_final / max(1, self.pasos_avance)

    @property
    def cobertura(self) -> float:
        return self.casillas_distintas / max(1, self.pasos_avance)

    @property
    def tasa_giros(self) -> float:
        total = max(1, self.pasos_avance + self.giros)
        return self.giros / total


@dataclass
class ArenaAbierta:
    """Arena cuadrada de tamaño ``tamano`` (125 por defecto) con inicio en el centro.

    Con ``tamano = 125`` y ``pasos = 60``, la pared más cercana está a 61 casillas > 60 pasos,
    por lo que es matemáticamente imposible alcanzar el techo geométrico en ninguna condición.
    """

    tamano: int = 125
    inicio: Pos = (62, 62)
    pos: Pos = (62, 62)
    rumbo: int = 3
    visitadas: Set[Pos] = field(default_factory=set)
    ultima_visita: Dict[Pos, int] = field(default_factory=dict)
    paso: int = 0
    pasos_avance: int = 0
    giros: int = 0
    desplazamiento_max: int = 0
    toques_pared: int = 0

    def __post_init__(self) -> None:
        self.pos = self.inicio
        self.visitadas = {self.inicio}
        self.ultima_visita = {self.inicio: 0}

    def actuar(self, accion: str) -> None:
        """Ejecuta ``left``, ``right`` o ``forward`` (igual que MiniGrid)."""
        self.paso += 1
        if accion == "left":
            self.rumbo = (self.rumbo - 1) % 4
            self.giros += 1
            return
        if accion == "right":
            self.rumbo = (self.rumbo + 1) % 4
            self.giros += 1
            return
        if accion == "forward":
            dx, dy = DIRS[self.rumbo]
            nx, ny = self.pos[0] + dx, self.pos[1] + dy
            if 1 <= nx < self.tamano - 1 and 1 <= ny < self.tamano - 1:
                self.pos = (nx, ny)
                self.pasos_avance += 1
                self.visitadas.add(self.pos)
                self.ultima_visita[self.pos] = self.paso
                self.desplazamiento_max = max(self.desplazamiento_max, manhattan(self.inicio, self.pos))
            else:
                self.toques_pared += 1

    def resumen(self) -> ResultadoArena:
        return ResultadoArena(
            desplazamiento_max=self.desplazamiento_max,
            desplazamiento_final=manhattan(self.inicio, self.pos),
            pasos_avance=self.pasos_avance,
            giros=self.giros,
            casillas_distintas=len(self.visitadas),
            toques_pared=self.toques_pared,
        )


@dataclass
class EscenarioVuelta:
    """Escenario mínimo para la firma 2 (vuelta a casa con distractor y demora > 150 latidos).

    El organismo conoce una fuente de necesidad ``I`` (``pos_i``, vista hace ``demora`` latidos)
    y se encuentra junto a un distractor de otra necesidad ``J`` (``pos_j`` a la vista).
    """

    pos_inicio: Pos = (20, 20)
    pos_i: Pos = (5, 20)
    pos_j: Pos = (21, 20)
    demora_latidos: int = 180
    pasos_max: int = 40


@dataclass
class EscenarioPredictivo:
    """Escenario mínimo para la firma 3 (rasgo predictivo ``C`` frente a control ``C'``).

    En ``n_exposiciones`` episodios previos, ``C`` linda con el recurso ``R`` con probabilidad
    ``p_c`` (0,85) y ``C'`` con probabilidad ``p_control`` (0,10). En la prueba, el organismo
    elige entre acercarse a ``C`` o a ``C'`` sin ver ``R``.
    """

    n_exposiciones: int = 20
    p_c: float = 0.85
    p_control: float = 0.10

    def generar_exposiciones(self, rng: random.Random) -> List[Tuple[str, bool]]:
        muestras: List[Tuple[str, bool]] = []
        for _ in range(self.n_exposiciones):
            muestras.append(("C", rng.random() < self.p_c))
            muestras.append(("C_ctrl", rng.random() < self.p_control))
        rng.shuffle(muestras)
        return muestras
