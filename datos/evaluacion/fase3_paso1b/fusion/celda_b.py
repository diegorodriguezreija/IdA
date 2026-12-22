"""Fase 3, paso 1b, cola de reserva del encargo 52: por qué, en la celda B, la cara (ii) aleja más que sin ella pero no
más con más necesidad. Solo lee los datos guardados de D.2/D.3 (``fase3_paso1b/d23/datos``); no cambia nada.

Uso (desde la raíz): python datos/evaluacion/fase3_paso1b/fusion/celda_b.py <salida.json>
"""
import glob
import json
import os
import statistics as st
import sys
from collections import defaultdict

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "d23", "datos")
g = defaultdict(list)
for f in glob.glob(os.path.join(D, "B_*.jsonl")):
    with open(f, encoding="utf-8") as fh:
        for linea in fh:
            v = json.loads(linea)
            g[f"{v['condicion']} {v['ablacion']}"].append(v)
res = {}
for k in sorted(g):
    vs = g[k]
    mover = [v["acciones"].get("MOVER suelo", 0) for v in vs]
    desp = [v["desplazamiento_max"] for v in vs]
    ii = [v["caras"].get("ii_b", 0) for v in vs]
    res[k] = {"vidas": len(vs), "desplazamiento_medio": round(st.mean(desp), 2),
              "casillas_distintas_media": round(st.mean(v["casillas_distintas"] for v in vs), 2),
              "mover_medio": round(st.mean(mover), 2),
              "esperar_medio": round(st.mean(v["acciones"].get("ESPERAR ", 0) for v in vs), 2),
              "propuestas_ii_b_media": round(st.mean(ii), 2),
              "desplazamiento_por_mover": round(st.mean(a / b for a, b in zip(desp, mover, strict=True) if b), 3),
              "corr_ii_b_desplazamiento": round(st.correlation(ii, desp), 3) if len(set(ii)) > 1 else None}
with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
for k, v in res.items():
    print(k, v)
