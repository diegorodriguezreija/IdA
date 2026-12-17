"""Diagnóstico del paso 0b (parte 3): resumen de ``traza_crafter.py`` (aproximación al agua y al árbol, y 3b).

Uso: analiza_crafter.py CARPETA_TRAZAS SALIDA.json
"""
import collections
import glob
import gzip
import json
import os
import sys


def main():
    carpeta, salida = sys.argv[1], sys.argv[2]
    tramos, tres_b, eps = [], [], 0
    for r in sorted(glob.glob(os.path.join(carpeta, "cr_3*.json.gz"))):
        with gzip.open(r, "rt", encoding="utf-8") as f:
            tr = json.load(f)
        for ep in tr["episodios"]:
            eps += 1
            for t in ep["tramos"]:
                tramos.append(dict(t, semilla=tr["semilla"], episodio=ep["episodio"]))
            for nec, x in ep["sin_candidatos_tras_primera"].items():
                tres_b.append(dict(x, necesidad=nec, semilla=tr["semilla"], episodio=ep["episodio"]))
    res = {"episodios": eps, "por_objetivo": {}, "tramos_con_vaivenes_5_o_mas": [], "tres_b": tres_b}
    for obj in ("water", "tree"):
        xs = [t for t in tramos if t["objetivo"] == obj]
        ll = [t for t in xs if t["llega"]]
        exc = sorted(t["pasos"] - t["cota"] for t in ll)
        res["por_objetivo"][obj] = {
            "tramos": len(xs), "llegan": len(ll),
            "exceso_mediana": exc[len(exc) // 2] if exc else None,
            "exceso_p75": exc[int(0.75 * len(exc))] if exc else None,
            "llegan_en_la_cota_o_menos_de_2_mas": sum(1 for e in exc if e <= 2),
            "con_vaivenes_5_o_mas": sum(1 for t in xs if t["vaivenes"] >= 5),
        }
    res["tramos_con_vaivenes_5_o_mas"] = [t for t in tramos if t["vaivenes"] >= 5]
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res["por_objetivo"], ensure_ascii=False))
    for t in res["tramos_con_vaivenes_5_o_mas"]:
        print(t["semilla"], t["episodio"], t["objetivo"], t["pasos"], t["cota"], t["vaivenes"], t["motivos"])
    for x in tres_b:
        if x["sin_candidatos"]:
            print("3b", x)


if __name__ == "__main__":
    main()
