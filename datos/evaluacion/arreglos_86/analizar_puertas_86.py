"""Análisis del diagnóstico de las puertas (encargo 86, «si sobra noche»).

Uso: python analizar_puertas_86.py DATOS_JSON RUTA_ARBOL
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict, List


def main() -> None:
    ruta, arbol = sys.argv[1], sys.argv[2]
    sys.path.insert(0, os.path.abspath(arbol))
    from herramientas.arnes.estadistica import ic95_emparejado, ic95_t

    with open(ruta, encoding="utf-8") as f:
        d = json.load(f)
    for etiqueta, ini in (("todas las vidas", 1), ("vidas 21-40", 21)):
        vidas: List[Dict[str, Any]] = [v for lin in d["linajes"] for v in lin["vidas"] if v["vida"] >= ini]
        n = len(vidas)
        exitos = [v for v in vidas if v["exito"]]
        fracasos = [v for v in vidas if not v["exito"]]
        cierres = [float(v["cierres"]) for v in vidas]
        m, li, ls = ic95_t(cierres)
        tot = sum(v["cierres"] for v in vidas)
        con_usar = sum(v["cierres_usar_puerta"] for v in vidas)
        print(f"=== {etiqueta}: {n} vidas, éxito {100 * len(exitos) / n:.1f} % ===")
        print(f"cierres por vida: {m:.3f} [{li:.3f}; {ls:.3f}] | total {tot} | con usar:puerta {con_usar} "
              f"({100 * con_usar / max(1, tot):.1f} %) | vidas con algún cierre {sum(1 for v in vidas if v['cierres'] > 0)} "
              f"({100 * sum(1 for v in vidas if v['cierres'] > 0) / n:.1f} %)")
        print(f"aperturas por vida: {sum(v['aperturas'] for v in vidas) / n:.3f} | usar:puerta por vida: "
              f"{sum(v['usar_puerta'] for v in vidas) / n:.3f}")
        for nombre, grupo in (("éxito", exitos), ("fracaso", fracasos)):
            if len(grupo) >= 2:
                gm, gl, gs = ic95_t([float(v["cierres"]) for v in grupo])
                pasos = sum(v["pasos"] for v in grupo) / len(grupo)
                print(f"  {nombre:8s} n={len(grupo):4d}: cierres {gm:.3f} [{gl:.3f}; {gs:.3f}] | pasos {pasos:.1f} | "
                      f"cierres por 100 pasos {100 * sum(v['cierres'] for v in grupo) / max(1, sum(v['pasos'] for v in grupo)):.3f}")
            else:
                print(f"  {nombre:8s} n={len(grupo)}")
        if len(exitos) >= 2 and len(fracasos) >= 2:
            # Diferencia (fracaso − éxito) con IC 95 % normal sobre las vidas.
            me = sum(v["cierres"] for v in exitos) / len(exitos)
            mf = sum(v["cierres"] for v in fracasos) / len(fracasos)
            ve = sum((v["cierres"] - me) ** 2 for v in exitos) / (len(exitos) - 1)
            vf = sum((v["cierres"] - mf) ** 2 for v in fracasos) / (len(fracasos) - 1)
            mg = 1.96 * (ve / len(exitos) + vf / len(fracasos)) ** 0.5
            print(f"  fracaso − éxito: {mf - me:+.3f} [{mf - me - mg:+.3f}; {mf - me + mg:+.3f}] (IC normal sobre las vidas)")
        # Dentro de cada linaje con vidas de los dos tipos.
        pf, pe = [], []
        for lin in d["linajes"]:
            vv = [v for v in lin["vidas"] if v["vida"] >= ini]
            e = [v["cierres"] for v in vv if v["exito"]]
            fr = [v["cierres"] for v in vv if not v["exito"]]
            if e and fr:
                pe.append(sum(e) / len(e))
                pf.append(sum(fr) / len(fr))
        if len(pf) >= 2:
            dd, dl, ds = ic95_emparejado(pf, pe)
            print(f"  dentro del linaje ({len(pf)} linajes con los dos tipos): fracaso − éxito {dd:+.3f} [{dl:+.3f}; {ds:+.3f}]")
        causas: Dict[str, int] = {}
        for v in fracasos:
            causas[v["causa_fin"]] = causas.get(v["causa_fin"], 0) + 1
        print(f"  causas de fracaso: {causas}")


if __name__ == "__main__":
    main()
