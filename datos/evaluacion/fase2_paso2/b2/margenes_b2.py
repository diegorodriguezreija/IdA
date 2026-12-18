"""Fase 2, paso 2 (encargo 27), parte A: B2 para el laboratorio (M_A y M_O), antes de cualquier rama con mecanismo.

Uso (desde la raíz del repositorio):
    .venv/Scripts/python.exe datos/evaluacion/fase2_paso2/b2/margenes_b2.py <salida.json>

Regla (DISENO del 0b, §3.3 y condición 0f; la misma que ``sobre_main/b1/analiza_b1.py``, escrita en el encargo 25 antes
de medir B1):
- M = percentil 99 de la mayor diferencia por celda entre dos agentes sintéticos con el mismo proceso: cada ensayo es un
  Bernoulli independiente con la tasa por celda de ``main`` en B1, con el número de ensayos por celda de B1 (120 vidas:
  480 ensayos por celda para las anulaciones; los no anulados para las omisiones), 100 réplicas, semilla 0
  (``laboratorio_estadistica.rd_margen_tasas``).
- Recálculo (§3.3): si la tasa de ``main`` es mayor que la simulada en alguna celda (anulación 0,025; omisión 0,05), el
  margen se recalcula con las tasas de ``main``; si no, se queda el de §3.3 (M_A = 0,031; M_O = 0,049).
- Además se informa (sin que sea la puerta) el margen calculado con las tasas de ``main`` aunque no sean mayores.

Datos: los de B1 (``sobre_main/b1/datos/``, ``main`` ``c6ad37b``, semillas 31 y 32, 60 vidas cada una).
"""
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402

B1 = os.path.join(RAIZ, "datos", "evaluacion", "fase2_paso0b", "sobre_main", "b1", "datos")
SIM = {"anulados": (0.025, 0.031), "omisiones": (0.05, 0.049)}   # (tasa simulada, margen de §3.3)

res = lrd.resumir(B1, "minigrid")
ida = res["agentes"]["ida"]
celdas = {}
for c, t in ida["tasas_por_celda"].items():
    celdas[c] = {**t, "no_anulados": round(t["ensayos"] * (1 - t["anulados"]))}

salida = {"mundo": "minigrid (laboratorio)", "latidos_cortados": res["latidos_cortados"],
          "hash_especificacion": res["hash_especificacion"], "celdas": celdas}
for medida, (tasa_sim, margen_sim) in SIM.items():
    tasas = {c: x[medida] for c, x in celdas.items()}
    ensayos = {c: (x["ensayos"] if medida == "anulados" else x["no_anulados"]) for c, x in celdas.items()}
    mayor = max(tasas.values()) > tasa_sim
    con_main = est.rd_margen_tasas(tasas, ensayos, replicas=100, semilla=0)
    margen = con_main if mayor else margen_sim
    salida["M_A" if medida == "anulados" else "M_O"] = {
        "tasas_main": tasas, "ensayos": ensayos, "tasa_simulada": tasa_sim, "main_mayor_que_simulada": mayor,
        "recalculado": mayor, "margen": round(margen, 4), "margen_simulacion": margen_sim,
        "margen_con_tasas_main": round(con_main, 4)}

with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False, indent=1)
print("cortados", salida["latidos_cortados"])
for c, x in celdas.items():
    print(f"  {c:6s} anulados {x['anulados']:.4f} ({x['ensayos']}) omisiones {x['omisiones']:.4f} ({x['no_anulados']})")
for k in ("M_A", "M_O"):
    d = salida[k]
    print(k, "puerta", d["margen"], "recalculado", d["recalculado"], "con tasas de main", d["margen_con_tasas_main"],
          "§3.3", d["margen_simulacion"])
