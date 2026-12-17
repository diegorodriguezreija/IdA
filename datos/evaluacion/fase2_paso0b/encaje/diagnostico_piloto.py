"""Diagnóstico complementario del piloto del ajuste de encaje (fase 2, paso 0b; diseño, «Ajuste de encaje»): por mundo y
nivel, la latencia de recogida por posición cebada (laboratorio), los anulados por número de ensayo previo y los latidos
de la muestra en los ensayos anulados (cámara), y p90 con y sin los anulados. Solo lee los ficheros del piloto.

Uso: python diagnostico_piloto.py <carpeta_piloto> <salida.json>
"""
import glob
import gzip
import json
import math
import statistics
import sys
from collections import defaultdict
from typing import Any, Dict, List

DL = {"camara": 24, "minigrid": 48}


def leer(ruta: str) -> Dict[str, Any]:
    with (gzip.open(ruta, "rt", encoding="utf-8") if ruta.endswith(".gz") else open(ruta, encoding="utf-8")) as f:
        return dict(json.load(f))


def p90(xs: List[float]) -> float:
    s = sorted(xs)
    return s[math.ceil(0.9 * len(s)) - 1] if s else float("inf")


def main() -> None:
    carpeta, salida = sys.argv[1], sys.argv[2]
    res: Dict[str, Any] = {}
    for mundo in ("camara", "minigrid"):
        for nivel in (50, 35, 20):
            rutas = sorted(glob.glob(f"{carpeta}/piloto_{mundo}_{nivel}_*.json*"))
            if not rutas:
                continue
            lat_pos: Dict[int, List[float]] = defaultdict(list)
            an_pos: Dict[int, int] = defaultdict(int)
            an_ensayo: Dict[int, int] = defaultdict(int)
            todas: List[float] = []
            lat_an = 0
            prim_an: Dict[str, int] = defaultdict(int)
            for r in rutas:
                for v in leer(r)["vidas_filas"]:
                    for e in v["ensayos"]:
                        p = int(e["cebadas"][0])
                        if e["recogidas"]:
                            x = float(e["recogidas"][0]["latencia"]) + 1.0
                            lat_pos[p].append(x)
                            todas.append(x)
                        else:
                            an_pos[p] += 1
                            an_ensayo[int(e["ensayo"])] += 1
                            todas.append(float("inf"))
                            for k, n in (e.get("latidos_muestra") or {}).get("primitiva", {}).items():
                                prim_an[k] += int(n)
                                lat_an += int(n)
            res.setdefault(mundo, {})[str(nivel)] = {
                "D_L": DL[mundo],
                "p90_con_anulados_infinitos": p90(todas) if p90(todas) != float("inf") else None,
                "p90_solo_recogidas": p90([x for x in todas if x != float("inf")]),
                "anulados_por_ensayo_previo": [an_ensayo.get(i, 0) for i in range(1, 9)],
                "por_posicion": {str(p): {"recogidas": len(lat_pos[p]), "anulados": an_pos[p],
                                          "mediana": statistics.median(lat_pos[p]) if lat_pos[p] else None}
                                 for p in range(9)},
                "latidos_de_muestra_en_anulados": lat_an,
                "primitivas_en_anulados": dict(prim_an),
            }
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main()
