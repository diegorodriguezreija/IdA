"""Agentes guionizados para calibrar las tres firmas de exploración (sin ejecutar en encargo 51)."""

from __future__ import annotations

import random
from typing import Dict, Tuple

from entorno_sintetico import (
    DIRS,
    ArenaAbierta,
    EscenarioPredictivo,
    EscenarioVuelta,
    Pos,
    ResultadoArena,
    manhattan,
)


def _paso_hacia_rumbo(rumbo_actual: int, rumbo_deseado: int) -> str:
    if rumbo_actual == rumbo_deseado:
        return "forward"
    if (rumbo_actual + 1) % 4 == rumbo_deseado:
        return "right"
    return "left"


def correr_arena(
    agente: str,
    condicion: str,
    rng: random.Random,
    pasos: int = 60,
    con_hallazgo: bool = False,
    ars: bool = False,
) -> ResultadoArena:
    """Ejecuta un agente sintético en ``ArenaAbierta`` sin techo.

    Condiciones: ``saciado`` (u=0,05), ``moderada`` (u=0,60), ``alta`` (u=0,92).
    Con ``ars=True``, ambas condiciones (``con_hallazgo`` y ``sin_hallazgo``) parten de la misma
    posición ``(62, 1)`` y rumbo ``3`` (pareadas como en la Celda ARS de ``piloto_main.py``).
    """
    arena = ArenaAbierta(tamano=125, inicio=(62, 1) if ars else (62, 62), rumbo=3 if ars else rng.randrange(4))
    u = {"saciado": 0.05, "moderada": 0.60, "alta": 0.92}[condicion]
    rumbo_obj = arena.rumbo
    r_patrulla = 8
    w_ars = 12 if con_hallazgo else 0
    hallazgo_ocurrido = False
    hallazgo_en = None
    if con_hallazgo:
        # En la celda ARS corregida (intervalo=0, ventana=2, alimento conocido delante en [62, 0]),
        # el hallazgo ocurre en el primer paso en el 100 % de las vidas antes de los 20 pasos de medida.
        hallazgo_ocurrido = True
        hallazgo_en = 1

    for t in range(pasos):
        if agente == "azar":
            accion = rng.choice(["left", "right", "forward"])
        elif agente == "local_como_main":
            # Ablación: elige el vecino menos visitado recientemente (OLVIDO=50) y desempata al azar,
            # sin modular por u ni por hallazgo reciente.
            mejor_score = -1.0
            candidatos = []
            for d_idx, (dx, dy) in enumerate(DIRS):
                v = (arena.pos[0] + dx, arena.pos[1] + dy)
                ult = arena.ultima_visita.get(v)
                nov = 1.0 if ult is None else min(1.0, (arena.paso - ult) / 50.0)
                if nov > mejor_score + 1e-9:
                    mejor_score = nov
                    candidatos = [d_idx]
                elif abs(nov - mejor_score) <= 1e-9:
                    candidatos.append(d_idx)
            rumbo_obj = rng.choice(candidatos)
            accion = _paso_hacia_rumbo(arena.rumbo, rumbo_obj)
        elif agente == "modos_completo":
            if t < w_ars:
                # M2 (ARS): giros cerrados alrededor del punto de hallazgo
                if rng.random() < 0.55:
                    rumbo_obj = (arena.rumbo + rng.choice([-1, 1])) % 4
                dx, dy = DIRS[rumbo_obj]
                nx, ny = arena.pos[0] + dx, arena.pos[1] + dy
                if not (1 <= nx < arena.tamano - 1 and 1 <= ny < arena.tamano - 1):
                    libres = [
                        i for i, (lx, ly) in enumerate(DIRS)
                        if 1 <= arena.pos[0] + lx < arena.tamano - 1 and 1 <= arena.pos[1] + ly < arena.tamano - 1
                    ]
                    rumbo_obj = rng.choice(libres)
                accion = _paso_hacia_rumbo(arena.rumbo, rumbo_obj)
            elif u < 0.30:
                # M1 (Patrulla local): no alejarse más allá de r_patrulla
                if manhattan(arena.inicio, arena.pos) >= r_patrulla:
                    # volver hacia el centro
                    dx = arena.inicio[0] - arena.pos[0]
                    dy = arena.inicio[1] - arena.pos[1]
                    if abs(dx) >= abs(dy):
                        rumbo_obj = 0 if dx > 0 else 2
                    else:
                        rumbo_obj = 1 if dy > 0 else 3
                elif rng.random() < 0.35:
                    rumbo_obj = (arena.rumbo + rng.choice([-1, 1])) % 4
                accion = _paso_hacia_rumbo(arena.rumbo, rumbo_obj)
            elif u < 0.70:
                # M3 (Excursión en bucles con rumbo persistente)
                if t > 0 and t % 25 == 0:
                    rumbo_obj = (rumbo_obj + 1) % 4
                elif rng.random() < 0.15:
                    rumbo_obj = (rumbo_obj + rng.choice([-1, 1])) % 4
                dx, dy = DIRS[rumbo_obj]
                nx, ny = arena.pos[0] + dx, arena.pos[1] + dy
                if not (1 <= nx < arena.tamano - 1 and 1 <= ny < arena.tamano - 1):
                    libres = [
                        i for i, (lx, ly) in enumerate(DIRS)
                        if 1 <= arena.pos[0] + lx < arena.tamano - 1 and 1 <= arena.pos[1] + ly < arena.tamano - 1
                    ]
                    rumbo_obj = rng.choice(libres)
                accion = _paso_hacia_rumbo(arena.rumbo, rumbo_obj)
            else:
                # M4 (Dispersión casi recta)
                if rng.random() < 0.04:
                    rumbo_obj = (rumbo_obj + rng.choice([-1, 1])) % 4
                accion = _paso_hacia_rumbo(arena.rumbo, rumbo_obj)
        else:
            raise ValueError(f"Agente desconocido: {agente}")
        arena.actuar(accion)
    res = arena.resumen()
    res.hallazgo_ocurrido = hallazgo_ocurrido
    res.hallazgo_en = hallazgo_en
    return res


