"""La prueba del paso 4 (DISENO.md, B.3 y «Decisiones»): las puertas con ``laboratorio_rd.resumir_consolidacion``, la validez, la
interferencia proactiva pareada (informativa), la lesión frente a la base y las recogidas de más de 150 latidos.
Uso: analiza_p4.py <carpeta con rama, paso3, sin_episodica, azar> <salida.json> [--variante]"""
import json
import os
import statistics as st
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from datos_json import leer_json  # noqa: E402

T, SAL, VAR = sys.argv[1], sys.argv[2], "--variante" in sys.argv
c = {g: os.path.join(T, g) for g in ("rama", "paso3", "sin_episodica", "azar")}
con = lambda g: c[g] if os.path.isdir(c[g]) else None  # noqa: E731
r = {"rama": lrd.resumir_consolidacion(c["rama"], VAR, con("sin_episodica"), con("paso3"), con("azar"))}
for g in ("paso3", "azar", "sin_episodica"):
    if con(g):
        r[g] = lrd.resumir_consolidacion(c[g], VAR, con("sin_episodica") if g != "sin_episodica" else None)
A = {g: x["agentes"]["ida"] for g, x in r.items()}
espec = lrd.leer_espec("minigrid", lrd.PRUEBA_CONSOLIDACION)
if VAR:
    espec = lrd.aplicar_variante(espec)
celdas, e = espec["mundo"]["config"]["celdas_sucesos"], espec["estadistica"]
g_ = est.rds_grupos(celdas)
vidas = {}
for g in A:
    for n in sorted(os.listdir(c[g])):
        if n.startswith("rds_"):
            j = leer_json(os.path.join(c[g], n))
            vidas.setdefault(g, {}).update({(j["semilla"], f["vida"]): (est.rds_vida(f["ensayos"], celdas), f) for f in j["vidas_filas"]})
for g, x in A.items():
    print(f"{g:14s} {x['vidas']} vidas; K_R", " · ".join(f"{k} {v}" for k, v in x["celdas"].items()), f"| PI {x['pi']['media']} "
          f"{x['pi']['ic95']}, {x['pi']['veredicto']} | anulados máx. {x['max_anulados']} | cortados {r[g]['latidos_cortados']}")
for m in est.RDC_MEDIDAS:
    print(f"  {m}: {A['rama'][m]}")
print("  veredictos", A["rama"]["veredictos"])
lar0 = next(k for k in A["rama"]["celdas"] if k.endswith(",0") and int(k.split(",")[1]) > 100)
les = A["paso3"]
bien = {"paso 3: largas con sucesos < 0,25": all(les["celdas"][k] < 0.25 for k in g_["largas"]), "paso 3: larga sin sucesos > 0,5": les["celdas"][lar0] > 0.5,
        "paso 3: (b) en las cortas": les["b_cortas"]["pasa"], "anulados <= 20 %": all(x["max_anulados"] <= 0.2 for x in A.values()),
        "0 cortados": all(x["latidos_cortados"] == 0 for x in r.values())}
print("  validez", bien, "| (b) cortas del paso 3:", les["b_cortas"])
ks = sorted(set(vidas["rama"]) & set(vidas["paso3"]))
d = [vidas["rama"][k][0]["pi"] - vidas["paso3"][k][0]["pi"] for k in ks if None not in (vidas["rama"][k][0]["pi"], vidas["paso3"][k][0]["pi"])]
pi = est._cmp_rd(d, e["alfa"], e["margen_pi"])
print("  interferencia proactiva, rama − paso 3, pareada:", pi)
viejas = {}
for g in vidas:
    for _, f in vidas[g].values():
        for x in f["ensayos"]:
            if not x["previo"] and not x["anulado"] and x.get("demora_efectiva"):
                q = viejas.setdefault(g, {}).setdefault(est._clave_rds(x["k"], x["d"], x["con_sucesos"]), [])
                q += [v > 150 for v in (x["demora_efectiva"].values() if isinstance(x["demora_efectiva"], dict) else [])]
for g, x in viejas.items():
    print(f"  recogidas con demora efectiva > 150, {g}:", {k: round(st.mean(v), 4) for k, v in sorted(x.items())})
with open(SAL, "w", encoding="utf-8") as f:
    json.dump({**r, "validez": bien, "pi_rama_menos_paso3": pi, "demora_mayor_150": {g: {k: round(st.mean(v), 4) for k, v in x.items()}
                                                                                          for g, x in viejas.items()}}, f, ensure_ascii=False, indent=1)
