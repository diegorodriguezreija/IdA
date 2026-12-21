"""Fase 3, paso 1b (encargo 47), A.4: por qué suben las muertes por sed y por hambre en Crafter (datos de D.5 del encargo 44).

Solo lee los datos guardados (``datos/evaluacion/fase3_paso1/d5/{rama,main}/crafter_3{1,2,3}.json.gz``). Los episodios no
están pareados (el presupuesto es de pasos del entorno). Prueba exacta de Fisher por causa, y comparación de las vidas que
mueren de cada necesidad: pasos, idas a agua o vaca recordadas (con consumo) y búsquedas abiertas al final.

Uso (desde la raíz): python datos/evaluacion/fase3_paso1b/a4/crafter_muertes.py <salida.json>
"""
import json
import os
import statistics
import sys
from math import comb

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from datos_json import leer_json  # noqa: E402

D5 = os.path.join(RAIZ, "datos", "evaluacion", "fase3_paso1", "d5")
FUENTE = {"sed": "agua", "hambre": "vaca"}


def fisher(a, n1, b, n2):
    """p bilateral exacta de Fisher para a/n1 frente a b/n2."""
    k, n = a + b, n1 + n2

    def p(x):
        return comb(n1, x) * comb(n2, k - x) / comb(n, k)
    obs = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, k - n2), min(k, n1) + 1) if p(x) <= obs * (1 + 1e-9)))


def cargar(version):
    eps = []
    for s in (31, 32, 33):
        for e in leer_json(os.path.join(D5, version, f"crafter_{s}.json.gz"))["por_episodio"]:
            e["semilla"] = s
            eps.append(e)
    return eps


def resumen_muertes(eps, causa):
    m = [e for e in eps if e["causa_muerte"] == causa]
    f = FUENTE[causa]
    idas = [e["diagnosticos"]["idas_recordadas"].get(f, {}) for e in m]
    rec = [e["diagnosticos"]["recorrido"][causa] for e in m]
    return {"n": len(m), "pasos_mediana": statistics.median(int(e["pasos"]) for e in m) if m else None,
            "con_idas_a_" + f: sum(1 for i in idas if i.get("idas", 0) > 0),
            "con_consumo_en_idas_a_" + f: sum(1 for i in idas if i.get("con_consumo", 0) > 0),
            "busquedas_media": round(statistics.mean(r["busquedas"] for r in rec), 2) if m else None,
            "sin_busqueda_registrada": sum(1 for r in rec if r["busquedas"] == 0),
            "necesidad_alta_pasos_pct_mediana": statistics.median(e["diagnosticos"]["necesidad_alta"][causa]["pasos_pct"]
                                                                  for e in m) if m else None}


def main():
    out = {}
    R, M = cargar("rama"), cargar("main")
    for causa in ("sed", "hambre", "zombi"):
        a, b = sum(e["causa_muerte"] == causa for e in R), sum(e["causa_muerte"] == causa for e in M)
        out[causa] = {"rama": f"{a}/{len(R)}", "main": f"{b}/{len(M)}", "fisher_p": round(fisher(a, len(R), b, len(M)), 4),
                      "por_semilla": {s: [sum(e["causa_muerte"] == causa for e in R if e["semilla"] == s),
                                          sum(e["causa_muerte"] == causa for e in M if e["semilla"] == s)] for s in (31, 32, 33)}}
        if causa != "zombi":
            out[causa]["muertes_rama"] = resumen_muertes(R, causa)
            out[causa]["muertes_main"] = resumen_muertes(M, causa)
    # en todos los episodios: idas a agua con consumo por episodio
    for v, eps in (("rama", R), ("main", M)):
        out["idas_agua_con_consumo_por_episodio_" + v] = round(statistics.mean(
            e["diagnosticos"]["idas_recordadas"].get("agua", {}).get("con_consumo", 0) for e in eps), 3)
        out["pasos_mediana_" + v] = statistics.median(int(e["pasos"]) for e in eps)
    json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
