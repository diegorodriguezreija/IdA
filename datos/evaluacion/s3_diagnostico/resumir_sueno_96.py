"""Encargo 96: resumen de sueno_96.py. ``python resumir_sueno_96.py --datos FICHERO.json`` (vidas 6-10; IC por linaje, pareado)."""

import argparse
import collections
import json

import numpy as np
from resumir_96 import B, DESDE, ic

ap = argparse.ArgumentParser()
ap.add_argument("--datos", required=True)
with open(ap.parse_args().datos, encoding="utf-8") as f:
    r = json.load(f)
v = {g: [[y for y in vidas if y["vida"] >= DESDE] for _, vidas in sorted(r[g].items(), key=lambda p: int(p[0]))] for g in r}
n = len(v["base"])
m = np.random.default_rng(0).integers(0, n, (B, n))
pasos = {g: np.array([sum(y["pasos"] for y in lin) for lin in v[g]], float) for g in v}
sal = {"latidos_cortados": sum(y["cortados"] for g in v for lin in r[g].values() for y in lin)}
d = (pasos["S3"] - pasos["base"]) / len(v["base"][0])
sal["dif_pasos"] = [round(float(d.mean()), 1), ic(d[m].mean(1))]


def tasa(campo):
    c = {g: np.array([sum(campo(y) for y in lin) for lin in v[g]], float) for g in v}
    t = {g: 1000 * c[g][m].sum(1) / pasos[g][m].sum(1) for g in v}
    return {"total": {g: int(c[g].sum()) for g in v}, "por_1000_pasos": {g: round(float(1000 * c[g].sum() / pasos[g].sum()), 3) for g in v},
            "ic95_dif_por_1000_pasos": ic(t["S3"] - t["base"])}


for k in ("dormida", "despierta", "latidos_dormida"):
    sal[k] = tasa(lambda y, k=k: y.get(k, 0))
sal["muertes_por_lobo"] = tasa(lambda y: y["causa"] == "lobo")
sal["sueños_tras_susto_reciente"] = tasa(lambda y: sum(x for q, x in y.items() if q.startswith("sueño|") and q.endswith("retrasaria")))
for g in v:
    t = collections.Counter()
    for lin in v[g]:
        for y in lin:
            t.update({q: x for q, x in y.items() if "|" in q})
    sal[g] = {q.split("|", 1)[1]: {"sueños": x, "mordiscos": t.get("mordisco|" + q.split("|", 1)[1], 0)} for q, x in t.most_common() if q.startswith("sueño|")}
    sal[g]["mismo_latido"] = t.get("mordisco|mismo_latido", 0)
print(json.dumps(sal, ensure_ascii=False, indent=1))
