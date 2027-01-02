"""Encargo 103, análisis de desarrollo (semilla 31): la Proactiva con y sin la herencia de «efectos». No mide ninguna puerta.

    python sin_herencia.py

Puzles: 8 linajes, vidas 1-10, éxito en %. Dos cajas: 12 linajes, primera caja buena / abren alguna / exámenes."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any, Dict, List, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import medir_103 as M  # noqa: E402


def uno(arg: Tuple[str, bool, int]) -> List[Dict[str, Any]]:
    puerta, hereda, i = arg
    if not hereda:
        M.HEREDA["con"] = M.HEREDA["sin"]       # por eso cada tarea va en su proceso
    M.PUERTAS[puerta]["vidas"] = 10
    vidas: List[Dict[str, Any]] = M.linaje((puerta, "con", i))["vidas"]
    return vidas


if __name__ == "__main__":
    casos = [(f"ensayo_B_{p}", h, i) for p in M.PUZLES for h in (True, False) for i in range(1, 9)]
    casos += [("ensayo_G", h, i) for h in (True, False) for i in range(1, 13)]
    juntas: Dict[Tuple[str, bool], List[Dict[str, Any]]] = {}
    with ProcessPoolExecutor(3, max_tasks_per_child=1) as pool:
        for (puerta, hereda, _), v in zip(casos, pool.map(uno, casos), strict=True):
            juntas.setdefault((puerta, hereda), []).extend(v)
    for (puerta, hereda), v in juntas.items():
        e = [x for x in v if x.get("examen") == "normal"]
        print(puerta, "hereda" if hereda else "no hereda", f"{sum(bool(x['acierto']) for x in e)}/{sum(x['primera'] is not None for x in e)}/{len(e)}"
              if e else round(100 * sum(x["exito"] for x in v) / len(v), 1))
