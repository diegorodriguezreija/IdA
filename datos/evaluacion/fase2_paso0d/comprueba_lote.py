"""Fase 2, paso 0d: comprobaciones del lote de P3, P2a, identidades, P4 y P5. Solo lectura.

- Suma los latidos cortados de todos los resultados (claves ``latidos_cortados``, a cualquier profundidad).
- Compara cada resultado de la rama con el de ``main`` de la misma ejecución (``compara_identico.diferencia``).
- Compara la elección de la cámara (rama y ``main``) con la de ``rama2`` del 0c (código de ``main``).

Uso: comprueba_lote.py CARPETA_LOTE   (con subcarpetas ``rama`` y ``main``)
"""

import glob
import os
import sys
from typing import Any, Dict

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "fase2_paso0c"))
from compara_identico import diferencia, leer, partes  # noqa: E402

RAMA2 = os.path.join(AQUI, "..", "fase2_paso0c", "iteracion2", "rama2")


def cortados(x: Any) -> int:
    if isinstance(x, dict):
        return sum(int(v) if k == "latidos_cortados" and isinstance(v, (int, float)) else cortados(v) for k, v in x.items())
    if isinstance(x, list):
        return sum(cortados(v) for v in x)
    return 0


def compara(a: Dict[str, Any], b: Dict[str, Any]) -> str:
    pa, pb = partes(a), partes(b)
    malas = []
    for k in sorted(set(pa) | set(pb)):
        d = diferencia(pa.get(k), pb.get(k), k) if k in pa and k in pb else f"{k}: falta en un lado"
        if d:
            malas.append(d)
    return "IDÉNTICO" if not malas else f"DISTINTO ({len(malas)} de {len(set(pa) | set(pb))}) · " + " | ".join(malas)


def main() -> None:
    lote = sys.argv[1]
    total = 0
    for ruta in sorted(glob.glob(os.path.join(lote, "rama", "*.json*"))):
        nombre = os.path.basename(ruta)
        if nombre.endswith("_p2a.json.gz"):
            continue
        a = leer(ruta)
        otra = os.path.join(lote, "main", nombre)
        b = leer(otra) if os.path.exists(otra) else None
        c = cortados(a) + (cortados(b) if b is not None else 0)
        total += c
        print(f"{nombre.split('.')[0]}: cortados {c}; rama frente a main: {compara(a, b) if b is not None else 'falta main'}")
    for arbol in ("rama", "main"):
        for s in (31, 32):
            ruta = os.path.join(lote, arbol, f"cam_elec_ida_{s}.json.gz")
            ref = os.path.join(RAMA2, f"lab_camara_elec_ida_{s}.json.gz")
            if os.path.exists(ruta):
                print(f"cámara elección {arbol} {s} frente a rama2: {compara(leer(ruta), leer(ref))}")
    print(f"LATIDOS CORTADOS EN EL LOTE: {total}")


if __name__ == "__main__":
    main()
