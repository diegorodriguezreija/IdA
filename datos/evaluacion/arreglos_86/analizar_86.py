"""Análisis del encargo 86: compara estados del código (base, con 1, con 1 y 2, todo) en un mundo, por linaje.

Uso: python analizar_86.py MUNDO VIDA_INI VIDA_FIN RUTA_ARBOL ETIQUETA=JSON [ETIQUETA=JSON ...]
- minimo y crafter: JSON de ``herramientas/mapa/medir.py`` (condición v2); métrica, latidos.
- pradera: JSON de ``medir_86_pradera.py``; métrica, pasos.
Las diferencias emparejadas son de cada condición menos la anterior y menos la primera (base).
"""

from __future__ import annotations

import collections
import json
import os
import sys
from typing import Any, Dict, List


def resumir(mundo: str, datos: Dict[str, Any], ini: int, fin: int) -> Dict[str, Any]:
    medias: List[float] = []
    primera: List[float] = []
    logros: List[float] = []
    causas: collections.Counter = collections.Counter()
    huellas: List[str] = []
    cortados = 0
    dormida_al_morir = 0
    for lin in datos["linajes"]:
        vidas = lin["vidas"]
        tramo = [v for v in vidas if ini <= v["vida"] <= fin]
        clave = "pasos" if mundo == "pradera" else "latidos"
        medias.append(sum(float(v[clave]) for v in tramo) / len(tramo))
        primera.append(float(vidas[0][clave]))
        huellas.extend(str(v.get("huella_mapa")) for v in vidas)
        cortados += sum(int(v["latidos_cortados"]) for v in vidas)
        for v in tramo:
            if mundo == "pradera":
                causas[str(v["causa"])] += 1
                dormida_al_morir += int(v["muerte_lobo_dormida"])
            else:
                causas[str(v["causa_muerte"]) if not v["llego_al_tope"] else "tope"] += 1
                dormida_al_morir += int(v["dormida_al_morir"])
        if mundo == "crafter":
            logros.append(sum(v["metrica_mundo"]["n_logros"] for v in tramo) / len(tramo))
    return {"medias": medias, "primera": primera, "logros": logros, "causas": dict(causas.most_common()),
            "huellas": huellas, "cortados": cortados, "dormida_al_morir": dormida_al_morir}


def main() -> None:
    mundo, ini, fin, arbol = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    sys.path.insert(0, os.path.abspath(arbol))
    from herramientas.arnes.estadistica import ic95_emparejado, ic95_t

    conds: Dict[str, Dict[str, Any]] = {}
    for par in sys.argv[5:]:
        etiqueta, ruta = par.split("=", 1)
        with open(ruta, encoding="utf-8") as f:
            conds[etiqueta] = resumir(mundo, json.load(f), ini, fin)
    nombres = list(conds)
    metrica = "pasos" if mundo == "pradera" else "latidos"
    print(f"=== {mundo}: {metrica}, vidas {ini}-{fin} (media por linaje, N={len(conds[nombres[0]]['medias'])}) ===")
    print("mismos mapas en todas:", all(conds[n]["huellas"] == conds[nombres[0]]["huellas"] for n in nombres))
    for n in nombres:
        c = conds[n]
        m, li, ls = ic95_t(c["medias"])
        p, _, _ = ic95_t(c["primera"])
        extra = f" | logros {sum(c['logros']) / len(c['logros']):.3f}" if c["logros"] else ""
        print(f"{n:10s} {m:9.2f} [{li:9.2f}; {ls:9.2f}] | vida 1 {p:8.2f} | muertes dormida {c['dormida_al_morir']:4d} | "
              f"cortados {c['cortados']}{extra}")
        print(f"{'':10s} causas: {c['causas']}")
    base = nombres[0]
    mb = sum(conds[base]["medias"]) / len(conds[base]["medias"])
    for i, n in enumerate(nombres[1:], start=1):
        for ref in sorted({nombres[i - 1], base}, key=nombres.index):
            d, li, ls = ic95_emparejado(conds[n]["medias"], conds[ref]["medias"])
            mr = sum(conds[ref]["medias"]) / len(conds[ref]["medias"])
            print(f"{n} - {ref}: {d:+.2f} [{li:+.2f}; {ls:+.2f}] ({100 * d / mr:+.2f} %)")
            if conds[n]["logros"]:
                dl, ll, sl = ic95_emparejado(conds[n]["logros"], conds[ref]["logros"])
                print(f"   logros {n} - {ref}: {dl:+.3f} [{ll:+.3f}; {sl:+.3f}]")
    if len(nombres) > 1:
        d, _, _ = ic95_emparejado(conds[nombres[-1]]["medias"], conds[base]["medias"])
        umbral = -100.0 if mundo == "pradera" else -0.10 * mb
        print(f"ALERTA de la regla: {'SÍ' if d < umbral else 'no'} (todo - base = {d:+.2f}; umbral {umbral:+.2f})")


if __name__ == "__main__":
    main()
