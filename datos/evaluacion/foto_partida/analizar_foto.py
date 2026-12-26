"""Resumen de la foto de partida: vidas 21-40 (media por linaje, IC 95 % t) y vida 1 aparte, por mundo y condición.

Uso: python analizar_foto.py DIR_DATOS MUNDO RUTA_ARBOL
DIR_DATOS/<mundo>/<condicion>/<mundo>/<condicion>.json (salida de herramientas/mapa/medir.py).
"""

from __future__ import annotations

import collections
import json
import os
import sys

INI, FIN = 21, 40
CONDS = ("v2", "v2_sin_aprender", "azar", "anterior_sin_herencia", "techo")


def metrica(mundo: str, v: dict) -> float:
    if mundo == "crafter":
        return float(v["latidos"])
    return float(v["metrica_principal"])


def main() -> None:
    base, mundo, arbol = sys.argv[1:4]
    sys.path.insert(0, os.path.abspath(arbol))
    from herramientas.arnes.estadistica import ic95_t
    cat = None
    if mundo == "crafter":
        from herramientas.mapa.medir import _logros_crafter_lista, calcular_crafter_score
        cat = _logros_crafter_lista()
    nombre = {"snake": "puntos", "minimo": "latidos", "pradera": "pasos", "crafter": "latidos"}[mundo]
    salida = {}
    print(f"=== {mundo}: {nombre}, vidas {INI}-{FIN} (media por linaje) y vida 1 ===")
    for c in CONDS:
        ruta = os.path.join(base, mundo, c, mundo, f"{c}.json")
        if not os.path.exists(ruta):
            continue
        with open(ruta, encoding="utf-8") as f:
            d = json.load(f)
        if not d.get("disponible", True):
            continue
        medias, v1 = [], []
        causas: collections.Counter = collections.Counter()
        cort = 0
        tramo_todas = []
        for lin in d["linajes"]:
            tramo = [v for v in lin["vidas"] if INI <= v["vida"] <= FIN]
            tramo_todas.extend(tramo)
            medias.append(sum(metrica(mundo, v) for v in tramo) / len(tramo))
            v1.append(metrica(mundo, lin["vidas"][0]))
            cort += sum(int(v["latidos_cortados"]) for v in lin["vidas"])
            for v in tramo:
                causas[str(v["causa_muerte"]) if not v["llego_al_tope"] else "tope"] += 1
        m, li, ls = ic95_t(medias)
        p, pi, ps = ic95_t(v1)
        fila = {"media": m, "ic": [li, ls], "vida1": p, "vida1_ic": [pi, ps], "cortados": cort,
                "causas": dict(causas.most_common()), "linajes": len(medias)}
        extra = ""
        if cat is not None:
            fila["score_21_40"] = calcular_crafter_score([v["metrica_mundo"]["logros"] for v in tramo_todas], cat)
            fila["score_vida1"] = calcular_crafter_score([lin["vidas"][0]["metrica_mundo"]["logros"] for lin in d["linajes"]], cat)
            fila["logros_21_40"] = sum(v["metrica_mundo"]["n_logros"] for v in tramo_todas) / len(tramo_todas)
            extra = f" | score={fila['score_21_40']:.3f} % (vida 1: {fila['score_vida1']:.3f} %) | logros={fila['logros_21_40']:.3f}"
        salida[c] = fila
        print(f"{c:22s} {m:9.3f} [{li:9.3f}; {ls:9.3f}] | vida 1 {p:9.3f} [{pi:9.3f}; {ps:9.3f}] | cortados={cort}{extra}")
        print(f"{'':22s} causas: {fila['causas']}")
    with open(os.path.join(base, mundo, "resumen.json"), "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
