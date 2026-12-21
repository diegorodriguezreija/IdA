"""Fase 3, paso 1b (encargo 47), A.3: DoorKey-5x5 y Unlock sin manual, rama frente a main, con los episodios de D.5
del encargo 44 (pareados por semilla de episodio). Diferencia de éxito con IC 95 % por bootstrap pareado estratificado
por semilla (10 000 réplicas, semilla 42), McNemar exacto, y qué cara actuó en los discordantes (``alimentarse · MOVER``
solo lo produce la cara i; ``main`` no lo tiene nunca).

Uso (desde la raíz): python datos/evaluacion/fase3_paso1b/a3/minigrid_pares.py [<rama> <main> <fichero> <salida.json>]
Por defecto, los datos de D.5 (``minigrid_n2_sinmanual``).
"""
import json
import os
import random
import sys
from collections import Counter
from math import comb

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from datos_json import leer_json  # noqa: E402

D5 = os.path.join(RAIZ, "datos", "evaluacion", "fase3_paso1", "d5")
ENTORNOS = ("MiniGrid-DoorKey-5x5-v0", "MiniGrid-Unlock-v0")


def bootstrap(pares, reps=10000, semilla=42):
    rng = random.Random(semilla)
    n = sum(len(v) for v in pares.values())
    out = []
    for _ in range(reps):
        t = 0
        for v in pares.values():
            for _ in v:
                a, b = rng.choice(v)
                t += a - b
        out.append(100.0 * t / n)
    out.sort()
    return [out[int(0.025 * reps)], out[int(0.975 * reps) - 1]]


def mcnemar(b10, b01):
    n = b10 + b01
    return min(1.0, 2 * sum(comb(n, k) for k in range(0, min(b10, b01) + 1)) / 2 ** n) if n else 1.0


def analizar(dir_r, dir_m, fichero, semillas=(31, 32)):
    res = {}
    for ent in ENTORNOS:
        pares, grupos = {}, Counter()
        for s in semillas:
            R = leer_json(os.path.join(dir_r, f"{fichero}_{s}.json.gz"))
            M = leer_json(os.path.join(dir_m, f"{fichero}_{s}.json.gz"))
            r = [e for e in R["entornos"] if e["entorno"] == ent]
            m = [e for e in M["entornos"] if e["entorno"] == ent]
            if not r:
                continue
            ps = []
            for a, b in zip(r[0]["por_episodio"], m[0]["por_episodio"], strict=True):
                assert a["semilla"] == b["semilla"]
                ps.append((int(a["exito"]), int(b["exito"])))
                ident = a["acciones"] == b["acciones"] and a["pasos"] == b["pasos"]
                cara_i = a["acciones"].get("alimentarse · MOVER", 0) > 0
                grupos[("rama " + ("éxito" if a["exito"] else "fallo") + ", main " + ("éxito" if b["exito"] else "fallo"),
                        "idéntico" if ident else ("con cara i" if cara_i else "sin cara i"))] += 1
            pares[s] = ps
        todos = [p for v in pares.values() for p in v]
        if not todos:
            continue
        b10 = sum(1 for a, b in todos if a > b)
        b01 = sum(1 for a, b in todos if a < b)
        res[ent] = {"episodios": len(todos), "exito_rama": sum(a for a, _ in todos), "exito_main": sum(b for _, b in todos),
                    "diferencia_puntos": round(100.0 * (b10 - b01) / len(todos), 2), "ic95": bootstrap(pares),
                    "discordantes_rama_si_main_no": b10, "discordantes_rama_no_main_si": b01,
                    "mcnemar_p": round(mcnemar(b10, b01), 4),
                    "grupos": {f"{k[0]} | {k[1]}": v for k, v in sorted(grupos.items())}}
    return res


if __name__ == "__main__":
    if len(sys.argv) > 1:
        r = analizar(sys.argv[1], sys.argv[2], sys.argv[3], tuple(int(x) for x in sys.argv[5].split(",")) if len(sys.argv) > 5 else (31, 32))
        salida = sys.argv[4]
    else:
        r = analizar(os.path.join(D5, "rama"), os.path.join(D5, "main"), "minigrid_n2_sinmanual")
        salida = os.path.join(os.path.dirname(os.path.abspath(__file__)), "minigrid_pares.json")
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
    print(json.dumps(r, ensure_ascii=False, indent=1))
