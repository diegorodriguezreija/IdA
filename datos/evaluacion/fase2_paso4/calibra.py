"""Lo que el simulador del paso 4 toma de las vidas reales (``observa.py``): la probabilidad de calma por situación y la
lentitud en recoger un suceso según la creencia en su clase. Escribe ``sim/calibracion.json``.
Uso: python calibra.py <carpeta con obs_50_*, obs_52_*, obs_54_*>"""
import glob
import json
import os
import statistics as st
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "..", "herramientas"))
from datos_json import leer_json  # noqa: E402

VENTANA = 34
sal = {}
for nu in (0, 2, 4):
    n, baja, alta = {}, [], []
    for r in sorted(glob.glob(os.path.join(sys.argv[1], f"obs_5{nu}_*"))):
        for f in leer_json(r)["vidas_filas"]:
            for x in f["latidos_obs"]:
                # situación, como la ve el simulador: operandos a la vista posibles (muestra, suceso, respuesta), traslado o sin nada
                s = "operandos" if x[2] in ("muestra", "suceso", "respuesta") else "traslado" if str(x[2]).startswith("traslado") else "demora"
                c = n.setdefault(s, [0, 0]); c[0] += x[3] == "CALMA" and (x[4] or 0) >= 0.5 and not x[8]; c[1] += 1
            for e in f["ensayos"]:
                for s in e["sucesos"]:
                    if s.get("valor_X") is not None:
                        (baja if s["valor_X"] < 0.5 else alta).append(s["latencia"] if s["comida"] else VENTANA)
    sal[nu] = {"calma": {k: round(a / b, 4) for k, (a, b) in n.items()}, "baja": sorted(baja), "alta": sorted(alta)}
    print(nu, sal[nu]["calma"], f"baja n={len(baja)} media {st.mean(baja) if baja else 0:.1f}, no comidas {st.mean(x >= VENTANA for x in baja) if baja else 0:.3f}; "
          f"alta n={len(alta)} media {st.mean(alta):.1f}, no comidas {st.mean(x >= VENTANA for x in alta):.3f}")
with open(os.path.join(AQUI, "sim", "calibracion.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(sal, f)
