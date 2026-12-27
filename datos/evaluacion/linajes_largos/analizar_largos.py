"""Análisis de linajes largos: ¿el linaje sigue mejorando o se estanca?

Uso: python analizar_largos.py MUNDO JSON_V2 JSON_SIN_APRENDER SALIDA_RESUMEN_JSON
Métrica por vida: snake, puntos; pradera, pasos; MiniGrid, éxito (0/1, en %); crafter, latidos (y logros aparte).
- Media cada 10 vidas: media de los linajes, con IC 95 % t (N = linajes).
- Vidas 31-50 frente a las 50 últimas: diferencia emparejada por linaje, IC 95 % t.
- Cada linaje (regla fijada antes de medir): diferencia de medias (50 últimas − 31-50) con IC 95 % normal sobre las vidas
  (1,96 · raíz(s1²/n1 + s2²/n2)). Sube si el IC queda por encima de 0; empeora si queda por debajo; si no, se estanca.
- Tamaño de lo heredado cada 10 vidas: medias de los linajes (pesos, mayor |peso|, suma de recuentos de novedad).
"""

from __future__ import annotations

import json
import math
import os
import sys
from typing import Any, Callable, Dict, List

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, RAIZ)
from herramientas.arnes.estadistica import ic95_emparejado, ic95_t  # noqa: E402


def metrica(mundo: str) -> Callable[[Dict[str, Any]], float]:
    if mundo == "snake":
        return lambda v: float(v["metrica_principal"])
    if mundo == "pradera":
        return lambda v: float(v["pasos"])
    if mundo == "crafter":
        return lambda v: float(v["latidos"])
    return lambda v: 100.0 * float(v["exito"])


def media(xs: List[float]) -> float:
    return sum(xs) / len(xs)


def clasificar(a: List[float], b: List[float]) -> str:
    """a = vidas 31-50, b = 50 últimas."""
    va = sum((x - media(a)) ** 2 for x in a) / (len(a) - 1)
    vb = sum((x - media(b)) ** 2 for x in b) / (len(b) - 1)
    d = media(b) - media(a)
    m = 1.96 * math.sqrt(va / len(a) + vb / len(b))
    if d - m > 0:
        return "sube"
    if d + m < 0:
        return "empeora"
    return "se estanca"


def resumir(mundo: str, datos: Dict[str, Any], f: Callable[[Dict[str, Any]], float]) -> Dict[str, Any]:
    lins = datos["linajes"]
    n_vid = len(lins[0]["vidas"])
    bloques = []
    for ini in range(1, n_vid + 1, 10):
        por_lin = [media([f(v) for v in lin["vidas"] if ini <= v["vida"] < ini + 10]) for lin in lins]
        m, li, ls = ic95_t(por_lin)
        leg = [v["legado"] for lin in lins for v in lin["vidas"] if v["vida"] == ini + 9 and "legado" in v]
        fila = {"vidas": f"{ini}-{ini + 9}", "media": m, "ic": [li, ls]}
        if leg:
            fila["legado"] = {k: media([float(x[k]) for x in leg]) for k in ("n_pesos", "max_abs_peso", "suma_veces")}
        if mundo == "crafter":
            fila["logros"] = media([media([float(v["metrica_mundo"]["n_logros"]) for v in lin["vidas"]
                                           if ini <= v["vida"] < ini + 10]) for lin in lins])
        bloques.append(fila)
    a = [[f(v) for v in lin["vidas"] if 31 <= v["vida"] <= 50] for lin in lins]
    b = [[f(v) for v in lin["vidas"] if v["vida"] > n_vid - 50] for lin in lins]
    d, li, ls = ic95_emparejado([media(x) for x in b], [media(x) for x in a])
    clases = [clasificar(x, y) for x, y in zip(a, b)]
    res = {"bloques": bloques, "media_31_50": media([media(x) for x in a]), "media_ultimas_50": media([media(x) for x in b]),
           "dif_ultimas_menos_31_50": [d, li, ls], "linajes": {c: clases.count(c) for c in ("sube", "se estanca", "empeora")},
           "cortados": sum(int(v.get("latidos_cortados", 0)) for lin in lins for v in lin["vidas"]), "n_vidas": n_vid}
    if mundo == "crafter":
        g = lambda v: float(v["metrica_mundo"]["n_logros"])  # noqa: E731
        la = [[g(v) for v in lin["vidas"] if 31 <= v["vida"] <= 50] for lin in lins]
        lb = [[g(v) for v in lin["vidas"] if v["vida"] > n_vid - 50] for lin in lins]
        dl = ic95_emparejado([media(x) for x in lb], [media(x) for x in la])
        res["logros"] = {"media_31_50": media([media(x) for x in la]), "media_ultimas_50": media([media(x) for x in lb]),
                         "dif": list(dl), "linajes": {c: [clasificar(x, y) for x, y in zip(la, lb)].count(c)
                                                      for c in ("sube", "se estanca", "empeora")}}
    return res


def main() -> None:
    mundo, j_v2, j_sa, salida = sys.argv[1:5]
    f = metrica(mundo)
    out = {}
    for cond, ruta in (("v2", j_v2), ("v2_sin_aprender", j_sa)):
        with open(ruta, encoding="utf-8") as fh:
            out[cond] = resumir(mundo, json.load(fh), f)
    for cond, r in out.items():
        n = r["n_vidas"]
        d, li, ls = r["dif_ultimas_menos_31_50"]
        print(f"=== {mundo} | {cond} ({n} vidas; cortados {r['cortados']}) ===")
        for bl in r["bloques"]:
            leg = bl.get("legado")
            extra = f" | legado: pesos {leg['n_pesos']:.0f}, max|w| {leg['max_abs_peso']:.3f}, veces {leg['suma_veces']:.0f}" if leg else ""
            lg = f" | logros {bl['logros']:.2f}" if "logros" in bl else ""
            print(f"  vidas {bl['vidas']:>8s}: {bl['media']:9.2f} [{bl['ic'][0]:9.2f}; {bl['ic'][1]:9.2f}]{lg}{extra}")
        print(f"  31-50: {r['media_31_50']:.2f} | {n - 49}-{n}: {r['media_ultimas_50']:.2f} | diferencia {d:+.2f} [{li:+.2f}; {ls:+.2f}]")
        print(f"  linajes: {r['linajes']}")
        if "logros" in r:
            lo = r["logros"]
            print(f"  logros 31-50: {lo['media_31_50']:.3f} | últimas 50: {lo['media_ultimas_50']:.3f} | "
                  f"diferencia {lo['dif'][0]:+.3f} [{lo['dif'][1]:+.3f}; {lo['dif'][2]:+.3f}] | linajes {lo['linajes']}")
    with open(salida, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
