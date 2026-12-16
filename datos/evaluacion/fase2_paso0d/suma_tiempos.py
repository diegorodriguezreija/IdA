"""Suma los t_segundos por vida de los JSON de unas carpetas (estimación del tiempo, DISENO.md, apartado 8).

Uso: suma_tiempos.py CARPETA [CARPETA ...]
"""

import glob
import gzip
import json
import os
import sys
from typing import Any, List


def leer(ruta: str) -> Any:
    abrir = gzip.open if ruta.endswith(".gz") else open
    with abrir(ruta, "rt", encoding="utf-8") as f:
        return json.load(f)


def tiempos(o: Any, acc: List[float]) -> None:
    if isinstance(o, dict):
        if isinstance(o.get("t_segundos"), (int, float)):
            acc.append(float(o["t_segundos"]))
        for v in o.values():
            tiempos(v, acc)
    elif isinstance(o, list):
        for v in o:
            tiempos(v, acc)


def main() -> None:
    for carpeta in sys.argv[1:]:
        for ruta in sorted(glob.glob(os.path.join(carpeta, "*.json*"))):
            try:
                datos = leer(ruta)
            except (OSError, ValueError):
                continue
            acc: List[float] = []
            tiempos(datos, acc)
            if acc:
                print(f"{os.path.basename(ruta):45s} n={len(acc):5d} suma={sum(acc) / 60:7.1f} min")


if __name__ == "__main__":
    main()
