"""V1: compara la Crafter Score de dos grupos de semillas sin emparejar (p. ej. desarrollo 31+32 frente a validación 41+42).

Junta los episodios de cada grupo, calcula la Score conjunta (media geométrica de 1 + tasa de éxito de los 22 logros, en %)
y un IC 95 % por bootstrap de episodios, estratificado por semilla (cada réplica remuestrea dentro de cada JSON).
La diferencia (B − A) lleva su propio IC por bootstrap independiente de los dos grupos.

Uso:
    python comparar_grupos.py --a datos/evaluacion/v52_31.json datos/evaluacion/v52_32.json \
                              --b datos/evaluacion/v52_41.json datos/evaluacion/v52_42.json [--replicas 2000]
"""

import argparse
import math
import os
import random
import sys
from typing import Any, Dict, List
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import leer_json  # noqa: E402

LOGROS = [
    "collect_coal", "collect_diamond", "collect_drink", "collect_iron", "collect_sapling", "collect_stone",
    "collect_wood", "defeat_skeleton", "defeat_zombie", "eat_cow", "eat_plant", "make_iron_pickaxe",
    "make_iron_sword", "make_stone_pickaxe", "make_stone_sword", "make_wood_pickaxe", "make_wood_sword",
    "place_furnace", "place_plant", "place_stone", "place_table", "wake_up",
]


def _score(episodios: List[List[str]]) -> float:
    n = len(episodios)
    if n == 0:
        return 0.0
    cuenta = {k: 0 for k in LOGROS}
    for logros in episodios:
        for k in set(logros):
            if k in cuenta:
                cuenta[k] += 1
    tasas = [100.0 * cuenta[k] / n for k in LOGROS]
    return math.exp(sum(math.log(1.0 + t) for t in tasas) / len(tasas)) - 1.0


def _cargar(rutas: List[str]) -> List[List[List[str]]]:
    grupos = []
    for r in rutas:
        d: Dict[str, Any] = leer_json(r)
        if d.get("contabilidad", "latidos") != "entorno":
            raise SystemExit(f"PARA: {r} no usa la contabilidad por pasos del entorno")
        grupos.append([list(e.get("logros", [])) for e in d["por_episodio"]])
    return grupos


def _remuestrear(estratos: List[List[List[str]]], rng: random.Random) -> List[List[str]]:
    out: List[List[str]] = []
    for eps in estratos:
        out.extend(rng.choice(eps) for _ in range(len(eps)))
    return out


def _ic(xs: List[float]) -> str:
    xs = sorted(xs)
    return f"[{xs[int(0.025 * len(xs))]:.2f}; {xs[int(0.975 * len(xs)) - 1]:.2f}]"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--a", nargs="+", required=True, help="JSON del grupo A (desarrollo)")
    p.add_argument("--b", nargs="+", required=True, help="JSON del grupo B (validación)")
    p.add_argument("--replicas", type=int, default=2000)
    p.add_argument("--semilla", type=int, default=12345)
    a = p.parse_args()
    ga, gb = _cargar(a.a), _cargar(a.b)
    sa = _score([e for g in ga for e in g])
    sb = _score([e for g in gb for e in g])
    rng = random.Random(a.semilla)
    ra, rb, rd = [], [], []
    for _ in range(a.replicas):
        x, y = _score(_remuestrear(ga, rng)), _score(_remuestrear(gb, rng))
        ra.append(x)
        rb.append(y)
        rd.append(y - x)
    print(f"Grupo A ({len(a.a)} semillas, {sum(map(len, ga))} episodios): Score {sa:.2f} % IC 95 % {_ic(ra)}")
    print(f"Grupo B ({len(a.b)} semillas, {sum(map(len, gb))} episodios): Score {sb:.2f} % IC 95 % {_ic(rb)}")
    print(f"Diferencia B − A: {sb - sa:+.2f} puntos, IC 95 % {_ic(rd)}")


if __name__ == "__main__":
    main()
