"""Fase 2, paso 0c (N1): ¿son idénticos dos resultados (de main y de la rama)? Solo lectura.

Compara dos JSON (o ``.json.gz``) de ``evaluar_minigrid.py`` o de ``laboratorio.py`` campo a campo, salvo los tiempos y
los metadatos de la ejecución (claves con «segundos», «ms_por», «tiempo», y ``fecha``, ``commit``, ``arbol_limpio``,
``versiones``, ``herramienta``). En MiniGrid, por tarea (``entornos``); en el laboratorio, por condición
(``condiciones``). Uso:

    compara_identico.py A.json B.json            # imprime «IDÉNTICO» o la primera diferencia de cada parte
"""

import gzip
import json
import os
import sys
from typing import Any, Dict, Optional

IGNORADAS = {"fecha", "commit", "arbol_limpio", "versiones", "herramienta"}


def leer(ruta: str) -> Any:
    if not os.path.exists(ruta) and os.path.exists(ruta + ".gz"):
        ruta += ".gz"
    if ruta.endswith(".gz"):
        with gzip.open(ruta, "rt", encoding="utf-8") as f:
            return json.load(f)
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def ignorada(k: str) -> bool:
    return k in IGNORADAS or "segundos" in k or "ms_por" in k or "tiempo" in k


def diferencia(a: Any, b: Any, ruta: str = "") -> Optional[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if ignorada(str(k)):
                continue
            if k not in a or k not in b:
                return f"{ruta}/{k}: falta en {'A' if k not in a else 'B'}"
            d = diferencia(a[k], b[k], f"{ruta}/{k}")
            if d:
                return d
        return None
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return f"{ruta}: longitud {len(a)} frente a {len(b)}"
        for i, (x, y) in enumerate(zip(a, b)):
            d = diferencia(x, y, f"{ruta}[{i}]")
            if d:
                return d
        return None
    return None if a == b else f"{ruta}: {str(a)[:80]} frente a {str(b)[:80]}"


def partes(d: Dict[str, Any]) -> Dict[str, Any]:
    if "entornos" in d:
        return {e["entorno"]: e for e in d["entornos"]}
    if "condiciones" in d:
        return dict(d["condiciones"])
    return {"todo": d}


def main() -> int:
    a, b = leer(sys.argv[1]), leer(sys.argv[2])
    pa, pb = partes(a), partes(b)
    distintas = 0
    for k in sorted(set(pa) | set(pb)):
        d = diferencia(pa.get(k), pb.get(k), k) if k in pa and k in pb else f"{k}: falta en un lado"
        print(f"{k}: {'IDÉNTICO' if d is None else 'DISTINTO · ' + d}")
        distintas += d is not None
    resto = diferencia({k: v for k, v in a.items() if k not in ("entornos", "condiciones")},
                       {k: v for k, v in b.items() if k not in ("entornos", "condiciones")}, "cabecera")
    if resto:
        print(f"cabecera: DISTINTO · {resto}")
    return 1 if distintas else 0


if __name__ == "__main__":
    sys.exit(main())
