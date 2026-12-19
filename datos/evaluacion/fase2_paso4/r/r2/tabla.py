"""Tabla de R2 (paso 4) y, con los mismos datos, la firma de selección con las tres celdas largas.
Uso: python tabla.py <resumen.json> <carpeta con los rds_*>"""
import glob
import os
import statistics as st
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5, "herramientas"))
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from datos_json import leer_json  # noqa: E402
from scipy.stats import wilcoxon  # noqa: E402

j, espec = leer_json(sys.argv[1]), lrd.leer_espec("minigrid", lrd.PRUEBA_CONSOLIDACION)
print("R2 cumple:", j["r2_cumple"], "; latidos cortados", j["latidos_cortados"])
for a, d in j["r2"].items():
    print(f"{a:17s}", " | ".join(f"{m} {st.mean(x[{'disociacion': 'interaccion'}.get(m, m)]['media'] for x in j['replicas'][a]):+.2f}, "
                                 f"{v['bien']}/{v['n']} ({'sí' if v['esperado'] else 'no'})" for m, v in d.items()),
          "| anul. máx", max(x["max_anulados"] for x in j["replicas"][a]))
celdas, por = espec["mundo"]["config"]["celdas_sucesos"], {}
for r in glob.glob(os.path.join(sys.argv[2], "rds_*.json*")):
    f = leer_json(r)
    for v in f["vidas_filas"]:
        por.setdefault((f["agente"], f["replica"]), {})[f["semilla"], v["vida"]] = est.rds_vida(v["ensayos"], celdas)
v0 = next(iter(por["consolida", 0].values()))
clave = next(k for k in v0 if isinstance(v0[k], dict) and "2,330,0" in v0[k])
print(f"Selección con las tres largas (campo «{clave}»):")
for a in ("perfecta", "consolida", "consolida_azar_2"):
    ms, ok = [], 0
    for r in range(5):
        x, y = por[a, r], por["consolida_azar", r]
        f = lambda v: [v[clave][c] for c in ("2,330,0", "2,330,+", "4,330,+")]  # noqa: E731
        d = [sum((p - q) / k for p, q, k in zip(f(x[i]), f(y[i]), (2, 2, 4))) / 3 for i in x if None not in f(x[i]) + f(y[i])]
        ms.append(st.mean(d)); ok += st.mean(d) > 0 and wilcoxon(d).pvalue < 0.01
    print(f"  {a}: {st.mean(ms):+.3f}, aparece {ok}/5")
