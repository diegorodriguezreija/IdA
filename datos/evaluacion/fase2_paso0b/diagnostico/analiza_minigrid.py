"""Diagnóstico del paso 0b (parte 3a): resumen de ``traza_minigrid.py``. Por tarea, clase y eje: aproximaciones con ruta
mínima conocida, cuántas llegan, mediana de pasos frente a la mínima, exceso, vaivenes y si el mapa era dinámico.

Uso: analiza_minigrid.py CARPETA_TRAZAS SALIDA.json
"""
import collections
import glob
import gzip
import json
import os
import sys


def med(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else None


def main():
    carpeta, salida = sys.argv[1], sys.argv[2]
    g = collections.defaultdict(list)
    vidas = collections.defaultdict(lambda: {"episodios": 0, "vaivenes": 0, "dinamico": 0, "cortados": 0})
    for r in sorted(glob.glob(os.path.join(carpeta, "mg_MiniGrid-*.json.gz"))):
        with gzip.open(r, "rt", encoding="utf-8") as f:
            tr = json.load(f)
        for ep in tr["episodios"]:
            v = vidas[tr["entorno"]]
            v["episodios"] += 1
            v["vaivenes"] += ep["vaivenes_vida"]
            v["dinamico"] += bool(ep["dinamico_final"])
            v["cortados"] += ep["latidos_cortados"]
            for a in ep["aproximaciones"]:
                if a["minimo"] is None:
                    continue
                g[(tr["entorno"], a["clase"], "fuera del eje" if a["fuera_del_eje"] else "en el eje")].append(a)
    res = {"vidas": vidas, "aproximaciones": {}}
    for (ent, clase, eje), xs in sorted(g.items()):
        lleg = [a for a in xs if a["pasos"] is not None]
        res["aproximaciones"][f"{ent} | {clase} | {eje}"] = {
            "n": len(xs), "llegan": len(lleg),
            "pasos_mediana": med([a["pasos"] for a in lleg]), "minimo_mediana": med([a["minimo"] for a in lleg]),
            "exceso_mediana": med([a["pasos"] - a["minimo"] for a in lleg]),
            "cociente_mediana": med([round(a["pasos"] / a["minimo"], 2) for a in lleg if a["minimo"]]),
            "con_vaivenes": sum(1 for a in xs if a["vaivenes"] > 0), "vaivenes_max": max((a["vaivenes"] for a in xs), default=0),
            "dinamico": sum(1 for a in xs if a["dinamico"]),
        }
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for k, v in vidas.items():
        print(k, dict(v))
    for k, v in res["aproximaciones"].items():
        print(k, v)


if __name__ == "__main__":
    main()
