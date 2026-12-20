"""¿Depende la potencia de cómo se resta R? Análisis posterior, no fijado en el DISENO. K_R es discreto: restar la misma constante
a todas las vidas mueve sus valores respecto al umbral, y Wilcoxon solo mira signos y rangos. Se compara con quitar R del mismo
modo en que se pierde en realidad, con respuestas que aciertan menos:
- constante: la regla fijada (R restado a cada vida);
- aciertos: en la rama, cada respuesta larga con sucesos pierde, con probabilidad q, una elección de su racha; q, la que baja
  la media en R. K_R baja un escalón de los suyos;
- t: la regla fijada, con la prueba t en lugar de Wilcoxon.
Uso: robustez.py <carpeta de salidas> <potencia.json> <salida.json>"""
import collections
import glob
import json
import os
import random
import statistics as st
import sys

import numpy as np
from scipy.stats import ttest_1samp, wilcoxon

L = ("2,300,5", "4,300,5")
js = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(sys.argv[1], "sim_*.json")))]
P = json.load(open(sys.argv[2], encoding="utf-8"))
R = P["R_no_explicado"]
pares = [(x["KR"], y["KR"]) for j in js for x, y in zip(j["p4_sin"], j["p3_sin"], strict=True) if None not in [z["KR"][c] for z in (x, y) for c in L]]
d0 = [st.mean(x[c] - y[c] for c in L) for x, y in pares]
rng = random.Random(0)


ESCALON = {2: 8 / 7, 4: 1.2}                 # lo que baja K_R de una respuesta con una elección menos en la racha (rd_kr, n = 9)


def perdida(q):
    """Baja la K_R de la rama en las largas sin salir de los valores posibles: cada una de las 4 respuestas por celda pierde, con
    probabilidad q, una elección de su racha."""
    out = []
    for (x, y) in pares:
        t = 0.0
        for c in L:
            k, v = int(c[0]), x[c]
            for _ in range(4):
                if rng.random() < q and v - ESCALON[k] / 4 >= {2: -2 / 7, 4: -0.8}[k] - 1e-9:
                    v -= ESCALON[k] / 4
            t += v - y[c]
        out.append(t / 2)
    return out


def ajusta():
    a, b = 0.0, 1.0
    for _ in range(14):
        q = (a + b) / 2
        a, b = (q, b) if st.mean(d0) - st.mean(perdida(q)) < R else (a, q)
    return q, perdida(q)


def potencia(d, f, B=2000, n=360):
    d, r, ok = np.array(d) - 1.25, np.random.default_rng(0), 0
    for _ in range(B):
        m = r.choice(d, n)
        ok += int(m.mean() > 0 and f(m) < 0.01)
    return ok / B


uni, bil = lambda m: wilcoxon(m, alternative="greater").pvalue, lambda m: wilcoxon(m).pvalue
t = lambda m: ttest_1samp(m, 0, alternative="greater").pvalue  # noqa: E731
casos = {"constante": (None, [x - R for x in d0]), "aciertos": ajusta()}
sal = {k: {"q": q, "media": st.mean(d), "dt": st.stdev(d), "wilcoxon_unilateral": potencia(d, uni), "wilcoxon_del_instrumento": potencia(d, bil),
           "t_unilateral": potencia(d, t)} for k, (q, d) in casos.items()}
sal["valores_mas_frecuentes_de_(b)_sin_restar"] = collections.Counter(round(x, 3) for x in d0).most_common(8)
sal["constantes"] = {f"{r:.3f}": {"media": st.mean(d0) - r, "wilcoxon_unilateral": potencia([x - r for x in d0], uni, 600), "t_unilateral": potencia([x - r for x in d0], t, 600)}
                     for r in (0.02, 0.04, 0.05, 0.055, 0.06, R, 0.065, 0.07, 0.08, 0.09)}
print(json.dumps(sal, indent=1))
with open(sys.argv[3], "w", encoding="utf-8") as f:
    json.dump(sal, f, indent=1)
