"""Fase 3, paso 1 (encargo 43): las medidas de las firmas de la pradera (DISENO.md, C.2), iguales para IdA y para los
sintéticos. Solo leen el entorno: ``SondaPaso1`` envuelve ``env.step`` y apunta, por paso, el estado de antes y la
posición de después; ``medidas_vida`` calcula las firmas de una vida.

- «Nada con valor a la vista»: ni agua (río o vado) ni arbustos con bayas en la ventana (definición del mundo).
- Urgencia de una necesidad: u = (95 − nivel·100/9)/95, acotada a [0, 1] (la del impulso del Perfil). «Con necesidad»:
  u > 0,3.
- La distancia al agua es la del mapa (``env.dist_agua``), la del agua más cercana.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

CONFORT = 95.0
UMBRAL = 0.3
VENTANA_RADIO = 20     # pasos para el desplazamiento neto de (ii)b
MIN_PASOS_RADIO = 20   # pasos «sin nada a la vista» que necesita una vida para tener (ii)b


def urgencia(nivel: int) -> float:
    return max(0.0, min(1.0, (CONFORT - nivel * 100.0 / 9.0) / CONFORT))


class SondaPaso1:
    """Un registro por paso del entorno: [paso, acción, x, y, agua, comida, dormida, agua_vis, baya_vis, dist_agua,
    bebió, comió] con el estado de antes del paso, y la posición final aparte."""

    COLUMNAS = ("paso", "accion", "x", "y", "agua", "comida", "dormida", "agua_vis", "baya_vis", "dist_agua", "bebio",
                "comio")

    def __init__(self, mundo: Any) -> None:
        env = mundo.env
        self.env = env
        self.filas: List[List[Any]] = []
        orig = env.step

        def step(accion: str) -> Dict[str, Any]:
            x, y = env.pos
            antes = [env.paso, accion, x, y, env.agua, env.comida, int(env.dormido), int(env._hay_agua_en_ventana()),
                     int(env._hay_baya_en_ventana()), int(env.dist_agua[x][y])]
            res = orig(accion)
            self.filas.append(antes + [int(bool(res.get("bebio"))), int(bool(res.get("comio")))])
            return res

        env.step = step  # type: ignore[method-assign]

    def posiciones(self) -> List[tuple]:
        """La posición al empezar cada paso y la final."""
        return [(f[2], f[3]) for f in self.filas] + [tuple(self.env.pos)]


def _rangos(xs: List[float]) -> List[float]:
    orden = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(orden):
        j = i
        while j + 1 < len(orden) and xs[orden[j + 1]] == xs[orden[i]]:
            j += 1
        for k in range(i, j + 1):
            r[orden[k]] = (i + j) / 2.0 + 1.0
        i = j + 1
    return r


def spearman(xs: List[float], ys: List[float]) -> Optional[float]:
    if len(xs) < 3:
        return None
    rx, ry = _rangos(xs), _rangos(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry, strict=True))
    sx = sum((a - mx) ** 2 for a in rx) ** 0.5
    sy = sum((b - my) ** 2 for b in ry) ** 0.5
    if sx == 0.0 or sy == 0.0:
        return None
    return sxy / (sx * sy)


def medidas_vida(sonda: SondaPaso1, pasos_vida: int) -> Dict[str, Any]:
    F = [dict(zip(SondaPaso1.COLUMNAS, f, strict=True)) for f in sonda.filas]
    pos = sonda.posiciones()
    n = len(F)
    primer_trago = next((i for i, f in enumerate(F) if f["bebio"]), None)
    antes = range(n) if primer_trago is None else range(primer_trago)

    # (i)a: acercamiento a lo nuevo (agua a la vista, sed > 0,3, sin haber bebido, el agente se desplaza)
    movs = [i for i in antes if F[i]["agua_vis"] and not F[i]["dormida"] and urgencia(F[i]["agua"]) > UMBRAL
            and pos[i + 1] != pos[i]]
    acerca = None
    if movs:
        x1 = [sonda.env.dist_agua[pos[i + 1][0]][pos[i + 1][1]] for i in movs]
        acerca = sum(1 for i, d1 in zip(movs, x1, strict=True) if d1 < F[i]["dist_agua"]) / len(movs)
    # (i)c: latencia desde la primera vista del agua con sed hasta el primer trago (censurada al final)
    vista_sed = next((i for i in antes if F[i]["agua_vis"] and not F[i]["dormida"] and urgencia(F[i]["agua"]) > UMBRAL), None)
    latencia = None
    if vista_sed is not None:
        latencia = (primer_trago if primer_trago is not None else n) - vista_sed
    # (ii)a: «no hacer nada» sin nada con valor a la vista (despierta)
    nada = [i for i in range(n) if not F[i]["dormida"] and not F[i]["agua_vis"] and not F[i]["baya_vis"]]
    noop_nada = (sum(1 for i in nada if F[i]["accion"] == "noop") / len(nada)) if nada else None
    # (ii)b: radio según la urgencia
    radio = None
    cand = [i for i in nada if i + VENTANA_RADIO <= n]
    if len(cand) >= MIN_PASOS_RADIO:
        us = [max(urgencia(F[i]["agua"]), urgencia(F[i]["comida"])) for i in cand]
        ds = [abs(pos[i + VENTANA_RADIO][0] - pos[i][0]) + abs(pos[i + VENTANA_RADIO][1] - pos[i][1]) for i in cand]
        radio = spearman(us, [float(d) for d in ds])
    return {
        "pasos": pasos_vida,
        "acercamiento": acerca, "n_acercamiento": len(movs),
        "bebio": primer_trago is not None,
        "latencia_vista_sed_trago": latencia, "censurada": vista_sed is not None and primer_trago is None,
        "noop_sin_nada": noop_nada, "n_sin_nada": len(nada),
        "radio_urgencia": radio,
        "nunca_ve_agua": not any(f["agua_vis"] for f in F),
        "comio": any(f["comio"] for f in F),
    }
