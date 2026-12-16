"""Fase 2, paso 0c (N2, eficiencia): las aproximaciones a la meta en Dynamic-Obstacles-8x8, main frente a la rama, con
las trazas de ``traza_minigrid.py`` (la del paso 0b). Por eje: aproximaciones (con ruta mínima conocida), cuántas
llegan, mediana de pasos de las que llegan (la de 0b, ``xs[len(xs) // 2]``, y la estadística), mediana de la mínima,
vaivenes por aproximación y latidos cortados. Además, las causas de fin por árbol, para cotejarlas con
``evaluar_minigrid.py``. Uso:

    analiza_n2.py CARPETA_MAIN CARPETA_RAMA SALIDA.json
"""

import collections
import glob
import gzip
import json
import os
import statistics
import sys


def med0b(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else None


def resumen(carpeta):
    grupos = collections.defaultdict(list)
    causas = collections.Counter()
    cortados = episodios = 0
    for r in sorted(glob.glob(os.path.join(carpeta, "mg_MiniGrid-Dynamic-Obstacles-8x8-v0_*.json.gz"))):
        with gzip.open(r, "rt", encoding="utf-8") as f:
            tr = json.load(f)
        for ep in tr["episodios"]:
            episodios += 1
            cortados += ep["latidos_cortados"]
            causas[ep["causa_fin"] or "latidos agotados"] += 1
            for a in ep["aproximaciones"]:
                if a["clase"] == "meta" and a["minimo"] is not None:
                    grupos["fuera del eje" if a["fuera_del_eje"] else "en el eje"].append(a)
    res = {"episodios": episodios, "latidos_cortados": cortados, "causas_fin": dict(causas), "ejes": {}}
    for eje, xs in sorted(grupos.items()):
        lleg = [a for a in xs if a["pasos"] is not None]
        pasos = [a["pasos"] for a in lleg]
        vaiv = [a["vaivenes"] for a in xs]
        res["ejes"][eje] = {
            "n": len(xs), "llegan": len(lleg),
            "pasos_mediana_0b": med0b(pasos), "pasos_mediana": statistics.median(pasos) if pasos else None,
            "minimo_mediana_0b": med0b([a["minimo"] for a in lleg]),
            "pasos_p75": sorted(pasos)[int(0.75 * (len(pasos) - 1))] if pasos else None,
            "con_vaivenes": sum(1 for v in vaiv if v > 0), "vaivenes_media": round(statistics.mean(vaiv), 2) if vaiv else None,
            "vaivenes_mediana": statistics.median(vaiv) if vaiv else None, "vaivenes_max": max(vaiv, default=0),
        }
    return res


def main():
    out = {"main": resumen(sys.argv[1]), "rama": resumen(sys.argv[2])}
    out["puerta_eficiencia"] = {"umbral": 12, "rama_mediana_0b": out["rama"]["ejes"]["fuera del eje"]["pasos_mediana_0b"]}
    out["puerta_eficiencia"]["cumple"] = out["puerta_eficiencia"]["rama_mediana_0b"] <= 12
    with open(sys.argv[3], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
