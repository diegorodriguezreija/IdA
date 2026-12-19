"""Firma de selección con distintas celdas (paso 4, B.3), sobre las vidas ya simuladas por ``sim_p4.py``: rama − control, K_R/k,
pareada por vida; «aparece» es media > 0 y p < 0,01 de Wilcoxon. Uso: python seleccion_alt.py <carpeta de sim_p4>"""
import json
import os
import statistics as st
import sys

from scipy.stats import wilcoxon

JUEGOS = {"largas con sucesos": ("2,300,1", "4,300,1"), "solo (2, larga, 0)": ("2,300,0",), "las tres largas": ("2,300,0", "2,300,1", "4,300,1")}


def lee(nu, a):
    with open(os.path.join(sys.argv[1], f"ep_{nu}_{a}.json"), encoding="utf-8") as f:
        return json.load(f)


def kr(v, cs):
    claves = {tuple(int(float(x)) for x in k.split(",")): x for k, x in v["KR"].items()}
    xs = [(claves[c], c[0]) for c in cs if claves.get(c) is not None]
    return st.mean(x / k for x, k in xs) if len(xs) == len(cs) else None


for nu in (0, 2, 4):
    p4 = lee(nu, "p4")
    for otro in ("p4_azar_almacen", "p4_azar_lote", "p4_otra_vez"):
        if not os.path.exists(os.path.join(sys.argv[1], f"ep_{nu}_{otro}.json")):
            continue
        ctl = lee(nu, otro)
        for nombre, cs in JUEGOS.items():
            cel = [c for c in {tuple(int(float(x)) for x in k.split(",")) for k in p4[0][0]["KR"]}
                   if f"{c[0]},{c[1]},{int(c[2] > 0)}" in cs]
            for n in (120, 240):
                ds = [[a - b for a, b in ((kr(x, cel), kr(y, cel)) for x, y in zip(r[:n], q[:n])) if a is not None and b is not None] for r, q in zip(p4, ctl)]
                ok = sum(st.mean(d) > 0 and wilcoxon(d).pvalue < 0.01 for d in ds)
                print(f"{nu} vacíos, p4 − {otro}, {nombre}, n={n}: {st.mean(st.mean(d) for d in ds):+.3f}, aparece {ok}/{len(ds)}")