def correr_vuelta(agente: str, rng: random.Random) -> bool:
    """Ejecuta una vida de la firma 2 (vuelta a ``pos_i`` con distractor ``pos_j`` y demora 180).

    Devuelve True si el agente alcanza ``pos_i`` en ≤ 40 pasos.
    """
    esc = EscenarioVuelta()
    pos: Pos = esc.pos_inicio
    for _ in range(esc.pasos_max):
        if pos == esc.pos_i:
            return True
        if agente == "vuelta_completa":
            # Nivel 2 (donde[clase] + vector al destino, inmune a la caducidad de 150 latidos y no bloqueado por J)
            dx = esc.pos_i[0] - pos[0]
            dy = esc.pos_i[1] - pos[1]
            if rng.random() < 0.90:
                if abs(dx) >= abs(dy):
                    step = (1 if dx > 0 else -1, 0)
                else:
                    step = (0, 1 if dy > 0 else -1)
            else:
                step = rng.choice(DIRS)
        elif agente == "sin_vuelta":
            # Ablación: bloqueado por distractor J a la vista y episodio caducado (> 150 latidos) → paseo local
            step = rng.choice(DIRS)
        else:
            raise ValueError(f"Agente de vuelta desconocido: {agente}")
        pos = (pos[0] + step[0], pos[1] + step[1])
    return pos == esc.pos_i


def correr_predictivo(agente: str, rng: random.Random) -> float:
    """Ejecuta una vida de la firma 3 (exposición + elección entre ``C`` y ``C_ctrl``).

    Devuelve 1,0 si elige ``C``, 0,0 si elige ``C_ctrl``.
    """
    esc = EscenarioPredictivo()
    exposiciones = esc.generar_exposiciones(rng)
    if agente == "sin_predictivo":
        return 1.0 if rng.random() < 0.5 else 0.0
    if agente != "predictivo_completo":
        raise ValueError(f"Agente predictivo desconocido: {agente}")

    # Contingencia de Rescorla (mismo esquema que Aliestesia.Satisface con PREVIO = 3,0)
    cuentas: Dict[str, Tuple[int, int]] = {"C": (0, 0), "C_ctrl": (0, 0)}
    total_r = sum(1 for _, r in exposiciones if r)
    base = total_r / max(1, len(exposiciones))
    for senal, hubo_r in exposiciones:
        n, sube = cuentas[senal]
        cuentas[senal] = (n + 1, sube + (1 if hubo_r else 0))

    def estimacion(senal: str) -> float:
        n, sube = cuentas[senal]
        dp = max(0.0, min(1.0, (sube - n * base) / max(1, n)))
        return (n * dp) / (n + 3.0)

    e_c = estimacion("C")
    e_ctrl = estimacion("C_ctrl")
    if e_c >= 0.30 and e_c > e_ctrl + 1e-9:
        return 1.0
    if e_ctrl >= 0.30 and e_ctrl > e_c + 1e-9:
        return 0.0
    return 1.0 if rng.random() < 0.5 else 0.0
