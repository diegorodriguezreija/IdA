"""Análisis del encargo 84 en minimo y Crafter (salidas de herramientas/mapa/medir.py, condiciones v2 y v2_sin_ineludible).

Uso: python analizar_mapa_84.py MUNDO DIR_CON DIR_SIN VIDA_INI VIDA_FIN RUTA_ARBOL
"""

from __future__ import annotations

import collections
import json
import math
import os
import sys


def cargar(d: str, mundo: str, cond: str) -> dict:
    with open(os.path.join(d, mundo, f"{cond}.json"), encoding="utf-8") as f:
        return json.load(f)


def resumir(datos: dict, ini: int, fin: int) -> dict:
    medias, primera, logros_l = [], [], []
    causas: collections.Counter = collections.Counter()
    lat = dorm = pet = obe = dorm_morir = cort = n = 0
    huellas = []
    for lin in datos["linajes"]:
        tramo = [v for v in lin["vidas"] if ini <= v["vida"] <= fin]
        medias.append(sum(v["latidos"] for v in tramo) / len(tramo))
        primera.append(float(lin["vidas"][0]["latidos"]))
        if datos["mundo"] == "crafter":
            logros_l.append(sum(v["metrica_mundo"]["n_logros"] for v in tramo) / len(tramo))
        cort += sum(v["latidos_cortados"] for v in lin["vidas"])
        huellas.extend(v["huella_mapa"] for v in lin["vidas"])
        for v in tramo:
            n += 1
            causas[str(v["causa_muerte"])] += 1
            lat += v["latidos"]
            dorm += v["dormido_core"]
            pet += v["peticiones_ineludible"]
            obe += v["ineludible_obedecido"]
            dorm_morir += int(v["dormida_al_morir"])
    return {"medias": medias, "primera": primera, "logros": logros_l, "causas": dict(causas.most_common()),
            "pct_dormido": 100.0 * dorm / max(1, lat), "peticiones": pet, "obedecido": obe,
            "dormida_al_morir": dorm_morir, "cortados": cort, "n": n, "huellas": huellas}


def main() -> None:
    mundo, dcon, dsin, ini, fin, arbol = sys.argv[1:7]
    sys.path.insert(0, os.path.abspath(arbol))
    from herramientas.arnes.estadistica import ic95_emparejado, ic95_t
    from herramientas.mapa.medir import _logros_crafter_lista, calcular_crafter_score

    ini_i, fin_i = int(ini), int(fin)
    r = {}
    for etiqueta, d, cond in (("con_reflejo", dcon, "v2"), ("sin_reflejo", dsin, "v2_sin_ineludible")):
        datos = cargar(d, mundo, cond)
        r[etiqueta] = resumir(datos, ini_i, fin_i)
        if mundo == "crafter":
            cat = _logros_crafter_lista()
            vidas = [v["metrica_mundo"]["logros"] for lin in datos["linajes"] for v in lin["vidas"] if ini_i <= v["vida"] <= fin_i]
            r[etiqueta]["score"] = calcular_crafter_score(vidas, cat)
    print(f"=== {mundo} (semilla 7039, vidas {ini}-{fin}) ===")
    print("mismos mapas:", r["con_reflejo"]["huellas"] == r["sin_reflejo"]["huellas"])
    for k, x in r.items():
        m, li, ls = ic95_t(x["medias"])
        p, pi, ps = ic95_t(x["primera"])
        extra = ""
        if x["logros"]:
            lm = sum(x["logros"]) / len(x["logros"])
            extra = f" | logros={lm:.3f} | score={x['score']:.3f} %"
        print(f"{k}: latidos={m:.2f} [{li:.2f}; {ls:.2f}] | primera={p:.2f} [{pi:.2f}; {ps:.2f}] | dormido={x['pct_dormido']:.2f} % | "
              f"peticiones={x['peticiones']} obedecido={x['obedecido']} | dormida_al_morir={x['dormida_al_morir']} | "
              f"cortados={x['cortados']} | n={x['n']}{extra}")
        print("   causas:", x["causas"])
    d, li, ls = ic95_emparejado(r["con_reflejo"]["medias"], r["sin_reflejo"]["medias"])
    base = sum(r["sin_reflejo"]["medias"]) / len(r["sin_reflejo"]["medias"])
    print(f"con - sin: {d:+.2f} [{li:+.2f}; {ls:+.2f}] latidos ({100*d/base:+.2f} % de sin)")
    d1, l1, s1 = ic95_emparejado(r["con_reflejo"]["primera"], r["sin_reflejo"]["primera"])
    print(f"primera vida con - sin: {d1:+.2f} [{l1:+.2f}; {s1:+.2f}]")
    if r["con_reflejo"]["logros"]:
        dl, ll, sl = ic95_emparejado(r["con_reflejo"]["logros"], r["sin_reflejo"]["logros"])
        print(f"logros con - sin: {dl:+.3f} [{ll:+.3f}; {sl:+.3f}]")
    print(f"REGLA (no empeora más de un 10 %): {'cumple' if d >= -0.10 * base else 'NO cumple'}")


if __name__ == "__main__":
    main()
