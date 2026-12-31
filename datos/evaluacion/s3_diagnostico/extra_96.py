"""Encargo 96: desgloses decididos DESPUÉS de ver las tablas (exploratorios). ``python extra_96.py --datos CARPETA`` (con efecto/ y legado/)."""

import argparse
import collections
import json
import os

import numpy as np
from resumir_96 import B, DESDE, cargar, familia, ic, razon

ap = argparse.ArgumentParser()
ap.add_argument("--datos", required=True)
a = ap.parse_args()
sal = {}

# 1. Diferencias pareadas S3 - base (vidas 6-10)
r = cargar("efecto", os.path.join(a.datos, "efecto"))
v = {g: [[y for y in lin if y["vida"] >= DESDE] for lin in r[g]] for g in r}
n = len(v["base"])
m = np.random.default_rng(0).integers(0, n, (B, n))
pasos = {g: np.array([sum(y["pasos"] for y in lin) for lin in v[g]], float) for g in v}
sal["S3_menos_base"] = {}
for nombre, f in (("mordiscos", lambda y: y["mordiscos"]), ("encuentros", lambda y: y["encuentros"]),
                  ("muertes_por_lobo", lambda y: y["causa"] == "lobo")):
    c = {g: np.array([sum(f(y) for y in lin) for lin in v[g]], float) for g in v}
    t = {g: 1000 * c[g][m].sum(1) / pasos[g][m].sum(1) for g in v}
    sal["S3_menos_base"][nombre] = {
        "total": {g: int(c[g].sum()) for g in v}, "por_1000_pasos": {g: round(1000 * c[g].sum() / pasos[g].sum(), 3) for g in v},
        "ic95_dif_por_1000_pasos": ic(t["S3"] - t["base"]), "ic95_dif_total": ic((c["S3"] - c["base"])[m].sum(1))}

# 2. Quién decide con peligro y sin huida, y quién a menos de 20 pasos y a 8 casillas o menos del susto
for campo, clave in (("cerca", ""), ("lejos", "<20|<=8")):
    sal[campo] = {}
    for g in v:
        t = collections.defaultdict(lambda: np.zeros(6))
        for lin in v[g]:
            for y in lin:
                for quien, dd in y[campo].items():
                    for k, z in dd.items():
                        if clave in k:
                            t[quien] += np.array(z, float)
        sal[campo][g] = {q: [round(float(x), 1) for x in z] for q, z in sorted(t.items(), key=lambda p: -p[1][0])}
sal["cerca_por_distancia"] = {g: dict(sorted(sum((collections.Counter({k: z[0] for q, dd in y["cerca"].items() for k, z in dd.items()})
                                                 for lin in v[g] for y in lin), collections.Counter()).items())) for g in v}
t = {}
for g, fam in (("base", "explorar"), ("S3", "S3")):
    c = np.array([[sum(z[j] for y in lin for q, dd in y["lejos"].items() if familia(q) == fam for k, z in dd.items() if k == "<20|<=8")
                   for j in (0, 5)] for lin in v[g]], float)
    t[g] = 1000 * c[:, 1][m].sum(1) / c[:, 0][m].sum(1)
sal["ic95_dif_mordiscos_tras_susto_S3_menos_explorar"] = ic(t["S3"] - t["base"])

# 3. Legado: en qué se nota el veneno
r = cargar("legado", os.path.join(a.datos, "legado"))
n = len(r["limpio"])
m = np.random.default_rng(0).integers(0, n, (B, n))
sal["legado"] = {}
for nombre, vidas in (("1-5", range(0, 5)), ("6-10", range(5, 10)), ("11-15", range(10, 15)), ("todas", range(15))):
    f = {}
    for g in r:
        vv = [[lin[k] for k in vidas] for lin in r[g]]
        lat = [sum(y["latidos"] for y in lin) for lin in vv]
        s3 = [sum(z[0] for y in lin for q, z in y["todas"].items() if q.startswith("S3|")) for lin in vv]
        p = [sum(y["pasos"] for y in lin) for lin in vv]
        actos = collections.Counter()
        for lin in vv:
            for y in lin:
                actos.update({q[3:]: z[0] for q, z in y["todas"].items() if q.startswith("S3|")})
        f[g] = {"cadena_%_de_latidos": razon([sum(y.get("s3_cadena", 0) for y in lin) for lin in vv], lat, m, 100.0),
                "S3_%_de_latidos": razon(s3, lat, m, 100.0), "mordiscos_por_1000_pasos": razon([sum(y["mordiscos"] for y in lin) for lin in vv], p, m, 1000.0),
                "actos_%": {k: round(100 * x / sum(actos.values()), 1) for k, x in actos.most_common(10)},
                "sesgos_al_morir": {k: round(float(np.mean([y["sesgo"].get(k, 0) for lin in vv for y in lin])), 2) for k, _ in actos.most_common(10)}}
    d = np.array([np.mean([x[k]["pasos"] - y[k]["pasos"] for k in vidas]) for x, y in zip(r["veneno"], r["limpio"], strict=True)])
    f["dif_pasos"] = [round(float(d.mean()), 1), ic(d[m].mean(1))]
    sal["legado"][nombre] = f
print(json.dumps(sal, ensure_ascii=False, indent=1))
