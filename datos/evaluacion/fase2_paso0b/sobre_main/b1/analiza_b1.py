"""B1 (encargo 25, paso 2) y B2 (paso 4): la puerta de parada por celda, las medidas de §3.2 y, si B1 cumple, M_A y M_O.

Uso: python analiza_b1.py <raiz_worktree> <carpeta_b1> <salida.json>

- Las medidas, con ``laboratorio_rd.resumir`` (IdA de main frente a la base pareada, sin réplica).
- Parada (DISENO, ajuste de encaje, punto 6): en cada celda, anulados ≤ 20 % (sobre los 480 ensayos) y omisiones ≤ 40 %
  (sobre los no anulados).
- B2 (§3.3 y condición 0f): M = percentil 99 de la mayor diferencia por celda entre dos agentes con la misma tasa, 120
  vidas, 100 réplicas (``laboratorio_estadistica.rd_margen_tasas``, semilla 0). Tasas simuladas de §3.3: anulación 0,025
  y omisión 0,05, con M_A = 0,031 y M_O = 0,049. Regla de recálculo: si la tasa de main es mayor que la simulada (en
  alguna celda), el margen se recalcula con las tasas por celda de main y sus ensayos por celda (480 para las
  anulaciones; los no anulados para las omisiones). Si no, se queda el de §3.3.
"""
import json
import os
import sys

RAIZ, B1, SALIDA = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402

MAX_ANUL, MAX_OMIS = 0.20, 0.40
SIM = {"anulados": (0.025, 0.031), "omisiones": (0.05, 0.049)}   # (tasa simulada, margen de §3.3)

salida = {"mundos": {}}
cumple = True
for mundo in ("camara", "minigrid"):
    res = lrd.resumir(B1, mundo)
    ida = res["agentes"]["ida"]
    celdas = {}
    for c, t in ida["tasas_por_celda"].items():
        ok = t["anulados"] <= MAX_ANUL and t["omisiones"] <= MAX_OMIS
        cumple = cumple and ok
        n_no_anul = round(t["ensayos"] * (1 - t["anulados"]))
        celdas[c] = {**t, "no_anulados": n_no_anul, "cumple_parada": ok}
    salida["mundos"][mundo] = {"latidos_cortados": res["latidos_cortados"], "hash_especificacion": res["hash_especificacion"],
                               "celdas": celdas, "ida": ida}
salida["b1_cumple"] = cumple
if cumple:
    b2 = {}
    for mundo, m in salida["mundos"].items():
        b2[mundo] = {}
        for medida, (tasa_sim, margen_sim) in SIM.items():
            tasas = {c: x[medida] for c, x in m["celdas"].items()}
            ensayos = {c: (x["ensayos"] if medida == "anulados" else x["no_anulados"]) for c, x in m["celdas"].items()}
            mayor = max(tasas.values()) > tasa_sim
            margen = est.rd_margen_tasas(tasas, ensayos, replicas=100, semilla=0) if mayor else margen_sim
            b2[mundo]["M_A" if medida == "anulados" else "M_O"] = {
                "tasas_main": tasas, "ensayos": ensayos, "tasa_simulada": tasa_sim, "main_mayor_que_simulada": mayor,
                "recalculado": mayor, "margen": round(margen, 4), "margen_simulacion": margen_sim}
    salida["b2"] = b2
with open(SALIDA, "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False, indent=1)
for mundo, m in salida["mundos"].items():
    print(mundo, "cortados", m["latidos_cortados"])
    for c, x in m["celdas"].items():
        print(f"  {c:6s} anulados {x['anulados']:.3f} omisiones {x['omisiones']:.3f} censuradas {x['censuradas']:.3f} "
              f"{'ok' if x['cumple_parada'] else 'PARA'}")
    kr = m["ida"]["KR"]
    print("  K_R med", kr["K_med"], "celdas", kr["celdas"], "c", kr["c"])
print("B1:", "CUMPLE" if cumple else "PARA")
for mundo, d in salida.get("b2", {}).items():
    print(mundo, {k: (v["margen"], v["recalculado"]) for k, v in d.items()})
